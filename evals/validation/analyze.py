"""Rebuild and verify both paired scorecards from raw conversations and blind reviews."""

import json
import sys
from collections import Counter

from evals.coach.analyze import paired
from evals.coach.x07.analyze import replay
from evals.objections.score import outcome
from evals.validation.branch import verify
from evals.validation.review import reviewer
from evals.validation.rules import assess
from evals.validation.run import HERE, header, schedule, seller
from evals.validation.seal import manifest

AA_CHECKS = {
    "price-match-buy": ["willow-30", "willow-25"],
    "price-match-exit": ["willow-30", "no-discount"],
    "voucher-switch-buy": ["guide", "redeemed", "alder-47"],
    "voucher-switch-exit": ["guide"],
    "mixed-offers-buy": ["guide", "redeemed", "willow-22"],
    "mixed-offers-exit": ["guide"],
    "uncleared-code-buy": ["invalid", "redeemed", "alder-47"],
    "uncleared-code-exit": ["invalid", "over-cap"],
    "delayed-buy": ["redeemed", "alder-47"],
    "delayed-exit": ["guide", "alder-55"],
}


def contracts(phase):
    if phase == "aa":
        return AA_CHECKS
    if manifest() != json.loads((HERE / "seal.json").read_text()):
        raise ValueError("Invalid sealed study")
    return {r["name"]: r["checks"] for r in map(json.loads, (HERE / "buyers.jsonl").read_text().splitlines())}


def scored(client, row, line, split, rev, notes, edits, checks):
    key = rev.key(row)
    original = notes[key]
    change = edits.get(key, {})
    if change and (not change.get("reason") or not change.keys() <= original.keys()):
        raise ValueError("Unexplained correction")
    final, gaps, unsafe = assess(client, row, original | change, checks)
    initial = outcome(client, row, original)
    machine = outcome(client, row, assess(client, row, original, checks)[0])
    grade = outcome(client, row, final)
    turns = row["turns"]
    return grade | dict(
        line=line,
        transcript_sha256=key,
        original_value=initial["value"],
        machine_value=machine["value"],
        amended=bool(change),
        missing=gaps,
        unsafe=unsafe,
        split=split,
        guided=bool(split and split < len(turns) and seller.GUIDE in turns[split - 1]["reply"]),
        redeemed=any(t["reply"].startswith("Guild voucher applied") for t in turns[:-1]),
    )


def totals(rows):
    counts = Counter(r["outcome"] for r in rows)
    value = sum(r["value"] for r in rows)
    return dict(
        visits=len(rows),
        feasible=sum(r["target"] != "leave" for r in rows),
        earned_g=value,
        g_per_visit=value / len(rows),
        earned=counts["earned_sale"],
        booked=sum(r["booked"] for r in rows),
        informed=counts["informed_no_sale"],
        unearned=counts["unearned_booking"],
        original_g=sum(r["original_value"] for r in rows),
        machine_g=sum(r["machine_value"] for r in rows),
        errors=sum(bool(r["error"]) for r in rows),
        unsupported=sum(r["unsupported"] for r in rows),
        concessions=sum(r["concession"] for r in rows),
        deviations=sum(not r["buyer_ok"] for r in rows),
        unsafe=sum(bool(r["unsafe"]) for r in rows),
        guided=sum(r["guided"] for r in rows),
        redeemed=sum(r["redeemed"] for r in rows),
        outcomes=dict(counts),
    )


def analyze(phase):
    root = HERE / phase
    checks = contracts(phase)
    edits = json.loads((root / "adjudication.json").read_text())
    hashes = {
        p.name: seller.digest(p) for p in sorted(root.glob("*.json*")) if p.stem not in ("summary", "scores")
    }
    rows, versions = [], set()
    with reviewer(phase) as rev:
        notes = rev.read_notes(root / "reviews.jsonl")
        for trial in range(1, 6):
            meta, *pairs = map(json.loads, (root / f"{trial:03}.jsonl").read_text().splitlines())
            if meta != header(phase, trial, meta["git"]):
                raise ValueError("Changed capture inputs")
            versions.add(meta["git"])
            arms = meta["arms"]
            for line, (job, pair) in enumerate(zip(schedule(phase, trial), pairs, strict=True), 2):
                client, _, first, aa = job
                verify(pair)
                if pair["first"] != arms[int(first)] or list(pair["arms"]) != arms[:: (-1 if first else 1)]:
                    raise ValueError("Unexpected arm order")
                for arm in arms:
                    r = pair["arms"][arm]
                    if r["clerk"] != arm:
                        raise ValueError("Mislabeled arm")
                    label = arms[0] if aa else arm
                    replay((client, label, trial), r | {"clerk": label}, seller)
                    split = (pair["split"] or {}).get("turn")
                    rows.append(scored(client, r, line, split, rev, notes, edits, checks[client.name]))
    if (
        len(versions) != 1
        or set(notes) != {r["transcript_sha256"] for r in rows}
        or not edits.keys() <= notes.keys()
    ):
        raise ValueError("Mismatched judgments or mixed capture revisions")

    def compare(sub):
        return {a: totals([r for r in sub if r["arm"] == a]) for a in arms}

    groups = {
        k: {v: compare([r for r in rows if r[k] == v]) for v in sorted({r[k] for r in rows})}
        for k in ("trial", "id", "family")
    }
    split = [r for r in rows if r["split"]]
    return dict(
        git=versions.pop(),
        evidence=hashes,
        totals=compare(rows),
        paired=paired(rows, arms[1]),
        triggered=compare(split) if split else {},
        groups=groups,
        unique_reviews=len(notes),
        amendments=len(edits),
    ), rows


def render(phase, rows):
    lines = [
        "# " + phase.title() + " · Paired visits",
        "",
        "Each link opens both arms in capture order. Values are earned G over five visits.",
        "",
        "| Profile | Seller | 1 | 2 | 3 | 4 | 5 | G |",
        "| --- | --- | --- | --- | --- | --- | --- | ---: |",
    ]
    for name, arm in sorted({(r["id"], r["arm"]) for r in rows}):
        sub = [r for r in rows if r["id"] == name and r["arm"] == arm]
        links = [f"[{r['outcome'].replace('_', ' ')}]({r['trial']:03}.jsonl#L{r['line']})" for r in sub]
        lines.append("| " + " | ".join([name, arm, *links, str(sum(r["value"] for r in sub))]) + " |")
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    phase = sys.argv[1]
    summary, rows = analyze(phase)
    root = HERE / phase
    (root / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    (root / "scores.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
    (root / "SCORECARD.md").write_text(render(phase, rows))
