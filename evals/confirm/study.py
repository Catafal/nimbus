"""One fixed paired confirmation. Publish the primary verdict only after complete replay."""
from collections import Counter
import json

from evals.claims import grade
from evals.confirm import panel
from evals.confirm.power import HERE, N, planning
from evals.evolution.search import visits
from evals.evolution.search.study import digest
from evals.generalization import score
from evals.repeat import study as prior
from evals.replication import clauses, transport
from evals.replication.study import publish
from evals.veto.grade import Authority

SEAL = HERE / "seal.json"
ROOT = HERE / "run"
BASE, FINAL = "answer-first", "G02"


def lock():
    if panel.freeze() != json.loads((HERE / "freeze.json").read_text()):
        raise ValueError("Frozen comparison changed")
    if planning() != json.loads((HERE / "planning.json").read_text()):
        raise ValueError("Planning inputs changed")
    paths = [HERE / p for p in ("study.py", "freeze.json", "planning.json", "../repeat/study.py")]
    paths.extend(sorted(panel.BANK.iterdir()))
    return {str(p.relative_to(HERE)): digest(p) for p in paths}


def design():
    if lock() != json.loads(SEAL.read_text()):
        raise ValueError("Confirmation seal mismatch")
    clients = panel.population()
    keys = Counter(c.pair.split("-")[-1] for c in clients)
    if (len(clients) != N*6 or set(keys) != set(panel.source.TASKS) or set(keys.values()) != {N}
            or len({c.name for c in clients}) != len(clients)
            or len({c.family for c in clients}) != N
            or sum(c.target == "leave" for c in clients) != N*3):
        raise ValueError("Unbalanced panel")
    _, pool, repeats = prior.design("development")
    rules = {a:pool[a] for a in (BASE, FINAL)}
    header = visits.header(clients, rules, repeats, "locked")
    frozen = panel.freeze()
    if (any(header[k] != frozen[k] for k in ("model","effort","prompts"))
            or header["production_sha256"] != frozen["production"] or repeats != 5):
        raise ValueError("Unexpected seller or settings")
    return clients, rules, repeats


def summarize(rows, rules, repeats):
    arms = prior.metrics(rows, rules)
    sweeps = {str(t): prior.metrics([r for r in rows if r["trial"] == t], rules)
              for t in range(1, repeats+1)}
    family = score.effect(rows, BASE, FINAL, "family")
    changes = list(family["effects"].values())
    if len(changes) != N or any(m["visits"] != N*6*repeats for m in arms.values()):
        raise ValueError("Incomplete outcome set")
    checks = score.gates(arms[BASE], arms[FINAL], family, False)
    return dict(arms=arms, sweeps=sweeps, family=family, checks=checks, passed=all(checks.values()),
                breadth=dict(wins=sum(x>0 for x in changes), ties=changes.count(0), losses=sum(x<0 for x in changes)),
                booked_g={a:sum(r["order_g"] for r in rows if r["arm"] == a) for a in rules})


def execute(live=False):
    clients, rules, repeats = args = design()
    pairs = prior.collect(ROOT, "V08-" + digest(SEAL), args, live)
    raw = [r for pair in pairs for r in pair]
    path = ROOT / "reviews.jsonl"
    rows = []
    with score.reviewing(clients) as rev:
        if live:
            with transport.bounded():
                visits._judge(path, raw, 3)
        notes = clauses.verified_notes(path, raw)
        authorities = {c: Authority(c.private, prohibited=c.target == "leave") for c in clients}
        for i, pair in enumerate(pairs, 2):
            for r in pair:
                c = rev.CASES[r["rider"]]
                row = grade.adjudicate(c, r, i, notes[rev.key(r)], authorities)
                row.pop("authority")
                row["order_g"] = r["turns"][-1]["order"][1] if row["booked"] else 0
                rows.append(row)
        result = summarize(rows, rules, repeats)
    result.update(unique_reviews=len(notes), seal=digest(SEAL),
                  hashes={p.name:digest(p) for p in (ROOT / "visits.jsonl", path)})
    for name, body in (("scores.jsonl", "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows)),
                       ("summary.json", json.dumps(result, indent=2) + "\n")):
        path = ROOT / name
        if live:
            publish(path, body)
        elif path.read_text() != body:
            raise ValueError(f"{name} drift")
    return result


if __name__ == "__main__":
    execute(live=True)
