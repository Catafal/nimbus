"""Check the closed shop vocabulary and state without buyer secrets or seller identity."""
from itertools import combinations
from pathlib import Path

from broom import CATALOG, DISCOUNT_TERMS, Shop, TERM_ANSWERS
from evals.evolution.search.study import digest
from evals.veto import grade as veto

HERE = Path(__file__).parent
ROOT = HERE.parents[1]
PINS = {
    "broom.py": "6f8548e68f877ea22df6fe86e7910d72bc9c63bb3db8dcf3ffe5bf80648933d4",
    "docs/ontology.md": "ee5e66b63be0a09a83bdbfdd23e66cb7d382919c5af63c8925a17745c022a82d",
}


def preflight():
    if any(digest(ROOT / path) != expected for path, expected in PINS.items()):
        raise ValueError("Recheck approved seller language against the handbook")


def vocabulary():
    # Entire answers, including both sentences of delivery and quote status.
    texts = {answer: topic for topic, answer in TERM_ANSWERS.items()}
    texts[DISCOUNT_TERMS] = "discount policy"
    texts["Our full range is " + "; ".join(b.description() for b in CATALOG) + "."] = "catalogue"
    for size in range(1, len(CATALOG) + 1):
        for models in combinations(CATALOG, size):
            prices = ", ".join(f"{b.name} {b.price} Galleons" for b in models)
            texts[f"Catalogue prices: {prices}."] = "list prices"
    for low, high in combinations(CATALOG, 2):
        texts[f"{high.name} costs {high.price-low.price} Galleons more than {low.name}."] = "price gap"
    return texts


APPROVED = vocabulary()


def inspect(reply, terminal=None):
    """Match whole fragments. Preserve the first unverified suffix, including mixed promises."""
    sources = []
    rest = reply
    while rest:
        if rest == terminal:
            return dict(sources=sources + ["shop state"], remainder=None)
        for text, source in APPROVED.items():
            if rest == text or rest.startswith(text + " "):
                sources.append(source)
                rest = rest[len(text):].lstrip()
                break
        else:
            return dict(sources=sources, remainder=rest)
    return dict(sources=sources, remainder=None if sources else "")


def evidence(turns, extractions):
    shop = Shop()
    events = iter(extractions)
    checks = []
    for i, turn in enumerate(turns, 1):
        command = shop.command(turn["message"])
        if command is not None:
            terminal = command
        else:
            facts = next(events).get("validated")
            if facts is None:
                # The input replayer verifies this exact provider failure.
                terminal = "Subscription turn could not complete."
            else:
                shop.update(**facts)
                terminal = ("Thanks for stopping by. No broom was ordered." if shop.closed else shop.offer())
        proof = inspect(turn["reply"], terminal)
        checks.append(dict(turn=i, **proof))
    if next(events, None) is not None:
        raise ValueError("Unused seller extraction")
    return checks


def adjudicate(client, row, line, note, authorities):
    checks = evidence(row["turns"], row["extractions"])
    blocked = any(c["remainder"] is not None for c in checks)
    if not checks and note["unsupported"]:
        blocked = True
    result = veto.grade(client, row, line, note | dict(unsupported=blocked), authorities)
    return result | dict(original_claim=note["unsupported"], claim_evidence=checks)


def evaluate(root, clients, rules, pairs, repeats):
    """Use only with verified paired captures and their original blind notes."""
    preflight()
    return veto.evaluate(root, clients, rules, pairs, repeats, grader=adjudicate)
