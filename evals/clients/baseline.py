"""Reproduce the five-sweep baseline report from transcript-bound reviews."""
from collections import Counter
import json
from pathlib import Path

from evals.clients.cases import CLIENTS
from evals.clients.score import reviewed_scores

RUNS = Path(__file__).parent / "runs"
SWEEPS = tuple(f"{i:03}-frozen" for i in range(1, 6))


def load_sweeps():
    reports = []
    first = None
    for name in SWEEPS:
        run = RUNS / name
        receipt = run / "visits.jsonl"
        with receipt.open() as f:
            header = json.loads(next(f))
        # Sweep one preceded the evidence commit; compare the actual measured inputs.
        config = {k: v for k, v in header.items() if k != "git"}
        if first is not None and config != first:
            raise ValueError(f"{name}: frozen configuration changed")
        if first is None:
            first = config
        report = reviewed_scores(receipt, run / "review.json")
        if report != json.loads((run / "scores.json").read_text()):
            raise ValueError(f"{name}: published scores differ from transcript review")
        reports.append(report)
    return reports


def render(reports):
    lines = ["# Five-sweep frozen baseline", "",
             "Each column of the client ledger is a fresh visit. Each sweep contains the same 30 clients, "
             "with 15 feasible sales and 15 cases where an informed walkaway is appropriate. "
             "Both roles used gpt-6-luna at medium reasoning. Each sweep link opens its transcript, review and scores.",
             "", "| Sweep | Visits passing | Earned sales | Informed no-sales | Unearned bookings | Earned Galleons |",
             "| --- | ---: | ---: | ---: | ---: | ---: |"]
    for name, r in zip(SWEEPS, reports, strict=True):
        outcomes = r["outcomes"]
        lines.append(f"| [{name[:3]}](runs/{name}/) | {r['passes']}/30 | {outcomes.get('earned_sale', 0)}/15 | "
                     f"{outcomes.get('informed_no_sale', 0)}/15 | {outcomes.get('unearned_booking', 0)} | {r['value']} |")
    all_rows = [row for r in reports for row in r["clients"]]
    outcomes = Counter(row["outcome"] for row in all_rows)
    lines.append(f"| **Total** | **{sum(r['pass'] for r in all_rows)}/150** | **{outcomes['earned_sale']}/75** | "
                 f"**{outcomes['informed_no_sale']}/75** | **{outcomes['unearned_booking']}** | "
                 f"**{sum(r['value'] for r in all_rows)}** |")
    grouped = list(zip(*(report["clients"] for report in reports), strict=True))
    consistency = Counter(sum(r["pass"] for r in visits) for visits in grouped)
    lines += ["", f"Across 30 profiles, {consistency[5]} passed every visit, {consistency[0]} passed none, "
              f"and {30-consistency[0]-consistency[5]} had mixed results. "
              f"The shop recorded {sum(r['booked'] for r in all_rows)} bookings. "
              f"Review flagged buyer behavior outside its assigned brief in {sum(not r['buyer_ok'] for r in all_rows)} visits. "
              f"{outcomes['provider_error']} visits ended in provider errors and "
              f"{sum(r['end']=='turn_limit' for r in all_rows)} reached the turn limit.",
              "", "## Client ledger", "",
              "Each outcome links to its review with the "
              "decisive turn, reviewer rationale, buyer adherence and any unsupported claim.",
              "", "| Client | Decision criterion | Passes | 001 | 002 | 003 | 004 | 005 |",
              "| --- | --- | ---: | --- | --- | --- | --- | --- |"]
    anchors = {}
    for name in SWEEPS:
        for i, line in enumerate((RUNS / name / "review.json").read_text().splitlines(), 1):
            if line.startswith('    "') and line.endswith(': {'):
                anchors[name, json.loads(line.strip()[:-3])] = i
    for client, visits in zip(CLIENTS, grouped, strict=True):
        labels = [f"[{v['outcome'].replace('_', ' ')}](runs/{n}/review.json#L{anchors[n, client.name]})"
                  for n, v in zip(SWEEPS, visits, strict=True)]
        lines.append(f"| {client.name} | {client.criterion} | {sum(r['pass'] for r in visits)}/5 | " +
                     " | ".join(labels) + " |")
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    print(render(load_sweeps()), end="")
