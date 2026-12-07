"""Fresh buyer profiles, fixed V03 sellers and a separate, exclusive V04 receipt."""
from contextlib import contextmanager
from itertools import combinations
import json
from pathlib import Path
import subprocess
from unittest.mock import patch

from evals.replication import clauses, transport
from evals.replication.checks import calibrate, preflight, verify_record
from evals.replication.study import publish
from evals.sensitivity import analyze, run
from evals.sensitivity.cases import REQUIRED
from evals.sensitivity.run import study, visits
from evals.motivations.profiles import CLIENTS

HERE = Path(__file__).parent
RAW = HERE / "visits.jsonl"
REVIEWS = HERE / "reviews.jsonl"


def jobs():
    return visits.schedule(CLIENTS, run.rules(), run.REPEATS)


def header(head):
    baseline = json.loads((transport.HERE / "visits.jsonl").read_text().splitlines()[0])["reference"]
    design = visits.header(CLIENTS, run.rules(), run.REPEATS, head)
    for field in ("schedule", "prompts", "model", "effort", "turn_limit", "production_sha256", "files"):
        if design[field] != baseline[field]:
            raise ValueError(f"Unplanned change to {field}")
    paths = ["plan.md", "profiles.py", "study.py", "probes.py", "../replication/transport.py",
             "../replication/clauses.py", "../replication/rubric.md", "../replication/checks.py",
             "../adaptive/riders.py", "../adaptive/model.py", "../sensitivity/analyze.py",
             "../sensitivity/cases.py", "../sensitivity/run.py", "../sensitivity/audit.py"]
    return dict(design=design, workers=transport.WORKERS, deadline=transport.DEADLINE,
                inputs={p: study.digest(HERE / p) for p in paths})


def replay():
    meta, *records = map(json.loads, RAW.read_text().splitlines())
    if meta != header(meta["design"]["git"]):
        raise ValueError("Motivation inputs changed")
    return [verify_record(job, record) for job, record in zip(jobs(), records, strict=True)]


@contextmanager
def reviewer():
    with visits.reviewer(CLIENTS) as rev, patch.object(rev, "RUBRIC", transport.HERE / "rubric.md"):
        with patch.object(rev, "judge", clauses.judge):
            yield rev


def results(raw):
    scores = []
    with reviewer() as rev:
        notes = clauses.verified_notes(REVIEWS, raw)
        for line, row in enumerate(raw, 2):
            key = rev.key(row)
            scores.append(analyze.score(rev.CASES[row["rider"]], row, line, key, notes[key]))
    arms = analyze.compare(scores)
    groups = {k: analyze.compare([r for r in scores if r["pair"] == k]) for k in REQUIRED}
    effects = {b + "-minus-" + a: analyze.contrast(groups, a, b) for a, b in combinations(run.rules(), 2)}
    return dict(arms=arms, by_pair=groups, contrasts=effects, unique_reviews=len(notes),
                by_trial={str(t): analyze.compare([r for r in scores if r["trial"] == t]) for t in range(1, 6)},
                decision=analyze.gates(arms, effects["answer-first-minus-offer-only"]),
                hashes={p.name: study.digest(p) for p in (RAW, REVIEWS)}), scores


if __name__ == "__main__":
    preflight()
    calibrate()
    if not RAW.exists():
        if any((HERE / p).exists() for p in ("reviews.jsonl", "summary.json", "scores.jsonl")):
            raise ValueError("Lost original visits")
        head = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
        transport.collect(RAW, header(head), jobs())
    rows = replay()
    with reviewer(), transport.bounded():
        visits._judge(REVIEWS, rows, 2)
    summary, scores = results(rows)
    publish(HERE / "scores.jsonl", "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in scores))
    publish(HERE / "summary.json", json.dumps(summary, indent=2) + "\n")
    print(summary["decision"])
