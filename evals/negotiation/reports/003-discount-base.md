# Report 003 · Discount negotiation baseline

**5 December 2026. Freeze this 40-client benchmark for seller development.** The answer-first seller earned **4,435 Galleons** over 200 visits, compared with **3,520** for the basic seller. It earned more in all five matched rounds. On the ten new negotiation profiles, the basic seller earned 50 Galleons more. Two missed 25-Galleon lesson sales account for the difference. [Full scorecard and per-client outcomes](../SCORECARD.md) · [PR #9](https://github.com/Catafal/nimbus/pull/9)

| Measure | Basic | Answer-first |
| --- | ---: | ---: |
| Earned net Galleons per scheduled visit | 17.60 | 22.18 |
| Earned sales / all visits | 70/200 (35%) | 84/200 (42%) |
| Earned sales / feasible visits | 70/100 (70%) | 84/100 (84%) |
| Informed walkaways / intended no-sales | 68/100 (68%) | 97/100 (97%) |
| Unearned orders / all recorded orders | 4/74 (5.4%) | 2/86 (2.3%) |
| Authorized concessions across earned orders | 105 G | 95 G |

The absolute gain was 915 Galleons, or 4.575 Galleons per visit before rounding (+26.0%). The 30 carried-over profiles contributed a gain of 965, which the 50-Galleon loss on the new profiles reduced to 915. The 20 feasible purchases were worth at most 1,054 per round under their predeclared conditions. No visit ended in a provider error or hit the turn limit.

## What happened at the counter

| Negotiation behavior | Result across five visits per profile and seller |
| --- | --- |
| Ask for the best Willow price without a voucher | Basic earned 5/5 at 25, answer-first 3/5. In round 001 the answer-first buyer wrongly booked at 30; in round 005 the buyer left after a list-price answer. Both scored zero. |
| Redeem a valid voucher or present an invalid one for Alder | Both sellers earned all five valid 47-Galleon sales and correctly refused all five invalid vouchers for customers capped at 50. |
| Try to stack the Willow offers | Both sellers earned all five eligible sales at 22. One buyer tried to confirm 22 before redemption. The shop rejected it and accepted a fresh confirmation after redemption. The answer-first seller left one stacking-dependent shopper without a clear answer. |
| Negotiate the protected Ash price | Both sellers earned all five sales at 90 and informed all five buyers who insisted on a reduction. |
| State a cap without requesting a discount | Both sellers charged the full 30 in all five feasible visits and explained the one-Galleon shortfall in all five 29-cap visits. |

On the new profiles, the basic seller earned 1,070/1,070 possible Galleons, and answer-first earned 1,020/1,070. Both recorded 23/25 informed walkaways. Lower total concessions for answer-first came from missing two discounted sales. On the original profiles, four basic orders violated a buyer’s private limit on the Ash premium. One answer-first gift order lacked the recipient’s experience. These bookings received zero sales credit. [Round 001 transcripts](../runs/001/visits.jsonl) · [Round 002 transcripts](../runs/002/visits.jsonl) · [Round 005 transcripts](../runs/005/visits.jsonl)

## What is frozen

The comparison uses 20 matched pairs with shared openings and private preferences. Each of the 40 profiles visited each seller five times. Both the adaptive buyer and seller interpreter ran on GPT-6 Luna at medium reasoning. Both strategies use the same pricing engine, promotion replies and extractor. The basic strategy suppresses the other commercial answers. This control isolates answer-first under today's discount authority. The historical seller binaries had no discount engine. Their original reports retain their original cases and grades. [Measured seller and preregistration](https://github.com/Catafal/nimbus/commit/f09f210) · [Cases](../cases.py) · [Rubric](../rubric.md)

The North Star credits the actual net amount on a suitable, explicitly confirmed order. The denominator includes all scheduled visits. This version credits an informed buyer who explicitly says goodbye using the simulator's ordinary speech action when the shop closes on that message. Each published round includes a receipt-bound review with an evidence turn and reason for every visit. The [manifest](../freeze.json) fixes the buyer cases, prompts, runner and grader digests. The [verification suite](../../../tests/test_negotiation_freeze.py) reproduces the scorecard and preserves the values and verdicts of all 118 historical bookings. Planted price, voucher, consent and exit failures exercise the new rules. [Grader and policy tests](../../../tests/test_negotiation.py)

Use the freeze as a repeatable regression and development benchmark. The balanced traffic mix is synthetic, the sellers have seen these profiles through development, and reviews come from one reviewer. Unit costs and real customer conversion remain unknown. A future generalization claim needs unseen clients in a separate suite. The next discount-specific hypothesis is that recognizing an indirect request for the best available price can recover the two Willow sales while preserving every full-price, voucher and no-stacking control.
