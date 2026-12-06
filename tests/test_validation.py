import json
import unittest
from unittest.mock import patch

from evals.coach import run as model
from evals.validation import branch, run


class Branching(unittest.TestCase):
    def test_delayed(self):
        opening = dict(
            use="touring",
            experience="experienced",
            budget=55,
            questions=[],
            about=[],
            clear=[],
            decline=False,
        )
        later = dict(opening, use=None, experience=None, budget=None)
        question = dict(action="say", message="Can I use a voucher?")
        exit_move = dict(action="leave", message="No thanks")
        with (
            patch.object(
                model, "complete", side_effect=[json.dumps(x) for x in (opening, later, later)]
            ) as calls,
            patch.object(
                run.seller, "decide_with_preference", side_effect=[question, exit_move, exit_move]
            ) as buyer,
        ):
            pair = branch.capture((run.calibration()[-1], 1, True, True))
        self.assertEqual(pair["split"], {"index": 1, "turn": 2})
        self.assertEqual((calls.call_count, buyer.call_count), (3, 3))
        pair["arms"]["sham"]["turns"][0]["reply"] = "changed"
        with self.assertRaises(ValueError):
            branch.verify(pair)

    def test_negative(self):
        with patch.object(model, "complete", return_value="invalid") as calls:
            pair = branch.capture((run.calibration()[0], 1, False, False))
        self.assertIsNone(pair["split"])
        self.assertEqual(calls.call_count, 1)
        self.assertEqual(pair["arms"]["X09"]["end"], "error")
