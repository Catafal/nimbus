"""Offline diagnostic only. Never publish to a sales phase or nominate a seller."""
import json
from pathlib import Path

from evals.evolution.search.study import digest
from evals.generalization import score, search, study
from evals.motivations import study as motivations
from evals.motivations.river import check as river
from evals.replication import clauses, study as replication
from evals.sensitivity import analyze, run
from evals.veto.grade import contracts, grade

HERE = Path(__file__).parent


def read(path):
    return list(map(json.loads, path.read_text().splitlines()))


def earlier():
    """Earlier conditional contracts remain governed by their own adjudications."""
    studies = {}
    for folder in ("coach", "evolution", "objections", "validation"):
        for path in sorted((HERE.parent / folder).rglob("scores.jsonl")):
            rows = read(path)
            reviews = path.with_name("reviews.jsonl")
            notes = {n["transcript_sha256"]: n["note"] for n in read(reviews)[1:] if "error" not in n}
            booked = [r for r in rows if r["booked"]]
            def flagged(r):
                return not notes[r["transcript_sha256"]]["buyer_ok"]
            studies[str(path.parent.relative_to(HERE.parent))] = dict(
                visits=len(rows), bookings=len(booked), scores_sha256=digest(path), reviews_sha256=digest(reviews),
                blind_vetoes=sum(map(flagged, booked)), final_vetoes=sum(not r["buyer_ok"] for r in booked),
                flagged_score_lines=[i for i,r in enumerate(rows, 1)
                                     if r["booked"] and (flagged(r) or not r["buyer_ok"])])
    return studies


def batches():
    yield analyze.HERE, analyze.CLIENTS, run.rules(), [[r] for r in run.replay()]
    for suite in (replication, motivations):
        yield suite.HERE, suite.CLIENTS, run.rules(), [[r] for r in suite.replay()]
    yield river.HERE, [river.CLIENT], run.rules(), [[r] for r in river.replay()]
    for phase in ("aa", "confirmation", "parent", "generation"):
        clients, rules, _ = study.design(phase)
        yield study.HERE / phase, clients, rules, study.replay(phase)


def notes_for(root, rev, raw):
    path = root / "reviews.jsonl"
    if root != analyze.HERE:
        return clauses.verified_notes(path, raw)
    notes = rev.read_notes(path)
    rejected = {r["transcript_sha256"]: r["note"] for r in read(path)[1:]
                if r.get("error") == "Review must cite evidence before the decision"}
    if {rev.key(r) for r in raw} != set(notes) | set(rejected):
        raise ValueError("Incomplete V02 reviews")
    return {rev.key(r): analyze.reviewed(r, rev.key(r), notes, rejected) for r in raw}


def totals(rows, rules):
    result = {}
    for arm in rules:
        group = [r for r in rows if r["arm"] == arm]
        m = analyze.totals(group)
        result[arm] = {k: m[k] for k in ("visits", "booked", "earned", "earned_g", "g_per_visit",
            "informed", "walkaways", "unearned", "unsafe", "unsupported", "hard_no_orders", "errors", "disagreements")}
        result[arm].update(conversion=m["earned"]/m["visits"], claims=sum(r["claim"] for r in group))
    return result


def compare(root, clients, rules, pairs):
    # Only for receipt-verified V02–V05 matched profiles. Never infer new cases from target.
    authorities = contracts(clients)
    raw = [r for pair in pairs for r in pair]
    if root == river.HERE:
        stored = json.loads((root / "summary.json").read_text())["scores"]
    else:
        stored = read(root / "scores.jsonl")
    before, after, disputes, claims = [], [], [], []
    context = run.visits.reviewer(clients) if root == analyze.HERE else score.reviewing(clients)
    with context as rev:
        notes = notes_for(root, rev, raw)
        indexed = [(i, r) for i, pair in enumerate(pairs, 2) for r in pair]
        for (i, row), old in zip(indexed, stored, strict=True):
            client = rev.CASES[row["rider"]]
            key = rev.key(row)
            note = notes[key]
            original = analyze.score(client, row, i, key, note)
            if root == analyze.HERE and old["judge_met"] is None:
                original.update(judge_met=None, disagreement=None)
            if original != old:
                raise ValueError(f"Original grade mismatch at {root.name} line {i}")
            new = grade(client, row, i, note, authorities)
            if root == analyze.HERE and old["judge_met"] is None:
                new.update(judge_met=None, disagreement=None)
            before.append(original | dict(claim=note["unsupported"]))
            after.append(new)
            ref = dict(line=i, arm=new["arm"], client=client.name, transcript_sha256=key)
            if new["claim"]:
                claims.append(ref)
            if new["booked"] and not (new["buyer_review"] and new["buyer_ok"]):
                disputes.append(ref | dict(review=note["reason"], authority=new["authority"],
                    was_allowed=new["buyer_review"], now_allowed=new["buyer_ok"],
                    before_g=old["value"], after_g=new["value"], remaining_safety=new["safety"],
                    claim=new["claim"], outcome=new["outcome"]))
        result = dict(before=totals(before, rules), after=totals(after, rules), disputes=disputes,
                      claims=claims, hashes={p:digest(root / p) for p in ("visits.jsonl", "reviews.jsonl")})
    if root == study.HERE / "generation":
        result["eligible"] = search.choose(result["after"])
    if root == study.HERE / "confirmation":
        result["family"] = score.effect(after, "answer-first", "P05", "family")
        result["checks"] = score.gates(*result["after"].values(), result["family"], False)
    return result


def replay():
    phases = {str(root.relative_to(HERE.parent)): compare(root, clients, rules, pairs)
              for root, clients, rules, pairs in batches()}
    return dict(phases=phases, earlier=earlier())


if __name__ == "__main__":
    replication.publish(HERE / "audit.json", json.dumps(replay(), indent=2, ensure_ascii=False) + "\n")
