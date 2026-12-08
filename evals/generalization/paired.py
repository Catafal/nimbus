"""Fresh seller calls with one sampled move for each identical public buyer history."""
import json
from unittest.mock import patch

from evals.evolution.search import visits
from evals.replication.transport import bounded
from evals.sensitivity.run import normalized


def capture(job):
    client, trial, rules = job
    shared = {}
    rows = []
    decide = visits.seller.decide_with_preference

    def choose(private, history):
        key = json.dumps(history, sort_keys=True)
        if key not in shared:
            shared[key] = decide(private, history)
        return shared[key]

    with bounded() as calls, patch.object(visits.seller, "decide_with_preference", choose):
        for arm, rule in rules.items():
            rows.append(visits._capture((client, arm, trial, rule)))
    return dict(rows=rows, calls=calls)


def verify(job, record):
    client, trial, rules = job
    shared = {}
    count = 0
    for (arm, rule), row in zip(rules.items(), record["rows"], strict=True):
        count += len(row["extractions"]) + int((row["error"] or "").startswith("buyer_provider_error:"))
        history = []
        for i, t in enumerate(row["turns"]):
            move = (t["action"], t["message"])
            if i and shared.setdefault(tuple(history), move) != move:
                raise ValueError("Inconsistent shared buyer move")
            history.extend((t["message"], t["reply"]))
        with patch.object(visits.seller, "prompts", return_value=visits.prompts({arm: rule})):
            visits.replay_visit((client, arm, trial), normalized(row), visits.seller)
    calls = record["calls"]
    if count + len(shared) != len(calls):
        raise ValueError("Call count mismatch")
    if any(c["status"] != "ok" for c in calls) and not any(r["error"] for r in record["rows"]):
        raise ValueError("Hidden transport failure")
    return record["rows"]
