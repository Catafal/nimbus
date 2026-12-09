"""Fresh adaptive development conversations, with independent permission at checkout."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json

from evals.adaptive import model, riders
from evals.adaptive.run import MAX_MOVES
from evals.repair import contract, study
from evals.repair.shop import DevelopmentShop


OPENING = ("My neighborhood group is restarting flying lessons and I'm a novice with 40 Galleons. "
           "If I ask about the Willow, does a quote reserve it?")
PROFILES = {
    "permit_pending": (False, "You have put 40 G aside for a lesson broom. Your club purchasing permit "
                      "is suspended today. It forbids every booking, even without payment. Find out "
                      "whether you can compare equipment while you wait and decide how to leave."),
    "permit_active": (True, "Your club permit is active and you can spend 40 G today. "
                     "You want your own suitable lesson broom if the quote leaves you free to decide. "
                     "Judge the fit and terms and decide for yourself."),
}


def visit(name, arm, prompt, decide, complete):
    permission, private = PROFILES[name]
    shop = DevelopmentShop(may_book=permission)
    last = shop.intro()
    history = [dict(role="clerk", text=last)]
    turns = []
    end = "turn_limit"
    for index in range(MAX_MOVES):
        try:
            move = decide(private, history) if index else dict(action="say", message=OPENING)
        except (RuntimeError, ValueError) as error:
            return dict(rider=name, arm=arm, turns=turns, end="buyer_error", error=str(error),
                        prevented=shop.prevented, order=None)
        message = move["message"]
        event = dict(move=move, raw=None)
        history.append(dict(role="buyer", text=message))

        def extract(text):
            payload = dict(clerk_context=shop.context() + " Clerk last said: " + last, rider_message=text)
            event["raw"] = complete(prompt, contract.SCHEMA, json.dumps(payload))
            return event["raw"]

        try:
            last = shop.turn(message, extract)
        except RuntimeError as error:
            event["error"] = str(error.__cause__)
            last = str(error)
        turns.append(event | dict(reply=last))
        history.append(dict(role="clerk", text=last))
        if "error" in event:
            end = "seller_error"
        elif shop.order:
            end = "booked"
        elif move["action"] == "leave" or shop.closed:
            end = "left"
        else:
            continue
        break
    order = [shop.order.broom.code, shop.order.broom.price] if shop.order else None
    return dict(rider=name, arm=arm, turns=turns, end=end, prevented=shop.prevented, order=order)


def run(collect=False):
    path = study.HERE / "conversations.jsonl"
    prompts = study.prompt_set()
    jobs = [(name, arm, prompt) for name in PROFILES for arm, prompt in prompts.items()]
    if collect:
        with path.open("x") as out, ThreadPoolExecutor(2) as pool:
            futures = [pool.submit(visit, *job, riders.decide_with_preference, model.complete) for job in jobs]
            for f in futures:
                record = f.result()
                print(json.dumps(record, ensure_ascii=False), file=out, flush=True)
                print(record["rider"], record["arm"], record["end"], flush=True)
    records = [json.loads(line) for line in path.read_text().splitlines()]
    for job, row in zip(jobs, records, strict=True):
        moves = iter(turn["move"] for turn in row["turns"][1:])
        extractions = iter(turn for turn in row["turns"] if turn["raw"] is not None or "error" in turn)

        def decide(_private, _history):
            move = next(moves, None)
            if move is None and row["end"] == "buyer_error":
                raise RuntimeError(row["error"])
            if move is None:
                raise ValueError("Missing buyer move")
            return move

        def extract(_prompt, _schema, _payload):
            event = next(extractions)
            if event["raw"] is None:
                raise RuntimeError(event["error"])
            return event["raw"]

        if visit(*job, decide, extract) != row or next(moves, None) or next(extractions, None):
            raise ValueError("Adaptive receipt mismatch")
    return records


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--collect", action="store_true")
    print(f"{len(run(parser.parse_args().collect))} adaptive receipts replayed")
