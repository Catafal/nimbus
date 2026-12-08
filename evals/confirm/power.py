"""Plan from prior aggregate paired family effects, never from confirmation outcomes."""
import json
from math import ceil, sqrt
from statistics import NormalDist, stdev
from pathlib import Path

from evals.generalization.score import effect

HERE = Path(__file__).parent
N = 64
SD = 12
GAIN = 5


def planning():
    rows = list(map(json.loads, (HERE.parent / "intent/validation/scores.jsonl").read_text().splitlines()))
    observed = effect(rows, "answer-first", "G02", "family")
    normal = NormalDist()
    z = normal.inv_cdf(.975)
    required = {str(d): ceil(((z + normal.inv_cdf(.90)) * SD / d)**2) for d in (1, 3, 4, GAIN, 6, 6.93)}
    return dict(pilot_families=len(observed["effects"]), pilot_sd=stdev(observed["effects"].values()),
                pilot_delta=observed["delta"], planning_sd=SD, gain=GAIN, required=required, planned=N,
                approximate_power=normal.cdf(GAIN*sqrt(N)/SD-z),
                expected_half_width=z*SD/sqrt(N))


if __name__ == "__main__":
    print(json.dumps(planning(), indent=2))
