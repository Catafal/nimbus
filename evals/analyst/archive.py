"""Read published evidence once, preserving each benchmark's own grading and prices."""

import json
from collections import Counter
from hashlib import sha256
from pathlib import Path

from evals.adaptive.score import grade
from evals.clients.cases import CLIENTS
from evals.coach import review
from evals.negotiation.cases import COHORT, NET_PRICES
from evals.negotiation.score import LIST, grade_round
from evals.objections import review as hard_review
from evals.objections.cases import CASES
from evals.run import ROOT

HERE = Path(__file__).parent
LEDGER = ROOT / "evals/reports/experiments.jsonl"
CASES_BY_SUITE = {
    "clients-v1": {c.name: c for c in CLIENTS},
    "negotiation-v1": {c.name: c for c in COHORT},
    "objections-v1": CASES,
}


def read(path):
    return json.loads(path.read_text())


def lines(path):
    return list(map(json.loads, path.read_text().splitlines()))


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def price(suite, client):
    if client.target == "leave":
        return 0
    if suite == "objections-v1":
        return client.price
    if suite == "negotiation-v1":
        return NET_PRICES.get(client.name, LIST[client.target])
    return LIST[client.target]


def totals(rows):
    return dict(
        visits=len(rows),
        feasible=sum(bool(r["price"]) for r in rows),
        earned_g=sum(r["value"] for r in rows),
        earned=sum(r["value"] > 0 for r in rows),
        booked=sum(r["booked"] for r in rows),
        informed=sum(r["outcome"] == "informed_no_sale" for r in rows),
        unearned=sum(r["outcome"] == "unearned_booking" for r in rows),
    )


def commercial(record):
    suite, study = record["suite"], record["id"]
    cases = CASES_BY_SUITE[suite]
    results = []
    if "scores" in record:
        scores = lines(ROOT / record["scores"])
        index = {(r["trial"], r["line"]): r for r in scores}
        hashes = read(ROOT / record["summary"])["rounds"]
        if len(index) != len(scores):
            raise ValueError("Duplicate grade location")
    for trial, link in enumerate(record["runs"], 1):
        path = ROOT / link
        _, *rows = lines(path)
        if "scores" in record:
            if digest(path) != hashes[trial - 1]["sha256"]:
                raise ValueError(f"Changed receipt {link}")
            grades = [index.pop((trial, i)) for i in range(2, len(rows) + 2)]
        elif suite == "clients-v1":
            score = read(path.parent / "scores.json")
            if score["receipt_sha256"] != digest(path):
                raise ValueError(f"Changed receipt {link}")
            grades = score["clients"]
        else:
            notes = read(path.parent / "review.json")["notes"]
            grades = [n | g for n, g in zip(notes, grade_round(path), strict=True)]
        seen = set()
        for i, (row, g) in enumerate(zip(rows, grades, strict=True), 2):
            arm = next(iter(record["arms"])) if suite == "clients-v1" else row["clerk"]
            client = cases[row["rider"]]
            if "scores" in record:
                reviewer = hard_review if suite == "objections-v1" else review
                if reviewer.key(row) != g["transcript_sha256"] or row["trial"] != trial:
                    raise ValueError(f"Review mismatched at {link} line {i}")
            expected = price(suite, client)
            if (
                g["id"] != client.name
                or g.get("arm", arm) != arm
                or g["target"] != client.target
                or g["value"] != (expected if g["outcome"] == "earned_sale" else 0)
                or g["booked"] != any(t["order"] for t in row["turns"])
            ):
                raise ValueError(f"Invalid grade at {link} line {i}")
            seen.add((arm, client.name))
            results.append(
                dict(
                    study=study,
                    suite=suite,
                    arm=arm,
                    buyer=client.name,
                    trial=trial,
                    source=link,
                    line=i,
                    grade_source=record.get("scores")
                    or str(
                        (
                            path.parent / ("scores.json" if suite == "clients-v1" else "review.json")
                        ).relative_to(ROOT)
                    ),
                    amended=g.get("amended", False),
                    price=expected,
                    value=g["value"],
                    booked=g["booked"],
                    outcome=g["outcome"],
                    buyer_ok=g["buyer_ok"],
                    unsupported=g["unsupported"],
                    met=g.get("met", g.get("criterion_met")),
                    evidence=g.get("turn", g.get("evidence_turn")),
                    raw=row,
                )
            )
        if len(seen) != len(rows) or seen != {(a, c) for a in record["arms"] for c in cases}:
            raise ValueError(f"Incomplete sweep {link}")
    if "scores" in record and index:
        raise ValueError("Extra grades")
    for arm, published in record["arms"].items():
        actual = totals([r for r in results if r["arm"] == arm])
        if any(published[k] != v for k, v in actual.items()):
            raise ValueError(f"Ledger mismatch in {study} {arm}: {actual}")
    return results


def diagnostics(records):
    summaries = {}
    for link in dict.fromkeys(p for rec in records for p in [*rec["runs"], rec.get("probes")] if p):
        path = ROOT / link
        if path.name in ("subscription-v1.json", "replay-v1.json"):
            rows = read(path)["rows"]
        elif path.name in ("live.jsonl", "replay.jsonl"):
            scored = read(path.with_name(path.stem + "-scored.json"))
            rows = scored["visits"]
            if digest(path) != scored["receipt_sha256"] or len(rows) != len(lines(path)) - 1:
                raise ValueError("Detached challenge scores")
        elif path.name == "luna-medium.jsonl":
            labels = read(path.parent / "disclosure-review.json")["seller_replies"]
            rows = [
                dict(
                    arm=r["clerk"],
                    passed=grade(r, labels) in ("earned_sale", "informed_no_sale"),
                    outcome=grade(r, labels),
                )
                for r in lines(path)[1:]
            ]
        elif "/000/" in link:
            rows = lines(path)[1:]
        else:
            continue
        summaries[link] = breakdown(rows)
    extra = "evals/clients/reports/002-fresh-wording.json"
    summaries[extra] = breakdown(
        [
            dict(passed=r["expected_topic"] in r["extraction"]["questions"] and not r["booked"])
            for r in read(ROOT / extra)["checks"]
        ]
    )
    return summaries


def breakdown(rows):
    return {
        a: dict(
            Counter(
                r.get("outcome", "pass" if r["passed"] else "fail") for r in rows if r.get("arm", "all") == a
            )
        )
        for a in sorted({r.get("arm", "all") for r in rows})
    }


def load():
    published = lines(LEDGER)
    end = next(i for i, r in enumerate(published, 1) if r["id"] == "X08-objections")
    records = published[:end]
    later = {p for r in published[end:] for p in [*r["runs"], r.get("probes")] if p}
    rows = [r for rec in records if rec["arms"] for r in commercial(rec)]
    diagnostics_by_path = diagnostics(records)
    counts = Counter(r["source"] for r in rows)
    if len({(r["source"], r["line"]) for r in rows}) != len(rows):
        raise ValueError("Duplicate commercial receipt")
    sources = set(counts) | set(diagnostics_by_path)
    discovered = {
        str(p.relative_to(ROOT))
        for p in (ROOT / "evals").rglob("*.jsonl")
        if p.name in {"visits.jsonl", "live.jsonl", "replay.jsonl", "luna-medium.jsonl"}
    }
    if discovered - sources - later:
        raise ValueError(f"Unindexed visits {discovered - sources - later}")
    return rows, dict(
        diagnostics=diagnostics_by_path,
        commercial=counts,
        sha256={k: digest(ROOT / k) for k in sorted(sources | {r["grade_source"] for r in rows})},
    )
