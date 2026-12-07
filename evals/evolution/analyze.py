"""Replay all three policies and score each suite under its own frozen contract."""

import argparse
from collections import Counter
from contextlib import contextmanager
from itertools import combinations
import json
from unittest.mock import patch

from evals.coach import review
from evals.coach.analyze import paired
from evals.coach.x07.analyze import PROTOCOLS, replay
from evals.coach.x09 import run as seller
from evals.coach.x10 import pilot
from evals.evolution import run
from evals.evolution.evidence import normalized
from evals.validation import analyze as validation


@contextmanager
def reviewer(suite):
    clients = {c.name: c for c in run.cases(suite)}
    rubric = run.HERE.parent / ("validation" if suite == "indirect" else suite) / "rubric.md"
    with patch.object(review, "CASES", clients), patch.object(review, "RUBRIC", rubric):
        yield review


def receipts(suite):
    for trial in range(1, 6):
        path = run.HERE / suite / f"{trial:03}.jsonl"
        meta, *triples = map(json.loads, path.read_text().splitlines())
        if meta != run.header(suite, trial, meta["git"]):
            raise ValueError("Capture contract changed")
        jobs = run.schedule(suite, trial)
        for line, (job, triple) in enumerate(zip(jobs, triples, strict=True), 2):
            client, _, order = job
            run.verify(triple)
            first = triple["arms"][triple["first"]]
            if (
                tuple(triple["arms"]) != order or triple["first"] != order[0]
                or first["trial"] != trial or first["rider"] != client.name
            ):
                raise ValueError("Unexpected capture order")
            yield trial, line, triple


def replay_arm(client, arm, trial, row):
    label = "X09" if arm == "X10" else arm
    with patch.object(seller, "CUE", pilot.CUE if arm == "X10" else seller.CUE):
        replay((client, label, trial), normalized(row) | {"clerk": label}, seller)


def score(suite, client, row, line, split, notes, edits, checks):
    key = review.key(row)
    original = notes[key]
    change = edits.get(key, {})
    if key in edits and (not change.get("reason") or not change.keys() <= original.keys()):
        raise ValueError("Each correction needs a reason and recognized fields")
    note = original | change
    review.validate(original, row)
    review.validate(note, row)
    if suite == "indirect":
        return validation.scored(client, row, line, split, review, notes, edits, checks[client.name])

    scorer = PROTOCOLS[suite][1]
    initial = scorer.outcome(client, row, original)
    turns = row["turns"]
    return scorer.outcome(client, row, note) | dict(
        pair=client.pair, trial=row["trial"], line=line, transcript_sha256=key,
        original_value=initial["value"], original_outcome=initial["outcome"],
        machine_value=initial["value"], amended=bool(change), unsafe=[], split=split,
        evidence_turn=note["turn"], criterion_met=note["met"], buyer_ok=note["buyer_ok"],
        unsupported=note["unsupported"], requested=note["requested"], error=row["error"],
        extractor_calls=len(row["extractions"]), seconds=row["seconds"], turns=len(turns),
        guided=bool(split and split < len(turns) and seller.GUIDE in turns[split - 1]["reply"]),
        redeemed=any(t["reply"].startswith("Guild voucher applied") for t in turns[:-1]),
    )


def contrasts(rows, field="value"):
    results = {}
    for control, candidate in combinations(run.ARMS, 2):
        sub = [r | {"value": r[field]} for r in rows if r["arm"] in (control, candidate)]
        counts = Counter((r["pair"], r["arm"]) for r in sub)
        if len(counts) != 40 or set(counts.values()) != {10}:
            raise ValueError("Expected 20 opening pairs with 10 observations per seller")
        results[f"{candidate}-minus-{control}"] = paired(sub, candidate)
    return results


def compare(rows):
    return {a: validation.totals([r for r in rows if r["arm"] == a]) for a in run.ARMS}


def contracts():
    source = run.HERE / "seal.json"
    expected = json.loads(source.read_text())
    files = ("indirect.jsonl", "plan.md", "run.py", "../coach/x10/pilot.py")
    if any(seller.digest(run.HERE / p) != expected["files"][p] for p in files):
        raise ValueError("Changed indirect input")
    records = list(map(json.loads, (run.HERE / "indirect.jsonl").read_text().splitlines()))
    if (
        len(records) != expected["profiles"]
        or Counter(r["family"] for r in records) != expected["families"]
        or seller.digest(seller.HERE / "run.py") != expected["candidate"]
        or seller.digest(seller.HERE / "coach.json") != expected["proposal"]
    ):
        raise ValueError("Changed indirect contract or candidate")
    return {r["name"]: r["checks"] for r in records}


