"""Generate and independently edit each context without seller or result access."""
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from itertools import combinations
import json
from random import Random

from evals.confirm.power import HERE, N
from evals.evolution.search.study import digest
from evals.generalization import population as source
from evals.generalization.quality import CHECK
from evals.generalization.screen import MODEL
from evals.intent import study as finalist
from evals.replication.study import publish

EXTRA = """ Keep one fixed intended use per shopper throughout. No second use, gift or change of rider.
Outside alternatives must be outside Nimbus. Include the theme in each private decision.
Do not leak any answers, model names or prices into private fields. Vary external blockers by shopper.
Write the public budget using digits. Keep openings natural. No price direction assumptions.
Keep private fields concise, at most 60 words each. A purchase here is a simulated booking.
The blocked buyer must be unable to place even this booking today. No procedural instructions."""
BANK = HERE / "panels"


def jobs():
    contexts = (HERE / "contexts.txt").read_text().splitlines()
    past = {x.casefold() for themes in source.SPLITS.values() for x in themes}
    if len(contexts) != N or len(set(contexts)) != N or any(not c.strip() or c.casefold() in past for c in contexts):
        raise ValueError("Invalid contexts")
    tasks = list(source.TASKS)
    choices = [c for c in combinations(tasks, 3) if 0 < len(set(c) & set(tasks[:3])) < 3]
    rng = Random(808)
    rng.shuffle(contexts)
    for i in range(0, N, 2):
        group = rng.choice(choices)
        yield i, contexts[i], group
        yield i+1, contexts[i+1], tuple(k for k in tasks if k not in group)


def freeze():
    root = finalist.HERE
    selection = json.loads((root / "nomination.json").read_text())
    if selection["candidate"] != "G02" or selection["summary"] != digest(root / "development/summary.json"):
        raise ValueError("Nominee mismatch")
    with (root / "validation/visits.jsonl").open() as f:
        header = json.loads(next(f))["design"]
    _, pool, _ = finalist.prior.design("development")
    rules = {k:pool[k] for k in ("answer-first", "G02")}
    current = finalist.prior.visits.prompts(rules)
    if {a: sha256(p.encode()).hexdigest() for a,p in current.items()} != header["prompts"]:
        raise ValueError("Prompt drift")
    files = ("contexts.txt","panel.py","power.py","plan.md","../generalization/quality.py",
             "../generalization/screen.py","../generalization/population.py","../generalization/G02.json",
             "../intent/nomination.json","../repeat/seal.json","../../docs/ontology.md")
    return dict(prompts=header["prompts"], production=header["production_sha256"],
                model=header["model"], effort=header["effort"], files={p:digest(HERE / p) for p in files})


def write(job):
    i, theme, keys = job
    path = BANK / f"{i:02}.json"
    if path.exists():
        return
    brief = dict(handbook=source.review.HANDBOOK.read_text(), theme=theme, tasks={k:source.TASKS[k] for k in keys})
    fields = source.review.schema({k:source.FIELDS for k in keys})
    draft = path.with_suffix(".draft")
    if not draft.exists():
        publish(draft, source.complete(source.PROMPT + EXTRA, fields, json.dumps(brief)) + "\n")
    request = brief | dict(scenarios=json.loads(draft.read_text()))
    shape = source.review.schema(dict(corrected=fields, reason={"type":"string"}))
    result = json.loads(source.complete(CHECK + EXTRA, shape, json.dumps(request)))
    publish(path, json.dumps(result, indent=2, ensure_ascii=False) + "\n")


def population():
    clients = []
    used = {c.opening.casefold().strip() for split in source.SPLITS for c in source.population(split)}
    for i, theme, keys in jobs():
        data = json.loads((BANK / f"{i:02}.json").read_text())["corrected"]
        if set(data) != set(keys):
            raise ValueError("Changed tasks")
        for key in keys:
            x = data[key]
            opening = x["opening"].strip().casefold()
            if (not all(v.strip() for v in x.values()) or opening in used
                    or any(MODEL.search(x[k]) for k in ("flexible", "limited"))):
                raise ValueError(f"Check context {i} {key}")
            used.add(opening)
            a,b = [c for c in source.CLIENTS if c.pair == key]
            clients.extend(source.contrast(theme, f"confirm-{i:02}-{key}", x["opening"], a.target, a.price,
                       x["flexible"], a.criterion, x["limited"], b.criterion))
    return clients


if __name__ == "__main__":
    if freeze() != json.loads((HERE / "freeze.json").read_text()):
        raise ValueError("Pre-authoring freeze mismatch")
    BANK.mkdir(exist_ok=True)
    with source.bounded(), ThreadPoolExecutor(5) as pool:
        for index, _ in enumerate(pool.map(write, jobs()), 1):
            print(index, "contexts edited", flush=True)
