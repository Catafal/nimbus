"""Planning sensitivity only. Resample full A/A openings with random arm swaps."""

import json
from random import Random
from statistics import mean

from evals.validation.history import HERE


def power():
    effects = list(json.loads((HERE / "aa/summary.json").read_text())["paired"]["pair_effects"].values())
    rng = Random(101)
    rows = []
    for size in (20, 40, 80):
        draws = sorted(mean(rng.choices(effects + [-x for x in effects], k=size)) for _ in range(10000))
        cutoff = draws[9749]
        rows.append(
            dict(
                openings=size,
                null95=[draws[249], cutoff],
                power_at_1=sum(d + 1 > cutoff for d in draws) / len(draws),
                approx_80pct_lift=cutoff - draws[1999],
            )
        )
    return rows


if __name__ == "__main__":
    print(json.dumps(power(), indent=2))
