"""One fixed confirmation, a separate calibration and isolated development phases."""
from concurrent.futures import ProcessPoolExecutor
import json
import subprocess

from evals.evolution.search import visits
from evals.evolution.search.study import digest
from evals.generalization import paired, score, search
from evals.generalization.screen import MODEL
from evals.generalization.population import HERE, manifest, population, SPLITS
from evals.replication import transport
from evals.replication.study import publish
from evals.sensitivity import run

SEAL = HERE / "seal.json"
FROZEN = {"answer-first": "", "P05": run.rules()["P05"]}
PHASES = {"aa": ("development", 2), "confirmation": ("test", 5),
          "parent": ("development", 1), "generation": ("development", 1),
          "selection": ("validation", 5)}


def lock():
    files = manifest()
    for path in list(files):
        edit = (HERE / path).with_suffix(".edit")
        files[str(edit.relative_to(HERE))] = digest(edit)
    for revision in HERE.glob("*/*.revision"):
        files[str(revision.relative_to(HERE))] = digest(revision)
    for name in ("screen.py", "population.py", "evolve.py", "search.py", "quality.py", "plan.md", "paired.py", "score.py", "study.py",
                 "../replication/transport.py", "../replication/clauses.py", "../replication/rubric.md",
                 "../adaptive/model.py", "../adaptive/riders.py", "../sensitivity/analyze.py",
                 "../sensitivity/cases.py", "../sensitivity/audit.py", "../sensitivity/run.py"):
        files[name] = digest(HERE / name)
    for split in SPLITS:
        if any(MODEL.search(c.private) for c in population(split)):
            raise ValueError(f"Product clue in {split}")
    original = json.loads((HERE.parent / "motivations/visits.jsonl").read_text().splitlines()[0])["design"]
    test = visits.header(population("test"), FROZEN, 5, "locked")
    if any(v != original["prompts"][k] for k, v in test["prompts"].items()):
        raise ValueError("Seller drift")
    return dict(files=files, prompts=test["prompts"], candidate=run.PIN, workers=transport.WORKERS,
                deadline=transport.DEADLINE, phases={k: list(v) for k,v in PHASES.items()})


def design(phase):
    if lock() != json.loads(SEAL.read_text()):
        raise ValueError("Seal mismatch")
    split, repeats = PHASES[phase]
    clients = population(split)
    if phase == "aa":
        clients = [c for i,c in enumerate(clients) if i % 6 < 2]
        rules = {"answer-first": "", "sham": ""}
    elif phase == "confirmation":
        rules = FROZEN.copy()
    else:
        rules = search.rules_for(phase)
    return clients, rules, repeats


def schedule(clients, rules, repeats):
    for trial in range(1, repeats + 1):
        for i, c in enumerate(clients):
            arms = list(rules.items())
            offset = (trial + i - 1) % len(arms)
            yield c, trial, dict(arms[offset:] + arms[:offset])


def header(phase, design_args, head):
    clients, rules, repeats = design_args
    return dict(phase=phase, seal=digest(SEAL), design=visits.header(clients, rules, repeats, head),
                jobs=[[c.name, t, list(arms)] for c,t,arms in schedule(*design_args)])


def replay(phase):
    args = design(phase)
    raw = HERE / phase / "visits.jsonl"
    meta, *records = map(json.loads, raw.read_text().splitlines())
    if meta != header(phase, args, meta["design"]["git"]):
        raise ValueError("Incorrect comparison")
    return [paired.verify(job, r) for job, r in zip(schedule(*args), records, strict=True)]


def execute(phase, live=False):
    clients, rules, repeats = args = design(phase)
    root = HERE / phase
    path = root / "visits.jsonl"
    if live and not path.exists():
        root.mkdir(exist_ok=True)
        if any(root.iterdir()):
            raise ValueError("Missing original capture")
        head = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
        with path.open("x") as out, ProcessPoolExecutor(transport.WORKERS) as pool:
            print(json.dumps(header(phase, args, head)), file=out, flush=True)
            for i, record in enumerate(pool.map(paired.capture, schedule(*args)), 1):
                print(json.dumps(record, ensure_ascii=False), file=out, flush=True)
                print(phase, i, "pairs recorded", flush=True)
    pairs = replay(phase)
    summary, rows = score.evaluate(root, clients, rules, pairs, live)
    summary["hashes"] = {p.name: digest(p) for p in (path, root / "reviews.jsonl")}
    for name, body in (("scores.jsonl", "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows)),
                       ("summary.json", json.dumps(summary, indent=2) + "\n")):
        if live:
            publish(root / name, body)
        elif (root / name).read_text() != body:
            raise ValueError(f"Changed {phase} {name}")
    return summary


if __name__ == "__main__":
    for phase in ("aa", "confirmation"):
        execute(phase, live=True)
        print(phase, "replayed and scored", flush=True)
