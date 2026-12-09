# V02 · Did advice win an order?

**Inconclusive.** Keep answer-first in production. Freeze P05. Pause search and benchmark expansion. Provider failures interrupted 137 of 180 scheduled visits. Every attempt remains in the record. No sale was retried or replaced.

[Decision and thresholds](plan.md) · [Cases](cases.py) · [Capture revision](https://github.com/Catafal/nimbus/commit/e912e1667bb3e2e96d87944e52e69b7dbd6e791e) · [Visits](visits.jsonl) · [Blind reviews including invalid attempts](reviews.jsonl) · [Scores by receipt line](scores.jsonl) · [Summary by opening and trial](summary.json) · [PR #20](https://github.com/Catafal/nimbus/pull/20)

## Why we paused

Eight of ten eligible proposals hit the same development maximum. In the previous confirmation both sellers booked all 30 eligible visits. P05's entire published gain disappeared when one opening was removed. That is strong evidence of limited separation on these examples. It leaves generalization uncertain.

The [historical audit](README.md#historical-audit) replayed all 120 confirmation visits. The strict reading flagged 18 disclosure judgments, four affecting revenue. Three hinged on an ambiguous requirement. The published +4.50 G/visit for P05 stays unchanged. The alternative readings give +6.00 or +8.75 and neither establishes incremental demand. [Audit by line](audit.json)

## Scheduled outcomes

Each arm had 30 undecided visits and 30 intended exits, five repeats of each of six pairs. Both roles used GPT-6 Luna medium. Offer-only kept pricing, fit and the ability to take orders. It omitted optional answers. Revenue capture uses the same 1,875 G eligible list value per arm. Errors earn zero. The table describes the run including outages and cannot rank sellers.

| Seller | Errors (eligible) | Matching orders / 30 | Earned / 60 | Informed exits / 30 | Informed undecided walkaways | Unearned orders | Earned G | G/visit | Capture |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Offer-only | 44 (22) | 2 | 0 (0%) | 0 | 0 | 2 | 0 | 0.00 | 0% |
| Answer-first | 48 (25) | 4 | 2 (3.3%) | 3 | 1 | 2 | 85 | 1.42 | 4.5% |
| P05 | 45 (20) | 6 | 6 (10%) | 5 | 4 | 0 | 340 | 5.67 | 18.1% |

The 91 seller and 46 buyer errors fell unevenly across sweeps (33, 32, 31, 27 and 14 of 36). The transport reports incomplete subscription calls. Its wrapper groups timeouts with operating system errors. These logs do not identify a root cause. Dropping failed visits would compare different mixes of buyers and conversations.

| Matching orders per 30 | Observed difference | Paired 95% interval, percentage points | Possible difference allowing missing decisions |
| --- | ---: | ---: | ---: |
| Answer-first minus offer-only (primary) | +2 | 0 to +13.3 | −20 to +27 |
| P05 minus offer-only | +4 | +3.3 to +26.7 | −18 to +24 |
| P05 minus answer-first | +2 | 0 to +20 | −23 to +22 |

Answer-first gained one booking each on river and relay. Its disclosure coverage rose from 0 to 5 of 30. Both increases fell short of the six required. P05's two additional bookings over answer-first came entirely from coast. Resampling six openings captures variation between openings. It cannot recover the missing decisions. For example, 22 eligible offer-only visits and 25 answer-first visits failed, so the primary difference could range from 2 − 22 to 2 + 25. [Analysis and supplemental checks](README.md#transport-sensitivity)

## What the transcripts establish

- The control could book. The [coastal shopper](visits.jsonl#L159) and [lesson shopper](visits.jsonl#L166) ordered despite repeated unanswered questions. Both earned zero.
- The [river shopper](visits.jsonl#L146) booked after the seller gave a price gap and recommended Alder without explaining Willow's lesson use. The blind reviewer credited that 55 G order. The explicit checklist did not.
- All 12 orders passed product, quoted price and explicit command checks. No exit profile booked. Five departures received another buy prompt. Three shoppers were waiting for a friend's spare ([99](visits.jsonl#L99), [136](visits.jsonl#L136), [172](visits.jsonl#L172)). Two required published speed figures ([144](visits.jsonl#L144), [180](visits.jsonl#L180)). Track refusal handling separately from order authorization.
- Three review passes produced valid notes for 77 of 90 distinct transcripts. In 13 distinct one-turn buyer failures covering 25 visits the judge cited the only reply as pre-decision evidence. No later buyer action exists. Replay preserves those invalid notes, marks the semantic disclosure and disagreement fields null, and awards zero. No completed visit needed this treatment.
- Eight observed disagreements across 180 scheduled visits fall below 5% if every scheduled visit counts. That denominator includes missing reviews. The supplemental rates are 8/155 judged visits and 6/43 completed visits. Both exceed 5%. Reconcile the criteria before reuse.

## Next decision

Run a transport preflight on unrelated fixtures with fewer concurrent requests, recording timeout and exit classes separately. Require reliable multi-turn completion and valid review timing before registering a separate replication. Preserve these receipts, controls and decision thresholds. These shoppers are now exposed. A replication can test measurement reliability. Reserve fresh openings for any promotion claim. Keep production, P05 and the prior suites frozen.
