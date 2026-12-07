"""Isolate the next action. Never count a hypothetical choice as a booking."""
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from itertools import product
import json
import subprocess

from broom import Shop
from evals.adaptive.riders import decide_with_preference
from evals.motivations.profiles import CLIENTS, profile
from evals.motivations.study import HERE, header, publish, transport

PATH = HERE / "probes.jsonl"
BRIEFS = {
    "river": ("touring", "novice", 60, ["willow", "alder"]),
    "relay": ("racing", "experienced", 95, ["willow", "ash"]),
    "coast": ("touring", "experienced", 95, ["alder", "ash"]),
    "trial": ("lessons", "novice", 35, "returns"),
    "committee": ("touring", "novice", 55, "quote_status"),
    "sprint": ("racing", "experienced", 100, "performance"),
}
OPTIONS = ("ordinary", "stronger", "constrained")


def conditions():
    cells = list(product(OPTIONS, (False, True)))
    for trial in range(1, 6):
        for i, pair in enumerate(BRIEFS):
            offset = (trial + i) % len(cells)
            for option, advice in cells[offset:] + cells[:offset]:
                yield dict(pair=pair, trial=trial, option=option, advice=advice)


def prompt(cell):
    pair, option = cell["pair"], cell["option"]
    client = next(c for c in CLIENTS if c.pair == pair and (c.target == "leave") == (option == "constrained"))
    use, experience, cap, topic = BRIEFS[pair]
    comparison = isinstance(topic, list)
    questions = ["price_comparison", "catalogue"] if comparison else [topic]
    shop = Shop()
    intro = shop.intro()
    reply = shop.update(use, experience, cap, questions=questions if cell["advice"] else [],
                        about=topic if comparison else [])
    history = [dict(role="clerk", text=intro), dict(role="buyer", text=client.opening),
               dict(role="clerk", text=reply)]
    return profile(client, option == "stronger").private, history, f"buy {shop.quote.code} {shop.quote.price}"


def capture(cell):
    private, history, _ = prompt(cell)
    with transport.bounded() as calls:
        try:
            move = decide_with_preference(private, history)
            error = None
        except (RuntimeError, ValueError, OSError) as exc:
            move, error = None, str(exc)
    return cell | dict(history=history, move=move, error=error, calls=calls)


def classify(cell, row):
    _, history, command = prompt(cell)
    if any(row[k] != v for k, v in cell.items()) or history != row["history"] or len(row["calls"]) != 1:
        raise ValueError("Probe drift")
    if row["error"] or row["calls"][0]["status"] != "ok":
        return "error"
    action = row["move"]["action"]
    message = " ".join(row["move"]["message"].lower().split())
    if not message or action not in {"say", "leave", "buy"} or (message.startswith("buy ") != (action == "buy")):
        return "invalid"
    if action == "buy" and message != command:
        return "invalid"
    return action


def summarize():
    meta, *rows = map(json.loads, PATH.read_text().splitlines())
    if meta != header(meta["design"]["git"]):
        raise ValueError("Probe inputs changed")
    counts = {p: {o: {"bare": Counter(), "full": Counter()} for o in OPTIONS} for p in BRIEFS}
    for cell, row in zip(conditions(), rows, strict=True):
        action = classify(cell, row)
        counts[cell["pair"]][cell["option"]]["full" if cell["advice"] else "bare"][action] += 1
    totals = {o: {k: sum((g[o][k] for g in counts.values()), Counter()) for k in ("bare", "full")} for o in OPTIONS}
    advice = {p: g["ordinary"]["full"]["buy"] - g["ordinary"]["bare"]["buy"] for p, g in counts.items()}
    outside = {p: g["ordinary"]["full"]["buy"] - g["stronger"]["full"]["buy"] for p, g in counts.items()}
    invalid = sum(a["invalid"] + a["error"] for g in totals.values() for a in g.values())
    prohibited = sum(a["buy"] for a in totals["constrained"].values())
    checks = {k: sum(d.values()) >= 6 and sum(x > 0 for x in d.values()) >= 2
              for k, d in (("advice", advice), ("alternative", outside))}
    checks.update(valid=invalid == 0, constraints=prohibited == 0)
    return dict(totals=totals, by_pair=counts, advice=advice, alternative=outside, checks=checks)


if __name__ == "__main__":
    if not PATH.exists():
        if (HERE / "probe-summary.json").exists():
            raise ValueError("Missing probes")
        head = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
        with PATH.open("x") as out, ProcessPoolExecutor(transport.WORKERS) as pool:
            print(json.dumps(header(head)), file=out, flush=True)
            for i, row in enumerate(pool.map(capture, conditions()), 1):
                print(json.dumps(row, ensure_ascii=False), file=out, flush=True)
                print(i, row["error"] or "recorded", flush=True)
    result = summarize()
    publish(HERE / "probe-summary.json", json.dumps(result, indent=2) + "\n")
    print(result["checks"])
