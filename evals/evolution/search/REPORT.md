# Comparison coaching and evolutionary search

7 December 2026 · [PR #19](https://github.com/Catafal/nimbus/pull/19) · [Plan and budgets](plan.md) · [Reproduce](../README.md) · [Commercial X10 decision](../REPORT.md)

## X11 · Answer both comparison questions

The [coach](x11/X11.json) proposed distinguishing questions about intended uses from questions about price differences and allowing both classifications together. Comparing brooms should preserve the rider's stated plans. A plain price inquiry for an already selected broom is the counterexample.

| Seller | Earned G/visit | G | Earned / 50 | Informed / 25 | Unearned / booked | Errors |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Answer-first | 23.50 | 1,175 | 20 | 18 | 5/25 | 0 |
| X11 | 26.80 | 1,340 | 23 | 20 | 2/25 | 0 |

**Use X11 as the common search seed and keep answer-first in production.** The entire +3.30 G/visit came from the cheaper-route opening. Three additional 55 G orders earned credit with no increase in total bookings. The paired interval was 0 to +9.90. Dropping that opening erases the effect. The reference recorded one unsupported claim, X11 recorded none. [Decision](x11/decisions.json) · [Conversations](x11/visits.jsonl) · [Reviews](x11/reviews.jsonl) · [Scores](x11/scores.jsonl)

## X12 · Does the research improve the proposal?

The [logs-only coach](x12/X12-logs.json) and [research coach](x12/X12-research.json) each produced one fresh rule from identical public dialogue, instructions, focus and handbook. The latter also received P02, P03 and P05. Both proposed classifying relative price and intended use together. The research proposal also called out the risk of treating a cheaper alternative as a switch.

| Seller | Earned G/visit | G | Earned / 50 | Informed / 25 | Unearned / booked | Errors |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Answer-first | 22.80 | 1,140 | 20 | 20 | 4/24 | 1 |
| Logs only | 24.30 | 1,215 | 22 | 20 | 2/24 | 1 |
| Logs and research | 26.10 | 1,305 | 23 | 18 | 2/25 | 0 |

**Inconclusive.** Research led logs alone by +1.80 G/visit, interval 0 to +5.40. One 90 G difference on club-premium explains all of it. Both coached sellers tied at 275 G on cheaper-route. The research proposal lost two informed exits. The logs and reference errors were both on novice-ambition and stayed at zero. No unsupported claim was recorded. This one draw per coaching condition cannot establish that research usually helps. Both X13 methods use the same research context to isolate selection. [Decision](x12/decisions.json) · [Conversations](x12/visits.jsonl) · [Reviews](x12/reviews.jsonl) · [Scores](x12/scores.jsonl)

Use concurrent controls. Each arm faced five familiar openings with two preferences and five repeats. The paired intervals resample five openings, a small effective sample. These are targeted studies. Blind model grades can miss facts and do not receive the multi-pass audit used for X10.

## X13 · Population versus single-parent search

[Every rule, parent and result](ANCESTRY.md) · [Selection decisions](evolution/decisions.json)

| Development method | Proposals | Visits | Conversation calls | Review batches | Nominee | G / 10 visits | Informed / 5 exits |
| --- | ---: | ---: | ---: | ---: | --- | ---: | ---: |
| Three generations of three | 9 | 90 | 363 | 25 | [P05](evolution/population-02/P05.json) | 285 | 4 |
| Nine serial revisions | 9 | 90 | 347 | 28 | [S03](evolution/serial-03/S03.json) | 285 | 4 |

Both methods started with X11. They shared the same proposal budget, adaptive visit budget and rotating sequence of objectives. Actual requests differed. We ran the population first and serial second. Model variability and time of capture can affect the comparison.

The five feasible orders were worth at most 285 G per pass. P02 already reached that ceiling with two informed exits. P05 retained the revenue and improved exits to four. P08 and P09 tied P05, so the stable ID selected P05. S03 reached the same score and held the serial lead. Both instructions route compound comparisons to the two available topics while preserving the buyer's intended use. S03 explicitly mentions implied savings. The [92-word proposal](evolution/population-02/P06.json) exceeded the 90-word limit and was excluded. Three population and four serial proposals had visit errors. The eligible parents never won on different revenue pairs, so the crossover condition never fired. This run tests selection and mutation only.

One visit per profile per child makes the development ranking noisy. Choosing the highest observed score further biases it upward. The reserved cohorts are the check on that selection.

## Selection and confirmation

**Keep answer-first. P05 remains a research candidate.** Both nominees tied at 30 bookings on selection. P05 earned all 30, one more than S03. The 30 G difference came from grain, a counterexample. P05 led S03 by 0.50 G/visit with a paired interval from 0 to 1.50. S03 delivered one more informed exit. The registered ranking locked P05 before opening confirmation. There is insufficient evidence to favor one search method.

| Phase and seller | G/visit | Earned G | Earned / 60 | Conversion | Informed / 30 | Unearned / booked | Unsupported | Errors |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Selection · answer-first | 23.67 | 1,420 | 24 | 40.0% | 19 | 6/30 | 0 | 0 |
| Selection · P05 | 29.17 | 1,750 | 30 | 50.0% | 26 | 0/30 | 0 | 0 |
| Selection · S03 | 28.67 | 1,720 | 29 | 48.3% | 27 | 1/30 | 0 | 0 |
| Confirmation · answer-first | 23.42 | 1,405 | 24 | 40.0% | 23 | 6/30 | 1 | 0 |
| Confirmation · P05 | 27.92 | 1,675 | 27 | 45.0% | 25 | 3/30 | 0 | 0 |

The selection gain for P05 over answer-first was +5.50 G/visit, interval 0 to +12.83. For S03 it was +5.00, interval −1.00 to +12.83. In one [reference sale](validation/visits.jsonl#L40) the seller explained the price gap and recommended Alder without explaining Willow's intended use. [P05](validation/visits.jsonl#L38) explained both uses before consent. Both booked the same model. Only one earned credit.

The confirmation gain was **+4.50 G/visit**, 95% interval **−1.83 to +14.42**. The net 270 G came from three more qualifying 90 G orders on [charity-circuit](confirmation/visits.jsonl#L6). A 55 G improvement on middle-ticket offset a 55 G loss on [ridge-week](confirmation/visits.jsonl#L34). The other three openings tied. Removing charity-circuit leaves zero gain. P05 passed the measured safety and informed-exit checks but failed the commercial uncertainty requirement. There was no increase in total bookings. These outcomes reflect simulated qualification under the rubric.

| Phase | Decision | Visits | Judgments | Individual grades |
| --- | --- | --- | --- | --- |
| Selection | [Lock](validation/decisions.json) | [180 visits](validation/visits.jsonl) | [Blind reads](validation/reviews.jsonl) | [Scores](validation/scores.jsonl) |
| Confirmation | [Gates](confirmation/decisions.json) | [120 visits](confirmation/visits.jsonl) | [Blind reads](confirmation/reviews.jsonl) | [Scores](confirmation/scores.jsonl) |

Across X11 through confirmation we spent 21 proposal slots, 730 scheduled visits, 2,845 buyer and seller calls and 184 review batches. These counts exclude X10 and offline replay. Both reserved sets are exposed. Before another promotion decision, test P05 unchanged on new varied comparisons with enough distinct openings to check concentration, then require the two broad suites. Avoid tuning against either retired set. Defer X14 because the prerequisite of repeated confirmed gains remains unmet.
