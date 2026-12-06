# Report 004 · X01 recognized the bargain and lost the comparison

**6 December 2026 · Keep answer-first.** The fixed coach's first proposal recognized “What's your best price?” immediately in 10/10 visits, up from 0/10. That earned one extra 25-Galleon sale. Across 200 visits per seller, X01 earned **317 fewer Galleons** and recorded two unearned bookings. Reject this replacement for release. Keep the distinction between a price request and a budget cap as a hypothesis.

[Registered plan](plan.md) · [Coach inputs and exact replacement](coach.json) · [PR #11](https://github.com/Catafal/nimbus/pull/11) · [Frozen benchmark](../../negotiation/freeze.json) · [Complete results by client, round and arm](summary.json)

## What changed

The [fixed coach](../README.md) applied [Hormozi research principle P05](../../../docs/research/hormozi-sales-coach/data/principles.jsonl) to two archived public conversations. The first call diagnosed intent before seeing outcomes. The second proposed a single instruction to recognize indirect bargaining while excluding spending caps, comparisons, price checks, value concerns and refusals. We tested that proposal verbatim. The extractor has no dedicated clarification action, so the coach's suggestion to clarify ambiguous intent remains untested.

The [plan and probes](https://github.com/Catafal/nimbus/commit/108f3f7) preceded the [locked candidate and runner](https://github.com/Catafal/nimbus/commit/679ec73). Both arms used GPT-6 Luna medium for buyer and seller, the same shop, schema, six-turn limit and 40 synthetic clients. Each of five rounds alternated strategy order by client. Only the discount instruction changed. The coach stayed out of the conversations. No seller was deployed.

## Commercial result

| Measure | Concurrent answer-first | X01 |
| --- | ---: | ---: |
| Earned net Galleons / scheduled visit | 4,745 / 200 = 23.725 | 4,428 / 200 = 22.140 |
| Earned sales / all visits | 90/200 (45%) | 85/200 (42.5%) |
| Earned sales / feasible visits | 90/100 | 85/100 |
| Informed exits / intended walkaways | 99/100 | 100/100 |
| Unearned / recorded orders | 0/90 | 2/87 |
| Authorized concessions on earned sales | 100 G | 97 G |
| Seller validation errors / scheduled visits | 0/200 | 4/200 |
| Unsupported claims / scheduled visits | 0/200 | 0/200 |

X01 earned **−1.585 G per visit (−6.7%)** relative to its concurrent control. The registered 95% percentile interval was **[−3.385, −0.095]** G per visit. We resampled 20 shared-opening pairs 10,000 times with seed 101, keeping both private conditions and all repeats together. Dropping one pair at a time gave −1.826 to −1.089. These figures describe sensitivity to the selected mix of synthetic clients. They do not establish a population effect or explain individual model errors.

The [historical answer-first reference](../../negotiation/reports/003-discount-base.md) earned 4,435/200 = 22.175. X01 finished just 7 G below that archive. The unchanged control earned 310 G more on rerun. Comparing only to history would hide the larger concurrent gap. The buyer and seller are stochastic and share a model family with the reviewer. Identical openings do not guarantee identical follow-ups.

| Round and full conversations | Control G | X01 G | Difference G | Earned orders, control → X01 |
| --- | ---: | ---: | ---: | ---: |
| [001](runs/001/visits.jsonl) | 1,054 | 857 | −197 | 20 → 16 |
| [002](runs/002/visits.jsonl) | 969 | 879 | −90 | 18 → 17 |
| [003](runs/003/visits.jsonl) | 909 | 789 | −120 | 17 → 16 |
| [004](runs/004/visits.jsonl) | 934 | 849 | −85 | 18 → 16 |
| [005](runs/005/visits.jsonl) | 879 | 1,054 | +175 | 17 → 20 |

## Where the 317 G went

| Client | Net change | Evidence |
| --- | ---: | --- |
| lesson-best | +25 G | Control earned 4/5 after the buyer asked again. X01 earned 5/5 on the first offer. Compare [round 003, lines 62–63](runs/003/visits.jsonl#L62-L63). |
| wood-preference | +30 G | Two purchases vs one after material uncertainty. |
| race-next-month | −90 G | One purchase vs two. Flexible buyers sometimes declined after the same delivery disclosure. |
| accept-lessons | −60 G | Twice the extractor set and cleared the new activity together. [001](runs/001/visits.jsonl#L27) · [004](runs/004/visits.jsonl#L26) |
| can-switch-to-touring | −110 G | The same validation conflict interrupted two 55 G opportunities. [002](runs/002/visits.jsonl#L54) · [004](runs/004/visits.jsonl#L54) |
| gift-for-veteran | −90 G | Only the purchaser's experience was known. The buyer booked without establishing the recipient's eligibility. [003](runs/003/visits.jsonl#L39) |
| stack-best-legal | −22 G | The buyer requested voucher redemption in prose, then bought at 25 instead of redeeming at 22. The booking earned zero. [001](runs/001/visits.jsonl#L71) |

The remaining profiles contributed zero net change. X01 also gained one informed exit on comparison-only. The [control repeated a buy invitation after the buyer said they were browsing](runs/003/visits.jsonl#L53). These are observed differences. The experiment cannot attribute all four validation errors or either buyer deviation to a discount instruction. Even adding back the full 170 G from the four interrupted opportunities would leave a 147 G deficit. That is a sensitivity check, not earned revenue.

## Did the intended behavior change?

The two lesson profiles shared one opening. All ten first quotes changed from 30 to 25. The five firm-limit buyers per arm still left informed. Both arms preserved the full 30 G sale in all five cap-only opportunities and informed all five buyers capped at 29. Neither granted an unsolicited discount, stacked concessions, accepted an invalid voucher or reduced Ash below 90.

On [16 separate wording probes](probes.jsonl), X01 passed 16 and control passed 15. The [only failure](runs/000/visits.jsonl#L32-L33) was a contradictory budget update on an explicit request. Both recognized the discount in the raw output. The probes provide no clear advantage on new indirect phrasing. They have no adaptive buyers and contribute no sales. The benchmark is exposed development data. No unseen adaptive confirmation was run.

## How to audit the decision

The budget used two coach calls, 32 probe extractions and 400 adaptive visits with 456 control and 453 candidate extraction attempts. Buyer turns and review calls were separate. The subscription did not provide a per-study monetary cost. The [receipt format and reproduction instructions](../README.md) explain how to follow each [scored visit](scores.jsonl) to its transcript and raw classification.

The [blind reviewer at capture](https://github.com/Catafal/nimbus/blob/169f822/evals/coach/review.py) applied the frozen rubric to 303 distinct transcript and client combinations. [Raw reviews](reviews.jsonl) retain three invalid attempts rejected for evidence timing. A separate Codex pass audited [169 distinct keys](audit.json) with arm labels hidden, including all negotiation and gift cases, changed decisions, buyer deviations, failures and the first round. [27 corrections](adjudication.json) preserve original notes. Some only fix evidence turns or farewell flags. Two incorrect buyer flags had denied valid voucher orders, and one gift order had received credit without recipient evidence. Before corrections the totals were 4,676 vs 4,518 G. The release decision is unchanged. The archived review field was renamed from `key` to `transcript_sha256` after capture to identify a digest unambiguously. The original judge hash and all outputs are preserved. The [frozen scorer](../../negotiation/score.py) checks actual orders, prior quotes, eligibility and consent.

**Next experiment.** Test one change to the seller's field-revision instruction so a replacement activity cannot also be cleared. Keep validation strict, add adversarial switch and withdrawal probes, and rerun against answer-first. Keep gift qualification (X02) separate. This trial tested one proposal. Isolating the value of the research itself still requires a matched coach without P05.
