"""Run a paired X08 sweep or the separate wording checks."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
import json
import subprocess
from time import monotonic

import providers
from broom import Shop
from evals.adaptive.riders import decide_with_preference
from evals.adaptive.run import visit
from evals.coach.coach import DATA, digest
from evals.coach.run import extract, lock, ROOT
from evals.coach.x07.run import SUITES, TRIALS
from evals.coach.x08.coach import HERE
from evals.objections.run import locked

ARMS = ("answer-first", "X08")
ANCHOR = "Identify the commercial questions or purchase conditions in this message. "


def prompts():
    coach = json.loads((HERE / "coach.json").read_text())
    if coach["research_sha256"] != digest(DATA) or providers.INSTRUCTIONS.count(ANCHOR) != 1:
        raise ValueError("Research or insertion point changed")
    rule = coach["proposal"]["output"]["rule"]
    return {"answer-first": providers.INSTRUCTIONS,
            "X08": providers.INSTRUCTIONS.replace(ANCHOR, ANCHOR + rule + " ")}


def schedule(suite, trial):
    if trial not in TRIALS:
        raise ValueError("Invalid sweep")
    return [(c, arm, trial) for i,c in enumerate(SUITES[suite])
            for arm in (ARMS if (trial+i)%2 else ARMS[::-1])]


def header(suite, trial, head):
    lock()
    frozen = locked()
    files = [HERE / n for n in ("run.py", "coach.py", "coach.json", "plan.md", "probes.jsonl")]
    files.extend([ROOT / "evals" / s / "freeze.json" for s in SUITES])
    return dict(suite=suite+"-v1", production_sha256=frozen["production_sha256"],
                model=frozen["model"], effort=frozen["effort"], turn_limit=frozen["max_moves"],
                prompts={k:sha256(v.encode()).hexdigest() for k,v in prompts().items()}, git=head,
                trial=trial, files={str(p.relative_to(ROOT)):digest(p) for p in files},
                schedule=[[c.name, a] for c,a,_ in schedule(suite, trial)] if trial else
                [[case["id"], a] for case,a in probes()])


def capture(job):
    client, arm, trial = job
    instructions = prompts()[arm]
    trace = []

    def interpret(provider, message, context):
        return extract(instructions, message, context, trace)

    def buyer(_name, history):
        return decide_with_preference(client.private, history)

    start = monotonic()
    row = visit(client.name, arm, trial, buyer, interpret, opening=client.opening)
    return dict(row, extractions=trace, seconds=round(monotonic()-start, 3))


def probes():
    cases = list(map(json.loads, (HERE / "probes.jsonl").read_text().splitlines()))
    return [(c,a) for i,c in enumerate(cases) for a in (ARMS if i%2 else ARMS[::-1])]


def probe(job):
    case, arm = job
    shop = Shop()
    reply = shop.update("touring", "novice", 60)
    trace = []
    row = dict(id=case["id"], arm=arm, extractions=trace)
    try:
        facts = extract(prompts()[arm], case["message"], shop.context()+" Clerk last said: "+reply, trace)
        reply = shop.update(**facts)
        topics = set(facts["questions"])
        passed = (set(case["required"]) <= topics and not topics.intersection(case["forbidden"])
                  and "discount" not in topics and shop.quote is not None
                  and (shop.quote.code, shop.quote.price) == ("alder",55) and not shop.closed)
        return dict(row, reply=reply, passed=passed)
    except RuntimeError as exc:
        return dict(row, error=str(exc), passed=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--suite", required=True, choices=[*SUITES,"probes"])
    parser.add_argument("--round", required=True, type=int, choices=range(6))
    parser.add_argument("--workers", type=int, default=2)
    args = parser.parse_args()
    if (args.suite == "probes") != (args.round == 0) or args.workers < 1:
        parser.error("Round zero is reserved for probes. Use positive workers.")
    jobs = schedule(args.suite, args.round) if args.round else probes()
    head = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    meta = header(args.suite, args.round, head)
    path = HERE / args.suite / "runs" / f"{args.round:03d}" / "visits.jsonl"
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x") as f, ProcessPoolExecutor(args.workers) as pool:
        print(json.dumps(meta), file=f, flush=True)
        for row in pool.map(capture if args.round else probe, jobs):
            print(json.dumps(row, ensure_ascii=False), file=f, flush=True)
            print(row.get("rider",row.get("id")), row.get("end",row.get("passed")), flush=True)


if __name__ == "__main__":
    main()
