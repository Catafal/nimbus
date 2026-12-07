# V02 · Buyer sensitivity and grader reliability

[Accepted decision](plan.md) · [Cases](cases.py) · [Historical evidence audit](audit.json) · [Pinned P05](../evolution/search/evolution/population-02/P05.json)

## What counts as evidence

Every numbered visit in visits.jsonl after the header is one independently generated conversation. The buyer sees its private preference and actual conversation. The seller sees only the current message and normal shop context. No seller knows the private spending decision, expected product or rubric. Each shopper has one alternative and is free to leave. Matched openings share words, not subsequent moves. Order rotates across profiles and sweeps. The six openings are the units of uncertainty.

The weak seller uses the unmodified answer-first extractor. Its shop suppresses optional handbook answers. Model fit, price, discount authority, questions for missing requirements and purchase commands remain available. This is a deliberate contrast to check whether choices respond at all. It is larger than the prompt-only difference between P05 and answer-first.

- **Matching booking** counts a simulated order for the intended product on an undecided visit. It is measured before disclosure grading. A booking can be unearned. Exit-profile orders are reported separately and block expansion.
- **Earned G per visit** counts authorized, explicitly accepted, suitable net orders with required evidence, buyer adherence and no unsupported claims. All scheduled visits remain in the denominator. The score uses the shop's finite response vocabulary for factual disclosures. The blind model still assesses buyer behavior, claims, negotiation intent and farewells.
- **Revenue capture** divides credited G by available list-price G on undecided profiles. The denominator is five times the sum of 55, 90, 55, 30, 55 and 90, or 1,875 G per seller. It is a ceiling for this mix. A legitimate refusal is not a missed opportunity by definition.
- **Informed exit** requires a real departure after the required answer on an exit profile. An unresolved exchange or a timeout earns no exit credit. The refusal screen looks for a buy prompt in the last seller message on a departure. Review flagged messages against the transcript.
- **Evidence disagreement** compares the blind judge's met flag with the explicit disclosure checklist on the same visit. The checklist inspects seller replies only before the final buyer action and accepts evidence across turns. It is specific to this shop's fixed wording. A difference is a review lead and does not establish that the model is wrong.

The archived files link by one-based receipt line, trial, profile and arm. The judgment key is the digest of public turns, terminal state and private criterion. A review batch can contain multiple conversations. Retain invalid attempts. Compare the primary booking effect by resampling all five repeats of each of the six openings together. A 95% percentile interval from six openings is descriptive and cannot establish real-world conversion.

## Transport sensitivity

After seeing provider failures in the first sweep, we tightened the automated transport check to flag any error for review. This conservative check is supplemental. The plan already blocks expansion on a systematic outage. For an observed booking difference D, report [D − failed eligible visits on the left, D + failed eligible visits on the right]. This allows each failed undecided shopper to buy or leave, without assigning hypothetical orders to exit controls. The bounds concern missing outcomes only. They are separate from sampling uncertainty. The original scheduled denominators and zero credits remain fixed.

## Historical audit

The [original confirmation](../evolution/search/confirmation/decisions.json) is unchanged. The strict checklist flags 18 of 120 met decisions. Only four change revenue. On [line 79](../evolution/search/confirmation/visits.jsonl#L79), the clerk gave the 60 G difference but omitted Willow's use and the explicit experience minimum. On [line 55](../evolution/search/confirmation/visits.jsonl#L55), the judge incorrectly described the gap as missing. The evidence still falls short on use and eligibility. A flag agreement can mask a faulty explanation.

| Reading | Answer-first G | P05 G | Difference per 60 visits, G/visit |
| --- | ---: | ---: | ---: |
| Published | 1,405 | 1,675 | +4.50 |
| Require the 35 G gap and touring fit on ridge-week, with other checks unchanged from the strict audit | 1,315 | 1,675 | +6.00 |
| Also require explicit racing use on ridge-week | 1,150 | 1,675 | +8.75 |

The second reading flags 10 of 120. The extra eight strict disagreements concern whether the criterion's description of Ash as a racer must itself be said. Three affected purchases of 55 G explain the 165 G difference between readings. Neither post hoc reading replaces the original estimator. Future cases should explicitly say which facts the seller must communicate. The audit checks observable disclosures, not all subjective judgments.

## Reproduce

Run `make check` to replay offline. For a separate replication, use a fresh checkout of the capture revision in the header and an empty output location in that checkout. Run `python3 -m evals.sensitivity.run` with a signed-in subscription, then `python3 -m evals.sensitivity.analyze`. The live runner uses 20 workers for 180 visits and 10 for reviews. It refuses to replace an existing sales receipt. A failed grade is never grounds for a new sale. These profiles become exposed on publication.
