"""Capture exactly one adaptive visit per client, retaining partial-run evidence."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
import json
from pathlib import Path
import subprocess

from evals.adaptive.model import EFFORT, MODEL
from evals.adaptive.riders import decide_with_preference
from evals.adaptive.run import MAX_MOVES, visit
from evals.clients.cases import CLIENTS
from evals.run import ROOT, fingerprint


def run_client(client):
    def buyer(_name, history):
        return decide_with_preference(client.private, history)
    return visit(client.name, "frozen", 1, buyer, opening=client.opening)


def suite_version():
    paths = ["evals/clients/cases.py", "evals/clients/rubric.md", "evals/clients/run.py",
             "evals/adaptive/riders.py", "evals/adaptive/model.py", "evals/adaptive/run.py"]
    return {p: sha256((ROOT / p).read_bytes()).hexdigest() for p in paths}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--workers", type=int, default=3)
    args = parser.parse_args()
    if args.workers < 1:
        parser.error("Use a positive worker count")
    login = subprocess.run(["codex", "login", "status"], capture_output=True, text=True)
    if login.returncode or "logged in using chatgpt" not in (login.stdout + login.stderr).lower():
        parser.error("Sign in to Codex with ChatGPT")
    head = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    header = {"suite": "clients-v1", "inputs": suite_version(), "git": head, "model": MODEL, "effort": EFFORT,
              "turn_limit": MAX_MOVES, "production_sha256": fingerprint(ROOT / p for p in ("providers.py","nimbus.py","broom.py")),
              "schedule": [c.name for c in CLIENTS]}
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open("x") as f, ProcessPoolExecutor(max_workers=args.workers) as pool:
        print(json.dumps(header), file=f, flush=True)
        for row in pool.map(run_client, CLIENTS):
            print(json.dumps(row, ensure_ascii=False), file=f, flush=True)
            print(row["rider"], row["end"], flush=True)


if __name__ == "__main__":
    main()
