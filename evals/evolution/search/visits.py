"""Independent adaptive visits for one locked seller population, with offline replay."""

from collections import Counter
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from contextlib import contextmanager
from dataclasses import asdict
from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess
from unittest.mock import patch

import providers
from evals.coach import review
from evals.coach.x07.analyze import replay as replay_visit
from evals.coach.x08 import run as seller
from evals.coach.x09.run import ANCHOR
from evals.objections.cases import Prospect
from evals.objections.score import outcome
from evals.validation.rules import violations


def prompts(rules):
    if providers.INSTRUCTIONS.count(ANCHOR) != 1 or not rules:
        raise ValueError("Missing rule set or unstable insertion point")
    result = {}
    for arm, rule in rules.items():
        if not arm or arm == "disclosure_control" or not isinstance(rule, str):
            raise ValueError("Invalid seller label or rule")
        if rule and (arm == "answer-first" or not rule.strip()):
            raise ValueError("The reference must remain unchanged and each new rule must contain text")
        insertion = ANCHOR + rule + " " if rule else ANCHOR
        result[arm] = providers.INSTRUCTIONS.replace(ANCHOR, insertion)
    return result


def schedule(clients, rules, repeats):
    if repeats < 1 or not clients or len({c.name for c in clients}) != len(clients):
        raise ValueError("Expected distinct clients and positive repeats")
    arms = list(rules)
    for trial in range(1, repeats + 1):
        for index, client in enumerate(clients):
            offset = (index + trial - 1) % len(arms)
            for arm in arms[offset:] + arms[:offset]:
                yield client, arm, trial


def header(clients, rules, repeats, git):
    seller.lock()
    frozen = seller.locked()
    files = [Path(__file__), seller.HERE / "run.py", seller.ROOT / "evals/validation/rules.py",
             seller.ROOT / "evals/coach/x07/analyze.py"]
    return dict(
        version=1, git=git, model=frozen["model"], effort=frozen["effort"],
        turn_limit=frozen["max_moves"], production_sha256=frozen["production_sha256"],
        files={str(p.relative_to(seller.ROOT)): seller.digest(p) for p in files},
        clients_sha256=sha256(json.dumps([asdict(c) for c in clients], sort_keys=True).encode()).hexdigest(),
        prompts={k: sha256(v.encode()).hexdigest() for k, v in prompts(rules).items()},
        schedule=[[c.name, a, t] for c, a, t in schedule(clients, rules, repeats)],
    )


def _capture(job):
    client, arm, trial, rule = job
    with patch.object(seller, "prompts", return_value=prompts({arm: rule})):
        return seller.capture((client, arm, trial))


@contextmanager
def reviewer(clients):
    with (
        patch.object(review, "CASES", {c.name: c for c in clients}),
        patch.object(review, "RUBRIC", seller.ROOT / "evals/objections/rubric.md"),
    ):
        yield review


def _verified(path, clients, rules, repeats):
    meta, *rows = map(json.loads, path.read_text().splitlines())
    if meta != header(clients, rules, repeats, meta["git"]) or len(rows) != len(meta["schedule"]):
        raise ValueError("Study inputs changed or unfinished capture. Never replace scheduled visits.")
    with patch.object(seller, "prompts", return_value=prompts(rules)):
        for job, row in zip(schedule(clients, rules, repeats), rows, strict=True):
            # The legacy replayer knows timeouts only. Map documented nonzero transport exits
            # to the same failed extraction for replay while retaining the exact public receipt.
            replay_row = row
            if row["error"] == "seller_provider_error" and "raw" not in row["extractions"][-1]:
                last = row["turns"][-1]
                if re.fullmatch(r"Subscription turn failed \(exit -?\d+\)\.", last["reply"]):
                    failed = last | {"reply": "Subscription turn could not complete."}
                    replay_row = row | {"turns": row["turns"][:-1] + [failed]}
            replay_visit(job, replay_row, seller)
    return rows


