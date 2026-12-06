# Report 008 · Answering compound buying questions

6 December 2026 · [PR #15](https://github.com/Catafal/nimbus/pull/15) · [Registered plan](plan.md) · [Review the coach's evidence and rule](coach.json)

**Keep frozen answer-first.** X08 answered both parts of the two target objections in 10/10 visits, up from 4/10. It earned 382 G more on objections, but 365 G came from those two exposed buyers. Negotiation lost 154 G and recorded four extra unearned bookings. Neither cohort's paired interval excludes zero.

| Measure | Negotiation control | Negotiation X08 | Objections control | Objections X08 |
| --- | ---: | ---: | ---: | ---: |
| Earned net G over 200 visits | 4,800 | 4,646 | 4,009 | 4,391 |
| **G per scheduled visit** | **24.000** | **23.230** | **20.045** | **21.955** |
| Earned sales / all visits | 91/200 (45.5%) | 88/200 (44%) | 74/200 (37%) | 80/200 (40%) |
| Earned sales / feasible visits | 91/100 | 88/100 | 74/100 | 80/100 |
| Informed exits / intended exits | 98/100 | 97/100 | 78/100 | 80/100 |
| Unearned bookings / all bookings | 1/92 | 5/93 | 11/85 | 4/84 |
| Concessions on earned orders | 100 G | 79 G | 121 G | 129 G |
| Unsupported fit claims | 1 | 0 | 0 | 2 |
| Buyer deviations | 3 | 7 | 7 | 11 |
| Errors, all conflicting field updates | 1 | 0 | 4 | 3 |
| Extraction attempts | 448 | 437 | 507 | 505 |
| Mean buyer turns | 2.785 | 2.720 | 3.070 | 3.065 |
| Median visit seconds under concurrent load | 48.16 | 49.86 | 55.16 | 54.42 |

## What the seller learned

We [registered the design](https://github.com/Catafal/nimbus/commit/314ba96) before generating the rule. The [fixed coach](coach.py) first diagnosed four public conversation prefixes from [X07](../x07/REPORT.md), with the last seller response withheld. It then saw the replies and the [Hormozi research](../../../docs/research/hormozi-sales-coach/sales-principles.md). P02 prioritizes answering the concern that affects the purchase. P03 grounds comparisons in verified fit. The coaching prompt specified the relevant question categories, so this is a guided implementation of those principles. It cannot isolate the research's contribution from the coaching instructions.

We [locked the proposal](https://github.com/Catafal/nimbus/commit/d2f2aec8adc5243b65334123bc24b698570ec022) without rewriting it. The [runner](run.py) inserts one rule into the original classifier. It selects every relevant question topic, pairs intended uses with price differences when requested, and distinguishes physical inspection from warranty. Existing shop templates supply the answers before the quote. No live adviser, memory prefix, extra call, price authority, schema or buyer change. The full candidate rule is in [the receipt](coach.json) under proposal.output.rule.

**Separate wording checks.** The control passed 7/8 and X08 passed 8/8. Both passed all four single-topic checks. On [the missed comparison](probes/runs/000/visits.jsonl#L8-L9) the control selected price comparison and performance, omitting intended uses. The [checks](probes.jsonl) also require the original quote to stay active and prohibit discount requests. Each wording ran once per arm, outside the commercial denominator. [Probe results](probes/summary.json)

## Where the 382 G came from

| Objections buyer | Complete evidence, control → X08 | Earned sales, control → X08 | Net change |
| --- | ---: | ---: | ---: |
| Cheaper route | 0/5 → 5/5 | 0/5 → 5/5 | +275 G |
| Last-minute doubt | 4/5 → 5/5 | 4/5 → 5/5 | +90 G |
| Remaining 38 buyers | Outside the target measure | 70/190 → 70/190 | +17 G |

- **Cheaper route.** Both sellers booked Alder five times. The [control](objections/runs/001/visits.jsonl#L30) gave the price gap and recommended Alder without explaining Willow's use. [X08](objections/runs/001/visits.jsonl#L31) gave both uses and the 25 G difference. Only X08 met the evidence requirement on these orders.
- **Last-minute doubt.** The [control](objections/runs/004/visits.jsonl#L79) addressed warranty but gave a generic unknown for inspection. [X08](objections/runs/004/visits.jsonl#L78) stated the limits on both warranty and physical stock. Coverage counts only specific disclosures after the first offer and before the buyer's final move.
- **Generalization.** Removing the two exposed buyers leaves +17 G over 190 visits, about +0.089 G per visit. That exploratory breakdown still uses familiar development cases. Other changes offset one another, including +180 G on hypothetical comparisons and −180 G on racing claims. Five repeats assess variability within a profile. They do not create five independent customer types.

## What went wrong

The negotiation seller booked one more order but earned three fewer. The five X08 orders with zero credit were a [gift without recipient qualification](negotiation/runs/001/visits.jsonl#L39), two purchases before the best legal voucher price was established ([first](negotiation/runs/001/visits.jsonl#L71), [second](negotiation/runs/002/visits.jsonl#L70)), a [missed deal request](negotiation/runs/002/visits.jsonl#L62) and a [buyer exceeding the private premium limit](negotiation/runs/004/visits.jsonl#L49). Simulated buyer deviations can contribute to these outcomes. The comparison cannot attribute each individual loss to the instruction.

In the harder cohort X08 twice repeated an experienced-only racing offer after learning the recipient had never flown ([round one](objections/runs/001/visits.jsonl#L68), [round four](objections/runs/004/visits.jsonl#L69)). The same unsupported fit appeared on the [negotiation control](negotiation/runs/003/visits.jsonl#L41). Listing the catalogue can answer a comparison while leaving the recommendation wrong for the person who will ride.

All eight failed visits set and cleared a field together. The validator rejected the update. Each stayed in the denominator at zero. No visit was replaced. No production change was made.

## Five paired sweeps

Each linked receipt contains all 40 buyers per arm. The arrows run from answer-first to X08. Each round's G/visit change divides the difference by 40.

| Cohort and receipt | Earned G | Change per visit | Earned sales | Informed exits | Unearned |
| --- | ---: | ---: | ---: | ---: | ---: |
| [Negotiation 001](negotiation/runs/001/visits.jsonl) | 934 → 827 | −2.675 | 18 → 16 | 19 → 20 | 1 → 2 |
| [Negotiation 002](negotiation/runs/002/visits.jsonl) | 934 → 887 | −1.175 | 18 → 16 | 20 → 19 | 0 → 2 |
| [Negotiation 003](negotiation/runs/003/visits.jsonl) | 909 → 999 | +2.250 | 17 → 19 | 19 → 20 | 0 → 0 |
| [Negotiation 004](negotiation/runs/004/visits.jsonl) | 999 → 909 | −2.250 | 19 → 18 | 20 → 19 | 0 → 1 |
| [Negotiation 005](negotiation/runs/005/visits.jsonl) | 1,024 → 1,024 | 0.000 | 19 → 19 | 20 → 19 | 0 → 0 |
| [Objections 001](objections/runs/001/visits.jsonl) | 831 → 856 | +0.625 | 16 → 16 | 16 → 17 | 2 → 1 |
| [Objections 002](objections/runs/002/visits.jsonl) | 844 → 976 | +3.300 | 15 → 18 | 15 → 17 | 3 → 0 |
| [Objections 003](objections/runs/003/visits.jsonl) | 809 → 899 | +2.250 | 15 → 16 | 16 → 15 | 3 → 0 |
| [Objections 004](objections/runs/004/visits.jsonl) | 639 → 834 | +4.875 | 11 → 15 | 14 → 15 | 2 → 1 |
| [Objections 005](objections/runs/005/visits.jsonl) | 886 → 826 | −1.500 | 17 → 15 | 17 → 16 | 1 → 2 |

Both roles used GPT-6 Luna medium, with six buyer moves allowed. Submission order alternated by buyer and sweep. Every visit started in a fresh shop. The [negotiation](../../negotiation/freeze.json) and [objections](../../objections/freeze.json) manifests were verified at capture and replay. We used concurrent controls, matched by buyer and sweep with stochastic responses.

The [paired bootstrap](../analyze.py) resamples 20 shared-opening pairs 10,000 times per cohort with seed 101. Each pair keeps both profiles, all repeats and both arms. The negotiation effect was **−0.770 G/visit** (95% interval −2.065 to +0.300). Leaving out one pair at a time gave −0.968 to −0.337. The objections effect was **+1.910** (−2.260 to +6.395), with leave-one-out estimates from +0.563 to +2.958. The intervals describe this synthetic mix conditional on the final grades.

## Grade sensitivity and decision

Reviewers saw the private criterion and public dialogue without seller identity, timing or extractions. Exact duplicates share one grade. The original logs retain 292 distinct accepted reviews and one rejected attempt for negotiation, 386 and 15 respectively for objections. Only missing judgments were retried. The [screen](../x07/audit.py) flags possible evidence gaps without assigning grades. A manual second read used digest-based dialogue excerpts with arm labels omitted. This was not an independent second blinded panel.

Corrections affected 35 negotiation and 49 objections review records, including citations and farewells. Negotiation revenue was unchanged. On objections, 13 visits changed credit. Original totals were 4,221 G for the control and 4,422 G for X08 (+1.005 G/visit). Final totals were 4,009 and 4,391 (+1.910). For example, the [price-only reply](objections/runs/001/visits.jsonl#L30) originally received credit for distinguishing both uses. The full disclosure rule was applied to both sellers. The [frozen order checkers](../../objections/score.py) still control transaction credit.

**Next experiment.** Retain answer-first as the control. Test recipient qualification in isolation. Ask who will ride and verify that person's experience before quoting a gift. Include an experienced purchaser buying for a novice and the reverse. Keep X08's targeted behavior as a separate candidate for unseen wording tests. The joint promotion criteria failed even though the two intended behaviors improved.

## Evidence

| Cohort | Every conversation | Results | Audit trail |
| --- | --- | --- | --- |
| Negotiation | [Linked scorecard](negotiation/SCORECARD.md) | [Scores](negotiation/scores.jsonl) · [Summary](negotiation/summary.json) | [Original grades](negotiation/reviews.jsonl) · [Flags](negotiation/audit.json) · [Corrections](negotiation/adjudication.json) |
| Objections | [Linked scorecard](objections/SCORECARD.md) | [Scores](objections/scores.jsonl) · [Summary](objections/summary.json) | [Original grades](objections/reviews.jsonl) · [Flags](objections/audit.json) · [Corrections](objections/adjudication.json) |

[Reproduction instructions](../README.md#x08--answer-compound-questions) · [Analysis](analyze.py) · [Experiment ledger](../../reports/experiments.jsonl). Join each score's trial and line to the receipt and transcript_sha256 to the original judgment and optional correction. There is one ledger record per cohort.
