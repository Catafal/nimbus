"""Check buyer-only readings against pre-labelled contrasts before collecting visits."""
import json

from evals.intent.intent import HERE, identity, judgments


def calibrate(live=False):
    controls = list(map(json.loads, (HERE / "controls.jsonl").read_text().splitlines()))
    votes = judgments(HERE / "calibration.jsonl", [c["history"] for c in controls], live)
    if len(controls) != 6 or any(votes[identity(c["history"])] != c["expected"] for c in controls):
        raise ValueError("Intent controls failed")


if __name__ == "__main__":
    calibrate(live=True)
