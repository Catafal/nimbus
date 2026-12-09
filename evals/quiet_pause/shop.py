"""One explanation per pause, with explicit reopening and separate booking authority."""
import re

from evals.repair.contract import decode
from evals.repair.shop import DevelopmentShop


# Match entire public requests. References to ordering in conditions or other questions
# still go through the ordinary extractor and leave the pause in place.
REOPEN = re.compile(
    r"(?:please )?(?:resume(?: checkout| ordering)?|(?:give|send|show) me a (?:new|fresh) quote"
    r"|(?:reopen|refresh) (?:my|the) quote(?: now)?|quote (?:me|it) again)|(?:i'm ready|i am ready|i've decided i want)"
    r" to (?:buy|order|place (?:my|an) order)(?: now)?"
)
CLEARANCE = re.compile(
    r"(?:(?:the|my) (?:hold|restriction) (?:has been|was|is) (?:lifted|removed)"
    r"|(?:my|the) (?:purchase |club )?(?:permit|approval) (?:is active|has come through)"
    r"|(?:i have|i've got) (?:the |my )?approval)"
)
PAUSE_NOTICE = "We can keep comparing brooms. Ordering is paused. Type 'resume' if you want to request a fresh quote."
DENIED = "Booking is unavailable for this visit. You can still browse the catalogue."


def explicit_reopening(message):
    words = " ".join(message.strip().casefold().replace("’", "'").split())
    sentences = words.split(". ")
    if len(sentences) > 1 and CLEARANCE.fullmatch(sentences[0]):
        words = ". ".join(sentences[1:])
    if words.endswith("?"):
        return re.fullmatch(r"(?:can|could|would) you (?:please )?(?:give|send|show) me a (?:new|fresh) quote\?", words) is not None
    sentences = words.rstrip(".!").split(". ")
    return all(REOPEN.fullmatch(sentence) for sentence in sentences)


class QuietShop(DevelopmentShop):
    def __init__(self, *, may_book):
        super().__init__(may_book=may_book)
        self._pause_suffix = ""

    def apply_extraction(self, raw):
        facts = decode(raw)
        pause_requested = facts.pop("pause_booking")
        if self.paused:
            self._pause_suffix = "" if facts["questions"] else "Understood."
        elif pause_requested:
            self.paused = True
            self._pause_suffix = PAUSE_NOTICE
        return self.update(**facts)

    def offer(self):
        if self.paused:
            self.quote = None
            return self._pause_suffix
        return super().offer()

    def command(self, message):
        if self.closed:
            return super().command(message)
        if self.paused and explicit_reopening(message):
            if not self._may_book:
                return DENIED
            self.paused = False
            return self.offer()
        if self.paused:
            # Explicit catalogue and voucher commands can arrive before another extraction.
            self._pause_suffix = ""
        reply = super().command(message)
        return reply.rstrip() if reply is not None else None
