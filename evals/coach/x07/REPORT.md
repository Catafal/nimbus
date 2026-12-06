# Report 007 · Does structured memory help Nimbus sell?

6 December 2026 · [PR #14](https://github.com/Catafal/nimbus/pull/14) · [Registered plan](plan.md) · [Capture revision](https://github.com/Catafal/nimbus/commit/3c658cf93b3b34bf14967855b6fc05578b93a691)

**Keep frozen answer-first.** X07 earned 137 G more on negotiation and 447 G less on objections. Both intervals include zero. Unearned bookings increased on both benchmarks, and repeat questions did not decline. These results do not establish a commercial benefit from adding this history.

| Measure | Negotiation control | Negotiation X07 | Objections control | Objections X07 |
| --- | ---: | ---: | ---: | ---: |
| Earned net G / 200 visits | 4,728 | 4,865 | 4,337 | 3,890 |
| **G per visit** | **23.640** | **24.325** | **21.685** | **19.450** |
| Earned conversion, all visits | 89/200 (44.5%) | 92/200 (46%) | 79/200 (39.5%) | 72/200 (36%) |
| Earned sales / feasible visits | 89/100 | 92/100 | 79/100 | 72/100 |
| Informed exits / intended exits | 99/100 | 97/100 | 79/100 | 81/100 |
| Unearned bookings / all bookings | 0/89 | 2/94 | 4/83 | 8/80 |
| Concessions on earned sales | 97 G | 100 G | 113 G | 105 G |
| Visits repeating a field request | 2 | 2 | 12 | 13 |
| Visits setting and clearing the same field | 0 | 2 | 1 | 2 |
| All errors including those conflicts | 1 | 2 | 2 | 3 |
| Buyer deviations | 2 | 2 | 4 | 8 |
| Unsupported claims | 0 | 0 | 0 | 0 |
| Seller extraction attempts | 459 | 440 | 521 | 523 |
| Mean buyer turns | 2.83 | 2.75 | 3.10 | 3.10 |
| Median visit duration under concurrent load | 50.85 s | 50.61 s | 56.21 s | 55.67 s |

## What changed

The production extractor already receives the current use, experience, budget, active quote and last reply. [X07](memory.py) prepends a chronological record of up to five completed turns. Each event includes up to 320 characters of rider wording, validated changes or withdrawals when available, questions, recognized disclosures, visible offers and voucher outcomes. Commands leave their own events. The shop retains authority over current facts, prices, eligibility and consent. The first extraction is identical in design. The [runner](run.py) changes no instructions, calls no additional model and clears memory between visits. There is no live coach, X01 or X06 prompt edit.

Each of 40 profiles in each cohort met each seller five times in fresh adaptive conversations. Both roles used GPT-6 Luna medium with six buyer moves allowed. Submission order alternated by client and round. Buyer instructions and criteria stayed private from the seller. The [negotiation](../../negotiation/freeze.json) and [objections](../../objections/freeze.json) manifests were checked before capture and during replay. Comparisons use concurrent controls. The [historical objections baseline](../../objections/REPORT.md) earned 17.875 G per visit. Comparing X07 with that number would have reversed the direction of the observed difference.

## Five matched sweeps

Each linked file contains 40 visits per arm. Arrows run from control to X07. Each difference divides the change in earned net G by 40.

| Negotiation | Earned G | G/visit change | Earned sales | Informed exits | Unearned bookings |
| --- | ---: | ---: | ---: | ---: | ---: |
| [001](negotiation/runs/001/visits.jsonl) | 909 → 1,054 | +3.625 | 18 → 20 | 20 → 20 | 0 → 0 |
| [002](negotiation/runs/002/visits.jsonl) | 879 → 1,024 | +3.625 | 17 → 19 | 20 → 18 | 0 → 1 |
| [003](negotiation/runs/003/visits.jsonl) | 969 → 909 | −1.500 | 18 → 18 | 19 → 19 | 0 → 0 |
| [004](negotiation/runs/004/visits.jsonl) | 969 → 854 | −2.875 | 18 → 16 | 20 → 20 | 0 → 1 |
| [005](negotiation/runs/005/visits.jsonl) | 1,002 → 1,024 | +0.550 | 18 → 19 | 20 → 20 | 0 → 0 |

| Objections | Earned G | G/visit change | Earned sales | Informed exits | Unearned bookings |
| --- | ---: | ---: | ---: | ---: | ---: |
| [001](objections/runs/001/visits.jsonl) | 934 → 899 | −0.875 | 16 → 16 | 16 → 17 | 2 → 1 |
| [002](objections/runs/002/visits.jsonl) | 617 → 899 | +7.050 | 12 → 16 | 15 → 17 | 1 → 2 |
| [003](objections/runs/003/visits.jsonl) | 1,031 → 831 | −5.000 | 19 → 16 | 15 → 14 | 0 → 1 |
| [004](objections/runs/004/visits.jsonl) | 891 → 652 | −5.975 | 16 → 12 | 17 → 17 | 0 → 2 |
| [005](objections/runs/005/visits.jsonl) | 864 → 609 | −6.375 | 16 → 12 | 16 → 16 | 1 → 2 |

The registered paired estimate was **+0.685 G/visit** on negotiation (95% interval −0.940 to +2.420) and **−2.235** on objections (−5.000 to +0.265). Removing one opening pair at a time gave +0.142 to +1.195 and −2.826 to −1.405, respectively. The [paired calculation](../analyze.py) resamples 20 shared-opening pairs per cohort 10,000 times with seed 101. Each draw keeps both profiles, both sellers and all repeats together. These intervals describe the synthetic buyer mix. Repeats are stochastic and matched by profile and round, with no shared random seed. Neither cohort measures unseen customers.

## Did the history get a chance to help?

X07 added 72,607 characters across 240 extraction calls in negotiation and 136,352 across 323 in objections. At least one extraction received history in 171 and 195 visits respectively. Excluding the final recorded move leaves 125 and 154 visits with a follow-up extraction before that move. This conservative proxy can omit a useful last reply at the turn limit. The elapsed times include subscription load and buyer responses.

In 62 matched negotiation visits neither seller processed a follow-up before the final move. Those matches account for **+65 G of the +137 G**. The buyers and first-turn extractions can vary even with identical inputs. In the 117 matches where both sellers processed a follow-up the difference was +85 G. The remaining 21 contributed −13 G. On objections the equivalent groups contributed 0 G over 32 matches, −337 G over 143 and −110 G over 25. These are exploratory accounting checks. Group membership depends on how the conversation unfolded, so they cannot isolate a causal effect.

## What worked and what failed

- **Negotiation.** X07 earned two extra warranty sales (+110 G) and one extra flexible-delivery sale (+90 G). It lost one [gift sale](negotiation/runs/004/visits.jsonl#L38) because only the purchaser's experience was known. The other [unearned order](negotiation/runs/002/visits.jsonl#L49) exceeded the buyer's private premium limit. Both bookings followed the opening immediately.
- **Objections.** X07 gained one hypothetical-comparison sale (+90 G). Two [inspection bookings](objections/runs/002/visits.jsonl#L78) [in separate sweeps](objections/runs/005/visits.jsonl#L79) lacked a specific inventory disclosure (−180 G). The seller answered warranty and gave a generic unknown for inspection. Five X07 and three control bookings missed the distinction between what Willow and Alder are for (−110 G). Compare [an explicit catalogue mapping](objections/runs/003/visits.jsonl#L30) with [prices and a touring recommendation alone](objections/runs/003/visits.jsonl#L31).
- **Revisions.** In [one X07 visit](objections/runs/004/visits.jsonl#L38), the buyer said approval was pending. The shop repeated its old quote and the buyer booked before receiving approval. The grade is zero. In [another](objections/runs/004/visits.jsonl#L34), a switch from racing to touring set and cleared both use and budget. That counts as one failed visit. History alone cannot enforce consistent updates.
- **Errors.** Five visits failed validation. Three other subscription turns did not complete, on the [negotiation control](negotiation/runs/005/visits.jsonl#L70), [objections control](objections/runs/001/visits.jsonl#L58) and [X07 buyer](objections/runs/002/visits.jsonl#L53). All eight remained at zero. No visit was replaced.

## How much did grading matter?

The frozen reviewers received each distinct transcript, private criterion and handbook without strategy, extraction or timing. Exact duplicates share a grade. There were 282 unique negotiation inputs and 384 objections inputs. The logs retain 1 and 14 rejected review attempts respectively. One buyer transport failure repeatedly received an invalid final-turn citation. A labeled manual resolution preserves the failure with zero credit.

The [evidence screen](audit.py) checks for missing or overlooked disclosures. It flags cases for inspection and never changes a score. A second read covered disputed outcomes, changed bookings and exceptions. Digest-level amendments touched 24 negotiation and 44 objections reviews, including citation and farewell fixes. Original reasons remain available. The frozen order checkers still determine credit. The second read was manual and was not independently blinded.

| Earned G before → after adjudication | Control | X07 | Change in X07 minus control, per visit |
| --- | ---: | ---: | ---: |
| Negotiation | 4,698 → 4,728 | 4,955 → 4,865 | +1.285 → +0.685 |
| Objections | 4,032 → 4,337 | 4,000 → 3,890 | −0.160 → −2.235 |

The size of the objections gap is sensitive to grading. For example, the original judge missed [warranty on turn two and inventory on turn three](objections/runs/002/visits.jsonl#L79). It also credited [a price comparison without both use cases](objections/runs/003/visits.jsonl#L31). Requiring the same evidence across sellers matters. Neither read supports promotion. The intervals above condition on the adjudicated grades and do not include reviewer uncertainty.

**Next test.** Start from answer-first. Test whether explicitly answering each unresolved part of a buyer's question before repeating an offer improves earned value. Check the distinction between use cases and between inspection, stock and warranty with matched positive and negative examples first. Keep X07 separate so the next result can be attributed to one change.

## Evidence and reproduction

| Cohort | Conversations | Scores and uncertainty | Grade history |
| --- | --- | --- | --- |
| Negotiation | [Every buyer and round](negotiation/SCORECARD.md) | [Scores](negotiation/scores.jsonl) · [Summary](negotiation/summary.json) | [Reviews](negotiation/reviews.jsonl) · [Flags](negotiation/audit.json) · [Corrections](negotiation/adjudication.json) |
| Objections | [Every buyer and round](objections/SCORECARD.md) | [Scores](objections/scores.jsonl) · [Summary](objections/summary.json) | [Reviews](objections/reviews.jsonl) · [Flags](objections/audit.json) · [Corrections](objections/adjudication.json) |

[Rebuild offline](../README.md#x07--structured-conversation-memory) · [Replay and analysis](analyze.py) · [Experiment ledger](../../reports/experiments.jsonl). Each score carries its trial, receipt line, transcript digest, original outcome and value, final grade and memory exposure. The ledger stores one row per cohort under X07. Keep them separate in trend charts.
