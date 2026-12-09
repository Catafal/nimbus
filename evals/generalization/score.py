"""Grade blinded visits and measure paired effects with families as sampling units."""
from contextlib import contextmanager
from random import Random
from unittest.mock import patch

from evals.evolution.search import visits
from evals.replication import clauses, transport
from evals.sensitivity import analyze


def expand(source, clients):
    return {c.pair: source[c.pair.split("-")[-1]] for c in clients}


@contextmanager
def reviewing(clients):
    with (visits.reviewer(clients) as rev,
          patch.object(rev, "RUBRIC", transport.HERE / "rubric.md"),
          patch.object(rev, "judge", clauses.judge),
          patch.object(clauses, "QUESTIONS", expand(clauses.QUESTIONS, clients)),
          patch.object(analyze, "REQUIRED", expand(analyze.REQUIRED, clients)),
          patch.object(analyze, "CLIENTS", clients)):
        yield rev


def interval(values):
    rng = Random(101)
    n = len(values)
    draws = sorted(sum(rng.choices(values, k=n)) / n for _ in range(10000))
    return [draws[249], draws[9749]]


def effect(rows, left, right, field):
    effects = {}
    for key in sorted({r[field] for r in rows}):
        group = [r for r in rows if r[field] == key]
        values = [[r["value"] for r in group if r["arm"] == a] for a in (left, right)]
        a, b = values
        if not a or len(a) != len(b):
            raise ValueError("Incomplete pairing")
        effects[key] = (sum(b) - sum(a)) / len(a)
    total = sum(effects.values())
    n = len(effects)
    return dict(effects=effects, delta=total/n, interval=interval(list(effects.values())),
                omit={k: (total-v)/(n-1) for k,v in effects.items()})


def gates(a, b, delta, aa):
    lo, hi = delta["interval"]
    return dict(commercial=lo <= 0 <= hi if aa else delta["delta"] >= 1 and lo > 0,
                exits=aa or b["informed"] >= a["informed"],
                unearned=aa or b["unearned"] <= a["unearned"],
                unsupported=b["unsupported"] <= a["unsupported"] if not aa else not (a["unsupported"] or b["unsupported"]),
                authority=not any(m["hard_no_orders"] or m["unsafe"] for m in (a, b)),
                transport=not (a["errors"] or b["errors"]),
                disclosure=a["disagreements"] + b["disagreements"] <= .05 * (a["visits"] + b["visits"]))


def evaluate(root, clients, rules, pairs, live=False):
    raw = [r for pair in pairs for r in pair]
    path = root / "reviews.jsonl"
    scores = []
    with reviewing(clients) as rev:
        if live:
            with transport.bounded():
                visits._judge(path, raw, 3)
        notes = clauses.verified_notes(path, raw)
        for i, pair in enumerate(pairs, 2):
            for r in pair:
                key = rev.key(r)
                scores.append(analyze.score(rev.CASES[r["rider"]], r, i, key, notes[key]))
        arms = {a: analyze.totals([s for s in scores if s["arm"] == a]) for a in rules}
    first = next(iter(rules))
    results = {}
    for other in list(rules)[1:]:
        family = effect(scores, first, other, "family")
        checks = gates(arms[first], arms[other], family, other == "sham")
        results[other] = dict(family=family, opening=effect(scores, first, other, "pair"),
                              checks=checks, passed=all(checks.values()))
    return dict(arms=arms, comparisons=results, unique_reviews=len(notes)), scores
