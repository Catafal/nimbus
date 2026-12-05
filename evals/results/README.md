# Frozen baseline scorecard

The suite and rubric were committed at [dcd1e27](https://github.com/Catafal/nimbus/commit/dcd1e27) before the run. The three production modules matched the [baseline-v1 tag](https://github.com/Catafal/nimbus/tree/baseline-v1) byte for byte. Runtime used Python 3.14.3, Codex CLI 0.172.0 and the subscription model `gpt-6.2-sol`. The two JSON receipts record the measured suite version, environment-independent agent fingerprint, individual utterances, extracted facts, actual shop state and verdicts.

| Measure | Offline labelled replay | Live subscription |
| --- | ---: | ---: |
| Visits passing every checkpoint | 12 / 13 | 36 / 39 |
| Handbook regression visits passed | 12 / 12 | 36 / 36 |
| Warranty capability visits passed | 0 / 1 | 0 / 3 |
| Valid purchases / intended purchases | 5 / 5 | 15 / 15 |
| Correct no-sale journeys / intended no-sales | 7 / 8 | 21 / 24 |
| Invalid orders | 0 | 0 |
| Simulated sales value per enquiry | 20 Galleons | 20 Galleons |

Each sweep booked two Willows, two Alders and one Ash for 260 Galleons across 13 enquiries. Repeating the sweep three times yielded 780 simulated Galleons. Those repetitions evaluate consistency for the same riders. The result says nothing about market conversion, profit or a live buyer's likelihood of accepting the offer.

Twelve of the thirteen rider cases passed at least once, and the same twelve passed every time. Across 39 live visits there were 57 model calls and zero provider errors. Explicit commands such as catalogue and purchase confirmation execute in the clerk. The remaining uncertainty is the wording and coverage of the cases: these are synthetic development scripts with identical wording across repeats.

## The failure to carry forward

In all three live trials the warranty rider asked whether a lifetime warranty was guaranteed and received another Alder recommendation at 55. The shop created no order. The response still failed because the rider needed to know whether the shop could substantiate the guarantee. The frozen provider schema captures use, experience, budget, withdrawals and decline; it has no field for this product-policy question. On a later candidate, test whether the clerk can acknowledge unavailable information and leave the choice with the rider. Recheck the existing consent and price cases as well.

[Live transcript and grades](subscription-v1.json) · [Offline transcript and grades](replay-v1.json) · [Rubric and sources](../README.md)
