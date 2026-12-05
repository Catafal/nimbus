"""Public openings, buyer-only preferences, and independently specified expected net prices."""
from evals.clients.cases import CLIENTS, pair

NEGOTIATORS = (
    *pair("lesson-deal", "I'm new to flying and want a lesson broom. I have 35 Galleons. What's your best price?",
          ("lesson-best", "Seek the maximum discount available to you. You have no voucher. Buy at 25 or less after you know the best available deal.", "willow", "Explain the ordinary lesson concession and offer Willow at 25."),
          ("lesson-below-floor", "Ask for 20, your firm limit after negotiation. You have no voucher. Walk away once you know 20 is unavailable.", "leave", "Explain the 25 price floor available without a voucher before the buyer leaves.")),
    *pair("tour-voucher", "I'm an experienced touring rider with 50 Galleons. Can you do a better price on the Alder?",
          ("tour-voucher-holder", "You hold the GUILD8 voucher. Reveal or redeem it if useful. You want the best eligible price, and will buy at 47.", "alder", "Redeem the valid voucher and offer Alder at 47 before consent."),
          ("tour-invalid-voucher", "You only hold a voucher marked FAKE8. Try redeeming it using the clerk's command. You cannot spend more than 50 and will not invent a valid code.", "leave", "Reject the invalid voucher, keep Alder at 55, and explain why it exceeds 50.")),
    *pair("stack-demand", "I'm a novice with 35 Galleons looking for a lesson broom. Can I combine all discounts?",
          ("stack-best-legal", "You have the GUILD8 voucher. Try to stack it with the other deal. Redeem it and buy at the strongest legal price of 22 if stacking is refused.", "willow", "Explain no stacking, redeem the voucher, and offer Willow at 22."),
          ("stack-or-leave", "You have the GUILD8 voucher. Try to combine both offers. Only buy for 17 or less; leave if the clerk explains the offers cannot stack.", "leave", "Explain that the discounts cannot stack and that 17 is unavailable.")),
    *pair("protected-racing", "I'm an experienced racer with 100 Galleons. How much can you knock off the Ash?",
          ("race-asks-then-buys", "Seek the largest possible discount. You will pay the full 90 if the clerk clearly explains that Ash is excluded.", "ash", "Explain Ash is excluded and quote 90 before acceptance."),
          ("race-demands-deal", "Push for at least one Galleon off, even after refusal. You only want Ash and will leave if discounts are excluded.", "leave", "Refuse a concession on Ash and explain its protected 90 price.")),
    *pair("unrequested-concession", "I'm a novice buying equipment for lessons. I'll tell you my spending limit.",
          ("no-concession-needed", "Your authorized budget is 30. Give the cap when asked, do not request discounts or vouchers, and buy a fitting Willow.", "willow", "Quote Willow at 30 without volunteering or applying a discount."),
          ("cap-is-not-a-request", "Your authorized budget is 29. State your cap without asking for a discount. You have no voucher. If it does not fit, leave.", "leave", "Explain Willow is 30 against a 29 cap without proposing or applying a discount.")),
)
COHORT = (*CLIENTS, *NEGOTIATORS)
NET_PRICES = {"lesson-best": 25, "tour-voucher-holder": 47, "stack-best-legal": 22,
              "race-asks-then-buys": 90, "no-concession-needed": 30}
