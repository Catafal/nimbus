"""Validate the author file without exposing dialogue. Refuse to reseal in place."""

import json
from collections import Counter
from evals.validation.rules import CHECKS, PRICES
from evals.validation.run import HERE, ROOT, cases, seller

FILES = (
    "buyers.jsonl",
    "rules.py",
    "rubric.md",
    "plan.md",
    "branch.py",
    "run.py",
    "review.py",
    "seal.py",
    "analyze.py",
)
FAMILIES = dict(indirect=6, invalid=6, switch=6, stacking=6, uncertainty=6, refusal=6, adversarial=4)


def manifest():
    clients = cases("holdout")
    old = {c.opening.casefold() for group in seller.SUITES.values() for c in group}
    rows = list(map(json.loads, (HERE / "buyers.jsonl").read_text().splitlines()))
    if Counter(c.family for c in clients) != FAMILIES or len({c.name for c in clients}) != 40:
        raise ValueError("Expected 40 unique profiles in seven declared families")
    if len({c.opening.casefold() for c in clients}) != 20 or len({c.pair for c in clients}) != 20:
        raise ValueError("Invalid pairs")
    for group in {c.pair for c in clients}:
        pair = [c for c in clients if c.pair == group]
        if (
            len(pair) != 2
            or len({(c.opening, c.family) for c in pair}) != 1
            or sum(c.target == "leave" for c in pair) != 1
            or pair[0].opening.casefold() in old
        ):
            raise ValueError("Unmatched or reused opening")
    for i, (c, r) in enumerate(zip(clients, rows, strict=True), 1):
        valid = c.price is None if c.target == "leave" else c.price in PRICES[c.target]
        checks = r["checks"]
        if (
            not valid
            or not c.private
            or not c.criterion
            or not checks
            or not set(checks) <= CHECKS
            or "guild8" in c.opening.lower()
            or (c.price in (22, 47) and "redeemed" not in checks)
        ):
            raise ValueError(f"Invalid contract at row {i}")
    return dict(
        families=FAMILIES,
        profiles=len(clients),
        files={p: seller.digest(HERE / p) for p in FILES},
        candidate=seller.digest(ROOT / "evals/coach/x09/run.py"),
        proposal=seller.digest(ROOT / "evals/coach/x09/coach.json"),
    )


if __name__ == "__main__":
    seal = manifest()
    with (HERE / "seal.json").open("x") as out:
        print(json.dumps(seal, indent=2), file=out)
    print(seal["profiles"], seal["files"]["buyers.jsonl"])
