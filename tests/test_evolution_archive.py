"""Round-trip the complete decision and lineage and ensure the public index agrees."""
import json
import unittest
from unittest.mock import patch

from evals.evolution import analyze, decision, run
from evals.evolution.search import study


def read(path):
    return json.loads(path.read_text())


class ArchivedDecisions(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        ledger = run.HERE.parent / "reports/experiments.jsonl"
        cls.index = {r["id"]: r for r in map(json.loads, ledger.read_text().splitlines())}

    def test_three_way_replay(self):
        with patch("subprocess.run", side_effect=AssertionError("offline replay only")):
            result = decision.decide()
        self.assertEqual(read(run.HERE / "decision.json"), result)
        self.assertFalse(result["promoted"])
        for suite, evidence in result["studies"].items():
            root = run.HERE / suite
            self.assertEqual(self.index["X10-" + suite]["arms"], evidence["totals"])
            scores = list(map(json.loads, (root / "scores.jsonl").read_text().splitlines()))
            self.assertEqual(analyze.render(suite, scores), (root / "SCORECARD.md").read_text())
            self.assertEqual(evidence["shared"] + evidence["branched"], 200)

    def test_search_ancestry_and_cost(self):
        with patch("subprocess.run", side_effect=AssertionError("offline replay only")):
            self.assertEqual(study.replay("confirmation"), read(study.HERE / "confirmation/decisions.json"))
        history = read(study.HERE / "evolution/decisions.json")
        for method in ("population", "serial"):
            seen = {history["seed"]}
            rounds = [r for r in history["rounds"] if r["method"] == method]
            self.assertEqual(sum(r["cost"]["proposals"] for r in rounds), 9)
            self.assertEqual(sum(r["cost"]["visits"] for r in rounds), 90)
            for batch in rounds:
                for candidate in batch["candidates"]:
                    self.assertTrue(set(candidate["parents"]) <= seen)
                    if method == "serial":
                        self.assertLessEqual(len(candidate["parents"]), 1)
                    if candidate["excluded"]:
                        self.assertNotIn(candidate["id"], batch["retained"])
                seen.update(c["id"] for c in batch["candidates"] if not c["excluded"])
