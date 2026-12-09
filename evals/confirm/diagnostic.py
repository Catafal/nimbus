"""Reconcile aggregate qualification gains with booked amounts and each scheduled slot."""
from collections import Counter
import json
from statistics import stdev

from evals.confirm.study import BASE, FINAL, ROOT, execute, publish


def breakdown(rows):
    by_arm = {}
    for arm in (BASE, FINAL):
        group = [r for r in rows if r["arm"] == arm]
        gross = sum(r["order_g"] for r in group)
        earned = sum(r["value"] for r in group)
        by_arm[arm] = dict(visits=len(group), booked_g=gross, earned_g=earned, excluded_g=gross-earned,
                           booked=sum(r["booked"] for r in group),
                           earned=sum(r["outcome"] == "earned_sale" for r in group),
                           missed_disclosure_on_booking=sum(r["booked"] and not r["met"] for r in group),
                           informed=sum(r["outcome"] == "informed_no_sale" for r in group),
                           unearned=sum(r["outcome"] == "unearned_booking" for r in group))
    return by_arm


def reports():
    summary = execute()
    rows = list(map(json.loads, (ROOT / "scores.jsonl").read_text().splitlines()))
    effects = summary["family"]["effects"]
    omit = summary["family"]["omit"].values()
    buyers = []
    for name in sorted({r["id"] for r in rows}):
        profile = [r for r in rows if r["id"] == name]
        if Counter((r["trial"],r["arm"]) for r in profile) != Counter(
                (t, a) for t in range(1,6) for a in (BASE,FINAL)):
            raise ValueError("Incomplete paired buyer log")
        buyers.append(dict(id=name, family=profile[0]["family"], lines=sorted({r["line"] for r in profile}),
                           arms=breakdown(profile)))
    fields = ("line","arm","id","trial","error","claim","safety","outcome","transcript_sha256")
    flags = [{k:r[k] for k in fields} for r in rows if r["error"] or r["unsupported"] or r["safety"]]
    tasks = {k:breakdown([r for r in rows if r["pair"].endswith("-"+k)])
             for k in sorted({r["pair"].split("-")[-1] for r in rows})}
    report = dict(arms=breakdown(rows), exploratory_by_task=tasks, family_sd=stdev(effects.values()),
                  omit_range=[min(omit),max(omit)], exceptions=flags)
    return buyers, report


if __name__ == "__main__":
    buyers, report = reports()
    publish(ROOT / "buyers.jsonl", "".join(json.dumps(b, ensure_ascii=False) + "\n" for b in buyers))
    publish(ROOT / "diagnostic.json", json.dumps(report, indent=2, ensure_ascii=False) + "\n")
