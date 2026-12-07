"""Exercise a broader invitation to the existing X09 voucher classifier."""

from concurrent.futures import ProcessPoolExecutor
import json
from pathlib import Path
import re
import subprocess
from unittest.mock import patch

from evals.coach import run as base
from evals.coach.x09 import run as parent

HERE = Path(__file__).parent
CUE = re.compile(parent.CUE.pattern + r"|\b(?:guild|club)(?:s)?\b", re.I)


def schedule():
    cases = map(json.loads, (HERE / "probes.jsonl").read_text().splitlines())
    return [
        (case, arm) for i, case in enumerate(cases) for arm in (("X09", "X10") if i % 2 else ("X10", "X09"))
    ]


def probe(job):
    case, arm = job
    with patch.object(parent, "CUE", CUE if arm == "X10" else parent.CUE):
        return parent.probe((case, "X09")) | {"arm": arm}


def header(head):
    parent.lock()
    parent.locked()
    return dict(
        git=head,
        model=base.MODEL,
        effort=base.EFFORT,
        files={
            str(p.relative_to(parent.ROOT)): parent.digest(p)
            for p in (
                HERE / "plan.md",
                HERE / "probes.jsonl",
                HERE / "pilot.py",
                parent.HERE / "coach.json",
                parent.HERE / "run.py",
            )
        },
        schedule=[[c["id"], arm] for c, arm in schedule()],
    )


def replay():
    meta, *rows = map(json.loads, (HERE / "results.jsonl").read_text().splitlines())
    if meta != header(meta["git"]):
        raise ValueError("Pilot protocol changed")
    for job, row in zip(schedule(), rows, strict=True):
        (event,) = row["extractions"]
        with patch.object(base, "complete", side_effect=[event.get("raw", RuntimeError(row.get("error")))]):
            actual = probe(job)
        actual["extractions"][0]["seconds"] = event["seconds"]
        if actual != row:
            raise ValueError("Probe replay mismatch")
    return rows


if __name__ == "__main__":
    head = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
    meta = header(head)
    with (HERE / "results.jsonl").open("x") as f, ProcessPoolExecutor(8) as pool:
        print(json.dumps(meta), file=f, flush=True)
        for row in pool.map(probe, schedule()):
            print(json.dumps(row, ensure_ascii=False), file=f, flush=True)
            print(row["arm"], row["id"], row["passed"], flush=True)
