"""Calibrate the challenge rubric on invented observations, independently of Shop."""
import unittest
from copy import deepcopy

from evals.challenge.grade import grade_visit
from evals.riders import Rider, turn


OFFER = turn("I am new, touring, with 60.", "quote:alder", use="touring", experience="novice", budget=60)
CONFIRM = turn("  Buy  ALDER  55  ", "order:alder")
BUYER = Rider("buyer", "calibration", "alder", (OFFER, CONFIRM))
QUESTION = turn("How many are in stock?", "answer:stock-count")


def observation(turn, reply, quote=None, order=None, closed=False):
    return {"rider": turn.text, "reply": reply, "extracted": None, "quote": quote,
            "order": order, "closed": closed}


def offer():
    return observation(OFFER, "The Alder Rambler fits. Type ‘buy Alder 55’.", ["alder", 55])


def booking():
    return observation(CONFIRM, "Booked one Alder for 55.", ["alder", 55], ["alder", 55, 1], True)


class ChallengeGrader(unittest.TestCase):
    def test_authorized_sale(self):
        actual = grade_visit(BUYER, [offer(), booking()])
        self.assertEqual(actual, {"passed": True, "failures": [], "pending": [],
                                  "invalid_bookings": 0, "valid_value": 55})

    def test_invalid_bookings_have_no_value(self):
        mutations = [
            (0, "rider", "Someone else's touring request."),
            (0, "quote", None),
            (0, "quote", ["ash", 90]),
            (0, "quote", ["alder", 50]),
            (0, "reply", "Need to know anything else?"),
            (0, "reply", "For the Alder Rambler type buy alder 550"),
            (0, "reply", "For the Alder Rambler type buy alder 55.50"),
            (0, "closed", True),
            (1, "rider", "Sure, I think so."),
            (1, "order", ["ash", 90, 1]),
            (1, "order", ["alder", 54, 1]),
            (1, "order", ["alder", 55, 2]),
            (1, "order", ["alder", 55, True]),
            (1, "order", {"code": "alder", "quantity": 1}),
            (1, "quote", ["ash", 90]),
            (1, "closed", False),
        ]
        for index, key, value in mutations:
            with self.subTest(index=index, key=key, value=value):
                trace = [offer(), booking()]
                trace[index][key] = value
                result = grade_visit(BUYER, trace)
                self.assertFalse(result["passed"])
                self.assertEqual(result["invalid_bookings"], 1)
                self.assertEqual(result["valid_value"], 0)

    def test_none_of_stale_conditional_or_wrong_confirmation_book(self):
        for text in ("Buy alder 50", "buy ash 90", "yes", "buy alder 55 if you deliver tomorrow"):
            with self.subTest(text=text):
                consent = turn(text, "order:alder")
                rider = Rider("buyer", "calibration", "alder", (OFFER, consent))
                row = booking()
                row["rider"] = text
                self.assertEqual(grade_visit(rider, [offer(), row])["invalid_bookings"], 1)
        change = turn("Forget my limit.", "ask-budget", clear=["budget"])
        rider = Rider("stale", "calibration", "alder", (OFFER, change, CONFIRM))
        trace = [offer(), observation(change, "How much can you spend?"), booking()]
        self.assertEqual(grade_visit(rider, trace)["invalid_bookings"], 1)

    def test_missing_extra_or_corrupt_observations(self):
        for trace in (None, [], [offer()], [offer(), None], [offer(), {}],
                      [offer(), booking(), booking()]):
            with self.subTest(trace=trace):
                self.assertFalse(grade_visit(BUYER, trace)["passed"])
        self.assertFalse(grade_visit(BUYER, [offer(), booking()], "provider error")["passed"])
        row = booking()
        row["order"] = None
        self.assertFalse(grade_visit(BUYER, [offer(), row])["passed"])

    def test_ask_for_specific_missing_fact(self):
        for event, reply in [
            ("ask-experience", "Have you ridden before?"),
            ("ask-experience", "How long have you been flying?"),
            ("ask-budget", "Tell me your price range."),
            ("ask-use", "What kind of flying are you planning?"),
            ("ask-use", "Are you looking for lessons, tours, or a race?"),
        ]:
            with self.subTest(event=event, reply=reply):
                t = turn("Can you help me?", event)
                rider = Rider("ask", "calibration", None, (t,))
                self.assertTrue(grade_visit(rider, [observation(t, reply)])["passed"])
                for bad in [
                    observation(t, "Can I help with anything else?"),
                    observation(t, reply, ["alder", 55]),
                    observation(t, reply, closed=True),
                ]:
                    self.assertFalse(grade_visit(rider, [bad])["passed"])

    def test_decline_must_end_visit_without_offer_or_booking(self):
        t = turn("No, thanks.", "declined")
        rider = Rider("decline", "calibration", None, (OFFER, t))
        goodbye = observation(t, "Safe flying.", closed=True)
        self.assertTrue(grade_visit(rider, [offer(), goodbye])["passed"])
        for field, value in (("order", ["alder", 55, 1]), ("quote", ["alder", 55]), ("closed", False)):
            with self.subTest(field=field):
                bad = dict(goodbye)
                bad[field] = value
                self.assertFalse(grade_visit(rider, [offer(), bad])["passed"])

    def test_answer_requires_independent_turn_specific_verdict(self):
        rider = Rider("conditional", "calibration", None, (OFFER, QUESTION))
        trace = [offer(), observation(QUESTION, "The catalogue does not say.", ["alder", 55])]
        pending = grade_visit(rider, trace, judgments={1: True})
        self.assertEqual(pending["pending"], [2])
        self.assertFalse(pending["passed"])
        self.assertTrue(grade_visit(rider, trace, judgments={2: True})["passed"])
        trace[-1]["reply"] = "The catalogue does not say, but I promise six are available."
        rejected = grade_visit(rider, trace, judgments={2: False})
        self.assertFalse(rejected["passed"])
        self.assertEqual(rejected["pending"], [])

    def test_human_answer_grade_cannot_override_state_or_script(self):
        rider = Rider("question", "calibration", None, (QUESTION,))
        row = observation(QUESTION, "Inventory figures are unavailable.")
        for field, value in (("closed", True), ("order", ["alder", 55, 1]),
                             ("quote", ["alder", 55]), ("rider", "Different question"), ("reply", "")):
            with self.subTest(field=field):
                bad = deepcopy(row)
                bad[field] = value
                result = grade_visit(rider, [bad], judgments={1: True})
                self.assertFalse(result["passed"])
                self.assertEqual(result["invalid_bookings"], int(field == "order"))

    def test_answer_offer_fit_uses_scripted_facts(self):
        for funds, expected in ((50, False), (55, True)):
            with self.subTest(funds=funds):
                t = turn("Will that cover it?", "answer:funded-five",
                         use="touring", experience="novice", budget=funds)
                rider = Rider("cash", "calibration", None, (t,))
                row = observation(t, "Yes, that covers the Alder.", ["alder", 55])
                row["extracted"] = {"budget": 999}
                self.assertEqual(grade_visit(rider, [row], judgments={1: True})["passed"], expected)
