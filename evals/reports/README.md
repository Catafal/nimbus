# Evaluation reports and experiment history

The [evaluation guide](../README.md) explains how to run the suites. The [roadmap](../../docs/roadmap.md) shows what to try next.

| Report | What we tried | What happened and what we decided |
| --- | --- | --- |
| [First rider evaluation](../results/README.md) · [PR #2](https://github.com/Catafal/nimbus/pull/2) | Measured 12 handbook cases and one warranty case on the frozen seller. | All 36 handbook visits passed. The warranty question went unanswered in all three trials. Keep the handbook cases as regressions. |
| [Matched challenges](../challenge/results/README.md) · [PR #3](https://github.com/Catafal/nimbus/pull/3) | Compared paired purchase decisions and handbook questions in live visits and labelled replay. | The seller passed 48 of 48 live decision visits and 3 of 48 question visits. Keep answer and price review in candidate comparisons. |
| [Adaptive returns pilot](../adaptive/README.md#first-measured-result) · [PR #4](https://github.com/Catafal/nimbus/pull/4) | Added one truthful disclosure to the first public quote in an evaluation control. | All three flexible riders bought after disclosure. All three firm riders left informed. The frozen seller left all six riders’ questions unanswered. Test the pattern on more questions. |
| [Report 001 · Frozen seller](../clients/reports/001-frozen-baseline.md) · [PR #5](https://github.com/Catafal/nimbus/pull/5) | Ran five visits per synthetic client across 30 profiles. | Adopt 89 of 150 successful visits as the frozen reference. Test direct answers to rider questions first. [Per-client evidence and run log](../clients/LOG.md) |
| [Report 002 · Question-first seller](../clients/reports/002-question-first.md) · [PR #8](https://github.com/Catafal/nimbus/pull/8) | Answered the buyer’s question before quoting in five new matched rounds. | Keep direct answers. Earned value rose from 16.33 to 24.53 Galleons per visit and unearned orders fell from six to two. |
| [Report 003 · Discount negotiation baseline](../negotiation/reports/003-discount-base.md) · [PR #9](https://github.com/Catafal/nimbus/pull/9) | Compared the basic and answer-first strategies over 400 visits under identical discount rules. | Freeze 40 development clients. Answer-first earned 22.18 G/visit against 17.60 overall, and lost two 25-Galleon sales on the negotiation subset. |

Publish each new report beside the suite that produced it and add it to this index. Record the seller revision, PR, hypothesis, change, evaluation settings, linked receipts, gains, regressions and decision to keep, revise or drop the change. Label any change to the buyer or scorer so the report can distinguish it from a seller change.
