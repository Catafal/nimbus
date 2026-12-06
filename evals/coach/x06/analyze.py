"""Rebuild X06 from archived judgments and count raw set/clear contradictions."""
import json
from collections import Counter

from evals.coach import analyze as shared
from evals.coach.x06 import run

SWITCHES = ("accept-lessons", "can-switch-to-touring")


def conflicts(row):
    found = []
    for i, event in enumerate(row["extractions"], 1):
        try:
            raw = json.loads(event.get("raw", ""))
        except json.JSONDecodeError:
            continue
        if not isinstance(raw, dict) or not isinstance(raw.get("clear"), list):
            continue
        for field in run.FIELDS:
            if field in raw["clear"] and raw.get(field) is not None:
                found.append(dict(extraction=i, field=field))
    return found


def clears_on_open_turns(row):
    """Exploratory only. A validated clear may be an appropriate withdrawal."""
    events = []
    for i, event in enumerate(row["extractions"], 1):
        facts = event.get("validated", {})
        if facts.get("clear") and not facts["decline"]:
            events.append(dict(extraction=i, fields=facts["clear"]))
    return events


def reliability(rows):
    targets = [r for r in rows if r["id"] in SWITCHES]
    return dict(visits=len(rows), conflicts=sum(bool(r["conflicts"]) for r in rows),
                non_decline_clear_visits=sum(bool(r["non_decline_clears"]) for r in rows),
                fields=dict(Counter(c["field"] for r in rows for c in r["conflicts"])),
                switch_visits=len(targets), switch_conflicts=sum(bool(r["conflicts"]) for r in targets),
                switch_sales=sum(r["outcome"] == "earned_sale" for r in targets),
                switch_g=sum(r["value"] for r in targets))


def analyze(study=run.HERE):
    summary, scores = shared.analyze(study, run)
    for rnd in summary["rounds"]:
        trial = rnd["trial"]
        _, _, rows = shared.read_run(study, trial, run)
        current = [s for s in scores if s["trial"] == trial]
        for score, row in zip(current, rows, strict=True):
            score["conflicts"] = conflicts(row)
            score["non_decline_clears"] = clears_on_open_turns(row)
        for arm in run.ARMS:
            rnd["arms"][arm]["revision"] = reliability([s for s in current if s["arm"] == arm])
    _, _, probes = shared.read_run(study, 0, run)
    for arm in run.ARMS:
        matches = [s for s in scores if s["arm"] == arm]
        summary["totals"][arm]["revision"] = reliability(matches)
        stats = summary["probes"][arm]
        del stats["false_requests"]
        stats["conflicts"] = [r["id"] for r in probes if r["arm"] == arm and conflicts(r)]
    return summary, scores


if __name__ == "__main__":
    summary, scores = analyze()
    (run.HERE / "summary.json").write_text(json.dumps(summary, indent=2)+"\n")
    (run.HERE / "scores.jsonl").write_text("".join(json.dumps(s)+"\n" for s in scores))
    print(json.dumps(summary["totals"], indent=2))
