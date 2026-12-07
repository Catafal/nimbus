"""Independently reconstruct the holdout report's grading and booking comparisons."""

from collections import Counter
import json
from evals.coach.analyze import paired
from evals.validation.history import HERE


def sensitivity():
    rows = list(map(json.loads, (HERE / "holdout/scores.jsonl").read_text().splitlines()))
    contrasts = {}
    for stage in ("original_value", "machine_value", "value"):
        result = paired([r | {"value": r[stage]} for r in rows], "X09")
        contrasts[stage] = {k: result[k] for k in ("delta", "interval95")}
    counts = Counter()
    gains = Counter()
    for a, b in zip(rows[::2], rows[1::2], strict=True):
        if (a["arm"], b["arm"]) != ("answer-first", "X09") or (a["trial"], a["id"]) != (b["trial"], b["id"]):
            raise ValueError("Broken pairing")
        name = {
            (False, False): "neither",
            (True, True): "both",
            (False, True): "candidate",
            (True, False): "control",
        }[a["booked"], b["booked"]]
        counts[name] += 1
        gains[name] += b["value"] - a["value"]
    return dict(
        contrasts=contrasts,
        bookings=counts,
        delta_g=gains,
        split_turn=Counter(str(r["split"]) for r in rows[::2]),
    )


if __name__ == "__main__":
    print(json.dumps(sensitivity(), indent=2))