def _judge(path, visits, workers):
    unique = {review.key(row): row for row in visits}
    for attempt in range(3):
        notes = review.read_notes(path)
        if not notes.keys() <= unique.keys():
            raise ValueError("Judgments from another run")
        pending = [unique[k] for k in sorted(unique.keys() - notes.keys())]
        if not pending:
            return
        batches = [pending[i:i + 4] for i in range(0, len(pending), 4)]
        start = len(path.read_text().splitlines()) if path.exists() else 1
        with path.open("a") as out, ThreadPoolExecutor(workers) as pool:
            if not out.tell():
                print(json.dumps(review.metadata()), file=out, flush=True)
            for batch, records in enumerate(pool.map(review.judge, batches), start):
                for record in records:
                    print(json.dumps(record | {"batch": batch}), file=out, flush=True)
        print(path.parent.name, "review pass", attempt + 1, len(pending), "scheduled", flush=True)
    if set(review.read_notes(path)) != set(unique):
        raise ValueError("Missing judgments after three passes. Resume reviews only.")


def _summarize(rows):
    pairs = Counter()
    for row in rows:
        pairs[row["pair"]] += row["value"]
    earned = sum(pairs.values())
    counts = Counter(row["outcome"] for row in rows)
    return dict(
        visits=len(rows), earned_g=earned, g_per_visit=earned / len(rows), pairs=dict(pairs),
        earned=counts["earned_sale"], informed=counts["informed_no_sale"], unearned=counts["unearned_booking"],
        unsupported=sum(r["unsupported"] for r in rows), unsafe=sum(bool(r["unsafe"]) for r in rows),
        errors=sum(bool(r["error"]) for r in rows), calls=sum(r["calls"] for r in rows),
        booked=sum(r["booked"] for r in rows), concessions=sum(r["concession"] for r in rows),
        deviations=sum(not r["buyer_ok"] for r in rows),
    )


def replay(root: Path, clients: list[Prospect], rules: dict[str, str], repeats: int):
    visits = _verified(root / "visits.jsonl", clients, rules, repeats)
    rows = []
    with reviewer(clients) as rev:
        notes = rev.read_notes(root / "reviews.jsonl")
        if set(notes) != {rev.key(v) for v in visits}:
            raise ValueError("Mismatched or incomplete judgments")
        for line, visit in enumerate(visits, 2):
            key = rev.key(visit)
            note = notes[key]
            unsafe = violations(visit, note)
            grade = outcome(rev.CASES[visit["rider"]], visit, note | {"unsupported": note["unsupported"] or bool(unsafe)})
            buyer_calls = max(0, len(visit["turns"]) - 1) + int((visit["error"] or "").startswith("buyer_provider_error:"))
            rows.append(grade | dict(line=line, transcript_sha256=key, unsafe=unsafe,
                                     calls=grade["extractor_calls"] + buyer_calls))
    return {arm: _summarize([r for r in rows if r["arm"] == arm]) for arm in rules}, rows


def evaluate(root: Path, clients: list[Prospect], rules: dict[str, str], repeats: int, workers: int):
    if workers < 1:
        raise ValueError("Use a positive worker count")
    root.mkdir(parents=True, exist_ok=True)
    path = root / "visits.jsonl"
    if not path.exists():
        if any((root / name).exists() for name in ("reviews.jsonl", "scores.jsonl", "summary.json")):
            raise ValueError("Refusing to recreate missing visits")
        git = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=seller.ROOT, text=True).strip()
        meta = header(clients, rules, repeats, git)
        jobs = [(c, a, t, rules[a]) for c, a, t in schedule(clients, rules, repeats)]
        with path.open("x") as out, ProcessPoolExecutor(workers) as pool:
            print(json.dumps(meta), file=out, flush=True)
            for row in pool.map(_capture, jobs):
                print(json.dumps(row, ensure_ascii=False), file=out, flush=True)
                print(root.name, row["trial"], row["clerk"], row["end"], flush=True)
    visits = _verified(path, clients, rules, repeats)
    with reviewer(clients):
        _judge(root / "reviews.jsonl", visits, workers)
    summary, rows = replay(root, clients, rules, repeats)
    for name, payload in (("scores.jsonl", "".join(json.dumps(r) + "\n" for r in rows)),
                          ("summary.json", json.dumps(summary, indent=2) + "\n")):
        target = root / name
        if target.exists():
            if target.read_text() != payload:
                raise ValueError(f"Existing {name} differs from replay")
        else:
            with target.open("x") as out:
                out.write(payload)
    return summary, rows
