# Offline sales analyst

[Read the findings](REPORT.md) · [Browse 291 paired examples](CASES.md) · [Original plan](plan.md)

Run from the repository root with the same Python used by the shop.

```sh
python3 -m evals.analyst.run
make check
```

The first command rebuilds four files from saved evidence. The tests rebuild in memory and compare every byte. No subscription, network, LLM, seller change or new experiment is involved. Keep this retrospective fixed through the X08 objections ledger entry. Version any later analysis separately.

| File | Contents |
| --- | --- |
| [inventory.json](inventory.json) | Raw receipt paths, SHA-256 digests, diagnostic results and commercial visit counts |
| [losses.jsonl](losses.jsonl) | One feasible miss per line, original outcome, final grade source, criterion, price, observed issue, suggested turn and matched win |
| [CASES.md](CASES.md) | Clickable raw transcripts by arm, first difference and evidence category |
| [summary.json](summary.json) | Study and arm totals, frozen profile outcomes, failed intended exits, opening reply comparisons, opportunity calculations and research-backed actions |

## Evidence boundary

[Archive reader](archive.py) follows the [published ledger](../reports/experiments.jsonl), checks recorded hashes and visit identities, and reconciles visits, feasible counts, earned sales and value, bookings, unearned bookings and informed exits. The first two studies use the ledger's arm because their receipts share a clerk label. Study 003 uses its original review and grader. Later studies use the published final scores including adjudications. A review, replay of an existing grade or shared probe file does not create another commercial observation.

| Commercial studies | Scheduled visits | Feasible misses | Gross gap across their arms |
| --- | ---: | ---: | ---: |
| [001](../clients/README.md) and [002](../clients/reports/002-question-first.md) | 300 | 40 | 2,270 G |
| [003](../negotiation/reports/003-discount-base.md) | 400 | 46 | 2,585 G |
| [X01](../coach/x01/REPORT.md) | 400 | 25 | 1,367 G |
| [X06](../coach/x06/REPORT.md) | 400 | 13 | 655 G |
| [006](../objections/REPORT.md) | 200 | 32 | 2,030 G |
| [X07](../coach/x07/REPORT.md), two cohorts | 800 | 68 | 3,930 G |
| [X08](../coach/x08/REPORT.md), two cohorts | 800 | 67 | 3,904 G |

The 50 commercial files contain 3,300 visits, with 291 feasible misses worth 16,741 G across repeated versions. This total describes the archive only. Ranking uses the 1,600 concurrent or baseline answer-first visits under the discount rules. Every intended exit is worth zero, even if an order slipped through. Prices come from each suite's independent target, including 22, 25 and 47 G net offers. Errors remain scheduled.

Separately, 291 diagnostic observations describe capabilities. [Handbook](../results/README.md) passed 36/39 live and 12/13 replay. [Challenge](../challenge/results/README.md) passed 51/96 live and 29/45 replay. In the [returns pilot](../adaptive/README.md), six unanswered departures became three earned orders and three informed exits under the disclosure control. All six [fresh phrasings](../clients/reports/002-fresh-wording.json) passed. X01 and X06 each passed 16/16 isolated probes versus 15/16, and X08 passed 8/8 versus 7/8. These checks support testing answer coverage but provide no additional commercial denominator. The equal counts of diagnostic rows and commercial misses are coincidental.

## Reading a diagnosis

[Rules](diagnose.py) are explicit, case-specific interpretations of archived templates and rubrics. They use buyer IDs and grades offline only. They cannot be deployed as a seller or assumed to understand unseen wording. Classification is retrospective and has no independent second annotation. A rule can miss a paraphrase, and one primary action can obscure other causes. Buyer deviations downgrade a finding to mixed. Transport failures are separate from explicit validation errors. Historical disclosure gaps stay outside the incumbent ranking.

The suggested turn is one-based. A validation failure is attached to the attempted update. Other direct findings precede the terminal decision. Later comments can flag an uncertain hypothesis, never authorize another message after departure. The [six principles](../../docs/research/hormozi-sales-coach/data/principles.jsonl) supply the behavior, exception and [source observation IDs](../../docs/research/hormozi-sales-coach/data/observations.jsonl) in the action table. They supply no recovery probabilities.

A matched example must have earned credit for the same profile in the same suite. Prefer the same arm, then a change in a specific reply marker after identical public history, an identical prefix with any reply change, the same study, similar buyer wording and later divergence. Ties retain archive order. Compare buyer message before seller reply at every turn. A star only indicates the marker changed, such as displaying redemption instructions or avoiding a validation error. Reuse and selection on success make these illustrative contrasts. The opening counts also include wins without the marker and losses with it.

[Aggregation](run.py) assigns a missed target to at most one action. A row with zero ranked value may still warrant safety work. The ranked scenarios assume no harm elsewhere and ignore simultaneous interventions, costs and population shifts. The report gives the observed spread and a stricter matching sensitivity. No new commercial row belongs in the ledger.
