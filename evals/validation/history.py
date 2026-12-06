"""Describe control drift through X09 and within-study sweep variation."""

import json
from itertools import combinations
from pathlib import Path
from statistics import median, stdev

HERE = Path(__file__).parent
ROOT = HERE.parents[1]


def history():
    ledger = (ROOT / "evals/reports/experiments.jsonl").read_text().splitlines()
    controls = {"negotiation": {}, "objections": {}}
    for record in map(json.loads, ledger):
        if "answer-first" in record["arms"]:
            arm = record["arms"]["answer-first"]
            assert arm["visits"] == 200
            controls[record["suite"].removesuffix("-v1")][record["id"]] = arm["earned_g"]
        if record["id"] == "X09-objections":
            break
    result = {}
    for name, runs in controls.items():
        gaps = [abs(x - y) / 200 for x, y in combinations(runs.values(), 2)]
        path = ROOT / "evals/coach/x09" / name / "summary.json"
        study = json.loads(path.read_text())
        changes = [r["delta"] for r in study["rounds"]]
        a, b = (study["totals"][k] for k in ("answer-first", "X09"))
        result[name] = dict(
            control_g=runs,
            comparisons=len(gaps),
            median_abs_delta=median(gaps),
            range_abs_delta=[min(gaps), max(gaps)],
            x09_sweep_deltas=changes,
            sweep_sd=stdev(changes),
            original_delta=(b["original_g"] - a["original_g"]) / 200,
            final_delta=study["paired"]["delta"],
        )
    return result


if __name__ == "__main__":
    print(json.dumps(history(), indent=2))
