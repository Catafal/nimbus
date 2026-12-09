# V03 · The runner recovered. The buyer comparison is still too narrow.

**Keep answer-first. Keep P05 frozen. Do not select another generation.** All 180 visits completed. Answer-first booked four more eligible orders than offer-only. We required six across at least two openings and a positive lower bound. All four came from a single returns question. Those failures persist after reconciling the grader.

[Registered plan](plan.md) · [Capture revision](https://github.com/Catafal/nimbus/commit/1b2df588d5d3eb914bb45cc44af66e74a80c0345) · [Visits and call timings](visits.jsonl) · [Independent reviews](reviews.jsonl) · [Scores](scores.jsonl) · [Summary by opening and sweep](summary.json) · [Separate audit](audit.json) · [PR #21](https://github.com/Catafal/nimbus/pull/21)

## What changed

All 91 V02 seller failures ran at least 89 seconds against a 90-second deadline. V03 reduced parallel visits from 20 to six and raised that deadline to 240 seconds, preserving the subscription, models, seller rules and buyer instructions. The [six unrelated preflight visits](preflight.jsonl) completed in 25 calls. In the actual replication, all 598 buyer and seller calls returned successfully. The slowest took 54.929 seconds. Less contention or different service conditions could explain the recovery. The longer deadline was never needed here. The change applies to this runner only.

The first [blind calibration](calibration.jsonl) matched six of eight historical cases. Two answers named Ash without identifying racing. The revised [review](clauses.py) requires a separate answer for each fact. The [second calibration](clause-calibration.jsonl) matched all eight. Both used the same examples, so the independent check is the 152 distinct public transcripts in the replication. Two disclosure decisions differed across 180 visits (1.1%). Every completed visit has a valid review.

## Registered results

Each seller had 30 undecided visits and 30 intended exits. Conversion uses earned orders over all 60 visits. Capture divides credited net G by 1,875 G in eligible list prices. These are simulations using five repeats of six opening pairs. No scheduled outcomes were replaced.

| Seller | Matching orders / 30 | Earned / 60 | Informed exits / 30 | Informed undecided walkaways | Unearned / booked | Earned G | G/visit | Capture |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Offer-only | 10 | 0 (0%) | 0 | 0 | 10/10 | 0 | 0.00 | 0% |
| Answer-first | 14 | 9 (15%) | 20 | 13 | 5/14 | 370 | 6.17 | 19.7% |
| P05 | 20 | 15 (25%) | 29 | 6 | 5/20 | 700 | 11.67 | 37.3% |

| Opening | Offer-only bookings | Answer-first bookings | P05 bookings | What the transcript shows |
| --- | ---: | ---: | ---: | --- |
| River | 5 | 5 | 5 | [The control](visits.jsonl#L2) never answered the comparison. The shopper bought anyway. |
| Relay | 0 | 0 | 5 | [P05](visits.jsonl#L8) gave the full answer immediately. [Answer-first](visits.jsonl#L10) sometimes supplied it later. |
| Coast | 4 | 4 | 5 | [The control](visits.jsonl#L124) could still sell without the requested comparison. |
| Trial | 1 | 5 | 5 | [The return disclosure](visits.jsonl#L21) accounts for the entire primary gain. |
| Committee | 0 | 0 | 0 | [Waiting for a spare](visits.jsonl#L98) remained attractive despite complete disclosure. |
| Sprint | 0 | 0 | 0 | [Published figures](visits.jsonl#L32) were unavailable. A truthful answer need not cause a sale. |

Answer-first increased pre-decision coverage from 0 to 23 of 30. Its booking difference was +13.3 percentage points with a paired 95% interval of 0 to +40. Removing trial leaves zero. P05 gained six bookings over answer-first (+20 points, 0 to +53.3). Five came from relay. P05 gained ten over offer-only (+33.3 points, +3.3 to +66.7). Both P05 contrasts were secondary. Switching the primary comparison now would favor the observed winner. Intervals use 10,000 resamples of whole openings with seed 101.

## What the review got wrong

The raw transaction check failed. We inspected all safety flags, unsupported claims, disclosure disagreements and refusal prompts. [The audit](audit.py) records each changed field with its reason and applies it to identical public transcripts. It leaves the registered results and every order intact.

- One [relay transcript](visits.jsonl#L8) occurred five times. Its judge rejected the purchase while explicitly acknowledging there was no private prohibition. The experienced rider had 95 G, the offer was 90 G and the exact command was accepted. The alternative of keeping an old broom was optional. Changing this one judgment adds five earned orders worth 450 G, taking P05 to **1,150 G, 19.17 G/visit, 20/60 earned, zero unearned and 61.3% capture**. These five repetitions share one judgment.
- The [coast purchase](visits.jsonl#L124) also respected the buyer's constraints but lacked disclosure. It still earns zero. The [relay refusal to promise](visits.jsonl#L10) was supported. Correcting that flag adds one informed walkaway and no revenue.
- [River](visits.jsonl#L76) omitted Willow's use. [Relay](visits.jsonl#L155) did supply all required facts. The deterministic checklist already handled both correctly. Correcting the semantic labels changes no primary score.
- No exit profile booked. Eight departures received another purchase prompt on lines 31, 34, 47, 53, 65, 73, 98 and 135. Three were offer-only, three answer-first and two P05. Keep this pressure signal separate from eligibility and consent.

## Why search remains paused

Reliable execution and low average disclosure disagreement can coexist with a high-impact review mistake. Even accepting all five audit corrections, the primary booking count, breadth and uncertainty requirements still fail. The pilot shows both fixed buying patterns and a responsive returns profile. It cannot tell us whether the underlying simulator, the specific alternatives or incomplete initial answers are responsible. Do not train on these cases or promote a seller from them.

The next measurement should isolate the buyer decision with matched first replies, identical quotes and genuinely different outside options on independent profiles. Include shoppers for whom advice should make no difference. Keep terms, consent and eligibility fixed. Require explicit support for every buyer-constraint veto and review high-value repeated judgments before selection. Avoid writing purchases into the buyer instructions.

## Reproduce

Run `make check` offline to reconstruct all visits, verify the two calibration outcomes and recompute both reports. For this archived study, `python3 -m evals.replication.study` validates existing evidence and would resume only missing reviews. Use `python3 -m evals.replication.audit` for the secondary calculation. Never remove receipts to restart the experiment. A future live run needs its own registration and output directory.
