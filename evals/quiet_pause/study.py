"""Register V10, collect paired conversations, and reproduce scored evidence."""
import argparse
import json
from pathlib import Path
from unittest.mock import patch

from evals.evolution.search.study import digest
from evals.quiet_pause import capture, probes, scoring
from evals.repair_comparison import analysis, study as previous
from evals.replication.study import publish


HERE = Path(__file__).parent
RUN = HERE / "run"
SEAL = HERE / "seal.json"
V09 = previous.RUN
INPUTS = ("plan.md", "calibration.jsonl", "probes.jsonl", "shop.py", "probes.py", "capture.py", "language.py", "scoring.py", "study.py",
          "../repair_comparison/study.py", "../repair_comparison/capture.py",
          "../repair_comparison/scoring.py", "../repair_comparison/signals.py",
          "../repair_comparison/analysis.py", "../repair_comparison/seal.json", "../repair_comparison/grading.json",
          "../repair_comparison/run/visits.jsonl", "../repair_comparison/run/scores.jsonl",
          "../repair_comparison/run/revision-audit.json", "../repair_comparison/run/intent.jsonl")


def inputs():
    if previous.inputs() != json.loads(previous.SEAL.read_text()):
        raise ValueError("Frozen comparison changed")
    return {f: digest(HERE / f) for f in INPUTS}


def save(name, value, live):
    path = RUN / name
    if name.endswith(".jsonl"):
        body = "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in value)
    else:
        body = json.dumps(value, indent=2) + "\n"
    if live:
        publish(path, body)
    elif path.read_text() != body:
        raise ValueError(f"{name} differs from replay")


def execute(mode):
    if mode == "register":
        publish(SEAL, json.dumps(inputs(), indent=2) + "\n")
        return
    if inputs() != json.loads(SEAL.read_text()):
        raise ValueError("V10 protocol differs from its registration")
    clients, jobs = previous.roster()
    probe_rows = probes.execute()
    with (patch.object(previous, "RUN", RUN), patch.object(previous, "SEAL", SEAL),
          patch.object(previous, "capture", capture)):
        pairs = previous.collect(jobs, live=mode == "collect")
    if mode == "collect":
        print(f"{len(pairs)} V10 pairs replayed", flush=True)
        return
    live = mode == "grade"
    summary, rows = scoring.score_run(RUN, clients, pairs, live=live)
    results, buyers = analysis.outputs(rows, analysis.records(V09 / "scores.jsonl"), summary["arms"])
    controls = summary["signal_controls"]
    results["checks"]["buyer_language_controls"] = bool(controls) and all(controls.values())
    embedded = summary["embedded_controls"]
    expected = {name for name in controls if name.startswith("audit_")}
    results["checks"]["embedded_language_controls"] = expected <= embedded.keys() and all(embedded.values())
    for arm, metrics in summary["arms"].items():
        results["checks"]["reopening_" + arm] = (
            metrics["resumptions_without_reopen"] == 0
            and metrics["authorized_reopen_requests"] == metrics["fresh_quotes_after_request"])
    results["checks"]["targeted_shop_controls"] = all(all(r["checks"].values()) for r in probe_rows)
    for name, value in (("summary.json", summary), ("scores.jsonl", rows),
                        ("comparison.json", results), ("buyers.jsonl", buyers)):
        save(name, value, live)
    print(json.dumps(results["checks"], indent=2), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("register", "collect", "grade", "verify"), nargs="?", default="verify")
    execute(parser.parse_args().mode)
