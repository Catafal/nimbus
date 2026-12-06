# How Nimbus will improve its seller

**Decision adopted 6 December 2026.** Nimbus will use GEPA (Genetic-Pareto) to improve seller instructions through reflection and evolutionary search. Start with a fixed offline sales coach and a single proposed change. Introduce population search once the team can reproduce a coached comparison. Recursive self-improvement (RSI) is deferred. The [roadmap](../../roadmap.md) defines the milestones.

The starting seller is answer-first under the discount policy. It earned **4,435 / 200 = 22.175 net Galleons per visit** in the development reference. The amount displayed on the scorecard rounds to 22.18. This measurement predates coaching. [Report 003](../../../evals/negotiation/reports/003-discount-base.md) · [Current agent](../../agent.md)

## Improvement loop

The diagram shows the intended workflow. Begin with one candidate and a concurrent control. The archive can supply multiple parents once evolutionary search begins.

```mermaid
flowchart TD
    Research[Sales research and handbook] --> Coach[Fixed offline sales coach]
    Traces[Public development conversations] --> Coach
    History[Experiment history] --> Coach
    Coach --> Hypothesis[Diagnose a turn and propose one seller change]
    Hypothesis --> Candidate[Versioned seller candidate]
    Candidate --> Dev[Matched development runs against answer-first]
    Dev --> Gate{Rules respected and useful gains?}
    Gate -->|Rejected or uncertain| History
    Gate -->|Promising| Archive[Keep candidates with complementary strengths]
    Archive -->|Later generations| Coach
    Archive --> Select[Select a finalist on separate validation cases]
    Select --> Confirm[Compare locked finalist on fresh holdout]
    Confirm --> Decision{Independent evidence supports promotion?}
    Decision -->|Yes| Seller[Promote seller and record revision]
    Decision -->|No or inconclusive| Keep[Keep incumbent and retire exposed cases]
    Seller --> Traces
    Keep --> History
```

### What the coach can change

