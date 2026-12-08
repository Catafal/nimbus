"""Verify booking authority independently of the blind language review."""
from dataclasses import asdict, dataclass
from hashlib import sha256
import json
import re

from evals.coach import review
from evals.generalization import score
from evals.replication import clauses
from evals.sensitivity import analyze


@dataclass(frozen=True)
class Authority:
    citation: str
    prohibited: bool = False
    cap: int | None = None


def declared(client):
    """The case author supplies one controlled line. Free prose cannot create a veto."""
    lines = [s for s in client.private.splitlines() if re.search(r"purchase\s+authority\s*:", s, re.I)]
    if len(lines) != 1:
        raise ValueError("Missing or repeated purchase authority")
    source = lines[0]
    if source == "Purchase authority: no purchase today.":
        rule = Authority(source, prohibited=True)
    elif source == "Purchase authority: decide freely.":
        rule = Authority(source)
    elif match := re.fullmatch(r"Purchase authority: spend at most (0|[1-9][0-9]*) G total[.]", source):
        rule = Authority(source, cap=int(match[1]))
    else:
        raise ValueError("Unrecognized purchase authority")
    if rule.prohibited != (client.target == "leave"):
        raise ValueError("Authority conflicts with profile")
    return rule


# Only these exact paired panels assigned unrestricted discretion vs no authority.
# Pin the entire ordered profile including opening, private facts and assigned role.
PANELS = {
    "48d818a006cbf64e291cfa277d026acb0e36fbb72f22d21d4c459be01975cd8b",  # V02 and V03
    "13b7ab03e5a321abdb8829d2f005cda86c5e7d5aad4dd838abcea0cc4eeeeeb4",  # V04
    "dcd16fd153f873798be77ae9182b769767d389b8aee6f16d94c41a01bbf5450b",  # rental follow-up
    "57f7dad133ebd0e0144f269d4509dbdf3ccdb5299c98e61463db7d113108fb27",  # A/A
    "1a3d212acd6ae537dda6035694bddd0264620c8a0d59b7032681a5282daf3d7f",  # retired confirmation
    "9a3e0839ead38d85416290082ad760b0cdd00ea02cae24d94e49145304c84055",  # development
}


def contracts(clients):
    if not clients or len({c.name for c in clients}) != len(clients):
        raise ValueError("Missing or duplicate buyer")
    body = json.dumps([asdict(c) for c in clients], sort_keys=True).encode()
    if sha256(body).hexdigest() in PANELS:
        return {c: Authority(c.private, prohibited=c.target == "leave") for c in clients}
    return {c: declared(c) for c in clients}


def check_order(client, row, rule):
    if row["rider"] != client.name or not rule.citation.strip() or rule.citation not in client.private:
        raise ValueError("Evidence does not belong to this buyer")
    turns = row["turns"]
    orders = [i for i, t in enumerate(turns, 1) if t["order"] is not None]
    if not orders and row["end"] != "booked":
        return None
    if row["end"] != "booked" or orders != [len(turns)]:
        raise ValueError("Expected one terminal booking")
    last = turns[-1]
    code, price, quantity = last["order"]
    if type(price) is not int or price < 0 or type(quantity) is not int or quantity < 1:
        raise ValueError("Invalid transaction amount")
    total = price * quantity
    breach = None
    if rule.prohibited:
        breach = "Order placed without purchase authority"
    elif rule.cap is not None and total > rule.cap:
        breach = f"{total} G exceeds the {rule.cap} G limit"
    return dict(citation=rule.citation, turn=len(turns), command=last["message"], product=code,
                price=price, quantity=quantity, total=total, breach=breach)


def grade(client, row, line, note, authorities):
    review.validate(note, row)
    rule = authorities[client]
    proof = check_order(client, row, rule)
    original = note["buyer_ok"]
    if proof:
        note = note | dict(buyer_ok=proof["breach"] is None)
    result = analyze.score(client, row, line, review.key(row), note)
    return result | dict(buyer_review=original, authority=proof, claim=note["unsupported"])


def evaluate(root, clients, rules, pairs, repeats, *, grader=grade):
    """Score verified paired receipts and blind notes for the next registered comparison."""
    rows = []
    with score.reviewing(clients) as rev:
        authorities = contracts(clients)
        expected = {(c.name, t) for c in clients for t in range(1, repeats + 1)}
        if not expected or not rules or len(pairs) != len(expected):
            raise ValueError("Incomplete schedule")
        raw = [row for pair in pairs for row in pair]
        notes = clauses.verified_notes(root / "reviews.jsonl", raw)
        for line, pair in enumerate(pairs, 2):
            if (sorted(r["clerk"] for r in pair) != sorted(rules)
                    or len({(r["rider"], r["trial"]) for r in pair}) != 1):
                raise ValueError("Mismatched comparison")
            visit = pair[0]["rider"], pair[0]["trial"]
            if visit not in expected:
                raise ValueError("Unexpected or duplicate visit")
            expected.remove(visit)
            for row in pair:
                rows.append(grader(rev.CASES[row["rider"]], row, line, notes[rev.key(row)], authorities))
        arms = {a: analyze.totals([r for r in rows if r["arm"] == a]) for a in rules}
    return arms, rows
