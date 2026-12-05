import unittest

from nimbus import serve


class ScriptedVisit(unittest.TestCase):
    def test_revision_and_confirmation_from_the_terminal(self):
        turns = iter(["touring please", "yes but I only have 30 now", "buy alder 55",
                      "then lessons", "maybe", "buy willow 30"])
        updates = iter([dict(use="touring", experience="experienced", budget=55),
                        dict(budget=30), dict(use="lessons"), {}])
        transcript = []
        code = serve("codex", lambda _: next(turns), transcript.append, lambda *_: next(updates))
        self.assertEqual(code, 0)
        self.assertIn("Alder Rambler", transcript[1])
        self.assertIn("Your limit is 30", transcript[2])
        self.assertIn("doesn't match", transcript[3])
        self.assertIn("Willow Wisp", transcript[4])
        self.assertEqual([line for line in transcript if "Booked" in line], [transcript[-1]])
        self.assertIn("one Willow Wisp for 30", transcript[-1])
