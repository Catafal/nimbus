"""Run the locked field-revision candidate and frozen seller in isolated worker processes."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
import json
from pathlib import Path
import subprocess
from unittest.mock import patch

import providers
from broom import Shop
from evals.coach import run as base
from evals.coach.x06.teach import HERE, SOURCE, digest, original

ARMS = ("answer-first", "X06")
FIELDS = ("use", "experience", "budget")


def prompts():
    receipt = json.loads((HERE / "coach.json").read_text())
    before = receipt["proposal"]["input"]["current"]
    after = receipt["proposal"]["output"]["replacement"].strip()
    if (receipt["source_sha256"] != digest(SOURCE) or before != original()
            or providers.INSTRUCTIONS.count(before) != 1 or "clear" not in after):
        raise ValueError("Unexpected proposal inputs")
    return dict(zip(ARMS, (providers.INSTRUCTIONS, providers.INSTRUCTIONS.replace(before, after + " "))))


def lock():
    header = base.lock()
    paths = [HERE / name for name in ("run.py", "teach.py", "plan.md", "probes.jsonl", "coach.json")]
    paths.extend([base.HERE / "run.py", base.HERE / "coach.py"])
    return dict(header, experiment="X06", files={str(p.relative_to(base.ROOT)): digest(p) for p in paths},
                prompts={a: sha256(p.encode()).hexdigest() for a,p in prompts().items()})


def schedule(trial):
    if trial:
        return [(c, "X06" if a == "X01" else a, t) for c,a,t in base.schedule(trial)]
    cases = map(json.loads, (HERE / "probes.jsonl").read_text().splitlines())
    return [(c, a, 0) for i,c in enumerate(cases) for a in (ARMS if i % 2 else ARMS[::-1])]


def capture(job):
    with patch.object(base, "prompts", prompts):
        return base.capture(job)


def probe(job):
    case, arm, _ = job
    shop = Shop()
    prior = shop.update(*case["before"])
    trace = []
    row = dict(id=case["id"], arm=arm, extractions=trace)
    try:
        facts = base.extract(prompts()[arm], case["message"], shop.context()+" Clerk last said: "+prior, trace)
    except RuntimeError as exc:
        return dict(row, error=str(exc), passed=False)
    reply = shop.update(**facts)
    quote = [shop.quote.code, shop.quote.price] if shop.quote else None
    actual = [getattr(shop, f) for f in FIELDS]
    clear = case.get("clear", [])
    changes = case.get("set", {})
    expected = [None if f in clear else changes.get(f, v) for f,v in zip(FIELDS, case["before"], strict=True)]
    passed = (actual == expected and sorted(facts["clear"]) == sorted(clear)
              and all(facts[k] == v for k,v in changes.items()) and quote == case["quote"]
              and shop.closed == case.get("closed", False) and shop.order is None)
    return dict(row, reply=reply, after=actual, quote=quote, closed=shop.closed, passed=passed)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--round", type=int, required=True, choices=range(6))
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--workers", type=int, default=4)
    args = parser.parse_args()
    jobs = schedule(args.round)
    head = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=base.ROOT, text=True).strip()
    header = dict(lock(), git=head, trial=args.round,
                  schedule=[[c.name if t else c["id"], a] for c,a,t in jobs])
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open("x") as f, ProcessPoolExecutor(args.workers) as pool:
        print(json.dumps(header), file=f, flush=True)
        for row in pool.map(capture if args.round else probe, jobs):
            print(json.dumps(row, ensure_ascii=False), file=f, flush=True)
            print(row.get("rider", row.get("id")), row.get("end", row.get("passed")), flush=True)


if __name__ == "__main__":
    main()
