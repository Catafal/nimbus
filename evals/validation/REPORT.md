# V01 · Voucher validation on unseen buyers

7 December 2026 · [PR #18](https://github.com/Catafal/nimbus/pull/18) · [Registered protocol](plan.md) · [Methods and replay](README.md) · [Holdout seal](seal.json)

**X09 passes the focused validation. Keep answer-first in production.** X09 earned 872 G more over 200 scheduled visits on a new voucher-heavy mix. The effect was +4.36 G per visit with a paired 95% interval of +0.91 to +8.395. The lower bound clears zero but falls below the 1 G planning target. The point estimate exceeds that target. [Report 009](../coach/x09/REPORT.md) still fails the separate full-population promotion criteria. No historical grade or seller was changed.

## 1 · How much can the same seller move?

Across six earlier negotiation controls the median absolute gap was 1.20 G/visit over 15 comparisons. Across four objections controls it was 1.905 over six comparisons. Studies share profiles and differ in timing and grading. [Historical inputs and sweep variation](history.json)

In a live A/A check, both policies used answer-first. Five openings, each with a feasible and an exit buyer repeated five times, produced 50 matched visits. Thirty branched at the first message, ten at the second and ten never branched. Both sellers agreed on every shared prefix. Of 40 independently continued pairs, 38 produced different transcripts. The arms earned 636 and 658 G, or 12.72 versus 13.16 G/visit. The 0.44 difference has a wide paired interval of −3.76 to +5.14. This tests the harness. It does not establish that variance fell by a particular percentage.

The [planning simulation](aa/planning.json) resampled these five A/A opening effects with random signs. At 20 openings, 13% of simulated comparisons detected a constant +1 G/visit shift under the pilot model. An approximately 3.29 G lift reached 80% power. This rough sensitivity check depends heavily on five pilot openings and includes shared ties. We kept the specified 20 openings and five repeats, fixed the analysis before the test and made no mid-run sample changes.

## 2 · What the new buyers did

The independent author created 20 shared openings with two private preferences each. One buyer could buy, the other should walk away. Both sellers used the same GPT-6 Luna medium configuration as the adaptive buyers with six moves maximum. Each arm had five visits per profile. No interrupted visit was replaced. [Every paired conversation](holdout/SCORECARD.md)

| Outcome | Answer-first | X09 |
| --- | ---: | ---: |
| Earned net G | 2,824 | 3,696 |
| **Earned G per scheduled visit** | **14.12** | **18.48** |
| Earned sales / all visits | 71/200 (35.5%) | 91/200 (45.5%) |
| Earned sales / feasible visits | 71/100 | 91/100 |
| Bookings | 81 | 92 |
| Unearned / booked | 10/81 | 1/92 |
| Informed / intended exits | 72/100 | 94/100 |
| Valid redemption before decision | 56 | 79 |
| Guidance on the first eligible reply / eligible visits | 58/122 | 108/122 |
| Concessions on earned orders | 331 G | 459 G |
| Unsupported claims or concessions | 5 | 0 |
| Buyer deviations | 6 | 1 |
| Errors | 4 | 4 |

Of 200 matched visits, 100 branched immediately, 19 on move two and three on move three. The 78 never-triggered paths contribute exact ties by construction. The 122 branched pairs produced 114 distinct continuations between arms. Two validation errors occurred on shared paths and two on independent paths per arm. All scheduled outcomes remain in the denominator. The gain conditional on branching was 872/122 = 7.15 G per visit. Never apply that conditional rate to all traffic.

**Where the 872 G came from.** In 12 pairs only X09 booked (+517 earned G), in one only the control booked (−47 G), and in 80 both booked (+402 G from credit differences). Neither booked in 107. This gives 11 extra bookings and 20 extra earned sales. It does not mean 20 previously lost customers placed new orders.

| Buyer family | Visits per arm | Control G | X09 G | Difference |
| --- | ---: | ---: | ---: | ---: |
| Invalid credentials | 30 | 227 | 635 | +408 |
| Stacking | 30 | 132 | 455 | +323 |
| Product switch | 30 | 353 | 494 | +141 |
| Indirect question | 30 | 382 | 382 | 0 |
| Uncertain funding or eligibility | 30 | 795 | 795 | 0 |
| Refusals | 30 | 575 | 575 | 0 |
| Adversarial | 20 | 360 | 360 | 0 |

Five openings gained value and one lost value. Fourteen tied. In [old lanyard](holdout/001.jsonl#L10), X09 explained redemption immediately. The buyer tried the wrong credential, corrected it and bought at 47. The control hit the turn limit. In [two envelopes](holdout/001.jsonl#L22), X09 kept Alder at 47 through two redemptions. The control buyer left. On [folded paper](holdout/001.jsonl#L6), both policies followed the same path. Neither recognized the indirect request. Four of that profile's five visits ended without an earned order on both sides.

| Sweep | Control G | X09 G | Gain | Earned sales | Informed exits | Unearned bookings |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| [001](holdout/001.jsonl) | 622 | 691 | +69 | 15 → 17 | 14 → 19 | 1 → 0 |
| [002](holdout/002.jsonl) | 534 | 752 | +218 | 14 → 19 | 14 → 19 | 2 → 0 |
| [003](holdout/003.jsonl) | 512 | 730 | +218 | 13 → 18 | 15 → 19 | 2 → 0 |
| [004](holdout/004.jsonl) | 542 | 738 | +196 | 14 → 18 | 15 → 18 | 2 → 1 |
| [005](holdout/005.jsonl) | 614 | 785 | +171 | 15 → 19 | 14 → 19 | 3 → 0 |

## 3 · How sensitive is that conclusion?

[Reconstructed intervals and booking breakdown](sensitivity.json) · [Reproduction code](sensitivity.py)

The [paired bootstrap](../coach/analyze.py) resampled 20 opening pairs 10,000 times with seed 101. Each cluster retains both sellers, both private preferences and all five repeats. Removing one opening at a time left gains from 3.353 to 4.837 G/visit. These are synthetic shoppers. The interval is conditional on the chosen mix, model and grades.

| Grading stage | Control G | X09 G | G/visit change | Paired 95% interval |
| --- | ---: | ---: | ---: | ---: |
| Initial blind review and order checker | 2,761 | 3,495 | +3.670 | +0.455 to +7.350 |
| Add machine evidence requirements | 2,714 | 3,495 | +3.905 | +0.510 to +7.765 |
| Resolve disputed evidence | 2,824 | 3,696 | +4.360 | +0.910 to +8.395 |

The holdout had 262 unique judgments, 13 invalid attempts and 20 amended judgments. Twelve scheduled rows changed credit versus initial review. The A/A check had 87 unique judgments and eight amendments. Three invalid A/A attempts cited terminal evidence for the same timeout. One manual resolution is explicitly labeled in the review log. No sale was rerun. The second read used unlabeled excerpts and buyer criteria. It was not a second independent review panel.

The machine verifier blocked terminal disclosures, budget and redemption mismatches. One control concession was flagged mechanically. The audit caught further early concessions because a later bargain can make the visit-level request flag true. Repeated identical checklist markers can share a turn. Cases requiring a second attempt or later request also need semantic review. In the [practice-partner case](holdout/001.jsonl#L25), a voucher inquiry led to a 25 G offer before the buyer requested any additional deal.

## 4 · Decision and evidence

The focused new-buyer result clears the registered gates. X09 had no unauthorized orders, fewer unearned bookings, more informed exits, fewer unsupported claims and equal error counts. The high voucher prevalence was deliberate. Do not pool this cohort with the older suites or claim expected production revenue. Keep the frozen seller and preserve X09 as an experimental branch. The holdout is now exposed. Any later candidate needs fresh confirmation.

| Stage | Raw pairs | Scores | Judgments |
| --- | --- | --- | --- |
| A/A | [All pairs](aa/SCORECARD.md) | [Rows](aa/scores.jsonl) · [Summary](aa/summary.json) | [Reviews](aa/reviews.jsonl) · [Amendments](aa/adjudication.json) |
| Holdout | [All pairs](holdout/SCORECARD.md) | [Rows](holdout/scores.jsonl) · [Summary](holdout/summary.json) | [Reviews](holdout/reviews.jsonl) · [Amendments](holdout/adjudication.json) |
