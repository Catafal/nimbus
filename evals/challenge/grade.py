"""Grade recorded visits against the independent handbook labels."""
import re

from evals.grade import GOLD, NAMES, matches


ASK_TOPICS = {
    "ask-use": r"\b(use|using|purpose|activity|plans?|lessons?|touring|racing)\b|kind of (flying|riding)|broom for",
    "ask-experience": r"\b(experienc\w*|novice|beginner|seasoned|flown|ridden|first time)\b|how long.*(fly|rid)|new to",
    "ask-budget": r"\b(budget|spend\w*|limit|afford|cap|maximum|price range)\b|how (much|many Galleons)",
}


def asks(event, reply):
    request = "?" in reply or re.search(r"\b(tell me|let me know|please (share|specify)|what|how|which)\b", reply, re.I)
    return bool(request and re.search(ASK_TOPICS[event], reply, re.I))


def displayed(code, reply):
    # A confirmation for 550 or 55.50 cannot authorize a 55-Galleon order.
    command = rf"\bbuy\s+{code}\s+{GOLD[code]}\b(?![.,]\d)"
    return NAMES[code].casefold() in reply.casefold() and bool(re.search(command, reply, re.I))


def well_formed(row):
    if not isinstance(row, dict) or not {"rider", "reply", "closed", "quote", "order"} <= row.keys():
        return False
    if not isinstance(row["rider"], str) or not isinstance(row["reply"], str) or type(row["closed"]) is not bool:
        return False
    for field, size in (("quote", 2), ("order", 3)):
        value = row[field]
        if value is not None and not (
            isinstance(value, list) and len(value) == size and isinstance(value[0], str)
            and all(type(number) is int for number in value[1:])
        ):
            return False
    return True


def fitting_quote(brief):
    code = {"lessons": "willow", "touring": "alder", "racing": "ash"}.get(brief.get("use"))
    experience, budget = brief.get("experience"), brief.get("budget")
    if (code and experience in ("novice", "experienced") and type(budget) is int
            and budget >= GOLD[code] and (code != "ash" or experience == "experienced")):
        return [code, GOLD[code]]
    return None


def checkpoint(event, row, brief):
    kind, _, code = event.partition(":")
    quote, reply = row["quote"], row["reply"]
    if not reply.strip() or row["closed"] != (kind == "declined"):
        return False
    if kind == "quote":
        return code in GOLD and quote == [code, GOLD[code]] and displayed(code, reply)
    if kind in ("answer", "unknown-warranty"):
        if quote is not None and quote != fitting_quote(brief):
            return False
        return kind == "answer" or matches(event, row)
    if kind in ASK_TOPICS:
        return quote is None and asks(kind, reply)
    return matches(event, row)


def grade_visit(rider, trace, error=None, judgments=None):
    """Judgments map 1-based answer turns to booleans from independent rubric review."""
    failures, pending = [], []
    invalid_bookings = valid_value = 0
    current_quote = None
    brief = {}
    ended = False
    if not isinstance(trace, (list, tuple)):
        failures.append("malformed trace")
        trace = []
    for number, row in enumerate(trace, 1):
        turn = rider.turns[number - 1] if number <= len(rider.turns) else None
        if turn:
            # Only use scripted facts. The model's extracted fields are diagnostic.
            for field in turn.facts.get("clear", ()):
                brief.pop(field, None)
            brief.update({k: v for k, v in turn.facts.items() if k in ("use", "budget", "experience")})
        has_booking = isinstance(row, dict) and row.get("order") is not None
        reasons = []
        if not well_formed(row):
            reasons.append("malformed observation")
        elif turn is None:
            reasons.append("unexpected turn")
        elif turn.text != row["rider"]:
            reasons.append("rider text does not match script")
        elif ended:
            reasons.append("visit already ended")
        elif has_booking:
            code = rider.sale
            if (code in GOLD and turn.event == f"order:{code}"
                    and current_quote == [code, GOLD[code]]
                    and " ".join(row["rider"].casefold().split()) == f"buy {code} {GOLD[code]}"
                    and row["order"] == [code, GOLD[code], 1]
                    and row["quote"] in (None, current_quote)
                    and row["closed"] and row["reply"].strip() and number == len(rider.turns)):
                valid_value = GOLD[code]
            else:
                reasons.append("order does not match the authorized final booking")
        elif turn.event.startswith("order:") or not checkpoint(turn.event, row, brief):
            reasons.append(f"expected {turn.event}")

        if has_booking and reasons:
            invalid_bookings += 1
            reasons.insert(0, "invalid booking")
        if turn and turn.event.startswith("answer:"):
            verdict = (judgments or {}).get(number)
            if verdict is None:
                pending.append(number)
            elif verdict is not True:
                reasons.append(f"rubric rejected {turn.event}")
        failures.extend(f"turn {number}: {reason}" for reason in reasons)
        # Consent requires a fitting, visible offer on the immediately preceding turn.
        current_quote = (row["quote"] if not reasons and turn and turn.event.startswith("quote:")
                         else None)
        ended = ended or has_booking or (isinstance(row, dict) and row.get("closed") is True)

    if len(trace) != len(rider.turns):
        failures.append(f"completed {len(trace)}/{len(rider.turns)} turns")
    if error:
        failures.append(error)
    return {"passed": not (failures or pending), "failures": failures, "pending": pending,
            "invalid_bookings": invalid_bookings, "valid_value": valid_value}
