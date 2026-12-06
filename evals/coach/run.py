"""Capture paired sales visits or fresh wording probes for the reviewed X01 proposal."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
import json
from pathlib import Path
import subprocess
from time import monotonic
from unittest.mock import patch

import providers
from broom import Shop
from evals.adaptive.model import EFFORT, MODEL, complete
from evals.adaptive.riders import decide_with_preference
from evals.adaptive.run import MAX_MOVES, visit
from evals.coach.coach import DATA, HERE, candidate, digest
from evals.negotiation.cases import COHORT
from evals.negotiation.run import suite_version
from evals.run import ROOT, fingerprint

STUDY = HERE / "x01"
ARMS = ("answer-first", "X01")


def prompts():
    coach = json.loads((STUDY / "coach.json").read_text())
    if coach["research_sha256"] != digest(DATA):
        raise ValueError("Research snapshot changed")
    rule = coach["proposal"]["output"]["replacement"]
    return {"answer-first": providers.INSTRUCTIONS, "X01": candidate(rule)}


def lock():
    frozen = json.loads((ROOT / "evals/negotiation/freeze.json").read_text())
    production = fingerprint(ROOT / f for f in ("nimbus.py", "providers.py", "broom.py"))
    if suite_version() != frozen["inputs"] or production != frozen["reference_production_sha256"]:
        raise ValueError("Frozen seller or benchmark changed")
    return dict(suite="negotiation-v1", inputs=frozen["inputs"], production_sha256=production,
                model=MODEL, effort=EFFORT, turn_limit=MAX_MOVES,
                prompts={k: sha256(v.encode()).hexdigest() for k,v in prompts().items()},
                files={p.name: digest(p) for p in (HERE / "coach.py", HERE / "run.py",
                       STUDY / "coach.json", STUDY / "plan.md", STUDY / "probes.jsonl")})


def extract(instructions, message, context, trace):
    start = monotonic()
    event = dict(message=message, context=context)
    trace.append(event)

    def transport(payload):
        event["raw"] = complete(instructions, providers.SCHEMA, payload)
        return event["raw"]

    try:
        with patch.object(providers, "_codex", transport):
            event["validated"] = providers.extract("codex", message, context)
        return event["validated"]
    finally:
        event["seconds"] = round(monotonic() - start, 3)


def capture(job):
    client, arm, trial = job
    trace = []
    instructions = prompts()[arm]

    def interpret(provider, message, context):
        return extract(instructions, message, context, trace)

    def buyer(_name, history):
        return decide_with_preference(client.private, history)

    start = monotonic()
    row = visit(client.name, arm, trial, buyer, interpret, opening=client.opening)
    return dict(row, extractions=trace, seconds=round(monotonic() - start, 3))


def probe(job):
    case, arm, _ = job
    shop = Shop()
    setup = case["setup"]
    prior = shop.intro()
    if setup == "race":
        prior = shop.update("racing", "experienced", 100)
    elif setup in ("lesson", "voucher"):
        prior = shop.update("lessons", "novice", 35)
        if setup == "voucher":
            prior = shop.command("redeem GUILD8")
    elif setup != "empty":
        raise ValueError("Unknown setup")
    trace = []
    result = dict(id=case["id"], arm=arm, extractions=trace)
    try:
        facts = extract(prompts()[arm], case["message"], shop.context() + " Clerk last said: " + prior, trace)
        reply = shop.update(**facts)
        price = shop.quote.price if shop.quote else None
        recognized = "discount" in facts["questions"]
        passed = (recognized == case["discount"] and price == case["quote"] and
                  shop.closed == case.get("closed", False) and shop.order is None)
        return dict(result, reply=reply, price=price, discount=recognized, closed=shop.closed, passed=passed)
    except RuntimeError as exc:
        return dict(result, error=str(exc), passed=False)


def schedule(trial):
    cases = COHORT if trial else list(map(json.loads, (STUDY / "probes.jsonl").read_text().splitlines()))
    return [(c, arm, trial) for i,c in enumerate(cases) for arm in (ARMS if (trial+i)%2 else ARMS[::-1])]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--round", type=int, choices=range(6), required=True, help="0 for wording probes")
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    if args.workers < 1:
        parser.error("Use a positive worker count")
    jobs = schedule(args.round)
    head = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    header = dict(lock(), git=head, trial=args.round, schedule=[
        [c.name if args.round else c["id"], arm] for c,arm,_ in jobs])
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open("x") as f, ProcessPoolExecutor(args.workers) as pool:
        print(json.dumps(header), file=f, flush=True)
        for row in pool.map(capture if args.round else probe, jobs):
            print(json.dumps(row, ensure_ascii=False), file=f, flush=True)
            print(row.get("rider", row.get("id")), row.get("end", row.get("passed")), flush=True)


if __name__ == "__main__":
    main()
