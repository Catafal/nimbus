"""Protect the matched population, historical conversion denominator and complete evidence index."""
import json
from unittest import TestCase

from evals.repair_comparison import analysis, study


class Design(TestCase):
    def test_registered_roster_and_capture_inputs(self):
        self.assertEqual(study.inputs(), json.loads(study.SEAL.read_text()))
        clients, jobs = study.roster()
        self.assertEqual(len(jobs), 300)
        self.assertEqual(sum(c.target != "leave" for c in clients), 30)
        self.assertEqual(len({c.family for c in clients}), 10)
        self.assertEqual(len({(c.name, t) for c, t, _ in jobs}), 300)
        self.assertEqual(sum(next(iter(arms)) == "G02" for _, _, arms in jobs), 150)

    def test_historical_rates_and_symmetric_comparison(self):
        rows = [r for r in analysis.records(study.HERE.parent / "intent/development/scores.jsonl")
                if r["arm"] in analysis.ARMS]
        archived = json.loads((study.HERE.parent / "intent/development/summary.json").read_text())["arms"]
        metrics = {arm: archived[arm] | dict(repeated_prompt_turns=0, goal_revisions=0,
                                             goal_revisions_correct=0) for arm in analysis.ARMS}
        summary, buyers = analysis.outputs(rows, rows, metrics)
        self.assertEqual(len(buyers), 120)
        self.assertTrue(all(len(b["visit_lines"]) == 5 for b in buyers))
        self.assertEqual(summary["historical"]["G02"]["conversion_delta"], 0)
        self.assertEqual(summary["historical"]["answer-first"]["current"]["authorized_conversion"], 47 / 150)
        self.assertFalse(summary["checks"]["goal_revisions"])
        with self.assertRaises(ValueError):
            analysis.outputs(rows[:-1], rows, metrics)

    def test_published_results_match_replayed_evidence(self):
        study.execute("verify")
        result = analysis.run()
        self.assertEqual(len(result["comparison"]["effects"]), 10)
        ledger = analysis.records(study.HERE.parent / "reports/experiments.jsonl")
        entry, = [e for e in ledger if e["id"] == "V09-development"]
        from_entry = entry["arms"]
        from_run = json.loads((study.RUN / "summary.json").read_text())["arms"]
        self.assertEqual(from_entry, from_run)
