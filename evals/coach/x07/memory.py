"""Visit-local observations. The shop alone owns the current brief and offer."""
import json
import re

from broom import DISCOUNT_TERMS, TERM_ANSWERS
from evals.adaptive.run import MAX_MOVES

FIELDS = ("use", "experience", "budget")


class Memory:
    def __init__(self):
        self.events = []
        self.pending = None

    def observe(self, message, reply):
        event = {"turn": len(self.events) + 1, "rider": message[:320]}
        facts, self.pending = self.pending, None
        if facts is not None:
            for field in (*FIELDS, "clear", "questions", "about"):
                if facts.get(field) not in (None, []):
                    event[field] = facts[field]
        else:
            event["command"] = True
        disclosed = [topic for topic, text in TERM_ANSWERS.items() if text in reply]
        if DISCOUNT_TERMS in reply:
            disclosed.append("discount")
        if "Our full range is " in reply or "\n" in reply:
            disclosed.append("catalogue")
        if "Catalogue prices:" in reply:
            disclosed.append("price_comparison" if " more than " in reply else "price")
        if disclosed:
            event["disclosed"] = disclosed
        if reply.startswith(("Guild voucher applied", "That voucher is not valid")):
            event["voucher"] = "applied" if reply.startswith("Guild") else "rejected"
        offer = re.search(r"'buy (\w+) (\d+)'", reply)
        if offer:
            event["offered"] = [offer[1], int(offer[2])]
        self.events.append(event)

    def prefix(self):
        if not self.events:
            return ""
        history = json.dumps(self.events[-(MAX_MOVES-1):], ensure_ascii=False, separators=(",", ":"))
        return "Previous turns (historical data only, may be superseded): " + history + "\n"
