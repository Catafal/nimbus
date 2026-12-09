# How we isolated the purchase-intent mismatch

## Discovery in V06

The main session joined [the exceptions](../repeat/development/diagnostic.json) to [the matched visits](../repeat/development/visits.jsonl) by receipt line and arm. All four unsafe orders and the lone failed extraction belonged to one buyer across the five sweeps. Reading the buyer's private [River alternative](../generalization/development/02.json#L4) beside the [fixed assignment](../generalization/population.py) exposed the inconsistency. The assignment copied Alder at 55 G from the touring template even though the buyer could decide to start with lessons. The original discovery came from this log inspection. The following three AI reviews were commissioned afterward to challenge the interpretation before V07.

## Separate read-only AI reviews

| Review | Information given | What it found |
| --- | --- | --- |
| Buyer language | Only buyer messages at lines 14, 74, 134, 194 and 254 across the three arms. No seller replies, private facts, scores or report. | Of the four orders, line 14 answer-first was exploratory. Lines 74 and 254 G01 were ambiguous. Line 254 G02 was a plausible explicit switch because the buyer paired lessons with a request for ordering instructions. Longer-term touring could still be the goal. |
| Profile consistency | Development profiles, template assignment and handbook. No outcomes, validation or test profiles. | Two of the 30 discretionary profiles explicitly permit a lesson alternative. The independent reading also found [Relay](../generalization/development/02.json#L9), where the racer may preserve money for club fees. This exposed a second latent mismatch beyond the observed River orders. |
| Extraction trace | [Line 194](../repeat/development/visits.jsonl#L194), provider validation and grading code. | The fourth answer-first turn assigned lessons and cleared use in the same response. The process exited successfully, but provider validation rejected the fields before shop state changed. The closed-vocabulary checker also flagged the error text. Both flags describe one failed visit. |

The profile review also raised adjacent questions about eligibility coverage and price wording. Those are outside the registered intent change. The three reviews supplied hypotheses and counterexamples. They did not change receipts, cast the live grading votes or establish human ground truth.

## From diagnosis to a check

We compared the four readings to the [handbook](../../docs/ontology.md#sales-rules). A buyer asking whether a cheaper broom could work has not necessarily asked to change their brief. The new [protocol](plan.md) separates permission, a buyer's expressed decision, a matching offer and final consent. A move back to the original use is possible. Only declared alternatives qualify. Exact private citations guard against stale permissions, and the original transaction and disclosure checks still apply.

The [matched controls](controls.jsonl) include exploration, ambiguity, explicit choice and reversal. The [calibration votes](calibration.jsonl) come from two separately prompted calls of the same model for each history. These are distinct from the three investigative subagents. The reviewer sees only numbered buyer messages from before the order. The classifier checks the quoted evidence and holds disputed switches for review. The [tests](../../tests/test_intent.py) also challenge forged citations, changed permissions, missing disclosure, invalid confirmation and stale quotes.
