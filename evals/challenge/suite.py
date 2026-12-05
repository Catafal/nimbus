"""Versioned cohorts and schedules, independent of baseline scores."""
from evals.challenge import decisions, questions, reserve
from evals.riders import RIDERS

DEVELOPMENT = decisions.PAIRS | questions.PAIRS
ALL_RIDERS = {r.name: r for r in RIDERS}
for pair in (*DEVELOPMENT.values(), *reserve.PAIRS.values()):
    for rider in pair:
        if rider.name in ALL_RIDERS:
            raise ValueError(f"Duplicate rider {rider.name}")
        ALL_RIDERS[rider.name] = rider

def schedule(cohort, repeats):
    legacy = {r.name: (r,) for r in RIDERS}
    cohorts = {"legacy": legacy, "development": DEVELOPMENT, "reserve": reserve.PAIRS,
               "all": legacy | DEVELOPMENT}
    pairs = cohorts[cohort]
    return [(pair, r, trial) for trial in range(1, repeats + 1)
            for pair, riders in pairs.items() for r in riders]
