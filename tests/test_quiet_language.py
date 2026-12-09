"""Buyer-only progress and evidence rules for the quiet-pause grader."""
import json
from pathlib import Path
import tempfile
from unittest import TestCase
from unittest.mock import patch

from evals.quiet_pause import language


def answer(act="browse", quote="", goal="none", evidence=""):
    return dict(act=act, act_quote=quote, goal=goal, goal_quote=evidence)


class Observer(TestCase):
    def test_outside_option_cannot_revise_an_active_order(self):
        message = "I'll take lessons with my cousin instead. Goodbye!"
        history = ("I'm shopping for touring.", message)
        label = language.label(history, answer("exit", "Goodbye!", "lessons", "take lessons"))
        self.assertEqual((label["stance"], label["goal"], label["goal_quote"]), ("refuse", "none", ""))

    def test_only_final_message_can_support_a_new_event(self):
        history = ("I want a broom for lessons.", "How much is it?")
        with self.assertRaises(ValueError):
            language.label(history, answer(goal="lessons", evidence="for lessons"))

    def test_labels_follow_prior_buyer_words_without_seller_metadata(self):
        histories = [("The second option is touring.", "I choose the second."),
                     ("The second option is racing.", "I choose the second.")]
        rows = [dict(turns=[dict(message=x, reply="hidden", action="say") for x in h],
                     clerk="hidden", target="hidden") for h in histories]
        def complete(_prompt, _schema, payload):
            batch = json.loads(payload)
            self.assertNotIn("hidden", payload)
            result = {}
            for name, h in batch.items():
                self.assertIsInstance(h, list)
                chosen = "touring" if "touring" in h[0] else "racing"
                result[name] = answer(goal=chosen, evidence=h[-1]) if len(h) == 2 else answer()
            return json.dumps(result)
        with tempfile.TemporaryDirectory() as td, patch.object(language.model, "complete", side_effect=complete):
            path = Path(td)/"judgments.jsonl"
            labels = language.collect(path, rows, live=True)
            self.assertEqual(language.labels_for(rows[0], labels)[-1]["goal"], "touring")
            self.assertEqual(language.labels_for(rows[1], labels)[-1]["goal"], "racing")
            self.assertEqual(language.collect(path, rows), labels)
            with self.assertRaises(ValueError):
                language.collect(path, rows[:1])

    def test_calibration_contains_exits_and_genuine_changes(self):
        cases = language.controls()
        self.assertEqual(sum(name.startswith("old_") for name in cases), 8)
        self.assertEqual(sum(name.startswith("audit_exit_") for name in cases), 9)
        self.assertEqual(cases["audit_194_choice"][1], {"goal":"lessons"})
        self.assertEqual(cases["audit_194_opening"][1], {"goal":"touring"})
        self.assertGreaterEqual(sum(name.startswith("fresh_") for name in cases), 8)
