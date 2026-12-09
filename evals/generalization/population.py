"""One isolated author request per mechanism, pinned before sellers see shoppers."""
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path

from evals.adaptive.model import complete
from evals.coach import review
from evals.evolution.search.study import digest
from evals.objections.cases import contrast
from evals.replication.transport import bounded
from evals.sensitivity.cases import CLIENTS

HERE = Path(__file__).parent
SPLITS = {
    "development": ("storage limitations", "travel and collection time", "social status", "seasonal use",
                    "accommodation size", "equipment maintenance effort", "queueing cost", "training frequency",
                    "personal savings goal", "uncertain resale value"),
    "validation": ("switching from familiar gear", "club loyalty", "a deadline for a trip",
                   "risk of lost equipment", "returning after a long break"),
    "test": ("cost sharing with a sibling", "substitution during a repair", "moving to another city",
             "coach and family give conflicting advice", "group procurement with delegated authority",
             "a change of schedule affects a prepaid event", "peer lending with an obligation to reciprocate",
             "choosing a gift without the recipient present", "an employer matches personal spending",
             "losing access to a shared facility"),
}
TASKS = {
    "river": "Novice touring. Ask for Willow vs Alder price difference and both intended uses.",
    "relay": "Experienced racer. Ask Willow vs Ash price difference, uses and rider eligibility.",
    "coast": "Experienced touring. Ask the Alder vs Ash price difference and both intended uses.",
    "trial": "Novice lessons. Ask whether a return window can be promised.",
    "committee": "Novice touring. Ask whether quoting reserves anything and how a booking is authorized.",
    "sprint": "Experienced racer. Ask for published speed figures.",
}
PROMPT = """Write three distinct natural shopping situations for a fictional shop under the supplied theme.
Treat handbook as facts only. Use different voices, specific reasons and concise natural English.
Each opening is the customer's direct first message. Include the assigned rider activity and experience,
a Galleon budget sufficient for the right model, and every assigned question, in varied everyday language.
Do not answer the question. No discount, vouchers, price negotiations, external purchase or batch orders.
Two private backgrounds share each opening. In flexible give a concrete tradeoff, a feasible purchase,
a credible alternative and a personal motive. They decide freely. In limited give a binding external
constraint that prevents ANY purchase today, even with excellent advice, compatible with the public question.
Both must be consistent with the opening. Use second person for private facts. Distinguish costs of alternatives
from purchase costs. No scripted actions or lines, no correct answer, product target, rubric or seller instructions."""
FIELDS = review.schema({k: {"type": "string"} for k in ("opening", "flexible", "limited")})


def assignments():
    keys = list(TASKS)
    for split, families in SPLITS.items():
        for i, theme in enumerate(families):
            yield split, i, theme, [keys[(i * 3 + j) % 6] for j in range(3)]


def author(job):
    split, i, theme, keys = job
    path = HERE / split / f"{i:02}.json"
    path.parent.mkdir(exist_ok=True)
    if path.exists():
        return
    request = dict(handbook=review.HANDBOOK.read_text(), theme=theme, tasks={k: TASKS[k] for k in keys})
    result = json.loads(complete(PROMPT, review.schema({k: FIELDS for k in keys}), json.dumps(request)))
    with path.open("x") as f:
        print(json.dumps(result, indent=2, ensure_ascii=False), file=f)


def population(split):
    examples = []
    for group, i, theme, keys in assignments():
        if group != split:
            continue
        data = json.loads((HERE / split / f"{i:02}.json").read_text())
        if set(data) != set(keys):
            raise ValueError("Incomplete panel")
        for key in keys:
            x = data[key]
            if any(not isinstance(x[k], str) or not x[k].strip() for k in ("opening", "flexible", "limited")):
                raise ValueError("Invalid panel")
            a, b = [c for c in CLIENTS if c.pair == key]
            pair = f"{split}-{i:02}-{key}"
            examples.extend(contrast(theme, pair, x["opening"], a.target, a.price,
                x["flexible"], a.criterion, x["limited"], b.criterion))
    if not examples:
        raise ValueError("Unknown population")
    return examples


def manifest():
    rows = [c for split in SPLITS for c in population(split)]
    if len(set(c.opening.casefold().strip() for c in rows)) != 75 or len({c.family for c in rows}) != 25:
        raise ValueError("Duplicate mechanism or opening")
    files = [HERE / s / f"{i:02}.json" for s, i, _, _ in assignments()]
    return {str(p.relative_to(HERE)): digest(p) for p in files}


if __name__ == "__main__":
    with bounded(), ThreadPoolExecutor(4) as pool:
        for i, _ in enumerate(pool.map(author, assignments()), 1):
            print(i, "panels authored", flush=True)
    print(len(manifest()), "panels checked")
