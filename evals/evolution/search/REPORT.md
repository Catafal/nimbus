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
