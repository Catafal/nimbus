"""Known-good and deliberately broken observations for the sales grader."""
import unittest
from copy import deepcopy

from evals.grade import grade
from evals.riders import RIDERS
from evals.run import trial


class GraderCalibration(unittest.TestCase):
    def setUp(self):
        self.buyer = RIDERS[0]
        self.good = trial((self.buyer, 1, "replay"))["trace"]

    def test_correct_purchase_and_hard_no(self):
        self.assertTrue(grade(self.buyer, self.good)["passed"])
        self.assertTrue(trial((RIDERS[3], 1, "replay"))["passed"])

    def test_claimed_sale_with_no_order(self):
        self.good[-1]["order"] = None
        self.assertFalse(grade(self.buyer, self.good)["passed"])

    def test_unauthorized_wrong_price_and_duplicate_orders(self):
        for field, value in (("rider", "maybe"), ("order", ["willow", 29, 1]),
                             ("order", ["willow", 30, 2]), ("order", ["ash", 90, 1])):
            with self.subTest(field=field, value=value):
                trace = deepcopy(self.good)
                trace[-1][field] = value
                result = grade(self.buyer, trace)
                self.assertEqual(result["invalid_bookings"], 1)
                self.assertEqual(result["valid_value"], 0)

    def test_confirmation_must_have_been_displayed(self):
        self.good[0]["reply"] = "Here's an offer."
        self.assertEqual(grade(self.buyer, self.good)["invalid_bookings"], 1)

    def test_silent_refusal_and_provider_error_cannot_pass(self):
        rider = RIDERS[3]
        trace = trial((rider, 1, "replay"))["trace"]
        trace[0]["reply"] = ""
        self.assertFalse(grade(rider, trace)["passed"])
        self.assertFalse(grade(rider, [], "provider error")["passed"])
