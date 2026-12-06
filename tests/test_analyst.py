"""The retrospective must reproduce the archive without changing commercial grades."""

import json
import unittest
from collections import Counter

from evals.analyst.archive import HERE, load
from evals.analyst.diagnose import difference, reference
from evals.analyst.run import CONTROL, build


class OfflineAnalyst(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.artifacts = build()
        cls.summary = json.loads(cls.artifacts["summary.json"])
        cls.losses = list(map(json.loads, cls.artifacts["losses.jsonl"].splitlines()))
        cls.rows = {reference(r): r for r in load()[0]}

    def test_snapshot_rebuild(self):
        for name, content in self.artifacts.items():
            with self.subTest(name=name):
                self.assertTrue((HERE / name).read_text() == content, f"Rebuild {name}")

    def test_unique_inputs_and_coverage(self):
        inv = json.loads(self.artifacts["inventory.json"])
        self.assertEqual((len(inv["commercial"]), sum(inv["commercial"].values())), (50, 3300))
        self.assertEqual(sum(sum(a.values()) for v in inv["diagnostics"].values() for a in v.values()), 291)
        self.assertEqual(len(self.rows), 3300)
        self.assertEqual(len(self.losses), 291)
        self.assertEqual(
            Counter(r["receipt"] for r in self.losses),
            Counter(k for k, v in self.rows.items() if v["price"] and not v["value"]),
        )
        self.assertEqual(
            {r["receipt"] for r in self.summary["exit_failures"]},
            {k for k, v in self.rows.items() if not v["price"] and v["outcome"] != "informed_no_sale"},
        )

    def test_matches_are_real_and_prefixes_public(self):
        for loss in self.losses:
            m = loss["match"]
            win = self.rows[m["receipt"]]
            self.assertGreater(win["value"], 0)
            self.assertEqual((win["buyer"], win["suite"]), (loss["buyer"], loss["suite"]))
            left = self.rows[loss["receipt"]]["raw"]["turns"]
            right = win["raw"]["turns"]
            self.assertEqual(difference(left, right), (m["turn"], m["first_difference"]))
            if m["matched_marker"]:
                t = loss["decision_turn"]
                self.assertEqual((m["turn"], m["first_difference"]), (t, "seller"))
                self.assertLess(t, len(right))
                self.assertEqual(left[t - 1]["message"], right[t - 1]["message"])
            if loss["level"] == "direct":
                self.assertTrue(loss["buyer_ok"])
                self.assertFalse(loss["unsupported"] or loss["met"])
                if loss["action"] == "revision":
                    self.assertIn("invalid rider requirements", left[-1]["reply"])
                else:
                    self.assertLess(loss["decision_turn"], len(left))

    def test_price_and_exclusions(self):
        controls = [r for r in self.losses if r["arm"] == CONTROL]
        self.assertEqual((len(controls), sum(r["price"] for r in controls)), (129, 7496))
        eligible = [r for r in controls if r["level"] == "direct"]
        self.assertEqual((len(eligible), sum(r["price"] for r in eligible)), (36, 1893))
        self.assertFalse(any(r["buyer"] in ("racing-claims-buy", "junior-gift-buy") for r in eligible))
        self.assertEqual(sum(r["booked"] for r in eligible), 13)
        self.assertTrue(all(r["price"] == 47 for r in eligible if r["action"] == "voucher"))

    def test_normalized_priorities_and_counterexamples(self):
        ranked = [r for r in self.summary["ranking"] if r["eligible"]]
        self.assertEqual(
            [r["action"] for r in ranked], ["comparison", "voucher", "revision", "funding", "deal"]
        )
        self.assertEqual(ranked[0]["ceiling_g"], 1110 / 3)
        self.assertEqual(ranked[1]["scenarios_g"]["50"], 70.5)
        self.assertAlmostEqual(ranked[2]["ceiling_g"], 200 / 3 + 30 / 5, places=4)
        for r in ranked:
            self.assertAlmostEqual(r["ceiling_g"], r["new_order_g"] + r["existing_booking_g"], places=3)
        for key in ("new_order_g", "matched_g"):
            self.assertEqual(max(ranked, key=lambda r: r[key])["action"], "voucher")
        openings = self.summary["openings"]["voucher-switch-buy"][CONTROL]
        self.assertEqual((openings["shown_earned"], openings["omitted_earned"]), (2, 4))
