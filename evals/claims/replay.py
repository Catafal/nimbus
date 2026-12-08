"""Regrade verified conversations offline. Preserve all prior evidence and decisions."""
import json

from evals.claims.calibrate import calibrate
from evals.claims.grade import HERE, adjudicate
from evals.evolution.search.study import digest
from evals.generalization import score, search, study
from evals.replication.study import publish
from evals.sensitivity import analyze, run
from evals.veto import replay as prior
from evals.veto.grade import contracts, grade


def compare(root, clients, rules, pairs, baseline):
    authorities = contracts(clients)
    raw = [r for pair in pairs for r in pair]
    before, after, flagged = [], [], {}
    context = run.visits.reviewer(clients) if root == analyze.HERE else score.reviewing(clients)
    with context as rev:
        notes = prior.notes_for(root, rev, raw)
        for i, pair in enumerate(pairs, 2):
            for row in pair:
                client = rev.CASES[row["rider"]]
                key = rev.key(row)
                note = notes[key]
                old = grade(client, row, i, note, authorities)
                new = adjudicate(client, row, i, note, authorities)
                if old["safety"] != new["safety"] or old["met"] != new["met"]:
                    raise ValueError("Non-claim evidence changed")
                before.append(old)
                after.append(new)
                if old["claim"] or new["claim"]:
                    entry = flagged.setdefault(key, dict(reason=note["reason"], original=old["claim"],
                        blocked=new["claim"], evidence=new["claim_evidence"], visits=[]))
                    entry["visits"].append(dict(line=i, arm=new["arm"], before=old["outcome"],
                        after=new["outcome"], delta_g=new["value"] - old["value"]))
        original = prior.totals(before, rules)
        revised = prior.totals(after, rules)
    if original != baseline["after"]:
        raise ValueError(f"Veto baseline drift in {root}")
    result = dict(before=original, after=revised, reviews=flagged, turns=sum(r["turns"] for r in after),
                  hashes=baseline["hashes"])
    if root == study.HERE / "generation":
        result["diagnostic_choice"] = search.choose(revised)
        pairs = [[r for r in after if r["line"] == i and r["arm"] in ("G01", "G02")]
                 for i in sorted({r["line"] for r in after})]
        result["children"] = dict(
            matched_buyers=len(pairs),
            same_transcript=sum(a["transcript_sha256"] == b["transcript_sha256"] for a,b in pairs),
            same_outcome=sum((a["outcome"], a["value"]) == (b["outcome"], b["value"]) for a,b in pairs),
            reverse_order_choice=search.choose({a: revised[a] for a in ("answer-first", "G02", "G01")}),
        )
    if root == study.HERE / "confirmation":
        result["family"] = score.effect(after, "answer-first", "P05", "family")
        result["checks"] = score.gates(revised["answer-first"], revised["P05"], result["family"], False)
    return result


def replay():
    seal = json.loads((HERE / "seal.json").read_text())
    if not seal or any(digest(HERE / f) != expected for f, expected in seal.items()):
        raise ValueError("Claim checker or prior inputs changed")
    controls = calibrate()
    original = json.loads((prior.HERE / "audit.json").read_text())["phases"]
    phases = {}
    for root, clients, rules, pairs in prior.batches():
        name = str(root.relative_to(HERE.parent))
        baseline = original[name]
        if any(digest(root / path) != value for path, value in baseline["hashes"].items()):
            raise ValueError("Visit or review receipt changed")
        phases[name] = compare(root, clients, rules, pairs, baseline)
    if phases.keys() != original.keys():
        raise ValueError("Incomplete replay")
    return dict(controls=controls, phases=phases)


if __name__ == "__main__":
    publish(HERE / "audit.json", json.dumps(replay(), indent=2, ensure_ascii=False) + "\n")
