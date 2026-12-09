# Nimbus repo guide

| What you’re looking for | Where it lives |
| --- | --- |
| Show the frozen demo and explain the stopping decision | [Visual case study](demo/nimbus-field-notes.pdf) · [Freeze decision](decisions.md#demo-freeze) |
| Check whether checkout reminders stopped and how each seller handled a change of mind | [V10 results and conversation receipts](../evals/quiet_pause/REPORT.md) |
| Compare both sellers on the repaired development checkout | [V09 results, pressure and decision](../evals/repair_comparison/REPORT.md) |
| Trace the two failed V08 checks and replay the development repairs | [Failure investigation and new evidence](../evals/repair/REPORT.md) |
| Check how many contexts are needed and why G02 stayed frozen | [V08 sample size and results](../evals/confirm/REPORT.md) · [Decision](decisions.md#8-december-2026--independent-confirmation) |
| Trace the change-of-use investigation and hidden validation | [AI review roles](../evals/intent/investigation.md) · [V07 results](../evals/intent/REPORT.md) |
| Inspect five matched development sweeps and the nomination decision | [V06 report](../evals/repeat/REPORT.md) · [Buyer histories](../evals/repeat/development/buyers.jsonl) |
| Audit seller claims and understand the development tie | [Claim replay](../evals/claims/REPORT.md) · [Evidence](../evals/claims/audit.json) |
| Check buyer authority and trace revised sales credit | [Buyer veto replay](../evals/veto/REPORT.md) · [Evidence](../evals/veto/audit.json) |
| Find the product question and engineering rationale behind each experiment | [Decision history](decisions.md) |
| Separate development, validation and one-use tests | [V05 protocol](../evals/generalization/README.md) · [Results and audit](../evals/generalization/REPORT.md) |
| See how motivation, alternatives and buyer limits are simulated | [Buyer design](../evals/motivations/README.md) · [V04 and rental follow-up](../evals/motivations/REPORT.md) |
| Inspect the V03 replication and corrected sensitivity calculation | [Registered plan](../evals/replication/plan.md) · [Results and audit](../evals/replication/REPORT.md) |
| Check whether advice changes purchases and audit comparison grades | [Decision](../evals/sensitivity/plan.md) · [Evidence](../evals/sensitivity/REPORT.md) |
| Trace coaching decisions, specialist selection and confirmation | [Method and replay](../evals/evolution/README.md) · [Ancestry](../evals/evolution/search/ANCESTRY.md) · [Confirmation](../evals/evolution/search/REPORT.md) |
| Reproduce paired calibration and unseen-buyer validation | [V01 methods](../evals/validation/README.md) · [Results](../evals/validation/REPORT.md) |
| Diagnose missed sales and compare potential recoveries | [Offline sales analyst](../evals/analyst/README.md) · [Findings](../evals/analyst/REPORT.md) |
| Run the shop or the offline tests | [Root README](../README.md) |
| Shipped changes | [Changelog](../CHANGELOG.md) with PRs and report links |
| Current models, prompts, tools and settings | [Agent setup](agent.md) |
| Module responsibilities and dependencies | [Architecture](architecture.md) |
| Catalogue, eligibility and sales rules | [Company handbook](ontology.md) and [glossary](../GLOSSARY.md) |
| Evaluation suites and how to run them | [Evaluation guide](../evals/README.md) |
| Current discount rules and negotiation benchmark | [Discount policy](ontology.md#discount-policy-v1) and [40-client benchmark](../evals/negotiation/README.md) |
| Harder adaptive buyer baseline | [Objections v1](../evals/objections/README.md) and [200 visit outcomes](../evals/objections/SCORECARD.md) |
| What we tried, how it went and what we decided | [Reports and experiment history](../evals/reports/README.md) |
| Coach trials and machine-readable outcomes | [Fixed coach](../evals/coach/README.md) and [experiment ledger](../evals/reports/experiments.jsonl) |
| Lessons to carry into future work | [Learnings](learnings.md) |
| Sales decision research and candidate experiments | [Hormozi sales coach research](research/hormozi-sales-coach/README.md) |
| How seller improvements are selected and verified | [GEPA method, diagram and mathematical objective](research/agent-optimization/README.md) |
| What to improve next | [Roadmap](roadmap.md) and [GitHub issues](https://github.com/Catafal/nimbus/issues) |
| Original project scope | [Baseline brief](baseline.md) |

Add shipped changes to the changelog and link the PR. Record each measured experiment in the report index and link its evidence. Put upcoming work in GitHub issues and use the roadmap to show the order of the next milestones.

## Top-level folders

| Folder | Contents |
| --- | --- |
| `docs/` | The references and roadmap listed above. |
| [`evals/`](../evals/README.md) | Evaluation suites, reports and saved evidence. |
| [`tests/`](../tests/) | Offline tests for the clerk, architecture, scoring and saved evidence. |

## Removed

None.
