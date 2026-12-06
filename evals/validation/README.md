# V01 · Shared conversation validation

[Protocol](plan.md) · [Findings](REPORT.md) · [Control drift](history.json) · [A/A scorecard](aa/SCORECARD.md) · [Holdout scorecard](holdout/SCORECARD.md)

## Which question each check answers

- The [historical comparison](history.py) measures drift over time, including grading and execution differences. Pairwise differences reuse studies. They are not independent null tests.
- The [live A/A](aa/summary.json) exercises two copies of answer-first. The X09 prompt digest in the inherited header identifies the reference implementation. The sham arm runs the unmodified seller, as verified by replay. The [planning simulation](power.py) randomly swaps signs and resamples the five observed opening effects. Its estimated power is the fraction of simulated differences shifted by one G that exceed the positive 97.5th percentile of this approximate null. It assumes these five openings represent future variation. It cannot estimate a reliable false-positive rate or account for every source of heterogeneity.
- The [sealed test](holdout/summary.json) compares the unchanged X09 to answer-first on a deliberately voucher-heavy population. One author received the handbook and the evidence vocabulary but no seller implementation, prior profiles or outcomes. The [manifest](seal.json) pins the [buyers](buyers.jsonl), scoring rules, runner, prompt proposal and candidate. Hashes protect against silent changes. This file is now exposed and unsuitable as a fresh release test.

## What one row means

Each numbered JSONL starts with a version and ordered schedule. Every subsequent line holds both seller arms for one buyer and repeat. The first arm runs a complete visit. The second uses a fresh shop, reproduces all prior validated facts and replays the buyer moves through the first free-text cue. Both sellers independently process that message and get independent buyer continuations thereafter. Deterministic commands bypass classification. This is exact coupling where the two policies are identical. If no cue occurs, the same trajectory represents both policies. Such ties count in scheduled traffic, never as two independent conversations. Count shared calls once for cost. Second-arm timings omit prefix generation.

The primary score uses all scheduled visits. The triggered subset is a diagnostic. It can miss genuinely interested buyers who use indirect wording. Do not filter on purchase, actual topic selection or later behavior. Resampling uses whole shared openings, preserving both preferences, both sellers and all repeats.

[Machine checks](rules.py) replay eligibility and prices against extracted facts, require matching consent and evaluate ordered disclosures strictly before the final move. Multiple facts can appear in one reply. The rubric and blind read still matter for misunderstood facts, intent and buyer adherence. Original grades, grades after mechanical checks and final grades remain separate. Follow trial and line in each scores file to the pair, then join the transcript digest to reviews and corrections. Reviewer attempts with errors remain in the files and have no grading authority.

## Offline reproduction

From the repository root, run the following without any subscription calls.

```sh
python3 -m evals.validation.history
python3 -m evals.validation.power
python3 -m evals.validation.analyze aa
python3 -m evals.validation.analyze holdout
python3 -m evals.validation.sensitivity
make check
```

The first two commands print the historical and planning tables. Analysis replays buyer moves and captured seller outputs, checks hashes and prefix agreement, then rebuilds summaries, per-visit scores and scorecards. Tests compare the archived outputs and ledger against a fresh in-memory calculation.

## Live replication

Use a fresh checkout of the capture revision recorded in each summary. A/A collection started at 2035ffa. The blind review and analysis tools for A/A were added later. Holdout collection started at 9808d29. Use the report revision for scoring, with only the replication's own receipts, judgments and corrections in its output directory. Never overwrite published evidence. A live replication consumes subscription quota. Repeating this cohort measures reproducibility only.

For each phase, run five jobs with trial numbers 1 through 5. The capture command is `python3 -m evals.validation.run PHASE TRIAL --workers N`, with five workers per A/A sweep and six per holdout sweep. Capture uses exclusive file creation. After the files exist, `python3 -m evals.validation.review PHASE --workers 3` grades missing transcripts only. Inspect disputed cases blind, store corrections keyed by digest with reasons, then run the offline analysis. New holdouts must have their own version, manifest and logs.
