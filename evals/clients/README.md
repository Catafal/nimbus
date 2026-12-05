# Adaptive client evaluations

[Five-sweep baseline and client ledger](BASELINE.md) · [Client experiment log](LOG.md) · [All reports](../reports/README.md) · [Frozen decision criteria](rubric.md) · [30 buyer profiles and earn-or-walk conditions](cases.py)

Each sweep has one visit per client across 15 pairs, for 30 conversations. The frozen baseline includes five sweeps (150 visits). Run `python3 -m evals.clients.baseline` to validate the receipts and reproduce the scorecard. Each pair shares its opening. The seller learns private constraints only from what its buyer actually says. Cases include suitability, affordability, revisions, alternative uses, commercial terms and consent. The frozen clerk runs through the normal terminal entry point. Production decides the quote and booking. Both the adaptive buyer and the frozen seller extractor use gpt-6-luna with medium reasoning. In visit records, the inherited pilot label `frozen` selects the normal seller path without the disclosure control. The header records the actual checkout commit and production fingerprint for each seller version.

## Recording a new seller

1. Give each run a fresh directory under `runs/`. From the repo root, run `python3 -m evals.clients.run --out evals/clients/runs/006-candidate/visits.jsonl`. This makes 30 subscription visits. Keep partial receipts and provider failures visible.
2. Read every conversation with the [handbook](../../docs/ontology.md) and case criterion. Write a review in the same format as [run 001](runs/001-frozen/review.json), bound to the new receipt's SHA-256. For each client record a one-based evidence turn, whether the seller met the criterion before the decision, buyer adherence, any unsupported claim and a specific reason. A buyer can reveal a hidden requirement late. Score the seller on its response once the requirement is known. A bare ledger booking cannot override the review.
3. Score the sweep. The optional `--against` compares with one saved sweep. Use it to find cases to inspect during development.

```sh
python3 -m evals.clients.score evals/clients/runs/006-candidate/visits.jsonl evals/clients/runs/006-candidate/review.json --out evals/clients/runs/006-candidate/scores.json --against evals/clients/runs/001-frozen/scores.json
```

4. For a release decision, run five fresh candidate sweeps with the same profiles, model settings and rubric. For each client, compare passes out of five with the [frozen client ledger](BASELINE.md#client-ledger). Report earned sales, informed walkaways, unearned bookings and case-level gains and regressions. Use fresh buyer wording to test transfer beyond the 30 development profiles.
5. Add the report and its decision to the [report index](../reports/README.md). Append the run links and client-level evidence to the [client experiment log](LOG.md). Preserve previous runs.

## Commercial scorecard

The North Star for each round is total earned catalogue value divided by all visits. Keep errors and unsuccessful visits in the denominator. The companion metrics are earned conversion across all visits and feasible visits, informed walkaways among intended no-sales, and unearned bookings among recorded bookings. After scoring a round, regenerate the [commercial scorecard](ROUNDS.md) with `python3 -m evals.clients.rounds > evals/clients/ROUNDS.md`. A partial or ungraded round stays pending.
