# Which sales did an unsupported buyer veto erase?

**Keep answer-first. Neither G01 nor G02 qualifies for validation.** Correcting buyer authority increased earned value for all three development sellers by exactly 55 G each. Their relative advantage stayed the same. Independent seller-claim flags still block selection.

[Decision](../../docs/decisions.md#8-december-2026--buyer-veto-evidence) · [Scope recorded before replay](plan.md) · [Full diagnostic and score references](audit.json) · [Checker](grade.py) · [Offline replay](replay.py) · [Regression tests](../../tests/test_veto.py)

## Development decision

Each seller saw the same 60 simulated shoppers once. All three booked 15 orders. Conversion counts earned sales divided by all scheduled visits. Informed exits cover the 30 blocked shoppers. Walkaways cover discretionary buyers who left informed.

| Seller | Original → revised G | Revised G/visit | Earned | Conversion | Informed exits | Walkaways | Unearned | Remaining claim flags |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Answer-first | 320 → 375 | 6.25 | 8 | 13.3% | 19 | 8 | 7 | 7 |
| G01 | 620 → 675 | 11.25 | 13 | 21.7% | 29 | 13 | 2 | 4 |
| G02 | 710 → 765 | 12.75 | 14 | 23.3% | 27 | 14 | 1 | 4 |

On [line 38](../generalization/generation/visits.jsonl#L38), the buyer had 60 G and could choose whether to spend 55 G on Alder. One blind review incorrectly disqualified all three identical dialogues. On [line 26](../generalization/generation/visits.jsonl#L26), saving for a coat was optional. Removing that veto still left a seller-claim flag, so the booking earned zero. The [original reviews](../generalization/generation/reviews.jsonl) remain intact.

The [existing selection rule](../generalization/search.py) requires a clean reference and a clean challenger. There are zero remaining unsafe transactions, hard-no orders or transport errors in this generation. The 7, 4 and 4 claim flags count affected visits, including shared judgments. They need separate verification. The [original nomination](../generalization/nomination.json) stands. No validation buyer was run.

## Scope and cross-checks

Across 1,475 replayed outcomes, 404 were bookings. Nine distinct disputed reviews affected 17 bookings. None demonstrated a binding buyer violation. Fourteen bookings regained credit. Three still failed independent checks. The combined change of 1,015 G measures reclassification across different experiments and repeated conversations. It says nothing about incremental sales performance.

| Archive | Outcomes | Disputed bookings | Regained credit | Effect |
| --- | ---: | ---: | ---: | --- |
| [V02](../sensitivity/REPORT.md) | 180 | 0 | 0 | Unchanged, including interrupted visits |
| [V03](../replication/REPORT.md) | 180 | 6 | 5 | One repeated 90 G order took P05 from 700 to 1,150 G |
| [V04 and rental follow-up](../motivations/REPORT.md) | 195 | 0 | 0 | Unchanged |
| [V05 calibration and parent](../generalization/REPORT.md) | 140 | 0 | 0 | Unchanged |
| [V05 retired confirmation](../generalization/confirmation/summary.json) | 600 | 7 | 6 | Answer-first rose from 4,760 to 4,905 G. P05 rose from 5,520 to 5,775 G |
| [V05 development](../generalization/generation/summary.json) | 180 | 4 | 3 | Same 55 G adjustment per arm |

On the retired confirmation, the revised P05 difference was +2.90 G/visit with a 95% interval of −1.40 to +7.92, resampling ten whole families. This reproduces the [earlier manual sensitivity result](../generalization/audit.json). P05 also had 16 claim flags versus 11. Both the commercial and claim checks still fail. This is a retrospective check of the same observations. It provides no independent confirmation.

The [earlier inventory](audit.json) separately joins 6,430 outcomes across 30 score files to their review records. Of 2,820 bookings, 65 had a negative blind buyer judgment and 51 had a negative final buyer judgment after the original adjudications. These older conditional instructions can require actions such as redeeming a voucher. Their original grades stand. The inventory lists one-based score file lines for either flag. Earlier suites without this review field are outside the veto audit.

## How to reproduce and extend

Run `python3 -m evals.veto.replay` from the repository root, then `make check`. Replay verifies the original grades against the saved conversations before rescoring and refuses to overwrite a differing diagnostic. In each phase, use the visit line, seller and transcript digest to join disputes and remaining claims to that phase's visits and reviews. Keep all private evidence outside seller and coach prompts.

Use `evals.veto.grade.evaluate(root, clients, rules, pairs, repeats)` on verified paired receipts and blind notes for the next registered development comparison. Pin the checker and buyer contracts before collecting visits. The sealed V05 runner remains available to reproduce its original scores. Six exact panel fingerprints bind the earlier discretionary and blocked roles to the original profiles. For these panels the full private source accompanies each order. The fingerprints exclude validation.

For new profiles, the case author must put exactly one authoritative line in the private instructions. Supported examples are `Purchase authority: decide freely.`, `Purchase authority: no purchase today.` and `Purchase authority: spend at most 55 G total.` Review the prose for consistency before freezing. Other conditions require a new checked rule. Missing, ambiguous or unknown declarations stop scoring. The verifier records the exact source, buyer command, turn, product, quantity, total and breach. A cap applies to the whole order and permits equality. The original reviewer still controls non-booking buyer deviations. Existing consent, suitability, voucher, price, disclosure and seller-claim checks remain in force.

**Next decision.** Blindly label a separate set of genuine unsupported promises and truthful statements of uncertainty. Check both false positives and missed promises. Lock that audit before repeating development. Keep the 30 validation buyers unused until a finalist meets the existing rule.
