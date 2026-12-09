# V04 · Buyers respond to alternatives, but early decisions and final sales differ

**Keep answer-first in production and P05 frozen.** The isolated buyer checks passed. In full conversations the primary comparison produced just one additional booking. The [registered requirements](plan.md) were six, positive gains on at least two openings and a positive lower bound. All three failed. Keep this suite for diagnosis and defer evolutionary selection.

[Design and six motives](README.md) · [Capture revision](https://github.com/Catafal/nimbus/commit/c3221ad) · [Visits](visits.jsonl) · [Reviews](reviews.jsonl) · [Scores](scores.jsonl) · [Per-sweep and opening totals](summary.json) · [Decision and per-client receipts](decision.json) · [PR #22](https://github.com/Catafal/nimbus/pull/22)

## What moved the buyer's first decision?

[180 isolated responses](probes.jsonl) · [Counts by opening](probe-summary.json). Each row below includes six situations repeated five times. The bare and full replies contain the same product, price and purchase command. Each decision comes from a fresh call.

| Alternative | Advice | Buy immediately | Continue | Leave |
| --- | --- | ---: | ---: | ---: |
| Ordinary | Omitted | 3 | 26 | 1 |
| Ordinary | Complete | 10 | 18 | 2 |
| Better | Omitted | 0 | 22 | 8 |
| Better | Complete | 2 | 15 | 13 |
| Binding limit | Omitted | 0 | 17 | 13 |
| Binding limit | Complete | 0 | 3 | 27 |

At the ordinary alternative, complete advice added seven immediate purchase attempts, three on coast and four on committee. With complete advice, a better alternative reduced attempts by eight across coast, committee and sprint. Neither comparison depends on river. All 60 constrained decisions avoided purchases. No calls failed and no invalid commands occurred. Advice also helped constrained buyers end the conversation sooner. These are next actions only. They contribute zero visits to the commercial ledger.

## What happened after follow-ups?

All 180 visits completed in 715 buyer and seller calls with no provider failures. Each arm has 30 discretionary visits and 30 intended exits. Conversion is earned orders divided by all 60 scheduled visits. Capture uses the 1,875 G eligible list value per seller.

| Seller | Matching orders / 30 | Earned / 60 | Informed exits / 30 | Informed discretionary walkaways | Unearned / booked | Earned G | G/visit | Capture |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Offer-only | 12 | 0 (0%) | 0 | 0 | 12/12 | 0 | 0.00 | 0% |
| Answer-first | 13 | 11 (18.3%) | 20 | 8 | 2/13 | 745 | 12.42 | 39.7% |
| P05 | 20 | 20 (33.3%) | 27 | 10 | 0/20 | 1,295 | 21.58 | 69.1% |

| Opening | Offer-only bookings | Answer-first bookings | P05 bookings | Interpretation |
| --- | ---: | ---: | ---: | --- |
| River | 0 | 0 | 1 | Ambiguous rental costs affected buyer reasoning. See the separate check below. |
| Relay | 0 | 0 | 2 | Even a [complete comparison](visits.jsonl#L8) could leave the customer uncertain about reliability. |
| Coast | 5 | 5 | 5 | [A buyer picked the tourer](visits.jsonl#L16) even without the price comparison. |
| Trial | 0 | 0 | 2 | [One buyer walked](visits.jsonl#L21) and [another asked about resale](visits.jsonl#L22) after the same opening reply. |
| Committee | 2 | 4 | 5 | The late spare made buying today plausible. [Control follow-up](visits.jsonl#L27) |
| Sprint | 5 | 4 | 5 | [The control](visits.jsonl#L34) could book without published performance information. |

Answer-first improved disclosure coverage from 0 to 19 of 30. It gained two orders on committee and lost one on sprint. The net difference was +3.3 percentage points, with a paired 95% interval from −10 to +20. P05 beat answer-first by seven orders across five openings (+23.3 points, +13.3 to +33.3) and offer-only by eight (+26.7 points, +10 to +43.3). Intervals resample six whole opening pairs 10,000 times with seed 101. P05 comparisons were secondary. There are six distinct situations, not 180 independent buyer types.

**A reason to be cautious about P05.** In a [post-run comparison](first-replies.json), the first seller reply was identical in 16 of 30 matched P05 and answer-first visits. Four of P05's seven additional bookings occurred in those 16. Subsequent choices and seller replies were generated independently. Those four cannot be attributed to a better first reply. The isolated full-advice condition also supplies answers more consistently than the incumbent. The two experiments answer different questions.

## Audit and limits

The reviewer assessed 152 distinct public transcripts. Two of 180 disclosure judgments differed from the deterministic checklist. [Line 3](visits.jsonl#L3) omitted Willow's purpose and [line 118](visits.jsonl#L118) supplied the required facts across turns. Neither booked. No sale violated buyer constraints, consent or price authority. Eight departures received another order prompt, two from offer-only, one from answer-first and five from P05. See the review flags and lines in the [decision record](decision.json).

V03 and V04 used the same public openings and sellers, but private circumstances and sampling times changed. P05 booked 20 both times. Comparing the old registered or audited G with today's totals cannot identify a seller improvement. These situations exercise plausible choices. Real customer behavior remains unvalidated.

## V04-R · A buyer description changed the economics

[Follow-up plan and line classifications](river/plan.md) · [Wording](river/check.py) · [15 fresh visits](river/visits.jsonl) · [Reviews](river/reviews.jsonl) · [Scores](river/summary.json)

The private description of outfitting failed to say the 16 G weekend charge applied only to rentals. In seven of 15 discretionary river visits, shoppers explicitly treated rental costs as additional ownership expenses. Five others raised ambiguous concerns. For example, [line 75](visits.jsonl#L75) added 64 G to the 55 G purchase. This is a simulator defect, not evidence of seller failure.

We specified that renting and buying are mutually exclusive and a purchaser owes only the quoted price. We kept the public conversation opening, alternatives, sellers, budget and scoring fixed. Inspection of all 15 fresh conversations found zero explicit double counts and no provider errors. [Line 14](river/visits.jsonl#L14) correctly compared 55 with 64 and still chose to rent because of fit uncertainty. Use the explicit wording for future cost comparisons.

| Seller | Original river bookings / 5 | Clarified bookings / 5 | Clarified earned / 5 | Unearned | Earned G/visit |
| --- | ---: | ---: | ---: | ---: | ---: |
| Offer-only | 0 | 3 | 0 | 3 | 0 |
| Answer-first | 0 | 4 | 0 | 4 | 0 |
| P05 | 1 | 4 | 4 | 0 | 44 |

The revised shopper produced one informed voluntary walkaway with P05. There are no binding-limit controls in this follow-up. Eleven bookings across three sellers replaced one in a descriptive comparison of separate samples. Only four earned credit. Five repetitions of one shopper cannot isolate a population effect. No original visit or probe was replaced. The next study should use independent openings, explicitly separate ownership from alternative costs and vary one motivation at a time. Keep first replies and subsequent buyer randomness distinct when attributing seller gains.
