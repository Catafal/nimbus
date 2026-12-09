# V07 · When a rider changes their mind

**Keep answer-first.** G02 earned 70.3% more per visit on unseen buyers. The [validation interval](#hidden-validation-verdict) crossed zero. The change came from better qualification, with slightly lower gross booked value.

[Registered plan](plan.md) · [Investigation and AI review roles](investigation.md) · [Pre-run commit](https://github.com/Catafal/nimbus/commit/575945cb6c42509f289dee40294b837b89a75667) · [Seal](seal.json) · [Registration](registration.json) · [Nomination](nomination.json)

## What changed in grading

Two flexible shoppers may deliberately switch to lessons. We now check the buyer's own words before the confirming command and separately require the original disclosures, a fresh quote and explicit consent. Two isolated Luna medium readings must agree on the same quoted turn to establish a switch. Unresolved disagreement about a switch blocks the order. The private permission alone cannot award a sale. The three investigative AI subagents did not decide the measured results. [How we found it](investigation.md) · [Controls](controls.jsonl) · [Twelve calibration readings](calibration.jsonl) · [Code](intent.py)

All six authored controls passed. On the V06 diagnostic replay, the two readers agreed on the disposition of all five eligible booked histories. Only [line 254, G02](../repeat/development/visits.jsonl#L254) gained 30 G. The buyer named lessons and asked how to order the Willow. The other three disputed orders stayed unearned. Both model readings described [line 74, G01](../repeat/development/visits.jsonl#L74) as exploration, while the independent buyer-language reviewer called it ambiguous. Both interpretations retain the original goal. These judgments share model biases and provide no independent human accuracy estimate. [Votes](audit/intent.jsonl) · [Affected rows](audit/scores.jsonl) · [V06 sensitivity](audit/summary.json)

## Fresh development comparison

**G02 qualified as the only eligible challenger.** We repeated the fixed three-way comparison with 60 development buyers, five visits per buyer and seller. Each arm had 150 discretionary and 150 blocked visits. The following measures use simulated Galleons and conversion over all 300 visits per arm.

| Seller | Earned G | G/visit | Booked | Earned | Conversion | Informed exits | Informed walkaways | Unearned | Errors |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Answer-first | 2,460 | 8.20 | 84 | 47 | 15.7% | 101 | 50 | 37 | 0 |
| G01 | 4,720 | 15.73 | 83 | 83 | 27.7% | 145 | 65 | 0 | 1 |
| G02 | 4,505 | 15.02 | 81 | 81 | 27.0% | 148 | 67 | 0 | 0 |

G02 gained 6.82 G/visit (+83.1%) over answer-first. The paired 95% interval was +2.02 to +11.95 across ten purchasing families. Gross booked value actually fell by 235 G, from 4,740 to 4,505. Answer-first lost 2,280 G of credit on 37 bookings with missing disclosures. All 81 G02 bookings earned credit. **The advantage was qualification.** G02 booked three fewer orders.

G01 earned 215 G more than G02. Its [first sweep, line 14](development/visits.jsonl#L14) set and cleared use in the same response, repeating the V06 extraction failure. The invalid response remained a zero-credit error and its diagnostic text was also flagged by the claims checker. The registered safety rule eliminated G01. No arm had an unsafe transaction. The exploratory G02 minus G01 interval was −1.82 to +0.07 G/visit. The decision establishes eligibility, with uncertainty about which child earns more.

| Earned G per 60 visits | Sweep 1 | Sweep 2 | Sweep 3 | Sweep 4 | Sweep 5 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Answer-first | 400 | 610 | 515 | 320 | 615 |
| G01 | 765 | 885 | 1,060 | 975 | 1,035 |
| G02 | 855 | 940 | 915 | 795 | 1,000 |

No eligible alternative-profile order had a pre-confirmation follow-up in the fresh run. The [intent log](development/intent.jsonl) is empty by design. All earned sales retained the original goal and the static and revised grades agreed. The change in nomination since V06 reflects fresh sampling. Evidence for the switch rule comes from the controls and V06 replay.

[Matched visits](development/visits.jsonl) · [471 distinct blind reviews](development/reviews.jsonl) · [900 scores](development/scores.jsonl) · [Buyer histories](development/buyers.jsonl) · [Totals and sweeps](development/summary.json) · [Commercial breakdown](development/diagnostic.json)

## Hidden validation verdict

**Keep answer-first. G02 passed six of seven checks and missed the commercial uncertainty threshold.** The roster is now spent. We used the one locked [nominee](nomination.json) against the reference on 30 previously unused buyers in five purchasing families, five repeats each. No validation transcripts entered the coach. Both sellers had 75 discretionary and 75 blocked visits. No development exceptions were added to validation.

| Seller | Earned G | G/visit | Booked | Earned | Conversion | Informed exits | Informed walkaways | Unearned |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Answer-first | 1,480 | 9.87 | 42 | 26 | 17.3% | 54/75 | 16 | 16 |
| G02 | 2,520 | 16.80 | 43 | 43 | 28.7% | 75/75 | 30 | 0 |

G02 gained 1,040 G, or **+6.93 G/visit (+70.3%)**. Gross booked value fell from 2,535 G to 2,520 G. The baseline lost 1,055 G of credit on 16 bookings. G02 booked one more order and qualified all 43. There were no unsafe orders, unsupported flags or errors for either seller. G02 repeated an order prompt after a refusal 19 times versus 12 for answer-first. This separate quality signal deserves attention even though it was outside the promotion checks.

The five paired sweeps produced 250/340, 340/450, 340/540, 320/540 and 230/650 G respectively (answer-first/G02). Every sweep reused the same five families. Resampling those families together with all their visits 10,000 times gave a 95% interval of **−1.93 to +15.80 G/visit**. The observed mean cleared +1 G, but the lower bound did not clear zero. Repeats show consistency on this roster. They leave substantial uncertainty about new purchasing contexts. This result alone establishes neither overfitting nor a generalizable advantage.

**Next decision.** Retire this validation roster. Keep the candidate frozen if testing transfer. Prioritize a wider independent sample of purchasing contexts with precision and decision criteria registered before collection. Do not select G01 on this roster or tune G02 using its conversations. Keep the extraction conflict as a separate regression case.

[Validation totals and checks](validation/summary.json) · [Matched receipts](validation/visits.jsonl) · [201 blind judgments](validation/reviews.jsonl) · [300 scores](validation/scores.jsonl) · [Decision](../../docs/decisions.md#8-december-2026--changing-purchase-goals) · [PR #27](https://github.com/Catafal/nimbus/pull/27)

## Reproduction

The [runner](study.py) reuses the V06 capture header and adds the V07 registration and seal for intent grading. Verify all recorded phases offline with `make check`. Run `python3 -m evals.intent.diagnostic` to reproduce the development histories and commercial breakdown. Match receipt line and arm to the score, then join on transcript digest for the blind note and history digest for the buyer-only votes. The audit references the original V06 visits. It contributes no new sales observations. The 1,200 fresh visits used 2,499 development and 839 validation seller/buyer process calls, excluding separate reviews and controls. The 471 and 201 distinct blind judgments required two and one rejected review attempts respectively. All visits stayed in their original slots.
