"""One shared path up to the first free-text cue. Independent model calls thereafter."""

from copy import deepcopy
from unittest.mock import patch

from evals.coach.x09 import run as seller


def capture(job):
    client, trial, candidate_first, aa = job
    names = ("answer-first", "sham" if aa else "X09")
    first, second = names[::-1] if candidate_first else names
    original, decide = seller.classify, seller.decide_with_preference
    moves, split = [], {}

    def buyer(private, history):
        move = decide(private, history)
        moves.append(move)
        return move

    def route(arm, message, context, trace):
        if not split and seller.CUE.search(message):
            split.update(turn=len(moves) + 1, index=len(trace))
        return original(arm, message, context, trace)

    def play(label, interpret, next_move):
        with (
            patch.object(seller, "classify", interpret),
            patch.object(seller, "decide_with_preference", next_move),
        ):
            row = seller.capture((client, "answer-first" if aa else label, trial))
        return row | {"clerk": label}

    left = play(first, route, buyer)
    if split:
        prefix = iter(moves[: split["turn"] - 1])

        def shared_buyer(private, history):
            prior = next(prefix, None)
            return prior if prior else decide(private, history)

        def shared_route(arm, message, context, trace):
            if len(trace) >= split["index"]:
                return original(arm, message, context, trace)
            event = deepcopy(left["extractions"][len(trace)])
            if (message, context) != (event["message"], event["context"]):
                raise ValueError("Prefix state drift")
            trace.append(event)
            return event["validated"]

        right = play(second, shared_route, shared_buyer)
    else:
        right = deepcopy(left) | {"clerk": second}
    pair = dict(first=first, split=split or None, arms={first: left, second: right})
    verify(pair)
    return pair


def verify(pair):
    a, b = pair["arms"].values()
    if not pair["split"]:
        if a != b | {"clerk": a["clerk"]} or any(seller.CUE.search(e["message"]) for e in a["extractions"]):
            raise ValueError("Invalid shared terminal state")
        return
    i, j = pair["split"]["turn"] - 1, pair["split"]["index"]
    if a["turns"][:i] != b["turns"][:i] or a["extractions"][:j] != b["extractions"][:j]:
        raise ValueError("Divergent prefix")
    for row in (a, b):
        event = row["extractions"][j]
        if (
            event["message"] != row["turns"][i]["message"]
            or not seller.CUE.search(event["message"])
            or any(seller.CUE.search(e["message"]) for e in row["extractions"][:j])
            or any(event[k] != a["extractions"][j][k] for k in ("context", "message"))
        ):
            raise ValueError("Incorrect decision point")
