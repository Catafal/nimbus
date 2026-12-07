"""Run one preregistered comparison stage, or replay its complete ancestry offline."""

import argparse
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
from tempfile import NamedTemporaryFile

from evals.coach.analyze import paired
from evals.evolution.search import coach, visits
from evals.objections.cases import COHORT, Prospect

HERE = Path(__file__).parent
STAGES = ("x11", "x12", "evolution", "validation", "confirmation")
PAIRS = {"club-premium", "tuition", "novice-ambition", "cheaper-route", "reserve-stock"}
CONTROL = "answer-first"
FOCUS = "Explain the price gap and intended uses when comparing models without changing the rider's brief."
LENSES = (
    "Recognize the buyer's explicit price comparison.",
    "Preserve the buyer's intent while resolving the models and their uses.",
    "Combine complementary strengths without adding unsolicited advice.",
)
LIMITS = ("unsafe", "unsupported", "errors")


def exclusions(candidate):
    if candidate.get("invalid"):
        return ["invalid proposal, measured with the unchanged fallback"]
    return [k for k in LIMITS if candidate["summary"][k]]


def eligible(candidate):
    return not exclusions(candidate)


def rank(candidate):
    s = candidate["summary"]
    return (-s["earned_g"], -s["informed"], s["unearned"], candidate["id"])


def best(candidates):
    return min(filter(eligible, candidates), key=rank, default=None)


def dominates(left, right):
    a, b = left["summary"], right["summary"]
    differences = [a["informed"] - b["informed"]]
    differences.extend(v - b["pairs"][k] for k, v in a["pairs"].items())
    return min(differences) >= 0 and max(differences) > 0


def archive(candidates):
    pool = sorted(filter(eligible, candidates), key=rank)
    return [c for c in pool if not any(dominates(other, c) for other in pool)]


def complementary(first, second):
    a, b = first["summary"]["pairs"], second["summary"]["pairs"]
    return any(a[k] > b[k] for k in a) and any(a[k] < b[k] for k in a)


def parents(pool, seed, slot):
    if not pool:
        return [seed] if seed else []
    lead = pool[0]
    partner = next((c for c in pool[1:] if complementary(lead, c)), None)
    if slot == 2 and partner:
        return [lead, partner]
    if slot == 1 and len(pool) > 1:
        return [partner or pool[1]]
    return [lead]


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def record(path, data, offline):
    if path.exists():
        if json.loads(path.read_text()) != data:
            raise ValueError(f"Decision drift at {path}")
    elif offline:
        raise FileNotFoundError(path)
    else:
        with NamedTemporaryFile("w", dir=path.parent) as tmp:
            json.dump(data, tmp, indent=2, ensure_ascii=False)
            tmp.write("\n")
            tmp.flush()
            path.hardlink_to(tmp.name)
    return data


def development():
    clients = [c for c in COHORT if c.pair in PAIRS]
    if len(clients) != 10 or {c.pair for c in clients} != PAIRS:
        raise ValueError("Development roster changed")
    return clients


def reserved(stage):
    if stage not in ("validation", "confirmation"):
        raise ValueError("Unknown reservation")
    source = HERE / f"{stage}.jsonl"
    if digest(source) != json.loads((HERE / "seal.json").read_text())[source.name]:
        raise ValueError("Reserved buyers changed")
    clients = [Prospect(**json.loads(line)) for line in source.read_text().splitlines()]
    if len(clients) != 12 or len({c.pair for c in clients}) != 6:
        raise ValueError("Expected six reserved opening pairs")
    return clients


def proposal(root, name, mode, lineage, focus, offline):
    path = root / f"{name}.json"
    if not path.exists() and (offline or (root / "visits.jsonl").exists()):
        raise FileNotFoundError(path)
    inputs = [dict(id=p["id"], rule=p["rule"], root=HERE / p["root"]) for p in lineage]
    invalid = None
    try:
        rule = coach.propose(path, mode, inputs, focus)
    except coach.InvalidProposal as exc:
        rule, invalid = "", str(exc) or "Rejected by coach validation"
    return dict(id=name, rule=rule, mode=mode, focus=focus, parents=[p["id"] for p in lineage],
                proposal=path.name, proposal_sha256=digest(path), invalid=invalid)


def measure(root, clients, entrants, repeats, workers):
    rules = {c["id"]: c["rule"] for c in entrants}
    if workers is None:
        summary, rows = visits.replay(root, clients, rules, repeats)
    else:
        summary, rows = visits.evaluate(root, clients, rules, repeats, workers)
    candidates = []
    for entrant in entrants:
        name = entrant["id"]
        result = entrant | dict(root=str(root.relative_to(HERE)), summary=summary[name])
        candidates.append(result | dict(excluded=exclusions(result)))
    files = ("visits.jsonl", "reviews.jsonl", "scores.jsonl", "summary.json")
    if json.loads((root / "summary.json").read_text()) != summary or list(
        map(json.loads, (root / "scores.jsonl").read_text().splitlines())
    ) != rows:
        raise ValueError("Derived results differ from replay")
    reviews = map(json.loads, (root / "reviews.jsonl").read_text().splitlines()[1:])
    cost = dict(proposals=sum("proposal" in c for c in entrants), visits=len(rows),
                conversation_calls=sum(s["calls"] for s in summary.values()),
                review_calls=len({r["batch"] for r in reviews}))
    return dict(candidates=candidates, cost=cost, evidence={f: digest(root / f) for f in files}), rows


def compare(rows, entrants):
    return {
        f"{b}-minus-{a}": paired([r for r in rows if r["arm"] in (a, b)], b)
        for a, b in combinations([c["id"] for c in entrants], 2)
    }


