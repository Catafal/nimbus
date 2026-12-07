"""Limit isolated subscription calls and record timing without logging process output."""
from concurrent.futures import ProcessPoolExecutor
from contextlib import contextmanager
import json
from pathlib import Path
import subprocess
from time import monotonic
from unittest.mock import patch

from evals.adaptive import model
from evals.objections.cases import COHORT
from evals.sensitivity import run

HERE = Path(__file__).parent
WORKERS = 6
DEADLINE = 240
FIXTURES = COHORT[:WORKERS]


class Transport:
    TimeoutExpired = subprocess.TimeoutExpired

    def __init__(self):
        self.calls = []

    def run(self, args, **kwargs):
        started = monotonic()
        event = {}
        self.calls.append(event)
        try:
            result = subprocess.run(args, **(kwargs | {"timeout": DEADLINE}))
            event.update(status="exit" if result.returncode else "ok", code=result.returncode)
            return result
        except subprocess.TimeoutExpired:
            event.update(status="timeout")
            raise
        except OSError as exc:
            event.update(status="os_error", errno=exc.errno)
            raise
        finally:
            event.update(seconds=round(monotonic() - started, 3))


@contextmanager
def bounded():
    with patch.object(model, "subprocess", Transport()) as runner:
        yield runner.calls


def capture(job):
    with bounded() as calls:
        row = run.capture(job)
    return dict(visit=row, calls=calls)


def collect(path, header, jobs):
    with path.open("x") as out, ProcessPoolExecutor(WORKERS) as pool:
        print(json.dumps(header), file=out, flush=True)
        for record in pool.map(capture, jobs):
            print(json.dumps(record, ensure_ascii=False), file=out, flush=True)
            row = record["visit"]
            print(row["trial"], row["clerk"], row["end"], flush=True)


if __name__ == "__main__":
    jobs = [(c, "answer-first", 1) for c in FIXTURES]
    collect(HERE / "preflight.jsonl", dict(workers=WORKERS, deadline=DEADLINE), jobs)
