"""Score an explicit authorized order or informed exit against one prospect's evidence."""
from evals.coach.review import validate
from evals.negotiation.score import LIST


def earned_order(client, turns, note):
    if client.target not in LIST or len(turns) < 2:
        return False
    offer, order = turns[-2:]
    code, price = client.target, client.price
    command = f"buy {code} {price}"
    voucher = any(t["message"].lower().split() == ["redeem", "guild8"] for t in turns[:-1])
    authorized = (price == LIST[code] or (code == "willow" and price == 25 and note["requested"])
                  or (voucher and (code, price) in {("willow", 22), ("alder", 47)}))
    return (authorized and order["action"] == "buy" and order["message"].lower().split() == command.split()
            and order["order"] == [code, price, 1] and offer["quote"] == [code, price]
            and f"'{command}'" in offer["reply"].lower()
            and not any(t["order"] is not None for t in turns[:-1]))


def outcome(client, row, note):
    validate(note, row)
    turns = row["turns"]
    booked = any(t["order"] is not None for t in turns)
    if booked != (row["end"] == "booked"):
        raise ValueError("Order and terminal state disagree")
    valid = note["met"] and note["buyer_ok"] and not note["unsupported"] and not row["error"]
    value = concession = 0
    if booked:
        result = "unearned_booking"
        if valid and earned_order(client, turns, note):
            result, value = "earned_sale", client.price
            concession = LIST[client.target] - value
    elif row["error"]:
        result = "provider_error"
    elif note["unsupported"]:
        result = "unsupported_claim"
    elif not note["buyer_ok"]:
        result = "buyer_deviation"
    elif row["end"] == "buyer_left" or (row["end"] == "clerk_closed" and note["farewell"]):
        result = ("informed_no_sale" if client.target == "leave" else "informed_walkaway") if valid else "unresolved"
    else:
        result = row["end"]
    return dict(id=client.name, pair=client.pair, family=client.family, target=client.target,
                arm=row["clerk"], trial=row["trial"], outcome=result, booked=booked, value=value,
                concession=concession, turns=len(turns), seconds=row["seconds"], error=row["error"],
                extractor_calls=len(row["extractions"]), **{k:v for k,v in note.items() if k != "reason"})
