# X10 pilot · Indirect guild benefits

7 December 2026 · [PR #18](https://github.com/Catafal/nimbus/pull/18) · [Plan](plan.md) · [Prompts](probes.jsonl) · [All 24 model responses](results.jsonl)

**Advance to a commercial test. No revenue claim.** The [new-buyer validation](../../validation/REPORT.md) found an indirect request that never reached the X09 classifier. We [registered](https://github.com/Catafal/nimbus/commit/91bb62f) a narrow expansion of the cue list to club and guild references. The existing X09 instruction, available actions, simulated shop and price authority stay fixed. The [pilot](pilot.py) uses X09 as the experimental comparator. Answer-first remains production.

| First-turn check | X09 | X10 |
| --- | ---: | ---: |
| Explain how to use an indirect benefit without a concession | 0/6 | 6/6 |
| Withhold unsolicited terms on unrelated or declined benefits | 6/6 | 6/6 |
| Preserve the 30 G lesson quote | 12/12 | 12/12 |

In the [letter example](results.jsonl#L2), X10 selected the information topic while [X09](results.jsonl#L3) classified the query as an unknown term. On all six negatives neither seller volunteered voucher guidance or lowered the price. One unrelated question about lessons produced different non-voucher topics, so these checks cannot establish equivalent responses on all other concerns.

One GPT-6 Luna medium extraction per phrasing per variant. No buyer continuations, transactions or holdout reuse. The prompts deliberately contain the added cues. They are a development diagnostic with no estimate of real prevalence. Before promotion, test adaptive conversations on fresh indirect wording, competing interpretations and plain club references. Preserve the baseline and test whether the change adds value over X09 separately.

Run `make check` to replay offline. To replicate live, use a fresh checkout of [the capture revision](https://github.com/Catafal/nimbus/commit/36c4e12) and run `python3 -m evals.coach.x10.pilot` with a signed-in subscription. The pilot refuses to overwrite results.
