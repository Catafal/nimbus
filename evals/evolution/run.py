"""Capture matched commercial visits with a common prefix through the first X10 cue."""

import argparse
from concurrent.futures import ProcessPoolExecutor
from copy import deepcopy
import json
from pathlib import Path
import subprocess
from unittest.mock import patch

from evals.coach.x09 import run as seller
from evals.coach.x10 import pilot
from evals.objections.cases import Prospect

HERE = Path(__file__).parent
ARMS = ("answer-first", "X09", "X10")
SUITES = (*seller.SUITES, "indirect")


def cases(suite):
    if suite != "indirect":
        return seller.SUITES[suite]
    records = map(json.loads, (HERE / "indirect.jsonl").read_text().splitlines())
    return [Prospect(**{k: v for k, v in r.items() if k != "checks"}) for r in records]


def schedule(suite, trial):
    if trial not in seller.TRIALS:
        raise ValueError("Invalid sweep")
    clients = cases(suite)
    if len(clients) != 40 or len({c.name for c in clients}) != 40:
        raise ValueError("Expected 40 distinct shoppers")
    jobs = []
    for i, client in enumerate(clients):
        offset = (i + trial - 1) % len(ARMS)
        jobs.append((client, trial, ARMS[offset:] + ARMS[:offset]))
    return jobs


def header(suite, trial, head):
    meta = seller.header("objections" if suite == "indirect" else suite, trial, head)
    paths = [HERE / "run.py", HERE / "plan.md", pilot.HERE / "pilot.py"]
    if suite == "indirect":
        paths.append(HERE / "indirect.jsonl")
    meta["files"].update({str(p.relative_to(seller.ROOT)): seller.digest(p) for p in paths})
    meta["prompts"]["X10"] = meta["prompts"]["X09"]
    return meta | dict(
        suite=suite, arms=list(ARMS),
        schedule=[[c.name, list(order)] for c, _, order in schedule(suite, trial)],
    )


def capture(job):
    client, trial, order = job
    first, *others = order
    classify, decide = seller.classify, seller.decide_with_preference
    moves, split = [], {}

    def play(label, interpret, next_move):
        with (
            patch.object(seller, "CUE", pilot.CUE if label == "X10" else seller.CUE),
            patch.object(seller, "classify", interpret),
            patch.object(seller, "decide_with_preference", next_move),
        ):
            row = seller.capture((client, "X09" if label == "X10" else label, trial))
        return row | {"clerk": label}

    def buyer(private, history):
        move = decide(private, history)
        moves.append(move)
        return move

    def route(arm, message, context, trace):
        if not split and pilot.CUE.search(message):
            split.update(turn=len(moves) + 1, index=len(trace))
        return classify(arm, message, context, trace)

    reference = play(first, route, buyer)

    def continuation(label):
        if not split:
            return deepcopy(reference) | {"clerk": label}
        prefix = iter(moves[:split["turn"] - 1])

        def replay_buyer(private, history):
            return next(prefix, None) or decide(private, history)

        def replay_route(arm, message, context, trace):
            if len(trace) >= split["index"]:
                return classify(arm, message, context, trace)
            event = deepcopy(reference["extractions"][len(trace)])
            if (message, context) != (event["message"], event["context"]):
                raise ValueError("Shared conversation drifted")
            trace.append(event)
            return event["validated"]

        return play(label, replay_route, replay_buyer)

    arms = {first: reference, **{label: continuation(label) for label in others}}
    result = dict(first=first, split=split or None, arms=arms)
    verify(result)
    return result


def verify(pair):
    arms = pair["arms"]
    if set(arms) != set(ARMS) or pair["first"] not in arms:
        raise ValueError("Wrong seller set")
    ref = arms[pair["first"]]
    for label, row in arms.items():
        if row["clerk"] != label or (row["rider"], row["trial"]) != (ref["rider"], ref["trial"]):
            raise ValueError("Incorrect visit identity")
        events = row["extractions"]
        if pair["split"] is None:
            if row != ref | {"clerk": label} or any(pilot.CUE.search(e["message"]) for e in events):
                raise ValueError("Invalid terminal tie")
            continue
        i, j = pair["split"]["turn"] - 1, pair["split"]["index"]
        turns = row["turns"]
        if not (0 <= i < len(turns) and 0 <= j < len(events)):
            raise ValueError("Missing split evidence")
        if turns[:i] != ref["turns"][:i] or events[:j] != ref["extractions"][:j]:
            raise ValueError("Divergent prefix")
        event = events[j]
        if (
            event["message"] != turns[i]["message"].strip()
            or turns[i]["action"] != ref["turns"][i]["action"]
            or not pilot.CUE.search(event["message"])
            or any(pilot.CUE.search(e["message"]) for e in events[:j])
            or any(event[k] != ref["extractions"][j][k] for k in ("context", "message"))
        ):
            raise ValueError("Incorrect branch point")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("suite", choices=SUITES)
    parser.add_argument("trial", type=int, choices=seller.TRIALS)
    parser.add_argument("--workers", type=int, default=4)
    args = parser.parse_args()
    if args.workers < 1:
        parser.error("Use a positive number of workers")
    head = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=seller.ROOT, text=True).strip()
    meta = header(args.suite, args.trial, head)
    jobs = schedule(args.suite, args.trial)
    path = HERE / args.suite / f"{args.trial:03}.jsonl"
    path.parent.mkdir(exist_ok=True)
    with path.open("x") as out, ProcessPoolExecutor(args.workers) as pool:
        print(json.dumps(meta), file=out, flush=True)
        for pair in pool.map(capture, jobs):
            print(json.dumps(pair, ensure_ascii=False), file=out, flush=True)
            print(pair["first"], pair["split"], [r["end"] for r in pair["arms"].values()], flush=True)


if __name__ == "__main__":
    main()
