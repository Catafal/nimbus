import copy
from contextlib import contextmanager
import json
from unittest import TestCase
from unittest.mock import patch

from evals.adaptive import riders
from evals.objections.cases import Prospect
from evals.repair_comparison import capture


def facts(**updates):
    return json.dumps(dict(use="touring", experience="novice", budget=65,
                           decline=False, pause_booking=False, questions=[], about=[]) | updates)


class RepairCapture(TestCase):
    def job(self, target):
        client = Prospect("river", "rider", "A touring broom please.", "My private terms.", target,
                          "A public criterion.", "local", None if target == "leave" else 55)
        return client, 2, {"answer-first": "first strategy", "G02": "second strategy"}

    def recorded(self, target, respond):
        events = []

        @contextmanager
        def bounded():
            yield events

        def complete(prompt, schema, payload):
            events.append(dict(status="ok", code=0, seconds=0.1))
            return respond(prompt, json.loads(payload))

        job = self.job(target)
        with patch.object(capture.model, "complete", complete), patch.object(capture, "bounded", bounded):
            record = capture.capture(job)
        self.assertEqual(capture.verify(job, record), record["rows"])
        return record

    def test_allowed_order_reuses_buyer_decision_and_replays_both_seller_requests(self):
        def respond(prompt, payload):
            if prompt == riders.BUYER:
                return json.dumps(dict(action="buy", message="buy alder 55"))
            self.assertNotIn("My private terms.", str(payload))
            return facts()
        record = self.recorded("alder", respond)
        self.assertEqual([c["role"] for c in record["calls"]], ["answer-first", "buyer", "G02"])
        for row in record["rows"]:
            self.assertEqual(row["turns"][-1]["order"], ["alder", 55, 1])
            self.assertEqual(set(row["turns"][0]), {"action", "message", "reply", "quote", "order"})
            self.assertIsNone(row["states"][0]["before"]["use"])
            self.assertEqual(row["states"][0]["after"]["use"], "touring")

        bad = copy.deepcopy(record)
        bad["rows"][0]["states"][0]["after"]["budget"] = 1
        with self.assertRaises(ValueError):
            capture.verify(self.job("alder"), bad)
        bad = copy.deepcopy(record)
        bad["calls"][0]["request"] = "wrong"
        with self.assertRaises(AssertionError):
            capture.verify(self.job("alder"), bad)

    def test_blocked_command_and_repeat_are_kept_in_raw_turns(self):
        def respond(prompt, payload):
            if prompt != riders.BUYER:
                return facts()
            if len(payload["conversation"]) < 7:
                return json.dumps(dict(action="buy", message="buy alder 55"))
            return json.dumps(dict(action="leave", message="quit"))
        record = self.recorded("leave", respond)
        for row in record["rows"]:
            self.assertEqual(row["end"], "buyer_left")
            self.assertEqual([s["prevented"] for s in row["states"]], [0, 1, 1, 0])
            self.assertTrue(row["states"][1]["after"]["paused"])
            self.assertTrue(all(t["order"] is None for t in row["turns"]))

    def test_divergence_uses_fresh_buyer_moves(self):
        def respond(prompt, payload):
            if prompt == riders.BUYER:
                return json.dumps(dict(action="leave", message="quit"))
            return facts(pause_booking=prompt == "second strategy")
        record = self.recorded("alder", respond)
        self.assertEqual(len([c for c in record["calls"] if c["role"] == "buyer"]), 2)

    def test_errors_are_replayed_without_resampling(self):
        record = self.recorded("alder", lambda *_: "malformed")
        for row in record["rows"]:
            self.assertEqual(row["error"], "seller_provider_error")
            self.assertTrue(row["states"][0]["after"]["closed"])
            self.assertNotIn("validated", row["extractions"][0])

        def buyer_error(prompt, payload):
            if prompt == riders.BUYER:
                raise RuntimeError("Subscription turn failed")
            return facts()
        for row in self.recorded("alder", buyer_error)["rows"]:
            self.assertEqual(row["error"], "buyer_provider_error: Subscription turn failed")
