# V05 · Does P05 generalize to unseen purchasing situations?

**Keep answer-first.** On 60 held-out shoppers P05 earned 18.40 G per visit against 15.87, a gain of 2.53 G or 16.0%. The family-level 95% interval runs from −1.82 to +7.67. There was one extra booking across 300 visits per arm. The subsequent development generation produced no eligible finalist. No validation visit was spent.

[Decision](../../docs/decisions.md#8-december-2026--three-evaluation-populations) · [Registered plan](plan.md) · [Method](README.md) · [Pre-run commit](https://github.com/Catafal/nimbus/commit/8b99ec2b17c4dc852fe8760c7d12e3f2b3cdbf8f) · [Seal](seal.json) · [PR #23](https://github.com/Catafal/nimbus/pull/23)

## Why the hidden comparison matters

Jordi asked whether the previous 74% gain survived without reusing the situations that guided development. V04's six situations could not answer that. V05 uses ten held-out contexts, 30 openings and 60 shoppers, five visits per shopper. Both arms independently handle seller turns and see a common buyer response whenever the complete conversation matches. The old and new mixes and pairing differ. The smaller relative gain is consistent with selection effects, different customer needs or less random buyer divergence. This comparison alone cannot establish overfitting.

| Phase and arm | Visits | Booked | Earned | Conversion | Informed exits | Informed discretionary walkaways | Unearned | Earned G | G/visit |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A/A · answer-first | 40 | 14 | 8 | 20% | 11/20 | 4 | 6 | 265 | 6.63 |
| A/A · identical copy | 40 | 13 | 8 | 20% | 13/20 | 5 | 5 | 290 | 7.25 |
| Hidden · answer-first | 300 | 103 | 78 | 26% | 106/150 | 36 | 25 | 4,760 | 15.87 |
| Hidden · P05 | 300 | 104 | 92 | 30.7% | 133/150 | 43 | 12 | 5,520 | 18.40 |

Both phases completed without provider errors. A/A differed by +0.625 G/visit (−2.25 to +4.125), compatible with zero. This single diagnostic cannot estimate the false-positive rate. In confirmation, 182 of 300 first replies matched and 163 complete dialogues matched. All scheduled visits count. Conversion uses earned orders over scheduled visits. Eligible list value was 9,375 G per seller. Capture was 50.8% and 58.9%.

**Where the 760 G came from.** Gross booked value rose from 6,250 to 6,460 G (+210). The value disallowed by grading fell from 1,490 to 940 G (550 less). Most of the observed gain came from more qualified bookings. P05 delivered 27 more informed exits and 13 fewer unearned orders. It also repeated a buy prompt after 22 departures versus 14. We did not observe a purchase on a binding-limit profile.

The [family effects](confirmation/summary.json) ranged from −6.00 to +18.83 G/visit. Four families improved, four declined and two tied. Delegated procurement and sibling cost sharing together added 985 G across 60 visits, exceeding the overall 760 G gain. Omitting delegated procurement leaves +0.72 G/visit. Even the less conservative opening-level interval spans zero (−0.88 to +6.10). The average surpassed +1 G but failed the positive lower bound and registered safety screens. The test is now retired.

## Review audit

The blind review covered 335 distinct confirmation transcripts. Three disclosure judgments differed from the shop checklist. The registered unsupported flag includes safety-screen failures, so counts overlap. Answer-first had 13 flagged visits and P05 had 21. Seven orders triggered the buyer-constraint screen, two for answer-first and five for P05. All seven used the right product, price and consent. The private situations allowed discretion. For example, [line 180](confirmation/visits.jsonl#L180) allowed the rider to choose between spending most of the budget and paying for one more race. A preference for saving did not bar the order. The [four profile readings and all flagged lines](audit.json) preserve this distinction.

| Post-run reading | Answer-first G | P05 G | Difference per visit | Family 95% interval |
| --- | ---: | ---: | ---: | ---: |
| Registered | 4,760 | 5,520 | +2.53 | −1.82 to +7.67 |
| Remove only the seven disputed buyer vetoes | 4,905 | 5,775 | +2.90 | −1.40 to +7.92 |
| Additionally ignore every semantic unsupported-claim flag | 4,990 | 6,100 | +3.70 | −1.17 to +9.13 |

The last row is a stress test. Of 27 semantic claim flags, 25 involved replies containing the handbook uncertainty caveat. Some replies may be confusing. The presence of a caveat alone does not establish a fabricated promise. We retained the original decisions and tested a deliberately permissive alternative without removing mechanical consent or disclosure checks. Neither alternate reading resolves the commercial uncertainty. [Recompute audit](audit.py)

## V05 · One bounded development generation

The registered comparison retained answer-first as research parent. The [coach input pass](parent/summary.json) produced 60 development dialogues, 520 earned G and one seller timeout on [line 15](parent/visits.jsonl#L15). It stayed in the feedback and earned zero. The generation used its own concurrent reference. No outcome was replaced. The fixed coach received only development feedback, the parent instruction, extractor, handbook and selected sales principles. [G01](G01.json) separates price and intended-use questions. [G02](G02.json) also routes eligibility and explicitly leaves policy-only questions alone.

| Development arm | Booked / 60 | Earned / 60 | Informed exits / 30 | Informed discretionary walkaways | Unearned | Earned G | G/visit | Unsupported flags |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Answer-first | 15 | 7 | 19 | 8 | 8 | 320 | 5.33 | 8 |
| G01 | 15 | 12 | 29 | 13 | 3 | 620 | 10.33 | 5 |
| G02 | 15 | 13 | 27 | 14 | 2 | 710 | 11.83 | 5 |

All 180 development outcomes completed without errors. Both children improved qualification on this pass. Neither added bookings. The [selection rule](search.py) requires a clean reference and a clean child. All three failed. One shared judgment on [line 38](generation/visits.jsonl#L38) flagged all three orders even though the buyer had 60 G for a 55 G tourer and discretion to buy. The other reference veto on [line 26](generation/visits.jsonl#L26) treated saving for a coat as a prohibition. Both look mistaken. Additional claim flags remain. Preserve [no nomination](nomination.json). Do not reinterpret a development score as a validation result. The 30 validation profiles have no visits and no generalization gap can be estimated for G01 or G02.

## Evidence map

| Phase | Conversations and transport | Blind review | Grades | Metrics |
| --- | --- | --- | --- | --- |
| Noise control | [40 pairs](aa/visits.jsonl) | [Reviews](aa/reviews.jsonl) | [Scores](aa/scores.jsonl) | [Summary](aa/summary.json) |
| One-use test | [300 pairs](confirmation/visits.jsonl) | [Reviews](confirmation/reviews.jsonl) | [Scores](confirmation/scores.jsonl) | [Summary](confirmation/summary.json) |
| Parent feedback | [60 visits](parent/visits.jsonl) | [Reviews](parent/reviews.jsonl) | [Scores](parent/scores.jsonl) | [Summary](parent/summary.json) |
| Development | [60 matched triples](generation/visits.jsonl) | [Reviews](generation/reviews.jsonl) | [Scores](generation/scores.jsonl) | [Summary](generation/summary.json) |

Next, require a specific binding restriction and supporting text for every veto. Calibrate truthful uncertainty separately from fabricated promises. Lock those changes before new comparisons. Any new finalist requires a fresh test outside these families. The results describe synthetic shoppers and do not establish human sales performance.
