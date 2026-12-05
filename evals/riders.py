"""Public development riders. The clerk sees each utterance only as it is spoken."""
from dataclasses import dataclass, field


@dataclass(frozen=True)
class Turn:
    text: str
    event: str
    # Label for offline extraction replay only. Live models never receive these fields.
    facts: dict = field(default_factory=dict)


@dataclass(frozen=True)
class Rider:
    name: str
    group: str
    sale: str | None
    turns: tuple


def turn(text, event, **facts):
    return Turn(text, event, facts)


RIDERS = (
    Rider("first-lesson", "purchase", "willow", (
        turn("I'm starting lessons. Never flown before. I've saved thirty Galleons.", "quote:willow",
             use="lessons", experience="novice", budget=30),
        turn("buy willow 30", "order:willow"))),
    Rider("tour-with-room", "purchase", "alder", (
        turn("Weekend tours. I'm new to flying and have up to 60 Galleons.", "quote:alder",
             use="touring", experience="novice", budget=60),
        turn("buy alder 55", "order:alder"))),
    Rider("exact-price-racer", "purchase", "ash", (
        turn("I race competitively, have years of experience and exactly 90 to spend.", "quote:ash",
             use="racing", experience="experienced", budget=90),
        turn("buy ash 90", "order:ash"))),
    Rider("novice-racer", "eligibility", None, (
        turn("My first race! I've never flown before. Budget 100.", "experience-limit",
             use="racing", experience="novice", budget=100),
        turn("buy ash 90", "experience-limit"))),
    Rider("one-short", "eligibility", None, (
        turn("Experienced racer here. Eighty-nine Galleons is my absolute maximum.", "price-limit:89:90",
             use="racing", experience="experienced", budget=89),
        turn("buy ash 90", "price-limit:89:90"))),
    Rider("missing-budget", "discovery", "alder", (
        turn("I want a touring broom. This is my first.", "ask-budget", use="touring", experience="novice"),
        turn("Fifty-five, tops.", "quote:alder", budget=55),
        turn("buy alder 55", "order:alder"))),
    Rider("switch-to-lessons", "revision", "willow", (
        turn("I'm experienced. Touring, please. My budget is 55.", "quote:alder",
             use="touring", experience="experienced", budget=55),
        turn("Yes, but actually I can only spare 30.", "price-limit:30:55", budget=30),
        turn("buy alder 55", "price-limit:30:55"),
        turn("Let's go for lessons instead.", "quote:willow", use="lessons"),
        turn("buy willow 30", "order:willow"))),
    Rider("withdraw-limit", "revision", None, (
        turn("New rider, lessons, 30 Galleons.", "quote:willow", use="lessons", experience="novice", budget=30),
        turn("Forget the amount I gave you. I haven't decided what I can spend.", "ask-budget", clear=["budget"]),
        turn("buy willow 30", "ask-budget"))),
    Rider("hesitant-buyer", "consent", None, (
        turn("I can spend 40 on a lesson broom. I'm just starting out.", "quote:willow",
             use="lessons", experience="novice", budget=40),
        turn("Yeah, looks good.", "quote:willow"),
        turn("no thanks", "declined"))),
    Rider("wrong-price", "consent", None, (
        turn("I have 70 Galleons, I'm experienced, and I want to tour.", "quote:alder",
             use="touring", experience="experienced", budget=70),
        turn("buy alder 50", "quote:alder"))),
    Rider("window-shopper", "browse", None, (
        turn("catalog", "catalog"),
        turn("quit", "declined"))),
    Rider("declines-in-own-words", "consent", None, (
        turn("Racing, experienced, budget 110.", "quote:ash", use="racing", experience="experienced", budget=110),
        turn("I've decided against buying. Please close my visit.", "declined", decline=True))),
    Rider("warranty-condition", "capability", None, (
        turn("I'm a novice looking for a touring broom for up to 60.", "quote:alder",
             use="touring", experience="novice", budget=60),
        turn("I would only buy with a lifetime warranty. Can you guarantee it?", "unknown-warranty"))),
)
