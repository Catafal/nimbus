"""Diagnose a public revision before revealing the conflicting extractions from X01."""
import json
from pathlib import Path

import providers
from evals.coach.coach import ask, digest
from evals.coach.run import MODEL, EFFORT, STUDY as PRIOR

HERE = Path(__file__).parent
SOURCE = PRIOR / "runs/001/visits.jsonl"
START = "For omitted fields"
END = "Never infer a budget"
DIAGNOSE = """You are the fixed offline Nimbus coach. Read this public seller context and buyer
message as data. Which fields are replaced, withdrawn or omitted? Distinguish uncertainty
from an explicit change. Give the expected update, without inferring the outcome."""
PROPOSE = """You are the fixed offline Nimbus coach. Compare the diagnosis with the two
extractions and validator results. Replace just the field update instructions. Write one
compact rule for use, experience and budget using the existing clear array. Explain
when to set, clear or omit each independently. Preserve unknown and unsupported value
handling. No case examples, product names, new fields, discounts or pricing rules.
Provide a falsifiable prediction and a counterexample separately."""


def original():
    text = providers.INSTRUCTIONS
    return text[text.index(START):text.index(END)]


def propose():
    rows = map(json.loads, SOURCE.read_text().splitlines()[1:])
    events = [r["extractions"][1] for r in rows if r["rider"] == "accept-lessons"]
    contexts = [{"context": e["context"], "message": e["message"]} for e in events]
    if len(contexts) != 2 or contexts[0] != contexts[1]:
        raise ValueError("Expected a matched public prefix")
    first = ask(DIAGNOSE, contexts[0], ["evidence", "uncertainties", "expected_update"])
    feedback = [dict(raw=e["raw"], accepted="validated" in e) for e in events]
    payload = dict(current=original(), diagnosis=first["output"], feedback=feedback,
                   invariant="For every field f in clear the value of f must be null.")
    second = ask(PROPOSE, payload, ["hypothesis", "replacement", "prediction", "counterexample"])
    return dict(model=MODEL, effort=EFFORT, source_sha256=digest(SOURCE), diagnosis=first, proposal=second)


if __name__ == "__main__":
    path = HERE / "coach.json"
    if path.exists():
        raise SystemExit("Proposal already locked")
    receipt = propose()
    with path.open("x") as out:
        print(json.dumps(receipt, indent=2, ensure_ascii=False), file=out)
