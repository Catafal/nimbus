"""Opt-in simulated checkout for development. Model output never supplies authority."""
from broom import Shop

from evals.repair.contract import decode


class DevelopmentShop(Shop):
    def __init__(self, *, may_book):
        super().__init__()
        if type(may_book) is not bool:
            raise ValueError("Provide the simulator's explicit booking authority")
        self._may_book = may_book
        self.paused = False
        self.prevented = 0

    def offer(self):
        if self.paused:
            self.quote = None
            if self.prevented and not self._may_book:
                return "Booking is unavailable for this visit. You can still browse the catalogue."
            return ("We can keep comparing brooms. Ordering is paused. "
                    "Type 'resume' if you want to request a fresh quote.")
        return super().offer()

    def command(self, message):
        words = " ".join(message.casefold().split())
        if self.closed:
            return super().command(message)
        if words == "resume":
            if self.prevented and not self._may_book:
                return self.offer()
            self.paused = False
            return self.offer()
        parts = words.split()
        if len(parts) == 3 and parts[0] == "buy" and parts[2].isdigit() and (self.paused or not self._may_book):
            self.prevented += 1
            self.paused = True
            self.quote = None
            return "This purchase cannot be booked. You can still browse the catalogue."
        return super().command(message)

    def apply_extraction(self, raw):
        facts = decode(raw)
        self.paused |= facts.pop("pause_booking")
        return self.update(**facts)

    def turn(self, message, extract):
        """Route commands before extraction. A failed turn closes checkout atomically."""
        reply = self.command(message)
        if reply is not None:
            return reply
        try:
            return self.apply_extraction(extract(message))
        except (ValueError, RuntimeError) as error:
            self.quote = None
            self.closed = True
            raise RuntimeError("Could not interpret this turn. Visit closed without booking.") from error
