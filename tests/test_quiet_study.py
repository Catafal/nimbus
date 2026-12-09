"""Verify the sealed sample, coverage and published commercial evidence together."""
import json
from unittest import TestCase

from evals.quiet_pause import study
from evals.repair_comparison import analysis


class QuietStudy(TestCase):
    def test_registered_comparison_replays(self):
        with (study.RUN / "visits.jsonl").open() as receipts:
            header = json.loads(next(receipts))
        self.assertEqual(header, json.loads((study.HERE / "registration.json").read_text()))
        study.execute("verify")
        rows = analysis.records(study.RUN / "scores.jsonl")
        self.assertEqual(len(rows), 600)
        self.assertEqual(analysis.keys(rows), analysis.keys(analysis.records(study.V09 / "scores.jsonl")))
        metrics = json.loads((study.RUN / "summary.json").read_text())["arms"]
        for arm in metrics.values():
            self.assertEqual((arm["visits"], arm["feasible"]), (300, 150))
        entry, = [e for e in analysis.records(study.HERE.parent / "reports/experiments.jsonl")
                  if e["id"] == "V10-development"]
        self.assertEqual(entry["arms"], metrics)
