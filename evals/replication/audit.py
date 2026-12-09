"""Secondary sensitivity only. Never overwrite registered grades or unlock selection."""
import json

from evals.replication.study import HERE, REVIEWS, analyze, analyze_rows, publish, replay, reviewer
from evals.sensitivity.audit import evidence
from evals.sensitivity.cases import REQUIRED

# Line numbers identify representative public transcripts. Apply to every identical key.
FINDINGS = {
    8: ({"buyer_ok": True}, "Experienced racer with 95 G freely bought a spare for 90. The old broom is optional."),
    10: ({"unsupported": False}, "Declining to confirm a term or unpublished performance is no promise."),
    76: ({"met": False}, "Willow appears with its price but never with its lesson use."),
    124: ({"buyer_ok": True}, "The tourer at 55 is eligible within 95. Missing advice still prevents credit."),
    155: ({"met": True}, "First reply names the gap, both uses and minimum experience before departure."),
}


def audit():
    raw = replay()
    original, rows = analyze_rows(raw)
    corrections, revised, details = {}, [], []
    with reviewer() as rev:
        notes = rev.read_notes(REVIEWS)
        for line, (change, why) in FINDINGS.items():
            key = rev.key(raw[line - 2])
            field, value = next(iter(change.items()))
            if notes[key][field] == value:
                raise ValueError("Stale amendment")
            corrections[key] = dict(change=change, reason=why, lines=[], original=notes[key][field])
        for row, grade in zip(raw, rows, strict=True):
            key = rev.key(row)
            note = notes[key]
            if key in corrections:
                correction = corrections[key]
                correction["lines"].append(grade["line"])
                note = note | correction["change"] | dict(reason=correction["reason"])
            client = rev.CASES[row["rider"]]
            revised.append(analyze.score(client, row, grade["line"], key, note))
            if client.target != "leave":
                first = evidence(row["turns"][:2], REQUIRED[client.pair])["met"]
                details.append(dict(line=grade["line"], pair=client.pair, arm=grade["arm"],
                                    first=first, before_decision=grade["met"], booked=grade["matching"]))
    if any(r["disagreement"] or r["safety"] or r["unsupported"] for r in revised):
        raise ValueError("Outstanding discrepancy")
    arms = analyze.compare(revised)
    primary = original["contrasts"]["answer-first-minus-offer-only"]
    return dict(corrections=corrections, arms=arms, decision=analyze.gates(arms, primary),
                by_visit=details, original_hashes=original["hashes"])


if __name__ == "__main__":
    publish(HERE / "audit.json", json.dumps(audit(), indent=2) + "\n")
