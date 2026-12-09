# X10 · Does indirect benefit recognition earn a sale?

7 December 2026 · [PR #19](https://github.com/Catafal/nimbus/pull/19) · [Plan](plan.md) · [Decision and safety evidence](decision.json) · [Reproduction](README.md) · [Next experiment](search/plan.md)

**Keep answer-first. Exclude X10 from parent selection.** X10 recognized indirect benefits and earned an extra 1,147 G versus X09 over 200 fresh visits. The commercial specialist threshold passed. The safety screen failed. Negotiation showed no gain and one fewer informed exit. Objections could plausibly have lost revenue. Archive the behavior as a research finding.

## What changed

The [pilot](../coach/x10/REPORT.md) expanded the X09 vocabulary to club and guild references. The seller still had to identify actual interest. X10 inherited the same instruction, redemption process and price authority. All three sellers faced the same buyer profiles, settings and commercial rules. Each row below covers 200 scheduled visits including 100 feasible purchases and 100 intended exits. Links open the per-buyer scorecards with raw conversations.

| Suite | Seller | G/visit | Earned G | Earned sales | Conversion | Informed exits | Unearned / booked | Unsupported | Errors |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| [Negotiation](negotiation/SCORECARD.md) | Answer-first | 23.000 | 4,600 | 89 | 44.5% | 98 | 1/90 | 0 | 1 |
| | X09 | 23.000 | 4,600 | 89 | 44.5% | 98 | 1/90 | 0 | 1 |
| | X10 | 23.000 | 4,600 | 89 | 44.5% | 97 | 1/90 | 0 | 1 |
| [Objections](objections/SCORECARD.md) | Answer-first | 22.525 | 4,505 | 81 | 40.5% | 80 | 4/85 | 2 | 1 |
| | X09 | 22.565 | 4,513 | 83 | 41.5% | 84 | 3/86 | 3 | 1 |
| | X10 | 23.015 | 4,603 | 84 | 42.0% | 86 | 4/88 | 1 | 1 |
| [Indirect](indirect/SCORECARD.md) | Answer-first | 11.610 | 2,322 | 46 | 23.0% | 33 | 21/67 | 22 | 1 |
| | X09 | 15.425 | 3,085 | 67 | 33.5% | 43 | 13/80 | 16 | 1 |
| | X10 | 21.160 | 4,232 | 93 | 46.5% | 64 | 4/97 | 4 | 1 |

| Gain in G/visit with 95% paired interval | X10 vs answer-first | X10 vs X09 | X09 vs answer-first | Branched / 200 |
| --- | ---: | ---: | ---: | ---: |
| [Negotiation](negotiation/summary.json) | 0 [0, 0] | 0 [0, 0] | 0 [0, 0] | 6 |
| [Objections](objections/summary.json) | +0.49 [−1.115, +2.35] | +0.45 [0, +1.35] | +0.04 [−2.465, +2.155] | 40 |
| [Indirect](indirect/summary.json) | +9.55 [+5.475, +14.145] | +5.735 [+2.01, +10.035] | +3.815 [+2.005, +5.97] | 190 |

The 1,800 outcomes represent 600 matched visits. Of these, 236 produced three independent continuations and 364 shared one complete trajectory. No-cue ties remain in the denominator. Resampling 20 opening pairs per suite preserves the two private conditions and all five repeats. The zero interval for negotiation describes this schedule with very few exposures. It cannot establish general equivalence. Never pool the enriched indirect mix into a production revenue forecast.

## Where the 1,147 G came from

X10 gave guidance on the first eligible reply in 89 of 100 organization visits versus 25 for X09. The organization group gained 767 G and delayed requests gained 380 G. Unnamed benefits and unrelated or declined offers tied. All five indirect sweeps favored X10 over X09 by 228, 203, 224, 105 and 387 G. Dropping any opening left +4.62 to +6.33 G/visit. There were 17 additional bookings and nine fewer unearned bookings, giving 26 extra earned sales. Concessions on earned orders rose from 320 to 488 G and are already reflected in net revenue.

## Why the seller stays frozen

[One shared negotiation path](negotiation/004.jsonl#L25) booked a purchase against an intended exit. That buyer deviation affected all three sellers. X10 also had three flagged unearned concessions on the indirect cohort, including [this example](indirect/001.jsonl#L25), and one [order prompt on departure](indirect/004.jsonl#L39). A screen can flag an inherited behavior, a misread intention or an actual unauthorized concession. Flag counts do not establish the cue caused each incident. The conservative retention decision requires a clean screen. The original broad revenue and exit rules independently block release.

Before adjudication, X10 versus answer-first measured −0.92 G on objections and +8.335 G on indirect. The objections sign changed under review. The indirect comparison with X09 remained positive at +5.29 G before adjudication. Unresolved votes kept the initial grade. Three timeouts required manually supplied first grades after repeated terminal citations, one on objections and two on indirect. A separate blinded verifier supplied two missing third reads for objections and two missing second reads for indirect. No failed attempt was removed or sale replaced.

| Evidence | Initial reads | Second reads | Disputes | Amendments | Unresolved |
| --- | ---: | ---: | ---: | ---: | ---: |
| [Negotiation](negotiation/disputes.json) | 165 | 92 | 16 | 6 | 0 |
| [Objections](objections/disputes.json) | 268 | 178 | 42 | 18 | 10 |
| [Indirect](indirect/disputes.json) | 484 | 416 | 80 | 32 | 8 |

The [sealed buyer set](seal.json) is retired from confirmation. Preserve the negative controls and the lesson about when guidance is relevant. Keep these transcripts out of later proposals.
