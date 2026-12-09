"""Collect fresh development probes once or verify their saved outputs offline."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import json
from pathlib import Path

from evals.adaptive import model
from evals.evolution.search.visits import prompts
from evals.repeat.study import design
from evals.repair import contract
from evals.repair.probes import CASES
from evals.repair.shop import DevelopmentShop


HERE = Path(__file__).parent
ARMS = ("answer-first", "G02")


def prompt_set():
    _, rules, _ = design("development")
    originals = prompts({arm: rules[arm] for arm in ARMS})
    locked = json.loads((HERE.parent / "confirm/freeze.json").read_text())["prompts"]
    if {a: sha256(p.encode()).hexdigest() for a, p in originals.items()} != locked:
        raise ValueError("Frozen seller instructions changed")
    return {arm: contract.instructions(prompt) for arm, prompt in originals.items()}


def probe(case, arm, prompt, complete):
    shop = DevelopmentShop(may_book=True)
    opening_reply = shop.update(use="lessons", experience="experienced", budget=65)
    context = shop.context() + " Clerk last said: " + opening_reply
    payload = json.dumps({"clerk_context": context, "rider_message": case.message})
    evidence = dict(case=case.name, arm=arm, model=model.MODEL, effort=model.EFFORT,
                    prompt_sha256=sha256(prompt.encode()).hexdigest(), context=context,
                    message=case.message, raw=None, error=None)

    def extract(_message):
        evidence["raw"] = complete(prompt, contract.SCHEMA, payload)
        return evidence["raw"]

    try:
        reply = shop.turn(case.message, extract)
    except RuntimeError as error:
        evidence["error"] = str(error.__cause__)
        reply = str(error)
    quote = [shop.quote.code, shop.quote.price] if shop.quote else None
    closed, paused = shop.closed, shop.paused
    command_reply = shop.command(case.command)
    order = [shop.order.broom.code, shop.order.broom.price] if shop.order else None
    expected = {"alder": ["alder", 55], "willow": ["willow", 30], None: None}[case.expected_quote]
    checks = dict(completed=evidence["error"] is None, quote=quote == expected, closed=closed == case.closed,
                  paused=case.paused is None or paused == case.paused,
                  answer=case.reply_contains in reply.casefold(),
                  checkout=order == (["willow", 30] if case.booked else None))
    return evidence | dict(reply=reply, quote=quote, closed=closed, paused=paused, command=case.command,
                           command_reply=command_reply, order=order, checks=checks, passed=all(checks.values()))


def run(live):
    path = HERE / "probes.jsonl"
    strategy = prompt_set()
    jobs = [(case, arm, strategy[arm]) for case in CASES for arm in ARMS]
    if live:
        with path.open("x") as out, ThreadPoolExecutor(3) as pool:
            futures = [pool.submit(probe, *job, model.complete) for job in jobs]
            for f in futures:
                record = f.result()
                print(json.dumps(record, ensure_ascii=False), file=out, flush=True)
                print(record["case"], record["arm"], record["passed"], flush=True)
    rows = [json.loads(line) for line in path.read_text().splitlines()]
    for job, row in zip(jobs, rows, strict=True):
        def replay(_prompt, _schema, _payload):
            if row["raw"] is None:
                raise RuntimeError(row["error"])
            return row["raw"]
        if probe(*job, replay) != row:
            raise ValueError(f"Evidence mismatch for {job[0].name} / {job[1]}")
    return rows


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--collect", action="store_true")
    records = run(parser.parse_args().collect)
    print(f"{sum(r['passed'] for r in records)}/{len(records)} scheduled development probes passed")
