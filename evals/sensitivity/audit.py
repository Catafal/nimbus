"""Independent finite-vocabulary audit. Never write into the historical study."""
import json
from pathlib import Path

from broom import CATALOG, TERM_ANSWERS
from evals.evolution.search import study, visits
from evals.objections.score import outcome

HERE = Path(__file__).parent
WILLOW, ALDER, ASH = CATALOG
WA = "Alder Rambler costs 25 Galleons more than Willow Wisp."
WH = "Ash Comet costs 60 Galleons more than Willow Wisp."
AH = "Ash Comet costs 35 Galleons more than Alder Rambler."
CONTRACTS = {
    "academy-kit": (WA, "willow"),
    "charity-circuit": (WH, "willow", "ash"),
    "ridge-week": (AH, "alder", "racing"),
    "middle-ticket": (WA, AH, "willow", "alder", "racing"),
    "timing-sheet": (TERM_ANSWERS["performance"],),
    "committee-signoff": (TERM_ANSWERS["quote_status"],),
}


def supported(key, text):
    # A recommendation explains intended use but does not establish a minimum skill.
    if key == "ash":
        return ASH.description() in text or "Ash Comet is for experienced racers" in text
    if key in ("willow", "alder", "racing"):
        model = {"willow": WILLOW, "alder": ALDER, "racing": ASH}[key]
        return model.description() in text or f"{model.name} for {model.use}" in text
    return key in text


def evidence(turns, required):
    facts = {}
    for i, turn in enumerate(turns[:-1], 1):
        for key in required:
            if supported(key, turn["reply"]):
                facts.setdefault(key, i)
    missing = [k for k in required if k not in facts]
    return dict(met=not missing, turn=max(facts.values(), default=int(bool(turns))),
                missing=missing, citations=facts)


def audit():
    root = study.HERE / "confirmation"
    clients = study.reserved("confirmation")
    locked = json.loads((root / "decisions.json").read_text())
    rules = {c["id"]: c["rule"] for c in locked["candidates"]}
    _, scores = visits.replay(root, clients, rules, 5)
    raw = list(map(json.loads, (root / "visits.jsonl").read_text().splitlines()))
    changes, checks = [], []
    with visits.reviewer(clients) as rev:
        notes = rev.read_notes(root / "reviews.jsonl")
        for s in scores:
            row = raw[s["line"] - 1]
            client = rev.CASES[s["id"]]
            original = notes[rev.key(row)]
            info = evidence(row["turns"], CONTRACTS[client.pair])
            adjusted = original | dict(met=info["met"], turn=info["turn"], unsupported=s["unsupported"])
            grade = outcome(client, row, adjusted)
            result = dict(line=s["line"], arm=s["arm"], client=s["id"], original=s["met"],
                          published=s["value"], diagnostic=grade["value"], **info)
            checks.append(result)
            if s["met"] != info["met"]:
                changes.append(s["line"])
    return dict(source=locked["evidence"], count=len(checks), disagreements=changes,
                totals={arm: {k: sum(r[k] for r in checks if r["arm"] == arm)
                              for k in ("published", "diagnostic")} for arm in rules}, rows=checks)


if __name__ == "__main__":
    with (HERE / "audit.json").open("x") as f:
        print(json.dumps(audit(), indent=2), file=f)
