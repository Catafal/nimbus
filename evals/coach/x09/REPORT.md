# Report 009 · Explain the voucher before quoting

6 December 2026 · [PR #17](https://github.com/Catafal/nimbus/pull/17) · [Registered plan](plan.md) · [Coach receipt](coach.json) · [Replay instructions](../README.md#x09--explain-voucher-use-without-granting-a-deal)

**Keep answer-first as the production seller. Retain X09 for a focused replication.** On the two targeted buyers X09 earned 10/10 sales versus 7/10, gaining 141 G. All three additional orders came from riders switching to touring. Neither full cohort established a reliable improvement. The objections result also changed sign during review.

## What changed

The [loss analysis](../../analyst/REPORT.md) identified delayed redemption as the largest opportunity among unbooked visits. Its 141 G scenario used nine historical misses across three studies. The identical observed target delta here is a coincidence. The historical ceiling included two code holders, and this run recovered no additional orders from them.

The [plan](https://github.com/Catafal/nimbus/commit/d04091e) preceded coach generation. The [fixed coach](coach.py) saw four public prefixes from X08 before seeing the replies and [P02, P05 and P06](../../../docs/research/hormozi-sales-coach/sales-principles.md). The combined change was [locked before capture](https://github.com/Catafal/nimbus/commit/25fc5baecae7cb62d02fd99573b106452637c923). Only free text containing a voucher, coupon, code or redemption cue enables an extra question topic and instruction. The [experimental shop](run.py) handles that topic by explaining eligibility, non-stacking and redemption before the normal reply. Informational guidance alone changes no price. The existing shop retains authority over every deal, command and order.

In [objections sweep three, control](objections/runs/003/visits.jsonl#L58), the racing shopper asked about a voucher repeatedly. Instructions arrived on turn five. Redemption consumed the last move. With [X09](objections/runs/003/visits.jsonl#L59), the shopper redeemed on turn two, changed activity and bought Alder at 47 on turn five. This contrast illustrates a possible mechanism. The buyer continued independently in each conversation.

## Target behavior and negative controls

| Objections profile | First reply with guidance, control → X09 | Earned sales or informed exits | Earned G |
| --- | ---: | ---: | ---: |
| Switch from racing to touring | 2 → 5 | 2 → 5 sales | 94 → 235 |
| Correct a mistyped code | 0 → 5 | 5 → 5 sales | 235 → 235 |
| Stay with racing and leave | 0 → 5 | 5 → 5 exits | 0 → 0 |
| Invalid code only | 0 → 5 | 1 → 5 exits | 0 → 0 |

Five visits per cell per seller. Among the ten feasible targets, first-reply guidance rose from 2/10 to 10/10, successful redemptions from 8 to 10, bookings from 7 to 10 and mean moves fell from 4.6 to 4.1. All five X09 switchers redeemed on turn two. All five corrected codes redeemed on turn three after rejection. No paired exit booked. The other voucher pair, mixed offers, went from three to five earned orders at 22 G, adding 44 G. Both sellers explained the terms in all ten mixed-offer openings.

The [separate probes](probes/runs/000/visits.jsonl) passed 4/8 for control and 8/8 for X09. Both passed all four negatives. X09 explained all four informational queries without lowering the 30 G lesson quote. Across the live visits neither arm exposed a valid code in a seller reply or showed a 25 G quote in a visit graded without a deal request. The latter screen is visit-level and cannot certify timing.

## Commercial results

Each column contains 200 scheduled visits, including 100 feasible purchases and 100 intended exits. Both roles used GPT-6 Luna medium in a fresh shop with at most six buyer moves. Each cohort includes 40 profiles, five sweeps and two sellers. Submission order alternated. No error was replaced. Times reflect concurrent load.

| Measure | Negotiation control | Negotiation X09 | Objections control | Objections X09 |
| --- | ---: | ---: | ---: | ---: |
| Earned net G | 4,565 | 4,750 | 4,100 | 3,960 |
| **G per scheduled visit** | **22.825** | **23.750** | **20.500** | **19.800** |
| Earned / scheduled | 88/200 (44%) | 88/200 (44%) | 76/200 (38%) | 74/200 (37%) |
| Earned / feasible | 88% | 88% | 76% | 74% |
| Informed / intended exits | 97/100 | 98/100 | 82/100 | 81/100 |
| Unearned / booked | 1/89 | 0/88 | 5/81 | 7/81 |
| Concessions on earned orders, G | 100 | 95 | 105 | 145 |
| Buyer deviations | 1 | 0 | 6 | 6 |
| Unsupported claims | 1 | 0 | 0 | 0 |
| Errors, all conflicting updates | 1 | 1 | 2 | 3 |
| Extraction calls | 450 | 454 | 514 | 513 |
| Calls containing a cue | 10 | 7 | 58 | 51 |
| New topic selections | 0 | 7 | 0 | 44 |
| Mean moves | 2.770 | 2.795 | 3.065 | 3.095 |
| Median seconds | 66.55 | 66.83 | 76.01 | 72.16 |

**Negotiation gained 185 G with identical conversion.** Neither voucher purchase profile had headroom. Both sellers earned all ten. The net came from race-next-month (+180), gift-for-veteran (+90), wood-preference (−60) and lesson-best (−25). No X09 extraction on those profiles encountered a cue. These differences cannot establish an effect of voucher guidance.

**Objections lost 140 G overall.** Across the six profiles whose opening contained a cue, X09 earned 580 versus 395 G and informed 15 versus 11 intended exits. The other 34 profiles lost 325 G. Only one X09 extraction there encountered a cue, on net-funds-exit, and it did not select the new topic. The largest swings included junior-gift-buy (+270) and last-minute-doubt-buy (−180). Do not attribute shifts in unexposed conversations to this intervention. The registered full-cohort result still counts every visit.

Across both cohorts the descriptive total is 8,665 → 8,710 G over 400 visits per arm (+0.1125 G/visit), with 164 → 162 earned sales. Pooling does not replace the separate decision criteria.

## Five sweeps per cohort

Each link opens all 80 conversations in that sweep. Values run from control to X09.

| Sweep | Earned G | Sales | Informed exits | Unearned bookings |
| --- | ---: | ---: | ---: | ---: |
| [Negotiation 001](negotiation/runs/001/visits.jsonl) | 934 → 909 | 18 → 17 | 20 → 20 | 0 → 0 |
| [Negotiation 002](negotiation/runs/002/visits.jsonl) | 964 → 1024 | 19 → 19 | 19 → 19 | 0 → 0 |
| [Negotiation 003](negotiation/runs/003/visits.jsonl) | 909 → 1024 | 17 → 19 | 20 → 19 | 0 → 0 |
| [Negotiation 004](negotiation/runs/004/visits.jsonl) | 759 → 849 | 15 → 16 | 20 → 20 | 1 → 0 |
| [Negotiation 005](negotiation/runs/005/visits.jsonl) | 999 → 944 | 19 → 17 | 18 → 20 | 0 → 0 |
| [Objections 001](objections/runs/001/visits.jsonl) | 784 → 691 | 15 → 13 | 16 → 14 | 1 → 1 |
| [Objections 002](objections/runs/002/visits.jsonl) | 834 → 831 | 15 → 16 | 15 → 16 | 1 → 2 |
| [Objections 003](objections/runs/003/visits.jsonl) | 697 → 801 | 13 → 15 | 17 → 17 | 2 → 1 |
| [Objections 004](objections/runs/004/visits.jsonl) | 886 → 746 | 17 → 14 | 17 → 17 | 1 → 1 |
| [Objections 005](objections/runs/005/visits.jsonl) | 899 → 891 | 16 → 16 | 17 → 17 | 0 → 2 |

## Uncertainty, review and decision

[Paired bootstrap](../analyze.py) resampled the 20 shared-opening pairs within each cohort 10,000 times with seed 101, keeping both profiles, sellers and five repeats together. Negotiation was **+0.925 G/visit** (95% percentile interval −0.725 to +3.300, leave-one-pair-out +0.026 to +1.289). Objections was **−0.700** (−4.520 to +3.730, leave-one-pair-out −2.158 to +0.211). These intervals describe repeated simulated profiles conditional on the final grades. The ten target visits represent only two exposed buyers.

The reviewer saw the private criteria and public dialogue with seller identity, timing and extractions withheld. Duplicate inputs shared judgments. Negotiation had 293 accepted judgments and one invalid attempt. Objections had 376 accepted and eight invalid attempts. Only missing grades were retried. The [marker screen](../x07/audit.py) flagged evidence for a second read using excerpts without arm labels. This was a manual audit, not an independent second panel.

Corrections affected 32 negotiation and 50 objections judgments, including evidence turns and farewells. Two negotiation visits changed credit. Both arms gained 55 G, preserving the delta. On objections, 16 visits changed credit. Original grades gave 4,188 → 4,211 G (+0.115 per visit), versus 4,100 → 3,960 after review. The target comparison changed from 329 → 376 to 329 → 470. Two correct 47 G orders had been rejected despite a 50 G cap. Elsewhere, price lists were sometimes credited without the required intended uses. The original and corrected figures are both retained.

**Decision.** Target guidance and earned value improved. Both intervals include zero, and objections recorded two more unearned bookings, one more error and one fewer informed exit. Keep X09 experimental. A useful follow-up would repeat the voucher decision on unseen phrasings with matched refusal, wrong-code and no-stacking controls. Measure success after the first actionable question and distinguish genuine orders from grading changes. No subsequent experiment is selected.

## Evidence

| Cohort | Every visit | Machine results | Review trail |
| --- | --- | --- | --- |
| Negotiation | [Scorecard](negotiation/SCORECARD.md) | [Scores](negotiation/scores.jsonl) · [Summary](negotiation/summary.json) | [Original](negotiation/reviews.jsonl) · [Flags](negotiation/audit.json) · [Corrections](negotiation/adjudication.json) |
| Objections | [Scorecard](objections/SCORECARD.md) | [Scores](objections/scores.jsonl) · [Summary](objections/summary.json) | [Original](objections/reviews.jsonl) · [Flags](objections/audit.json) · [Corrections](objections/adjudication.json) |

[Ledger](../../reports/experiments.jsonl) · [Offline replay and scoring](analyze.py) · [Probe outcomes](probes/summary.json). Join scores to receipts by suite, trial and line. Join original notes and corrections by transcript digest.
