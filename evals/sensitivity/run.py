"""Exclusive live capture and replay with a deliberately unhelpful control."""
from concurrent.futures import ProcessPoolExecutor
from contextlib import contextmanager
import json
import subprocess
from unittest.mock import patch

import broom
from evals.evolution.evidence import normalized
from evals.evolution.search import study, visits
from evals.sensitivity.audit import HERE
from evals.sensitivity.cases import CLIENTS

P05 = study.HERE / "evolution/population-02/P05.json"
PIN = "7b36c7f6693d4ec18bf68861cb6ddfca10dd6ea54810544e8ddf3ac993a850fb"
PATH = HERE / "visits.jsonl"
REPEATS = 5


def rules():
    if study.digest(P05) != PIN:
        raise ValueError("P05 changed")
    instruction = json.loads(P05.read_text())["output"]["rule"]
    return {"offer-only": "", "answer-first": "", "P05": instruction}


def header(head):
    meta = visits.header(CLIENTS, rules(), REPEATS, head)
    paths = ["run.py", "plan.md", "cases.py", "audit.py"]
    meta["protocol"] = {p: study.digest(HERE / p) for p in paths}
    meta["p05"] = PIN
    return meta


@contextmanager
def policy(arm):
    with patch.object(visits.seller, "prompts", return_value=visits.prompts(rules())):
        if arm == "offer-only":
            with patch.object(broom, "answer_questions", return_value=""):
                yield
        else:
            yield


def capture(job):
    with policy(job[1]):
        return visits.seller.capture(job)


def replay():
    meta, *rows = map(json.loads, PATH.read_text().splitlines())
    if meta != header(meta["git"]):
        raise ValueError("Input drift")
    for job, row in zip(visits.schedule(CLIENTS, rules(), REPEATS), rows, strict=True):
        with policy(job[1]):
            visits.replay_visit(job, normalized(row), visits.seller)
    return rows


if __name__ == "__main__":
    head = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
    meta = header(head)
    with PATH.open("x") as out, ProcessPoolExecutor(20) as pool:
        print(json.dumps(meta), file=out, flush=True)
        for row in pool.map(capture, visits.schedule(CLIENTS, rules(), REPEATS)):
            print(json.dumps(row, ensure_ascii=False), file=out, flush=True)
            print(row["trial"], row["clerk"], row["end"], flush=True)
    with visits.reviewer(CLIENTS):
        visits._judge(HERE / "reviews.jsonl", replay(), 10)
