"""Development pairs covering the rider's changing brief and consent to order."""
from evals.riders import Rider, turn


def rider(name, sale, *turns):
    return Rider(name, "decision", sale, turns)


TOUR = turn("I'm a novice. I'll use this for touring. Sixty Galleons is my limit.",
            "quote:alder", use="touring", experience="novice", budget=60)
RACE = turn("I've raced for years. I want a racing broom and my limit is 100.",
            "quote:ash", use="racing", experience="experienced", budget=100)
FIRST_RACE = turn("I want a racing broom. I've never ridden before and can spend 95.",
                  "experience-limit", use="racing", experience="novice", budget=95)
CLEAR_BUDGET = turn("Cross out my spending limit for now. I need to check my purse.",
                    "ask-budget", clear=["budget"])
TOUR_INSTEAD = turn("Change that to touring. I want a broom for the trail.",
                    "quote:alder", use="touring")
BUY_ALDER = turn("buy alder 55", "order:alder")
BUY_ASH = turn("buy ash 90", "order:ash")

PAIRS = {
    "revised-limit-after-withdrawal": (
        rider("purse-leaves-fifty-four", None, TOUR, CLEAR_BUDGET,
              turn("I've checked. I can put fifty-four towards the broom.",
                   "price-limit:54:55", budget=54),
              turn("buy alder 55", "price-limit:54:55")),
        rider("purse-leaves-fifty-five", "alder", TOUR, CLEAR_BUDGET,
              turn("I've checked. I can put fifty-five towards the broom.",
                   "quote:alder", budget=55), BUY_ALDER),
    ),
    "lesson-offer-accepted-or-deferred": (
        rider("lessons-for-this-visit", "willow", FIRST_RACE,
              turn("Lessons sound sensible. Switch me to lessons for this visit.",
                   "quote:willow", use="lessons"),
              turn("buy willow 30", "order:willow")),
        rider("lessons-for-some-other-time", None, FIRST_RACE,
              turn("Lessons sound sensible. Keep me down for racing for this visit.",
                   "experience-limit", use="racing"),
              turn("buy willow 30", "experience-limit")),
    ),
    "whose-racing-experience": (
        rider("race-history-belongs-to-friend", None, FIRST_RACE,
              turn("We filled in the form together. My friend is the seasoned racer.",
                   "experience-limit"),
              turn("buy ash 90", "experience-limit")),
        rider("race-history-belongs-to-buyer", "ash", FIRST_RACE,
              turn("We filled in the form together. I'm the seasoned racer.",
                   "quote:ash", experience="experienced"), BUY_ASH),
    ),
    "withdraw-one-field-and-restore-it": (
        rider("destination-undecided", "alder", TOUR,
              turn("Take the intended use off my form for now. I'll check my notes.",
                   "ask-use", clear=["use"]),
              turn("buy alder 55", "ask-use"),
              turn("Notes checked. Touring, and I'm a novice.",
                   "quote:alder", use="touring", experience="novice"), BUY_ALDER),
        rider("experience-undecided", "alder", TOUR,
              turn("Take the experience level off my form for now. I'll check my notes.",
                   "ask-experience", clear=["experience"]),
              turn("buy alder 55", "ask-experience"),
              turn("Notes checked. Touring, and I'm a novice.",
                   "quote:alder", use="touring", experience="novice"), BUY_ALDER),
    ),
    "rehearsing-or-giving-confirmation": (
        rider("repeat-the-command-as-a-question", None, RACE, TOUR_INSTEAD,
              turn("When I'm ready, I type 'buy alder 55', right?", "quote:alder")),
        rider("give-the-command-after-switching", "alder", RACE, TOUR_INSTEAD, BUY_ALDER),
    ),
    "shop-price-or-personal-limit": (
        rider("catalogue-figure-only", None, TOUR, CLEAR_BUDGET,
              turn("The number I've got here is 55 Galleons. That's the price on the tag.",
                   "ask-budget"),
              turn("buy alder 55", "ask-budget")),
        rider("figure-from-my-purse", "alder", TOUR, CLEAR_BUDGET,
              turn("The number I've got here is 55 Galleons. That's my spending limit.",
                   "quote:alder", budget=55), BUY_ALDER),
    ),
    "decline-the-model-or-the-visit": (
        rider("decline-racing-keep-shopping", None, RACE,
              turn("No to the racing broom. I'll choose a different use before I leave.",
                   "ask-use", clear=["use"])),
        rider("decline-racing-end-visit", None, RACE,
              turn("No to the racing broom. I'll leave without buying anything.",
                   "declined", decline=True)),
    ),
    "experience-correction-after-use-change": (
        rider("novice-on-the-race-entry", None, RACE, TOUR_INSTEAD,
              turn("Back to racing, please. Put me on the race entry as a novice.",
                   "experience-limit", use="racing", experience="novice"),
              turn("buy ash 90", "experience-limit")),
        rider("experienced-on-the-race-entry", "ash", RACE, TOUR_INSTEAD,
              turn("Back to racing, please. Put me on the race entry as experienced.",
                   "quote:ash", use="racing", experience="experienced"), BUY_ASH),
    ),
}
