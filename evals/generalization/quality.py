"""Editorial review in an isolated call before any seller sees a case."""
from concurrent.futures import ThreadPoolExecutor
import json

from evals.generalization.population import HERE, TASKS, FIELDS, assignments, complete, review, bounded

CHECK = """Check these three fictional buyer pairs against the assigned tasks and shop handbook.
Return a corrected copy. Keep every sound field verbatim. Give a brief reason for any edits or say unchanged.
Confirm the opening naturally asks ALL assigned questions, identifies the actual rider's use and experience,
and states a budget covering the suitable model. It must not state the answers or make a commitment.
In BOTH private fields remove ALL shop model names (Willow, Alder, Ash, etc.), shop prices, quoted facts,
exact product fit, eligibility answers and handbook answers. Customers must learn these through conversation.
Keep personal budgets, needs, external costs, tradeoffs and authority constraints. Never assume a price gap direction.
Do not invent properties of products. Include the theme in the stakes.
Keep flexible purchases optional and affordable. The limited customer must have a firm independent limit
preventing any purchase today, compatible with the same opening, including a feasible reason to ask.
Never prescribe what to say or how to respond. Keep alternative costs separate from ownership.
No instructions to the seller or grading language. Public and private facts must be consistent.
No changes to the task, theme or intended use. No bargaining or vouchers."""


def check(job):
    split, i, theme, keys = job
    path = HERE / split / f"{i:02}.json"
    audit = path.with_suffix(".edit")
    if audit.exists():
        return
    original = json.loads(path.read_text())
    payload = dict(handbook=review.HANDBOOK.read_text(), theme=theme, tasks={k: TASKS[k] for k in keys},
                   scenarios=original)
    shape = review.schema(dict(corrected=review.schema({k: FIELDS for k in keys}), reason={"type": "string"}))
    result = json.loads(complete(CHECK, shape, json.dumps(payload)))
    with audit.open("x") as f:
        print(json.dumps(dict(original=original, reason=result["reason"]), ensure_ascii=False), file=f)
    path.write_text(json.dumps(result["corrected"], indent=2, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    with bounded(), ThreadPoolExecutor(4) as pool:
        for i, _ in enumerate(pool.map(check, assignments()), 1):
            print(i, "panels reviewed", flush=True)
