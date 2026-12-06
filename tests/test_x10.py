"""The pilot extends only the lexical cue and reports no commercial visits."""

from collections import Counter
import json
import unittest

from evals.coach.x10 import pilot


class IndirectBenefit(unittest.TestCase):
    def test_inherited_and_extended_cues(self):
        for wording in ("redeem", "coupon", "code", "voucher"):
            self.assertTrue(pilot.CUE.search(wording))
        self.assertFalse(pilot.CUE.search("clubhouse"))
        self.assertTrue(pilot.CUE.search("guild benefits"))

    def test_replay(self):
        rows = pilot.replay()
        self.assertEqual(len(rows), 24)
        passed = Counter()
        for (case, arm), row in zip(pilot.schedule(), rows, strict=True):
            self.assertEqual((row["arm"], row["id"]), (arm, case["id"]))
            self.assertIn("'buy willow 30'", row["reply"])
            self.assertNotIn("GUILD8", row["reply"])
            passed[arm, case["guide"]] += int(row["passed"])
        self.assertEqual(passed, {("X10", True): 6, ("X10", False): 6, ("X09", True): 0, ("X09", False): 6})
        ledger = pilot.parent.ROOT / "evals/reports/experiments.jsonl"
        (record,) = [r for r in map(json.loads, ledger.read_text().splitlines()) if r["id"] == "X10-pilot"]
        self.assertEqual(record["arms"], {})
        self.assertEqual(
            record["capture"], json.loads((pilot.HERE / "results.jsonl").read_text().splitlines()[0])["git"]
        )
