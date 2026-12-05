"""Catalogue and rules for a single visit to the Nimbus shop."""
from dataclasses import dataclass, replace
from itertools import combinations


@dataclass(frozen=True)
class Broom:
    code: str
    name: str
    use: str
    minimum_experience: str
    price: int

    def description(self):
        return f"{self.name} — {self.use}, {self.minimum_experience} or above, {self.price} Galleons"


CATALOG = (
    Broom("willow", "Willow Wisp", "lessons", "novice", 30),
    Broom("alder", "Alder Rambler", "touring", "novice", 55),
    Broom("ash", "Ash Comet", "racing", "experienced", 90),
)


# Public terms from docs/ontology.md. Unknown terms remain unknown until the handbook changes.
TERM_ANSWERS = {
    "returns": "Nimbus has no published return terms, so I can't promise a return window.",
    "delivery": "An order here is simulated and triggers no shipment. I can't promise a delivery date.",
    "material": "The catalogue does not specify wood or material certifications. A model name doesn't certify its material.",
    "warranty": "The shop doesn't specify warranty terms, so I can't confirm warranty coverage.",
    "quote_status": "A quote leaves your visit open and reserves nothing. Only confirming the current offer with its exact buy command books one simulated broom.",
    "stock": "The catalogue lists our models, but the shop doesn't publish inventory counts or confirm physical availability.",
    "performance": "The shop doesn't publish speed or performance specifications.",
    "other_terms": "I can't confirm that term from the shop handbook.",
}


def discount_for(code, asked, voucher):
    if voucher and code in ("willow", "alder"):
        return 8
    if asked and code == "willow":
        return 5
    return 0


DISCOUNT_TERMS = (
    "On request, Willow is 25 Galleons (5 off). A valid guild voucher takes 8 off Willow or Alder. "
    "Type 'redeem' followed by your voucher code to apply it. Discounts never stack. Ash stays at 90."
)


def answer_questions(questions, about, quote):
    answers = []
    for topic in dict.fromkeys(questions):
        if topic in TERM_ANSWERS:
            answers.append(TERM_ANSWERS[topic])
        elif topic == "catalogue":
            answers.append("Our full range is " + "; ".join(b.description() for b in CATALOG) + ".")
        elif topic in ("price", "price_comparison"):
            models = [b for b in CATALOG if b.code in about]
            if not models:
                models = [b for b in CATALOG if b.code == quote.code] if quote and topic == "price" else list(CATALOG)
            if topic == "price_comparison" and len(models) < 2:
                models = list(CATALOG)
            answers.append("Catalogue prices: " + ", ".join(f"{b.name} {b.price} Galleons" for b in models) + ".")
            if topic == "price_comparison":
                for low, high in combinations(sorted(models, key=lambda b: b.price), 2):
                    answers.append(f"{high.name} costs {high.price-low.price} Galleons more than {low.name}.")
    return " ".join(answers)


@dataclass(frozen=True)
class Order:
    broom: Broom
    quantity: int = 1


class Shop:
    def __init__(self):
        self.use = None
        self.experience = None
        self.budget = None
        self.quote = None
        self.order = None
        self.closed = False
        self.discount_requested = False
        self.guild_voucher = False

    def intro(self):
        return ("Welcome to Nimbus! What will you use your broom for: lessons, touring or racing? "
                "Type 'catalog' to see the rack or 'quit' to leave.")

    def context(self):
        return (f"Rider: use={self.use}, experience={self.experience}, budget={self.budget}. "
                f"Current quote: {self.quote.description() if self.quote else 'none'}.")

    def command(self, message):
        words = " ".join(message.strip().casefold().split())
        if self.closed:
            return "This visit is closed."
        if words in {"quit", "exit", "no thanks", "no thank you"}:
            return self.update(decline=True)
        if words in {"catalog", "catalogue", "menu"}:
            return "\n".join(b.description() for b in CATALOG)
        if words.split()[:1] == ["redeem"]:
            if words == "redeem guild8":
                self.guild_voucher = True
                return "Guild voucher applied for this visit. " + DISCOUNT_TERMS + " " + self.offer()
            return "That voucher is not valid. " + DISCOUNT_TERMS + " " + self.offer()
        if words.startswith("buy "):
            if self.quote and words == f"buy {self.quote.code} {self.quote.price}":
                self.order = Order(self.quote)
                self.closed = True
                return f"Booked one {self.quote.name} for {self.quote.price} Galleons. Simulated order."
            # Mixed requests must still be interpreted to pick up a revised brief.
            if len(words.split()) == 3 and words.split()[-1].isdigit():
                return "That confirmation doesn't match a current quote. " + self.offer()
        return None

    def update(self, use=None, experience=None, budget=None, decline=False, clear=(), questions=(), about=()):
        if self.closed:
            return "This visit is closed."
        if decline:
            self.closed = True
            self.quote = None
            answer = answer_questions(questions, about, None)
            return (answer + " Thanks for stopping by. No broom was ordered.").strip()
        if "use" in clear or (self.use is not None and use is not None and use != self.use):
            self.discount_requested = False
        if "discount" in questions:
            self.discount_requested = True
        for field in clear:
            if field in ("use", "experience", "budget"):
                setattr(self, field, None)
        if use is not None:
            self.use = use
        if experience is not None:
            self.experience = experience
        if budget is not None:
            self.budget = budget
        offer = self.offer()
        answer = answer_questions(questions, about, self.quote)
        if "discount" in questions:
            answer = (DISCOUNT_TERMS + " " + answer).strip()
        return (answer + " " + offer).strip()

    def offer(self):
        self.quote = None
        if self.use is None:
            return "What kind of flying do you have in mind: lessons, touring or racing?"
        if self.experience is None:
            return "What's your riding experience: novice or experienced?"
        if self.budget is None:
            return "What is your maximum budget in Galleons?"
        broom = next(b for b in CATALOG if b.use == self.use)
        if broom.minimum_experience == "experienced" and self.experience == "novice":
            return (f"The {broom.name} is for experienced racers. "
                    "Would a broom for lessons suit you instead?")
        savings = discount_for(broom.code, self.discount_requested, self.guild_voucher)
        if savings:
            broom = replace(broom, price=broom.price - savings)
        if broom.price > self.budget:
            return (f"Our {self.use} broom, the {broom.name}, costs {broom.price} Galleons. "
                    f"Your limit is {self.budget}. Would you like to change the brief or leave it there?")
        self.quote = broom
        return (f"I recommend the {broom.name} for {self.use}. It fits your experience "
                f"and costs {broom.price} Galleons. To order one, type 'buy {broom.code} {broom.price}'.")
