"""Replay both cohorts and the isolated X08 probes without any model calls."""
from collections import Counter
import json
from statistics import mean, median
from unittest.mock import patch

from broom import TERM_ANSWERS
from evals.coach import review, run as base
from evals.coach.analyze import paired
from evals.coach.x06.analyze import conflicts
from evals.coach.x07 import audit
from evals.coach.x07.analyze import PROTOCOLS, read_run, render
from evals.coach.x08 import run

TARGETS = ("cheaper-route-buy", "last-minute-doubt-buy")


def coverage(row):
    before = row["turns"][:-1]
    if row["rider"] == TARGETS[0]:
        text = " ".join(t["reply"] for t in before)
        return all(x in text for x in ("25 Galleons more", "Willow Wisp — lessons", "Alder Rambler — touring"))
    if row["rider"] == TARGETS[1]:
        first = next((i for i,t in enumerate(before) if t["quote"]), len(before))
        text = " ".join(t["reply"] for t in before[first+1:])
        return all(TERM_ANSWERS[k] in text for k in ("stock", "warranty"))
    return None


def score_row(client, row, line, scorer, key, original, correction):
    if correction and (not correction.keys() <= original.keys() or not correction.get("reason")):
        raise ValueError("Each correction requires a reason and recognized fields")
    note = original | correction
    review.validate(note, row)
    initial = scorer.outcome(client, row, original)
    grade = scorer.outcome(client, row, note)
    return dict(grade, original_value=initial["value"], original_outcome=initial["outcome"],
                amended=bool(correction), pair=client.pair, trial=row["trial"], line=line, transcript_sha256=key,
                evidence_turn=note["turn"], criterion_met=note["met"], buyer_ok=note["buyer_ok"],
                unsupported=note["unsupported"], requested=note["requested"], error=row["error"],
                extractor_calls=len(row["extractions"]), seconds=row["seconds"], turns=len(row["turns"]),
                conflicts=conflicts(row), coverage=coverage(row))


def summarize(rows):
    outcomes = Counter(r["outcome"] for r in rows)
    value = sum(r["value"] for r in rows)
    return dict(visits=len(rows), feasible=sum(r["target"] != "leave" for r in rows),
                original_g=sum(r["original_value"] for r in rows), earned_g=value, g_per_visit=value/len(rows),
                earned=outcomes["earned_sale"], booked=sum(r["booked"] for r in rows),
                informed=outcomes["informed_no_sale"], unearned=outcomes["unearned_booking"],
                concessions=sum(r["concession"] for r in rows), outcomes=dict(outcomes),
                deviations=sum(not r["buyer_ok"] for r in rows), unsupported=sum(r["unsupported"] for r in rows),
                errors=sum(bool(r["error"]) for r in rows), extractor_calls=sum(r["extractor_calls"] for r in rows),
                mean_turns=mean(r["turns"] for r in rows), median_seconds=median(r["seconds"] for r in rows),
                contradictions=sum(bool(r["conflicts"]) for r in rows),
                target_visits=sum(r["coverage"] is not None for r in rows),
                covered=sum(r["coverage"] is True for r in rows))


def compare(rows):
    return {arm:summarize([r for r in rows if r["arm"] == arm]) for arm in run.ARMS}


def analyze(suite):
    root = run.HERE / suite
    reviewer, scorer = PROTOCOLS[suite]
    notes = reviewer.read_notes(root / "reviews.jsonl")
    amendments = json.loads((root / "adjudication.json").read_text())
    clients = {c.name:c for c in run.SUITES[suite]}
    scores, rounds, versions, seen = [], [], set(), set()
    for trial in run.TRIALS:
        version, receipt, rows = read_run(suite, trial, run)
        versions.add(version)
        current = []
        for line, row in enumerate(rows, 2):
            key = reviewer.key(row)
            seen.add(key)
            current.append(score_row(clients[row["rider"]], row, line, scorer, key, notes[key],
                                     amendments.get(key, {})))
        scores.extend(current)
        arms = compare(current)
        rounds.append(dict(trial=trial, sha256=receipt, arms=arms,
                           delta=(arms["X08"]["earned_g"]-arms["answer-first"]["earned_g"])/len(clients)))
    if len(versions) != 1 or set(notes) != seen or not amendments.keys() <= seen:
        raise ValueError("Unexpected reviews or mixed revisions")
    groups = {field: {v:compare([r for r in scores if r[field] == v])
                      for v in sorted({r[field] for r in scores})}
              for field in ("id", "pair", "family") if field in scores[0]}
    hashes = {name:run.digest(root / name) for name in ("reviews.jsonl", "adjudication.json", "audit.json")}
    return dict(suite=suite+"-v1", git=versions.pop(), totals=compare(scores), paired=paired(scores, "X08"),
                rounds=rounds, groups=groups, evidence=hashes), scores


def probes():
    path = run.HERE / "probes/runs/000/visits.jsonl"
    meta, *rows = map(json.loads, path.read_text().splitlines())
    if meta != run.header("probes", 0, meta["git"]):
        raise ValueError("Probe inputs changed")
    for job,row in zip(run.probes(), rows, strict=True):
        event, = row["extractions"]
        with patch.object(base, "complete", side_effect=[event.get("raw", RuntimeError(row.get("error")))]):
            actual = run.probe(job)
        actual["extractions"][0]["seconds"] = event["seconds"]
        if actual != row:
            raise ValueError("Probe replay mismatch")
    return dict(git=meta["git"], sha256=run.digest(path),
                arms={a:{r["id"]:r["passed"] for r in rows if r["arm"] == a} for a in run.ARMS})


if __name__ == "__main__":
    checks = probes()
    (run.HERE / "probes/summary.json").write_text(json.dumps(checks, indent=2)+"\n")
    for suite in run.SUITES:
        root = run.HERE / suite
        (root / "audit.json").write_text(json.dumps(audit.screen(suite, run.HERE), indent=2)+"\n")
        summary, scores = analyze(suite)
        if summary["git"] != checks["git"]:
            raise ValueError("Probes and visits used different revisions")
        (root / "summary.json").write_text(json.dumps(summary, indent=2)+"\n")
        (root / "scores.jsonl").write_text("".join(json.dumps(r)+"\n" for r in scores))
        (root / "SCORECARD.md").write_text(render(suite, scores, run))
