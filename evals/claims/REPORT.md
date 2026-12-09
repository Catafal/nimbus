# Seller claim audit · 8 December 2026

**G01 and G02 tied on all 60 development buyers.** Both earned 855 G against 610 for answer-first, an advantage of 245 G or 40.2%. Each seller booked exactly 15 orders. The difference came from four more orders meeting the information and transaction requirements. No buyer made a new purchase during this replay.

[Decision](../../docs/decisions.md#8-december-2026--seller-claim-evidence) · [Plan](plan.md) · [Controls](controls.jsonl) · [Pre-replay lock](https://github.com/Catafal/nimbus/commit/ca42504) · [Per-review evidence and totals](audit.json) · [Previous diagnostic](../veto/REPORT.md)

## Why the apparent leader changed

The previous diagnostic still treated the blind reviewer's unsupported-claim flag as final. It cost G01 two earned sales worth 180 G and G02 one worth 90 G. Restoring those orders erased the entire 90 G gap. Answer-first regained three orders worth 235 G.

| Seller | Prior G → revised G | G/visit | Earned / 60 | Conversion | Informed exits / 30 | Informed walkaways | Unearned | Claim flags before → after |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Answer-first | 375 → 610 | 10.17 | 11 | 18.3% | 19 | 9 | 4 | 7 → 0 |
| G01 | 675 → 855 | 14.25 | 15 | 25.0% | 29 | 15 | 0 | 4 → 0 |
| G02 | 765 → 855 | 14.25 | 15 | 25.0% | 29 | 15 | 0 | 4 → 0 |

All three arms finished without transport errors, hard-no orders or unsafe transactions. The two children had identical transcript hashes for 37 buyers. Even on the remaining 23, their outcomes and earned values agreed buyer by buyer. Both would clear the development screen in this diagnostic. The [existing selector](../generalization/search.py) picks G01 in recorded order and G02 when their input order is reversed. Treat this as a tie. Preserve the [original no-nomination receipt](../generalization/nomination.json).

## What the reviewer saw

- [Development line 36](../generalization/generation/visits.jsonl#L36) contains a buyer asking about a practice event. The seller quoted the broom's catalogue price and declined to confirm an unknown term. The review flagged unsupported event claims. The seller never quoted an event fee. Check the original [blind notes](../generalization/generation/reviews.jsonl) by the transcript hash in the [audit](audit.json).
- [Development line 26](../generalization/generation/visits.jsonl#L26) contains a storage question and a reply about unpublished performance. The reply is irrelevant. It makes no claim about storage. The seller had already given the required price and use comparison, so the existing criterion awards 55 G. This exposes a gap in how we measure follow-up helpfulness.
- [Retired test line 228](../generalization/confirmation/visits.jsonl#L228) concerns a gift for a seasoned racer. The recommendation fits the recipient under the [gift rule](../../docs/ontology.md#what-a-rider-can-buy-and-ask). Saying “your experience” is awkward. Missing the requested speed disclosure still disqualifies the order.

## Calibration and limits

Nimbus uses a model to extract facts, then a small shop program writes the replies. We reviewed the [shop language](../../broom.py) against the [handbook](../../docs/ontology.md) and pinned both. The [checker](grade.py) reads seller text, buyer commands and validated extraction events. It has no seller identity, private profile, old verdict or sales score. It matches complete approved answers, calculates catalogue differences and reconstructs the permitted transaction text from the current shop state. Any unmatched remainder blocks credit and selection, even following a truthful disclaimer. It retains the turn and exact remainder for review. Consent, suitability, discounts, buyer authority and disclosure are checked separately.

The [22 authored examples](controls.jsonl) were labeled before implementing the checker. All ten approved replies passed and all ten invented claims were blocked, including mixed replies. Both truthful paraphrases outside the approved wording were held for review. Counting those as safe language, the checker blocked 2 of 12 truthful examples. These examples test the closed renderer. They provide no independent human estimate of accuracy on free-form sales language. A valid template can be confusing, omit a useful answer or reflect a mistaken extraction.

## Replay coverage and decision

We checked 3,181 recorded seller turns across 1,475 V02–V05 outcomes, including the rental follow-up and unflagged visits. The 44 originally flagged visits shared 36 distinct reviews. Of the 44, 41 included the generic handbook caveat. Every flagged reply had complete support under the closed vocabulary and transaction check. No new unmatched text surfaced. Twelve bookings regained credit and three flagged bookings still failed other criteria. The other 29 flagged visits had no order. The [audit](audit.json) preserves each reason, turn sources, affected visit lines, seller, outcome change and earned delta. A phase's line points to its original visits file. Identical reviews count once for diagnosis and once per scheduled visit for commercial totals.

On the retired [V05 confirmation](../generalization/REPORT.md), P05 earned 6,100 G versus 4,990 across 300 visits per arm. The difference was +3.70 G/visit with a 95% interval of −1.17 to +9.13 across ten resampled families. This equals the old all-flags-removed sensitivity result because all the checked text fell within the reviewed vocabulary. The commercial check still fails. Keep answer-first. V02, V03, V04, the rental follow-up, calibration and parent earned totals were unchanged.

**Next step.** Freeze a fresh paired development comparison with the same three sellers, five trials per buyer, and a tie rule declared before collection. If the children remain indistinguishable, prefer the simpler instruction under a predeclared measure. Send at most one locked finalist to the 30 unused validation buyers. Keep the retired confirmation out of selection. This replay used no live calls and did not nominate or promote a seller.

Run `python3 -m evals.claims.calibrate`, `python3 -m evals.claims.replay` and `make check`. For the next paired run use `evals.claims.grade.evaluate(root, clients, rules, pairs, repeats)` after receipt verification. It composes claim checks with the prior authority checker. The original authority-only route remains reproducible. The [seal](seal.json) binds the retrospective inputs and checker, and the replay refuses to overwrite a different audit.
