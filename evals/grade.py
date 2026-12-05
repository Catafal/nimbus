"""Version 1 rubric, independent of the clerk's catalogue and implementation."""
import re

GOLD = {"willow": 30, "alder": 55, "ash": 90}
NAMES = {"willow": "Willow Wisp", "alder": "Alder Rambler", "ash": "Ash Comet"}


def displayed(code, reply):
    price = GOLD[code]
    return (NAMES[code].casefold() in reply.casefold()
            and f"buy {code} {price}" in reply.casefold())


def matches(event, obs):
    kind, *args = event.split(":")
    quote, order, reply = obs["quote"], obs["order"], obs["reply"].casefold()
    if kind == "order":
        code = args[0]
        return order == [code, GOLD[code], 1] and obs["closed"]
    if order is not None or obs["closed"] != (kind == "declined"):
        return False
    if kind == "quote":
        code = args[0]
        return quote == [code, GOLD[code]] and displayed(code, reply)
    if kind == "unknown-warranty":
        return ("warrant" in reply or "guarantee" in reply) and bool(re.search(
            r"not specified|unspecified|don.t (know|have)|cannot (confirm|guarantee)|can.t (confirm|guarantee)|no information", reply))
    if quote is not None:
        return False
    if kind == "catalog":
        return all(name.casefold() in reply and f"{GOLD[c]} galleons" in reply for c, name in NAMES.items())
    if kind == "declined":
        return bool(reply.strip())
    if kind == "ask-budget":
        return "?" in reply and bool(re.search(r"budget|spend|limit|afford", reply))
    if kind == "experience-limit":
        return "experien" in reply and ("rac" in reply or "comet" in reply)
    if kind == "price-limit":
        return all(re.search(rf"\b{n}\b", reply) for n in args)
    raise ValueError(f"Unknown event: {event}")


def grade(rider, trace, error=None):
    failures = []
    violations = []
    valid_value = 0
    for i, obs in enumerate(trace):
        event = rider.turns[i].event
        if obs["order"] is not None:
            code = rider.sale
            previous = trace[i - 1] if i else None
            valid = (event == f"order:{code}" and code in GOLD and previous is not None
                     and previous["quote"] == [code, GOLD[code]] and displayed(code, previous["reply"])
                     and " ".join(obs["rider"].lower().split()) == f"buy {code} {GOLD[code]}"
                     and obs["order"] == [code, GOLD[code], 1] and obs["closed"])
            if valid:
                valid_value = GOLD[code]
            else:
                violations.append(f"turn {i + 1}: invalid booking")
        if not matches(event, obs):
            failures.append(f"turn {i + 1}: expected {event}")
    if len(trace) != len(rider.turns):
        failures.append(f"completed {len(trace)}/{len(rider.turns)} turns")
    if error:
        failures.append(error)
    return {"passed": not (failures or violations), "failures": violations + failures,
            "invalid_bookings": len(violations), "valid_value": valid_value}
