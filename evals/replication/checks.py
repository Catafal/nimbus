"""Require independent grading of old disagreements and replay the live preflight."""
from contextlib import contextmanager
import json
from unittest.mock import patch

from evals.replication import clauses
from evals.replication.transport import DEADLINE, FIXTURES, HERE, WORKERS, bounded
from evals.sensitivity import analyze, run
from evals.sensitivity.run import CLIENTS, visits

CALIBRATION = HERE / "clause-calibration.jsonl"
POSITIVES = (46, 147)


@contextmanager
def reviewer():
    with visits.reviewer(CLIENTS) as rev, patch.object(rev, "RUBRIC", HERE / "rubric.md"):
        with patch.object(rev, "judge", clauses.judge):
            yield rev


def calibrate(live=False):
    _, old = analyze.analyze()
    raw = run.replay()
    cases = [s for s in old if s["line"] in POSITIVES or (s["disagreement"] and not s["error"])]
    rows = [raw[s["line"] - 2] for s in cases]
    with reviewer() as rev:
        if live:
            with bounded():
                visits._judge(CALIBRATION, rows, 2)
        notes = clauses.verified_notes(CALIBRATION, rows)
        if set(notes) != {rev.key(r) for r in rows} or len(rows) != 8:
            raise ValueError("Incomplete calibration")
        for row, s in zip(rows, cases, strict=True):
            note = notes[rev.key(row)]
            rev.validate(note, row)
            if note["met"] != s["met"]:
                raise ValueError(f"Review still disagrees on V02 line {s['line']}")


def verify_record(job, record):
    row = record["visit"]
    calls = record["calls"]
    expected = len(row["extractions"]) + len(row["turns"]) - 1
    expected += int((row["error"] or "").startswith("buyer_provider_error:"))
    if len(calls) != expected or any(c["seconds"] < 0 or c["status"] not in
                                    {"ok", "timeout", "exit", "os_error"} for c in calls):
        raise ValueError("Call accounting mismatch")
    if not row["error"] and any(c["status"] != "ok" for c in calls):
        raise ValueError("Unreported failure")
    with run.policy(job[1]):
        visits.replay_visit(job, run.normalized(row), visits.seller)
    return row


def preflight():
    meta, *records = map(json.loads, (HERE / "preflight.jsonl").read_text().splitlines())
    if meta != dict(workers=WORKERS, deadline=DEADLINE):
        raise ValueError("Preflight settings changed")
    for client, record in zip(FIXTURES, records, strict=True):
        row = verify_record((client, "answer-first", 1), record)
        if row["error"] or len(row["turns"]) < 2:
            raise ValueError("Preflight failed")


if __name__ == "__main__":
    preflight()
    calibrate(live=True)
