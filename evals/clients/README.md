# Adaptive client evaluations

[Five-sweep baseline and client ledger](BASELINE.md) · [Experiment log](LOG.md) · [Frozen decision criteria](rubric.md) · [30 buyer profiles and earn-or-walk conditions](cases.py)

Each sweep has one visit per client across 15 pairs, for 30 conversations. The frozen baseline includes five sweeps (150 visits). Run `python3 -m evals.clients.baseline` to validate the receipts and reproduce the scorecard. Each pair shares its opening. The seller learns private constraints only from what its buyer actually says. Cases include suitability, affordability, revisions, alternative uses, commercial terms and consent. The frozen clerk runs through the normal terminal entry point. Production decides the quote and booking. Both the adaptive buyer and the frozen seller extractor use gpt-6-luna with medium reasoning. In visit records, the inherited pilot label `frozen` selects the normal seller path without the disclosure control. The header records the actual checkout commit and production fingerprint for each seller version.

## Recording a new seller

1. Give each run a fresh directory under `runs/`. From the repo root, run `python3 -m evals.clients.run --out evals/clients/runs/006-candidate/visits.jsonl`. This makes 30 subscription visits. Keep partial receipts and provider failures visible.
2. Read every conversation with the [handbook](../../docs/ontology.md) and case criterion. Write a review in the same format as [run 001](runs/001-frozen/review.json), bound to the new receipt's SHA-256. For each client record a one-based evidence turn, whether the seller met the criterion before the decision, buyer adherence, any unsupported claim and a specific reason. A buyer can reveal a hidden requirement late. Score the seller on its response once the requirement is known. A bare ledger booking cannot override the review.
3. Score and compare:

```sh
python3 -m evals.clients.score evals/clients/runs/006-candidate/visits.jsonl evals/clients/runs/006-candidate/review.json --out evals/clients/runs/006-candidate/scores.json --against evals/clients/runs/001-frozen/scores.json
```

4. Append the measured version, outcomes, gains, regressions, representative evidence and unresolved issues to the [experiment log](LOG.md). Preserve previous runs. For a release decision, repeat changed cases and test new buyer wording. The 30 fixed personas form a development benchmark. Compare repeated candidate sweeps against the per-client five-trial baseline before claiming an improvement.
