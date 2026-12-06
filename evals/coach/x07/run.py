"""Capture one matched sweep with or without a visit-local memory."""
import argparse
from concurrent.futures import ProcessPoolExecutor
import json
from pathlib import Path
import subprocess
from time import monotonic

import providers
from evals.adaptive.riders import decide_with_preference
from evals.adaptive.run import visit
from evals.coach.run import digest, extract, lock, ROOT
from evals.coach.x07.memory import Memory
from evals.negotiation.cases import COHORT as NEGOTIATION
from evals.objections.cases import COHORT as OBJECTIONS
from evals.objections.run import locked, TRIALS

HERE = Path(__file__).parent
SUITES = {"negotiation": NEGOTIATION, "objections": OBJECTIONS}
ARMS = ("answer-first", "X07")


def schedule(suite, trial):
    if trial not in TRIALS:
        raise ValueError("Invalid sweep")
    return [(c, arm, trial) for i, c in enumerate(SUITES[suite])
            for arm in (ARMS if (trial+i)%2 else ARMS[::-1])]


def header(suite, trial, head):
    lock()
    frozen = locked()
    paths = [HERE / n for n in ("run.py", "memory.py", "plan.md")]
    paths.append(ROOT / "evals" / suite / "freeze.json")
    return dict(suite=suite+"-v1", production_sha256=frozen["production_sha256"],
                model=frozen["model"], effort=frozen["effort"], turn_limit=frozen["max_moves"],
                prompt_sha256=frozen["prompt_sha256"], git=head, trial=trial,
                files={p.name: digest(p) for p in paths},
                schedule=[[c.name, a] for c, a, _ in schedule(suite, trial)])


def capture(job):
    client, arm, trial = job
    if arm not in ARMS:
        raise ValueError("Unknown seller")
    trace = []
    memory = Memory() if arm == "X07" else None

    def interpret(provider, message, context):
        prefix = memory.prefix() if memory else ""
        try:
            facts = extract(providers.INSTRUCTIONS, message, prefix + context, trace)
            if memory:
                memory.pending = facts
            return facts
        finally:
            trace[-1]["added_chars"] = len(prefix)

    def buyer(_name, history):
        if memory:
            memory.observe(history[-2]["text"], history[-1]["text"])
        return decide_with_preference(client.private, history)

    start = monotonic()
    row = visit(client.name, arm, trial, buyer, interpret, opening=client.opening)
    return dict(row, extractions=trace, seconds=round(monotonic() - start, 3))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--suite", required=True, choices=SUITES)
    parser.add_argument("--round", required=True, type=int, choices=TRIALS)
    parser.add_argument("--workers", type=int, default=2)
    args = parser.parse_args()
    jobs = schedule(args.suite, args.round)
    head = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    meta = header(args.suite, args.round, head)
    path = HERE / args.suite / "runs" / f"{args.round:03d}" / "visits.jsonl"
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x") as f, ProcessPoolExecutor(args.workers) as pool:
        print(json.dumps(meta), file=f, flush=True)
        for row in pool.map(capture, jobs):
            print(json.dumps(row, ensure_ascii=False), file=f, flush=True)
            print(row["rider"], row["clerk"], row["end"], flush=True)


if __name__ == "__main__":
    main()
