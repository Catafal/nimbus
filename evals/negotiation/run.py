"""Record one balanced live round against each seller on the same discount policy."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
import json
from pathlib import Path
import subprocess

from evals.adaptive.model import EFFORT, MODEL, seller_extract
from evals.adaptive.riders import decide_with_preference
from evals.adaptive.run import MAX_MOVES, visit
from evals.negotiation.cases import COHORT
from evals.run import ROOT, fingerprint

ARMS = ("basic", "answer-first")
SUITE_FILES = ("evals/clients/cases.py", "evals/adaptive/riders.py", "evals/adaptive/model.py",
               "evals/adaptive/run.py", "evals/negotiation/cases.py", "evals/negotiation/rubric.md",
               "evals/negotiation/run.py", "evals/negotiation/score.py")


def suite_version():
    return {p: sha256((ROOT / p).read_bytes()).hexdigest() for p in SUITE_FILES}


def capture(job):
    client, arm, rep = job

    def interpret(provider, message, context):
        facts = seller_extract(provider, message, context)
        if arm == "basic":
            facts["questions"] = [q for q in facts["questions"] if q == "discount"]
        return facts

    def decide(_name, history):
        return decide_with_preference(client.private, history)

    return visit(client.name, arm, rep, decide, interpret, opening=client.opening)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--round", type=int, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--workers", type=int, default=4)
    args = parser.parse_args()
    if args.round < 1 or args.workers < 1:
        parser.error("Use positive round and worker counts.")
    jobs = [(client, arm, args.round) for i, client in enumerate(COHORT)
            for arm in (ARMS if (i + args.round) % 2 else ARMS[::-1])]
    head = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    header = dict(suite="negotiation-v1", inputs=suite_version(), git=head, model=MODEL, effort=EFFORT,
                  production_sha256=fingerprint(ROOT / f for f in ("nimbus.py", "providers.py", "broom.py")),
                  turn_limit=MAX_MOVES, trial=args.round, schedule=[[c.name, a] for c,a,_ in jobs])
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open("x") as f, ProcessPoolExecutor(args.workers) as pool:
        print(json.dumps(header), file=f, flush=True)
        for row in pool.map(capture, jobs):
            print(json.dumps(row, ensure_ascii=False), file=f, flush=True)
            print(row["rider"], row["clerk"], row["end"], flush=True)


if __name__ == "__main__":
    main()
