"""Capture one immutable sweep through the production answer-first terminal."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
import json
from pathlib import Path
import subprocess

import providers
from evals.coach.run import capture, digest, EFFORT, MAX_MOVES, MODEL
from evals.negotiation.run import suite_version
from evals.objections.cases import COHORT
from evals.run import ROOT, fingerprint

HERE = Path(__file__).parent
ARM = "answer-first"
TRIALS = range(1, 6)


def manifest():
    frozen = json.loads((ROOT / "evals/negotiation/freeze.json").read_text())
    production = fingerprint(ROOT / p for p in ("nimbus.py", "providers.py", "broom.py"))
    if production != frozen["reference_production_sha256"] or suite_version() != frozen["inputs"]:
        raise ValueError("Frozen seller or negotiation-v1 dependency changed")
    files = ("cases.py", "rubric.md", "score.py", "run.py", "review.py")
    dependencies = ("docs/ontology.md", "evals/coach/run.py", "evals/coach/coach.py", "evals/coach/review.py",
                    "evals/coach/x01/coach.json", "docs/research/hormozi-sales-coach/data/principles.jsonl")
    paths = [HERE / f for f in files] + [ROOT / f for f in dependencies]
    return dict(suite="objections-v1", seller=ARM, production_sha256=production, model=MODEL,
                effort=EFFORT, max_moves=MAX_MOVES, prompt_sha256=sha256(providers.INSTRUCTIONS.encode()).hexdigest(),
                inputs={str(p.relative_to(ROOT)): digest(p) for p in paths}, frozen_dependencies=frozen["inputs"])


def locked():
    expected = json.loads((HERE / "freeze.json").read_text())
    if manifest() != expected:
        raise ValueError("Objections protocol changed")
    return expected


def schedule(trial):
    if trial not in TRIALS:
        raise ValueError("Expected round 1 through 5")
    return [(c, ARM, trial) for c in COHORT]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--round", required=True, type=int, choices=TRIALS)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--workers", type=int, default=4)
    args = parser.parse_args()
    jobs = schedule(args.round)
    head = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    header = dict(locked(), git=head, trial=args.round, schedule=[c.name for c,_,_ in jobs])
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open("x") as f, ProcessPoolExecutor(args.workers) as pool:
        print(json.dumps(header), file=f, flush=True)
        for row in pool.map(capture, jobs):
            print(json.dumps(row, ensure_ascii=False), file=f, flush=True)
            print(row["rider"], row["end"], flush=True)


if __name__ == "__main__":
    main()
