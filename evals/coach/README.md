# Fixed sales coach

The coach works offline. It proposes one seller instruction for a reviewer to accept for testing. The shop still sets prices, applies eligibility rules and records consent. The coach never speaks to a buyer, changes its own prompt or promotes a seller. [Method and roadmap](../../docs/research/agent-optimization/README.md) · [X01 report](x01/REPORT.md) · [Experiment history](../reports/README.md)

## What ran in X01

1. [Register the question](x01/plan.md) and lock the [wording probes](x01/probes.jsonl). Keep them out of coaching. The underlying 40 development profiles have already been seen.
2. [Diagnose and propose](coach.py). Read two public prefixes from [Report 003, round 001](../negotiation/runs/001/visits.jsonl) with [principle P05](../../docs/research/hormozi-sales-coach/data/principles.jsonl). Hide the seller's next reply, grade, private buyer instructions and terminal outcome. Only the second call sees replies and grade flags. Preserve both requests and outputs in [coach.json](x01/coach.json).
3. Inspect the replacement for case-specific shortcuts, invented authority or changed fields. The final sentence suggests clarification, but the current schema cannot request clarification of price intent. Test the text unchanged. The only executable change is how the extractor chooses the existing discount topic.
4. [Capture](run.py) one probe round and five paired sales rounds. Each worker runs the normal terminal loop with isolated model transport. Only the experimental arm receives the replacement. Record both raw and validated extractions when available. Commands such as explicit purchases bypass extraction.
5. [Review](review.py) before comparing arms. Hash the public conversation, end state, error and applicable private criterion. The reviewer sees those inputs, the rubric and handbook. It cannot see seller identity, schedule, extraction or timing. Identical inputs share one review. Preserve invalid attempts and retry missing judgments. Check disputed cases separately. Keep amendments keyed by the same digest with a reason.
6. [Rebuild](analyze.py) the scores. The frozen [order checker](../negotiation/score.py) has final authority over price, consent and credit. Use the matched comparison to decide what to keep. A good historical comparison or probe score alone cannot justify shipping.

## Reproduce the result offline

From the repository root, run `make check`. To regenerate the derived files from receipts run `python3 -m evals.coach.analyze`. No model calls are needed. The [summary](x01/summary.json) stores the source commit, receipt hashes, per-arm totals, rounds and pair effects. In [scores.jsonl](x01/scores.jsonl), use trial and one-based line to open the raw visit in `runs/NNN/visits.jsonl` (line 1 is metadata). Join transcript_sha256 to the successful transcript_sha256 in [reviews.jsonl](x01/reviews.jsonl) and apply [adjudication.json](x01/adjudication.json) last. A score of zero can represent a correct exit, a missed sale or an invalid booking. Keep the outcome label.

## Repeat the locked design with new model calls

These commands use the signed-in subscription on macOS. Run on the experiment revision with the frozen seller and benchmark. Use a fresh directory. The proposal command creates a separate alternative for inspection. The runner always uses the reviewed X01 proposal checked into this folder.

```sh
out=$(mktemp -d)
python3 -m evals.coach.coach --out "$out/new-proposal.json"
for trial in 0 1 2 3 4 5
do
  python3 -m evals.coach.run --round "$trial" --out "$out/runs/$(printf '%03d' "$trial")/visits.jsonl" || exit 1
done
python3 -m evals.coach.review --study "$out"
```

Review new transcripts independently and save a new adjudication.json in that directory (an empty object if no corrections). Run `python3 -c 'from pathlib import Path; import sys; from evals.coach.analyze import analyze; print(analyze(Path(sys.argv[1]))[0])' "$out"`. A fresh capture is stochastic. Preserve it under its own identifier. Do not overwrite previous measurements.

## X06 · Revision reliability

[Report 005](x06/REPORT.md) · [Plan](x06/plan.md) · [Locked coach input and output](x06/coach.json) · [Runner](x06/run.py) · [Rebuild](x06/analyze.py)

The research register already names X02–X05. X06 uses the same two-pass procedure, with the validator contract as the source for the teaching step. X01 supplied a matched pair of observations. It contributed no seller changes. An independent frozen control runs in every round. The only experimental difference is how the seller distinguishes a replacement from a withdrawal. The shop, validator and buyer are unchanged.

Run `python3 -m evals.coach.x06.analyze` to regenerate the checked-in scores and summary without model calls. Use `make check` for offline transcript replay and ledger verification. To collect a new measurement in a fresh directory, use the live commands above with `evals.coach.x06.run` in place of `evals.coach.run`. Skip the proposal command. The reviewed candidate stays fixed. Use the same review command, then apply the audit procedure above and import `analyze` from `evals.coach.x06.analyze` when scoring the new directory.

In the [probe definitions](x06/probes.jsonl), before and after state use the order use, experience, budget. An absent set or clear list means no such change. Compare the full resulting brief and quote, including whether the visit closed. A valid field may be restated unchanged. The [adaptive scores](x06/scores.jsonl) include conflicts by field and one-based extraction index. A visit counts once even if several fields conflict. A valid withdrawal, a missing raw response and malformed JSON are distinct from a non-null value simultaneously listed in clear. The latter is the mechanism under test. [Summary](x06/summary.json) records counts per arm and round, with the two switch profiles reported separately.
