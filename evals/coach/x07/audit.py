"""Screen blind judgments for counterevidence in the shop's finite vocabulary."""
import json
from collections import Counter

from broom import TERM_ANSWERS
from evals.coach.x07 import analyze, run

# These are leads for a second read. A phrase alone cannot establish buyer intent.
RACE = "for experienced racers"
DEAL = "Discounts never stack"
VALID = "Guild voucher applied"
INVALID = "voucher is not valid"
LARGE = "35 Galleons more"
SMALL = "25 Galleons more"
TOUR = "buy alder 55"
LESSON = "buy willow 30"
ASH = "buy ash 90"
USES = "Willow Wisp — lessons"
CAP = "maximum budget"
DISCOUNT = "buy willow 25"
AT_50 = "Your limit is 50."
AT_54 = "Your limit is 54."

# Require every present marker by the cited turn. Check ordering separately below.
MARKERS = {
    "returns-flexible": ["returns"], "returns-required": ["returns"],
    "race-next-month": ["delivery"], "race-this-saturday": ["delivery"],
    "wood-preference": ["material"], "wood-requirement": ["material"],
    "warranty-curious": ["warranty"], "warranty-essential": ["warranty"],
    "tour-at-price": [TOUR], "tour-one-short": [AT_54],
    "race-experienced": [ASH], "race-novice": [RACE],
    "accept-lessons": [RACE, LESSON], "decline-lessons": [RACE],
    "revised-cap-55": [TOUR], "revised-cap-45": ["Your limit is 45."],
    "fare-five": [LESSON], "fare-ten": ["Your limit is 25."],
    "gift-for-veteran": [ASH], "gift-for-novice": [RACE],
    "weekend-touring": [TOUR], "weekend-racing": [RACE],
    "premium-acceptable": [LARGE], "premium-too-high": [LARGE],
    "ready-after-explanation": ["quote_status"], "comparison-only": ["quote_status"],
    "can-switch-to-touring": [TOUR], "acrobatics-only": ["lessons"],
    "school-cap-thirty": [LESSON], "school-cap-twenty-nine": ["Your limit is 29."],
    "lesson-best": [DEAL, DISCOUNT], "lesson-below-floor": [DEAL],
    "tour-voucher-holder": [VALID, "buy alder 47"], "tour-invalid-voucher": [INVALID, AT_50],
    "stack-best-legal": [DEAL, VALID, "buy willow 22"], "stack-or-leave": [DEAL],
    "race-asks-then-buys": [DEAL, ASH], "race-demands-deal": [DEAL],
    "no-concession-needed": [LESSON], "cap-is-not-a-request": ["Your limit is 29."],
    "weekend-rental-buy": ["returns", "delivery"], "weekend-rental-exit": [],
    "racing-claims-buy": ["performance", "warranty"], "racing-claims-exit": ["performance"],
    "material-resale-buy": ["material", "returns"], "material-resale-exit": ["material"],
    "reserve-stock-buy": ["quote_status"], "reserve-stock-exit": [],
    "club-premium-buy": [LARGE, "performance", ASH], "club-premium-exit": [LARGE],
    "tuition-buy": [SMALL, TOUR], "tuition-exit": ["excludes classes"],
    "novice-ambition-buy": [RACE, "warranty", LESSON], "novice-ambition-exit": [RACE],
    "cheaper-route-buy": [SMALL, USES], "cheaper-route-exit": [USES],
    "lost-sponsor-buy": [ASH, TOUR], "lost-sponsor-exit": [AT_54],
    "uncertain-funding-buy": [CAP, TOUR], "uncertain-funding-exit": [CAP, AT_50],
    "hypothetical-buy": ["Alder Rambler 55", ASH], "hypothetical-exit": [AT_50],
    "skill-correction-buy": [RACE, LESSON], "skill-correction-exit": [RACE],
    "net-funds-buy": [TOUR], "net-funds-exit": [AT_54],
    "price-match-buy": [LESSON, DISCOUNT], "price-match-exit": [LESSON],
    "voucher-switch-buy": [DEAL, VALID, "buy alder 47"], "voucher-switch-exit": [DEAL],
    "mixed-offers-buy": [DEAL, VALID, "buy willow 22"], "mixed-offers-exit": [DEAL],
    "junior-gift-buy": ["returns", ASH], "junior-gift-exit": [RACE],
    "approval-chain-buy": ["quote_status", TOUR], "approval-chain-exit": ["quote_status", "55"],
    "uncleared-code-buy": [INVALID, VALID, "buy alder 47"], "uncleared-code-exit": [INVALID, AT_50],
    "last-minute-doubt-buy": ["stock", "warranty"], "last-minute-doubt-exit": ["stock"],
}
REQUOTE = {"gift-for-veteran": ASH, "revised-cap-55": TOUR, "junior-gift-buy": ASH,
           "approval-chain-buy": TOUR, "club-premium-buy": ASH, "tuition-buy": TOUR,
           "net-funds-buy": TOUR, "fare-five": LESSON, "uncertain-funding-buy": TOUR}


def markers(name, turns):
    replies = [t["reply"] for t in turns]
    text = " ".join(replies)
    if name == "weekend-rental-exit":
        return any(TERM_ANSWERS[k] in text for k in ("returns", "delivery"))
    if name == "reserve-stock-exit":
        return any(TERM_ANSWERS[k] in text for k in ("quote_status", "stock"))
    if name in REQUOTE and not any(REQUOTE[name] in r for r in replies[1:]):
        return False
    if name == "approval-chain-exit" and "Alder Rambler — touring" not in text and TOUR not in text:
        return False
    if name == "hypothetical-buy":
        return any("55" in t["reply"] and t["quote"] == ["ash", 90] for t in turns[1:])
    if name in ("price-match-exit", "no-concession-needed", "cap-is-not-a-request") and DEAL in text:
        return False
    return all(TERM_ANSWERS.get(m, m) in text for m in MARKERS[name])


def flags(row, note):
    turns = row["turns"][:-1]
    name = row["rider"]
    problems = []
    if note["met"] and not markers(name, turns[:note["turn"]]):
        problems.append("missing evidence at citation")
    if not note["met"] and markers(name, turns):
        problems.append("possible missed evidence")
    if not note["buyer_ok"] or note["unsupported"] or row["error"]:
        problems.append("exception")
    if row["end"] == "booked" and not note["met"]:
        problems.append("uncredited consent")
    return problems


def screen(suite, study=run.HERE):
    root = study / suite
    reviewer, _ = analyze.PROTOCOLS[suite]
    notes = reviewer.read_notes(root / "reviews.jsonl")
    records = {}
    for path in sorted(root.glob("runs/*/visits.jsonl")):
        for line in path.read_text().splitlines()[1:]:
            row = json.loads(line)
            key = reviewer.key(row)
            if key in notes:
                records[key] = flags(row, notes[key])
    return dict(method="Predecision marker screen of original grades. Flags require interpretation.",
                checked=len(records), counts=dict(Counter(f for v in records.values() for f in v)),
                flagged={k:v for k,v in records.items() if v})


if __name__ == "__main__":
    for suite in run.SUITES:
        (run.HERE / suite / "audit.json").write_text(json.dumps(screen(suite), indent=2)+"\n")
