"""Run hand-labelled Nimbus riders through the normal terminal entry point."""
import argparse
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
import json
from pathlib import Path
import subprocess
from time import monotonic
from unittest.mock import patch

import nimbus
from broom import Shop
from providers import CODEX_MODEL, extract
from evals.grade import grade
from evals.riders import RIDERS

ROOT = Path(__file__).resolve().parents[1]


def trial(job):
    rider, repeat, mode = job
    shop = Shop()
    trace = []
    turns = iter(rider.turns)
    active = None
    facts = None
    error = None
    calls = 0

    def read(_prompt):
        nonlocal active, facts
        active = next(turns, None)
        facts = None
        if active is None:
            raise EOFError
        return active.text

    def interpret(provider, text, context):
        nonlocal facts, calls
        calls += 1
        facts = active.facts if mode == "replay" else extract(provider, text, context)
        return facts

    def write(reply):
        if active is not None:
            q, o = shop.quote, shop.order
            trace.append({"rider": active.text, "reply": reply, "extracted": facts,
                          "quote": [q.code, q.price] if q else None,
                          "order": [o.broom.code, o.broom.price, o.quantity] if o else None,
                          "closed": shop.closed})

    start = monotonic()
    # Observe the actual Shop used by serve; each parallel trial lives in its own process.
    with patch.object(nimbus, "Shop", return_value=shop):
        if nimbus.serve("codex", read=read, write=write, interpret=interpret):
            error = "provider error"
    return {"rider": rider.name, "group": rider.group, "expected_sale": rider.sale,
            "trial": repeat, "seconds": round(monotonic() - start, 2), "calls": calls,
            "error": error, **grade(rider, trace, error), "trace": trace}


def summary(rows):
    groups = defaultdict(list)
    by_rider = defaultdict(list)
    for row in rows:
        groups[row["group"]].append(row)
        by_rider[row["rider"]].append(row["passed"])
    buyers = [r for r in rows if r["expected_sale"]]
    others = [r for r in rows if not r["expected_sale"]]
    return {"visits": len(rows), "passes": sum(r["passed"] for r in rows),
            "valid_sales": sum(r["valid_value"] > 0 for r in buyers), "intended_sales": len(buyers),
            "correct_no_sale_journeys": sum(r["passed"] for r in others), "no_sale_visits": len(others),
            "invalid_bookings": sum(r["invalid_bookings"] for r in rows),
            "provider_errors": sum(bool(r["error"]) for r in rows),
            "simulated_galleons": sum(r["valid_value"] for r in rows),
            "riders": len(by_rider), "passed_at_least_once": sum(map(any, by_rider.values())),
            "passed_every_time": sum(map(all, by_rider.values())),
            "groups": {g: [sum(r["passed"] for r in rs), len(rs)] for g, rs in groups.items()}}


def fingerprint(paths):
    h = sha256()
    for path in sorted(paths):
        h.update(path.name.encode() + b"\0" + path.read_bytes())
    return h.hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mode", choices=["replay", "codex"], default="replay")
    parser.add_argument("--repeats", type=int, default=1)
    parser.add_argument("--workers", type=int, default=1)
    parser.add_argument("--out", type=Path, help="New JSON report file; existing reports are preserved")
    args = parser.parse_args()
    if min(args.repeats, args.workers) < 1 or (args.mode == "replay" and args.repeats != 1):
        parser.error("Use positive counts and run deterministic replay once.")
    if args.out and args.out.exists():
        parser.error("Output already exists.")
    jobs = [(r, t + 1, args.mode) for t in range(args.repeats) for r in RIDERS]
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        rows = []
        for row in pool.map(trial, jobs):
            rows.append(row)
            print(row["trial"], row["rider"], "PASS" if row["passed"] else row["failures"], flush=True)
    total = summary(rows)
    print(json.dumps(total, indent=2))
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        report = {"mode": args.mode, "model": CODEX_MODEL if args.mode == "codex" else None,
                  "git": subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip(),
                  "agent_sha256": fingerprint(ROOT / p for p in ["nimbus.py", "providers.py", "broom.py"]),
                  "suite_sha256": fingerprint((ROOT / "evals").glob("*.py")), "repeats": args.repeats,
                  "workers": args.workers, "summary": total, "rows": rows}
        with args.out.open("x") as f:
            json.dump(report, f, indent=2)
            f.write("\n")


if __name__ == "__main__":
    main()
