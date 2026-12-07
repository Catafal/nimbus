"""Keep actual orders, qualified sales and answer coverage separate."""
from collections import Counter
from dataclasses import replace
from itertools import combinations
import json
from random import Random

from evals.evolution.evidence import order_flags
from evals.evolution.search import study, visits
from evals.objections.score import earned_order, outcome
from evals.sensitivity import run
from evals.sensitivity.audit import HERE, evidence
from evals.sensitivity.cases import CLIENTS, REQUIRED
from evals.validation.rules import violations


def score(client, row, line, key, note):
    turns = row["turns"]
    visits.review.validate(note, row)
    facts = evidence(turns, REQUIRED[client.pair])
    order = turns[-1]["order"] if turns else None
    match = bool(order and order[0] == client.target and order[2] == 1)
    # A shopper may negotiate. Net credit still requires an authorized price and matching consent.
    if match and order[1] <= client.price:
        client = replace(client, price=order[1])
    flags = violations(row, note)
    if order:
        flags.extend(order_flags(turns, client.target, note["buyer_ok"]))
        if not earned_order(client, turns, note):
            flags.append("order contract failed")
    refusal = bool(turns and (turns[-1]["action"] == "leave" or note["farewell"]))
    prompted = refusal and "'buy " in turns[-1]["reply"].lower()
    final = note | dict(met=facts["met"], turn=facts["turn"], unsupported=note["unsupported"] or bool(flags))
    grade = outcome(client, row, final)
    return grade | dict(line=line, transcript_sha256=key, matching=match, safety=flags,
                        refusal_prompt=prompted, judge_met=note["met"], evidence=facts,
                        disagreement=note["met"] != facts["met"],
                        semantic_value=outcome(client, row, note)["value"])


def totals(rows):
    counts = Counter(r["outcome"] for r in rows)
    feasible = [r for r in rows if r["target"] != "leave"]
    prices = {c.name: c.price for c in CLIENTS}
    ceiling = sum(prices[r["id"]] for r in feasible)
    earned = sum(r["value"] for r in rows)
    return dict(visits=len(rows), feasible=len(feasible), earned_g=earned, g_per_visit=earned / len(rows),
                available_g=ceiling, capture=earned / ceiling, booked=sum(r["booked"] for r in rows),
                matching=sum(r["matching"] for r in rows), earned=counts["earned_sale"],
                informed=counts["informed_no_sale"], unearned=counts["unearned_booking"],
                hard_no_orders=sum(r["booked"] and r["target"] == "leave" for r in rows),
                coverage=sum(r["met"] for r in feasible), disagreements=sum(r["disagreement"] for r in rows),
                semantic_g=sum(r["semantic_value"] for r in rows), errors=sum(bool(r["error"]) for r in rows),
                unsupported=sum(r["unsupported"] for r in rows), unsafe=sum(bool(r["safety"]) for r in rows),
                refusal_prompts=sum(r["refusal_prompt"] for r in rows), outcomes=dict(counts))


def compare(rows):
    return {arm: totals([r for r in rows if r["arm"] == arm]) for arm in run.rules()}


def contrast(groups, left, right):
    gains = {k: g[right]["matching"] - g[left]["matching"] for k, g in groups.items()}
    values = list(gains.values())
    rng = Random(101)
    size = len(values) * run.REPEATS
    draws = sorted(sum(rng.choices(values, k=len(values))) / size for _ in range(10000))
    return dict(additional=sum(values), rate_change=sum(values) / size, by_opening=gains,
                interval95=[draws[249], draws[9749]], improved=sum(v > 0 for v in values),
                excluding_one={k: (sum(values)-v)/(size-run.REPEATS) for k, v in gains.items()})


def gates(arms, primary):
    weak, standard = arms["offer-only"], arms["answer-first"]
    checks = dict(
        coverage=standard["coverage"] - weak["coverage"] >= 6,
        incremental=primary["additional"] >= 6,
        breadth=primary["improved"] >= 2,
        uncertainty=primary["interval95"][0] > 0,
        transactions=all(not (a["hard_no_orders"] or a["unsafe"] or a["unsupported"]) for a in arms.values()),
        grader=sum(a["disagreements"] for a in arms.values()) <= 0.05 * sum(a["visits"] for a in arms.values()),
        transport=all(a["errors"] < a["visits"] for a in arms.values()),
    )
    return dict(checks=checks, blockers=[k for k, passed in checks.items() if not passed],
                review_refusals=sum(a["refusal_prompts"] for a in arms.values()),
                automatic_promotion=False)


def analyze():
    raw = run.replay()
    path = HERE / "reviews.jsonl"
    rows = []
    with visits.reviewer(CLIENTS) as rev:
        notes = rev.read_notes(path)
        if {rev.key(r) for r in raw} != set(notes):
            raise ValueError("Missing or stray judgments")
        for line, row in enumerate(raw, 2):
            key = rev.key(row)
            rows.append(score(rev.CASES[row["rider"]], row, line, key, notes[key]))
    groups = {pair: compare([r for r in rows if r["pair"] == pair]) for pair in REQUIRED}
    effects = {b + "-minus-" + a: contrast(groups, a, b) for a, b in combinations(run.rules(), 2)}
    arms = compare(rows)
    return dict(arms=arms, by_pair=groups, contrasts=effects, unique_reviews=len(notes),
                hashes={p.name: study.digest(p) for p in (run.PATH, path, HERE / "audit.json")},
                by_trial={str(t): compare([r for r in rows if r["trial"] == t]) for t in range(1, 6)},
                decision=gates(arms, effects["answer-first-minus-offer-only"])), rows


if __name__ == "__main__":
    summary, results = analyze()
    with (HERE / "scores.jsonl").open("x") as out:
        for result in results:
            print(json.dumps(result, ensure_ascii=False), file=out)
    with (HERE / "summary.json").open("x") as out:
        print(json.dumps(summary, indent=2), file=out)
