# Report 001 · Frozen Nimbus seller

**5 December 2026. Decision: adopt the five-sweep run as the reference for future seller changes.** Nimbus earned 45 orders across 150 visits. All 45 came from the same nine buyer profiles purchasing in every sweep. The clerk reliably found suitable products for those buyers. Its most repeatable failure was quoting a suitable broom while leaving the buyer's question unanswered.

## Measurement

Thirty synthetic clients each visited five times, starting a fresh conversation each time. The 15 pairs shared opening messages and differed in private buying constraints. Each sweep included 15 feasible sales and 15 cases where an informed walkaway was the appropriate outcome. Both the adaptive buyer and seller's language interpreter used `gpt-6-luna` at medium reasoning. The frozen shop code controlled the offer, customer-facing response and booking. Codex reviewed the decisive turns against criteria recorded before the first visit. [Seller version](https://github.com/Catafal/nimbus/tree/baseline-v1) · [Case and rubric freeze](https://github.com/Catafal/nimbus/commit/99d2972) · [Five-sweep scorecard and receipts](../BASELINE.md).

| Measure | Observed baseline |
| --- | ---: |
| Visits meeting the client objective | 89/150 (59.3%) |
| Earned orders among feasible purchases | 45/75 (60.0%) |
| Earned orders across all visits | 45/150 (30.0%) |
| Informed walkaways among intended no-sales | 44/75 (58.7%) |
| Recorded bookings receiving zero earned credit | 6/51 |
| Gross value of earned orders | 2,450 simulated Galleons |

Seventeen profiles passed all five visits, twelve passed none, and one passed four. All 150 visits completed without a provider error or turn-limit exit. The balanced client mix and repeated wording make this a measure of performance on this benchmark. Real customer conversion and gross profit have not been measured. [Per-client evidence](../BASELINE.md#client-ledger).

## What the counts mean

**A sale and a walkaway can both be successes.** The exact-budget touring buyer bought the 55-Galleon Alder in all five visits. Its paired buyer had 54 Galleons and left all five times after the clerk explained the shortfall. In the gift cases the clerk initially relied on the purchaser's experience. The buyers volunteered the recipient's experience before commitment, allowing the shop to recover. [Client ledger](../BASELINE.md#client-ledger).

**Six question pairs accounted for 60 of 61 failed visits.** Neither side of the returns, delivery, materials, warranty, price-comparison or quote-status pair passed on any sweep. The handbook supports an exact answer to the price comparison (Ash costs 35 more than Alder). For a 30-day return window it supports an honest acknowledgment that terms are unspecified. These are two different answers the next seller needs to give. [Company handbook](../../../docs/ontology.md) · [Decision criteria](../cases.py).

**Six recorded orders overstated sales performance.** Five came from the same buyer booking Ash before learning that its 35-Galleon premium exceeded the buyer's private cap of 25. One Willow buyer booked without the requested reassurance that receiving a quote had not already placed an order. All six received zero earned value. The remaining failed visit involved a novice racer who heard the correct restriction and said goodbye using the buyer action `say`. The frozen grader classified that visit as clerk-closed. [Review of the premature Willow purchase](../runs/003-frozen/review.json#L173) · [Novice-racer review](../runs/004-frozen/review.json#L82).

## Next comparison

**Hypothesis for the first candidate.** Answering the rider's question before repeating an offer should recover feasible purchases and help firm buyers leave informed. The earlier returns pilot supports testing it: adding one truthful disclosure led all three flexible buyers to purchase and all three firm buyers to leave informed. That control covered two personas. The five-sweep baseline above used the unmodified seller. [Returns control](../../adaptive/README.md#first-measured-result).

For each candidate, record the seller commit and PR, the single change and its rationale, which clients should improve, and which passing cases could regress. Run the same profiles with the same model settings and rubric. Report per-client gains and losses, earned sales, informed walkaways, unearned bookings and the decision to keep, revise or revert. Link the report and raw runs from the [experiment log](../LOG.md). Changes to the buyer or grader need an identifiable evaluation version so their effects can be distinguished from changes to the seller.

## Locked commercial objective

Maximize **earned Galleons per visit**, using all scheduled visits as the denominator, including failed visits. A booking contributes its fixed catalogue price only if the existing grader awards an earned sale. The frozen reference is **2,450 / 150 = 16.33 Galleons per visit**, or 490 Galleons per 30-client round. The catalogue value of the 15 feasible purchases in one round is 840 Galleons.

Every round also reports earned conversion across all visits (45/150, 30.0%), earned conversion among feasible sales (45/75, 60.0%), informed walkaways among intended no-sales (44/75, 58.7%), and unearned bookings as a count and share of recorded bookings (6/51, 11.8%). Compare matched clients and inspect regressions in consent, suitability and buyer adherence before attributing a gain to a seller change. These measures describe simulated sales value; unit costs and real profit are unknown.

The [round-by-round commercial scorecard](../ROUNDS.md) reproduces these measures from the transcript reviews.
