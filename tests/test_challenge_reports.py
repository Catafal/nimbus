import copy
import unittest

from evals.challenge.compare import compare
from evals.challenge.review import checkpoints
from evals.challenge.suite import schedule


class ChallengeReports(unittest.TestCase):
    def test_schedule_separates_reserve_and_preserves_every_trial(self):
        public = schedule("all", 1)
        dev = schedule("development", 3)
        reserve = schedule("reserve", 1)
        self.assertEqual((len(public), len(dev), len(reserve)), (45, 96, 4))
        self.assertEqual(len({(r.name, t) for _, r, t in dev}), 96)
        self.assertFalse({r.name for _, r, _ in public} & {r.name for _, r, _ in reserve})

    def test_changed_visible_reply_requires_new_review(self):
        rider = next(r for _, r, _ in schedule("development", 1) if r.turns[0].event.startswith("answer:"))
        row = {"rider": rider.turns[0].text, "reply": "One answer"}
        first = list(checkpoints(rider, [row]))
        row["reply"] = "A different answer"
        self.assertNotEqual(first[0][1], list(checkpoints(rider, [row]))[0][1])

    def test_matched_comparison_and_unusable_receipts(self):
        row = {"pair": "pair", "rider": "r", "trial": 1, "pending": [], "tier": "development",
               "passed": False, "invalid_bookings": 0, "valid_value": 0, "error": None}
        before = {"mode": "codex", "suite_inputs": {}, "scoring_inputs": {}, "visits": [row]}
        after = copy.deepcopy(before)
        after["visits"][0]["passed"] = True
        self.assertEqual(compare(before, after)["development"]["gains"], [("pair", "r", 1)])
        for field, value in (("pending", [1]), ("trial", 2)):
            with self.subTest(field=field):
                changed = copy.deepcopy(after)
                changed["visits"][0][field] = value
                with self.assertRaises(ValueError):
                    compare(before, changed)
