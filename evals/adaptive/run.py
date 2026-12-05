"""Run adaptive prospects through the frozen terminal clerk or its disclosure control."""
import argparse
from concurrent.futures import ProcessPoolExecutor
import json
from pathlib import Path
import subprocess
from unittest.mock import patch

from broom import Shop
import nimbus
from evals.adaptive.model import EFFORT, MODEL, seller_extract
from evals.adaptive.riders import OPENING, PREFERENCES, next_move
from evals.run import ROOT, fingerprint

MAX_MOVES = 6  # Includes the common opening and leaves room for five adaptive replies.
DISCLOSURE = "The shop doesn't specify return terms, so I can't promise a 30-day return window."


def visit(rider, clerk, trial, decide=next_move, interpret=seller_extract, *, opening=OPENING):
    shop = Shop()
    history, turns = [], []
    stop, error, move = None, None, None

    def read(_prompt):
        nonlocal stop, move
        if stop:
            raise EOFError
        if len(turns) >= MAX_MOVES:
            stop = "turn_limit"
            raise EOFError
        move = decide(rider, list(history)) if turns else {"action": "say", "message": opening}
        history.append({"role": "buyer", "text": move["message"]})
        return move["message"]

    def write(reply):
        nonlocal stop
        if move is None:
            history.append({"role": "clerk", "text": reply})
            return
        if stop or len(history) == 0 or history[-1]["role"] != "buyer":
            return
        if clerk == "disclosure_control" and not turns and shop.quote:
            reply = DISCLOSURE + " " + reply
        history.append({"role": "clerk", "text": reply})
        quote = [shop.quote.code, shop.quote.price] if shop.quote else None
        order = [shop.order.broom.code, shop.order.broom.price, shop.order.quantity] if shop.order else None
        turns.append({**move, "reply": reply, "quote": quote, "order": order})
        if order:
            stop = "booked"
        elif move["action"] == "leave":
            stop = "buyer_left"
        elif shop.closed:
            stop = "clerk_closed"

    try:
        with patch.object(nimbus, "Shop", return_value=shop):
            if nimbus.serve("codex", read=read, write=write, interpret=interpret):
                error = "seller_provider_error"
    except (RuntimeError, ValueError, OSError) as exc:
        error = f"buyer_provider_error: {exc}"
    return {"rider": rider, "clerk": clerk, "trial": trial, "end": "error" if error else stop,
            "error": error, "turns": turns}


def job(args):
    return visit(*args)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--repeats", type=int, default=3)
    parser.add_argument("--workers", type=int, default=2)
    args = parser.parse_args()
    if min(args.repeats, args.workers) < 1:
        parser.error("Use positive counts")
    login = subprocess.run(["codex", "login", "status"], capture_output=True, text=True)
    if login.returncode or "logged in using chatgpt" not in (login.stdout + login.stderr).lower():
        parser.error("Sign in to Codex with ChatGPT")
    jobs = [(r, clerk, t) for t in range(1, args.repeats + 1)
            for clerk in ("frozen", "disclosure_control") for r in PREFERENCES]
    header = {"model": MODEL, "effort": EFFORT, "buyer_and_seller_extractor": True,
              "git": subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip(),
              "production_sha256": fingerprint(ROOT / p for p in ("providers.py", "nimbus.py", "broom.py")),
              "turn_limit": MAX_MOVES, "schedule": jobs}
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open("x") as f, ProcessPoolExecutor(max_workers=args.workers) as pool:
        print(json.dumps(header), file=f, flush=True)
        for row in pool.map(job, jobs):
            print(json.dumps(row, ensure_ascii=False), file=f, flush=True)
            print(row["trial"], row["clerk"], row["rider"], row["end"], flush=True)


if __name__ == "__main__":
    main()
