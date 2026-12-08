"""Remove residual private answer keys before locking, preserving every revision."""
from concurrent.futures import ThreadPoolExecutor
import json
import re

from evals.generalization.population import HERE, assignments, bounded, complete, review

MODEL = re.compile(r"\b(willow|alder|ash|guild8|comet|rambler|wisp)\b", re.I)
PROMPT = """Rewrite this private buyer background to remove all store-specific information.
Preserve personal reasons, budget, authority restrictions, costs of outside options and genuine uncertainty.
The shopper knows NO broom names, prices, shop policies, suitability or qualifications. Never name a model,
repeat a quoted product price, describe an answer, or instruct a purchase. Keep the text natural and concise."""


def screen(job):
    split, i, _, _ = job
    path = HERE / split / f"{i:02}.json"
    panel = json.loads(path.read_text())
    for key, case in panel.items():
        for field in ("flexible", "limited"):
            if not MODEL.search(case[field]):
                continue
            receipt = path.with_suffix(f".{key}.{field}.revision")
            if not receipt.exists():
                result = json.loads(complete(PROMPT, review.schema({"text": {"type": "string"}}), case[field]))
                with receipt.open("x") as f:
                    print(json.dumps(dict(before=case[field], after=result["text"])), file=f)
            edit = json.loads(receipt.read_text())
            if edit["before"] != case[field] or MODEL.search(edit["after"]) or not edit["after"].strip():
                raise ValueError("Check editorial correction")
            case[field] = edit["after"]
    path.write_text(json.dumps(panel, indent=2, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    with bounded(), ThreadPoolExecutor(3) as pool:
        list(pool.map(screen, assignments()))
