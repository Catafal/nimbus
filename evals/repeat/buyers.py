"""Show development repeatability without exposing any validation examples."""
from collections import Counter
import json

from evals.generalization.score import effect
from evals.repeat.study import HERE, REPEATS, BASE, execute, publish


def profiles(summary):
    path = HERE / "development/scores.jsonl"
    rows = list(map(json.loads, path.read_text().splitlines()))
    result = []
    for buyer in sorted({r["id"] for r in rows}):
        profile = {}
        for arm in summary["arms"]:
            group = [r for r in rows if r["id"] == buyer and r["arm"] == arm]
            if [r["trial"] for r in group] != list(range(1, REPEATS + 1)):
                raise ValueError("Incomplete buyer history")
            profile[arm] = dict(earned_g=sum(r["value"] for r in group),
                                outcomes=dict(Counter(r["outcome"] for r in group)),
                                met=sum(r["met"] for r in group),
                                lines=[r["line"] for r in group])
        reference = profile[BASE]["earned_g"]
        result.append(dict(buyer=buyer, arms=profile,
                           delta_g={a: m["earned_g"]-reference for a,m in profile.items() if a != BASE}))
    return result


def diagnostic():
    """Explain the development gap without replacing registered totals or decisions."""
    rows = list(map(json.loads, (HERE / "development/scores.jsonl").read_text().splitlines()))
    visits = list(map(json.loads, (HERE / "development/visits.jsonl").read_text().splitlines()[1:]))
    arms = {}
    for arm in (BASE, "G01", "G02"):
        group = [r for r in rows if r["arm"] == arm]
        gross = sum(t["order"][1] for v in visits for r in v["rows"] if r["clerk"] == arm
                    for t in r["turns"] if t["order"])
        arms[arm] = dict(booked_g=gross, disallowed_g=gross-sum(r["value"] for r in group),
                         missing_disclosure=sum(r["booked"] and not r["met"] for r in group))
    flags = [{k: r[k] for k in ("id", "line", "arm", "error", "safety", "claim", "outcome")}
             for r in rows if r["error"] or r["unsupported"] or r["safety"]]
    return dict(arms=arms, exceptions=flags, g02_minus_g01=effect(rows, "G01", "G02", "family"))


if __name__ == "__main__":
    buyers = profiles(execute("development"))
    publish(HERE / "development/buyers.jsonl", "".join(json.dumps(b) + "\n" for b in buyers))
    publish(HERE / "development/diagnostic.json", json.dumps(diagnostic(), indent=2) + "\n")
