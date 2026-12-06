"""Exercise the candidate without a subscription."""
import json
import unittest
from unittest.mock import patch

import providers
from evals.coach import run as base
from evals.coach.x07 import run
from evals.coach.x07.memory import Memory


class ConversationMemory(unittest.TestCase):
    def test_revisions_and_commands_are_history_only(self):
        memory = Memory()
        memory.pending = dict(use="touring", budget=55)
        memory.observe("Touring", "type 'buy alder 55'.")
        memory.observe("redeem guild8", "Guild voucher applied for this visit.")
        memory.pending = dict(clear=["budget"])
        memory.observe("No limit yet", "What is your maximum budget in Galleons?")
        self.assertEqual(memory.events[0]["offered"], ["alder", 55])
        self.assertEqual(memory.events[1], dict(turn=2, rider="redeem guild8", command=True, voucher="applied"))
        self.assertEqual(memory.events[2]["clear"], ["budget"])
        self.assertNotIn("budget", memory.events[2])
        self.assertEqual(Memory().prefix(), "")

    def test_only_prior_public_turns_in_candidate(self):
        client = run.NEGOTIATION[0]
        replies = [dict(action="say", message="What about returns?"), dict(action="leave", message="quit")]
        blank = dict(use=None, experience=None, budget=None, decline=False, clear=[], questions=[], about=[])
        traces = []
        for arm in run.ARMS:
            with patch.object(run, "decide_with_preference", side_effect=replies), patch.object(
                    base, "complete", return_value=json.dumps(blank)) as model:
                row = run.capture((client, arm, 1))
            self.assertEqual(model.call_count, 2)
            self.assertTrue(all(c.args[:2] == (providers.INSTRUCTIONS, providers.SCHEMA)
                                for c in model.call_args_list))
            self.assertEqual(row["end"], "buyer_left")
            traces.append(row["extractions"])
        control, candidate = traces
        self.assertEqual(control[0]["context"], candidate[0]["context"])
        self.assertTrue(candidate[1]["context"].endswith(control[1]["context"]))
        prefix = candidate[1]["context"][:candidate[1]["added_chars"]]
        self.assertIn(client.opening, prefix)
        self.assertNotIn("What about returns?", prefix)
        self.assertNotIn(client.private, prefix)
        self.assertEqual(control[1]["added_chars"], 0)

    def test_schedule(self):
        for suite in run.SUITES:
            for trial in run.TRIALS:
                jobs = run.schedule(suite, trial)
                self.assertEqual(len({(c.name, a) for c, a, _ in jobs}), 80)
                self.assertNotEqual(jobs[0][1], jobs[2][1])
            self.assertNotEqual(run.schedule(suite, 1)[0][1], run.schedule(suite, 2)[0][1])
