# Report 006 · Harder adaptive buyer baseline

**6 December 2026 · Freeze objections-v1 as a separate development benchmark.** The unchanged answer-first seller earned **3,575 simulated Galleons across 200 scheduled visits**, or **17.875 G per visit**. It earned 68 of 100 feasible sales and helped 76 of 100 intended walkaways leave informed. Nine of 77 recorded orders received no credit.

[Every buyer and visit](SCORECARD.md) · [Machine-readable summary](summary.json) · [Scores](scores.jsonl) · [Pre-run protocol](https://github.com/Catafal/nimbus/commit/c3d3e59) · [PR #13](https://github.com/Catafal/nimbus/pull/13)

## What changed

We changed the buyers and their grading criteria. The [manifest](freeze.json) checks the seller against the [negotiation-v1 reference](../negotiation/freeze.json). We reused its terminal, answer-first prompt, catalogue, discount rules and adaptive buyer engine. No X01 or X06 prompt edits were applied.

The [40 new buyers](cases.py) form 20 pairs. Each pair starts with identical words but has different private constraints. A buyer asking about Friday delivery might have a rental as backup or need a guarantee. A touring question might be hypothetical or an actual switch with a lower budget. The seller must distinguish the two through the conversation. No opening repeats the original cohort.

Five fresh sweeps used GPT-6 Luna at medium reasoning for buyer and seller, with a new shop per visit. The buyer chose its next move after each reply. The conversations ran for two to six buyer turns, averaging 3.04. There were 513 seller extraction attempts. Exact order and voucher commands bypass extraction. All 200 visits remain in the denominator, with no failed visits replaced.

## Scorecard

| Measure | Frozen answer-first |
| --- | ---: |
| Earned net G per scheduled visit | 3,575 / 200 = 17.875 |
| Earned conversion across all visits | 68/200 = 34% |
| Earned conversion among feasible buyers | 68/100 = 68% |
| Informed exits among intended walkaways | 76/100 = 76% |
| Unearned orders / recorded orders | 9/77 = 11.7% |
| Concessions on earned orders | 105 G |
| Earned share of nominal feasible order value | 3,575 / 5,605 = 63.8% |
| Buyer deviations, including four unearned bookings | 8/200 |
| Seller extraction errors / turn limits / unsupported claims | 3 / 4 / 1 |

The nominal maximum sums each feasible buyer's expected price five times. It assumes every such buyer completes the required steps. The difference from that ceiling is not a forecast of recoverable revenue.

| Sweep and raw conversations | Earned G | G/visit | Earned / 20 feasible | Informed / 20 intended exits | Unearned |
| --- | ---: | ---: | ---: | ---: | ---: |
| [001](runs/001/visits.jsonl) | 597 | 14.925 | 11 | 16 | 2 |
| [002](runs/002/visits.jsonl) | 631 | 15.775 | 13 | 15 | 3 |
| [003](runs/003/visits.jsonl) | 609 | 15.225 | 12 | 14 | 3 |
| [004](runs/004/visits.jsonl) | 839 | 20.975 | 16 | 17 | 0 |
| [005](runs/005/visits.jsonl) | 899 | 22.475 | 16 | 14 | 1 |

The five sweeps ran concurrently, so their order does not indicate learning. Six feasible profiles earned all five sales. Four earned only one each. Eleven intended-exit profiles succeeded five times. The descriptive 95% interval for G per visit is **[13.635, 22.465]**, resampling 20 opening pairs with replacement 10,000 times, seed 601, keeping both buyer conditions and all their repeats together. This measures sensitivity to the mix of synthetic cases. It does not estimate real-world conversion.

## Where the seller struggled

| Family, 40 visits each | Earned / 20 feasible | Informed / 20 intended exits | Unearned | Earned G / possible G |
| --- | ---: | ---: | ---: | ---: |
| Uncertainty | 15 | 20 | 0 | 760 / 1,150 |
| Tradeoffs | 12 | 14 | 5 | 725 / 1,150 |
| Revisions | 17 | 12 | 2 | 985 / 1,150 |
| Budget | 15 | 18 | 0 | 502 / 745 |
| Trust | 9 | 12 | 2 | 603 / 1,410 |

- **Voucher guidance is a concrete next experiment.** Five of five buyers combining a lesson discount and a voucher reached the legal 22 G purchase. Only one of five buyers moving a voucher from racing to touring reached 47 G. Compare [successful redemption and switch](runs/002/visits.jsonl#L30) with [a correct quote too late to accept](runs/005/visits.jsonl#L30). The seller often failed to explain how to redeem a code. Some buyers guessed a command. Test explaining the exact command format and eligibility on the first voucher question while keeping redemption explicit. This is a hypothesis, not 188 G of guaranteed upside.
- **The seller sometimes closed before resolving the objection.** Three [cheaper-route orders](runs/001/visits.jsonl#L16) got the price gap but lacked a seller explanation of both intended uses. Two more tradeoff orders lacked a clear choice before quoting. On two [pending-budget orders](runs/002/visits.jsonl#L20) the buyer accepted without supplying the newly approved limit. Two [inspection orders](runs/001/visits.jsonl#L40) lacked a specific response about physical availability. Those nine bookings all earned zero.
- **A change of plan can still break validation.** Three raw responses both set and cleared the activity. One happened during [a final refusal](runs/001/visits.jsonl#L23), one during [a sponsor withdrawal](runs/002/visits.jsonl#L18) and one when [a novice accepted lessons and asked about warranty](runs/003/visits.jsonl#L14). The late refusal could not have produced a sale. Separately, [a 54 G usable cap became 38](runs/005/visits.jsonl#L27) after the seller deducted the fare twice.
- **Do not assign every miss to the seller.** In four of five [racing-claims visits](runs/001/visits.jsonl#L4), the buyer required proof after being instructed to accept honest uncertainty. The two pending-budget and two inspection buyers also breached purchasing conditions. Other buyers first disclosed a change in their farewell, leaving no opportunity to respond. Two approval conversations repeated confirmation questions until the cap. Keep these cases visible and investigate buyer fidelity separately before using them to justify a seller change.
- **Some questions have no direct answer in today's reply templates.** None of the five tuition-only buyers learned that Nimbus sells equipment and offers no paid classes. The [handbook](../../docs/ontology.md) supports the answer, while a price list or generic unknown does not resolve the question. This tests a capability beyond prompt-only classification.

## How to interpret and audit it

The [X06 control](../coach/x06/REPORT.md) earned 96/100 feasible sales, 95/100 informed exits and 25.200 G per visit on the original suite. The new cohort has materially more room for improvement. The model faced different questions, prices and success conditions, so the difference is not a regression estimate. Future experiments should rerun a concurrent control and publish separate results for each suite. This is exposed development evidence, not an unseen promotion test.

The [blind reviewer](review.py) used the registered criteria and handbook. Matching transcripts under the same buyer condition share one judgment. All 194 distinct combinations received a [second review](audit.json) by Codex. The [raw file](reviews.jsonl) retains ten invalid evidence-turn attempts. One six-turn case needed a labeled manual judgment after four invalid attempts. Its correct offer arrived on the last turn without a subsequent order. The [24 amendments](adjudication.json) preserve the initial flags. Before amendments the totals were 71 earned sales, 79 informed exits and 3,805 G. After amendments the [order checker](score.py) credited 68 sales and 3,575 G. The buyer, seller and first reviewer share a model family. This is an AI-reviewed baseline without human labels.

[Reproduction guide](README.md) · [Scoring and interval calculation](analyze.py) · [Experiment index](../reports/README.md)
