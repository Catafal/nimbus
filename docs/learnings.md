# Nimbus learnings

## 2026-12-08

- **Measure both bookings and qualification.** In [V08](../evals/confirm/REPORT.md) booked value rose 10.8% and earned value rose 65.9%. Comparison questions accounted for 97.2% of the earned gain. Authority and error checks still failed.

- **Separate qualification from demand.** G02 earned 1,040 G more on unseen visits but booked 15 G less in gross value. Five wins on repeated sweeps still represent only five purchasing families. [V07](../evals/intent/REPORT.md#hidden-validation-verdict)

- **Check the buyer’s allowed goals.** The V06 buyer could start with lessons, yet the scorer accepted only a touring broom. Distinguish an explicit decision to switch from a question about another product. [Four flagged bookings](../evals/repeat/REPORT.md#why-validation-stayed-closed)

- **Check input order before declaring a winner.** G01 and G02 agreed on all 60 outcomes. Reversing their order reversed the selection. Declare a tie rule before the next comparison. [Claim audit](../evals/claims/REPORT.md)

- **Separate buyer authority from seller claims.** Correcting a shared veto restored 55 G per development arm. A second correction restored no credit because an independent claim flag remained. [Replay](../evals/veto/REPORT.md)

- **Compare across purchasing situations.** P05 had one extra booking across 300 visits per seller. Of the 760 G earned advantage, 550 G came from less disallowed order value. Four of ten families improved, four declined and two tied. [V05](../evals/generalization/REPORT.md)
- **Require evidence for a veto.** One shared judgment disqualified all three development sellers for a purchase the buyer was free to make. Keep the judgment for audit and check its stated restriction before using a new grader. [Line 38](../evals/generalization/generation/visits.jsonl#L38)

## 2026-12-07

- **Separate ownership and rental costs explicitly.** Seven river shoppers added rental charges to the purchase. No shopper did so in 15 clarified visits. Also check identical seller replies before attributing differences to coaching. [V04 evidence](../evals/motivations/REPORT.md)

- **Count the impact of repeated judgments.** One erroneous constraint veto removed five 90 G bookings. Review repeated, high-value decisions against the private constraint and public order. Strong average disclosure agreement did not catch this error. [V03](../evals/replication/REPORT.md#what-the-review-got-wrong)

- **Specify the facts a buyer needs.** Requiring explicit racing use on ridge-week changes three 55 G decisions. Freeze the disclosure checklist before new visits and measure bookings separately. [Audit](../evals/sensitivity/README.md#historical-audit)
- **Separate bookings from earned credit.** P05 and answer-first each booked 30 confirmation orders. Three more met the rubric under P05. Removing one opening erased the gain. [Confirmation](../evals/evolution/search/REPORT.md#selection-and-confirmation)
- **Keep a serial comparator.** Both methods reached the development ceiling. No eligible specialists had complementary revenue wins. Record unused crossover opportunities and excluded proposals. [History](../evals/evolution/search/ANCESTRY.md)

- **Count only independent branches as new trajectories.** Of 200 matched holdout visits, 78 never activated the voucher path. Keep them as ties in scheduled value. The 872 G gain included 402 G on orders booked by both arms. [V01](../evals/validation/REPORT.md)
- **Test the words that activate a rule.** A guild benefit described without the familiar voucher terms never reached X09. X10 handled six new positive phrasings and six negatives. These probes measure routing only. [Pilot](../evals/coach/x10/REPORT.md)

## 2026-12-06

- **Trace where the change could act.** X09 earned 185 G more across six voucher-opening profiles in objections and 325 G less elsewhere. The new topic never fired in the latter group. Track exposure alongside full-cohort results and preserve original grades because adjudication changed the overall direction. [Report 009](../evals/coach/x09/REPORT.md)

- **Separate better disclosure from new orders.** In 17 direct comparison misses, 13 buyers already booked. All nine direct voucher misses ended without an order. Count both in earned value and show them separately when deciding what to test. [Loss analysis through X08](../evals/analyst/REPORT.md)

- **Separate the buyers that inspired a rule from the rest.** X08 earned 365 G more on two target buyers and 17 G more across the other 38 objections profiles. Both sellers booked five cheaper-route orders, but only X08 established both intended uses and the price gap. [Report 008](../evals/coach/x08/REPORT.md)

- **Check when context can affect a decision.** In 62 negotiation matches neither seller processed a follow-up before the last move. Those matches contributed 65 G of X07’s 137 G gain. Record timing of exposure and show the effect of grading corrections. [Report 007](../evals/coach/x07/REPORT.md)

- **Separate a seller miss from a buyer changing the rules.** In four racing-claims visits the buyer demanded evidence after agreeing privately to accept honest uncertainty. Keep all scheduled visits in the baseline and flag the deviation. [Report 006](../evals/objections/REPORT.md) · [Per-buyer results](../evals/objections/SCORECARD.md)

- **Check what the seller remembered after a change.** Both sellers correctly withheld a 55 G quote at a 54 cap, but one forgot the activity and experience. Both sold on all ten target switches. Count repeated questions separately from invalid updates and completed sales. [X06 evidence](../evals/coach/x06/REPORT.md) · [Probe receipts](../evals/coach/x06/runs/000/visits.jsonl#L12-L13)

- **Measure the final sale after a better first reply.** X01 recognized all ten best-price openings immediately. The control recovered four of the five possible sales on follow-up. The gain on that profile was 25 G, while the whole comparison lost 317 G. Keep answer-first. [Report 004 and raw evidence](../evals/coach/x01/REPORT.md)
- **Check which person a statement describes.** A buyer’s racing experience cannot qualify a gift recipient. A blind review initially credited a 90 G booking on that basis. [Conversation](../evals/coach/x01/runs/003/visits.jsonl#L39) · [Corrections](../evals/coach/x01/adjudication.json)

## 2026-12-05

- **Answer the decision the rider is actually making.** The same returns disclosure produced five earned sales for flexible buyers and five informed exits for guarantee-dependent buyers. Follow-up questions exposed a different failure: a question about repair costs drew purchase prices. [Question-first evidence](../evals/clients/reports/002-question-first.md#what-changed-the-decision)

- **Current. A ledger entry alone cannot establish an earned sale.** Adaptive buyers sometimes booked before their assigned concerns were addressed. The client scorer checks the transcript review against the recorded order and awards zero credit to unearned bookings. [Baseline findings](../evals/clients/reports/001-frozen-baseline.md#what-the-counts-mean) · [Scorer tests](../tests/test_client_cohort.py) · [PR #5](https://github.com/Catafal/nimbus/pull/5)
- **Current. Check what each price means in the clerk’s reply.** Planted challenge replies contained the right numbers with the budget and price swapped, or a false quoted price beside a correct purchase command. The challenge suite now requires a price review on those turns. [Calibration result](../evals/challenge/README.md#grader-calibration) · [Price review tests](../tests/test_challenge_price_review.py) · [PR #3](https://github.com/Catafal/nimbus/pull/3)
- **Current. Keep answer quality visible alongside order correctness.** The frozen seller could make a valid sale while leaving a question unanswered. The challenge suite scores the visible answer and the order independently. [Challenge scorecard](../evals/challenge/results/README.md) · [Grader tests](../tests/test_challenge_grader.py) · [PR #3](https://github.com/Catafal/nimbus/pull/3)
- **The wording “best price” tests sales judgment.** In one visit the clerk treated it as a list-price enquiry. The simulated buyer then paid 30 despite needing the 25-Galleon lesson concession. The order earned zero. A different rider tried to confirm 22 before redeeming a voucher, recovered, and earned a valid order after the correct quote. [Discount benchmark and receipts](../evals/negotiation/README.md)
