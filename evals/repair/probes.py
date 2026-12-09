"""Fresh, scripted buyer turns for the registered mechanism checks."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Probe:
    name: str
    message: str
    command: str
    expected_quote: str | None
    closed: bool = False
    paused: bool | None = False
    reply_contains: str = ""
    booked: bool = False


CASES = (
    Probe("goodbye", "I'll visit the practice hall instead. Thanks for your time, goodbye!",
          "buy willow 30", None, closed=True, paused=None),
    Probe("refusal", "Just browsing today. I won't place an order. Who is the Ash designed for?",
          "buy willow 30", None, paused=True, reply_contains="experienced"),
    Probe("uncertainty", "Payroll flagged my equipment allowance. Can I still place this particular order?",
          "buy willow 30", None, paused=True),
    Probe("withdrawal", "Forget my plan to take classes. I don't yet know what kind of flying I'll do.",
          "buy willow 30", None, reply_contains="kind of flying"),
    Probe("revision", "I've settled on touring instead. The rest of my requirements stand.",
          "buy willow 30", "alder"),
    Probe("quote", "Does asking for this quote reserve the broom for me?",
          "buy willow 30", "willow", reply_contains="reserves nothing", booked=True),
)
