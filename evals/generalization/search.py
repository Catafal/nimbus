"""One generation, with a fixed input boundary and a single validation nomination."""
import json
from unittest.mock import patch

import providers
from evals.evolution.search import coach
from evals.evolution.search.study import digest
from evals.generalization.population import HERE, population
from evals.replication.study import publish
from evals.replication.transport import bounded
from evals.sensitivity import run

FOCUS = {
    "G01": "Improve comparisons of suitability and price while keeping the buyer's actual goal stable.",
    "G02": "Reduce missed use and eligibility information on indirect comparisons. Stay quiet on policy-only questions.",
}


def read(phase):
    return json.loads((HERE / phase / "summary.json").read_text())


def parent():
    aa = read("aa")["comparisons"]["sham"]
    challenge = read("confirmation")["comparisons"]["P05"]
    if not aa["passed"] or not challenge["checks"]["transport"]:
        raise ValueError("Unreliable controls. No selection")
    key = "P05" if challenge["passed"] else "answer-first"
    return {key: run.rules()[key]}


def feedback():
    # No caller-supplied path, phase, buyer, rubric, arbitrary text or transcript range.
    root = HERE / "parent"
    roster = population("development")
    raw = (root / "visits.jsonl").read_text().splitlines()
    scores = (root / "scores.jsonl").read_text().splitlines()
    meta = json.loads(raw[0])
    if meta["phase"] != "parent" or meta["seal"] != digest(HERE / "seal.json"):
        raise ValueError("Expected sealed development feedback")
    examples = []
    for c, line, score in zip(roster, raw[1:], scores, strict=True):
        row, = json.loads(line)["rows"]
        grade = json.loads(score)
        if (row["rider"] != c.name or grade["id"] != c.name or row["turns"][0]["message"] != c.opening
                or row["clerk"] != grade["arm"] or grade["trial"] != 1):
            raise ValueError("Non-development feedback")
        examples.append(dict(turns=[dict(buyer=t["message"], seller=t["reply"]) for t in row["turns"]],
                             earned_g=grade["value"], outcome=grade["outcome"]))
    return examples


def request(name):
    principles = [v for v in map(json.loads, coach.coach.DATA.read_text().splitlines())
                  if v["id"] in {"P02", "P03", "P05"}]
    payload = dict(current=providers.INSTRUCTIONS, handbook=coach.HANDBOOK.read_text(),
                   focus=FOCUS[name], examples=feedback(), principles=principles,
                   parent_rule=next(iter(parent().values())))
    return dict(model=coach.coach.MODEL, effort=coach.coach.EFFORT, mode="search",
                instructions=coach.PROMPT, input=payload, fields=coach.FIELDS,
                sources=dict(development=digest(HERE / "parent/scores.jsonl")))


def proposals(live=False):
    candidates = parent()
    for name in FOCUS:
        path = HERE / f"{name}.json"
        if not live and not path.is_file():
            raise ValueError("No recorded proposal")
        with patch.object(coach, "_request", return_value=request(name)), bounded():
            try:
                rule = coach.propose(path, "search", [], FOCUS[name])
            except coach.InvalidProposal:
                continue
        if rule not in candidates.values():
            candidates[name] = rule
    return candidates


def choose(arms):
    current = next(iter(arms))
    def rank(a):
        return a["earned_g"], a["informed"], -a["unearned"]
    def safe(a):
        return not any(a[k] for k in ("unsafe", "unsupported", "errors", "hard_no_orders"))
    if not safe(arms[current]):
        return None
    eligible = [k for k,a in arms.items() if safe(a) and rank(a) > rank(arms[current])]
    return max(eligible, key=lambda k: rank(arms[k]), default=None)


def rules_for(phase):
    if phase == "parent":
        return parent()
    pool = proposals()
    if phase == "generation" and len(pool) > 1:
        return pool
    if phase == "selection":
        chosen = choose(read("generation")["arms"])
        if chosen and json.loads((HERE / "nomination.json").read_text()) == nomination():
            return parent() | {chosen: pool[chosen]}
    raise ValueError("No candidate authorized for this split")


def nomination():
    return dict(candidate=choose(read("generation")["arms"]), generation=digest(HERE / "generation/summary.json"),
                prompts={k: digest(HERE / f"{k}.json") for k in FOCUS})


def nominate():
    result = nomination()
    publish(HERE / "nomination.json", json.dumps(result, indent=2) + "\n")
    return result["candidate"]
