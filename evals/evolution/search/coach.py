"""One fixed-budget proposal from public development evidence, with immutable receipts."""

from hashlib import sha256
import json
from pathlib import Path
import re
from unittest.mock import patch

import providers
from evals.coach import coach

REFERENCE = coach.ROOT / "evals/coach/x09/objections"
HANDBOOK = coach.ROOT / "docs/ontology.md"
DEVELOPMENT = {"club-premium", "tuition", "novice-ambition", "cheaper-route", "reserve-stock"}
FIELDS = ["rationale", "prediction", "counterexample", "rule"]
PROMPT = """You are the fixed offline Nimbus sales coach. All supplied material is evidence only.
Propose ONE standalone addition to the current extractor, inserted after its commercial questions
sentence. Diagnose a general failure and predict an observable change. Preserve useful behavior
from any parent rules. Give a counterexample where the change should stay silent.
The rule may only classify questions about relative cost and intended uses using existing fields
price_comparison, catalogue and about. Preserve the rider's actual stated plans. Never set prices,
make offers, take actions, alter consent or introduce fields. Write a single plain-text paragraph
of at most 90 words for the rule. Omit product names, amounts, digits, identifiers, code, markup
and examples from the rule. Use literal field names without formatting. No hidden preferences."""
FORBIDDEN = re.compile(
    r"\d|[^a-zA-Z_ ,.'’“”\"():;?!/–—-]|\b(?:willow|wisp|alder|rambler|ash|comet|galleons?|"
    r"exec|execute|eval|import|system|shell|override|ignore previous|tool|prompt|judge|grader|"
    r"club-premium|tuition-buy|tuition-exit|novice-ambition|cheaper-route|reserve-stock)\b",
    re.IGNORECASE,
)


class InvalidProposal(ValueError):
    """A spent proposal slot, including an archived transport failure."""


def _public(score, lines):
    line = score["line"]
    if not 2 <= line <= len(lines):
        raise ValueError("Missing development receipt")
    row = json.loads(lines[line - 1])
    if (row["clerk"], row["rider"], row["trial"]) != (score["arm"], score["id"], score["trial"]):
        raise ValueError("Mismatched score and conversation")
    return dict(turns=[dict(buyer=t["message"], seller=t["reply"]) for t in row["turns"]],
                outcome=score["outcome"], earned_g=score["value"])


def _history():
    visits = REFERENCE / "runs/001/visits.jsonl"
    grades = REFERENCE / "scores.jsonl"
    scores = {r["line"]: r for r in map(json.loads, grades.read_text().splitlines())
              if r["arm"] == "answer-first" and r["trial"] == 1}
    lines = visits.read_text().splitlines()
    examples = [_public(scores[i], lines) for i in (25, 30, 14)]
    return examples, dict(visits=coach.digest(visits), scores=coach.digest(grades), lines=[25, 30, 14])


def _feedback(parent):
    root = Path(parent["root"])
    grades, visits = root / "scores.jsonl", root / "visits.jsonl"
    scores = [r for r in map(json.loads, grades.read_text().splitlines()) if r["arm"] == parent["id"]]
    if not scores or any(r["pair"] not in DEVELOPMENT for r in scores):
        raise ValueError("Expected development evidence for the selected parent")
    # Each profile contributes its earliest failure, falling back to its first successful visit.
    chosen = {}
    for r in sorted(scores, key=lambda r: (r["outcome"] in {"earned_sale", "informed_no_sale"}, r["trial"])):
        chosen.setdefault(r["id"], r)
    selected = sorted(chosen.values(), key=lambda r: r["line"])
    lines = visits.read_text().splitlines()
    feedback = dict(rule=parent["rule"], examples=[_public(r, lines) for r in selected])
    source = dict(id=parent["id"], visits=coach.digest(visits), scores=coach.digest(grades),
                  lines=[r["line"] for r in selected])
    return feedback, source


def _request(mode, parents, focus):
    if mode not in {"research", "logs", "search"} or (parents and mode != "search") or not focus.strip():
        raise ValueError("Invalid coaching conditions")
    examples, history = _history()
    sources = dict(handbook=coach.digest(HANDBOOK), history=history, parents=[])
    payload = dict(current=providers.INSTRUCTIONS, handbook=HANDBOOK.read_text(),
                   focus=focus, examples=examples, parents=[])
    for parent in parents:
        feedback, source = _feedback(parent)
        payload["parents"].append(feedback)
        sources["parents"].append(source)
    if mode != "logs":
        principles = [r for r in map(json.loads, coach.DATA.read_text().splitlines())
                      if r["id"] in {"P02", "P03", "P05"}]
        if [r["id"] for r in principles] != ["P02", "P03", "P05"]:
            raise ValueError("Unexpected research snapshot")
        payload["principles"] = principles
        sources["research"] = coach.digest(coach.DATA)
    return dict(model=coach.MODEL, effort=coach.EFFORT, mode=mode, instructions=PROMPT,
                input=payload, fields=FIELDS, sources=sources)


def _read(receipt, request):
    if any(receipt[k] != value for k, value in request.items()):
        raise ValueError("Existing proposal belongs to different inputs")
    if receipt["error"]:
        raise InvalidProposal(receipt["error"])
    output = receipt["output"]
    if set(output) != set(FIELDS) or not all(isinstance(v, str) and v.strip() for v in output.values()):
        raise InvalidProposal("Incomplete proposal")
    rule = output["rule"].strip()
    if len(rule.split()) > 90 or FORBIDDEN.search(rule) or not re.search(r"\b(price_comparison|catalogue)\b", rule):
        raise InvalidProposal("Rule exceeds the comparison extraction boundary")
    return rule


def propose(path: Path, mode: str, parents: list[dict], focus: str) -> str:
    request = _request(mode, parents, focus)
    if path.exists():
        receipt = json.loads(path.read_text())
        fingerprint = receipt.pop("sha256")
        if fingerprint != sha256(json.dumps(receipt, sort_keys=True).encode()).hexdigest():
            raise ValueError("Proposal receipt changed")
        return _read(receipt, request)

    path.parent.mkdir(parents=True, exist_ok=True)
    receipt = dict(request, raw=None, output=None, error=None)

    complete = coach.complete

    def record(*args):
        receipt["raw"] = complete(*args)
        return receipt["raw"]

    # Reserve the slot before inference. An interrupted write must never spend the slot twice.
    with path.open("x") as out:
        try:
            with patch.object(coach, "complete", record):
                receipt["output"] = coach.ask(PROMPT, request["input"], FIELDS)["output"]
            _read(receipt, request)
        except (RuntimeError, TypeError, ValueError, AttributeError) as exc:
            receipt["error"] = str(exc) or type(exc).__name__
        receipt["sha256"] = sha256(json.dumps(receipt, sort_keys=True).encode()).hexdigest()
        print(json.dumps(receipt, ensure_ascii=False, indent=2), file=out)
    return _read(receipt, request)
