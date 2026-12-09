"""Register, collect or replay the paired development comparison."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from dataclasses import asdict
import fcntl
import json
from pathlib import Path
import subprocess

from evals.evolution.search.study import digest
from evals.generalization.study import schedule
from evals.repair import integrity
from evals.repair.study import prompt_set
from evals.repeat.study import design
from evals.replication.study import publish
from evals.replication.transport import WORKERS
from evals.repair_comparison import capture


HERE = Path(__file__).parent
RUN = HERE / "run"
SEAL = HERE / "seal.json"


def roster():
    clients, _, repeats = design("development")
    if len(clients) != 60 or len({c.name for c in clients}) != 60 or repeats != 5:
        raise ValueError("Unexpected development roster")
    return clients, list(schedule(clients, prompt_set(), repeats))


def inputs():
    clients, jobs = roster()
    integrity.verify()
    files = ("plan.md", "capture.py", "study.py",
             "../intent/seal.json", "../intent/intent.py", "../intent/development/scores.jsonl",
             "../intent/development/visits.jsonl", "../repair/evidence.json",
             "../repair/shop.py", "../repair/contract.py", "../adaptive/riders.py",
             "../adaptive/model.py", "../../providers.py", "../../broom.py")
    return dict(files={name: digest(HERE / name) for name in files},
                profiles=integrity.digest([asdict(c) for c in clients]),
                prompts={k: integrity.digest(v) for k, v in prompt_set().items()},
                schedule=integrity.digest([(c.name, t, list(arms)) for c, t, arms in jobs]))


def collect(jobs, live):
    path = RUN / "visits.jsonl"
    if live:
        RUN.mkdir(exist_ok=True)
    with path.open("a+" if live else "r") as f:
        fcntl.flock(f, (fcntl.LOCK_EX if live else fcntl.LOCK_SH) | fcntl.LOCK_NB)
        f.seek(0)
        header_line = f.readline()
        if not header_line and live:
            head = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=HERE, text=True).strip()
            header_line = json.dumps(dict(registration=head, seal=digest(SEAL))) + "\n"
            f.write(header_line)
            f.flush()
        meta = json.loads(header_line)
        if meta["seal"] != digest(SEAL):
            raise ValueError("Unexpected registration")
        pairs = []
        for i, line in enumerate(f):
            pairs.append(capture.verify(jobs[i], json.loads(line)))
        if live and len(pairs) < len(jobs):
            remaining = jobs[len(pairs):]
            with ProcessPoolExecutor(WORKERS) as pool:
                for job, record in zip(remaining, pool.map(capture.capture, remaining), strict=True):
                    print(json.dumps(record, ensure_ascii=False), file=f, flush=True)
                    pairs.append(capture.verify(job, record))
                    print(f"{len(pairs)}/{len(jobs)} matched pairs", flush=True)
        if len(pairs) != len(jobs):
            raise ValueError("Incomplete development comparison")
        return pairs


def execute(mode):
    if mode == "register":
        publish(SEAL, json.dumps(inputs(), indent=2) + "\n")
        return
    if inputs() != json.loads(SEAL.read_text()):
        raise ValueError("V09 registered inputs changed")
    if mode in ("register-grading", "grade", "verify"):
        grade_seal = HERE / "grading.json"
        files = ("scoring.py", "signals.py", "../generalization/score.py", "../sensitivity/analyze.py",
                 "../claims/grade.py", "../replication/clauses.py", "../veto/grade.py",
                 "../objections/score.py", "../replication/rubric.md", "../sensitivity/audit.py")
        grading = {name: digest(HERE / name) for name in files}
        if mode == "register-grading":
            publish(grade_seal, json.dumps(grading, indent=2) + "\n")
            return
        if grading != json.loads(grade_seal.read_text()):
            raise ValueError("Grading protocol changed")
    clients, jobs = roster()
    pairs = collect(jobs, mode == "collect")
    if mode != "collect":
        from evals.repair_comparison.scoring import score_run

        summary, rows = score_run(RUN, clients, pairs, live=mode == "grade")
        for filename, body in (("summary.json", json.dumps(summary, indent=2) + "\n"),
                               ("scores.jsonl", "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows))):
            if mode == "grade":
                publish(RUN / filename, body)
            elif (RUN / filename).read_text() != body:
                raise ValueError(f"{filename} differs on replay")
    print(f"{len(pairs)} pairs verified ({mode})", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", nargs="?", choices=("register", "register-grading", "collect", "grade", "verify"), default="verify")
    execute(parser.parse_args().mode)
