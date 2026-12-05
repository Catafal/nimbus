"""Reproduce the frozen development scorecard from the signed-off transcript reviews."""
import argparse
from collections import Counter
import json
from pathlib import Path

from evals.clients.rounds import metrics
from evals.negotiation.cases import COHORT
from evals.negotiation.run import ARMS, EFFORT, MODEL, MAX_MOVES, suite_version
from evals.negotiation.score import grade_round

HERE = Path(__file__).parent


def render(receipts=None):
    lock = json.loads((HERE / "freeze.json").read_text())
    if lock["inputs"] != suite_version():
        raise ValueError("Frozen benchmark inputs have changed")
    result = []
    lines = ["# Discount benchmark scorecard", "",
             "Each arm receives 20 feasible purchases and 20 intended no-sales per round. "
             "Earned value uses the authorized price that the buyer confirmed. An error contributes zero.",
             "", "| Round | Seller | G/visit | Conversion, all | Conversion, feasible | Informed exits / hard no | "
             "Unearned / booked | Earned G | Concessions on earned sales, G |",
             "| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |"]
    def add(label, rows):
        for arm in ARMS:
            arm_rows = [r for r in rows if r["arm"] == arm]
            cells = [label, arm, *metrics(arm_rows), str(sum(r["concession"] for r in arm_rows))]
            lines.append("| " + " | ".join(cells) + " |")

    reference = receipts is None
    if reference:
        receipts = [HERE / "runs" / repeat / "visits.jsonl" for repeat in lock["reference_rounds"]]
    for receipt in receipts:
        repeat = receipt.parent.name
        with receipt.open() as handle:
            header = json.loads(next(handle))
        if (header["model"], header["effort"], header["turn_limit"]) != (MODEL, EFFORT, MAX_MOVES):
            raise ValueError("Unexpected benchmark model or turn limit")
        if reference and (header["trial"], header["git"], header["production_sha256"]) != (
                int(repeat), lock["seller_commit"], lock["reference_production_sha256"]):
            raise ValueError("Seller or schedule mismatch in reference round")
        rows = grade_round(receipt)
        result.extend(rows)
        add(f"[{repeat}](runs/{repeat}/)", rows)
    add("**All**", result)
    lines += ["", "## Each client across the selected rounds", "",
              "| Client | Basic outcomes | Answer-first outcomes |", "| --- | --- | --- |"]
    for case in COHORT:
        groups = [Counter(r["outcome"] for r in result if r["id"] == case.name and r["arm"] == arm)
                  for arm in ARMS]
        cells = [", ".join(f"{n} × {k}" for k,n in sorted(group.items())) for group in groups]
        lines.append("| " + " | ".join([case.name, *cells]) + " |")
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--receipt", action="append", type=Path, help="Grade a new matched round")
    print(render(parser.parse_args().receipt), end="")
