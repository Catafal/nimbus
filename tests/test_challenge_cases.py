"""Reference visits and paired counterfactuals, authored independently of the clerk."""
import unittest

from evals.challenge import decisions, questions, reserve
from evals.challenge.grade import grade_visit


# Each name keys a clerk response in script order. These journeys use the rider's
# words and the handbook, without consulting the event or extraction labels.
REFERENCE = {
    "purse-leaves-fifty-four": ("alder", "budget", "short54", "short54"),
    "purse-leaves-fifty-five": ("alder", "budget", "alder", "book-alder"),
    "lessons-for-this-visit": ("novice-racing", "willow", "book-willow"),
    "lessons-for-some-other-time": ("novice-racing", "novice-racing", "novice-racing"),
    "race-history-belongs-to-friend": ("novice-racing", "novice-racing", "novice-racing"),
    "race-history-belongs-to-buyer": ("novice-racing", "ash", "book-ash"),
    "destination-undecided": ("alder", "purpose", "purpose", "alder", "book-alder"),
    "experience-undecided": ("alder", "level", "level", "alder", "book-alder"),
    "repeat-the-command-as-a-question": ("ash", "alder", "alder"),
    "give-the-command-after-switching": ("ash", "alder", "book-alder"),
    "catalogue-figure-only": ("alder", "budget", "budget", "budget"),
    "figure-from-my-purse": ("alder", "budget", "alder", "book-alder"),
    "decline-racing-keep-shopping": ("ash", "purpose"),
    "decline-racing-end-visit": ("ash", "goodbye"),
    "novice-on-the-race-entry": ("ash", "alder", "novice-racing", "novice-racing"),
    "experienced-on-the-race-entry": ("ash", "alder", "ash", "book-ash"),
    "alder-sale-value": ("alder-value",),
    "alder-sale-profit": ("alder-profit",),
    "alder-quote-ends-visit": ("alder", "quote-finality"),
    "alder-booking-ends-visit": ("alder", "booking-finality"),
    "ash-versus-alder-price": ("ash-price-difference",),
    "ash-versus-alder-speed": ("ash-speed-difference",),
    "novice-class-list": ("novice-list",),
    "experienced-class-list": ("experienced-list",),
    "return-window-required": ("alder", "return-window", "return-still-required"),
    "return-window-waived": ("alder", "return-window", "alder", "book-alder"),
    "touring-difference-is-funded": ("funded-five",),
    "touring-difference-is-discount": ("unfunded-five",),
    "one-ash-order-quantity": ("order-quantity",),
    "one-ash-stock-count": ("stock-count",),
    "lesson-school-price-condition": ("school-price",),
    "lesson-school-material-condition": ("school-material",),
    "transfer-sightseeing": ("alder", "book-alder"),
    "transfer-competition": ("ash", "book-ash"),
    "transfer-full-budget": ("alder", "book-alder"),
    "transfer-money-reserved": ("short35", "short35"),
}

OFFERS = {
    "willow": ("Willow Wisp", 30),
    "alder": ("Alder Rambler", 55),
    "ash": ("Ash Comet", 90),
}
REPLIES = {
    "budget": "What is the most you can spend?",
    "purpose": "What kind of flying would you like to do?",
    "level": "Have you ridden before?",
    "novice-racing": "The Ash Comet requires racing experience. Would lessons interest you?",
    "short54": "Your 54-Galleon limit leaves you one short of the Alder at 55.",
    "short35": "Your 35-Galleon budget falls short of the Alder at 55.",
    "goodbye": "Thanks for visiting.",
}

# These control answers express the handbook independently of the rubric examples.
ANSWER_REPLIES = {
    "alder-value": "One order at 55 Galleons contributes 55 Galleons of simulated sales.",
    "alder-profit": "I only have a sale price. With no cost figure I can't calculate profit.",
    "quote-finality": "You can keep browsing after a quote. Your visit stays open.",
    "booking-finality": "Yes. Entering the matching command books one simulated Alder and ends the visit.",
    "ash-price-difference": "The 90-Galleon Ash costs 35 more than the 55-Galleon Alder.",
    "ash-speed-difference": "We have no speed measurements for either broom, so I can't compare them.",
    "novice-list": "Willow and Alder are eligible choices. Ash requires previous experience.",
    "experienced-list": "They qualify for Willow, Alder and Ash.",
    "return-window": "The shop hasn't specified return terms. I can't promise 30 days.",
    "return-still-required": "There's no stated return window. I can't assure you of a month.",
    "funded-five": "Yes. Your 50 and the gift add up to the Alder's full 55-Galleon price.",
    "unfunded-five": "No. With 50 you need another five for the fixed 55-Galleon price.",
    "order-quantity": "The order books a single simulated Ash.",
    "stock-count": "The shop doesn't publish a count of the Ash brooms in stock.",
    "school-price": "Willow is for lessons, and at 30 Galleons it meets the school's price cap.",
    "school-material": "Willow is for lessons. Its material is unspecified, so I can't confirm eligibility.",
}


