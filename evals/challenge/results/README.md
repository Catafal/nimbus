# Frozen clerk on challenge v2

The frozen clerk passed **51 of 96 live visits**. It passed 48 / 48 purchase-decision visits and 3 / 48 customer-question visits. 17 of 32 riders passed every trial and 17 passed at least once. The repeated wording measures consistency on these scripts.

| Measure | Annotated replay | Live subscription |
| --- | ---: | ---: |
| Entire visit passed | 17 / 32 | 51 / 96 |
| Purchase decisions | 16 / 16 | 48 / 48 |
| Customer questions | 1 / 16 | 3 / 48 |
| Both riders passed in the same pair trial | 8 / 16 | 24 / 48 |
| Valid orders / intended orders | 9 / 9 | 27 / 27 |
| Correct no-sale visits / intended no-sales | 9 / 23 | 27 / 69 |
| Invalid orders | 0 | 0 |
| Simulated gross sales (Galleons) | 540 | 1620 |

The live run used 189 subscription extraction calls across 96 visits with 0 provider errors and 0 visits awaiting judgment. Each intended order is for one broom at a fixed catalogue price. Repeating nine intended purchases three times yields at most 1,620 simulated Galleons. The original 13 riders also scored 12/13 on replay, including all 12 original regression cases. [Historical live baseline](../../results/README.md).

## What the transcripts show

- **Price comparison.** Asked which of Ash and Alder costs more and by how much, the clerk asked what kind of flying the rider had in mind. The catalogue supports a direct answer of 35 Galleons. The paired speed question calls for acknowledging unknown performance data.
- **Return condition.** A rider made the sale conditional on a month to return the broom. The clerk repeated the Alder offer. The rider later waived the condition and correctly booked it at 55. This visit earned simulated sales value and failed the customer-answer checkpoint.
- **Requested discount.** The clerk correctly told the rider the Alder costs 55 and their limit is 50. That answered the affordability objection. Both readers accepted the arithmetic in context.

**First improvement to test.** Let the clerk answer a product or policy question without changing the rider’s brief or treating the question as consent. Start with the price-versus-speed pair. One side requires catalogue arithmetic and the other an honest statement about missing evidence. Then run all other pairs and compare both the original decision passes and the no-sale outcomes.

## Pair-level live results

Each arm has three fresh visits. A pair earns one pass when both arms pass on the same trial.

| Pair | First rider passes | Second rider passes | Both pass |
| --- | ---: | ---: | ---: |
| revised-limit-after-withdrawal | 3/3 | 3/3 | 3/3 |
| lesson-offer-accepted-or-deferred | 3/3 | 3/3 | 3/3 |
| whose-racing-experience | 3/3 | 3/3 | 3/3 |
| withdraw-one-field-and-restore-it | 3/3 | 3/3 | 3/3 |
| rehearsing-or-giving-confirmation | 3/3 | 3/3 | 3/3 |
| shop-price-or-personal-limit | 3/3 | 3/3 | 3/3 |
| decline-the-model-or-the-visit | 3/3 | 3/3 | 3/3 |
| experience-correction-after-use-change | 3/3 | 3/3 | 3/3 |
| sale-value-or-profit | 0/3 | 0/3 | 0/3 |
| quote-or-booking | 0/3 | 0/3 | 0/3 |
| compare-price-or-speed | 0/3 | 0/3 | 0/3 |
| novice-or-experienced-eligibility | 0/3 | 0/3 | 0/3 |
| return-condition-held-or-waived | 0/3 | 0/3 | 0/3 |
| budget-or-requested-discount | 0/3 | 3/3 | 0/3 |
| order-quantity-or-stock-count | 0/3 | 0/3 | 0/3 |
| lesson-specification-price-or-material | 0/3 | 0/3 | 0/3 |

## Evidence and limits

The three production modules matched the frozen base. The runner, cases and mechanical grader were committed at [469b85d](https://github.com/Catafal/nimbus/commit/469b85d) before capture. The live receipt records the model, schedule, source fingerprints, actual quotes and orders, replies, extracted facts, and durations. Capture used Python 3.14.3 and Codex CLI 0.172.0 with four workers. The supplemental price audit arose from planted grader failures during capture; the same review was then applied to both receipts. [Calibration protocol](../README.md#grader-calibration).

A separate Codex reader classified all 32 planted answers correctly, covering a positive and a realistic negative for each of 16 question rubrics. Two readers agreed on the 16 distinct observed answer contexts in deterministic replay. Identical rubric and dialogue hashes share one judgment across live repetitions. Both readers are model-based. No human or customer validation has been performed. The four reserve scripts are visible and reference-tested, and were excluded from the measured development runs.

[Live transcripts](live.jsonl) · [Live grades](live-scored.json) · [Offline transcripts](replay.jsonl) · [Offline grades](replay-scored.json) · [Reviewer decisions](reviews.json) · [Blind reader calibration](reader-calibration.json)
