"""Replicate V02 on a separate receipt. Never fill in or overwrite sales."""
from itertools import combinations
import json
import subprocess

from evals.replication.clauses import verified_notes
from evals.replication.checks import calibrate, preflight, reviewer, verify_record
from evals.replication.transport import DEADLINE, HERE, WORKERS, bounded, collect
from evals.sensitivity import analyze, run
from evals.sensitivity.cases import CLIENTS, REQUIRED
from evals.sensitivity.run import study, visits

RAW = HERE / "visits.jsonl"
REVIEWS = HERE / "reviews.jsonl"


def jobs():
    return visits.schedule(CLIENTS, run.rules(), run.REPEATS)


def header(head):
    original = json.loads(run.PATH.read_text().splitlines()[0])
    if run.header(original["git"]) != original:
        raise ValueError("Changed V02 conditions")
    paths = ["study.py", "checks.py", "transport.py", "plan.md", "rubric.md",
             "calibration.jsonl", "clause-calibration.jsonl", "clauses.py", "preflight.jsonl", "../sensitivity/analyze.py", "../adaptive/model.py"]
    return dict(git=head, reference=original, workers=WORKERS, deadline=DEADLINE,
                inputs={p: study.digest(HERE / p) for p in paths})


def replay():
    preflight()
    calibrate()
    meta, *records = map(json.loads, RAW.read_text().splitlines())
    if meta != header(meta["git"]):
        raise ValueError("Replication inputs changed")
    return [verify_record(job, record) for job, record in zip(jobs(), records, strict=True)]


def analyze_rows(raw):
    scores = []
    with reviewer() as rev:
        notes = verified_notes(REVIEWS, raw)
        if {rev.key(r) for r in raw} != set(notes):
            raise ValueError("Review coverage mismatch")
        for line, row in enumerate(raw, 2):
            key = rev.key(row)
            scores.append(analyze.score(rev.CASES[row["rider"]], row, line, key, notes[key]))
    arms = analyze.compare(scores)
    groups = {k: analyze.compare([r for r in scores if r["pair"] == k]) for k in REQUIRED}
    effects = {b + "-minus-" + a: analyze.contrast(groups, a, b) for a, b in combinations(run.rules(), 2)}
    decision = analyze.gates(arms, effects["answer-first-minus-offer-only"])
    trials = {str(t): analyze.compare([r for r in scores if r["trial"] == t]) for t in range(1, 6)}
    return dict(arms=arms, by_pair=groups, by_trial=trials, contrasts=effects, decision=decision,
                unique_reviews=len(notes), hashes={p.name: study.digest(p) for p in (RAW, REVIEWS)}), scores


def publish(path, text):
    if path.exists():
        if path.read_text() != text:
            raise ValueError(f"Existing evidence differs at {path.name}")
    else:
        with path.open("x") as out:
            out.write(text)


if __name__ == "__main__":
    preflight()
    calibrate()
    if not RAW.exists():
        if any((HERE / p).exists() for p in ("reviews.jsonl", "scores.jsonl", "summary.json")):
            raise ValueError("Lost capture")
        head = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
        collect(RAW, header(head), jobs())
    rows = replay()
    with reviewer(), bounded():
        visits._judge(REVIEWS, rows, 2)
    summary, results = analyze_rows(rows)
    publish(HERE / "scores.jsonl", "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in results))
    publish(HERE / "summary.json", json.dumps(summary, indent=2) + "\n")
    print(summary["decision"])
