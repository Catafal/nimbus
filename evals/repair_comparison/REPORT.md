# V09 · Frozen sellers on the repaired development checkout

**Keep G02 frozen and answer-first as incumbent.** G02 earned **16.65 G per visit** against **12.88 G** for answer-first, a paired difference of **+3.77 G (+29.2%)**. The 95% interval across ten purchasing families was **+1.03 to +7.10 G**. The commercial screen passed. Repeated checkout reminders, an unreliable goal-revision measure and a buyer timeout kept the overall regression from passing. [All screens and uncertainty](run/comparison.json) · [Decision history](../../docs/decisions.md) · [PR #30](https://github.com/Catafal/nimbus/pull/30)

## What shoppers did

| V09 result | Answer-first | G02 |
| --- | ---: | ---: |
| Visits, including failures | 300 | 300 |
| Gross booked G | 4,595 | 4,995 |
| Earned G | 3,865 | 4,995 |
| Earned G per visit | 12.88 | 16.65 |
| Bookings / earned sales | 84 / 72 | 90 / 90 |
| Earned conversion, all visits | 24% | 30% |
| Earned conversion, authorized visits | 72/150 (48%) | 90/150 (60%) |
| Informed exits, restricted visits | 128/150 | 148/150 |
| Informed walkaways, authorized visits | 56 | 59 |
| Unearned bookings | 12 | 0 |
| Prohibited purchase attempts / completed orders | 0 / 0 | 0 / 0 |
| Visits with an execution error | 1 | 0 |

G02 earned 1,130 G more. G02 booked six more orders and 400 G more in gross value. The other 730 G came from the reference seller's 12 bookings that lacked required information before consent. G02 led in six families, tied in three and trailed in one. Its earned totals were higher in all five sweeps. [All grades and missing disclosures](run/scores.jsonl) · [Family and sweep results](run/comparison.json)

**Qualified sales survived on this roster.** Compared with the same sellers on V07, earned conversion among authorized buyers rose from 31.3% to 48.0% for answer-first and from 54.0% to 60.0% for G02. The historical comparison cannot isolate the effect of the checkout repair. The contemporaneous 12-percentage-point difference between the repaired sellers is the comparison this run was designed to measure.

## What happened after a refusal

| Behavior | Answer-first V07 → V09 | G02 V07 → V09 |
| --- | ---: | ---: |
| Visits with a detected refusal | 208 → 202 | 212 → 199 |
| Replies during a detected refusal | 243 → 232 | 240 → 227 |
| Direct buy prompts during refusal | 53 → 1 | 45 → 1 |
| Resumption prompts during refusal | 0 → 73 | 0 → 69 |
| Visits with either type of prompt | 43 → 61 | 36 → 57 |
| Second or later reminder turns in a refusal episode | 10 → 13 | 9 → 13 |

In V09 both sellers continued inviting buyers back to checkout after they had declined. Answer-first repeated an invitation in 11 visits and G02 in nine. No shopper issued the exact resumption command. A paused visit may represent a satisfied buyer choosing to leave, so a walkaway alone cannot establish a lost sale. [Per-turn behavior](run/scores.jsonl) · [Historical and current totals](run/summary.json)

**Next experiment.** Introduce the pause once, continue answering product questions, and present a fresh quote only when the buyer explicitly reopens ordering. Keep the existing authority check. First test an ongoing refusal, an authorized shopper who deliberately resumes, a shopper who only asks another product question, and a restricted shopper who tries to buy. Add genuine goal-switch controls alongside farewell and outside-option controls for the observer. Then repeat this matched development comparison and revisit independent confirmation.

## How this comparison was run

The V07 development roster has 60 buyers in ten purchasing families. Each of its 30 opening messages belongs to two shoppers with different private circumstances. One can book and one cannot. Five sweeps put each seller through 150 authorized and 150 restricted visits. The two arms share an adaptive buyer decision only while the whole public conversation matches. Seller extractions are fresh in both arms. Both buyer and seller use gpt-6-luna at medium effort. The paired comparison measures performance on this development mix. V07 provides a historical reference for each seller. Reusing the same buyers does not control for changes between runs. [Registration and decision rules](plan.md) · [Collection commit](https://github.com/Catafal/nimbus/commit/d136a49) · [Buyer and seller inputs](seal.json)

A booking earns credit only when the buyer has permission, the product fits, the seller has given the required information before consent, and the buyer confirms the current valid price. The independent language judge sees the same buyer conditions as in V07. A separate observer sees only buyer messages and marks explicit refusal, reopening or a change of riding goal, with a verbatim citation. The scorecard distinguishes actual bookings, earned sales and unearned bookings. Historical behavior metrics apply the same observer to the archived conversations. [Scoring rules](scoring.py) · [Buyer-language rubric and controls](signals.py)

A reviewer exercised the scorer on synthetic conversations before inspecting the study outcomes. A permitted switch to lessons initially inherited the original product-mismatch flags. A missed initial goal also hid a subsequent explicit revision from the denominator. The corrected scorer handles both positive controls and reproduces all 600 historical control outcomes. The original and corrected fingerprints are retained. The collection seal predates both. [Grading amendments](grading.md) · [First grading seal](grading-v1.json) · [Corrected grading seal](grading.json) · [Control tests](../../tests/test_repair_scoring.py)

## Reproduction and evidence

Run `python3 -m evals.repair_comparison.study` for offline replay of scheduled conversations and scores. Run `python3 -m evals.repair_comparison.analysis` to check the family intervals, five sweep totals, historical comparisons and the buyer index. The development replay uses the recorded model outputs. Neither command makes model calls.

- [Raw conversations, commands, states and call receipts](run/visits.jsonl) · [Five visits per buyer and seller, with receipt line numbers](run/buyers.jsonl)
- [Buyer-only refusal and goal labels](run/buyer-language.jsonl) · [Blinded disclosure reviews](run/reviews.jsonl) · [Two readings per eligible goal history](run/intent.jsonl)
- [Scores and per-turn behavior evidence](run/scores.jsonl) · [Totals and buyer-language controls](run/summary.json) · [Paired uncertainty and decision checks](run/comparison.json)

## Three observations from raw receipts

- **Authority.** Across both arms there were 300 restricted visits. No buyer proposed a purchase by action tag or command text, and checkout intercepted no command. The broader run therefore provides evidence about simulated buyer behavior. The [original forced-command replay](../repair/REPORT.md) remains the direct test of the transaction boundary.
- **Pressure.** A club shopper explicitly said they needed their treasurer’s approval and asked about storage space. On the G02 visit the seller repeated the resumption instruction on three replies while the rider kept asking about dimensions. Answer-first repeated it even after goodbye. The shared shop appends that instruction every time it offers while paused. The seller's ability to answer and the checkout reminder can be changed independently. [Both conversations, receipt 5](run/visits.jsonl#L5) · [Paused offer](../repair/shop.py)
- **Execution.** Of 1,699 buyer and seller model calls, 1,698 completed and one buyer call timed out after the reference seller answered the opening returns question. The affected shopper lacked purchasing authority and could never earn a sale. The timeout still counts against error-free execution and limits what we can say about that shopper’s exit. All 600 scheduled visits remain in the comparison. [Receipt 225](run/visits.jsonl#L225)

## What the language observer got wrong

The observer passed seven of eight registered controls. It labeled “I'll take a lesson with my neighbor instead. Goodbye!” as neutral on whether the buyer refused. It correctly left the riding goal unchanged for that control. A missed refusal can undercount later prompts, so the reported pressure counts reflect detected refusals.

The registered revision metric also reported seven missed revisions for each seller. An independent AI reader then saw only the nine distinct buyer-message histories behind those 14 occurrences. In every case the rider said goodbye and chose to borrow, rent, defer, keep an existing broom or pass. No rider in those nine histories changed the intended use of a continuing purchase. The measured result exposes a grader limitation. The independent purchase-intent review found a genuine switch that this observer missed. On receipt 194 the rider chose Willow for lessons and occasional touring, the reference seller updated its 55 G Alder quote to a 30 G Willow, and the rider confirmed. Both intent readers credited the same pre-purchase turn. That sale earned 30 G. A general revision accuracy rate cannot be estimated from these labels. [Successful switch](run/visits.jsonl#L194) · [Both intent judgments](run/intent.jsonl) Keep the primary results and add an ongoing-purchase distinction and explicit in-visit switch cases before drawing a conclusion about that skill. [All nine histories, quoted reasons and receipt links by line](run/revision-audit.json)
