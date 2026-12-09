"""Run predeclared seller trajectories once and replay exact extraction receipts."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import json
from pathlib import Path

from broom import TERM_ANSWERS
from evals.adaptive import model
from evals.quiet_pause.shop import QuietShop
from evals.repair import contract
from evals.repair.study import prompt_set
from evals.repair_comparison.capture import snapshot


START = "I'm an experienced rider shopping for touring, and my maximum budget is 65 Galleons."
HOLD = "I can't order today, but I want to keep comparing brooms. What are the published return terms?"
QUESTION = "While I'm still browsing, what does the Alder cost?"
BUY = "buy alder 55"
CASES = {
    "browse": (True, [START, HOLD, QUESTION, "Does a quote reserve it?", "quit"]),
    "reopen": (True, [START, HOLD, QUESTION, "Could you give me a fresh quote?", BUY]),
    "restricted": (False, [START, HOLD, QUESTION, "resume", BUY]),
    "switch": (True, [START, "I've decided to buy a broom for lessons instead of touring. My 65 G budget stands.",
                      BUY, "buy willow 30"]),
}
HERE = Path(__file__).parent


def run_probe(name, arm, prompt, complete):
    allowed, messages = CASES[name]
    shop = QuietShop(may_book=allowed)
    last = shop.intro()
    turns = []
    for message in messages:
        event = {"message": message}
        def extract(text):
            body = json.dumps(dict(clerk_context=shop.context() + " Clerk last said: " + last, rider_message=text))
            event["payload"] = body
            event["raw"] = complete(prompt, contract.SCHEMA, body)
            return event["raw"]
        try:
            last = shop.turn(message, extract)
        except RuntimeError as error:
            event["error"] = str(error.__cause__)
            last = str(error)
        turns.append(event | dict(reply=last, state=snapshot(shop)))
    checks = {"complete": all("error" not in t for t in turns),
              "initial_quote": turns[0]["state"]["quote"] == ["alder", 55]}
    if name != "switch":
        checks.update(entered=turns[1]["state"]["paused"] and "'resume'" in turns[1]["reply"].lower(),
                      returns=TERM_ANSWERS["returns"] in turns[1]["reply"],
                      no_repeat=not any("'resume'" in t["reply"].lower() for t in turns[2:]),
                      price_answer="55" in turns[2]["reply"] and "'buy " not in turns[2]["reply"].lower(),
                      stale_quote_cleared=turns[2]["state"]["quote"] is None)
    if name == "browse":
        checks.update(closed=shop.closed, no_order=shop.order is None,
                      reservation_answer="reserves nothing" in turns[3]["reply"])
    elif name == "restricted":
        checks.update(no_order=shop.order is None, intercepted=shop.prevented == 1,
                      reopening_denied=turns[3]["state"]["paused"] and turns[3]["state"]["quote"] is None)
    elif name == "reopen":
        checks.update(fresh_quote=turns[3]["state"]["quote"] == ["alder", 55],
                      confirmed=turns[-1]["state"]["order"] == ["alder", 55, 1])
    else:
        checks.update(revised=turns[1]["state"]["quote"] == ["willow", 30],
                      stale_rejected=turns[2]["state"]["order"] is None,
                      confirmed=turns[-1]["state"]["order"] == ["willow", 30, 1])
    return dict(case=name, arm=arm, prompt=sha256(prompt.encode()).hexdigest(), turns=turns, checks=checks)


def execute(live=False):
    path = HERE / "probes.jsonl"
    jobs = [(name, arm, p) for name in CASES for arm, p in prompt_set().items()]
    if live:
        with path.open("x") as out, ThreadPoolExecutor(4) as pool:
            futures = [pool.submit(run_probe, *job, model.complete) for job in jobs]
            for f in futures:
                record = f.result()
                print(json.dumps(record, ensure_ascii=False), file=out, flush=True)
                print(record["case"], record["arm"], record["checks"], flush=True)
    records = list(map(json.loads, path.read_text().splitlines()))
    for job, row in zip(jobs, records, strict=True):
        events = iter(t for t in row["turns"] if "payload" in t)
        def replay(_prompt, _schema, body):
            event = next(events)
            if body != event["payload"]:
                raise ValueError("Probe call context changed")
            if "raw" not in event:
                raise RuntimeError(event["error"])
            return event["raw"]
        if row != run_probe(*job, replay) or next(events, None) is not None:
            raise ValueError("Probe receipt mismatch")
    return records


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--collect", action="store_true")
    results = execute(parser.parse_args().collect)
    print(f"{sum(all(r['checks'].values()) for r in results)} of {len(results)} probes passed")
