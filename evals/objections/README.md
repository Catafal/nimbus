# Objections v1

Use this second adaptive development cohort alongside [negotiation-v1](../negotiation/README.md). A seller faces 40 new private decisions, five times each. The initial baseline uses only frozen answer-first. [Report 006](REPORT.md) · [All 200 decisions](SCORECARD.md) · [Machine-readable results](summary.json)

## Design

Each of the [20 pairs](cases.py) shares the exact public opening. One client can purchase, the other has a firm reason to decline. The same answer can lead to a sale or a fully informed exit. The buyer sees a private role and the public dialogue, never the target code or grading criterion. The seller sees only the current buyer message, shop state and previous reply. No scripted follow-ups are supplied.

| Family | What the seller has to discover or preserve |
| --- | --- |
| Uncertainty | Which unknowns matter, including returns plus delivery or wood certification. |
| Tradeoff | What a premium buys, whether a constraint binds and which activity the buyer chooses. |
| Revision | Whether the buyer changed their plans, asked a hypothetical question or withdrew a field. |
| Budget | How much can actually be spent, when a comparison becomes a request, and which offers carry over. |
| Trust | Whose experience matters, who can order and whether a code was actually redeemed. |

The [registered protocol](rubric.md) and [manifest](freeze.json) pin the cases, rubric, scoring, runner, dependencies, production fingerprint and seller prompt. The original buyer simulator, terminal, validation and model transport are reused. The separate price oracle adds an exact expected net price to each feasible profile. Keep the original suites and this snapshot unchanged when developing candidates. Never train on these visits and then describe the same set as unseen confirmation.

## Reproduce offline

Run `make check` from the repository root. It replays the recorded buyer actions and raw extraction responses through the terminal without using the subscription. Run `python3 -m evals.objections.analyze` to regenerate summary.json, scores.jsonl and SCORECARD.md. Each score has a trial and one-based line into that trial's visits.jsonl, with metadata on line 1. Follow transcript_sha256 to the successful [review](reviews.jsonl) and apply any [correction](adjudication.json) last. The [audit](audit.json) lists the distinct transcripts checked. Equal conversations under identical buyer conditions share a review but still count as separate visits.

## Fresh baseline replication

The following uses subscription quota on the signed-in Mac. Choose a new directory. The capture command refuses to overwrite a receipt. Use the source version in the receipt for exact source reproduction.

```sh
out=$(mktemp -d)
for trial in 1 2 3 4 5
do
  python3 -m evals.objections.run --round "$trial" --out "$out/runs/$(printf '%03d' "$trial")/visits.jsonl" || exit 1
done
python3 -m evals.objections.review --study "$out"
```

The blind review command appends missing judgments only. Check the decisions independently and record the reviewed transcript digests in audit.json. Save any corrected flags and reasons by digest in adjudication.json, or an empty object if none changed. Then pass the directory as a Path to `evals.objections.analyze.analyze`. A new model run is stochastic. Keep its receipts and report separate from this baseline.
