"""Reproduce the static grade first, then change only supported active purchase goals."""
import json
import subprocess

from evals.evolution.search.study import digest
from evals.generalization import score
from evals.generalization.population import population
from evals.intent import intent
from evals.intent.calibrate import calibrate
from evals.intent.intent import HERE
from evals.repeat import study as prior
from evals.replication import clauses
from evals.replication.study import publish
from evals.veto.grade import contracts

SEAL = HERE / "seal.json"


def lock():
    calibrate()
    files = ("intent.py", "study.py", "plan.md", "calibrate.py", "controls.jsonl", "calibration.jsonl",
             "../repeat/seal.json", "../repeat/study.py", "../repeat/development/summary.json")
    return {f: digest(HERE / f) for f in files}


def design(phase):
    if lock() != json.loads(SEAL.read_text()):
        raise ValueError("Intent protocol drift")
    args = prior.design("development")
    if phase in ("development", "audit"):
        return args
    if phase != "validation":
        raise ValueError("Unknown phase")
    result = execute("development")
    key = result["candidate"]
    if not key or nomination(result) != json.loads((HERE / "nomination.json").read_text()):
        raise ValueError("Validation requires an eligible locked nominee")
    return population("validation"), {a: args[1][a] for a in (prior.BASE, key)}, args[2]


def revised(root, args, pairs, original, baseline, live):
    clients, rules, repeats = args
    raw = [r for pair in pairs for r in pair]
    path = (HERE / "audit" if root.parent == prior.HERE else root) / "intent.jsonl"
    authorities = contracts(clients)
    rows = []
    with score.reviewing(clients) as rev:
        notes = clauses.verified_notes(root / "reviews.jsonl", raw)
        histories = [intent.messages(rev.CASES[r["rider"]], r) for r in raw]
        decisions = intent.judgments(path, histories, live)
        for r, old in zip(raw, baseline, strict=True):
            client = rev.CASES[r["rider"]]
            row = intent.adjust(client, r, old, notes[rev.key(r)], authorities, decisions)
            if (row["transcript_sha256"] != old["transcript_sha256"] or row["met"] != old["met"]
                    or row["error"] != old["error"] or row["claim"] != old["claim"]):
                raise ValueError("Non-intent evidence changed")
            rows.append(row)
        arms = prior.metrics(rows, rules)
        sweeps = {str(t): prior.metrics([r for r in rows if r["trial"] == t], rules)
                  for t in range(1, repeats+1)}
    comparisons = {}
    for a in list(rules)[1:]:
        effect = score.effect(rows, prior.BASE, a, "family")
        checks = score.gates(arms[prior.BASE], arms[a], effect, False)
        comparisons[a] = dict(delta=effect["delta"], interval=effect["interval"], checks=checks)
    return dict(arms=arms, sweeps=sweeps, comparisons=comparisons, candidate=prior.choose(arms, rules),
                unique_reviews=original["unique_reviews"], static_arms=original["arms"],
                hashes=original["hashes"] | {"intent.jsonl": digest(path)}), rows


def execute(phase, live=False):
    args = design(phase)
    root = HERE / phase
    audit = phase == "audit"
    source = prior.HERE / "development" if audit else root
    if live:
        root.mkdir(exist_ok=True)
    if audit:
        prior.execute("development")
    pairs = prior.collect(source, "development" if audit else phase, args, live and not audit)
    if not audit:
        registration = json.loads((HERE / "registration.json").read_text())
        with (source / "visits.jsonl").open() as receipts:
            head = json.loads(next(receipts))["design"]["git"]
        if registration != dict(head=head, seal=digest(SEAL)):
            raise ValueError("Receipts do not belong to this registration")
    original, rows = prior.evaluate(source, "development" if audit else phase, args, pairs, live and not audit)
    if phase == "validation":
        result = original
    else:
        result, rows = revised(source, args, pairs, original, rows, live)
    result["protocol_sha256"] = digest(SEAL)
    if audit:
        result.pop("candidate")
        rows = [r for r in rows if r["history_sha256"]]
    for name, body in (("scores.jsonl", "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows)),
                       ("summary.json", json.dumps(result, indent=2) + "\n")):
        path = root / name
        if live:
            publish(path, body)
        elif path.read_text() != body:
            raise ValueError(f"{phase} {name} drift")
    return result


def nomination(result):
    root = HERE / "development"
    return dict(candidate=result["candidate"], seal=digest(SEAL), summary=digest(root / "summary.json"),
                scores=digest(root / "scores.jsonl"))


def run():
    if not (HERE / "registration.json").exists():
        head = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
        publish(HERE / "registration.json", json.dumps(dict(head=head, seal=digest(SEAL))) + "\n")
    execute("audit", True)
    result = execute("development", True)
    publish(HERE / "nomination.json", json.dumps(nomination(result), indent=2) + "\n")
    if result["candidate"]:
        execute("validation", True)


if __name__ == "__main__":
    run()
