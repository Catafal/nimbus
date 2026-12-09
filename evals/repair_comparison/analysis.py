"""Publish paired effects, historical context and a buyer-level index of the receipts."""
import argparse
from collections import Counter
import json
from hashlib import sha256

from evals.generalization.score import effect, gates, interval
from evals.repair_comparison.study import HERE, RUN
from evals.replication.study import publish


ARMS = ("answer-first", "G02")


def records(path):
    return [json.loads(line) for line in path.read_text().splitlines()]


def keys(rows):
    return Counter((r["arm"], r["id"], r["trial"]) for r in rows)


def measures(rows):
    feasible = [r for r in rows if r["initial_target"] != "leave"]
    earned = sum(r["outcome"] == "earned_sale" for r in feasible)
    return dict(visits=len(rows), authorized=len(feasible), earned=earned,
                earned_g=sum(r["value"] for r in rows), booked=sum(r["booked"] for r in rows),
                authorized_conversion=earned / len(feasible) if feasible else None)


def outputs(rows, history, arms):
    if keys(rows) != keys(history) or len(keys(rows)) != 600 or set(keys(rows).values()) != {1}:
        raise ValueError("Unmatched seller, buyer or sweep")
    paired = effect(rows, *ARMS, "family")
    checks = gates(arms[ARMS[0]], arms[ARMS[1]], paired, False)
    families = sorted({r["family"] for r in rows})
    changes, sweeps = {}, {}
    for arm in ARMS:
        now = [r for r in rows if r["arm"] == arm]
        old = [r for r in history if r["arm"] == arm]
        current, previous = measures(now), measures(old)
        family_effects = []
        for f in families:
            after = measures([r for r in now if r["family"] == f])
            before = measures([r for r in old if r["family"] == f])
            family_effects.append(after["authorized_conversion"] - before["authorized_conversion"])
        delta = (current["earned"] - previous["earned"]) / current["authorized"]
        changes[arm] = dict(previous=previous, current=current, conversion_delta=delta,
                            conversion_interval=interval(family_effects))
        checks["authorized_conversion_" + arm] = delta >= -.05
        sweeps[arm] = [measures([r for r in now if r["trial"] == t]) for t in range(1, 6)]
    checks["no_repeated_invitation"] = all(arms[a]["repeated_prompt_turns"] == 0 for a in ARMS)
    checks["goal_revisions"] = all(arms[a]["goal_revisions"] > 0
                                  and arms[a]["goal_revisions"] == arms[a]["goal_revisions_correct"]
                                  and not any(r.get("intent") == "review" for r in rows if r["arm"] == a)
                                  for a in ARMS)
    buyer_index = []
    for name in sorted({r["id"] for r in rows}):
        for arm in ARMS:
            group = sorted((r for r in rows if r["arm"] == arm and r["id"] == name), key=lambda r: r["trial"])
            buyer_index.append(dict(buyer=name, arm=arm, family=group[0]["family"], **measures(group),
                                    outcomes=dict(Counter(r["outcome"] for r in group)),
                                    visit_lines=[r["line"] for r in group]))
    return dict(comparison=paired, sweeps=sweeps, historical=changes, checks=checks), buyer_index


def run(write=False):
    with (RUN / "visits.jsonl").open() as receipts:
        header = json.loads(next(receipts))
    registered = json.loads((HERE / "registration.json").read_text())
    for stage in registered.values():
        if sha256((HERE / stage["file"]).read_bytes()).hexdigest() != stage["sha256"]:
            raise ValueError("Registered protocol digest mismatch")
    collection = registered["collection"]
    if header != dict(registration=collection["commit"], seal=collection["sha256"]):
        raise ValueError("Visit header does not refer to the committed collection seal")
    rows = records(RUN / "scores.jsonl")
    archive = HERE.parent / "intent/development/scores.jsonl"
    history = [r for r in records(archive) if r["arm"] in ARMS]
    summary = json.loads((RUN / "summary.json").read_text())
    results, buyers = outputs(rows, history, summary["arms"])
    controls = summary["signal_controls"]
    results["checks"]["buyer_language_controls"] = bool(controls) and all(controls.values())
    files = {"comparison.json": json.dumps(results, indent=2) + "\n",
             "buyers.jsonl": "".join(json.dumps(b) + "\n" for b in buyers)}
    for filename, body in files.items():
        if write:
            publish(RUN / filename, body)
        elif (RUN / filename).read_text() != body:
            raise ValueError(f"{filename} differs from scored receipts")
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--publish", action="store_true")
    print(json.dumps(run(parser.parse_args().publish)["checks"], indent=2))
