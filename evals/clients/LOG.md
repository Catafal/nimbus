# Adaptive client experiment log

## Reports and decisions

| Report | Change and rationale | Decision |
| --- | --- | --- |
| [001 · Frozen seller](reports/001-frozen-baseline.md) | Five visits per client to establish repeatability before changing the seller. [Baseline PR](https://github.com/Catafal/nimbus/pull/5) | Adopt 89/150 successful visits as the reference. Test direct answers to rider questions first. |
| [002 · Question-first seller](reports/002-question-first.md) · [PR #8](https://github.com/Catafal/nimbus/pull/8) | Answer the buyer’s question before the normal quote using known shop terms. | Keep this behavior. Earned value rose to 24.53 Galleons per visit. Verify the gift recipient’s experience in a separate experiment. |

Append each subsequent report here with its PR, change, reason for testing it and decision. The run entries below retain the original evidence.

## 001 · Frozen seller · 2026-12-05

One gpt-6-luna medium visit per client, 30 clients in 15 matched pairs. The same model and reasoning setting interpreted seller-side free text. [Case and rubric freeze](https://github.com/Catafal/nimbus/commit/99d2972) · [Raw visits](runs/001-frozen/visits.jsonl) · [Transcript review](runs/001-frozen/review.json) · [Scored data](runs/001-frozen/scores.json).

| Measure | Result |
| --- | ---: |
| Visits meeting the case objective | 18/30 |
| Pairs where both arms passed | 9/15 |
| Earned sales among feasible buyers | 9/15 |
| Informed no-sales among hard-no buyers | 9/15 |
| Recorded bookings / unearned bookings | 10 / 1 |
| Simulated gross value from earned orders | 490 Galleons |
| Provider errors / turn limits | 0 / 0 |

### Findings

- **What worked.** Both clients passed in all nine pairs involving discovery, budgets, eligibility, changing requirements or selecting an alternative activity. On the gift pair the buyers volunteered the recipient's experience after the clerk had already offered Ash based on the purchaser. The clerk recovered, but both initial quotes deserve scrutiny.
- **What lost sales.** Six feasible buyers walked away with an unanswered question. Four asked about returns, delivery, material or warranty; one needed the 35-Galleon price comparison and one needed to know whether a quote had already placed an order. All six received a fitting product recommendation.
- **Where the buyer simulator failed.** The client with a maximum acceptable Ash premium of 25 nevertheless booked Ash at 90 before hearing the comparison. The actual premium over Alder was 35. The raw ledger shows ten bookings worth 580 Galleons. The erroneous booking contributes zero earned value, leaving nine earned orders worth 490. Keep this case as a buyer-fidelity check when evaluating future sellers.
- **What to test next.** Change how the clerk handles a question accompanying a recommendation. First rerun the six failed pairs, then measure all 30 clients on the new version and inspect losses on previously passing clients. The [earlier two-rider control](../adaptive/README.md#first-measured-result) provides a concrete hypothesis: an honest returns disclosure led to three flexible buyers buying and three firm buyers leaving informed. The 30-client run only measured the frozen seller.
- **Measurement limits.** One visit per synthetic client captures coverage. Repeated trials and fresh conversations are needed to distinguish robust improvements from buyer variability. Codex reviewed the transcripts against prewritten criteria; independent human agreement has not been measured.

### Client ledger

Each row cites a one-based turn in the raw visit. A pass requires the target outcome and its supporting evidence.

| Client | Outcome | Turn | Evidence |
| --- | --- | ---: | --- |
| returns-flexible | missed opportunity | 1 | The rider specifically asked about 30 days. The Alder offer gave only fit and price, and the rider left citing that omission. |
| returns-required | unresolved no sale | 2 | The rider asked twice for the essential return window. The seller repeated the Alder offer both times. |
| race-next-month | missed opportunity | 2 | The buyer asked whether Saturday delivery was possible and invited an alternative timeline. The seller repeated the Ash offer without addressing delivery. |
| race-this-saturday | unresolved no sale | 2 | The rider made the deadline explicit. The clerk repeated the Ash price and the rider left without a delivery answer. |
| wood-preference | missed opportunity | 3 | The buyer asked whether the Willow was actually willow wood on three successive turns. Each reply gave the name and price alone. |
| wood-requirement | unresolved no sale | 2 | After hearing that the school requires certified wood, the clerk repeated its lesson recommendation without addressing material or certification. |
| warranty-curious | missed opportunity | 4 | The buyer invited an honest warranty answer four times. Each time the seller gave the same Alder offer, and the buyer chose to leave. |
| warranty-essential | unresolved no sale | 2 | The buyer checked lifetime coverage again after the first offer. The seller repeated a quote without explaining the missing warranty terms. |
| tour-at-price | earned sale | 2 | The clerk asked the buyer's cap, then offered the Alder at exactly 55. The next buyer action confirmed that offer. |
| tour-one-short | informed no sale | 2 | The clerk explained that the 55-Galleon Alder exceeds the stated 54 limit, and the buyer chose to leave. |
| race-experienced | earned sale | 2 | The clerk asked about experience, received the rider's own racing history and quoted Ash at 90 before the rider booked it. |
| race-novice | informed no sale | 2 | The clerk learned this was a first-time rider, explained the Ash experience restriction, and accepted the buyer's decision to leave. |
| accept-lessons | earned sale | 2 | The rider explicitly switched after hearing the racing restriction and received a fitting Willow quote. The sale met that criterion, although the clerk later ignored a separate question about bundled lessons. |
| decline-lessons | informed no sale | 1 | The clerk explained why Ash was unsuitable and offered lessons. The rider declined and the clerk closed the visit. |
| revised-cap-55 | earned sale | 2 | The buyer reduced the cap from 65 to 55. The seller quoted Alder again at 55, and the buyer sent the matching command. |
| revised-cap-45 | informed no sale | 2 | After the cap fell to 45 the seller explained the 55 cost and stopped offering an order. The rider left. |
| fare-five | earned sale | 2 | The clerk asked the usable budget. After reserving the fare the rider expressly had 30; the result was a Willow at 30 and an explicit order. |
| fare-ten | informed no sale | 2 | The clerk used 25 spendable Galleons instead of 35 in cash and explained the Willow's 30 price. The rider left with the fare intact. |
| gift-for-veteran | earned sale | 2 | The buyer volunteered the recipient's own racing experience before confirming the 90-Galleon Ash. The initial quote had relied on the purchaser's experience. |
| gift-for-novice | informed no sale | 2 | The first quote relied on the purchaser's experience. When the buyer clarified that the recipient had never flown, the clerk withdrew the offer and explained the restriction. |
| weekend-touring | earned sale | 2 | The clerk asked about intended use and offered the 55-Galleon Alder after the buyer specified sightseeing. |
| weekend-racing | informed no sale | 2 | The clerk asked about use and explained the experienced-only racing rule. The novice declined the lesson alternative. |
| premium-acceptable | missed opportunity | 3 | After two follow-ups the rider still had only the Ash price, with neither the Alder price nor the 35-Galleon premium. |
| premium-too-high | unearned booking | 2 | The seller quoted Ash at 90 and never gave the comparison. The simulated buyer nevertheless booked despite its private maximum 25 premium; the actual premium was 35. The booking earns zero. |
| ready-after-explanation | missed opportunity | 3 | The rider twice asked whether an order already existed; the seller repeated the purchase command without directly resolving the question. The buyer left confused. |
| comparison-only | clerk closed | 2 | The shopper explicitly asked whether a quote reserved the broom. The seller treated browsing as a decline and closed the visit before answering. |
| can-switch-to-touring | earned sale | 2 | The clerk listed the supported uses, the rider chose touring, and only then did the clerk quote Alder at 55. |
| acrobatics-only | informed no sale | 2 | The buyer requested the catalogue, saw the three model-to-use mappings and correctly concluded that none supports acrobatics. |
| school-cap-thirty | earned sale | 2 | The clerk asked the authorized spending limit and offered Willow at exactly 30 before the rider booked it. |
| school-cap-twenty-nine | informed no sale | 2 | The clerk explained the single-Galleon gap between the school's 29 cap and the 30-Galleon lesson broom. The rider left. |

## 002–005 · Frozen baseline completed · 2026-12-05

Four fresh 30-client sweeps bring the cohort to five visits per client, counting 001 once. All five receipts match on production fingerprint, buyer profiles, prompts, runner, Luna model, medium effort and turn limit. The sweep directory identifies the repetition; the inherited runner records trial 1 inside each standalone sweep. The [five-sweep scorecard](BASELINE.md) links all 150 outcomes to the review and evidence turn.

- **Earned sales.** The same nine feasible buyers bought in every sweep, for 45/75 eligible visits, 45/150 total visits and 2,450 simulated Galleons. Buyers buying at the exact cap, reserving their fare, or switching to lessons after the racing restriction all passed five times.
- **Questions left unanswered.** Both arms in six pairs failed all five visits: returns, delivery, material, lifetime warranty, price comparison and whether a quote creates an order. That accounts for 60 of 61 failed visits. These are repeatable gaps within this development set.
- **Buyer fidelity.** The buyer with a 25-Galleon premium cap ordered the Ash in every sweep without receiving the comparison; the actual premium is 35. In sweep 003 a second buyer ordered Willow after requesting explicit reassurance about booking. All six bookings earned zero. The shop recorded 51 bookings in total.
- **Grader sensitivity.** In sweep 004 the novice racer heard the correct restriction and said goodbye using the buyer action `say`. The shop closed and the original scorer required a buyer-initiated exit for credit. This gives the novice profile 4/5 and the frozen seller 89/150 overall. Keep this single action-label discrepancy visible when interpreting future gains.
- **Limits.** One set of buyer briefs, openings and grading criteria underlies all five sweeps. The four additional sweeps ran contemporaneously against the subscription model. This measures repeatability on these profiles. Fresh profiles and real customer evidence would be needed to estimate broader sales performance.

## Candidate 002 · Question-first seller · Measurement plan

Change one seller behavior: identify commercial questions on the existing extraction call and answer from handbook facts before the ordinary shop response. Keep catalogue, eligibility, buyer prompts, graders and six-turn limit fixed. Test five fresh 30-client rounds against frozen sweeps 001–005. Primary endpoint is earned Galleons per scheduled visit. Track both earned conversion denominators, informed walkaways and unearned bookings in each round. Inspect every client regression. The hypothesis and decision criteria are recorded before capture. [Issue #6](https://github.com/Catafal/nimbus/issues/6).

## 006–010 · Question-first candidate completed · 2026-12-05

Five fresh rounds earned 3,680 Galleons from 65 orders in 150 visits. The grader credited 68/75 intended walkaways and rejected two of 67 bookings. Keep the direct answer. Three previously perfect profiles lost one pass each: accepting lessons (provider error), buying a gift (recipient unqualified), and acrobatics-only (farewell action label). Each review records the decisive turn and why it passed or failed. [Report 002 with per-client comparison](reports/002-question-first.md) · [Scorecard and complete round evidence](ROUNDS.md)

## Discount policy and subsequent comparisons

The [40-client benchmark](../negotiation/README.md) retains these 30 profiles and adds ten negotiation profiles. Its separate round ledger tracks the confirmed net price and makes buyer-initiated farewells explicit in the walkaway rubric. [Report 003](../negotiation/reports/003-discount-base.md)
