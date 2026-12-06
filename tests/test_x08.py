"""Verify the one-instruction intervention and archived paired runs."""
import json
import unittest
from unittest.mock import patch

import providers
from evals.coach import run as base
from evals.coach.x08 import coach, run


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
