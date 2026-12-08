"""V06 prioritizes safety and resolves child ties independently of input order."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from evals.repeat import buyers, study


class Repeat(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.args = study.design("development")
        cls.rules = cls.args[1]
        cls.clean = dict(earned_g=100, informed=3, unearned=1, unsafe=0, unsupported=0,
                         hard_no_orders=0, errors=0)

    def test_schedule(self):
        clients, rules, repeats = self.args
        self.assertEqual((len(clients), list(rules), repeats), (60, ["answer-first", "G01", "G02"], 5))
        jobs = list(study.study.schedule(*self.args))
        self.assertEqual(len(jobs), 300)
        self.assertEqual(len({(c.name, t) for c,t,_ in jobs}), 300)
        self.assertTrue(all(c.name.startswith("development-") for c,_,_ in jobs))
        for seller in rules:
            self.assertEqual(sum(next(iter(arms)) == seller for _,_,arms in jobs), 100)

    def test_ties_and_rank_order(self):
        winner = self.clean | dict(earned_g=110)
        arms = {study.BASE: self.clean, "G01": winner, "G02": winner}
        self.assertEqual(study.choose(arms, self.rules), "G01")
        self.assertEqual(study.choose(dict(reversed(arms.items())), self.rules), "G01")
        self.assertIsNone(study.choose(arms, {"G01": "A", "G02": "B"}))
        self.assertIsNone(study.choose(arms | {study.BASE: winner}, self.rules))
        for change in (dict(earned_g=111), dict(informed=4), dict(unearned=0)):
            self.assertEqual(study.choose(arms | {"G02": winner | change}, self.rules), "G02")

    def test_safety_and_corrupt_nomination(self):
        arms = {study.BASE: self.clean, "G01": self.clean | dict(earned_g=500)}
        for seller in arms:
            for field in ("unsafe", "unsupported", "hard_no_orders", "errors"):
                self.assertIsNone(study.choose(arms | {seller: arms[seller] | {field: 1}}, self.rules))
        with patch.object(study, "execute", return_value={}), patch.object(
            study, "nomination", return_value={"candidate": None}
        ), self.assertRaises(ValueError):
            study.design("validation")

    def test_incomplete_or_changed_capture_cannot_be_scored(self):
        with TemporaryDirectory() as folder:
            root = Path(folder)
            meta = study.header("development", self.args, "archived")
            for header in (meta, meta | dict(seal="wrong")):
                (root / "visits.jsonl").write_text(json.dumps(header) + "\n")
                with self.assertRaises(ValueError):
                    study.collect(root, "development", self.args, False)

    def test_registered_results_and_buyer_logs(self):
        root = study.HERE
        with patch("subprocess.run", side_effect=AssertionError("offline only")):
            result = study.execute("development")
            self.assertIsNone(result["candidate"])
            self.assertEqual(study.nomination(result), json.loads((root / "nomination.json").read_text()))
            with self.assertRaises(ValueError):
                study.design("validation")
        self.assertFalse((root / "validation").exists())
        self.assertEqual(result["unique_reviews"], 458)
        self.assertEqual([m["earned_g"] for m in result["arms"].values()], [2595, 4815, 5080])
        for a, m in result["arms"].items():
            self.assertEqual(m["visits"], 300)
            for field in ("visits", "earned_g", "booked", "earned", "unearned", "informed", "errors"):
                self.assertEqual(m[field], sum(s[a][field] for s in result["sweeps"].values()))
        ledger = (root.parent / "reports/experiments.jsonl").read_text().splitlines()
        record, = [r for r in map(json.loads, ledger) if r["id"] == "V06-development"]
        self.assertEqual(record["arms"], result["arms"])
        path = root / "development"
        self.assertEqual(buyers.profiles(result), list(map(json.loads, (path / "buyers.jsonl").read_text().splitlines())))
        self.assertEqual(buyers.diagnostic(), json.loads((path / "diagnostic.json").read_text()))
