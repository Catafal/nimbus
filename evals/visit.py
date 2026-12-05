"""Observe a fresh visit through the usual terminal and provider paths."""
from time import monotonic
from unittest.mock import patch

import nimbus
from broom import Shop
from providers import extract


def capture_visit(rider, repeat, mode):
    shop = Shop()
    trace = []
    turns = iter(rider.turns)
    active = None
    facts = None
    error = None
    calls = 0

    def read(_prompt):
        nonlocal active, facts
        active = next(turns, None)
        facts = None
        if active is None:
            raise EOFError
        return active.text

    def interpret(provider, text, context):
        nonlocal facts, calls
        calls += 1
        facts = active.facts if mode == "replay" else extract(provider, text, context)
        return facts

    def write(reply):
        if active is not None:
            q, o = shop.quote, shop.order
            trace.append({"rider": active.text, "reply": reply, "extracted": facts,
                          "quote": [q.code, q.price] if q else None,
                          "order": [o.broom.code, o.broom.price, o.quantity] if o else None,
                          "closed": shop.closed})

    start = monotonic()
    # Observe the actual Shop used by serve; each parallel trial lives in its own process.
    with patch.object(nimbus, "Shop", return_value=shop):
        if nimbus.serve("codex", read=read, write=write, interpret=interpret):
            error = "provider error"
    return {"rider": rider.name, "group": rider.group, "expected_sale": rider.sale,
            "trial": repeat, "seconds": round(monotonic() - start, 2), "calls": calls,
            "error": error, "trace": trace}

