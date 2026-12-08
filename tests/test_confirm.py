"""V08 registration, independent panels, paired totals and decision checks."""
from collections import Counter
import json
import unittest
from unittest.mock import patch

from evals.confirm import diagnostic, panel, power, study
from evals.generalization import score


class Confirmation(unittest.TestCase):
    def test_registered_power(self):
        plan = power.planning()
        self.assertEqual(plan, json.loads((study.HERE / "planning.json").read_text()))
        self.assertEqual(plan["required"]["5"], 61)
        self.assertGreaterEqual(plan["approximate_power"], .9)
        self.assertEqual(plan["planned"], 64)

    def test_balanced_independent_roster(self):
        clients, rules, repeats = study.design()
        self.assertEqual((len(clients), list(rules), repeats), (384, ["answer-first", "G02"], 5))
        self.assertEqual(len({c.opening for c in clients}), 192)
        self.assertEqual(set(Counter(c.family for c in clients).values()), {6})
        self.assertEqual(len({c.family for c in clients}), 64)
        self.assertEqual(set(Counter(c.pair for c in clients).values()), {2})
        for i, theme, keys in panel.jobs():
            self.assertTrue(0 < len(set(keys) & {"river", "relay", "coast"}) < 3)
            self.assertTrue((panel.BANK / f"{i:02}.draft").is_file())
            by_theme = [c for c in clients if c.family == theme]
            self.assertEqual(sum(c.target == "leave" for c in by_theme), 3)
        jobs = list(study.prior.study.schedule(clients, rules, repeats))
        self.assertEqual(len(jobs), 1920)
        self.assertEqual(Counter(next(iter(arms)) for _,_,arms in jobs), {"answer-first":960, "G02":960})

    def test_no_drift_or_unpaired_effect(self):
        with patch.object(study, "lock", return_value={}), self.assertRaises(ValueError):
            study.design()
        with self.assertRaises(ValueError):
            score.effect([dict(family="one", arm="G02", value=100)], "answer-first", "G02", "family")

    def test_complete_confirmation_replays_offline(self):
        with patch("subprocess.run", side_effect=AssertionError("offline only")):
            result = study.execute()
        self.assertEqual(result["unique_reviews"], 2610)
        self.assertEqual(result["breadth"], dict(wins=48, ties=14, losses=2))
        self.assertEqual([k for k,v in result["checks"].items() if not v], ["authority", "transport"])
        self.assertFalse(result["passed"])
        self.assertGreater(min(result["family"]["omit"].values()), 0)
        self.assertGreater(result["family"]["interval"][0], 0)
        ledger = (study.HERE.parent / "reports/experiments.jsonl").read_text().splitlines()
        record, = [r for r in map(json.loads, ledger) if r["id"] == "V08"]
        self.assertEqual(record["arms"], result["arms"])
        for arm, metrics in result["arms"].items():
            self.assertEqual(metrics["visits"], 1920)
            for k in ("booked","earned","earned_g","informed","walkaways","unearned","hard_no_orders","errors"):
                self.assertEqual(metrics[k], sum(t[arm][k] for t in result["sweeps"].values()))

    def test_stored_breakdowns_and_exceptions(self):
        with patch("subprocess.run", side_effect=AssertionError("offline only")):
            profiles, report = diagnostic.reports()
        self.assertEqual(len(profiles), 384)
        self.assertEqual(profiles, list(map(json.loads, (study.ROOT / "buyers.jsonl").read_text().splitlines())))
        self.assertEqual(report, json.loads((study.ROOT / "diagnostic.json").read_text()))
        self.assertEqual([e["line"] for e in report["exceptions"]], [912,1269,1593])
        for a, m in report["arms"].items():
            self.assertEqual(m["booked_g"], m["earned_g"] + m["excluded_g"])
            self.assertEqual(m["earned_g"], sum(p["arms"][a]["earned_g"] for p in profiles))
            self.assertEqual(m["earned_g"], sum(g[a]["earned_g"] for g in report["exploratory_by_task"].values()))