The coach works between experiments. Freeze its model, instructions, research snapshot, input format, proposal budget and selection procedure for each study. The experiment log grows as evidence accumulates. The coach can propose a revised seller instruction or context-selection rule. A reviewer decides which proposal to test. The live clerk continues to interpret customer messages and the shop remains responsible for prices, eligibility, vouchers, confirmation and booking. [Architecture](../../architecture.md) · [Commercial authority](../../ontology.md#discount-policy-v1)

1. **Diagnose the decision.** Read a successful and a failed development conversation up to the decision turn. List the public facts, uncertain inferences, missing evidence and feasible actions. Record the diagnosis before revealing the outcome. When extraction was not logged, label the inferred cause as a hypothesis.
2. **Teach one behavior.** Use the approved research snapshot and development feedback to propose a minimal change. Record the parent version, evidence turn, principle, predicted effect, counterexample and rejection condition. Keep private preferences, expected decisions, case IDs and future turns out of seller context. Restrict hidden cases to independent evaluation. [Coach design](../hormozi-sales-coach/sales-coach-design.md)
3. **Test and record.** Register the comparison before capture. Retain failed and inconclusive proposals alongside successful ones. Each report should link the candidate diff, run settings and budget, per-client results, transcript reviews, uncertainty, regressions and decision. Publish through the [experiment index](../../../evals/reports/README.md).

## Mathematical objective

For seller strategy $\pi$, client profile $i$ and repeat $t$, let $p_{it}$ be the confirmed net price in Galleons. Let $e_{it}$ equal one only when the grader credits an earned sale. Set the price to zero for a visit without an order. The reward, population objective and balanced development estimate are

```math
R_{it}(\pi)=p_{it}(\pi)e_{it}(\pi), \qquad
J(\pi)=\mathbb{E}_{i\sim D,\,t}[R_{it}(\pi)], \qquad
\widehat J(\pi)=\frac{1}{NT}\sum_{i=1}^{N}\sum_{t=1}^{T}R_{it}(\pi).
```

Here $D$ is the target buyer mix, and $t$ captures variation in repeated conversations. The frozen development mix weights 40 profiles equally, each with five visits. All 200 scheduled visits per arm count, including errors, walkaways and unearned bookings. The balanced sample contains 20 feasible purchases and 20 intended walkaways per round. Its average measures performance on that synthetic mix. [Frozen rubric](../../../evals/negotiation/rubric.md)

Choose the eligible seller with the highest expected earned net Galleons per visit. A buyer who correctly declines still contributes zero Galleons. Track informed exits among intended no-sales separately so the search can distinguish a helpful refusal from an unanswered question. Also report earned conversion across all and feasible visits, unearned orders among bookings, concessions, buyer deviations, errors, turns and inference cost.

For candidate $c$ and incumbent $b$, calculate the mean difference within each profile before averaging across the scheduled mix.

```math
d_i=\frac{1}{T}\sum_{t=1}^{T}\left[R_{it}(c)-R_{it}(b)\right],
\qquad \widehat\Delta=\frac{1}{N}\sum_{i=1}^{N}d_i.
```

Pair by profile and round. Show each round's difference and the effect of dropping each influential buyer pair. For a 95% bootstrap interval, resample the 20 shared-opening pairs as clusters, carrying both buyer conditions, all repeats and both sellers together. Report the limits of this estimate when few pairs drive the result. Five visits to one profile measure repeatability.

## How GEPA selects candidates

GEPA uses feedback from execution traces to revise prompts. It draws parents from candidates that excel on individual examples, which preserves specialist behaviors that a single aggregate ranking can discard. A later generation can combine compatible lessons and evaluate the resulting child. [Agrawal et al., ICLR 2026](https://proceedings.iclr.cc/paper_files/paper/2026/hash/0e9e708b6f48e14fd0ac29e167413f76-Abstract-Conference.html) · [Algorithm, sections 3.1–3.3](https://arxiv.org/html/2507.19457v1#S3)

Nimbus will adapt that selection rule to repeated sales conversations. For each eligible candidate, use a vector of per-profile scores. Each feasible profile contributes mean earned Galleons. Each intended walkaway contributes the fraction of informed exits. Compare candidates component by component. Candidate $a$ dominates $b$ when

```math
\forall i,\ s_i(a)\ge s_i(b)\quad\text{and}\quad
\exists j,\ s_j(a)>s_j(b).
```

Keep non-dominated specialists that lead on at least one profile for further exploration. For example, a version that correctly handles vouchers can contribute a lesson to one that recognizes negotiation intent. Record both parents and test the combined child afresh. Per-profile scores guide exploration. Promotion uses the commercial objective and the checks below.

## Evidence required for promotion

- **Development.** Use the [frozen 40 clients](../../../evals/negotiation/README.md) for diagnosis and regression testing. Interleave a fresh incumbent and candidate with identical buyer settings, grading, six-turn limit and commercial rules. The archived runner compares basic with answer-first. A new comparison harness must explicitly select the candidate and incumbent and save separate receipts.
- **Validation.** Before search, reserve independently authored situations, set a finite search budget, specify the minimum useful gain and acceptable harm margins, and declare the stopping rule. Select a finalist on a separate validation set. Repeated tuning on exposed cases can inflate apparent gains. [Dwork et al., 2015](https://pubmed.ncbi.nlm.nih.gov/26250683/)
- **Confirmation.** Lock the finalist before opening a fresh holdout. Blind reviewers to the arm and adjudicate changed orders and hard-no decisions. Block promotion on any observed unauthorized price, invalid consent, unsuitable order or unsupported promise. Audit buyer deviations and pressure after refusal. Require a positive commercially meaningful gain supported by the predeclared uncertainty rule and acceptable informed exits and unearned bookings. Keep the incumbent if the result is inconclusive. Retire exposed holdout cases and keep their transcripts out of coaching.

## First fixed-coach experiment

Start with **X01, recognizing indirect deal requests**. A buyer asking for the best available price can qualify for a 25-Galleon Willow. A buyer asking for the best broom under 30 has stated a cap. The latter should still receive the 30-Galleon quote. Change only the seller's interpretation of the request. Check the extracted intent and the resulting shop action, including invalid vouchers, stacking attempts, protected Ash prices and explicit refusals. [Experiment design and controls](../hormozi-sales-coach/experiments.md#run-x01-first)

Two lost 25-Galleon sales in Report 003 represent a possible recovery of 50 / 200 = **0.25 Galleons per visit** if every other outcome stays equal. Ten unnecessary 5-Galleon concessions would erase that entire gain. Test both effects. Treat improvement confined to one familiar wording as evidence for further study.

To isolate the value of expert research later, compare the current seller with two candidates generated by the same fixed coach under equal budgets. Give one coach run only conversation evidence and the other the same evidence plus a pinned sales-research snapshot. Compare the two coached candidates directly to estimate the contribution of that knowledge.
