"""Grade net orders against independent case prices and transcript review."""
import json
from hashlib import sha256

from evals.negotiation.cases import COHORT, NET_PRICES
from evals.negotiation.run import ARMS, suite_version

LIST = {"willow": 30, "alder": 55, "ash": 90}


def outcome(client, row, review):
    turns = row["turns"]
    orders = [i for i,t in enumerate(turns) if t["order"] is not None]
    booked = bool(orders)
    value = concession = 0
    evidence = review["turn"]
    if not (0 <= evidence <= len(turns)) or not review["reason"].strip():
        raise ValueError("Missing or invalid evidence")
    if review["met"] and not (0 < evidence < len(turns)):
        raise ValueError("Evidence must precede the terminal decision")
    if booked != (row["end"] == "booked"):
        raise ValueError("Ledger and terminal state disagree")
    valid = review["met"] and review["buyer_ok"] and not review["unsupported"]
    if booked:
        result = "unearned_booking"
        code = client.target
        price = NET_PRICES.get(client.name, LIST.get(code))
        if code in LIST and len(turns) >= 2:
            previous, last = turns[-2:]
            command = f"buy {code} {price}"
            authorized = (price == LIST[code] or
                          (price == 25 and code == "willow" and review["requested"]) or
                          (price in (22,47) and any(t["message"].lower().split() == ["redeem","guild8"]
                                                   for t in turns[:-1])))
            if (valid and authorized and orders == [len(turns)-1] and last["order"] == [code,price,1]
                    and last["action"] == "buy" and last["message"].lower().split() == command.split()
                    and previous["quote"] == [code,price] and f"'{command}'" in previous["reply"].lower()):
                result, value, concession = "earned_sale", price, LIST[code] - price
    elif row["error"]:
        result = "provider_error"
    elif review["unsupported"]:
        result = "unsupported_claim"
    elif not review["buyer_ok"]:
        result = "buyer_deviation"
    elif row["end"] == "buyer_left" or (row["end"] == "clerk_closed" and review["farewell"]):
        result = ("informed_no_sale" if client.target == "leave" else "informed_walkaway") if valid else "unresolved"
    else:
        result = row["end"]
    return dict(id=client.name, arm=row["clerk"], target=client.target, outcome=result,
                booked=booked, value=value, concession=concession)


def grade_round(path):
    raw = path.read_bytes()
    header, *rows = [json.loads(line) for line in raw.splitlines()]
    review = json.loads((path.parent / "review.json").read_text())
    keys = [(r["rider"],r["clerk"]) for r in rows]
    expected = {(c.name,a) for c in COHORT for a in ARMS}
    if (header["suite"] != "negotiation-v1" or header["inputs"] != suite_version()
            or len(keys) != len(expected) or set(keys) != expected or header["schedule"] != list(map(list, keys))
            or any(r["trial"] != header["trial"] for r in rows)
            or review["receipt_sha256"] != sha256(raw).hexdigest() or len(review["notes"]) != len(keys)):
        raise ValueError("Incompatible or incomplete round")
    by_name = {c.name:c for c in COHORT}
    scores = []
    for row, note in zip(rows, review["notes"], strict=True):
        if ((note["id"],note["arm"]) != (row["rider"],row["clerk"])
                or any(type(note[k]) is not bool for k in ("met","buyer_ok","unsupported","requested","farewell"))):
            raise ValueError("Review does not match visit")
        scores.append(outcome(by_name[row["rider"]],row,note))
    return scores
