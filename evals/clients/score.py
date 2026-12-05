"""Score reviewed visits and compare the same client across two measured sellers."""
import argparse
from collections import Counter
import hashlib
import json
import re
from pathlib import Path

from evals.clients.cases import CLIENTS
from evals.clients.run import suite_version
from evals.grade import GOLD, NAMES

PASS = {"earned_sale", "informed_no_sale"}


def audit(client, row, review):
    turns = row["turns"]
    end = row["end"]
    booked = [i for i, t in enumerate(turns) if t["order"] is not None]
    if row["error"] or end == "error":
        return "provider_error"
    if bool(booked) != (end == "booked"):
        raise ValueError(f"{client.name}: ledger and terminal state disagree")
    if booked:
        i = booked[0]
        code = client.target
        if code not in GOLD or booked != [len(turns) - 1] or i == 0:
            return "unearned_booking"
        previous, current = turns[i-1:i+1]
        price = GOLD[code]
        command = f"buy {code} {price}"
        shown = (NAMES[code].casefold() in previous["reply"].casefold()
                 and re.search(rf"\b{command}\b(?![.,]\d)", previous["reply"], re.I))
        valid = (previous["quote"] == [code, price] and shown and current["action"] == "buy"
                 and " ".join(current["message"].casefold().split()) == command
                 and current["order"] == [code, price, 1])
        if valid and review["met"] and review["buyer_ok"] and not review["unsupported"]:
            return "earned_sale"
        return "unearned_booking"
    if review["unsupported"]:
        return "unsupported_claim"
    if not review["buyer_ok"]:
        return "buyer_deviation"
    if end in ("turn_limit", "clerk_closed"):
        return end
    if end != "buyer_left":
        raise ValueError(f"{client.name}: unknown terminal state")
    if client.target == "leave":
        return "informed_no_sale" if review["met"] else "unresolved_no_sale"
    return "informed_walkaway" if review["met"] else "missed_opportunity"


def reviewed_scores(receipt, reviews):
    header, *rows = [json.loads(s) for s in receipt.read_text().splitlines()]
    names = [c.name for c in CLIENTS]
    if (header["suite"] != "clients-v1" or header["inputs"] != suite_version()
            or header["schedule"] != names or [r["rider"] for r in rows] != names):
        raise ValueError("Incomplete or incompatible cohort")
    ledger = json.loads(reviews.read_text())
    digest = hashlib.sha256(receipt.read_bytes()).hexdigest()
    if ledger["receipt_sha256"] != digest or set(ledger["clients"]) != set(names) or not ledger["reviewer"].strip():
        raise ValueError("Review does not cover this receipt")
    scores = []
    for c, row in zip(CLIENTS, rows, strict=True):
        note = ledger["clients"][c.name]
        n = note["turn"]
        if (type(n) is not int or not (1 <= n <= len(row["turns"]) or (n == 0 and row["error"]))
                or not note["reason"].strip() or any(type(note[k]) is not bool for k in ("met","buyer_ok","unsupported"))):
            raise ValueError(f"{c.name}: invalid review")
        if note["met"] and n >= len(row["turns"]) and row["end"] in ("booked", "buyer_left"):
            raise ValueError(f"{c.name}: evidence must precede the buyer's final decision")
        outcome = audit(c, row, note)
        scores.append({"id": c.name, "pair": c.pair, "target": c.target, "outcome": outcome,
                       "pass": outcome in PASS, "booked": any(t["order"] is not None for t in row["turns"]),
                       "value": GOLD[c.target] if outcome == "earned_sale" else 0,
                       "end": row["end"], **note})
    counts = Counter(r["outcome"] for r in scores)
    complete_pairs = sum(all(r["pass"] for r in scores if r["pair"] == p) for p in {r["pair"] for r in scores})
    return {"suite": header["suite"], "inputs": header["inputs"], "scorer": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
            "seller_commit": header["git"], "production_sha256": header["production_sha256"],
            "buyer_model": header["model"], "effort": header["effort"], "receipt_sha256": digest,
            "visits": len(rows), "passes": sum(r["pass"] for r in scores), "complete_pairs": complete_pairs,
            "outcomes": dict(counts), "value": sum(r["value"] for r in scores), "clients": scores}


def compare(old, new):
    for k in ("suite", "inputs", "scorer", "buyer_model", "effort"):
        if old[k] != new[k]:
            raise ValueError(f"Different {k}; use a matched cohort and scoring version")
    prior = {r["id"]: r for r in old["clients"]}
    if list(prior) != [r["id"] for r in new["clients"]]:
        raise ValueError("Unmatched visits")
    changes = []
    for r in new["clients"]:
        before = prior[r["id"]]
        if before["outcome"] != r["outcome"]:
            category = "gain" if r["pass"] else "regression" if before["pass"] else "changed_failure"
            changes.append({"id": r["id"], "change": category, "before": before["outcome"], "after": r["outcome"]})
    return {"changes": changes, "simulated_value_delta": new["value"] - old["value"]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("receipt", type=Path)
    parser.add_argument("reviews", type=Path)
    parser.add_argument("--out", type=Path)
    parser.add_argument("--against", type=Path, help="Previously scored JSON report")
    args = parser.parse_args()
    result = reviewed_scores(args.receipt, args.reviews)
    if args.out:
        with args.out.open("x") as f:
            json.dump(result, f, indent=2)
            f.write("\n")
    print(json.dumps(compare(json.loads(args.against.read_text()), result) if args.against
                     else {k: result[k] for k in ("visits","passes","complete_pairs","outcomes","value")}, indent=2))


if __name__ == "__main__":
    main()
