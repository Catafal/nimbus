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

## X07 · Structured conversation memory

[Report 007](x07/REPORT.md) tests a context change separately from the offline coach. [Memory](x07/memory.py) records completed turns inside one visit. [Capture](x07/run.py) prepends those events only to later candidate extractions. Read the exact input in each extraction's context field. The added_chars prefix is the historical portion. [Negotiation scorecard](x07/negotiation/SCORECARD.md) · [Objections scorecard](x07/objections/SCORECARD.md)

To reproduce the archived results without a subscription, run these commands from the repository root.

```sh
python3 -m evals.coach.x07.audit
python3 -m evals.coach.x07.analyze
make check
```

Replay supplies saved buyer moves and raw seller outputs to the original terminal and checks the resulting contexts, validated updates, quotes, replies, errors and bookings. Durations come from capture. The marker screen flags possible grading mistakes. It cannot infer intent or assign credit. Inspect the original reviews and reasoned corrections alongside each transcript.

For a new live replication use a fresh checkout at [the capture revision](https://github.com/Catafal/nimbus/commit/3c658cf93b3b34bf14967855b6fc05578b93a691) before the archived logs were added. Each command refuses to overwrite an existing sweep. These commands use the signed-in subscription.

```sh
for suite in negotiation objections; do
  for trial in 1 2 3 4 5; do
    python3 -m evals.coach.x07.run --suite "$suite" --round "$trial" --workers 2
  done
done
python3 -m evals.coach.review --study evals/coach/x07/negotiation --workers 2
python3 -m evals.objections.review --study evals/coach/x07/objections --workers 2
```

Review missing grades again and document a fresh adjudication for each suite. The analysis code lives on the report revision. Use only the new replication's receipts and corrections together, in a separate checkout.

## X08 · Answer compound questions

[Report 008](x08/REPORT.md) tests one addition to the question classifier. The [offline coach](x08/coach.py) uses P02 and P03 plus public examples from X07. Its [receipt](x08/coach.json) records the diagnosis, evidence, proposed text and counterexample. The tested seller receives only the locked rule. It does not receive research files, X07 memory or private buyer data.

To rebuild the archived grade screens, scores, linked scorecards, uncertainty estimates and isolated checks offline, run `python3 -m evals.coach.x08.analyze` and then `make check`. The shared replay code injects the recorded buyer moves and raw model outputs into the X08 runner. The tests check the older X07 archive still rebuilds identically.

For a new live replication, use a separate checkout at [the locked revision](https://github.com/Catafal/nimbus/commit/d2f2aec8adc5243b65334123bc24b698570ec022). Keep the reviewed rule fixed. Each sweep creates a new receipt and refuses to overwrite one. These commands use the signed-in subscription on macOS.

```sh
python3 -m evals.coach.x08.run --suite probes --round 0
for suite in negotiation objections; do
  for trial in 1 2 3 4 5; do
    python3 -m evals.coach.x08.run --suite "$suite" --round "$trial"
  done
done
python3 -m evals.coach.review --study evals/coach/x08/negotiation --workers 2
python3 -m evals.objections.review --study evals/coach/x08/objections --workers 2
```

Retry missing judgments only. Review flagged evidence and document corrections for the new transcripts before rebuilding with the report revision's analysis code. Use the replication's own adjudication files and keep the published receipts intact.

## X09 · Explain voucher use without granting a deal

[Report 009](x09/REPORT.md) follows the [loss analysis](../analyst/REPORT.md). The [fixed coach](x09/coach.py) sees public prefixes from X08, then historical replies and P02, P05 and P06. [Coach receipt](x09/coach.json) · [Registered plan](x09/plan.md) · [Isolated checks](x09/probes/summary.json)

Only in X09, a voucher, coupon, code or redemption word in free text enables a new question topic and a short instruction. The extractor decides whether the shopper actually seeks guidance. The shop removes the information topic before applying the ordinary state update. It prepends the voucher portion of the existing terms once if appropriate. A separate deal request can still reach the original discount path. Command handling and the order checker remain unchanged. This tests the combined routing and reply change. The lexical gate can miss an implicit follow-up.

Rebuild the published components offline with `python3 -m evals.coach.x09.analyze` and `make check`. For a fresh subscription replication, start from the [locked capture commit](https://github.com/Catafal/nimbus/commit/25fc5baecae7cb62d02fd99573b106452637c923) in a separate checkout. The original run used three workers per sweep with ten sweeps in parallel and two per reviewer. The sequence below can also be run serially.

```sh
python3 -m evals.coach.x09.run --suite probes --round 0 --workers 8
for suite in negotiation objections; do
  for trial in 1 2 3 4 5; do
    python3 -m evals.coach.x09.run --suite "$suite" --round "$trial" --workers 3
  done
done
python3 -m evals.coach.review --study evals/coach/x09/negotiation --workers 2
python3 -m evals.objections.review --study evals/coach/x09/objections --workers 2
```

Run the same review commands again only for missing judgments. Use the analysis code from the report revision and the replication's own adjudications. Never copy grades between different conversations. The capture refuses to overwrite any receipt.

## X09 validation and X10 pilot

[V01](../validation/README.md) branches the buyer conversation at the first eligible message. See the [holdout result](../validation/REPORT.md) and [X10 pilot](x10/REPORT.md) for the decision and the next isolated test.
