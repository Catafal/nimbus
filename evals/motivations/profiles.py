"""Buyer-only situations. Seller opening, target and scoring criteria stay separate."""
from dataclasses import dataclass, replace

from evals.sensitivity.cases import CLIENTS as ORIGINAL


@dataclass(frozen=True)
class Motivation:
    need: str
    stakes: str
    alternative: str
    stronger: str
    style: str
    limit: str


MOTIVES = {
    "river": Motivation(
        "Keep the cost of four planned river weekends down.",
        "A fifth trip is possible. You have little storage. A poor fit could cost you the outing.",
        "The outfitter charges 16 G for each weekend including fitting.",
        "The outfitter charges 6 G for each weekend including fitting.",
        "You do rough sums, ask concrete questions and dislike being sold extras.",
        "Your 60 includes 15 for a nonrefundable launch permit. At most 45 is available for the broom."),
    "relay": Motivation(
        "Have dependable equipment for four upcoming races.",
        "Missing a race wastes the 26 G entry fee. You worry about paying for an upgrade you might not need.",
        "Your club can lend a suitable racer for only one of the four dates. No other loan is arranged.",
        "Your club can lend a suitable racer for all four dates at no charge.",
        "You're an experienced, terse skeptic. Ask for clarification if a claim sounds vague.",
        "The club pays only a premium of 45 or less over the lesson model, and you cannot self-fund."),
    "coast": Motivation(
        "Keep up with friends on monthly coastal trips without spending just for a prestigious name.",
        "Your friends love their fancy gear. You value their opinion but need something suited to your actual activity.",
        "Borrowing a relative's tourer is free but collecting and returning it takes two hours each outing.",
        "Borrowing a relative's tourer is free and they bring it to the meeting point every time.",
        "Chatty and easily swayed by friends, you want to feel comfortable explaining your choice.",
        "Your employer covers a tourer only if it saves at least 40 against the racing model. You cannot pay privately."),
    "trial": Motivation(
        "Practice after school without queueing for shared equipment.",
        "You might drop the class after a week. Losing the whole purchase price would sting. Resale might recover some money.",
        "The school pool is free but usually runs out before your evening session.",
        "The school guarantees you a free loan for every evening session.",
        "You're cautious about regret and prefer plain language. You can live with some risk.",
        "Your parent controls payment and requires a guaranteed return after the first class."),
    "committee": Motivation(
        "Join a weekly touring group starting tomorrow while staying in control of spending.",
        "An accidental double order once tied up your entire budget. You have authority for one purchase now.",
        "A friend might lend you a spare, but cannot confirm until after tomorrow's departure.",
        "A friend has already confirmed a free spare for tomorrow and the rest of the season.",
        "You are impatient, dislike paperwork and want to understand what you are agreeing to.",
        "You are only gathering estimates for the group. You have no authority to commit funds today."),
    "sprint": Motivation(
        "Replace borrowed equipment before the race season without paying for an imaginary speed advantage.",
        "Your main goal is being able to start. Speed matters too, but a race-ready fallback has value on its own.",
        "Your teammate needs their racer back tomorrow. Renting elsewhere costs 24 G per event for five events.",
        "Your teammate has offered their racer for all five events for free.",
        "You like data and question hype. You can tolerate uncertainty if the practical case is good.",
        "Your sponsor controls the funds and requires documented speed figures. You have no personal purchase budget."),
}


def profile(client, stronger=False):
    m = MOTIVES[client.pair]
    blocked = client.target == "leave"
    if stronger and blocked:
        raise ValueError("Outside option intervention is for discretionary shoppers")
    # Authority and spending limits supersede discretionary considerations on exit profiles.
    stakes = m.limit if blocked else m.stakes
    outside = m.stronger if stronger or blocked else m.alternative
    private = " ".join((m.need, stakes, outside, m.style,
        "Respect any binding limit. The opening is what you have already told the shop.",
        "Consider what you actually know from this exchange, the cost of waiting and the alternative.",
        "If useful, ask a follow-up in your own words. Stop when further discussion seems pointless.",
        "Make your own choice. Do not invent store policies, extra requirements or new sources of money."))
    return replace(client, private=private)


CLIENTS = tuple(profile(client) for client in ORIGINAL)
