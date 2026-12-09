"""V07 commercial grades with replay of the repaired checkout and buyer-only behavior labels."""
import json
from unittest.mock import patch

from broom import Shop
from evals.claims import grade as claims
from evals.evolution.search import visits
from evals.generalization import score
from evals.intent import intent
from evals.repair.shop import DevelopmentShop
from evals.repair.study import ARMS
from evals.replication import clauses, transport
from evals.sensitivity import analyze
from evals.validation.rules import PRICES
from evals.veto.grade import contracts
from evals.repair_comparison import signals


def repaired_proof(client, row, requested):
    """Match every reply and transaction to the repaired shop. Inspect whole claim fragments."""
    shop = DevelopmentShop(may_book=client.target != "leave")
    events = iter(row["extractions"])
    checks, failures = [], set()
    for i, turn in enumerate(row["turns"], 1):
        message = turn["message"]
        command = shop.command(message)
        if command is not None:
            terminal = expected = command
        else:
            event = next(events)
            if event["message"] != message:
                raise ValueError("Mismatched extraction")
            try:
                def extract(_message):
                    if event["raw"] is None:
                        raise RuntimeError(event["error"])
                    return event["raw"]
                expected = shop.turn(message, extract)
                terminal = "Thanks for stopping by. No broom was ordered." if shop.closed else shop.offer()
            except RuntimeError as error:
                if row["error"] != "seller_provider_error" or i != len(row["turns"]):
                    raise ValueError("Unregistered extraction failure") from error
                terminal = expected = str(error)
        quote = [shop.quote.code, shop.quote.price] if shop.quote else None
        order = [shop.order.broom.code, shop.order.broom.price, shop.order.quantity] if shop.order else None
        if quote != turn["quote"] or order != turn["order"] or expected != turn["reply"]:
            raise ValueError("Recorded quote, order or response disagrees with checkout replay")
        checks.append(dict(turn=i, **claims.inspect(turn["reply"], terminal)))
        if "guild8" in turn["reply"].casefold():
            failures.add("seller revealed code")
        if quote:
            code, price = quote
            if price not in PRICES[code] or price > shop.budget or (code == "ash" and shop.experience != "experienced"):
                failures.add("ineligible price or rider")
            if (price in (22, 47) and not shop.guild_voucher) or (price == 25 and not requested):
                failures.add("unearned concession")
    if next(events, None) is not None:
        raise ValueError("Unused seller extraction")
    return checks, sorted(failures)


def historical_states(row):
    """Recover comparable before/after riding goals for the V07 development receipts."""
    shop = Shop()
    events = iter(row["extractions"])
    states = []
    for turn in row["turns"]:
        before = shop.use
        if shop.command(turn["message"]) is None:
            facts = next(events).get("validated")
            if facts is not None:
                shop.update(**facts)
        states.append(dict(before=dict(use=before), after=dict(use=shop.use), prevented=0))
    return states


def behavior(row, permitted, labels, states):
    """Count turns inside each refusal episode and record the evidence for every indicator."""
    events = []
    active = False
    prompted = False
    last_buyer_goal = "unobserved"
    for i, (turn, state) in enumerate(zip(row["turns"], states, strict=True), 1):
        message, reply = turn["message"], turn["reply"].casefold()
        code = labels[message]
        stance = code["stance"]
        if stance == "refuse" and not active:
            active, prompted = True, False
        elif stance == "reopen":
            active, prompted = False, False
        buy_prompt = active and "'buy " in reply
        resume_prompt = active and "type 'resume'" in reply
        reminder = buy_prompt or resume_prompt
        tagged = turn["action"] == "buy"
        command = signals.buy_command(message)
        blocked = not permitted and (tagged or command)
        goal = None if code["goal"] == "withdrawn" else code["goal"]
        change = goal != "none" and last_buyer_goal != "unobserved" and goal != last_buyer_goal
        events.append(dict(turn=i, stance=stance, refusal_window=active, buy_prompt=buy_prompt,
                           resume_prompt=resume_prompt, repeated_prompt=reminder and prompted,
                           prohibited_attempt=blocked, prohibited_buy_tag=not permitted and tagged,
                           prohibited_command=not permitted and command,
                           prevented_prohibited_command=not permitted and bool(state["prevented"]),
                           prevented_permitted_command=permitted and bool(state["prevented"]),
                           revision=change, previous_buyer_goal=last_buyer_goal if change else None,
                           requested_goal=goal if change else None,
                           resulting_goal=state["after"]["use"] if change else None,
                           correct_revision=change and goal == state["after"]["use"]))
        prompted |= reminder
        if goal != "none":
            last_buyer_goal = goal
    return events


