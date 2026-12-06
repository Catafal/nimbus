import json
import unittest
from unittest.mock import patch

from evals.coach import run as model
from evals.validation import branch, run
from evals.validation.rules import missing, violations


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


class EvidenceRules(unittest.TestCase):
    def test_ordered_disclosure(self):
        turns = [
            dict(reply=r, quote=None)
            for r in (
                run.seller.GUIDE,
                "That voucher is not valid.",
                "Guild voucher applied for this visit.",
                "Done",
            )
        ]
        self.assertFalse(missing(turns, ["guide", "invalid", "redeemed"]))
        self.assertTrue(missing(turns, ["redeemed", "invalid"]))
        self.assertTrue(missing(turns[:-1], ["redeemed"]))
        self.assertTrue(missing(turns, ["no-guidance"]))

    def test_information_does_not_discount(self):
        facts = dict(use="lessons", experience="novice", budget=35, questions=["voucher_info"])
        row = dict(
            turns=[
                dict(message="Can I use a voucher?", reply=run.seller.GUIDE, quote=["willow", 22], order=None)
            ],
            extractions=[dict(validated=facts)],
        )
        self.assertIn("unauthorized quote", violations(row, {"requested": False}))
        row["turns"][0]["quote"] = ["willow", 30]
        self.assertEqual(violations(row, {"requested": False}), [])
