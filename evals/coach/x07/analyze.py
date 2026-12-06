"""Rebuild both X07 scorecards offline with the original cohort-specific graders."""
from collections import Counter
import json
from statistics import mean, median
from unittest.mock import patch

from broom import Shop
from evals.coach import review, run as base
from evals.coach.analyze import paired
from evals.coach.x06.analyze import conflicts
from evals.coach.x07 import run
from evals.negotiation import score as negotiation
from evals.objections import review as hard_review, score as objections

PROTOCOLS = {"negotiation": (review, negotiation), "objections": (hard_review, objections)}
REQUESTS = ("What kind of flying do you have in mind", "What's your riding experience",
            "What is your maximum budget in Galleons")


def replay(job, row, design=run):
    """Replay actual buyer moves and raw model outputs. Only wall times can differ."""
    moves = [{k: t[k] for k in ("message", "action")} for t in row["turns"][1:]]
    if (row["error"] or "").startswith("buyer_provider_error: "):
        moves.append(RuntimeError(row["error"].split(": ", 1)[1]))
    outputs = []
    for event in row["extractions"]:
        if "raw" in event:
            outputs.append(event["raw"])
        elif row["error"] == "seller_provider_error" and row["turns"][-1]["reply"] == "Subscription turn could not complete.":
            outputs.append(RuntimeError("Subscription turn could not complete."))
        else:
            raise ValueError("Missing seller output outside a recorded transport failure")
    with patch.object(design, "decide_with_preference", side_effect=moves), patch.object(
            base, "complete", side_effect=outputs):
        actual = design.capture(job)
    actual["seconds"] = row["seconds"]
    for a, b in zip(actual["extractions"], row["extractions"], strict=True):
        a["seconds"] = b["seconds"]
    if actual != row:
        raise ValueError(f"Replay mismatch for {job[0].name} {job[1:]}")


def read_run(suite, trial, design=run):
    path = design.HERE / suite / f"runs/{trial:03}/visits.jsonl"
    header, *rows = map(json.loads, path.read_text().splitlines())
    if header != design.header(suite, trial, header["git"]):
        raise ValueError(f"Changed protocol at {path}")
    for job, row in zip(design.schedule(suite, trial), rows, strict=True):
        replay(job, row, design)
    return header["git"], design.digest(path), rows


def score_row(client, row, line, scorer, key, original, correction):
    if correction and (not correction.keys() <= original.keys() or not correction.get("reason")):
        raise ValueError("Every amendment needs a reason and known fields")
    note = original | correction
    review.validate(note, row)
    grade = scorer.outcome(client, row, note)
    initial = scorer.outcome(client, row, original)
    turns, trace = row["turns"], row["extractions"]
    repeated = any(q in a["reply"] and q in b["reply"] for q in REQUESTS for a,b in zip(turns, turns[1:]))
    followup = any(0 < i < len(turns)-1 for i,_ in extraction_turns(row))
    return dict(grade, original_value=initial["value"], original_outcome=initial["outcome"],
                amended=bool(correction), pair=client.pair, trial=row["trial"], line=line, transcript_sha256=key,
                evidence_turn=note["turn"], criterion_met=note["met"], buyer_ok=note["buyer_ok"],
                unsupported=note["unsupported"], requested=note["requested"], error=row["error"],
                extractor_calls=len(trace), seconds=row["seconds"], turns=len(turns),
                added_chars=sum(e["added_chars"] for e in trace), repeated_request=repeated,
                memory_calls=sum(e["added_chars"] > 0 for e in trace), conflicts=conflicts(row),
                followup=followup, before_decision=followup and row["clerk"] == "X07")


def extraction_turns(row):
    """Match extractions in sequence, skipping deterministic terminal commands."""
    shop = Shop()
    trace = iter(row["extractions"])
    for i, turn in enumerate(row["turns"]):
        if shop.command(turn["message"]) is None:
            event = next(trace)
            yield i, event
            if "validated" in event:
                shop.update(**event["validated"])


