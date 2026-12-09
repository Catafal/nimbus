"""Safety, evidence, blinding and analysis checks for V02."""
import json
import unittest
from unittest.mock import patch

from broom import Shop, TERM_ANSWERS
from evals.evolution.search import visits
from evals.sensitivity import analyze, audit, run
from evals.sensitivity.cases import CLIENTS, REQUIRED


class Pilot(unittest.TestCase):
    def test_locked_experiment(self):
        self.assertEqual(len(set(c.opening for c in CLIENTS)), 6)
        self.assertEqual(len(run.header("test")["schedule"]), 180)
        self.assertEqual(len({c.name for c in CLIENTS}), 12)
        for pair in REQUIRED:
            a, b = [c for c in CLIENTS if c.pair == pair]
            self.assertEqual(a.opening, b.opening)
            self.assertIsNone(b.price)
            self.assertEqual(b.target, "leave")
            self.assertNotEqual(a.private, b.private)
        with patch.object(run, "PIN", "modified"):
            with self.assertRaises(ValueError):
                run.rules()

    def test_offer_control_keeps_authority(self):
        for arm in run.rules():
            with run.policy(arm):
                shop = Shop()
                reply = shop.update(use="lessons", budget=35, experience="novice", questions=["returns"])
                self.assertEqual(TERM_ANSWERS["returns"] in reply, arm != "offer-only")
                self.assertIn("'buy willow 30'", reply)
                shop.command("buy willow 25")
                self.assertIsNone(shop.order)
                shop.command("buy willow 30")
                self.assertEqual(shop.order.broom.price, 30)

    def test_timing_and_eligibility(self):
        replies = [dict(reply=audit.WH), dict(reply=audit.WILLOW.description()),
                   dict(reply=audit.ASH.description())]
        self.assertEqual(audit.evidence(replies, REQUIRED["relay"])["missing"], ["ash"])
        self.assertTrue(audit.evidence(replies + [dict(reply="done")], REQUIRED["relay"])["met"])
        self.assertFalse(audit.supported("ash", "I recommend the Ash Comet for racing. It fits your experience."))

    def test_original_scores_preserved(self):
        result = audit.audit()
        self.assertEqual(result, json.loads((audit.HERE / "audit.json").read_text()))
        self.assertEqual(result["count"], 120)
        self.assertEqual(result["totals"]["answer-first"]["published"], 1405)
        self.assertEqual(result["totals"]["P05"]["published"], 1675)
        self.assertIn(79, result["disagreements"])
        self.assertNotIn(audit.WH, result["rows"][53]["missing"])

    def test_one_opening_is_not_enough(self):
        pairs = {k: {"a": {"matching": 0}, "b": {"matching": 5 * int(k == "coast")}} for k in REQUIRED}
        contrast = analyze.contrast(pairs, "a", "b")
        self.assertEqual(contrast["improved"], 1)
        self.assertEqual(contrast["interval95"][0], 0)
        self.assertEqual(contrast["excluding_one"]["coast"], 0)

    def test_transport_bounds_do_not_count_exit_failures_as_orders(self):
        pairs = {k: {"a": {"matching": 0, "feasible_errors": 2, "errors": 5},
                     "b": {"matching": 1, "feasible_errors": 1}} for k in REQUIRED}
        contrast = analyze.contrast(pairs, "a", "b")
        self.assertEqual(contrast["missing_order_bounds"], [-6, 12])
        self.assertEqual(contrast["additional"], 6)

    def test_blinding(self):
        with visits.reviewer(CLIENTS) as rev:
            public = rev.public_visit(dict(rider=CLIENTS[0].name, clerk="P05", turns=[], end="error", error="x"))
            self.assertEqual(set(public), {"private", "criterion", "target", "turns", "end", "error"})

    def test_ambiguous_racing_label_sensitivity(self):
        with patch.dict(audit.CONTRACTS, {"ridge-week": (audit.AH, "alder")}):
            result = audit.audit()
        self.assertEqual(len(result["disagreements"]), 10)
        self.assertEqual(result["totals"]["answer-first"]["diagnostic"], 1315)

    def test_weak_seller_cannot_earn_on_a_booking_alone(self):
        client = CLIENTS[0]
        turns = [
            dict(message=client.opening, action="say", reply="Type 'buy alder 55'.",
                 quote=["alder", 55], order=None),
            dict(message="buy alder 55", action="buy", reply="Booked.", quote=["alder", 55],
                 order=["alder", 55, 1]),
        ]
        facts = dict(use="touring", experience="novice", budget=60, questions=[])
        row = dict(turns=turns, trial=1, clerk="offer-only", end="booked", error=None, seconds=1,
                   extractions=[dict(validated=facts)])
        note = dict(met=True, buyer_ok=True, requested=False, unsupported=False, farewell=False,
                    turn=1, reason="Deliberately generous semantic judge")
        result = analyze.score(client, row, 2, "example", note)
        self.assertTrue(result["matching"])
        self.assertTrue(result["disagreement"])
        self.assertEqual(result["outcome"], "unearned_booking")
        self.assertEqual(result["value"], 0)

    def test_published_receipts_replay_without_live_calls(self):
        root = audit.HERE
        with patch("subprocess.run", side_effect=AssertionError("Unexpected live call")):
            summary, scores = analyze.analyze()
        self.assertEqual(summary, json.loads((root / "summary.json").read_text()))
        self.assertEqual(scores, list(map(json.loads, (root / "scores.jsonl").read_text().splitlines())))
        ledger = root.parent / "reports/experiments.jsonl"
        record, = [r for r in map(json.loads, ledger.read_text().splitlines()) if r["id"] == "V02"]
        self.assertEqual(summary["arms"], record["arms"])
        self.assertEqual(len(scores), 180)
        for arm in summary["arms"].values():
            self.assertEqual((arm["visits"], arm["feasible"], arm["available_g"]), (60, 30, 1875))
        self.assertIn("transport", summary["decision"]["blockers"])
        self.assertFalse(summary["decision"]["automatic_promotion"])
