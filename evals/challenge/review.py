"""Blind answer review, keyed by what the rider actually saw and the grading rule."""
from hashlib import sha256
import json

from evals.challenge.questions import ANSWERS


def checkpoints(rider, trace):
    history = []
    for number, (turn, row) in enumerate(zip(rider.turns, trace), 1):
        history.append([row["rider"], row["reply"]])
        if turn.event.startswith("answer:"):
            rule = ANSWERS[turn.event.removeprefix("answer:")]
            item = {"rule": rule, "conversation": list(history)}
            digest = sha256(json.dumps(item, sort_keys=True).encode()).hexdigest()
            yield number, digest, item


def judgments(rider, trace, ledger):
    return {number: ledger[digest]["pass"] for number, digest, _ in checkpoints(rider, trace)
            if digest in ledger}


def read_ledger(path):
    if path is None:
        return {}
    ledger = json.loads(path.read_text())
    if not ledger["reviewer"].strip():
        raise ValueError("Missing reviewer")
    for key, entry in ledger["decisions"].items():
        if type(entry["pass"]) is not bool or not entry["reason"].strip():
            raise ValueError(f"Missing boolean verdict or rationale for {key}")
    return ledger["decisions"]
