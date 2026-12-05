"""Reproduce the commercial scorecard from each round's reviewed visits."""
import json
from pathlib import Path

from evals.clients.score import reviewed_scores

RUNS = Path(__file__).parent / "runs"


def ratio(numerator, denominator):
    if denominator == 0:
        return f"{numerator}/0 (n/a)"
    return f"{numerator}/{denominator} ({numerator / denominator:.1%})"


def metrics(rows):
    visits = len(rows)
    feasible = sum(r["target"] != "leave" for r in rows)
    earned = sum(r["outcome"] == "earned_sale" for r in rows)
    informed = sum(r["outcome"] == "informed_no_sale" for r in rows)
    booked = sum(r["booked"] for r in rows)
    unearned = booked - earned
    value = sum(r["value"] for r in rows)
    return [
        f"{value / visits:.2f}" if visits else "n/a",
        ratio(earned, visits),
        ratio(earned, feasible),
        ratio(informed, visits - feasible),
        ratio(unearned, booked),
        str(value),
    ]


def render():
    lines = ["# Commercial scorecard by round", "",
             "The North Star is earned Galleons divided by all scheduled visits. Errors, walkaways and "
             "unearned orders contribute zero value. Each link opens the round’s transcript, review and verdicts.",
             "", "| Round | Earned G / visit | Earned conversion, all | Earned conversion, feasible | "
             "Informed walkaways / intended no-sales | Unearned / recorded bookings | Earned G |",
             "| --- | ---: | ---: | ---: | ---: | ---: | ---: |"]
    for directory in sorted(RUNS.iterdir()):
        if not directory.is_dir():
            continue
        row = f"[{directory.name}](runs/{directory.name}/)"
        if not (directory / "scores.json").is_file():
            lines.append(f"| {row} | Pending review | | | | | |")
            continue
        validated = reviewed_scores(directory / "visits.jsonl", directory / "review.json")
        if validated != json.loads((directory / "scores.json").read_text()):
            raise ValueError(f"{directory.name}: published grades disagree with the review")
        lines.append("| " + " | ".join([row, *metrics(validated["clients"])]) + " |")
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    print(render(), end="")
