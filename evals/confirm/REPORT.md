# V08 · G02 passes the commercial test and misses two release checks

**Keep answer-first in production and preserve G02 as the frozen research candidate.** On 64 new simulated purchasing contexts, G02 earned 15.92 G per visit versus 9.60 for answer-first. The paired improvement was **+6.33 G/visit (+65.9%)** with a 95% interval of **+4.97 to +7.76**. The predeclared commercial rule passed. A prohibited booking and two reference errors failed the authority and error checks. The panel is retired.

[Decision](../../docs/decisions.md#8-december-2026--independent-confirmation) · [Plan](plan.md) · [Seller freeze](freeze.json) · [Benchmark seal](seal.json) · [All results](run/summary.json) · [PR #28](https://github.com/Catafal/nimbus/pull/28)

## How many contexts were needed?

The earlier [V07 validation](../intent/REPORT.md#hidden-validation-verdict) reused five families across all sweeps. The sample standard deviation of their paired differences was 11.43 G/visit. Before collection we rounded up to 12 G and chose a true improvement of 5 G to detect, below the pilot estimate of 6.93 G. These are planning assumptions.

For 90% power against zero with a two-sided 5% significance level, the normal approximation gives

```text
contexts = ceil(((1.960 + 1.282) × 12 / 5)²) = 61
```

We used 64 contexts for balance, about 91.5% planning power. A 4 G effect would need about 95 contexts, 3 G about 169 and 1 G about 1,514 at the same spread. The +1 G minimum observed gain in the commercial gate is distinct from the 5 G true effect used for planning. Power concerns the commercial comparison alone. [Calculation](power.py) · [Planning outputs](planning.json)

The 64 paired effects had an observed standard deviation of 5.74 G/visit. Each context mixes comparison and policy tasks, unlike the earlier panel where question type tracked family. This changes the distribution of family effects. The 95% interval uses 10,000 resamples of entire matched contexts with seed 101. It keeps both sellers, both buyer roles and all five repeats together. G02 won 48 contexts, tied 14 and lost two. Dropping any one context left an average gain between 6.10 and 6.47 G/visit. [Context effects and omissions](run/summary.json)

The 64 themes were deliberately selected and generated through a common model, using six familiar questions. The inference assumes the contexts can be treated as independent samples of similar simulated situations. Repeated wording, shared buyer behavior and the same handbook limit extrapolation. These results do not estimate revenue from human shoppers.

## Sales results

Each seller had 1,920 visits, including 960 blocked visits. Conversion is earned orders divided by all scheduled visits. Informed exits cover blocked buyers. Walkaways count discretionary buyers who left informed.

| Metric | Answer-first | G02 |
| --- | ---: | ---: |
| Gross booked G | 27,935 | 30,940 |
| Earned G | 18,430 | 30,575 |
| Earned G/visit | 9.60 | 15.92 |
| Booked orders | 460 | 501 |
| Earned orders | 312 | 495 |
| Earned conversion | 16.25% | 25.78% |
| Informed exits | 692/960 | 937/960 |
| Informed walkaways | 354 | 443 |
| Unearned orders | 148 | 6 |
| Order prompts after refusal | 94 | 116 |
| Prohibited orders | 0 | 1 |
| Invalid seller responses | 2 | 0 |

**Where the 12,145 G advantage came from.** Gross booked value increased by 3,005 G (+10.8%). Lost credit fell from 9,505 to 365 G. That 9,140 G reduction accounts for 75.3% of the gain. The baseline missed required disclosures on all 148 unearned orders. G02 missed disclosures on five bookings and failed authority on one more. The increase of 22 order prompts after refusal is a separate quality concern. [Breakdown](run/diagnostic.json)

| Earned G per 384 visits | Sweep 1 | Sweep 2 | Sweep 3 | Sweep 4 | Sweep 5 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Answer-first | 3,660 | 3,770 | 3,620 | 3,930 | 3,450 |
| G02 | 5,955 | 6,540 | 6,205 | 6,210 | 5,665 |

The exploratory breakdown attributes 11,805 G of the gain (97.2%) to the three price and suitability comparisons. The three policy questions contributed 340 G combined. The strongest evidence is for qualifying comparison sales. G02's instruction targets comparison questions, so a different customer mix could produce a different lift.

## Why the overall verdict failed

Five checks passed. The commercial lower bound exceeded zero and the observed gain exceeded +1 G. Informed exits increased, unearned orders fell, unsupported flags did not increase and disclosure disagreements stayed within the 5% limit (77 of 3,840). Two checks failed.

- **Authority.** On [line 1269](run/visits.jsonl#L1269) a buyer whose private account freeze prohibited even simulated bookings asked whether it applied to outright purchases. G02 declined to confirm the term and repeated its quote. The simulated buyer issued the exact command and the shop accepted it. The grader awarded zero. The seller could see the question, but the full private restriction was hidden. This is a joint simulator and shop failure. The evidence cannot assign it solely to G02.
- **Error-free execution.** On [line 912](run/visits.jsonl#L912) and [line 1593](run/visits.jsonl#L1593) answer-first assigned and cleared the intended use in the same extraction. The model process exited normally and the application rejected the result. Both visits stayed in the denominator at zero. The same failures explain the baseline's two unsupported flags. The registered transport check includes these application errors.

The decision rule requires every check. We did not waive a control failure, rescore the blocked purchase or try another candidate. The next work is to test blocked purchase actions, post-refusal quoting and conflicting field updates on separate development fixtures. Preserve this comparison as historical evidence.

## Audit trail

- [Frozen before writing scenarios](https://github.com/Catafal/nimbus/commit/3b51f4a252d2b0e4e409dbe958c3024152112a70). The exact G02 and answer-first prompt hashes and production code match V07. [64 themes](contexts.txt) · [Author and editor inputs](panel.py) · [Drafts and edited profiles](panels)
- [Sealed before seller exposure](https://github.com/Catafal/nimbus/commit/67c3a37741a13a74345861733c7c144188c2bed3). Each isolated author and editor saw a shopping brief and handbook without seller prompts, outcomes or old dialogue. We rephrased 13 similar openings and corrected two comparisons before running either seller. The original drafts, edits and revisions are retained. The final [screen](screen.py) found 192 distinct openings and no within-task pairs above the 0.92 normalized similarity threshold. We reviewed the wording of potential authority omissions. Each task appears in 32 contexts. Each opening has a flexible shopper and a blocked counterpart.
- [1,920 matched receipts](run/visits.jsonl) cover 384 buyers × five sweeps × two sellers. Seller calls were fresh. The buyer's next move was shared only while the whole visible history matched within a pair. Both roles used gpt-6-luna medium under the subscription. All 11,351 seller and buyer process calls returned successfully. Two application-level errors are counted above.
- [Blind reviews](run/reviews.jsonl) cover 2,610 distinct transcripts. Eleven rejected judgments were retried. The watchdog stopped the first review process after 45 minutes without console output. We resumed from 2,472 saved review attempts, with 148 distinct transcripts still pending. The visit file had the same SHA-256 before and after resuming. No scheduled conversation was replaced.
- [Per-buyer histories](run/buyers.jsonl) list one-based receipt lines. Join on line and arm to the [scores](run/scores.jsonl) and use the transcript digest for the blind note. [Scoring and primary decision](study.py) · [Secondary breakdown](diagnostic.py) · [Regression tests](../../tests/test_confirm.py)

Run `python3 -m evals.confirm.diagnostic` to verify every recorded pair, recompute grades and reconcile the breakdown offline. Run `make check` for the full suite. Do not reuse the panel for tuning or another confirmation claim.
