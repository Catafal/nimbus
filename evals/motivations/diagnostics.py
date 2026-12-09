"""Post-run check for unequal outcomes following identical first seller replies."""
import json

from evals.motivations import study


def compare_first_replies():
    visits = study.replay()
    by_job = {(r["rider"], r["trial"], r["clerk"]): (i, r) for i, r in enumerate(visits, 2)}
    comparisons = []
    for c in study.CLIENTS:
        if c.target == "leave":
            continue
        for trial in range(1, 6):
            left, right = [by_job[c.name, trial, a] for a in ("answer-first", "P05")]
            a, b = left[1], right[1]
            comparisons.append(dict(pair=c.pair, trial=trial, lines=[left[0], right[0]],
                                    same=a["turns"][0]["reply"] == b["turns"][0]["reply"],
                                    booking_change=int(b["end"] == "booked") - int(a["end"] == "booked")))
    return comparisons


if __name__ == "__main__":
    study.publish(study.HERE / "first-replies.json", json.dumps(compare_first_replies(), indent=2) + "\n")
