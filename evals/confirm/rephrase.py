"""Diversify near-duplicate openings detected before exposure. Keep every edited original."""
from concurrent.futures import ThreadPoolExecutor
import json

from evals.confirm import panel
from evals.replication.study import publish

REWRITE = """Rephrase one public question in a distinct conversational voice. Preserve the same rider, experience,
use, product names, budget in digits and all questions, without answering any of them. Vary sentence order
and rhythm. No new facts, restrictions, pricing assumptions, extra questions or script instructions.
Only the public question is shown. Never reveal private information."""
SAMPLES = """34-trial 06-relay 20-river 34-river 26-river 32-relay 52-river 59-coast
59-river 02-river 47-sprint 40-coast 35-committee""".split()


def rewrite(label):
    index, task = label.split("-")
    path = panel.BANK / f"{index}.json"
    old = json.loads(path.read_text())["corrected"][task]["opening"]
    receipt = panel.BANK / f"{label}.revision"
    if not receipt.exists():
        shape = panel.source.review.schema({"text": {"type": "string"}})
        new = json.loads(panel.source.complete(REWRITE, shape, old))["text"]
        publish(receipt, json.dumps(dict(before=old, after=new), ensure_ascii=False) + "\n")
    return path, task, json.loads(receipt.read_text())


if __name__ == "__main__":
    with panel.source.bounded(), ThreadPoolExecutor(4) as pool:
        for path, task, change in pool.map(rewrite, SAMPLES):
            data = json.loads(path.read_text())
            if data["corrected"][task]["opening"] not in change.values():
                raise ValueError("Unexpected original opening")
            data["corrected"][task]["opening"] = change["after"]
            path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")
