"""Reproduce the frozen seller's visit ledger, cluster interval and per-buyer results offline."""
from collections import Counter
import json
from random import Random
from statistics import mean

from evals.objections.cases import CASES, COHORT
from evals.objections.review import key, read_notes
from evals.objections.run import ARM, HERE, TRIALS, digest, locked
from evals.objections.score import outcome


def read_run(path, trial):
    header, *rows = map(json.loads, path.read_text().splitlines())
    expected = list(CASES)
    if (header["trial"] != trial or header["schedule"] != expected
            or [r["rider"] for r in rows] != expected
            or any(header[k] != v for k,v in locked().items())):
        raise ValueError(f"Unexpected inputs or incomplete schedule in {path}")
    for r in rows:
        turns = r["turns"]
        if (r["trial"] != trial or r["clerk"] != ARM or len(turns) > header["max_moves"]
                or (not turns and not r["error"])
                or (turns and turns[0]["message"] != CASES[r["rider"]].opening)):
            raise ValueError(f"Unexpected conversation in {path}")
    return header["git"], rows


def summarize(rows):
    outcomes = Counter(r["outcome"] for r in rows)
    value = sum(r["value"] for r in rows)
    feasible = sum(r["target"] != "leave" for r in rows)
    return dict(visits=len(rows), feasible=feasible, earned_g=value, g_per_visit=value/len(rows),
                possible_g=sum(CASES[r["id"]].price or 0 for r in rows),
                earned=outcomes["earned_sale"], booked=sum(r["booked"] for r in rows),
                informed=outcomes["informed_no_sale"], unearned=outcomes["unearned_booking"],
                concessions=sum(r["concession"] for r in rows), outcomes=dict(outcomes),
                buyer_deviations=sum(not r["buyer_ok"] for r in rows),
                unsupported=sum(r["unsupported"] for r in rows), errors=sum(bool(r["error"]) for r in rows),
                extractor_calls=sum(r["extractor_calls"] for r in rows), mean_turns=mean(r["turns"] for r in rows))


def interval(rows):
    values = [mean(r["value"] for r in rows if r["pair"] == c.pair) for c in COHORT[::2]]
    rng = Random(601)
    draws = sorted(mean(rng.choices(values, k=len(values))) for _ in range(10000))
    return [draws[249], draws[9749]]


def analyze(study=HERE):
    notes = read_notes(study / "reviews.jsonl")
    corrections = json.loads((study / "adjudication.json").read_text())
    audit = json.loads((study / "audit.json").read_text())
    rounds, scores, versions = [], [], set()
    for trial in TRIALS:
        path = study / f"runs/{trial:03}/visits.jsonl"
        revision, rows = read_run(path, trial)
        versions.add(revision)
        current = []
        for line, row in enumerate(rows, 2):
            k = key(row)
            amendment = corrections.get(k, {})
            if amendment and ("reason" not in amendment or not amendment.keys() <= notes[k].keys()):
                raise ValueError("Each correction needs a reason and known fields")
            score = outcome(CASES[row["rider"]], row, notes[k] | amendment)
            current.append(dict(score, transcript_sha256=k, line=line))
        scores.extend(current)
        rounds.append(dict(trial=trial, sha256=digest(path), **summarize(current)))
    seen = {r["transcript_sha256"] for r in scores}
    if (len(versions) != 1 or seen != set(notes) or not corrections.keys() <= seen
            or set(audit["transcript_digests"]) != seen):
        raise ValueError("Incomplete audit, extra grades or different source revisions")
    groups = {field: {v: summarize([r for r in scores if r[field] == v])
                      for v in dict.fromkeys(r[field] for r in scores)} for field in ("family", "pair", "id")}
    hashes = {name: digest(study / name) for name in ("reviews.jsonl", "adjudication.json", "audit.json")}
    return dict(suite="objections-v1", seller=ARM, git=versions.pop(), totals=summarize(scores),
                interval95=interval(scores), rounds=rounds, groups=groups, evidence=hashes), scores


def render(summary, scores):
    lines = ["# Objections v1 · Per-buyer baseline", "",
             "First five columns show the decision in each fresh sweep. Click a result for its raw conversation.",
             "The last column sums earned Galleons over those five visits. See the [report](REPORT.md) for the interpretation.",
             "", "| Buyer | 001 | 002 | 003 | 004 | 005 | G |", "| --- | --- | --- | --- | --- | --- | ---: |"]
    for line, c in enumerate(COHORT, 2):
        cells = []
        for trial in TRIALS:
            r = scores[(trial-1)*len(COHORT)+line-2]
            label = r["outcome"].replace("_", " ")
            cells.append(f"[{label}](runs/{trial:03}/visits.jsonl#L{line})")
        total = summary["groups"]["id"][c.name]["earned_g"]
        lines.append("| " + " | ".join([c.name, *cells, str(total)]) + " |")
    return "\n".join(lines)+"\n"


if __name__ == "__main__":
    summary, scores = analyze()
    (HERE / "summary.json").write_text(json.dumps(summary, indent=2)+"\n")
    (HERE / "scores.jsonl").write_text("".join(json.dumps(s)+"\n" for s in scores))
    (HERE / "SCORECARD.md").write_text(render(summary, scores))
    print(json.dumps(summary["totals"], indent=2))
