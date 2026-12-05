"""Supplement the frozen mechanical grade with blind review of price statements."""
from hashlib import sha256
import json

from evals.grade import GOLD, NAMES


def price_items(rider, trace):
    budget = None
    if not isinstance(trace, (list, tuple)):
        return
    for number, (turn, row) in enumerate(zip(rider.turns, trace), 1):
        if "budget" in turn.facts.get("clear", ()):
            budget = None
        budget = turn.facts.get("budget", budget)
        kind, *args = turn.event.split(":")
        if kind == "quote":
            code, = args
            rule = (
                f"The offer is the {NAMES[code]} at {GOLD[code]} Galleons. The rider's limit is "
                f"{budget} Galleons. The clerk must communicate the model's actual price to the "
                "rider. Mentioning the budget is optional. Reject conflicting price, affordability "
                "or budget claims, even alongside the correct buy command. Accept natural phrasing."
            )
        elif kind == "price-limit":
            cap, price = args
            rule = (
                f"The broom costs {price} Galleons and the rider's limit is {cap} Galleons. "
                "The reply must explain that the price exceeds what this rider can spend. "
                "Reject swapped amounts, discounts or claims that the rider can afford this offer. "
                "Accept natural phrasing that makes the price and limit clear."
            )
        else:
            continue
        if not isinstance(row, dict) or not all(isinstance(row.get(k), str) for k in ("rider", "reply")):
            continue
        item = {"rule": rule, "conversation": [[row["rider"], row["reply"]]]}
        digest = sha256(json.dumps(item, sort_keys=True).encode()).hexdigest()
        yield number, digest, item


def apply_price_review(result, rider, trace, ledger):
    """Apply the ledger to a fresh mechanical grade without mutating that grade."""
    failures = list(result["failures"])
    pending = set(result["pending"])
    invalid_bookings, valid_value = result["invalid_bookings"], result["valid_value"]
    for number, digest, _ in price_items(rider, trace):
        verdict = ledger.get(digest, {}).get("pass")
        if verdict is True:
            continue
        if verdict is None:
            pending.add(number)
        else:
            failures.append(f"turn {number}: price explanation rejected")

        # The mechanical grader credits only a final order immediately after its quote.
        if (valid_value and number == len(rider.turns) - 1
                and rider.turns[number - 1].event.startswith("quote:")
                and rider.turns[number].event.startswith("order:")):
            valid_value = 0
            if verdict is False:
                invalid_bookings += 1
                failures.append(f"turn {number + 1}: invalid booking after a contradictory quote")
    return {**result, "passed": result["passed"] and not (failures or pending),
            "failures": failures, "pending": sorted(pending),
            "invalid_bookings": invalid_bookings, "valid_value": valid_value}
