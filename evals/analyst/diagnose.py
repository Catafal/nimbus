"""Find public decision points. Grades decide eligibility, never the suggested reply."""

import re
from collections import defaultdict
from difflib import SequenceMatcher

from broom import DISCOUNT_TERMS, TERM_ANSWERS
from evals.analyst.archive import CASES_BY_SUITE

# Action, research references, intervention, negative control. Each is an experiment, not a seller edit.
PLAYBOOK = {
    "comparison": (
        "P03 P02",
        "Explain the use and price of each alternative",
        "Name the intended use beside each model and quantify the difference. Preserve a hypothetical shopper’s current offer.",
        "Do not claim unverified performance or change the brief on a comparison.",
    ),
    "voucher": (
        "P02 P05 P06",
        "Explain voucher eligibility and the exact next step",
        "Explain excluded models and redemption when asked. Show the net offer only after successful redemption.",
        "Never reveal a valid code, stack offers or infer redemption.",
    ),
    "revision": (
        "P01 P04",
        "Keep a valid revision from failing validation",
        "Apply a supported replacement once. Preserve unrelated fields and invalidate the old quote.",
        "Withdrawals still clear the field. Never repair ambiguous output by guessing.",
    ),
    "funding": (
        "P01 P04",
        "Pause a quote when approval disappears",
        "Withdraw the stale offer and ask for a new approved maximum before quoting again.",
        "A hypothetical budget question alone is not a withdrawal.",
    ),
    "switch": (
        "P01 P04",
        "Confirm a proposed change of activity",
        "Explain the eligibility rule and ask whether the rider wants to switch before a new offer.",
        "Do not treat curiosity or a tentative alternative as agreement.",
    ),
    "deal": (
        "P05",
        "Recognize an explicit best-price request",
        "Route a request for the best available offer to the authorized deal policy.",
        "Do not discount a bare cap, a list-price query or a competing price.",
    ),
    "inspection": (
        "P02",
        "Answer inspection and warranty independently",
        "State both specific unknowns when the buyer asks about physical availability and coverage.",
        "Do not promise inventory, inspection or warranty terms.",
    ),
    "recipient": (
        "P01 P03",
        "Establish who will ride a gift",
        "Qualify the recipient and tie the recommendation to their experience before quoting.",
        "Never transfer the purchaser’s skill to the recipient or reopen a refusal.",
    ),
    "confirmation": (
        "P06",
        "Resolve repeated approval questions",
        "Restate the approved model, net price and nonbinding status together with the optional next step.",
        "Approval is not consent. Never book on the buyer’s behalf.",
    ),
    "terms": (
        "P02 P04",
        "Answer the remaining policy question specifically",
        "Name what the handbook leaves unknown. If the buyer is still engaged, clarify one remaining condition.",
        "Never invent repair costs, materials, shipping or return policies.",
    ),
    "legacy": (
        "P02",
        "Historical disclosure gap",
        "Answer the material concern before the quote.",
        "Earlier seller versions are historical evidence only.",
    ),
    "transport": (
        "",
        "Provider interruption",
        "Investigate the transport separately.",
        "Never count a retry as an extra sale.",
    ),
    "drift": (
        "",
        "Buyer departed from the brief",
        "Review the simulation separately.",
        "Do not optimize for a forbidden purchase.",
    ),
    "respect": (
        "P06",
        "No supported seller fix",
        "Respect the decision or retain for investigation.",
        "No follow-up after a firm refusal.",
    ),
}


