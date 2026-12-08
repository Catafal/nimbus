"""V08 registration, independent panels, paired totals and decision checks."""
from collections import Counter
import json
import unittest
from unittest.mock import patch

from evals.confirm import panel, power, study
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
