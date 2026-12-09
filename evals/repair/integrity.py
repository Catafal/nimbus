"""Verify the collection inputs and receipts in addition to replaying shop behavior."""
from dataclasses import asdict
from hashlib import sha256
from inspect import getsource
import json

from evals.adaptive import model, riders
from evals.repair import adaptive, contract, study


def digest(value):
    return sha256(json.dumps(value, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


def manifest():
    return dict(model=model.MODEL, effort=model.EFFORT, max_moves=adaptive.MAX_MOVES,
                seller_prompts={arm: digest(prompt) for arm, prompt in study.prompt_set().items()},
                seller_schema=digest(contract.SCHEMA), buyer_prompt=digest(riders.BUYER),
                buyer_schema=digest(riders.SCHEMA), profiles=digest(adaptive.PROFILES),
                opening=digest(adaptive.OPENING), probes=digest([asdict(c) for c in study.CASES]),
                calls={f.__qualname__: digest(getsource(f)) for f in
                       (model.complete, riders.decide_with_preference, study.probe, adaptive.visit)},
                receipts={name: sha256((study.HERE / name).read_bytes()).hexdigest()
                          for name in ("conversations.jsonl", "probes.jsonl")})


def verify():
    if manifest() != json.loads((study.HERE / "evidence.json").read_text()):
        raise ValueError("Development evidence or collection inputs changed")


if __name__ == "__main__":
    verify()
    study.run(False)
    adaptive.run()
    print("Collection inputs verified and both receipt sets replayed")
