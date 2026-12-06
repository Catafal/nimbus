"""Rebuild visit-level verdicts and matched estimates without spending subscription quota."""
from collections import Counter, defaultdict
import json
from random import Random
from statistics import mean, median

from evals.coach.coach import digest
from evals.coach.review import CASES, key, read_notes, validate
from evals.coach import run as x01
from evals.coach.run import STUDY
from evals.negotiation.score import outcome


def read_run(study, trial, design=x01):
    path = study / f"runs/{trial:03}/visits.jsonl"
    header, *rows = map(json.loads, path.read_text().splitlines())
    expected = [[c.name if trial else c["id"], a] for c,a,_ in design.schedule(trial)]
    actual = [[r["rider"], r["clerk"]] if trial else [r["id"], r["arm"]] for r in rows]
    if (actual != expected or header["schedule"] != expected or header["trial"] != trial
            or any(header[k] != v for k,v in design.lock().items())):
        raise ValueError(f"Unexpected or incomplete schedule or changed inputs in {path}")
    if trial and any(r["trial"] != trial or (r["turns"] and
                r["turns"][0]["message"] != CASES[r["rider"]].opening) for r in rows):
        raise ValueError(f"Unexpected conversation in {path}")
    return header["git"], digest(path), rows


def summarize(rows):
    outcomes = Counter(r["outcome"] for r in rows)
    value = sum(r["value"] for r in rows)
    earned = outcomes["earned_sale"]
    return dict(visits=len(rows), feasible=sum(r["target"] != "leave" for r in rows),
                earned_g=value, g_per_visit=value/len(rows), earned=earned,
                booked=sum(r["booked"] for r in rows), informed=outcomes["informed_no_sale"],
                unearned=outcomes["unearned_booking"], concessions=sum(r["concession"] for r in rows),
                outcomes=dict(outcomes), deviations=sum(not r["buyer_ok"] for r in rows),
                unsupported=sum(r["unsupported"] for r in rows),
                errors=outcomes["provider_error"], extractor_calls=sum(r["extractor_calls"] for r in rows),
                mean_turns=mean(r["turns"] for r in rows), median_seconds=median(r["seconds"] for r in rows),
                target_requests=sum(r["target_recognized"] is not None for r in rows),
                recognized=sum(r["target_recognized"] is True for r in rows))


def paired(rows, candidate="X01"):
    clusters = defaultdict(int)
    for r in rows:
        clusters[r["pair"]] += r["value"] if r["arm"] == candidate else -r["value"]
    # Two matched profiles, each repeated five times per strategy.
    effects = {pair: value / 10 for pair,value in clusters.items()}
    values = list(effects.values())
    rng = Random(101)
    draws = sorted(mean(rng.choices(values, k=len(values))) for _ in range(10000))
    return dict(delta=mean(values), interval95=[draws[249], draws[9749]], pair_effects=effects,
                leave_one_pair_out={p: (sum(values)-v)/(len(values)-1) for p,v in effects.items()})


def analyze(study=STUDY, design=x01):
    control, candidate = design.ARMS
    notes = read_notes(study / "reviews.jsonl")
    amendments = json.loads((study / "adjudication.json").read_text())
    head, probe_sha, probes = read_run(study, 0, design)
    scores, rounds, seen = [], [], set()
    for trial in range(1,6):
        revision, receipt, rows = read_run(study, trial, design)
        if revision != head:
            raise ValueError("Different source revisions")
        current = []
        for line,row in enumerate(rows,2):
            review_id = key(row)
            seen.add(review_id)
            correction = amendments.get(review_id, {})
            if correction and ("reason" not in correction or not correction.keys() <= notes[review_id].keys()):
                raise ValueError("Corrections need a reason and known fields")
            note = notes[review_id] | correction
            validate(note, row)
            client = CASES[row["rider"]]
            grade = outcome(client, row, note)
            recognized = None
            if client.pair == "lesson-deal":
                first = next(iter(row["extractions"]), {})
                recognized = "discount" in first.get("validated", {}).get("questions", [])
            current.append(dict(grade, trial=trial, pair=client.pair, transcript_sha256=review_id,
                                line=line, evidence_turn=note["turn"], buyer_ok=note["buyer_ok"],
                                unsupported=note["unsupported"], target_recognized=recognized,
                                turns=len(row["turns"]), seconds=row["seconds"],
                                extractor_calls=len(row["extractions"]), requested=note["requested"],
                                criterion_met=note["met"], error=row["error"]))
        scores.extend(current)
        arms = {a: summarize([r for r in current if r["arm"] == a]) for a in design.ARMS}
        rounds.append(dict(trial=trial, sha256=receipt, arms=arms,
                           delta=arms[candidate]["g_per_visit"] - arms[control]["g_per_visit"]))
    if set(notes) != seen or not amendments.keys() <= seen:
        raise ValueError("Review set differs from the evaluated transcripts")
    totals = {a: summarize([r for r in scores if r["arm"] == a]) for a in design.ARMS}
    probe_totals = {}
    for arm in design.ARMS:
        checks = [(case,row) for (case,a,_),row in zip(design.schedule(0), probes, strict=True) if a == arm]
        probe_totals[arm] = dict(passed=sum(r["passed"] for c,r in checks), count=len(checks),
                                 misses=[c["id"] for c,r in checks if not r["passed"]],
                                 false_requests=[c["id"] for c,r in checks if c.get("discount") is False and r.get("discount")],
                                 errors=sum("error" in r for c,r in checks))
    by_client = {}
    for client in CASES:
        by_client[client] = {a: summarize([r for r in scores if r["arm"] == a and r["id"] == client])
                             for a in design.ARMS}
    summary = dict(clients=by_client, experiment=candidate, git=head, totals=totals, rounds=rounds, paired=paired(scores, candidate),
                   probes=probe_totals, probe_sha256=probe_sha, reviews_sha256=digest(study / "reviews.jsonl"),
                   adjudication_sha256=digest(study / "adjudication.json"))
    return summary, scores


if __name__ == "__main__":
    summary, visits = analyze()
    (STUDY / "summary.json").write_text(json.dumps(summary, indent=2)+"\n")
    (STUDY / "scores.jsonl").write_text("".join(json.dumps(r)+"\n" for r in visits))
    print(json.dumps(summary["totals"], indent=2))