def invalid_keys(path):
    records = map(json.loads, path.read_text().splitlines()[1:])
    return {r["transcript_sha256"] for r in records if "error" in r}


def audit_keys(suite, triples, notes, invalid):
    """Select evidence locally. Neither selection reasons nor prior grades reach the judge."""
    checks = contracts() if suite == "indirect" else {}
    selected = set(invalid)
    with reviewer(suite) as rev:
        for triple in triples:
            bookings = set()
            keys = set()
            for row in triple["arms"].values():
                key = rev.key(row)
                client = rev.CASES[row["rider"]]
                note = notes[key]
                split = (triple["split"] or {}).get("turn")
                result = score(suite, client, row, None, split, notes, {}, checks)
                orders = tuple(tuple(t["order"]) for t in row["turns"] if t["order"] is not None)
                bookings.add((orders, result["value"]))
                keys.add(key)
                if (
                    client.target == "leave" or not note["buyer_ok"] or note["unsupported"]
                    or row["error"] or result["outcome"] == "unearned_booking"
                    or result["unsafe"] or (note["met"] and result.get("missing"))
                ):
                    selected.add(key)
            if len(bookings) > 1:
                selected.update(keys)
    return selected


def analyze(suite):
    root = run.HERE / suite
    checks = contracts() if suite == "indirect" else {}
    corrections = root / "adjudication.json"
    edits = json.loads(corrections.read_text()) if corrections.exists() else {}
    sources = [root / f"{t:03}.jsonl" for t in seller.TRIALS]
    versions = set()
    for path in sources:
        with path.open() as data:
            versions.add(json.loads(next(data))["git"])
    if len(versions) != 1:
        raise ValueError("Mixed capture revisions")
    rows = []
    triples = list(receipts(suite))
    first, audit = root / "reviews.jsonl", root / "audit.jsonl"
    with reviewer(suite) as rev:
        notes = rev.read_notes(first)
        for trial, line, triple in triples:
            split = (triple["split"] or {}).get("turn")
            for arm in run.ARMS:
                row = triple["arms"][arm]
                client = rev.CASES[row["rider"]]
                replay_arm(client, arm, trial, row)
                rows.append(score(suite, client, row, line, split, notes, edits, checks))
        if set(notes) != {r["transcript_sha256"] for r in rows} or not edits.keys() <= notes.keys():
            raise ValueError("Mismatched judgments")
        if audit.exists():
            required = audit_keys(suite, [t for _, _, t in triples], notes, invalid_keys(first))
            if set(rev.read_notes(audit)) != required:
                raise ValueError("Incomplete or mismatched second read")
    groups = {
        k: {str(v): compare([r for r in rows if r[k] == v]) for v in sorted({r[k] for r in rows})}
        for k in ("trial", "id", "pair", "family") if k in rows[0]
    }
    sources.extend(p for p in (first, audit, corrections) if p.exists())
    split = [r for r in rows if r["split"]]
    final = contrasts(rows)
    changed = any(r["original_value"] != r["value"] for r in rows)
    return dict(
        suite=suite, git=versions.pop(), evidence={p.name: seller.digest(p) for p in sources},
        totals=compare(rows), groups=groups, paired=final,
        original_paired=contrasts(rows, "original_value") if changed else final,
        scheduled=len(rows) // len(run.ARMS), branched=len(split) // len(run.ARMS),
        shared=(len(rows) - len(split)) // len(run.ARMS), triggered=compare(split) if split else {},
        unique_reviews=len(notes), amendments=len(edits),
    ), rows


def render(suite, rows):
    return validation.render(suite, rows).replace("Paired visits", "Matched visits").replace(
        "both arms", "all three arms"
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("suite", choices=run.SUITES)
    suite = parser.parse_args().suite
    summary, rows = analyze(suite)
    root = run.HERE / suite
    (root / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    (root / "scores.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
    (root / "SCORECARD.md").write_text(render(suite, rows))
