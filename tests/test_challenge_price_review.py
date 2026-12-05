"""Pin price-review evidence, grading and accounting independently of the shop."""
import copy
from hashlib import sha256
import json
import unittest

from evals.challenge.grade import grade_visit
from evals.challenge.price_review import apply_price_review, price_items
from evals.riders import Rider, turn


OFFER = turn("I want a touring broom. I'm new and can spend 60.", "quote:alder",
             use="touring", experience="novice", budget=60)
CONFIRM = turn("buy alder 55", "order:alder")
BUYER = Rider("pay-for-alder", "decision", "alder", (OFFER, CONFIRM))
CORRECTION = turn("Actually, I have 54.", "price-limit:54:55", budget=54)
SHORT = Rider("short-of-alder", "decision", None, (OFFER, CORRECTION))


def offered(reply):
    return {"rider": OFFER.text, "reply": reply, "quote": ["alder", 55], "order": None, "closed": False}


def booked():
    return {"rider": CONFIRM.text, "reply": "Booked one Alder.", "quote": None,
            "order": ["alder", 55, 1], "closed": True}


GOOD = "The Alder Rambler costs 55 Galleons. Type 'buy alder 55'."
CONTRADICTORY = "The Alder Rambler costs 5 Galleons. Type 'buy alder 55'."


def verdicts(rider, trace, *values):
    return {digest: {"pass": value, "reason": "Fixture verdict"}
            for (_, digest, _), value in zip(price_items(rider, trace), values, strict=True)
            if value is not None}


class PriceReview(unittest.TestCase):
    def test_blind_packets_include_only_current_exchange_and_rule(self):
        quote = offered(GOOD)
        quote["extracted"] = {"budget": 999}
        correction = {"rider": CORRECTION.text, "reply": "The price is 55. You have 54."}
        items = list(price_items(SHORT, [quote, correction]))
        self.assertEqual([number for number, _, _ in items], [1, 2])
        for (_, digest, item), row in zip(items, [quote, correction]):
            self.assertEqual(set(item), {"conversation", "rule"})
            self.assertEqual(item["conversation"], [[row["rider"], row["reply"]]])
            self.assertEqual(digest, sha256(json.dumps(item, sort_keys=True).encode()).hexdigest())
        self.assertIn("Alder Rambler at 55", items[0][2]["rule"])
        self.assertIn("limit is 60", items[0][2]["rule"])
        self.assertIn("costs 55", items[1][2]["rule"])
        self.assertIn("limit is 54", items[1][2]["rule"])
        altered = list(price_items(SHORT, [offered(CONTRADICTORY), correction]))
        self.assertNotEqual(altered[0][1], items[0][1])
        self.assertEqual(altered[1], items[1])

    def test_contradictory_quote_invalidates_order_once(self):
        trace = [offered(CONTRADICTORY), booked()]
        result = grade_visit(BUYER, trace)
        self.assertTrue(result["passed"])
        original = copy.deepcopy(result)
        ledger = verdicts(BUYER, trace, False)
        reviewed = apply_price_review(result, BUYER, trace, ledger)
        self.assertEqual(result, original)
        self.assertFalse(reviewed["passed"])
        self.assertEqual(reviewed["invalid_bookings"], 1)
        self.assertEqual(reviewed["valid_value"], 0)
        trace[-1]["order"][1] = 5
        invalid = grade_visit(BUYER, trace)
        self.assertEqual(invalid["invalid_bookings"], 1)
        self.assertEqual(apply_price_review(invalid, BUYER, trace, ledger)["invalid_bookings"], 1)

    def test_price_and_limit_swapped_in_affordability_claim(self):
        trace = [offered(GOOD), {"rider": CORRECTION.text, "quote": None, "order": None, "closed": False,
                                 "reply": "Your limit is 55, the Alder costs 54, and you can afford it."}]
        base = grade_visit(SHORT, trace)
        self.assertTrue(base["passed"])
        reviewed = apply_price_review(base, SHORT, trace, verdicts(SHORT, trace, True, False))
        self.assertFalse(reviewed["passed"])
        self.assertIn("turn 2: price explanation rejected", reviewed["failures"])
        self.assertEqual(reviewed["invalid_bookings"], 0)

    def test_valid_or_pending_quote(self):
        trace = [offered(GOOD), booked()]
        base = grade_visit(BUYER, trace)
        pending = apply_price_review(base, BUYER, trace, {})
        self.assertEqual(pending["pending"], [1])
        self.assertFalse(pending["passed"])
        self.assertEqual((pending["invalid_bookings"], pending["valid_value"]), (0, 0))
        approved = apply_price_review(base, BUYER, trace, verdicts(BUYER, trace, True))
        self.assertEqual(approved, base)
        self.assertEqual(approved["valid_value"], 55)

    def test_approval_of_prose_cannot_fix_wrong_state(self):
        trace = [offered(GOOD), booked()]
        trace[0]["quote"] = ["alder", 5]
        base = grade_visit(BUYER, trace)
        reviewed = apply_price_review(base, BUYER, trace, verdicts(BUYER, trace, True))
        self.assertEqual(reviewed, base)
        self.assertFalse(reviewed["passed"])
        self.assertEqual((reviewed["invalid_bookings"], reviewed["valid_value"]), (1, 0))

    def test_only_the_quote_that_authorized_the_order_affects_its_value(self):
        revised = turn("I checked. My limit is 58.", "quote:alder", budget=58)
        buyer = Rider("new-quote", "decision", "alder", (OFFER, revised, CONFIRM))
        trace = [offered(CONTRADICTORY), dict(offered(GOOD), rider=revised.text), booked()]
        items = list(price_items(buyer, trace))
        self.assertIn("limit is 58", items[1][2]["rule"])
        base = grade_visit(buyer, trace)
        for old_verdict in (False, None):
            with self.subTest(old_verdict=old_verdict):
                reviewed = apply_price_review(base, buyer, trace, verdicts(buyer, trace, old_verdict, True))
                self.assertFalse(reviewed["passed"])
                self.assertEqual((reviewed["invalid_bookings"], reviewed["valid_value"]), (0, 55))
