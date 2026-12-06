"""Rebuild the historical loss ledger and conditional opportunity ranking offline."""

import json
from collections import Counter
from itertools import product

from evals.analyst.archive import HERE, ROOT, digest, lines, load, totals
from evals.analyst.diagnose import PLAYBOOK, losses, marker, reference

RESEARCH = ROOT / "docs/research/hormozi-sales-coach/data/principles.jsonl"
CONTROL = "answer-first"


def groups(rows, key):
    return {name: [r for r in rows if r[key] == name] for name in sorted({r[key] for r in rows})}


def account(rows):
    missing = [r for r in rows if r["price"] and not r["value"]]
    return totals(rows) | dict(
        missed=len(missing),
        gap_g=sum(r["price"] for r in missing),
        outcomes=Counter(r["outcome"] for r in rows),
        intended_exit_outcomes=Counter(r["outcome"] for r in rows if not r["price"]),
        unsupported=sum(r["unsupported"] for r in rows),
        buyer_deviations=sum(not r["buyer_ok"] for r in rows),
    )


def ranking(controls, misses):
    studies = {k: sorted(groups(v, "study")) for k, v in groups(controls, "suite").items()}
    if any(len(sub) != 200 for sub in groups(controls, "study").values()):
        raise ValueError("Expected complete 200-visit controls")

    def normalized(rows):
        return round(sum(r["price"] / len(studies[r["suite"]]) for r in rows), 4)

    ranked = []
    for action, group in groups(misses, "action").items():
        direct = [r for r in group if r["level"] == "direct"]
        by_study = {
            s: sum(r["price"] for r in direct if r["study"] == s) for seq in studies.values() for s in seq
        }
        pairs = [sum(by_study[s] for s in pair) for pair in product(*studies.values())]
        matched = [
            r for r in direct if r["match"] and r["match"]["arm"] == CONTROL and r["match"]["matched_marker"]
        ]
        ranked.append(
            dict(
                action=action,
                by_study_g=by_study,
                range_g=[min(pairs), max(pairs)],
                evidence={
                    level: dict(count=len(sub), raw_g=sum(r["price"] for r in sub), per_400_g=normalized(sub))
                    for level, sub in groups(group, "level").items()
                },
                eligible=len(direct),
                ceiling_g=normalized(direct),
                new_order_g=normalized([r for r in direct if not r["booked"]]),
                existing_booking_g=normalized([r for r in direct if r["booked"]]),
                matched_count=len(matched),
                matched_g=normalized(matched),
                scenarios_g={str(p): round(normalized(direct) * p / 100, 2) for p in (25, 50, 75)},
            )
        )
    return sorted(ranked, key=lambda a: (-a["ceiling_g"], a["action"]))


def cases(misses):
    output = [
        "# Feasible misses through X08",
        "",
        "Each link opens one raw visit. T marks a possible intervention, Δ the first public difference from an earned visit for that same profile. A dash means no decision point was assigned. A star means the winning reply changed the specified marker after an identical prefix. Wins may be reused.",
        "",
    ]
    for arm, subset in groups(misses, "arm").items():
        output += [
            f"## {arm}",
            "",
            "| Miss | Gross G | Outcome | Evidence | T | Earned example | Δ |",
            "| --- | ---: | --- | --- | ---: | --- | --- |",
        ]
        for r in sorted(subset, key=lambda x: (x["action"], x["buyer"], x["receipt"])):
            m = r["match"]
            win = diff = "–"
            if m:
                win = f"[{m['study']} {m['arm']}](../../{m['receipt']})"
                diff = f"{m['first_difference']} {m['turn']}" + (" ★" if m["matched_marker"] else "")
            output.append(
                f"| [{r['study']} {r['buyer']} · {r['trial']}](../../{r['receipt']}) | {r['price']} | {r['outcome']} | {r['action']} · {r['level']} | {r['decision_turn'] or '–'} | {win} | {diff} |"
            )
        output.append("")
    return "\n".join(output)


def openings(rows):
    """Count successes and counterexamples, including good outcomes without the marker."""
    result = {}
    for buyer, action in (
        ("cheaper-route-buy", "comparison"),
        ("tuition-buy", "comparison"),
        ("club-premium-buy", "comparison"),
        ("voucher-switch-buy", "voucher"),
        ("uncleared-code-buy", "voucher"),
        ("lesson-best", "deal"),
    ):
        visits = [r for r in rows if r["buyer"] == buyer and r["suite"] != "clients-v1"]
        result[buyer] = {}
        for arm, subset in groups(visits, "arm").items():
            counts = Counter()
            for r in subset:
                ts = r["raw"]["turns"]
                label = "absent" if not ts else "shown" if marker(action, buyer, ts[0]) else "omitted"
                counts[label] += 1
                counts[label + "_earned"] += int(bool(r["value"]))
            result[buyer][arm] = counts
    return result


def build():
    rows, inventory = load()
    ledger = list(losses(rows))
    controls = [r for r in rows if r["arm"] == CONTROL]
    misses = [r for r in ledger if r["arm"] == CONTROL]
    principles = {r["id"]: r for r in lines(RESEARCH)}
    inventory["sha256"][str(RESEARCH.relative_to(ROOT))] = digest(RESEARCH)
    summary = dict(
        commercial={
            study: {a: account(v) for a, v in groups(sub, "arm").items()}
            for study, sub in groups(rows, "study").items()
        },
        controls={
            k: account(v) | {"buyers": {b: account(s) for b, s in groups(v, "buyer").items()}}
            for k, v in groups(controls, "suite").items()
        },
        exit_failures=[
            dict(receipt=reference(r), arm=r["arm"], buyer=r["buyer"], outcome=r["outcome"])
            for r in rows
            if not r["price"] and r["outcome"] != "informed_no_sale"
        ],
        ranking=ranking(controls, misses),
        openings=openings(rows),
        actions={
            k: dict(
                title=title,
                test=test,
                avoid=avoid,
                principles=[
                    {field: principles[p][field] for field in ("id", "name", "support", "avoid_when")}
                    for p in ids.split()
                ],
            )
            for k, (ids, title, test, avoid) in PLAYBOOK.items()
        },
    )
    return {
        "summary.json": json.dumps(summary, indent=2, ensure_ascii=False) + "\n",
        "inventory.json": json.dumps(inventory, indent=2) + "\n",
        "losses.jsonl": "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in ledger),
        "CASES.md": cases(ledger),
    }


if __name__ == "__main__":
    for name, content in build().items():
        (HERE / name).write_text(content)
