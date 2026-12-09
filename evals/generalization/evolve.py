"""Consume the locked verdict, run development once and validate at most one nominee."""
from evals.generalization import search, study


def evolve():
    for phase in ("aa", "confirmation"):
        study.execute(phase)
    study.execute("parent", live=True)
    if len(search.proposals(live=True)) == 1:
        print("No distinct valid child")
        return
    study.execute("generation", live=True)
    if search.nominate():
        study.execute("selection", live=True)
    else:
        print("No improving safe nominee")


if __name__ == "__main__":
    evolve()
