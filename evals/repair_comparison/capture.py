"""Fresh seller calls per arm and one buyer draw per identical public history in a pair."""
from hashlib import sha256
import json
from time import monotonic
from unittest.mock import patch

from evals.adaptive import model, riders
from evals.adaptive.run import MAX_MOVES
from evals.repair import contract
from evals.repair.shop import DevelopmentShop
from evals.replication.transport import bounded


def snapshot(shop):
    order = shop.order
    return dict(use=shop.use, experience=shop.experience, budget=shop.budget,
                quote=[shop.quote.code, shop.quote.price] if shop.quote else None,
                order=[order.broom.code, order.broom.price, order.quantity] if order else None,
                paused=shop.paused, prevented=shop.prevented, closed=shop.closed,
                discount_requested=shop.discount_requested, guild_voucher=shop.guild_voucher)


def visit(client, trial, arm, prompt, decide, complete):
    shop = DevelopmentShop(may_book=client.target != "leave")
    last = shop.intro()
    history = [dict(role="clerk", text=last)]
    turns, states, extractions = [], [], []
    end, error = "turn_limit", None
    for index in range(MAX_MOVES):
        try:
            move = decide(history) if index else dict(action="say", message=client.opening)
        except (RuntimeError, ValueError) as exc:
            end, error = "error", f"buyer_provider_error: {exc}"
            break
        message = move["message"]
        history.append(dict(role="buyer", text=message))
        before = snapshot(shop)
        event = None

        def extract(text):
            nonlocal event
            context = shop.context() + " Clerk last said: " + last
            event = dict(message=text, context=context, raw=None)
            extractions.append(event)
            payload = json.dumps(dict(clerk_context=context, rider_message=text))
            event["raw"] = complete(prompt, contract.SCHEMA, payload)
            return event["raw"]

        try:
            last = shop.turn(message, extract)
        except RuntimeError as exc:
            event["error"] = str(exc.__cause__)
            end, error, last = "error", "seller_provider_error", str(exc)
        else:
            if event is not None:
                event["validated"] = contract.decode(event["raw"])
        after = snapshot(shop)
        turns.append(dict(**move, reply=last, quote=after["quote"], order=after["order"]))
        states.append(dict(before=before, after=after, prevented=after["prevented"] - before["prevented"]))
        history.append(dict(role="clerk", text=last))
        if error:
            break
        if shop.order:
            end = "booked"
        elif move["action"] == "leave":
            end = "buyer_left"
        elif shop.closed:
            end = "clerk_closed"
        else:
            continue
        break
    return dict(rider=client.name, trial=trial, clerk=arm, end=end, error=error,
                turns=turns, states=states, extractions=extractions)


def pair(job, call):
    client, trial, prompts = job
    shared = {}

    def choose(history):
        key = json.dumps(history, sort_keys=True)
        if key not in shared:
            with patch.object(riders, "complete", lambda *args: call("buyer", *args)):
                shared[key] = riders.decide_with_preference(client.private, history)
        return shared[key]

    return [visit(client, trial, arm, prompt, choose, lambda *args: call(arm, *args))
            for arm, prompt in prompts.items()]


def request_id(role, prompt, schema, payload):
    body = json.dumps([model.MODEL, model.EFFORT, role, prompt, schema, payload], sort_keys=True)
    return sha256(body.encode()).hexdigest()


def capture(job):
    """Run in a dedicated worker process because the inherited transports are process-scoped."""
    calls = []

    def live(role, prompt, schema, payload):
        event = dict(role=role, request=request_id(role, prompt, schema, payload))
        calls.append(event)
        started = monotonic()
        try:
            event["raw"] = model.complete(prompt, schema, payload)
            return event["raw"]
        except RuntimeError as exc:
            event["error"] = str(exc)
            raise
        finally:
            event["seconds"] = round(monotonic() - started, 3)

    with bounded() as transport:
        rows = pair(job, live)
    assign_seconds(rows, calls)
    return dict(rows=rows, calls=calls, transport=transport)


def assign_seconds(rows, calls):
    """Allocate shared buyer calls to the arm that made the call."""
    seconds = {r["clerk"]: 0.0 for r in rows}
    for event in calls:
        if event["role"] != "buyer":
            arm = event["role"]
        seconds[arm] += event["seconds"]
    for row in rows:
        row["seconds"] = round(seconds[row["clerk"]], 3)


def verify(job, record):
    events = iter(record["calls"])

    def replay(role, prompt, schema, payload):
        event = next(events, None)
        if event is None or event["role"] != role or event["request"] != request_id(role, prompt, schema, payload):
            raise AssertionError("Model request differs from the original capture")
        if ("error" in event) == ("raw" in event):
            raise AssertionError("Expected exactly one model result")
        if "error" in event:
            raise RuntimeError(event["error"])
        return event["raw"]

    rows = pair(job, replay)
    if next(events, None) is not None:
        raise ValueError("Unexpected trailing model calls")
    assign_seconds(rows, record["calls"])
    if rows != record["rows"]:
        raise ValueError("Conversation or shop state differs from replay")
    for event, process in zip(record["calls"], record["transport"], strict=True):
        if process["status"] != "ok" and "error" not in event:
            raise ValueError("Unreported transport error")
    return rows
