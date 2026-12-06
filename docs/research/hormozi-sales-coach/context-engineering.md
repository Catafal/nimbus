# Context engineering

## What the clerk sees today

The terminal handles `catalog`, `buy`, `redeem` and exact exits in the shop before invoking the model. For other text it sends the latest rider message, the current use, experience and budget, a description of the current quote or its absence, and the previous clerk reply. The request is ephemeral and tool-free. The model returns newly stated facts, cleared fields, decline, commercial topics and the models those questions refer to. Python validates the schema, updates the visit and renders the handbook answer, fit checks and offer. The shop already holds the request and voucher flags but `Shop.context()` does not expose them directly. A quote may indirectly disclose the effect of those flags. The extractor does not receive the full dialogue, buyer simulator profile, prior topic log or authenticated voucher data. [Terminal](../../../nimbus.py) · [Extractor](../../../providers.py) · [Shop](../../../broom.py)

## Proposed working context

The smallest experiment uses the current request shape. The following representation is a target if controlled follow-ons expose a need. Extend it field by field from public evidence and deterministic state. Use an ephemeral visit record. The example uses an inferred focus and a distinct explicit condition. A recipient's experience can remain unknown while the purchaser's experience is known.

```yaml
turn: 3
rider_message: "It's for my niece. Is the lower price still available?"
brief:
  use: {value: racing, subject: recipient, source_turn: 1}
  experience: {value: unknown, subject: recipient}
  budget_g: {value: 95, source_turn: 1}
preferences: []
motivation: {value: gift, status: stated, source_turn: 3}
constraints: []
inferences:
  - {topic: price_reference, confidence: tentative, evidence_turn: 3}
outstanding:
  - {topic: recipient_experience, status: open}
  - {topic: current_price_reference, status: ambiguous}
answered: []
buying_signal: price_check
previous_recommendation: {model: ash, status: requires_recheck, source_turn: 2}
commercial_commitments: []
shop:
  visit_open: true
  active_quote: null
  discount_requested: false
  voucher_redeemed: false
next_action_candidate: answer_current_price_and_ask_recipient_experience
```

The example is a future state after invalidating an offer when its fit assumptions change. The shop must perform that invalidation. In production today a present quote remains current until the normal shop path changes it. Store facts with provenance and subject. Preserve the difference between a disclosed fact and a missing fact until the buyer resolves it. Use a categorical confidence label for tentative inferences. A model's confidence cannot authorize a recommendation, a discount or an order.

| Context | Availability and lifecycle | Who can use or change it |
| --- | --- | --- |
| Latest rider message and last meaningful reply | Always for free-text interpretation. Keep the text for the current visit. | Terminal supplies public text; extractor proposes bounded facts. |
| Verified use, experience with subject, budget and explicit constraints | Always when set. Apply explicit corrections and withdrawals. A gift or changed rider can invalidate eligibility derived from the previous subject. | Shop applies schema-validated facts and owns fit and quote invalidation. |
| Current quote, checked entitlement, visit state and simulated order | Always for the relevant decision. A policy or brief change supersedes the quote. | Shop calculates them. Project the outcome of voucher verification without revealing other voucher codes or granting on a claim. |
| Preferences, desired outcome, tentative motivation | Keep only when the buyer expressed it or where an unresolved inference can change a safe clarification. Revoke a premise after correction. | Extractor can propose evidence-backed labels; inferred items cannot affect price or consent. |
| Outstanding concern, answer, prior recommendation and buying signal | Update after relevant turns. An answered question can be reopened by a correction or condition. Preserve a brief record of what price and policy were actually shown. | Deterministic reply rendering can mark a fact as delivered. The buyer's reaction resolves acceptance. |
| Product facts and relevant policy | Always in the shop. Only expose the narrow facts needed to interpret or compose this turn. Unknown facts stay unknown. | Keep one versioned catalogue and known-answer map. Use bounded topic lookup, with no free-text policy invention. |
| Candidate next action | Recompute per turn. Prefer safe terminal actions, resolve explicit questions and constraints, then ask for missing details or show a fitting quote. | The model can suggest a bounded action if justified. The shop validates and renders it. |
| Private case and rubric annotations | Separate evaluation-only input. Never include a case ID, profile label or future outcome in seller context. | Grader and study reviewers use it after transcript-based diagnosis. |

The operating split matters at every stage. During discovery the seller needs the latest utterance and the known brief. When comparing offers it needs verified scope and published differences. During negotiation it needs the request and current entitlements. At confirmation the shop needs exact current model, whole-Galleon price and explicit command. At departure the last relevant fact and the buyer's public exit determine what a short close should say. Persist an exact commitment only if the shop made it. Never convert “would buy if” into one.

## Ways to supply sales expertise

| Mechanism | Context and latency | Reliability, testability and appropriate use |
| --- | --- | --- |
| Compact instruction in existing extractor | Small fixed token addition, same number of calls. | Best first intervention for a stable distinction already expressible by the schema. Can be measured in isolation. Prompt errors can still overgrant via a misclassified request. |
| Structured playbook | Offline entries with explicit evidence and exclusions. No per-turn cost when used for design and review. | Provides durable definitions and contrast cases. Including the whole file each turn has a cost and can dilute local rules. |
| A small set of few-shot contrasts | Fixed extra tokens and one call. | Useful when near-miss language defeats a plain rule. Add after a rule-only test or as a predeclared ablation, to separate a learned distinction from example memorization. |
| Topic-based retrieval | One shop lookup today. Flexible retrieval adds latency or token load if indexed and called separately. | Useful if the approved handbook expands substantially. Start with exact bounded topics. Retrieval failure and stale policy add new regression modes. |
| Dynamic shop decision rules | Minimal per-turn model overhead, some state/schema complexity. | Best for applicability, quote math and consent. Some intentions need language interpretation. Couple every new rule to deterministic boundary tests. |
| Offline coach | No live token or latency cost. Produces candidate hypotheses and contrast cases after visits. | Keeps the feedback loop inspectable. Needs blinded verification and clean lineage to avoid learning from benchmark labels. |
| Separate per-turn planner or reflection | Second call or more dynamic context, plus added latency, error and inconsistency. | Consider only if the one-call extraction plus deterministic rendering cannot express a valuable decision. Compare with a same-budget single-call arm. |

**Start with one extraction clarification for X01.** Keep catalogue, voucher authority, prompt shape, renderer and live call count fixed. Use structured entries and the offline coach to decide what is worth testing. If a distinct later failure survives that architecture, add the smallest state capable of representing it. Recipient identity and explicit concern status are possible follow-ons. [Roadmap](experiments.md)
