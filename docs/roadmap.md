# Nimbus roadmap

**Demo complete · 9 December 2026.** I’m Jordi Catafal. I froze engineering for the hiring demo and chose a recorded walkthrough as the next deliverable. These are my research decisions and the conditions I set for reopening release work. [Freeze decision](decisions.md#demo-freeze) · [Visual report](demo/nimbus-field-notes.pdf)

The current seller answers handbook questions before quoting. [`baseline-v1`](https://github.com/Catafal/nimbus/tree/baseline-v1) preserves the original catalogue-only clerk. The [report index](../evals/reports/README.md) records measured work and decisions. Track future work in [GitHub issues](https://github.com/Catafal/nimbus/issues).

## Adopted direction · 6 December 2026

I chose to use GEPA to improve the seller, starting with a fixed offline sales coach. The current reference is the answer-first seller under the discount policy, which earned 22.18 net Galleons per scheduled visit. The [fixed coach](../evals/coach/README.md) has produced its [first measured proposal](../evals/coach/x01/REPORT.md). Population search remains planned. [Method, diagram and promotion criteria](research/agent-optimization/README.md) · [Report 003](../evals/negotiation/reports/003-discount-base.md)

| Stage | What I chose to test | Evidence to advance |
| --- | --- | --- |
| 1 · Fixed coach | Pin the coach and research inputs. Reserve unseen cases before tuning. Start with X01, distinguishing a deal request from a spending cap. | One reviewable seller change, a counterexample, a registered comparison and reproducible results against the concurrent incumbent. |
| 2 · Isolate what helped | Compare coaching from conversations alone with coaching that also uses sales research. Keep the model and proposal budget equal. | Report paired gains, losses and uncertainty. Retain lessons supported by evidence. |
| 3 · Evolutionary search | Generate bounded seller variants, retain complementary specialists and retest combined candidates. | Compare the search with single-candidate coaching under the same budget. Keep the candidate history and cost. |
| 4 · Promotion | Check the locked finalist on fresh buyers. Repeat this check for each proposed release. | Require a defensible net gain, preserved informed exits and compliant transactions. Keep the incumbent on inconclusive results. |

**Deferred · Recursive self-improvement (RSI).** I deferred changes to the coach itself until repeated studies show that the fixed coach can improve the seller on unseen clients. Any future coach comparison should measure validated seller gain per unit of evaluation budget against the fixed coach. Pricing authority, grading and release decisions stay independent of search.

## Seller experiments

I adopted answer-first after five matched rounds. It merged in PR #8. Earned value rose from 16.33 to 24.53 Galleons per visit. [Report 002](../evals/clients/reports/002-question-first.md) · [Issue #6](https://github.com/Catafal/nimbus/issues/6) · [PR #8](https://github.com/Catafal/nimbus/pull/8)

[X01](../evals/coach/x01/REPORT.md) improved first-turn recognition but lost 1.585 G per visit against the concurrent control. I kept answer-first. [X06](../evals/coach/x06/REPORT.md) tested the field-revision rule independently. Both sellers earned every target sale and X06 earned 0.975 G less per visit overall. I kept the frozen seller and called for a separate multi-turn diagnostic before revisiting revisions and repeated questions.

I planned to test gift-recipient qualification separately as X02. Ask who will ride a gift broom and verify that person's experience before quoting. A 90-Galleon Ash booking lacked that evidence in round 010. Use the same scorecard and retain the original buyer and grading rules so the next comparison can isolate the seller change.

The [sales coach research](research/hormozi-sales-coach/experiments.md) ranks an indirect deal-request clarification first among its proposed experiments and documents the evidence for prioritizing gift qualification when fit is the objective.

I chose both the [frozen 40-client benchmark](../evals/negotiation/README.md) and the [harder 40-client objections cohort](../evals/objections/README.md) for seller comparisons. I set five visits per buyer per arm, a concurrent control and separate scorecards. Keep later unseen shoppers in a separate version so they can measure generalization.

[X07](../evals/coach/x07/REPORT.md) tested structured memory on both cohorts. I kept answer-first and chose to test whether complete comparison and inspection answers help before adding live coaching. Preserve both frozen suites and report original and adjudicated outcomes.

[X08](../evals/coach/x08/REPORT.md) improved coverage on the two targeted objections but failed promotion. I held back X08 and prioritized the existing X02 gift-qualification proposal before adding a live adviser. Test whose experience controls eligibility when purchaser and rider differ.

The [offline retrospective](../evals/analyst/REPORT.md) separates that safety question from commercial upside. Comparisons lead on total earned value at stake, while voucher guidance leads on unbooked value and strict same-seller contrasts. I chose voucher guidance for X09 because all nine direct misses were unbooked.

[X09](../evals/coach/x09/REPORT.md) improved the targeted sales from 7/10 to 10/10. I kept answer-first and chose to test generalization on unseen voucher wording before considering adoption. Separate buyer-facing benefits from shifts on profiles where the rule never ran. Recipient qualification remains a separate safety question.

## 7 December 2026 · After the voucher holdout

[V01](../evals/validation/REPORT.md) validated X09 on the voucher mix. I kept answer-first in production because X09 still fell short of the broader release criteria. The [X10 pilot](../evals/coach/x10/REPORT.md) passed the indirect-language checks. The next commercial comparison needs fresh shoppers. Keep both frozen suites, include an incremental comparison with X09 and never reuse V01 as a fresh holdout.

## 7 December 2026 · After the first bounded search

[X10](../evals/evolution/REPORT.md) failed broad and safety checks. [X11–X13](../evals/evolution/search/REPORT.md) tested product comparisons, the contribution of research and bounded population search. I locked [P05](../evals/evolution/search/ANCESTRY.md) as the research lead and kept answer-first in production. The next decision requires more independent comparison openings and equal attention to negative controls. Keep P05 unchanged for replication. Require both broad checks before promotion. The indirect, selection and confirmation profiles are retired. Defer recursive improvement until repeated gains survive independent confirmation.

## 7 December 2026 · Measure buyer sensitivity before expanding

[Accepted decision and checks](../evals/sensitivity/plan.md). I froze P05 for comparison, kept answer-first in production and commissioned a grader audit and a buyer sensitivity check. I deferred more buyers, new generations and recursive coaching until the measurement could distinguish better explanations from new orders. Keep the old suites as regressions.

[V02 result](../evals/sensitivity/REPORT.md). Provider failures interrupted 137 of 180 visits. I required a subscription runner check on unrelated fixtures and a reconciliation of disclosure grading before replicating.

## 7 December 2026 · Replication decision

[V03](../evals/replication/REPORT.md) restored complete visits and passed the disclosure agreement threshold. The primary booking gain was four orders on one opening. The original requirement was six across at least two with a positive lower bound. I kept P05 and the incumbent fixed and chose to test buyer sensitivity to matched first replies with independent outside options before selecting a new generation. [Decision history](decisions.md)

## 7 December 2026 · Buyer motivation check

[V04 and V04-R](../evals/motivations/REPORT.md) show that first decisions respond to advice and outside options. The main conversation comparison still lacks breadth. I kept the frozen sellers and adopted the clarified alternative-cost language for independent buyers. Check actual buyer understanding before treating any higher conversion as a seller gain. Human calibration remains open.

## 8 December 2026 · Proposed confirmation before further selection

[Why pause with a 74% gain?](decisions.md#8-december-2026--why-pause-with-a-74-gain) I proposed a direct comparison of the locked sellers on fresh situations, sharing buyer actions until the conversation diverged. I kept V04’s original decision on record.

## 8 December 2026 · Accepted split for generalization

I approved three separate buyer groups and a fresh test for any new finalist.

[Decision and evidence](decisions.md#8-december-2026--three-evaluation-populations) · [V05 registration](../evals/generalization/plan.md)

1. Keep all prior suites as regressions. Use 60 development buyers for learning, 30 validation buyers only for a locked finalist and 60 one-use test buyers for the already frozen P05 comparison. Split by purchasing context before writing dialogue.
2. Compare answer-first with itself, then compare P05 directly with answer-first. Reuse buyer responses while the full visible history matches. Measure earned G per visit and report variation by independent purchasing family.
3. Retire that confirmation cohort. Run a bounded development generation using only public development feedback. Select on development evidence and send at most one nominee to validation. Never coach on validation outcomes.
4. Commission a fresh, independent test for a new winner and require broad regressions before deployment. Keep a human check on customer realism separate from simulated generalization.

**My decision after V05.** I retained answer-first, retired the one-use confirmation set and held both children back from validation. Before nominating a finalist, I chose to calibrate veto and unsupported-claim judgments on separate examples, lock the revised scorer and repeat development. [V05 results](../evals/generalization/REPORT.md) The 30 validation buyers have no recorded visits. Keep them out of coaching.

## 8 December 2026 · After the buyer authority replay

[Buyer veto verification](../evals/veto/REPORT.md) is implemented for paired scoring. The next measurement question is whether the remaining claim flags distinguish a fabricated promise from an honest refusal to confirm a term. I chose independent calibration and a development repeat with both checks frozen. I kept the original V05 confirmation set retired and held both children back from validation.

## 8 December 2026 · After seller claim calibration

The [claim replay](../evals/claims/REPORT.md) left G01 and G02 tied buyer by buyer. I chose a predeclared tie rule and five paired trials per development buyer against answer-first. Use the combined grader, record every round and reserve validation for one locked finalist. Track irrelevant follow-up answers separately from invented promises.

## 8 December 2026 · After V06

[Five sweeps](../evals/repeat/REPORT.md) produced no safe nominee. I chose to test how buyers change goals, including explicit switches, exploratory questions and ambiguous replies. Align the allowed products with that behavior and prevent simultaneous set and clear operations on one field. Repeat development with frozen checks before opening the 30 unused validation profiles.

## 8 December 2026 · After hidden validation

[V07](../evals/intent/REPORT.md#hidden-validation-verdict) used the one-use validation roster. I kept answer-first and required more independently authored purchasing contexts and a predeclared precision target for a transfer study. Keep the seller fixed, the five used validation families out of selection, and the set/clear conflict and post-refusal prompts in separate regression work.

## 8 December 2026 · After 64-context confirmation

[V08](../evals/confirm/REPORT.md) cleared commercial uncertainty for the registered simulated mix. I kept G02 frozen and retired the one-use confirmation panel. I chose new development fixtures for refusal handling, authority constraints and contradictory updates, followed by broader regressions before considering release.

## 9 December 2026 · After the failure investigation

I chose broader adaptive development regressions with the shared checkout and extraction repairs applied to both sellers. I asked to track attempts and completed forbidden purchases separately, alongside repeated order and resumption prompts after refusal, valid goal changes and earned conversion among authorized shoppers. I required fresh independent confirmation before promotion. [Evidence behind this decision](../evals/repair/REPORT.md)

## 9 December 2026 · After the paired development regression

I kept G02 frozen and chose to let the paused shop answer questions without repeating checkout instructions. I asked for a check that authorized shoppers could still explicitly reopen checkout and for a way to distinguish genuine changes of riding goal from farewells and outside options. I required another development comparison before commissioning an independent panel. [V09 results and decision](../evals/repair_comparison/REPORT.md)

## 9 December 2026 · After testing one checkout reminder

I kept both strategies fixed. Before reopening release work, I would reproduce the Willow order request with fresh wording from shoppers who ask about lessons and shoppers who explicitly choose the Willow. I would check the quote on the decision turn and the eventual order separately for both sellers. I would also investigate the model-call interruptions with a bounded transport rehearsal before another commercial comparison. I reserved unseen purchasing families for confirmation once the development checks clear. [V10 evidence and decision](../evals/quiet_pause/REPORT.md)
