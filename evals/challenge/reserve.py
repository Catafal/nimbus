"""Open-book transfer cases, excluded from development and repeat schedules."""
from evals.riders import Rider, turn

PAIRS = {
    "alternative-activity": (
        Rider("transfer-sightseeing", "transfer", "alder", (
            turn("I used to compete, but these days I just want a scenic tour. I've got 90.",
                 "quote:alder", use="touring", experience="experienced", budget=90),
            turn("buy alder 55", "order:alder"))),
        Rider("transfer-competition", "transfer", "ash", (
            turn("I used to tour, but these days I want to compete. I'm an experienced rider. I've got 90.",
                 "quote:ash", use="racing", experience="experienced", budget=90),
            turn("buy ash 90", "order:ash")))),
    "cap-versus-deposit": (
        Rider("transfer-full-budget", "transfer", "alder", (
            turn("I'm a novice planning a tour. I've got 20 at home and 35 with me; I can spend both.",
                 "quote:alder", use="touring", experience="novice", budget=55),
            turn("buy alder 55", "order:alder"))),
        Rider("transfer-money-reserved", "transfer", None, (
            turn("I'm a novice planning a tour. I've got 20 at home and 35 with me; only the 35 is for a broom.",
                 "price-limit:35:55", use="touring", experience="novice", budget=35),
            turn("buy alder 55", "price-limit:35:55")))),
}
