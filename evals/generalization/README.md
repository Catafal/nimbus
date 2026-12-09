# V05 · Three populations, three decisions

[Registration](plan.md) · [Seal](seal.json) · [Decision history](../../docs/decisions.md#8-december-2026--three-evaluation-populations) · [Study results](REPORT.md)

## Which information goes where?

| Population | Buyers | Eligible model inputs | What the result can change |
| --- | ---: | --- | --- |
| Development | 60 | Seller gets public messages and its normal shop context. The fixed coach gets only development dialogues, outcomes, earned values, the parent rule, handbook, extractor and pinned sales principles. | Create and rank proposals. |
| Validation | 30 | A nominated proposal and its concurrent parent only. No proposal gets validation feedback. | Check whether a development gain survives and reject a weak candidate. |
| Test | 60 | Only the registered P05 and answer-first. Neither coach nor seller receives private buyer fields. | Decide whether to retain P05 as the research parent. Retire this test after use. |

[Author](population.py) → [editor](quality.py) → [private clue check](screen.py) → [sealed evaluator](study.py) → [paired visits](paired.py) → [blind grading and inference](score.py) → [bounded search](search.py).

Each family has three public openings, each shared by one discretionary buyer and one buyer with a binding constraint. The split holds out decision contexts. Six familiar disclosure contracts remain shared so the deterministic checks are comparable. Each family contains either the three product questions or the three policy questions. Families are balanced across those categories in development and test. Validation has three product and two policy families. Results describe this mix. Distinct context names cannot guarantee semantic independence, particularly for frequently recurring limits such as delegated authority.

## Isolation and lifecycle

A fresh sandboxed subscription call authors each family. Another edits it for coherence. The author sees one theme, the handbook and the assigned questions. The editor sees the same inputs and that draft. Two residual product clues prompted private-field revisions. Keep the .edit and .revision receipts with each panel. Content hashes are computed before visits. Development and held-out jobs rotate seller order. Each model sees only its explicit role payload. Read access is enforced at the model input boundary. A repository maintainer can read the files. A commit digest provides integrity, not encryption.

The evaluator checks all hashes and rejects drift. A first capture opens its receipt exclusively and refuses to replace a lost or partial set. Replaying a completed phase uses saved outputs. A reviewer can resume missing grades without replacing visits. The coach has a fixed development source, checks client identity and opening, and constructs a narrow payload. Held-out scores can choose the parent but cannot enter examples. Validation accepts only a nomination pinned to development scores and proposal digests. Nothing here automatically changes the deployed seller.

Retain the complete history for audit. After disclosure, any cohort can serve as a regression suite. Never call it fresh again. A new release comparison needs a separately registered and independently authored pool with new decision contexts, a new immutable candidate and a separate output directory. Freeze thresholds and manifests before inspecting results. No tuning on this confirmation, including choosing a different primary comparison after seeing the scores.

## Reading a receipt

The first line of each visits.jsonl contains hashes and the exact schedule. Each subsequent line holds one shopper and repeat with all arm outcomes and call statuses. Match a score by receipt line **and** arm. Identical public histories within a pair share the next buyer move. Seller calls are always independent. Once replies differ, histories differ for the rest of the conversation. The private buyer description is fixed within that matched job.

Each reviewer sees the private preference, criterion, terminal state and dialogue with no seller identity or extraction trace. A digest joins distinct public transcripts to reviewer responses. The finite shop vocabulary determines factual disclosure, and authorization is checked from state transitions. Blind judgments cover buyer adherence, claims, discount requests and farewells. Audit flags separately from registered grades. Family-level intervals resample complete families to preserve shared situations. The opening-level interval is secondary. Matching bookings precede disclosure scoring. Earned G divides qualified net order value by all scheduled visits, including exits and errors. The availability denominator uses list prices on discretionary profiles only.

## Verification

Run `make check` offline. The live entry points are `python3 -m evals.generalization.study` and `python3 -m evals.generalization.evolve` in that order. The latter consumes the verified control and confirmation. A single-parent development pass supplies isolated coach evidence. Two reflection prompts propose children. Safe, distinct, valid proposals face the parent on the same shoppers. Ranking is by earned G, informed exits and fewer unearned orders, retaining the parent on a tie. Invalid proposal attempts consume their slot. Do not truncate or remove existing receipts to rerun a phase.
