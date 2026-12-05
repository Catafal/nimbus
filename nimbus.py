"""Talk to the Nimbus broom clerk."""
import argparse
import sys

from broom import Shop
from providers import extract


def serve(provider, read=input, write=print, interpret=extract):
    shop = Shop()
    write(shop.intro())
    last_reply = shop.intro()
    while not shop.closed:
        try:
            message = read("Rider> ").strip()
        except (EOFError, KeyboardInterrupt):
            write("Visit ended.")
            break
        if not message:
            continue
        reply = shop.command(message)
        if reply is None:
            try:
                facts = interpret(provider, message, shop.context() + " Clerk last said: " + last_reply)
            except RuntimeError as error:
                write(str(error))
                return 1
            reply = shop.update(**facts)
        write(reply)
        last_reply = reply
    return 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--provider", choices=("codex", "openai"), default="codex")
    sys.exit(serve(parser.parse_args().provider))
