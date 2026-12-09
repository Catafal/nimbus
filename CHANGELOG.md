# Changelog

I chose which seller changes to test, which evidence justified a release, and when to stop. The entries below record the implementation and results. [My decisions](docs/decisions.md)

## Unreleased

- Tested one checkout reminder per pause across 600 development visits. Repeated invitations fell to zero. G02 earned 3.92 more Galleons per visit than answer-first. [V10](evals/quiet_pause/REPORT.md) · [PR #31](https://github.com/Catafal/nimbus/pull/31)

- Compared both sellers on the repaired checkout across 600 development visits. G02 earned 3.77 G more per visit. Repeated checkout reminders and evaluation failures held up confirmation. [V09](evals/repair_comparison/REPORT.md) · [PR #30](https://github.com/Catafal/nimbus/pull/30)

- Traced both V08 release failures and tested shared checkout and extraction repairs on fresh development buyers. [Investigation and receipts](evals/repair/REPORT.md) · [PR #29](https://github.com/Catafal/nimbus/pull/29)

- Confirmed a commercial improvement for frozen G02 over 64 fresh contexts. I retained answer-first after two release checks failed. [V08](evals/confirm/REPORT.md) · [PR #28](https://github.com/Catafal/nimbus/pull/28)

- Added buyer-only intent evidence and completed 900 development and 300 validation conversations. I retained answer-first. [V07](evals/intent/REPORT.md) · [PR #27](https://github.com/Catafal/nimbus/pull/27)

- Completed 900 fresh development conversations. I kept answer-first and all validation buyers unused. [V06](evals/repeat/REPORT.md) · [PR #26](https://github.com/Catafal/nimbus/pull/26)

- Checked complete seller replies against approved shop language and transaction state. Replayed V02–V05 and documented the G01/G02 tie. [Report](evals/claims/REPORT.md) · [PR #25](https://github.com/Catafal/nimbus/pull/25)

- Required transaction evidence for buyer vetoes in the new paired grader. Replayed V02–V05 and retained answer-first. [Report](evals/veto/REPORT.md) · [PR #24](https://github.com/Catafal/nimbus/pull/24)

- Separated 150 shoppers by purchasing context. Ran paired calibration, one-use P05 confirmation and one development generation. I kept answer-first. [PR #23](https://github.com/Catafal/nimbus/pull/23) · [V05](evals/generalization/REPORT.md)

- Tested six buyer motivations, held quotes fixed in first-decision checks and clarified rental costs in a separate study. I kept both sellers frozen. [V04](evals/motivations/REPORT.md) · [PR #22](https://github.com/Catafal/nimbus/pull/22)

- Repeated all 180 visits with zero provider failures. Added a decision history, per-clause review and an independent audit of the registered scores. I kept search paused. [PR #21](https://github.com/Catafal/nimbus/pull/21) · [V03](evals/replication/REPORT.md)

- Froze P05 as a research reference. Audited confirmation grades and tested buyer sensitivity against an offer-only control. I kept answer-first. [PR #20](https://github.com/Catafal/nimbus/pull/20) · [V02](evals/sensitivity/REPORT.md)

- Tested indirect benefit guidance and comparison coaching. Recorded three generations, the serial control and a separate confirmation. I kept answer-first. [PR #19](https://github.com/Catafal/nimbus/pull/19) · [X10](evals/evolution/REPORT.md) · [X11–X13](evals/evolution/search/REPORT.md)

- Added shared conversation branching, a live A/A calibration and a sealed 40-profile test. X09 passed on voucher buyers. The X10 indirect-benefit pilot passed 12/12 probes. I kept production frozen. [PR #18](https://github.com/Catafal/nimbus/pull/18) · [Validation](evals/validation/REPORT.md) · [Pilot](evals/coach/x10/REPORT.md)

- Tested X09 voucher guidance in 800 paired visits plus 16 probes. Target sales rose from seven to ten. I kept answer-first after the full-cohort comparison. [PR #17](https://github.com/Catafal/nimbus/pull/17) · [Report 009](evals/coach/x09/REPORT.md)

- Added a reproducible offline analysis of archived sales through X08. It separates missed orders from unearned bookings and links each feasible miss to an earned example. [PR #16](https://github.com/Catafal/nimbus/pull/16) · [Findings](evals/analyst/REPORT.md)

- Tested one question-routing instruction from the Hormozi research in 800 adaptive conversations and 16 separate wording checks. I kept the incumbent. [PR #15](https://github.com/Catafal/nimbus/pull/15) · [Report 008](evals/coach/x08/REPORT.md)

- Tested visit-local memory on 800 adaptive visits with a concurrent control. Added offline replay and linked both scorecards. I kept the production seller unchanged. [PR #14](https://github.com/Catafal/nimbus/pull/14) · [Report 007](evals/coach/x07/REPORT.md)

- Added a second 40-buyer adaptive cohort and a five-sweep baseline on frozen answer-first. [PR #13](https://github.com/Catafal/nimbus/pull/13) · [Report 006](evals/objections/REPORT.md)

- Tested a field-revision instruction on 400 fresh visits and 32 wording probes. Recorded the loss, preserved the frozen seller and added checks for contradictory updates. [PR #12](https://github.com/Catafal/nimbus/pull/12) · [Report 005](evals/coach/x06/REPORT.md)

- Documented the sales research and GEPA experiment design. [PR #10](https://github.com/Catafal/nimbus/pull/10)
- Added an offline sales coach, a paired comparison and a [machine-readable experiment history](evals/reports/experiments.jsonl). The live seller is unchanged. [PR #11](https://github.com/Catafal/nimbus/pull/11) · [X01](evals/coach/x01/REPORT.md)

- Added a repo guide, agent setup reference, report index and issue-linked roadmap.

## 2026-12-05

- Merged the answer-first seller and preserved its catalogue-only reference. [PR #8](https://github.com/Catafal/nimbus/pull/8) · [Report 002](evals/clients/reports/002-question-first.md)
- Added request-only lesson pricing, a redeemable guild voucher and an excluded racing model. The new benchmark measures earned net Galleons and reviews ten additional negotiation clients. [PR #9](https://github.com/Catafal/nimbus/pull/9) · [Report 003](evals/negotiation/reports/003-discount-base.md)

- Established the five-sweep baseline for 30 adaptive clients and published its per-client decision ledger. [PR #5](https://github.com/Catafal/nimbus/pull/5) · [Report 001](evals/clients/reports/001-frozen-baseline.md)
- Tested a truthful returns disclosure in a two-persona evaluation control and published the transcripts. [PR #4](https://github.com/Catafal/nimbus/pull/4) · [Pilot report](evals/adaptive/README.md#first-measured-result)
- Added matched purchase and customer-question cases, reserve riders and calibrated review of answers and prices. [PR #3](https://github.com/Catafal/nimbus/pull/3) · [Challenge scorecard](evals/challenge/results/README.md)
- Added the first 13 labelled rider journeys, offline replay and subscription results. [PR #2](https://github.com/Catafal/nimbus/pull/2) · [First scorecard](evals/results/README.md)
- Froze the terminal clerk, catalogue, pricing and simulated order rules, with subscription and API providers. [PR #1](https://github.com/Catafal/nimbus/pull/1) · [`baseline-v1`](https://github.com/Catafal/nimbus/tree/baseline-v1)
