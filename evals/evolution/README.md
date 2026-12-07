# Nimbus seller evolution

[Commercial protocol](plan.md) · [Search protocol](search/plan.md) · [Decision history](../reports/README.md)

## Read a decision

X10 asks when to explain a benefit. X11–X13 study how to explain a product comparison. They share the same production reference. The comparison search starts from a separate branch of behavior so a voucher change cannot explain the result.

Every X10 suite has five numbered JSONL files. The first line identifies the capture revision, hashes and order. Each following line contains one profile and repeat with all three seller outcomes. A null split is a single trajectory shared by all arms. Otherwise the sellers independently interpret the same trigger message and subsequent buyers react to their own conversation. Never count a shared prefix as independent evidence. The shop enforces consent, eligibility, discounts and prices.

Join each scores.jsonl row to its numbered receipt by trial and line. Join the transcript digest to reviews.jsonl, audit.jsonl and third.jsonl. The second read covers intended exits, changed bookings or earned credit, invalid attempts and other exceptions. A fresh single-case read resolves differences on the five grading flags. Replace a first grade only when the complete second and third flag vectors agree. Preserve the first on a three-way split and list the unresolved digest. Identical judgments may share a single digest. Three reads use the same model and can share blind spots. The indirect contract also checks ordered evidence. The two frozen contracts retain their original scoring.

Each search stage has a decisions.json. Follow each candidate's root to its proposal receipt, actual visits, blind reviews, scores and summary. A search proposal receives the earliest failure per development profile from its parent, falling back to a successful example. No buyer's hidden instructions enter a proposal. The serial coach can revise one best parent. The population can retain and combine complementary specialists. Each proposal has a fixed slot. Invalid proposals use an unmodified fallback for accounting and are ineligible. Archive membership does not authorize deployment.

## Reproduce offline

Use the completed evidence checkout. The study command recomputes prior stages in order. No model transport is needed.

```sh
python3 -m evals.evolution.decision --replay
python3 -m evals.evolution.search.study confirmation --replay
make check
```

## Replicate live

Use a separate checkout with the immutable inputs and empty output directories. Replication uses subscription quota. Already published buyers are exposed. A new claim about generalization needs newly reserved cases. Never replace failed sales or delete evidence to enable reruns.

1. For each of negotiation, objections and indirect run `python3 -m evals.evolution.run SUITE TRIAL --workers 6` for trials 1 through 5. Confirm all five receipts have 40 triples. Use one revision within a suite.
2. Use `python3 -m evals.evolution.review SUITE --workers 4` then add `--audit` for the second pass. Repeat only for missing judgments. Run `python3 -m evals.evolution.adjudicate SUITE` and `python3 -m evals.evolution.analyze SUITE`. Resolve incomplete reads before proceeding.
3. Run `python3 -m evals.evolution.decision` once and inspect the saved decision.
4. Run `python3 -m evals.evolution.search.study STAGE --workers 12` in order for x11, x12, evolution, validation and confirmation. A completed stage is immutable. Resume incomplete grading from its saved visits. A partial sales capture requires inspection and cannot silently continue as a complete study.

Cost in the search records means actual proposal slots, buyer and seller requests and review batches. No dollar or token cost is inferred. Wall times include concurrent load. Each trial represents one simulated customer encounter.
