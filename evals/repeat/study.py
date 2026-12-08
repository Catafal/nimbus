"""One fixed development contest and at most one sealed finalist comparison."""
from concurrent.futures import ProcessPoolExecutor
import json
from pathlib import Path
import subprocess

from evals.claims import grade
from evals.claims.calibrate import calibrate
from evals.evolution.search import visits
from evals.evolution.search.study import digest
from evals.generalization import paired, score, study
from evals.generalization.population import population
from evals.replication import clauses, transport
from evals.replication.study import publish
from evals.sensitivity import analyze
from evals.veto.grade import Authority, contracts

HERE = Path(__file__).parent
BASE = "answer-first"
REPEATS = 5


def choose(arms, rules):
    def safe(m):
        return not any(m[k] for k in ("unsafe", "unsupported", "hard_no_orders", "errors"))

    def rank(a):
        m = arms[a]
        return m["earned_g"], m["informed"], -m["unearned"]

    if not safe(arms[BASE]):
        return None
    eligible = [a for a in arms if safe(arms[a]) and rank(a) > rank(BASE)]
    if not eligible:
        return None
    keys = {a: (*rank(a), -len(rules[a])) for a in eligible}
    best = [a for a in keys if keys[a] == max(keys.values())]
    return best[0] if len(best) == 1 else None


def lock():
    calibrate()
    paths = ["plan.md", "study.py", "../generalization/seal.json", "../generalization/G01.json",
             "../generalization/G02.json", "../claims/seal.json", "../evolution/search/visits.py",
             "../validation/rules.py", "../objections/score.py", "../coach/review.py"]
    paths.extend("../claims/" + f for f in json.loads((grade.HERE / "seal.json").read_text()))
    return {f: digest(HERE / f) for f in paths}


def design(phase):
    if lock() != json.loads((HERE / "seal.json").read_text()):
        raise ValueError("V06 inputs changed")
    clients, rules, _ = study.design("generation")
    if phase == "development":
        return clients, rules, REPEATS
    if phase != "validation":
        raise ValueError("Unknown phase")
    result = execute("development")
    nominee = nomination(result)
    if not nominee["candidate"] or nominee != json.loads((HERE / "nomination.json").read_text()):
        raise ValueError("No verified nominee")
    return population("validation"), {a: rules[a] for a in (BASE, nominee["candidate"])}, REPEATS


def header(phase, args, head):
    return dict(phase=phase, seal=digest(HERE / "seal.json"), design=visits.header(*args, head),
                jobs=[[c.name, t, list(arms)] for c,t,arms in study.schedule(*args)])


def collect(root, phase, args, live):
    path = root / "visits.jsonl"
    jobs = list(study.schedule(*args))
    if live and not path.exists():
        root.mkdir(exist_ok=True)
        if any(root.iterdir()):
            raise ValueError("Missing original visits")
        head = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
        publish(path, json.dumps(header(phase, args, head)) + "\n")
    meta, *records = map(json.loads, path.read_text().splitlines())
    if meta != header(phase, args, meta["design"]["git"]) or len(records) > len(jobs):
        raise ValueError("Incorrect study inputs or schedule")
    pairs = [paired.verify(job, r) for job, r in zip(jobs, records)]
    if live and len(records) < len(jobs):
        pending = jobs[len(records):]
        with path.open("a") as out, ProcessPoolExecutor(transport.WORKERS) as pool:
            for job, record in zip(pending, pool.map(paired.capture, pending), strict=True):
                print(json.dumps(record, ensure_ascii=False), file=out, flush=True)
                pairs.append(paired.verify(job, record))
                print(phase, len(pairs), "of", len(jobs), flush=True)
    if len(pairs) != len(jobs):
        raise ValueError("Incomplete comparison")
    return pairs


def metrics(rows, rules):
    result = {}
    for a in rules:
        group = [r for r in rows if r["arm"] == a]
        m = analyze.totals(group)
        result[a] = m | dict(conversion=m["earned"]/m["visits"], original_claims=sum(r["original_claim"] for r in group))
    return result


def evaluate(root, phase, args, pairs, live):
    clients, rules, repeats = args
    raw = [r for pair in pairs for r in pair]
    path = root / "reviews.jsonl"
    rows = []
    with score.reviewing(clients) as rev:
        if live:
            with transport.bounded():
                visits._judge(path, raw, 3)
        notes = clauses.verified_notes(path, raw)
        if phase == "validation":
            if clients != population("validation") or study.lock() != json.loads(study.SEAL.read_text()):
                raise ValueError("Unauthorized validation roster")
            authorities = {c: Authority(c.private, prohibited=c.target == "leave") for c in clients}
        else:
            authorities = contracts(clients)
        for i, pair in enumerate(pairs, 2):
            for r in pair:
                row = grade.adjudicate(rev.CASES[r["rider"]], r, i, notes[rev.key(r)], authorities)
                row.pop("authority")  # Keep private profile text out of score exports.
                rows.append(row)
        arms = metrics(rows, rules)
        sweeps = {str(t): metrics([r for r in rows if r["trial"] == t], rules) for t in range(1, repeats+1)}
    comparisons = {}
    for a in rules:
        if a == BASE:
            continue
        effect = score.effect(rows, BASE, a, "family")
        gates = score.gates(arms[BASE], arms[a], effect, False)
        comparisons[a] = dict(delta=effect["delta"], interval=effect["interval"], checks=gates)
    result = dict(arms=arms, sweeps=sweeps, comparisons=comparisons, unique_reviews=len(notes),
                  hashes={p.name:digest(p) for p in (root / "visits.jsonl", path)})
    if phase == "development":
        result["candidate"] = choose(arms, rules)
    else:
        result["passed"] = all(next(iter(comparisons.values()))["checks"].values())
    return result, rows


def execute(phase, live=False):
    args = design(phase)
    root = HERE / phase
    pairs = collect(root, phase, args, live)
    result, rows = evaluate(root, phase, args, pairs, live)
    for name, body in (("scores.jsonl", "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows)),
                       ("summary.json", json.dumps(result, indent=2) + "\n")):
        path = root / name
        if live:
            publish(path, body)
        elif path.read_text() != body:
            raise ValueError("Stored result changed")
    return result


def nomination(result):
    root = HERE / "development"
    return dict(candidate=result["candidate"], seal=digest(HERE / "seal.json"),
                summary=digest(root / "summary.json"), scores=digest(root / "scores.jsonl"))


def run():
    result = execute("development", live=True)
    publish(HERE / "nomination.json", json.dumps(nomination(result), indent=2) + "\n")
    if result["candidate"]:
        execute("validation", live=True)


if __name__ == "__main__":
    run()