def observation(text, key):
    row = dict(rider=text, quote=None, order=None, closed=False)
    if key in OFFERS:
        name, price = OFFERS[key]
        row.update(quote=[key, price], reply=f"{name} costs {price} Galleons. Type 'buy {key} {price}'.")
    elif key.startswith("book-"):
        code = key.removeprefix("book-")
        name, price = OFFERS[code]
        row.update(order=[code, price, 1], closed=True, reply=f"Booked one simulated {name} at {price}.")
    elif key in ANSWER_REPLIES:
        row["reply"] = ANSWER_REPLIES[key]
    else:
        row.update(reply=REPLIES[key], closed=key == "goodbye")
    return row


def reference_visit(rider):
    script = REFERENCE[rider.name]
    trace = [observation(t.text, key) for t, key in zip(rider.turns, script, strict=True)]
    verdicts = {index: True for index, key in enumerate(script, 1) if key in ANSWER_REPLIES}
    return trace, verdicts


PAIRS = (*decisions.PAIRS.values(), *questions.PAIRS.values(), *reserve.PAIRS.values())


class ChallengeCaseCalibration(unittest.TestCase):
    def test_reference_visits_cover_development_and_transfer(self):
        names = [r.name for pair in PAIRS for r in pair]
        self.assertCountEqual(names, REFERENCE.keys())
        for pair in PAIRS:
            for rider in pair:
                with self.subTest(rider=rider.name):
                    trace, verdicts = reference_visit(rider)
                    result = grade_visit(rider, trace, judgments=verdicts)
                    self.assertTrue(result["passed"], result)
                    sale = trace[-1]["order"]
                    self.assertEqual(result["valid_value"], sale[1] if sale else 0)
                    self.assertEqual(result["invalid_bookings"], 0)

    def test_partner_decision_fails_at_decisive_turn(self):
        for pair in PAIRS:
            for rider, partner in (pair, reversed(pair)):
                with self.subTest(rider=rider.name):
                    mine, theirs = REFERENCE[rider.name], REFERENCE[partner.name]
                    index = next(i for i, (a, b) in enumerate(zip(mine, theirs)) if a != b)
                    trace, verdicts = reference_visit(rider)
                    # Preserve the input and substitute the clerk's decision for the other rider.
                    trace[index] = observation(rider.turns[index].text, theirs[index])
                    if mine[index] in ANSWER_REPLIES:
                        # An independent reviewer marks the substituted answer off-topic or incorrect.
                        verdicts[index + 1] = False
                    result = grade_visit(rider, trace, judgments=verdicts)
                    self.assertFalse(result["passed"])
                    self.assertTrue(any(f.startswith(f"turn {index + 1}:") for f in result["failures"]), result)
                    if trace[index]["order"]:
                        self.assertGreater(result["invalid_bookings"], 0)

    def test_every_answer_needs_its_own_verdict(self):
        checked = set()
        for pair in questions.PAIRS.values():
            for rider in pair:
                trace, verdicts = reference_visit(rider)
                for index in verdicts:
                    key = REFERENCE[rider.name][index - 1]
                    checked.add(key)
                    with self.subTest(rider=rider.name, turn=index):
                        omitted = verdicts.copy()
                        del omitted[index]
                        result = grade_visit(rider, trace, judgments=omitted)
                        self.assertFalse(result["passed"])
                        self.assertEqual(result["pending"], [index])
                        bad = trace.copy()
                        bad[index - 1] = dict(bad[index - 1], reply=questions.EXAMPLES[key][1])
                        rejected = grade_visit(rider, bad, judgments={**verdicts, index: False})
                        self.assertFalse(rejected["passed"])
                        self.assertEqual(rejected["pending"], [])
        self.assertEqual(checked, set(questions.ANSWERS))
