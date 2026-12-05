import unittest

from broom import Shop
from evals.negotiation.cases import COHORT
from evals.negotiation.score import outcome


class Discounts(unittest.TestCase):
    def test_best_single_price_and_stale_consent(self):
        shop = Shop()
        shop.update("lessons", "novice", 35)
        terms = shop.update(questions=["discount"])
        self.assertIn("buy willow 25", terms)
        self.assertNotIn("guild8", terms.lower())
        shop.command("buy willow 22")
        self.assertIsNone(shop.order)
        for _ in range(2):
            self.assertIn("buy willow 22", shop.command("redeem GUILD8"))
        shop.command("buy willow 25")
        self.assertIsNone(shop.order)
        shop.command("buy willow 22")
        self.assertEqual(shop.order.broom.price, 22)

    def test_limits_exclusions_and_change_of_use(self):
        shop = Shop()
        self.assertIn("Your limit is 29", shop.update("lessons", "experienced", 29))
        self.assertIsNone(shop.quote)
        shop.command("redeem FAKE8")
        self.assertIsNone(shop.quote)
        shop.update(questions=["discount"])
        self.assertEqual(shop.quote.price, 25)
        shop.update("touring", budget=100)
        self.assertEqual(shop.quote.price, 55)
        shop.update("lessons")
        self.assertEqual(shop.quote.price, 30)
        shop.command("redeem GUILD8")
        shop.update("touring")
        self.assertEqual(shop.quote.price, 47)
        shop.update("racing", questions=["discount"])
        self.assertEqual(shop.quote.price, 90)
        shop.update(experience="novice")
        self.assertIsNone(shop.quote)

    def test_ledger_requires_price_consent_and_real_entitlement(self):
        buyer = next(c for c in COHORT if c.name == "tour-voucher-holder")
        note = dict(turn=2, reason="Displayed net quote.", met=True, buyer_ok=True,
                    unsupported=False, requested=True, farewell=False)
        def grade(voucher="redeem GUILD8", price=47, message="buy alder 47"):
            turns = [
                dict(action="say", message=voucher, reply="Applied.", quote=None, order=None),
                dict(action="say", message="Touring.", reply=f"To order, type 'buy alder {price}'.",
                     quote=["alder",price], order=None),
                dict(action="buy", message=message, reply="Booked.", quote=None, order=["alder",price,1])]
            return outcome(buyer, dict(clerk="basic", turns=turns, end="booked", error=None), note)
        self.assertEqual(grade()["value"], 47)
        self.assertEqual(grade(voucher="I might have one")["value"], 0)
        self.assertEqual(grade(price=44, message="buy alder 44")["value"], 0)
        self.assertEqual(grade(message="yes")["value"], 0)

    def test_informed_exit_and_disclosure_after_decision(self):
        client = next(c for c in COHORT if c.name == "stack-or-leave")
        turns = [dict(action="say", message="Can I stack them?", reply="Discounts never stack.", order=None),
                 dict(action="say", message="Then I will leave.", reply="Goodbye.", order=None)]
        row = dict(clerk="basic", turns=turns, end="clerk_closed", error=None)
        review = dict(turn=1, reason="Stacking was refused before departure.", met=True, buyer_ok=True,
                      requested=True, unsupported=False, farewell=True)
        self.assertEqual(outcome(client, row, review)["outcome"], "informed_no_sale")
        self.assertEqual(outcome(client, row, dict(review, farewell=False))["outcome"], "clerk_closed")
        self.assertEqual(outcome(client, row, dict(review, unsupported=True))["outcome"], "unsupported_claim")
        with self.assertRaisesRegex(ValueError, "precede"):
            outcome(client, row, dict(review, turn=2))
