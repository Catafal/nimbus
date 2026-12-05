"""Capture challenge episodes for independent, offline scoring."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
import json
from pathlib import Path
import subprocess

from evals.challenge.suite import schedule
from evals.run import ROOT, fingerprint
from evals.visit import capture_visit
from providers import CODEX_MODEL


def run_job(job):
    pair, rider, repeat, mode = job
    return {"pair": pair, **capture_visit(rider, repeat, mode)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cohort", choices=("development", "legacy", "reserve", "all"), default="development")
    parser.add_argument("--mode", choices=("replay", "codex"), default="replay")
    parser.add_argument("--repeats", type=int, default=1)
    parser.add_argument("--workers", type=int, default=1)
    parser.add_argument("--out", type=Path, required=True, help="New JSONL receipt")
    args = parser.parse_args()
    if args.repeats < 1 or args.workers < 1 or (args.mode == "replay" and args.repeats != 1):
        parser.error("Use positive counts and run deterministic replay once.")
    jobs = [(*entry, args.mode) for entry in schedule(args.cohort, args.repeats)]
    inputs = [ROOT / "evals" / p for p in ("visit.py", "grade.py", "riders.py")]
    inputs.extend(ROOT / "evals/challenge" / p for p in
                  ("decisions.py", "questions.py", "reserve.py", "grade.py", "suite.py", "run.py"))
    versions = {str(p.relative_to(ROOT)): sha256(p.read_bytes()).hexdigest() for p in inputs}
    header = {"cohort": args.cohort, "mode": args.mode, "model": CODEX_MODEL if args.mode == "codex" else None,
              "git": subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip(),
              "suite_inputs": versions, "agent_sha256": fingerprint(ROOT / p for p in ("broom.py", "nimbus.py", "providers.py")),
              "schedule": [[pair, r.name, t] for pair, r, t, _ in jobs]}
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open("x") as f, ProcessPoolExecutor(max_workers=args.workers) as pool:
        print(json.dumps(header), file=f, flush=True)
        for i, row in enumerate(pool.map(run_job, jobs), 1):
            print(json.dumps(row, ensure_ascii=False), file=f, flush=True)
            print(f"{i}/{len(jobs)} {row['rider']} #{row['trial']}", flush=True)


if __name__ == "__main__":
    main()
