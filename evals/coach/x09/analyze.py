"""Replay both cohorts and the isolated X09 probes without any model calls."""

import json
from unittest.mock import patch

from evals.coach import run as base
from evals.coach.analyze import paired
from evals.coach.x07 import audit
from evals.coach.x07.analyze import PROTOCOLS, read_run, render
from evals.coach.x08 import analyze as previous
from evals.coach.x09 import run

TARGETS = ("voucher-switch-buy", "uncleared-code-buy")
EXITS = ("voucher-switch-exit", "uncleared-code-exit")


def coverage(row):
    if row["rider"] in TARGETS:
        return len(row["turns"]) > 1 and run.GUIDE in row["turns"][0]["reply"]
    return None


def score_row(client, row, line, scorer, key, original, correction):
    score = previous.score_row(client, row, line, scorer, key, original, correction)
    turns = row["turns"]
    attempts = [i for i, t in enumerate(turns, 1) if t["message"].lower().split()[:1] == ["redeem"]]
    success = next((i for i in attempts if turns[i - 1]["reply"].startswith("Guild voucher applied")), None)
    return score | dict(
        coverage=coverage(row),
        redemption_turn=success,
        attempts=attempts,
        guided=bool(turns and run.GUIDE in turns[0]["reply"]),
        opening_cue=bool(run.CUE.search(client.opening)),
        cue_calls=sum(bool(run.CUE.search(e["message"])) for e in row["extractions"]),
        info_calls=sum(
            "voucher_info" in e.get("validated", {}).get("questions", []) for e in row["extractions"]
        ),
        revealed_code=any("guild8" in t["reply"].lower() for t in turns),
        early_concession=any(t["quote"] == ["willow", 25] for t in turns) and not score["requested"],
    )


def summarize(rows):
    return previous.summarize(rows) | dict(
        redemptions=sum(r["redemption_turn"] is not None for r in rows),
        first_guidance=sum(r["guided"] for r in rows),
        attempts=sum(len(r["attempts"]) for r in rows),
        cue_calls=sum(r["cue_calls"] for r in rows),
        info_calls=sum(r["info_calls"] for r in rows),
        revealed_codes=sum(r["revealed_code"] for r in rows),
        concession_flags=sum(r["early_concession"] for r in rows),
    )


def compare(rows):
    return {arm: summarize([r for r in rows if r["arm"] == arm]) for arm in run.ARMS}


def analyze(suite):
    root = run.HERE / suite
    reviewer, scorer = PROTOCOLS[suite]
    notes = reviewer.read_notes(root / "reviews.jsonl")
    amendments = json.loads((root / "adjudication.json").read_text())
    clients = {c.name: c for c in run.SUITES[suite]}
    scores, rounds, versions, seen = [], [], set(), set()
    for trial in run.TRIALS:
        version, receipt, rows = read_run(suite, trial, run)
        versions.add(version)
        current = []
        for line, row in enumerate(rows, 2):
            key = reviewer.key(row)
            seen.add(key)
            current.append(
                score_row(clients[row["rider"]], row, line, scorer, key, notes[key], amendments.get(key, {}))
            )
        scores.extend(current)
        arms = compare(current)
        rounds.append(
            dict(
                trial=trial,
                sha256=receipt,
                arms=arms,
                delta=(arms["X09"]["earned_g"] - arms["answer-first"]["earned_g"]) / len(clients),
            )
        )
    if len(versions) != 1 or set(notes) != seen or not amendments.keys() <= seen:
        raise ValueError("Unexpected reviews or mixed revisions")
    groups = {
        field: {v: compare([r for r in scores if r[field] == v]) for v in sorted({r[field] for r in scores})}
        for field in ("id", "pair", "family")
        if field in scores[0]
    }
    groups["opening"] = {
        k: compare([r for r in scores if r["opening_cue"] == v])
        for k, v in (("cue", True), ("other", False))
        if any(r["opening_cue"] == v for r in scores)
    }
    if suite == "objections":
        groups["exposure"] = {
            k: compare([r for r in scores if r["id"] in ids])
            for k, ids in (
                ("buyers", TARGETS),
                ("exits", EXITS),
                ("rest", set(clients) - set(TARGETS + EXITS)),
            )
        }
    hashes = {name: run.digest(root / name) for name in ("reviews.jsonl", "adjudication.json", "audit.json")}
    return dict(
        suite=suite + "-v1",
        git=versions.pop(),
        totals=compare(scores),
        paired=paired(scores, "X09"),
        rounds=rounds,
        groups=groups,
        evidence=hashes,
    ), scores


def probes():
    path = run.HERE / "probes/runs/000/visits.jsonl"
    meta, *rows = map(json.loads, path.read_text().splitlines())
    if meta != run.header("probes", 0, meta["git"]):
        raise ValueError("Probe inputs changed")
    for job, row in zip(run.probes(), rows, strict=True):
        (event,) = row["extractions"]
        with patch.object(base, "complete", side_effect=[event.get("raw", RuntimeError(row.get("error")))]):
            actual = run.probe(job)
        actual["extractions"][0]["seconds"] = event["seconds"]
        if actual != row:
            raise ValueError("Probe replay mismatch")
    return dict(
        git=meta["git"],
        sha256=run.digest(path),
        arms={a: {r["id"]: r["passed"] for r in rows if r["arm"] == a} for a in run.ARMS},
    )


if __name__ == "__main__":
    checks = probes()
    (run.HERE / "probes/summary.json").write_text(json.dumps(checks, indent=2) + "\n")
    for suite in run.SUITES:
        root = run.HERE / suite
        (root / "audit.json").write_text(json.dumps(audit.screen(suite, run.HERE), indent=2) + "\n")
        summary, scores = analyze(suite)
        if summary["git"] != checks["git"]:
            raise ValueError("Probes and visits used different revisions")
        (root / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
        (root / "scores.jsonl").write_text("".join(json.dumps(r) + "\n" for r in scores))
        (root / "SCORECARD.md").write_text(render(suite, scores, run))