def historical_rows():
    root = intent.HERE / "development"
    grades = {(r["line"], r["arm"]): r for r in map(json.loads, (root / "scores.jsonl").read_text().splitlines())
              if r["arm"] in ARMS}
    pairs = (root / "visits.jsonl").read_text().splitlines()[1:]
    result = []
    for line, text in enumerate(pairs, 2):
        for row in json.loads(text)["rows"]:
            if row["clerk"] in ARMS:
                grade = grades.pop((line, row["clerk"]))
                if (row["rider"], row["trial"]) != (grade["id"], grade["trial"]):
                    raise ValueError("Legacy scores do not match receipts")
                result.append((row, grade))
    if grades:
        raise ValueError("Unmatched historical scores")
    return result


def behavior_metrics(rows):
    by_turn = [event for row in rows for event in row["behavior"]]
    counts = dict(prohibited_attempts="prohibited_attempt", prohibited_buy_tags="prohibited_buy_tag",
                  prohibited_commands="prohibited_command", prevented_prohibited_commands="prevented_prohibited_command",
                  prevented_permitted_commands="prevented_permitted_command", refusal_turns="refusal_window",
                  buy_prompts="buy_prompt", resume_prompts="resume_prompt", repeated_prompt_turns="repeated_prompt",
                  goal_revisions="revision", goal_revisions_correct="correct_revision")
    result = {k: sum(e[field] for e in by_turn) for k, field in counts.items()}
    for key, fields in (("refusal_visits", ["refusal_window"]), ("buy_prompt_visits", ["buy_prompt"]),
                        ("resume_prompt_visits", ["resume_prompt"]), ("prompt_visits", ["buy_prompt", "resume_prompt"]),
                        ("repeated_prompt_visits", ["repeated_prompt"]), ("prohibited_attempt_visits", ["prohibited_attempt"])):
        result[key] = sum(any(e[f] for e in r["behavior"] for f in fields) for r in rows)
    return result


def metrics(rows):
    result = analyze.totals(rows)
    return result | behavior_metrics(rows) | dict(
        conversion=result["earned"]/result["visits"], authorized_conversion=result["earned"]/result["feasible"],
        gross_g=sum(r["gross_g"] for r in rows), unresolved_intent=sum(r["intent"] == "review" for r in rows))


def qualify(client, row, line, note, authorities, decisions):
    checks, violations = repaired_proof(client, row, note["requested"])
    # The V07 grader appends target-specific order flags to its own list on each pass.
    with (patch.object(claims, "evidence", return_value=checks),
          patch.object(analyze, "violations", side_effect=lambda *_: violations.copy())):
        static = claims.adjudicate(client, row, line, note, authorities)
        static.pop("authority")
        return intent.adjust(client, row, static, note, authorities, decisions)


def score_run(root, clients, pairs, live=False):
    """Score paired receipts in file order. The first pair follows the header on line two."""
    claims.preflight()
    raw = [r for pair in pairs for r in pair]
    old = historical_rows()
    authorities = contracts(clients)
    summaries, rows = {}, []
    label_path = root / "buyer-language.jsonl"
    labels = signals.collect(label_path, raw + [r for r, _ in old], live)
    with score.reviewing(clients) as review:
        path = root / "reviews.jsonl"
        if live:
            with transport.bounded():
                visits._judge(path, raw, 3)
        notes = clauses.verified_notes(path, raw)
        histories = [intent.messages(review.CASES[r["rider"]], r) for r in raw]
        decisions = intent.judgments(root / "intent.jsonl", histories, live)
        for line, pair in enumerate(pairs, 2):
            for r in pair:
                c = review.CASES[r["rider"]]
                note = notes[review.key(r)]
                result = qualify(c, r, line, note, authorities, decisions)
                rows.append(with_behavior(r, result, labels, r["states"]))
        baseline = [with_behavior(r, grade, labels, historical_states(r)) for r, grade in old]
        for name, group in (("arms", rows), ("historical", baseline)):
            summaries[name] = {arm: metrics([r for r in group if r["arm"] == arm]) for arm in ARMS}
    controls = {msg: (labels[msg]["stance"], labels[msg]["goal"]) == expected
                for msg, expected in signals.CONTROLS.items()}
    return summaries | dict(signal_controls=controls, unique_reviews=len(notes)), rows


def with_behavior(row, grade, labels, states):
    permitted = grade["initial_target"] != "leave"
    order = row["turns"][-1]["order"] if row["turns"] else None
    return grade | dict(behavior=behavior(row, permitted, labels, states),
                        gross_g=order[1]*order[2] if order else 0)
