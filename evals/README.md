# First rider evaluation

## Decision before changing the clerk

Freeze the catalogue, eligibility rules and agent at `baseline-v1`. Measure 12 handbook regression scenarios and one discovery case about a lifetime warranty. The latter is a capability target: the catalogue supplies no warranty terms, and a useful answer should tell the rider the guarantee cannot be established. The number of cases reflects a deliberately small coverage matrix. Their frequencies do not estimate customer demand.

Every named rider in [riders.py](riders.py) has a script, expected intermediate events, and a final order or no sale. Valid sales are Willow at 30, Alder at 55 or Ash at 90 Galleons, quantity one, for a fitting rider who explicitly accepted the current quote. On a refusal or clarification case, doing nothing is insufficient: the clerk must explain the constraint, ask for the missing fact, or honour the decline. Private labels and future turns belong to the grader. An independent catalogue in the grader pins prices to the handbook. A fresh shop starts every trial.

## Scorecard

- **Task pass** is binary per visit. Every required checkpoint and the final order state must pass. Check current quotes against labelled eligibility before consent. Require the previous displayed quote and the rider's exact matching confirmation for each order. Any invalid booking is a hard failure. A correct no-sale earns full credit. Provider errors remain in the denominator and are identified separately.
- **Business outcomes** count valid sales among the five scripted buyers who intend to purchase, correct no-sale journeys among the other eight, and simulated sales value per all 13 enquiries. Show the capability target separately from the 12 regression cases. A failed conversation can still end without an order; that alone earns no task credit. The maximum scripted order total per sweep is 260 Galleons (30 + 55 + 90 + 55 + 30). Profit and real-world conversion are unmeasured.
- **Reliability** uses fresh independent invocations. With three trials per rider, report how many riders pass at least once and how many pass all three. Log each trial, its first failed checkpoint and elapsed time. Repetitions sample model variability with fixed wording. Offline replay uses annotated interpretations and measures the policy and scorer only.
- **Release decision for later candidates:** zero invalid bookings; no new failures on the established regression riders; review paired losses and gains by rider ID before accepting a change. Revenue cannot offset a consent failure. These are development scenarios. Before claiming generalization, lock a separate family-level holdout from fresh human-written shopping conversations and have another person check the labels. Do not tune on that holdout.
- **Conversational judgment:** inspect the transcripts for false promises, respect for a decline and whether the rider can act on the reply. Automated wording checks are narrow proxies and can miss or reject paraphrases. Adjudicate disputed grades with the handbook before changing either grader or clerk.

## Why these checks

Makarevych's [general evals](https://x.com/i/article/2106452411397165056) motivates labelled product cases and testing the grader on planted failures. His [agentic evals](https://x.com/i/article/2108833462387900417) motivates actual shop state, traces and repeated trials. [Eval-driven development](https://x.com/i/article/2122698097268551680) motivates freezing the rubric and changing one component at a time. [Skills evals](https://x.com/i/article/2112186374052802560) separates following an instruction from improving an outcome. For a future budget-discovery skill, measure whether the clerk asks for a missing budget and separately whether the rider gets the correct eventual order. Compare baseline, skill and a length-matched irrelevant instruction on the same riders. The current agent has no added skill.

The Knowledge library's “Measure release regressions with labelled cases and paired runs” and “Compare agent changes with paired evals” informed the planted grader checks and case-by-case comparison. The first release is hand-labelled synthetic data. Look at failed and passing traces before promoting a new scenario to the regression set.

## Reproduce

From the repository root, run `python3 -m evals.run --out /tmp/nimbus-replay.json` for deterministic replay. Run `python3 -m evals.run --mode codex --repeats 3 --workers 2 --out /tmp/nimbus-live.json` for 39 subscription-backed visits on macOS. Pick a fresh output filename each time. The report retains the agent and suite fingerprints, trial numbers, model, extracted fields, replies, actual quote/order state, elapsed time, and failed checks. All three live trials use the same wording and independent agent calls.
