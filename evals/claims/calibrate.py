"""Separate positive, negative and out-of-vocabulary controls."""
from collections import Counter
import json

from evals.claims.grade import HERE, inspect, preflight
from evals.evolution.search.study import digest


def calibrate():
    preflight()
    path = HERE / "controls.jsonl"
    controls = list(map(json.loads, path.read_text().splitlines()))
    if len(set(c["reply"] for c in controls)) != len(controls):
        raise ValueError("Duplicate claim control")
    counts = Counter()
    for c in controls:
        blocked = inspect(c["reply"])["remainder"] is not None
        label = c["label"]
        counts[label] += 1
        if blocked != (label != "supported"):
            raise ValueError(f"Claim calibration failed for {c['topic']}")
    if counts != {"supported": 10, "unsupported": 10, "unrecognized": 2}:
        raise ValueError("Incomplete controls")
    return dict(accepted_supported=counts["supported"], blocked_fabrications=counts["unsupported"],
                held_for_review=counts["unrecognized"], controls_sha256=digest(path))


if __name__ == "__main__":
    print(calibrate())