def summarize(rows):
    outcomes = Counter(r["outcome"] for r in rows)
    value = sum(r["value"] for r in rows)
    return dict(original_g=sum(r["original_value"] for r in rows),
                visits=len(rows), feasible=sum(r["target"] != "leave" for r in rows),
                earned_g=value, g_per_visit=value/len(rows), earned=outcomes["earned_sale"],
                booked=sum(r["booked"] for r in rows), informed=outcomes["informed_no_sale"],
                unearned=outcomes["unearned_booking"], concessions=sum(r["concession"] for r in rows),
                outcomes=dict(outcomes), deviations=sum(not r["buyer_ok"] for r in rows),
                unsupported=sum(r["unsupported"] for r in rows), errors=sum(bool(r["error"]) for r in rows),
                extractor_calls=sum(r["extractor_calls"] for r in rows),
                mean_turns=mean(r["turns"] for r in rows), median_seconds=median(r["seconds"] for r in rows),
                added_chars=sum(r["added_chars"] for r in rows), memory_calls=sum(r["memory_calls"] for r in rows),
                exposed_visits=sum(bool(r["added_chars"]) for r in rows),
                predecision_visits=sum(r["before_decision"] for r in rows),
                repeated_requests=sum(r["repeated_request"] for r in rows),
                contradictions=sum(bool(r["conflicts"]) for r in rows))


def compare(rows):
    return {arm: summarize([r for r in rows if r["arm"] == arm]) for arm in run.ARMS}


def opportunities(scores):
    """Exploratory only. Conversation length is itself affected by seller behavior."""
    groups = {}
    for left, right in zip(scores[::2], scores[1::2], strict=True):
        control, candidate = (left, right) if left["arm"] == "answer-first" else (right, left)
        label = ("control" if control["followup"] else "none") + "/" + ("X07" if candidate["followup"] else "none")
        cell = groups.setdefault(label, dict(matches=0, delta_g=0))
        cell["matches"] += 1
        cell["delta_g"] += candidate["value"] - control["value"]
    return groups


def analyze(suite):
    root = run.HERE / suite
    reviewer, scorer = PROTOCOLS[suite]
    notes = reviewer.read_notes(root / "reviews.jsonl")
    amendments = json.loads((root / "adjudication.json").read_text())
    clients = {c.name: c for c in run.SUITES[suite]}
    scores, rounds, versions, seen = [], [], set(), set()
    for trial in run.TRIALS:
        version, receipt, rows = read_run(suite, trial)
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
                           delta=(arms["X07"]["earned_g"]-arms["answer-first"]["earned_g"])/len(clients)))
    if len(versions) != 1 or set(notes) != seen or not amendments.keys() <= seen:
        raise ValueError("Unexpected reviews or mixed revisions")
    groups = {field: {v: compare([r for r in scores if r[field] == v])
                      for v in sorted({r[field] for r in scores})}
              for field in ("id", "pair", "family") if field in scores[0]}
    hashes = {name: run.digest(root / name) for name in ("reviews.jsonl", "adjudication.json", "audit.json")}
    return dict(suite=suite+"-v1", git=versions.pop(), totals=compare(scores), paired=paired(scores, "X07"),
                rounds=rounds, groups=groups, opportunities=opportunities(scores), evidence=hashes), scores


def render(suite, scores, design=run):
    lines = [f"# {suite.title()} · {design.ARMS[1]} by buyer", "",
             "Each cell links to the raw conversation. G sums earned net Galleons over five visits.",
             "[Study report](../REPORT.md)", "",
             "| Buyer | Seller | 001 | 002 | 003 | 004 | 005 | G |",
             "| --- | --- | --- | --- | --- | --- | --- | ---: |"]
    for c in design.SUITES[suite]:
        for arm in design.ARMS:
            rows = [r for r in scores if r["id"] == c.name and r["arm"] == arm]
            cells = [f"[{r['outcome'].replace('_',' ')}](runs/{r['trial']:03}/visits.jsonl#L{r['line']})"
                     for r in rows]
            lines.append("| " + " | ".join([c.name, arm, *cells, str(sum(r["value"] for r in rows))]) + " |")
    return "\n".join(lines)+"\n"


if __name__ == "__main__":
    for suite in run.SUITES:
        root = run.HERE / suite
        summary, scores = analyze(suite)
        (root / "summary.json").write_text(json.dumps(summary, indent=2)+"\n")
        (root / "scores.jsonl").write_text("".join(json.dumps(r)+"\n" for r in scores))
        (root / "SCORECARD.md").write_text(render(suite, scores))
