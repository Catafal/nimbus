"""Score a complete receipt or export de-identified answer checkpoints for review."""
import argparse
from hashlib import sha256
import json
from pathlib import Path

from evals.challenge.grade import grade_visit
from evals.challenge.price_review import apply_price_review, price_items
from evals.challenge.review import checkpoints, judgments, read_ledger
from evals.challenge.suite import ALL_RIDERS, DEVELOPMENT, schedule
from evals.grade import grade
from evals.riders import RIDERS
from evals.run import ROOT, summary


LEGACY = {r.name for r in RIDERS}


def load_receipt(path):
    with path.open() as f:
        header = json.loads(next(f))
        rows = [json.loads(line) for line in f]
    observed = [[r["pair"], r["rider"], r["trial"]] for r in rows]
    if observed != header["schedule"] or len(set(map(tuple, observed))) != len(rows) or not rows:
        raise ValueError("Incomplete, reordered or duplicate visits in receipt")
    repeats = max(t for _, _, t in observed)
    expected = [[pair, r.name, t] for pair, r, t in schedule(header["cohort"], repeats)]
    if observed != expected:
        raise ValueError("Receipt does not cover the declared rider cohort")
    for name in ("evals/riders.py", "evals/grade.py", "evals/challenge/suite.py",
                 "evals/challenge/decisions.py", "evals/challenge/questions.py",
                 "evals/challenge/reserve.py", "evals/challenge/grade.py"):
        if sha256((ROOT / name).read_bytes()).hexdigest() != header["suite_inputs"][name]:
            raise ValueError(f"Scoring inputs changed: {name}. Check out the receipt's version.")
    return header, rows


def score(row, ledger):
    rider = ALL_RIDERS[row["rider"]]
    if rider.name in LEGACY:
        tier = "legacy"
        result = {"pending": [], **grade(rider, row["trace"], row["error"])}
    else:
        tier = "development" if row["pair"] in DEVELOPMENT else "reserve"
        result = grade_visit(rider, row["trace"], row["error"], judgments(rider, row["trace"], ledger))
        result = apply_price_review(result, rider, row["trace"], ledger)
    return {k: v for k, v in row.items() if k not in ("trace", "seconds")} | {"tier": tier} | result


def summarize(rows):
    totals = summary(rows)
    totals["pending_visits"] = sum(bool(r["pending"]) for r in rows)
    both = {}
    for r in rows:
        if r["tier"] != "legacy":
            both.setdefault((r["pair"], r["trial"]), []).append(r["passed"])
    totals["both_arms_pass"] = sum(len(v) == 2 and all(v) for v in both.values())
    totals["pair_trials"] = len(both)
    return totals


def write_json(path, data):
    with path.open("x") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
        f.write("\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("receipt", type=Path)
    parser.add_argument("--reviews", type=Path)
    outputs = parser.add_mutually_exclusive_group(required=True)
    outputs.add_argument("--packet", type=Path)
    outputs.add_argument("--out", type=Path)
    args = parser.parse_args()
    header, rows = load_receipt(args.receipt)
    ledger = read_ledger(args.reviews)
    if args.packet:
        packet = {}
        for row in rows:
            rider = ALL_RIDERS[row["rider"]]
            if rider.name in LEGACY:
                continue
            for source in (checkpoints, price_items):
                for _, digest, item in source(rider, row["trace"]):
                    if digest not in ledger:
                        packet[digest] = item
        write_json(args.packet, dict(sorted(packet.items())))
        return
    results = [score(row, ledger) for row in rows]
    totals = {tier: summarize([r for r in results if r["tier"] == tier])
              for tier in sorted({r["tier"] for r in results})}
    tools = {name: sha256((Path(__file__).parent / name).read_bytes()).hexdigest()
             for name in ("review.py", "price_review.py", "score.py")}
    write_json(args.out, {"receipt": args.receipt.name, "receipt_sha256": sha256(args.receipt.read_bytes()).hexdigest(),
                          "review_sha256": sha256(args.reviews.read_bytes()).hexdigest() if args.reviews else None,
                          "mode": header["mode"], "suite_inputs": header["suite_inputs"], "scoring_inputs": tools,
                          "agent_sha256": header["agent_sha256"], "summary": totals, "visits": results})
    print(json.dumps(totals, indent=2))


if __name__ == "__main__":
    main()
