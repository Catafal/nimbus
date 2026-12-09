"""A wording check on one shopper. Never replace any V04 visit."""
from dataclasses import replace
import json
from pathlib import Path
import subprocess
from unittest.mock import patch

from evals.motivations import study
from evals.motivations.profiles import CLIENTS, MOTIVES
from evals.replication import clauses, transport
from evals.replication.checks import verify_record
from evals.evolution.search.study import digest
from evals.sensitivity import analyze

HERE = Path(__file__).parent
PATH = HERE / "visits.jsonl"
NOTES = HERE / "reviews.jsonl"
ALTERNATIVE = ("You can either rent a broom for 16 G per weekend or buy one. "
               "If you buy, you pay only the quoted purchase price and no rental or fitting charges.")
ORIGINAL = next(c for c in CLIENTS if c.name == "river-buy")
CLIENT = replace(ORIGINAL, private=ORIGINAL.private.replace(MOTIVES["river"].alternative, ALTERNATIVE))


def jobs():
    return [(CLIENT, arm, trial) for c, arm, trial in study.jobs() if c == ORIGINAL]


def header(head):
    return dict(reference=study.header(head), client=CLIENT.private, code=digest(Path(__file__)),
                plan=digest(HERE / "plan.md"), original=digest(study.RAW))


def replay():
    meta, *records = map(json.loads, PATH.read_text().splitlines())
    if meta != header(meta["reference"]["design"]["git"]):
        raise ValueError("Wording check drift")
    return [verify_record(job, record) for job, record in zip(jobs(), records, strict=True)]


def results(live=False):
    rows = replay()
    scores = []
    with study.reviewer() as rev, patch.object(rev, "CASES", {CLIENT.name: CLIENT}):
        if live:
            with transport.bounded():
                study.visits._judge(NOTES, rows, 2)
        notes = clauses.verified_notes(NOTES, rows)
        for i, row in enumerate(rows, 2):
            key = rev.key(row)
            scores.append(analyze.score(CLIENT, row, i, key, notes[key]))
    return dict(arms=analyze.compare(scores), scores=scores, hashes={p.name: digest(p) for p in (PATH, NOTES)})


if __name__ == "__main__":
    if not PATH.exists():
        if NOTES.exists() or (HERE / "summary.json").exists():
            raise ValueError("Missing receipts")
        head = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
        transport.collect(PATH, header(head), jobs())
    study.publish(HERE / "summary.json", json.dumps(results(live=True), indent=2) + "\n")
