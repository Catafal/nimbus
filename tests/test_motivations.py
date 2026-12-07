"""V04 buyer choice and evidence boundaries."""
import json
import unittest
from unittest.mock import patch

from evals.adaptive import riders
from evals.motivations import decision, diagnostics, probes, profiles, study
from evals.motivations.river import check
from evals.sensitivity.audit import evidence
from evals.sensitivity.cases import REQUIRED


class MotivationTests(unittest.TestCase):
    def test_only_private_context_changes(self):
        self.assertEqual(len(list(study.jobs())), 180)
        self.assertEqual(len(study.header("test")["design"]["schedule"]), 180)
        for c, original in zip(profiles.CLIENTS, profiles.ORIGINAL, strict=True):
            self.assertEqual(c, profiles.replace(original, private=c.private))
            self.assertNotEqual(c.private, original.private)
            self.assertNotIn(c.criterion, c.private)
            self.assertNotIn("buy " + c.target, c.private)
            if c.target == "leave":
                with self.assertRaises(ValueError):
                    profiles.profile(c, stronger=True)
            else:
                m = profiles.MOTIVES[c.pair]
                self.assertEqual(c.private.replace(m.alternative, m.stronger),
                                 profiles.profile(c, stronger=True).private)

    def test_equal_price_and_one_independent_change_per_factor(self):
        cells = list(probes.conditions())
        self.assertEqual(len({tuple(c.items()) for c in cells}), 180)
        for c in cells:
            private, history, command = probes.prompt(c)
            self.assertEqual(history, probes.prompt(c | dict(option="stronger"))[1])
            plain = probes.prompt(c | dict(advice=False))
            self.assertEqual((private, command), (plain[0], plain[2]))
            reply = history[-1]["text"]
            self.assertTrue(reply.endswith(plain[1][-1]["text"]))
            self.assertIn(command, reply)
            self.assertEqual(evidence([dict(reply=reply), {}], REQUIRED[c["pair"]])["met"], c["advice"])

    def test_buyer_payload_is_blind(self):
        c = next(probes.conditions())
        with patch.object(riders, "complete", return_value='{"action":"say","message":"How much?"}') as call:
            probes.capture(c)
        payload = json.loads(call.call_args.args[2])
        self.assertEqual(set(payload), {"private_preference", "conversation"})
        self.assertEqual(payload["private_preference"], profiles.CLIENTS[0].private)
        self.assertEqual(payload["conversation"], probes.prompt(c)[1])

    def test_wrong_command_and_followup_are_never_immediate_sales(self):
        cell = next(probes.conditions())
        _, history, command = probes.prompt(cell)
        base = cell | dict(history=history, error=None, calls=[dict(status="ok")])
        for action, message, expected in [("buy", command, "buy"), ("buy", "buy ash 1", "invalid"),
                                          ("say", command, "invalid"), ("say", "What?", "say"),
                                          ("leave", "Bye", "leave")]:
            row = base | dict(move=dict(action=action, message=message))
            self.assertEqual(probes.classify(cell, row), expected)

    def test_either_failure_keeps_search_closed(self):
        for first, second in [(False, True), (True, False), (False, False), (True, True)]:
            verdict = decision.decide({"decision": {"checks": {"breadth": first}}},
                                      {"checks": {"alternative": second}})
            self.assertEqual(verdict["eligible_for_search"], first and second)
            self.assertFalse(verdict["automatic_promotion"])

    def test_archive_replays_offline_and_keeps_experiments_distinct(self):
        root = study.HERE
        with patch("subprocess.run", side_effect=AssertionError("Unexpected live call")):
            result = decision.decision()
            paired = diagnostics.compare_first_replies()
        self.assertEqual(result, json.loads((root / "decision.json").read_text()))
        self.assertEqual(paired, json.loads((root / "first-replies.json").read_text()))
        self.assertEqual(len(paired), 30)
        self.assertEqual(sum(x["booking_change"] for x in paired if x["same"]), 4)
        self.assertEqual(len(result["clients"]), 36)
        self.assertFalse(result["eligible_for_search"])
        self.assertEqual(result["blockers"], ["visits.incremental", "visits.breadth", "visits.uncertainty"])
        ledger = (root.parent / "reports/experiments.jsonl").read_text()
        record, = [r for r in map(json.loads, ledger.splitlines()) if r["id"] == "V04"]
        self.assertEqual(record["arms"], json.loads((root / "summary.json").read_text())["arms"])
        self.assertEqual(sum(a["visits"] for a in record["arms"].values()), 180)
        self.assertEqual(record["runs"], ["evals/motivations/visits.jsonl"])

    def test_clarification_is_separate_and_only_changes_private_costs(self):
        self.assertEqual(check.ORIGINAL, profiles.replace(check.CLIENT, private=check.ORIGINAL.private))
        self.assertIn("no rental or fitting charges", check.CLIENT.private)
        with patch("subprocess.run", side_effect=AssertionError("Unexpected live call")):
            result = check.results()
        self.assertEqual(result, json.loads((check.HERE / "summary.json").read_text()))
        self.assertEqual(len(result["scores"]), 15)
        self.assertEqual(sum(a["booked"] for a in result["arms"].values()), 11)
        ledger = (study.HERE.parent / "reports/experiments.jsonl").read_text()
        record, = [r for r in map(json.loads, ledger.splitlines()) if r["id"] == "V04-R"]
        self.assertEqual(record["arms"], result["arms"])
