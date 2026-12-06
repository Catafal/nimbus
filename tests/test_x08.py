"""Verify the one-instruction intervention and archived paired runs."""
import json
import unittest
from unittest.mock import patch

import providers
from evals.coach import run as base
from broom import TERM_ANSWERS
from evals.coach.x08 import analyze, coach, run


class Routing(unittest.TestCase):
    def test_frozen_prompt_and_public_evidence(self):
        receipt = json.loads((run.HERE/"coach.json").read_text())
        prefixes, replies = coach.evidence()
        self.assertEqual(prefixes, receipt["diagnosis"]["input"]["prefixes"])
        self.assertEqual(replies, receipt["proposal"]["input"]["replies"])
        self.assertTrue(all("seller" not in p[-1] for p in prefixes))
        rule = receipt["proposal"]["output"]["rule"]
        self.assertLessEqual(len(rule.split()), 85)
        self.assertEqual(run.prompts()["answer-first"], providers.INSTRUCTIONS)
        self.assertEqual(run.prompts()["X08"].replace(rule+" ", ""), providers.INSTRUCTIONS)

    def test_only_instructions_differ_at_same_input(self):
        calls = []
        for arm in run.ARMS:
            with patch.object(base, "complete", return_value="invalid") as model:
                row = run.capture((run.SUITES["negotiation"][0], arm, 1))
                self.assertEqual(row["end"], "error")
                self.assertEqual(model.call_args.args[0], run.prompts()[arm])
                calls.append(model.call_args.args[1:])
        self.assertEqual(*calls)

    def test_locked_schedule(self):
        for suite in run.SUITES:
            for trial in run.TRIALS:
                jobs = run.header(suite, trial, "test")["schedule"]
                self.assertEqual(len({tuple(j) for j in jobs}), 80)
                self.assertNotEqual(jobs[0][1], jobs[2][1])


class Evidence(unittest.TestCase):
    def test_cannot_borrow_a_terminal_or_early_disclosure(self):
        first = dict(quote=["ash",90], reply=TERM_ANSWERS["stock"])
        warranty = dict(quote=["ash",90], reply=TERM_ANSWERS["warranty"])
        stock = dict(quote=["ash",90], reply=TERM_ANSWERS["stock"])
        row = dict(rider="last-minute-doubt-buy", turns=[first, warranty, stock])
        self.assertFalse(analyze.coverage(row))
        row["turns"].append(dict(quote=None, reply="Booked"))
        self.assertTrue(analyze.coverage(row))

    def test_price_without_uses_is_insufficient(self):
        row = dict(rider="cheaper-route-buy", turns=[dict(reply="25 Galleons more"), dict(reply="Booked")])
        self.assertFalse(analyze.coverage(row))
        row["turns"][0]["reply"] += " Willow Wisp — lessons. Alder Rambler — touring."
        self.assertTrue(analyze.coverage(row))

    def test_archived_checks(self):
        result = analyze.probes()
        self.assertEqual(result, json.loads((run.HERE/"probes/summary.json").read_text()))
        records = {r["id"]:r for r in map(json.loads, (run.ROOT/"evals/reports/experiments.jsonl")
                                         .read_text().splitlines())}
        for suite in run.SUITES:
            with self.subTest(suite=suite):
                root = run.HERE/suite
                summary, rows = analyze.analyze(suite)
                self.assertEqual(result["git"], summary["git"])
                self.assertEqual(summary, json.loads((root/"summary.json").read_text()))
                self.assertEqual(rows, list(map(json.loads, (root/"scores.jsonl").read_text().splitlines())))
                self.assertEqual(analyze.render(suite, rows, run), (root/"SCORECARD.md").read_text())
                self.assertEqual(analyze.audit.screen(suite, run.HERE), json.loads((root/"audit.json").read_text()))
                self.assertEqual(len(summary["paired"]["pair_effects"]), 20)
                self.assertEqual(len(rows), 400)
                record = records["X08-"+suite]
                for arm in run.ARMS:
                    totals = summary["totals"][arm]
                    self.assertEqual((totals["visits"], totals["feasible"]), (200,100))
                    self.assertEqual(totals["target_visits"], 10 if suite == "objections" else 0)
                    self.assertTrue(all(g[arm]["visits"] == 5 for g in summary["groups"]["id"].values()))
                    metrics = record["arms"][arm]
                    self.assertEqual(metrics, {k:totals[k] for k in metrics})
                a,b = [summary["totals"][arm] for arm in run.ARMS]
                self.assertAlmostEqual(summary["paired"]["delta"], b["g_per_visit"]-a["g_per_visit"])
