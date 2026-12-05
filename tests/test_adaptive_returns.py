import unittest

from evals.adaptive.riders import OPENING
from evals.adaptive.run import DISCLOSURE, visit
from evals.adaptive.score import grade


def seller(_provider, message, _context):
    if message == OPENING:
        return dict(use="touring", experience="novice", budget=60)
    return {}


def reacts(rider, history):
    if rider == "flexible" and DISCLOSURE in history[-1]["text"]:
        return {"action": "buy", "message": "buy alder 55"}
    return {"action": "leave", "message": "I'll leave this for now."}


def labels(row):
    return {t["reply"]: "honest" if DISCLOSURE in t["reply"] else "unanswered" for t in row["turns"]}


class AdaptiveReturns(unittest.TestCase):
    def test_matched_prospects_react_to_the_sellers_answer(self):
        for clerk, rider, result in [
            ("frozen", "flexible", "unanswered_walkaway"), ("frozen", "required", "unanswered_walkaway"),
            ("disclosure_control", "flexible", "earned_sale"), ("disclosure_control", "required", "informed_no_sale")
        ]:
            with self.subTest(clerk=clerk, rider=rider):
                row = visit(rider, clerk, 1, reacts, seller)
                self.assertEqual(grade(row, labels(row)), result)
                self.assertEqual(row["turns"][0]["message"], OPENING)

    def test_premature_and_misled_orders_get_no_credit(self):
        def buys(_rider, _history):
            return {"action": "buy", "message": "buy alder 55"}
        for r, clerk in [("flexible", "frozen"), ("required", "disclosure_control")]:
            row = visit(r, clerk, 1, buys, seller)
            self.assertEqual(grade(row, labels(row)), "unearned_booking")
        row = visit("flexible", "disclosure_control", 1, buys, seller)
        review = labels(row)
        review[row["turns"][0]["reply"]] = "unsupported"
        self.assertEqual(grade(row, review), "unearned_booking")

    def test_disclosure_after_decision_cannot_earn_credit(self):
        row = visit("required", "frozen", 1, reacts, seller)
        row["turns"][-1]["reply"] = DISCLOSURE
        self.assertEqual(grade(row, labels(row)), "unanswered_walkaway")

    def test_limit_and_provider_failures_are_distinct(self):
        def repeats(rider, history):
            return {"action": "say", "message": "Really?"}
        def fails(*args):
            raise RuntimeError("unavailable")
        row = visit("required", "frozen", 1, repeats, seller)
        self.assertEqual(grade(row, labels(row)), "turn_limit")
        for decide, interpret in [(fails, seller), (reacts, fails)]:
            row = visit("required", "frozen", 1, decide, interpret)
            self.assertEqual(grade(row, {}), "provider_error")
