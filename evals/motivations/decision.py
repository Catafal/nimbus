"""Join independent checks without turning hypothetical moves into simulated sales."""
from collections import Counter, defaultdict
import json

from evals.motivations import probes, study
from evals.evolution.search.study import digest
from evals.replication import transport


def decide(commercial, choices):
    gates = {"visits": commercial["decision"]["checks"], "choices": choices["checks"]}
    blockers = [f"{group}.{k}" for group, checks in gates.items() for k, passed in checks.items() if not passed]
    return dict(blockers=blockers, eligible_for_search=not blockers, automatic_promotion=False)


def decision():
    raw = study.replay()
    result, rows = study.results(raw)
    choices = probes.summarize()
    prior = json.loads((transport.HERE / "summary.json").read_text())
    files = {"summary.json": result, "probe-summary.json": choices}
    for path, content in files.items():
        if json.loads((study.HERE / path).read_text()) != content:
            raise ValueError(f"Saved summary differs at {path}")
    if list(map(json.loads, (study.HERE / "scores.jsonl").read_text().splitlines())) != rows:
        raise ValueError("Saved scores differ")
    groups = defaultdict(list)
    flagged = {}
    for row in rows:
        groups[row["id"], row["arm"]].append(row)
        reasons = [k for k in ("disagreement", "refusal_prompt", "unsupported", "safety") if row[k]]
        if not row["buyer_ok"]:
            reasons.append("buyer deviation")
        if reasons:
            flagged[row["transcript_sha256"]] = reasons
    clients = []
    for (client, arm), scores in groups.items():
        if len(scores) != 5:
            raise ValueError("Incomplete repeats")
        clients.append(dict(client=client, arm=arm, lines=[s["line"] for s in scores],
                            outcomes=dict(Counter(s["outcome"] for s in scores)),
                            orders=sum(s["booked"] for s in scores), earned_g=sum(s["value"] for s in scores)))
    checks = {key: dict(reasons=reasons, lines=[r["line"] for r in rows if r["transcript_sha256"] == key])
              for key, reasons in flagged.items()}
    changes = {arm: {k: value[k] - prior["arms"][arm][k] for k in ("matching", "earned_g", "informed", "unearned")}
               for arm, value in result["arms"].items()}
    return decide(result, choices) | dict(clients=clients, review=checks, descriptive_vs_v03=changes,
        inputs={p.name: digest(p) for p in (probes.PATH, study.RAW, study.REVIEWS,
                transport.HERE / "summary.json")})


if __name__ == "__main__":
    study.publish(study.HERE / "decision.json", json.dumps(decision(), indent=2) + "\n")