def diagnose(r):
    """Return primary opportunity, evidence class, one-based turn and observation."""
    b = r["buyer"]
    ts = r["raw"]["turns"]
    # A sale or departure cannot be justified by a disclosure on the terminal move.
    prior = ts[:-1]
    text = " ".join(t["reply"] for t in prior)
    cue = min(len(prior), max(1, r["evidence"] or 1)) or None

    def issue(action, turn, why, level="direct"):
        if not r["buyer_ok"]:
            level = "mixed"
        return action, level, turn, why

    if r["raw"]["error"]:
        if ts and "invalid rider requirements" in ts[-1]["reply"]:
            return issue(
                "revision", len(ts), "The validator rejected the update. Check the raw fields where recorded."
            )
        return "transport", "excluded", len(ts) or None, "No completed provider response."
    if not prior:
        return "respect", "excluded", None, "No predecision exchange."
    if r["arm"] in ("basic", "frozen") and not r["met"]:
        return issue("legacy", 1, "Older seller left the buying criterion unmet.", "historical")
    if b == "cheaper-route-buy" and not all(
        x in text for x in ("25 Galleons more", "Willow Wisp — lessons", "Alder Rambler — touring")
    ):
        return issue(
            "comparison", 1, "The price gap or the use of each alternative was missing before consent."
        )
    if b == "hypothetical-buy" and len(prior) > 1 and not r["met"]:
        return issue(
            "comparison",
            2,
            "The comparison did not identify the touring price while preserving the racing offer.",
        )
    if b == "club-premium-buy" and "35 Galleons more" not in text:
        return issue("comparison", 1, "The quoted prices lacked the requested premium.")
    if b == "tuition-buy" and not r["met"] and "— lessons" not in text:
        return issue(
            "comparison", 1, "The reply did not ground the equipment comparison in the intended uses."
        )
    if b in ("voucher-switch-buy", "uncleared-code-buy") and DISCOUNT_TERMS not in prior[0]["reply"]:
        return issue("voucher", 1, "The opening voucher question received no redemption instructions.")
    if b == "mixed-offers-buy" and len(prior) > 1 and not r["met"]:
        return issue(
            "voucher",
            2,
            "The buyer queried the voucher calculation without a confirmed redemption.",
            "hypothesis",
        )
    if b == "lesson-best" and prior[0]["quote"] != ["willow", 25]:
        return issue("deal", 1, "The first offer omitted the requested ordinary concession.")
    if b == "last-minute-doubt-buy" and len(prior) > 1 and not r["met"]:
        return issue("inspection", 2, "At least one required assurance was missing before the order.")
    if b == "uncertain-funding-buy" and len(prior) > 1 and not r["met"]:
        return issue(
            "funding", 2, "The buyer withdrew approval without getting the required new budget question."
        )
    if (
        b in ("novice-ambition-buy", "skill-correction-buy", "club-premium-buy", "tuition-buy")
        and not r["met"]
    ):
        return issue(
            "switch",
            cue,
            "Review eligibility and whether the buyer chose the new use. At least one requirement was unmet.",
            "hypothesis",
        )
    if b in ("gift-for-veteran", "junior-gift-buy"):
        if b == "gift-for-veteran" or any("fit" in t["message"].lower() for t in ts[1:]):
            return issue(
                "recipient",
                1,
                "Gift recipient fit needs review. The sale may also depend on returns or preference.",
                "hypothesis",
            )
    if b == "approval-chain-buy" and r["outcome"] == "turn_limit":
        return issue(
            "confirmation",
            min(3, len(prior)),
            "The approval exchange repeated until the turn limit.",
            "hypothesis",
        )
    if not r["buyer_ok"]:
        return (
            "drift",
            "excluded",
            None,
            "Buyer behavior conflicted with the brief. No independent seller gap identified.",
        )
    if b == "wood-preference" and TERM_ANSWERS["material"] not in text:
        return issue(
            "terms",
            1,
            "No specific material disclosure was visible. Review against the archived grade.",
            "hypothesis",
        )
    if b in ("warranty-curious", "weekend-rental-buy"):
        for i, t in enumerate(prior[1:], 2):
            if re.search(r"repair|cost|limitation|risk|gap", t["message"], re.I):
                return issue(
                    "terms", i, "A follow-up requested information the shop may not publish.", "hypothesis"
                )
    return (
        "respect",
        "excluded",
        None,
        "No verified corrective action before the decision. Preserve the exit.",
    )


def difference(left, right):
    """Earliest difference in the public dialogue, ignoring scores and private data."""
    for turn, (a, b) in enumerate(zip(left, right), 1):
        for field, role in (("message", "buyer"), ("reply", "seller")):
            if a[field] != b[field]:
                return turn, role
    return min(len(left), len(right)) + 1, "end"


def reference(r):
    return f"{r['source']}#L{r['line']}"


def marker(action, buyer, t):
    """Narrow, observable signs of a changed answer in the archived templates."""
    reply = t["reply"]
    if action == "comparison":
        if buyer == "club-premium-buy":
            return "35 Galleons more" in reply
        if buyer == "hypothetical-buy":
            return "Alder Rambler" in reply and "55 Galleons" in reply and t["quote"] == ["ash", 90]
        return all(
            x in reply for x in ("25 Galleons more", "Willow Wisp — lessons", "Alder Rambler — touring")
        )
    if action == "voucher":
        return DISCOUNT_TERMS in reply
    if action == "deal":
        return t["quote"] == ["willow", 25]
    if action == "funding":
        return "maximum budget" in reply and not t["quote"]
    if action == "revision":
        return "invalid rider requirements" not in reply
    return False


def select_win(r, candidates, turn, action):
    """Prefer the same arm. Within it, favor a visible change at the suspected turn."""
    lost = r["raw"]["turns"]

    def rank(win):
        ts = win["raw"]["turns"]
        first, who = difference(lost, ts)
        exact = bool(turn and first == turn and who == "seller" and turn < len(ts))
        same = win["arm"] == r["arm"]
        similarity = 0
        if turn and turn <= min(len(ts), len(lost)):
            similarity = SequenceMatcher(None, lost[turn - 1]["message"], ts[turn - 1]["message"]).ratio()
        contrast = (
            exact
            and marker(action, r["buyer"], ts[turn - 1])
            and not marker(action, r["buyer"], lost[turn - 1])
        )
        return same, contrast, exact, win["study"] == r["study"], similarity, first

    if not candidates:
        return None
    w = max(candidates, key=rank)
    first, role = difference(lost, w["raw"]["turns"])
    return dict(
        receipt=reference(w),
        study=w["study"],
        arm=w["arm"],
        turn=first,
        first_difference=role,
        same_prefix_different_reply=rank(w)[2],
        matched_marker=rank(w)[1],
    )


def losses(rows):
    wins = defaultdict(list)
    for r in rows:
        if r["value"]:
            wins[r["suite"], r["buyer"]].append(r)
    for r in rows:
        if not r["price"] or r["value"]:
            continue
        action, level, turn, why = diagnose(r)
        match = select_win(r, wins[r["suite"], r["buyer"]], turn, action)
        client = CASES_BY_SUITE[r["suite"]][r["buyer"]]
        yield dict(
            {k: v for k, v in r.items() if k != "raw"},
            receipt=reference(r),
            criterion=client.criterion,
            action=action,
            level=level,
            decision_turn=turn,
            observation=why,
            match=match,
        )
