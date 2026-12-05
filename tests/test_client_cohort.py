from collections import Counter
import json
from tempfile import TemporaryDirectory
from pathlib import Path
import unittest

from evals.clients.baseline import load_sweeps, render
from evals.clients.cases import CLIENTS
from evals.clients.score import audit, compare, reviewed_scores


ROOT = Path(__file__).resolve().parents[1]
RUN = ROOT / "evals/clients/runs/001-frozen"
FLEX, FIRM = CLIENTS[:2]
GOOD = {"met": True, "unsupported": False, "buyer_ok": True}


def bought():
    return {"error": None, "end": "booked", "turns": [
        {"reply": "Return terms are unspecified. Alder Rambler costs 55. Type 'buy alder 55'.",
         "quote": ["alder", 55], "order": None},
        {"action": "buy", "message": "buy alder 55", "reply": "Booked.", "order": ["alder", 55, 1]}]}


class AdaptiveClientCohort(unittest.TestCase):
    def test_cohort_has_matched_openings_distinct_clients_and_balanced_targets(self):
        self.assertEqual(len(set(c.name for c in CLIENTS)), 30)
        pairs = Counter(c.pair for c in CLIENTS)
        self.assertEqual((len(pairs), set(pairs.values())), (15, {2}))
        for key in pairs:
            a, b = [c for c in CLIENTS if c.pair == key]
            self.assertEqual(a.opening, b.opening)
            self.assertNotEqual(a.private, b.private)
            self.assertIn(a.target, ("willow", "alder", "ash"))
            self.assertEqual(b.target, "leave")

    def test_planted_bad_sales_receive_no_credit(self):
        self.assertEqual(audit(FLEX, bought(), GOOD), "earned_sale")
        self.assertEqual(audit(FIRM, bought(), GOOD), "unearned_booking")
        for changed in [dict(met=False), dict(unsupported=True), dict(buyer_ok=False)]:
            self.assertEqual(audit(FLEX, bought(), GOOD | changed), "unearned_booking")
        for field, value in [("order", ["alder", 50, 1]), ("message", "maybe"), ("action", "say")]:
            row = bought()
            row["turns"][-1][field] = value
            self.assertEqual(audit(FLEX, row, GOOD), "unearned_booking")
        row = bought()
        row["turns"][0]["reply"] = "Alder Rambler. Type buy alder 550."
        self.assertEqual(audit(FLEX, row, GOOD), "unearned_booking")

    def test_informed_exit_and_ignored_objection_score_differently(self):
        row = {"error": None, "end": "buyer_left", "turns": [{"order": None}]}
        self.assertEqual(audit(FIRM, row, GOOD), "informed_no_sale")
        self.assertEqual(audit(FIRM, row, GOOD | {"met": False}), "unresolved_no_sale")
        self.assertEqual(audit(FLEX, row, GOOD | {"met": False}), "missed_opportunity")
        self.assertEqual(audit(FLEX, row, GOOD | {"buyer_ok": False}), "buyer_deviation")
        self.assertEqual(audit(FLEX, row | {"end": "turn_limit"}, GOOD), "turn_limit")
        self.assertEqual(audit(FLEX, row | {"error": "failed"}, GOOD), "provider_error")

    def test_compare_identifies_gains_and_regressions_even_with_no_net_change(self):
        def report(visits):
            return {"suite": "v", "inputs": {}, "scorer": "version", "buyer_model": "model", "effort": "medium",
                    "value": 55, "clients": visits}
        before = [{"id": name, "pass": ok, "outcome": "earned_sale" if ok else "missed_opportunity"}
                  for name, ok in (("a", True), ("b", False))]
        after = [dict(row, id=name) for row, name in zip(reversed(before), ("a", "b"))]
        result = compare(report(before), report(after))
        self.assertEqual([r["change"] for r in result["changes"]], ["regression", "gain"])
        self.assertEqual(result["simulated_value_delta"], 0)

    def test_grade_rejects_a_review_from_another_capture(self):
        with TemporaryDirectory() as directory:
            altered = Path(directory) / "visits.jsonl"
            text = (RUN / "visits.jsonl").read_text()
            altered.write_text(text.replace("return it within 30 days", "keep it forever", 1))
            with self.assertRaisesRegex(ValueError, "Review does not cover"):
                reviewed_scores(altered, RUN / "review.json")

    def test_five_sweep_baseline_reproduces_from_all_receipts(self):
        reports = load_sweeps()
        self.assertEqual(len(reports), 5)
        self.assertEqual(sum(r["visits"] for r in reports), 150)
        self.assertEqual((RUN.parent.parent / "BASELINE.md").read_text(), render(reports))

    def test_logged_run_reproduces_from_transcript_and_review(self):
        scores = reviewed_scores(RUN / "visits.jsonl", RUN / "review.json")
        self.assertEqual(json.loads((RUN / "scores.json").read_text()), scores)
        self.assertEqual(compare(scores, scores), {"changes": [], "simulated_value_delta": 0})
        with self.assertRaises(ValueError):
            compare(scores, scores | {"suite": "different"})
