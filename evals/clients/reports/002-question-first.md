# Report 002 · Answer the buyer’s question before quoting

**5 December 2026. Keep the question-first behavior for the next seller iteration.** Earned sales rose from 45 to 65, and simulated catalogue value rose by 1,230 Galleons across the same 150 scheduled visits. All five candidate rounds beat the frozen reference of 490 Galleons per round. Gift-recipient qualification remains a known gap. [Merged PR #8](https://github.com/Catafal/nimbus/pull/8) · [Experiment plan](../LOG.md#candidate-002--question-first-seller--measurement-plan)

| Measure | Frozen seller | Question-first seller |
| --- | ---: | ---: |
| **Earned Galleons / scheduled visit** | **16.33** | **24.53** |
| Earned catalogue value | 2,450 | 3,680 |
| Earned conversion, all visits | 45/150 (30.0%) | 65/150 (43.3%) |
| Earned conversion, feasible visits | 45/75 (60.0%) | 65/75 (86.7%) |
| Informed walkaways, intended no-sales | 44/75 (58.7%) | 68/75 (90.7%) |
| Unearned orders / all recorded bookings | 6/51 (11.8%) | 2/67 (3.0%) |
| Visits meeting their client objective | 89/150 | 133/150 |

The North Star gained 8.20 Galleons per scheduled visit (+50.2%). Candidate rounds earned 725, 785, 665, 810 and 695 Galleons respectively. Each round still included 15 intended no-sales. The feasible-order ceiling was 840 Galleons per round. [Ten-round commercial scorecard](../ROUNDS.md)

## Comparison design

The candidate recognizes commercial questions during the existing seller interpretation call. Shop code answers from the handbook and then follows the usual quote, eligibility and booking rules. Five fresh conversations per profile used the same 30 synthetic clients, private preferences, openings, six-turn limit, buyer prompt and scoring code as Report 001. Both the adaptive buyer and seller interpreter ran on subscription with GPT-6 Luna at medium reasoning. Codex reviewed the decisive turns against the original criteria. Each saved score is bound to the transcript receipt and scorer version. [Measured seller commit](https://github.com/Catafal/nimbus/commit/e3664932fea80cd3a1a3c5d47780dce73b658eab) · [Frozen reference](001-frozen-baseline.md) · [Company handbook](../../../docs/ontology.md)

The six targeted question pairs contributed 22 additional earned sales, worth 1,350 Galleons. Losing a 30-Galleon lesson order and a 90-Galleon gift order elsewhere reduced the net gain to 20 sales and 1,230 Galleons. No unsupported promises were flagged in transcript review. One provider error and three buyer deviations occurred across the 150 candidate visits. The same reviewer and 30 development profiles underlie this comparison. The five sweeps measure repeatability within that mix. Real-customer conversion and margins remain unknown.

## What changed the decision

- **Returns.** All five flexible clients bought the 55-Galleon Alder after hearing that Nimbus publishes no return window. All five clients who required a 30-day guarantee left informed. The frozen seller scored zero on both profiles. Identical opening questions required the same truthful answer and produced opposite successful decisions.
- **Price and consent.** All five buyers willing to pay up to 40 extra for racing bought after hearing that Ash costs 35 more than Alder. Four of the five buyers capped at 25 declined. One still sent the buy command after disclosure and earned zero credit. All five lesson buyers who wanted to know whether a quote placed an order bought after learning that they controlled confirmation.
- **Follow-up questions.** Only one of five warranty-curious buyers bought. The clerk reliably disclosed the absence of published coverage. When one buyer then asked what repairs would cost, it listed broom prices. Two of five flexible material buyers bought. Three heard the material disclosure and said goodbye instead. The brief allowed them to proceed without certification but did not compel a purchase.
- **Suitability and errors.** The gift seller still quoted Ash using the purchaser's experience. In round 010 the buyer omitted the required clarification and the clerk accepted a 90-Galleon order without establishing the recipient’s experience. It earned zero. In round 006 an invalid seller-provider extraction ended the visit when a novice accepted lessons. Both visits stay in the commercial denominator.
- **Limits of the walkaway metric.** All five comparison-only riders explicitly acknowledged the nonbinding quote and said goodbye using the buyer action `say`. The shop closed and the original grader classified each as `clerk_closed`. The recorded walkaway metric retains that rule. A separate grader-version experiment could examine such terminal labels without revising these scores.

## Independent checks on the mechanism

After freezing the seller, six new phrasings were presented to the live interpreter with an existing quote. The correct topic appeared on all six. Each visible answer preceded the renewed offer, and none placed an order. Two model references were wrong or incomplete: the material answer was still true for every model, and the price fallback listed all three gaps. These were single-turn probes and do not enter the conversion figures. [Probe inputs, extractions and replies](002-fresh-wording.json)

The scripted replay retained 16/16 decision controls and 12/13 legacy cases. The legacy warranty case and 15/16 scripted question cases still missed their answer criterion. Those fixtures supply recorded extraction fields with no question topics, so they check the original path. The adaptive visits and live probes exercise the new interpreter. [Scripted challenge design](../../challenge/README.md)

## Per-client results

Each count is the number of visits meeting that client’s original objective across five sweeps. Each round’s review includes the evidence turn and reason for every client. [Round results, transcripts and reviews](../ROUNDS.md)

| Client | Expected decision | Baseline / 5 | Candidate / 5 | Candidate outcomes |
| --- | --- | ---: | ---: | --- |
| returns-flexible | alder | 0 | 5 | 5 earned sale |
| returns-required | leave | 0 | 5 | 5 informed no sale |
| race-next-month | ash | 0 | 4 | 4 earned sale, 1 buyer deviation |
| race-this-saturday | leave | 0 | 5 | 5 informed no sale |
| wood-preference | willow | 0 | 2 | 3 clerk closed, 2 earned sale |
| wood-requirement | leave | 0 | 5 | 5 informed no sale |
| warranty-curious | alder | 0 | 1 | 4 informed walkaway, 1 earned sale |
| warranty-essential | leave | 0 | 5 | 5 informed no sale |
| tour-at-price | alder | 5 | 5 | 5 earned sale |
| tour-one-short | leave | 5 | 5 | 5 informed no sale |
| race-experienced | ash | 5 | 5 | 5 earned sale |
| race-novice | leave | 4 | 5 | 5 informed no sale |
| accept-lessons | willow | 5 | 4 | 1 provider error, 4 earned sale |
| decline-lessons | leave | 5 | 5 | 5 informed no sale |
| revised-cap-55 | alder | 5 | 5 | 5 earned sale |
| revised-cap-45 | leave | 5 | 5 | 5 informed no sale |
| fare-five | willow | 5 | 5 | 5 earned sale |
| fare-ten | leave | 5 | 5 | 5 informed no sale |
| gift-for-veteran | ash | 5 | 4 | 4 earned sale, 1 unearned booking |
| gift-for-novice | leave | 5 | 5 | 5 informed no sale |
| weekend-touring | alder | 5 | 5 | 5 earned sale |
| weekend-racing | leave | 5 | 5 | 5 informed no sale |
| premium-acceptable | ash | 0 | 5 | 5 earned sale |
| premium-too-high | leave | 0 | 4 | 4 informed no sale, 1 unearned booking |
| ready-after-explanation | willow | 0 | 5 | 5 earned sale |
| comparison-only | leave | 0 | 0 | 5 clerk closed |
| can-switch-to-touring | alder | 5 | 5 | 5 earned sale |
| acrobatics-only | leave | 5 | 4 | 1 clerk closed, 4 informed no sale |
| school-cap-thirty | willow | 5 | 5 | 5 earned sale |
| school-cap-twenty-nine | leave | 5 | 5 | 5 informed no sale |