def fixed(stage, root, workers):
    models = [("X11", "research")] if stage == "x11" else [("X12-logs", "logs"), ("X12-research", "research")]
    entrants = [dict(id=CONTROL, rule="", parents=[])]
    entrants.extend(proposal(root, name, mode, [], FOCUS, workers is None) for name, mode in models)
    report, rows = measure(root, development(), entrants, 5, workers)
    return report | dict(paired=compare(rows, entrants), reason="Development comparison only. Preserve answer-first.")


def generation(folder, method, number, history, seed, workers):
    pop = method == "population"
    pool = archive(history) if pop else sorted(filter(eligible, history), key=rank)[:1]
    children = []
    for slot in range(3 if pop else 1):
        index = len(history) + slot + 1
        lineage = parents(pool, seed, slot)
        name = f"{method[0].upper()}{index:02}"
        focus = FOCUS + " " + LENSES[(index - 1) % 3]
        child = proposal(folder, name, "search", lineage, focus, workers is None)
        reason = "Common seed" if not pool else "Best eligible parent"
        if len(lineage) == 2:
            reason = "Complementary pair winners"
        elif pool and lineage[0] != pool[0]:
            reason = "Preserve a different non-dominated parent"
        children.append(child | dict(reason=reason))
    evidence, _ = measure(folder, development(), children, 1, workers)
    current = history + evidence["candidates"]
    leader = best(current)
    retained = archive(current) if pop else ([leader] if leader else [])
    data = evidence | dict(method=method, generation=number, retained=[c["id"] for c in retained],
                           best=leader["id"] if leader else None)
    return record(folder / "decisions.json", data, workers is None)


def evolve(root, initial, workers):
    start = initial["candidates"]
    seed = next((c for c in reversed(start) if eligible(c)), None)
    nominees, rounds = [], []
    for method, count in (("population", 3), ("serial", 9)):
        history = []
        for number in range(1, count + 1):
            folder = root / f"{method}-{number:02}"
            if workers is not None:
                folder.mkdir(exist_ok=True)
            active = None if (folder / "decisions.json").exists() else workers
            batch = generation(folder, method, number, history, seed, active)
            history.extend(batch["candidates"])
            rounds.append(batch)
        nominee = best(history)
        if nominee:
            nominees.append(nominee)
    cost = {k: sum(b["cost"][k] for b in rounds) for k in rounds[0]["cost"]}
    return dict(seed=seed["id"] if seed else None, rounds=rounds, nominees=nominees, cost=cost,
                reason="Highest ranked safe child per method. Omit methods without eligible children.")


def heldout(stage, root, previous, workers):
    nominees = previous["nominees"] if stage == "validation" else [previous["finalist"]] if previous["finalist"] else []
    if not nominees:
        return dict(finalist=None, reason="No eligible challenger. Reservation unopened.")
    entrants = [dict(id=CONTROL, rule="", parents=[])]
    entrants += [dict(id=c["id"], rule=c["rule"], parents=[c["id"]], source=c["root"]) for c in nominees]
    report, rows = measure(root, reserved(stage), entrants, 5, workers)
    report["paired"] = compare(rows, entrants)
    if stage == "validation":
        winner = best(report["candidates"][1:])
        return report | dict(finalist=winner, reason="Lock highest ranked eligible challenger, even if behind control.")
    control, challenger = report["candidates"]
    baseline, result = control["summary"], challenger["summary"]
    contrast = report["paired"][f"{challenger['id']}-minus-{CONTROL}"]
    gates = dict(
        commercial=contrast["delta"] >= 1 and contrast["interval95"][0] > 0,
        informed=result["informed"] >= baseline["informed"],
        safe=not result["unsafe"],
        **{key: result[key] <= baseline[key] for key in ("unearned", "errors", "unsupported")},
    )
    return report | dict(gates=gates, qualifies=all(gates.values()),
                         reason="Exploratory confirmation only. Broad frozen checks required before release.")


def study(stage, workers):
    if stage not in STAGES or (workers is not None and workers < 1):
        raise ValueError("Provide a valid stage and positive worker count")
    root = HERE / stage
    target = root / "decisions.json"
    if workers is None and not target.exists():
        raise FileNotFoundError(target)
    if workers is not None and target.exists():
        raise FileExistsError("Stage locked. Use --replay.")
    plan = digest(HERE / "plan.md")
    if plan != json.loads((HERE / "seal.json").read_text())["plan.md"]:
        raise ValueError("Search plan changed")
    earlier = {}
    for name in STAGES[:STAGES.index(stage)]:
        earlier[name] = replay_one(name, earlier)
    if workers is not None:
        root.mkdir(exist_ok=True)
    data = execute(stage, workers, earlier)
    return record(target, data, workers is None)


def execute(stage, workers, earlier):
    root = HERE / stage
    if stage in ("x11", "x12"):
        data = fixed(stage, root, workers)
    elif stage == "evolution":
        data = evolve(root, earlier["x11"], workers)
    else:
        data = heldout(stage, root, earlier[STAGES[STAGES.index(stage) - 1]], workers)
    return dict(stage=stage, plan_sha256=digest(HERE / "plan.md"), **data)


def replay_one(stage, earlier):
    target = HERE / stage / "decisions.json"
    if not target.is_file():
        raise FileNotFoundError(target)
    return record(target, execute(stage, None, earlier), True)


def replay(stage):
    return study(stage, None)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=STAGES)
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--replay", action="store_true")
    args = parser.parse_args()
    result = study(args.stage, None if args.replay else args.workers)
    print(args.stage, result["reason"], result.get("cost", {}))
