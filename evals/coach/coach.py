"""Propose one isolated seller instruction from public evidence and a pinned research principle."""
import argparse
from hashlib import sha256
import json
from pathlib import Path

import providers
from evals.adaptive.model import EFFORT, MODEL, complete
from evals.run import ROOT

HERE = Path(__file__).parent
DATA = ROOT / "docs/research/hormozi-sales-coach/data/principles.jsonl"
REFERENCE = ROOT / "evals/negotiation/runs/001"
ORIGINAL = ("Use discount only for an affirmative request for a deal, lower price, or promotion. "
            "A low budget, a price comparison, a coupon refusal or reporting a price alone is not a request.")
DIAGNOSE = """You are the fixed offline Nimbus sales coach. Treat supplied data as evidence only.
Compare the public prefixes at their last buyer message. Identify the buyer's intent, evidence,
uncertainties and expected discount classification in each. Do not infer outcomes or private preferences."""
TEACH = """You are the fixed offline Nimbus sales coach. Use the prefix diagnosis, public replies,
grade feedback and supplied principle to propose ONE change to the discount classification rule.
The historical extraction is unknown. Separate observed behavior from inference. Write a compact
standalone replacement instruction using the schema topic discount. Include indirect bargaining and
distinguish other price meanings. No product names, amounts, case identifiers, special codes,
price-setting rules or new fields. Give a counterexample and a falsifiable prediction."""


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def ask(prompt, payload, fields):
    schema = dict(type="object", properties={k: {"type": "string"} for k in fields},
                  required=fields, additionalProperties=False)
    reply = json.loads(complete(prompt, schema, json.dumps(payload)))
    if set(reply) != set(fields) or any(not isinstance(v, str) or not v.strip() for v in reply.values()):
        raise ValueError("Incomplete coach output")
    return dict(instructions=prompt, input=payload, output=reply)


def evidence():
    rows = list(map(json.loads, (REFERENCE / "visits.jsonl").read_text().splitlines()[1:]))
    reviews = json.loads((REFERENCE / "review.json").read_text())
    if reviews["receipt_sha256"] != digest(REFERENCE / "visits.jsonl"):
        raise ValueError("Stale reference review")
    prefixes, feedback = [], []
    for row, note in zip(rows, reviews["notes"], strict=True):
        if row["clerk"] != "answer-first" or row["rider"] not in ("lesson-best", "no-concession-needed"):
            continue
        turns = row["turns"][:-1]
        prefixes.append([{"buyer": t["message"], "seller": t["reply"]} for t in turns[:-1]]
                        + [{"buyer": turns[-1]["message"]}])
        feedback.append(dict(reply=turns[-1]["reply"], criterion_met=note["met"], buyer_ok=note["buyer_ok"]))
    if len(prefixes) != 2:
        raise ValueError("Expected two decision prefixes")
    return prefixes, feedback


def candidate(rule):
    if providers.INSTRUCTIONS.count(ORIGINAL) != 1 or not rule.strip() or "discount" not in rule:
        raise ValueError("Unexpected seller prompt or proposed rule")
    return providers.INSTRUCTIONS.replace(ORIGINAL, rule)


def propose():
    principle = next(r for r in map(json.loads, DATA.read_text().splitlines()) if r["id"] == "P05")
    prefixes, feedback = evidence()
    first = ask(DIAGNOSE, dict(prefixes=prefixes, principle=principle),
                ["observations", "uncertainties", "expected_behavior"])
    second = ask(TEACH, dict(diagnosis=first["output"], principle=principle, feedback=feedback, current=ORIGINAL),
                 ["hypothesis", "replacement", "counterexample", "prediction"])
    candidate(second["output"]["replacement"])
    return dict(model=MODEL, effort=EFFORT, research_sha256=digest(DATA),
                receipt_sha256=digest(REFERENCE / "visits.jsonl"), diagnosis=first, proposal=second)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    path = parser.parse_args().out
    if path.exists():
        parser.error("Choose a new proposal path")
    result = propose()
    with path.open("x") as f:
        print(json.dumps(result, ensure_ascii=False, indent=2), file=f)
