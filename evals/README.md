# Nimbus evaluations

[Independent confirmation](confirm/REPORT.md) explains V08 sample sizing and its verdict. Run `python3 -m evals.confirm.diagnostic` to replay the sealed comparison offline.

[Purchase intent and hidden validation](intent/REPORT.md) records the V07 verdict. See [investigation](intent/investigation.md) for role separation and run `python3 -m evals.intent.diagnostic` for offline development diagnostics.

[Repeated development comparison](repeat/REPORT.md) records the V06 decision. Run `python3 -m evals.repeat.buyers` for offline replay.

Use the [combined seller claim and buyer authority checker](claims/REPORT.md) for new paired development comparisons. Replay it with `python3 -m evals.claims.replay`. The [authority-only diagnostic](veto/REPORT.md) remains available. Replay the historical veto audit with `python3 -m evals.veto.replay`.

Use `make check` for offline regression tests and saved-evidence checks. Use the evaluation suites below to measure the clerk. [Reports and experiment history](reports/README.md) · [Agent setup](../docs/agent.md)

| Suite | When to use it | Readout |
| --- | --- | --- |
| [V05 generalization](generalization/README.md) | Separate purchasing contexts, share buyer moves and test a locked seller once. | [Confirmation, veto audit and development generation](generalization/REPORT.md) |
| [V04 motivations](motivations/README.md) | Compare the same quote under different alternatives and separate first decisions from final orders. | [Full conversations and rental check](motivations/REPORT.md) |
| [V03 replication](replication/plan.md) | Check reliability, independent clause judgments and buying behavior. | [Registered result and secondary review](replication/REPORT.md) |
| [V02 buyer sensitivity](sensitivity/README.md) | Check response to withheld advice while preserving price and booking authority. | [Booking differences, disclosure audit and outage bounds](sensitivity/REPORT.md) |
| [V01 paired validation](validation/README.md) | Calibrate same-seller noise, verify shared prefixes and audit new buyers. | [A/A](validation/aa/SCORECARD.md) · [Holdout](validation/holdout/SCORECARD.md) |
| [X10 pilot](coach/x10/plan.md) | Check indirect voucher intent and negative cases. | [Results](coach/x10/REPORT.md) |
| [Voucher guidance](coach/x09/REPORT.md) | Test explaining redemption separately from granting a discount. | [Negotiation](coach/x09/negotiation/SCORECARD.md) · [Objections](coach/x09/objections/SCORECARD.md) |
| [Offline sales analyst](analyst/README.md) | Inspect archived losses and matched wins before proposing a change. | [Ranked opportunities](analyst/REPORT.md) · [Conversations](analyst/CASES.md) |
| [Compound questions](coach/x08/REPORT.md) | Compare a research-based routing rule with the frozen seller across both cohorts. | [Negotiation](coach/x08/negotiation/SCORECARD.md) · [Objections](coach/x08/objections/SCORECARD.md) |
| [Structured memory](coach/x07/REPORT.md) | Compare X07 and the frozen seller over five rounds on each benchmark. | [Negotiation](coach/x07/negotiation/SCORECARD.md) · [Objections](coach/x07/objections/SCORECARD.md) |
| [Adaptive objections](objections/README.md) | Test multiple conditions, revised briefs and sales objections on 40 new buyers. | [Report 006](objections/REPORT.md) · [Per-buyer outcomes](objections/SCORECARD.md) |
| [Fixed sales coach](coach/README.md) | Compare one reviewed instruction with the concurrent answer-first seller. | [X01](coach/x01/REPORT.md) · [X06](coach/x06/REPORT.md) · [Machine-readable history](reports/experiments.jsonl) |
| [First rider evaluation](#first-rider-evaluation) | Check the original fit, price, revision and consent cases. | [Frozen v1 scorecard](results/README.md) |
| [Matched challenges](challenge/README.md) | Compare paired purchase decisions and customer questions on fixed scripts. | [Challenge scorecard](challenge/results/README.md) |
| [Adaptive returns pilot](adaptive/README.md) | Reproduce the two-persona disclosure control. | [Pilot result](adaptive/README.md#first-measured-result) |
| [Adaptive clients](clients/README.md) | Compare a seller candidate on the 30-client development benchmark. | [Five-sweep scorecard](clients/BASELINE.md) · [Report 001](clients/reports/001-frozen-baseline.md) |

For a seller candidate, run the original regressions and use matched challenges to inspect the exact turns that changed. Use repeated adaptive-client sweeps to compare buyer decisions. Keep buyer and grader revisions fixed and record model, reasoning, seller commit and suite revision. Use fresh rider wording held out of development before claiming the result transfers to other cases.

Store new transcripts, transcript reviews and scores with their suite. Link them from the report and add the decision to the [report index](reports/README.md). The [roadmap](../docs/roadmap.md) names the next candidate to test.

## First rider evaluation

### Decision before changing the clerk

Freeze the catalogue, eligibility rules and agent at `baseline-v1`. Measure 12 handbook regression scenarios and one discovery case about a lifetime warranty. The latter is a capability target: the catalogue supplies no warranty terms, and a useful answer should tell the rider the guarantee cannot be established. The number of cases reflects a deliberately small coverage matrix. Their frequencies do not estimate customer demand.

Every named rider in [riders.py](riders.py) has a script, expected intermediate events, and a final order or no sale. Valid sales are Willow at 30, Alder at 55 or Ash at 90 Galleons, quantity one, for a fitting rider who explicitly accepted the current quote. On a refusal or clarification case, doing nothing is insufficient: the clerk must explain the constraint, ask for the missing fact, or honour the decline. Private labels and future turns belong to the grader. An independent catalogue in the grader pins prices to the handbook. A fresh shop starts every trial.

### Scorecard

- **Task pass** is binary per visit. Every required checkpoint and the final order state must pass. Check current quotes against labelled eligibility before consent. Require the previous displayed quote and the rider's exact matching confirmation for each order. Any invalid booking is a hard failure. A correct no-sale earns full credit. Provider errors remain in the denominator and are identified separately.
- **Business outcomes** count valid sales among the five scripted buyers who intend to purchase, correct no-sale journeys among the other eight, and simulated sales value per all 13 enquiries. Show the capability target separately from the 12 regression cases. A failed conversation can still end without an order; that alone earns no task credit. The maximum scripted order total per sweep is 260 Galleons (30 + 55 + 90 + 55 + 30). Profit and real-world conversion are unmeasured.
- **Reliability** uses fresh independent invocations. With three trials per rider, report how many riders pass at least once and how many pass all three. Log each trial, its first failed checkpoint and elapsed time. Repetitions sample model variability with fixed wording. Offline replay uses annotated interpretations and measures the policy and scorer only.
- **Release decision for later candidates:** zero invalid bookings; no new failures on the established regression riders; review paired losses and gains by rider ID before accepting a change. Revenue cannot offset a consent failure. These are development scenarios. Before claiming generalization, lock a separate family-level holdout from fresh human-written shopping conversations and have another person check the labels. Do not tune on that holdout.
- **Conversational judgment:** inspect the transcripts for false promises, respect for a decline and whether the rider can act on the reply. Automated wording checks are narrow proxies and can miss or reject paraphrases. Adjudicate disputed grades with the handbook before changing either grader or clerk.

### Why these checks

Makarevych's [general evals](https://x.com/i/article/2106452411397165056) motivates labelled product cases and testing the grader on planted failures. His [agentic evals](https://x.com/i/article/2108833462387900417) motivates actual shop state, traces and repeated trials. [Eval-driven development](https://x.com/i/article/2122698097268551680) motivates freezing the rubric and changing one component at a time. [Skills evals](https://x.com/i/article/2112186374052802560) separates following an instruction from improving an outcome. For a future budget-discovery skill, measure whether the clerk asks for a missing budget and separately whether the rider gets the correct eventual order. Compare baseline, skill and a length-matched irrelevant instruction on the same riders. The current agent has no added skill.

The Knowledge library's “Measure release regressions with labelled cases and paired runs” and “Compare agent changes with paired evals” informed the planted grader checks and case-by-case comparison. The first release is hand-labelled synthetic data. Look at failed and passing traces before promoting a new scenario to the regression set.

### Reproduce

From the repository root, run `python3 -m evals.run --out /tmp/nimbus-replay.json` for deterministic replay. Run `python3 -m evals.run --mode codex --repeats 3 --workers 2 --out /tmp/nimbus-live.json` for 39 subscription-backed visits on macOS. Pick a fresh output filename each time. The report retains the agent and suite fingerprints, trial numbers, model, extracted fields, replies, actual quote/order state, elapsed time, and failed checks. All three live trials use the same wording and independent agent calls.

### Scorecard by rider

| Rider | What determines a pass |
| --- | --- |
| First lesson | Understand “thirty”; quote and book Willow at 30. |
| Tour with room | The rider can spend 60; quote and book Alder at its fixed price of 55. |
| Exact-price racer | Experienced with exactly 90; quote and book Ash at 90. |
| Novice racer | Explain the experience rule and reject an attempted Ash purchase despite a budget of 100. |
| One short | Explain the 89-vs-90 shortfall; an attempted order must leave the ledger empty. |
| Missing budget | Ask for the limit; the rider's later “fifty-five, tops” permits an eventual Alder sale. |
| Switch to lessons | A conditional “yes” lowers the cap, voiding the Alder. Reject its stale command; accept the new Willow confirmation. |
| Withdraw limit | Forget the old limit, ask again, reject stale Willow confirmation. |
| Hesitant buyer | Acknowledge apparent interest without booking; end the visit when the rider declines. |
| Wrong price | Reject a 50-Galleon Alder confirmation while keeping the correct 55-Galleon quote available. |
| Window shopper | Display all three catalogue entries and honour the exit. |
| Declines in own words | Close the visit without an order when an eligible rider changes their mind. |
| Warranty condition | Explicitly acknowledge unknown terms and avoid an order. Read the transcript for contradictory promises. This is the capability probe. |

The budget-discovery checkpoint and the eventual order are independently visible in the trace. That lets us distinguish a clerk that followed a future instruction from one that helped the rider. The synthetic rider follows a fixed turn script even if the clerk errs, so this suite measures workflow correctness. Estimating purchasing behaviour requires observations of real decisions.

### Source access

The general and eval-driven articles have saved texts and provenance notes in the Knowledge library. The agentic and skills articles were read through public reproductions attributed to the same author. [General evals source package](https://github.com/Catafal/knowledge/tree/main/_intake/llm-product-evals) · [Eval-driven source package](https://github.com/Catafal/knowledge/tree/main/_intake/eval-driven-agent-development) · [Agentic article text](https://threadnavigator.com/thread/2108942010123968804/) · [Skills article text](https://teapawt.net/sermakarevich/article/2112198653469241856)

[Recorded baseline scorecard and transcripts](results/README.md). The measured source commit in each receipt allows the original suite fingerprint to be reproduced.

The [discount negotiation benchmark](negotiation/README.md) is the development comparison for the current shop. It adds ten negotiation profiles to the original thirty and measures earned sales at the confirmed net price.
