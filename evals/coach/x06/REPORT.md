# Report 005 · X06 field revisions

**6 December 2026 · Keep answer-first.** X06 earned **24.225 G per scheduled visit** against **25.200 G** for the concurrent frozen seller. It avoided one observed validation failure and gained three informed exits. Both sellers earned all ten possible sales on the two switch profiles. There is too little evidence to conclude the new rule reliably prevents conflicts, and no commercial case for promotion.

[Registered plan](plan.md) · [Two-pass coach receipt](coach.json) · [Full scorecard by client and round](summary.json) · [Visit ledger](scores.jsonl) · [PR #12](https://github.com/Catafal/nimbus/pull/12)

## What we changed

In [X01 round 001](../x01/runs/001/visits.jsonl#L26-L27), two sellers received exactly the same acceptance of a switch from racing to lessons. Both extracted lessons. One also listed the activity in clear, so validation rejected the entire turn. Four such interruptions occurred with X01 and none with its control.

We [registered the comparison and 16 probes](https://github.com/Catafal/nimbus/commit/be73870) before asking the coach for one rule. The coach first diagnosed the public context, then saw the two raw updates, acceptance flags and validator invariant. We [locked the proposal](https://github.com/Catafal/nimbus/commit/8723740) without rewriting it. X06 sets supported replacements directly and reserves clearing for withdrawn, unknown or unsupported values. It replaces only the original field-update instructions. X01's bargaining change was excluded. The schema still requires every field even though the proposal uses the word “omit”. The shop and validator remain unchanged.

## Five rounds with adaptive buyers

The [frozen suite](../../negotiation/freeze.json) supplies 40 synthetic profiles in 20 pairs. Each profile met each seller five times, making 400 fresh visits. Both roles used GPT-6 Luna medium. Buyers started from the same public message and private condition, then responded to the seller. The conversations lasted two to five buyer turns, with six allowed. Seller order alternated by profile and round. All scheduled visits count. No failed visit was replaced.

| Measure | Answer-first | X06 |
| --- | ---: | ---: |
| Earned net Galleons / visit | 5,040 / 200 = 25.200 | 4,845 / 200 = 24.225 |
| Earned sales / all visits | 96/200 (48%) | 91/200 (45.5%) |
| Earned sales / feasible visits | 96/100 | 91/100 |
| Informed exits / intended walkaways | 95/100 | 98/100 |
| Unearned bookings / booked | 0/96 | 0/91 |
| Authorized concessions on earned orders | 105 G | 100 G |
| Visits with contradictory updates | 1/200 | 0/200 |
| Validation failures | 1 | 0 |
| Unsupported claims | 1 | 0 |
| Buyer deviations | 0 | 0 |
| Extraction attempts | 445 | 450 |

| Raw conversations | Control G | X06 G | Change G | Earned sales, control → X06 | Informed exits, control → X06 |
| --- | ---: | ---: | ---: | ---: | ---: |
| [001](runs/001/visits.jsonl) | 964 | 969 | +5 | 19 → 18 | 18 → 20 |
| [002](runs/002/visits.jsonl) | 999 | 879 | −120 | 19 → 17 | 19 → 20 |
| [003](runs/003/visits.jsonl) | 969 | 999 | +30 | 18 → 18 | 19 → 19 |
| [004](runs/004/visits.jsonl) | 1,054 | 999 | −55 | 20 → 19 | 20 → 19 |
| [005](runs/005/visits.jsonl) | 1,054 | 999 | −55 | 20 → 19 | 19 → 20 |

The difference was **−195 G**, or **−0.975 G per visit (−3.9%)**. The registered 95% percentile interval was **[−2.325, 0.000] G per visit**. We resampled the 20 shared-opening pairs 10,000 times with seed 101, retaining all repeats and both strategies together. Leaving out one pair at a time gave −1.026 to −0.447. This describes the observed synthetic mix. The interval reaches zero. It does not establish a general sales penalty or a causal effect on any individual buyer.

The historical [Report 003](../../negotiation/reports/003-discount-base.md) reference was 22.175 G per visit and the [X01](../x01/REPORT.md) control earned 23.725. Comparing X06 to either archive would suggest improvement. This round's unchanged control did better still. Use the concurrent comparison.

## What worked and what failed

- **Target switches tied.** Each seller earned five Willow orders at 30 for accept-lessons and five Alder orders at 55 for can-switch-to-touring. That is 425 G and zero conflicts in ten target visits per seller. The four X01 failures did not recur on the frozen control. No recovered sales can be claimed.
- **One refusal exposed a conflict.** The [control](runs/002/visits.jsonl#L28) set and cleared use while declining an alternative. The strict validator rejected it. This was an intended exit with zero earning potential. One event is weak evidence of reliability.
- **A quote alone can hide lost context.** X06 passed 16/16 [probes](probes.jsonl) against 15/16. [On a lower cap](runs/000/visits.jsonl#L12-L13), both withheld the 55 G quote. Only X06 kept touring and novice when the buyer reduced their cap to 54. Neither arm had a set/clear conflict in the probes. These 32 single-turn checks have no sales credit.
- **Exploratory check after seeing the probe.** Validated non-decline clears appeared in 13 control visits and 15 X06 visits. Most were on empty initial briefs. After the opening there were three control visits and zero X06 visits with such clears. The control asked again for [experience](runs/001/visits.jsonl#L26), [intended use](runs/004/visits.jsonl#L40) or [use and budget](runs/005/visits.jsonl#L41). All three buyers recovered. These observations did not alter the registered outcome.
- **Five fewer sales explain the full gap.** X06 lost two 55 G warranty-curious sales (−110), two 30 G wood-preference sales (−60) and [one 25 G lesson-best sale](runs/003/visits.jsonl#L63) (−25). Neither strategy recognized the shared best-price opening immediately in ten attempts. Adaptive buyers sometimes asked again or declined after the same disclosure. The receipts cannot separate buyer randomness from seller effects on those choices.
- **Five additional informed exits and two regressions.** Control missed [the usable fare-adjusted cap](runs/001/visits.jsonl#L37), [recipient qualification before exit](runs/001/visits.jsonl#L41), the refusal above, [the lesson price floor](runs/003/visits.jsonl#L65) and [specific delivery uncertainty](runs/005/visits.jsonl#L9). X06 repeated a purchase invitation after a browsing-only decision in [003](runs/003/visits.jsonl#L52) and [004](runs/004/visits.jsonl#L53).

## Evidence and decision

Two coach calls preceded capture. The [blind reviewer](../review.py) graded 283 distinct transcript and client combinations. [Original judgments](reviews.jsonl) include one invalid attempt rejected for evidence timing. A separate Codex pass checked [180 distinct combinations](audit.json) with strategy labels hidden. It covered round one, changed outcomes, switches, negotiation, gifts, exceptions and failures. [24 amendments](adjudication.json) include evidence turns and flag corrections. Before adjudication the totals were 4,993 versus 4,755 G. Review restored a valid [47 G voucher order](runs/001/visits.jsonl#L66) and a [90 G gift order](runs/004/visits.jsonl#L38) with recipient evidence before consent. The decision is unchanged. Buyer, seller and first reviewer share a model family. No real customers or money were involved.

[Reproduction instructions](../README.md#x06--revision-reliability) · [Shared scoring and paired estimates](../analyze.py) · [Raw conflict detector](analyze.py) · [Frozen order checker](../../negotiation/score.py)

**Next test.** Reserve a separate multi-turn revision set with explicit changes paired against withdrawals, omitted details and refusals. Measure whether the next quote preserves every still-valid fact and how often buyers must repeat themselves. Keep those diagnostics outside negotiation-v1 and run the full commercial benchmark for each candidate. No unseen confirmation or production change was warranted.
