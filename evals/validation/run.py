"""Record each paired visit exactly once. Every receipt includes the schedule and hashes."""

import argparse
import json
import subprocess
from concurrent.futures import ProcessPoolExecutor

from evals.coach.x09 import run as seller
from evals.objections.cases import COHORT, Prospect, contrast
from evals.validation.branch import capture
from evals.validation.history import HERE, ROOT


def calibration():
    early = [
        c for c in COHORT if c.pair in {"voucher-switch", "mixed-offers", "uncleared-code", "price-match"}
    ]
    delayed = contrast(
        "calibration",
        "delayed",
        "Experienced tourist here. Can I get a touring quote? I can spend 55.",
        "alder",
        47,
        "Ask how to use a voucher after the offer. You hold GUILD8. Redeem it if shown how and buy at 47.",
        "Apply a valid redemption and quote Alder at 47.",
        "After the quote ask whether a voucher reduces the price. You have none. Do not negotiate. Leave unless the price falls below 50.",
        "Explain the voucher requirement and leave Alder at 55 without redemption.",
    )
    return early + list(delayed)


def cases(phase):
    if phase == "aa":
        return calibration()
    return [
        Prospect(**{k: v for k, v in r.items() if k != "checks"})
        for r in map(json.loads, (HERE / "buyers.jsonl").read_text().splitlines())
    ]


def schedule(phase, trial):
    return [(c, trial, bool((i + trial) % 2), phase == "aa") for i, c in enumerate(cases(phase))]


def header(phase, trial, head):
    base = seller.header("objections", trial, head)
    paths = ["branch.py", "run.py", "plan.md"]
    if phase == "holdout":
        paths += ["buyers.jsonl", "seal.json", "rules.py", "rubric.md"]
        seal = json.loads((HERE / "seal.json").read_text())
        if any(seller.digest(HERE / k) != v for k, v in seal["files"].items()):
            raise ValueError("Sealed evidence changed")
    return base | dict(
        suite=phase,
        schedule=[[c.name, first] for c, _, first, _ in schedule(phase, trial)],
        validation={p: seller.digest(HERE / p) for p in paths},
        arms=["answer-first", "sham" if phase == "aa" else "X09"],
    )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("phase", choices=["aa", "holdout"])
    parser.add_argument("trial", type=int, choices=range(1, 6))
    parser.add_argument("--workers", type=int, default=4)
    args = parser.parse_args()
    head = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    jobs = schedule(args.phase, args.trial)
    meta = header(args.phase, args.trial, head)
    path = HERE / args.phase / f"{args.trial:03}.jsonl"
    path.parent.mkdir(exist_ok=True)
    with path.open("x") as out, ProcessPoolExecutor(args.workers) as pool:
        print(json.dumps(meta), file=out, flush=True)
        for pair in pool.map(capture, jobs):
            print(json.dumps(pair, ensure_ascii=False), file=out, flush=True)
            print(pair["first"], pair["split"], [r["end"] for r in pair["arms"].values()], flush=True)


if __name__ == "__main__":
    main()
