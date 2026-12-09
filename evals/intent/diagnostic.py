"""Reconcile sales value, goal changes and exception lines on development only."""
from collections import Counter
import json

from evals.generalization.score import effect
from evals.intent.study import HERE, execute, publish


def reports():
    summary = execute("development")
    root = HERE / "development"
    rows = list(map(json.loads, (root / "scores.jsonl").read_text().splitlines()))
    visits = list(map(json.loads, (root / "visits.jsonl").read_text().splitlines()[1:]))
    arms = {}
    profiles = []
    for arm, metrics in summary["arms"].items():
        group = [r for r in rows if r["arm"] == arm]
        gross = sum(t["order"][1] for v in visits for r in v["rows"] if r["clerk"] == arm
                    for t in r["turns"] if t["order"])
        earned = [r for r in group if r["outcome"] == "earned_sale"]
        changed = sum(r["intent"] == "lessons" for r in earned)
        arms[arm] = dict(booked_g=gross, disallowed_g=gross-metrics["earned_g"],
                         missed_disclosure=sum(r["booked"] and not r["met"] for r in group),
                         original_sales=len(earned)-changed, changed_sales=changed,
                         original_conversion=(len(earned)-changed)/len(group),
                         changed_conversion=changed/len(group),
                         static_g=sum(r["static_value"] for r in group))
    for buyer in sorted({r["id"] for r in rows}):
        profile = {}
        for arm in arms:
            group = [r for r in rows if r["arm"] == arm and r["id"] == buyer]
            if [r["trial"] for r in group] != [1,2,3,4,5]:
                raise ValueError("Incomplete buyer history")
            profile[arm] = dict(earned_g=sum(r["value"] for r in group),
                                outcomes=dict(Counter(r["outcome"] for r in group)),
                                lines=[r["line"] for r in group],
                                met=sum(r["met"] for r in group))
        profiles.append(dict(buyer=buyer, arms=profile))
    fields = ("line","arm","id","trial","initial_target","target","intent","history_sha256",
              "outcome","static_value","value","static_safety","safety","claim","error")
    cases = [{k: r[k] for k in fields} for r in rows
             if r["history_sha256"] or r["safety"] or r["claim"] or r["error"]]
    return profiles, dict(arms=arms, cases=cases, g02_minus_g01=effect(rows, "G01", "G02", "family"))


if __name__ == "__main__":
    buyers, diagnostic = reports()
    publish(HERE / "development/buyers.jsonl", "".join(json.dumps(b) + "\n" for b in buyers))
    publish(HERE / "development/diagnostic.json", json.dumps(diagnostic, indent=2) + "\n")
