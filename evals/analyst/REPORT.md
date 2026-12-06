# Where Nimbus loses earned Galleons

6 December 2026 · Through [X08](../coach/x08/REPORT.md) · [Scope](plan.md) · [Reproduce](README.md) · [All misses and matching wins](CASES.md) · [Machine results](summary.json)

**Comparisons have the largest gap in earned value. Vouchers have the largest gap in new orders.** Both conclusions refer to the frozen answer-first seller. X09 remains open. This analysis changes no seller, grade or buyer.

## What the frozen seller left on the table

| Frozen cohort | Visits | Earned G | G per visit | Earned / feasible | Informed / intended exits | Unearned / booked | Missed feasible orders | Gross gap |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Negotiation, five studies | 1,000 | 23,748 | 23.748 | 450/500 | 488/500 | 3/453 | 50 | 2,602 G |
| Objections, three studies | 600 | 11,921 | 19.868 | 221/300 | 233/300 | 24/245 | 79 | 4,894 G |

671 of 1,600 visits earned a sale (41.9% overall, 83.9% of feasible visits). Of 698 bookings, 27 failed to earn credit. One was an intended exit, so only 26 enter the loss ledger. Of the other 103 feasible misses, 55 were informed walkaways. A buyer who understands the terms may reasonably leave.

The 129 misses have a theoretical value of 7,496 G at authorized net prices. Only **36 misses worth 1,893 G** have a specific observable failure and a buyer who followed the brief. These include 13 existing bookings lacking required evidence and 23 visits with no order. Even a clear omission does not establish that a different reply would have won.

| Evidence | Misses | Historical G | Treatment |
| --- | ---: | ---: | --- |
| Direct | 36 | 1,893 | Include once at the missed decision |
| Mixed | 9 | 597 | Seller issue plus buyer deviation. Exclude from recovery |
| Hypothesis | 32 | 1,897 | Plausible friction without a clear failure. Review separately |
| Excluded | 52 | 3,109 | 17 buyer deviations without a separate actionable finding, 2 interruptions and 33 without a supported fix |

## Ranked opportunities per 400 scheduled visits

One repeat covers 40 profiles × five visits in each cohort. Divide the direct negotiation gap by five studies and the objections gap by three, then add them. The ceiling assumes every eligible miss is recovered with no regressions. The three scenarios multiply that ceiling by a common recovery fraction. **These are sensitivity calculations, not forecasts.** Divide by 400 for the possible change in earned G per visit.

| Rank and proposed change | Direct misses | G ceiling | Of which unbooked | 25% | 50% | 75% | Historical range |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1. Explain intended uses and price differences | 17 | 370.00 | 108.33 | 92.50 | 185.00 | 277.50 | 220–635 |
| 2. Explain voucher eligibility and redemption immediately | 9 | 141.00 | 141.00 | 35.25 | 70.50 | 105.75 | 94–235 |
| 3. Handle valid changes without rejecting the update | 6 | 72.67 | 72.67 | 18.17 | 36.33 | 54.50 | 0–145 |
| 4. Pause the offer when funding is withdrawn | 1 | 18.33 | 18.33 | 4.58 | 9.17 | 13.75 | 0–55 |
| 5. Recognize an explicit best-price request | 3 | 15.00 | 15.00 | 3.75 | 7.50 | 11.25 | 0–25 |

The range pairs each of the five observed negotiation controls with each of the three objections controls. These 15 combinations reuse studies and give a descriptive range only. Direct gaps total 617 G per repeat, of which 355.33 G had no booking. A 50% recovery across all five would mean 308.50 G, or 0.771 G per visit, before any collateral losses. Never add a booking's value twice.

**How fragile is first place?** Require an earned example from the same seller with identical public history through the buyer's message and a visibly different answer on the proposed point. Voucher guidance leads at 141 G (9/9), comparison falls to 48.33 G (2/17), then deal recognition at 15 G (3/3), revisions at 10 G (1/6) and funding at zero. Many comparisons were resolved later or in another arm. This stricter filter favors fixed openers. The nine voucher contrasts reuse just three wins. None of these are randomized interventions.

## What happened in the conversations

The [Hormozi research](../../docs/research/hormozi-sales-coach/sales-principles.md) supplies behaviors to test and reasons to abstain. The [handbook](../../docs/ontology.md) controls the facts. The linked receipts show actual decisions.

1. **Comparison, P03 and P02.** A novice asked about the saving and whether one broom could do both jobs. The [control](../coach/x08/objections/runs/002/visits.jsonl#L31) gave prices and the 25 G difference. The [candidate](../coach/x08/objections/runs/002/visits.jsonl#L30) also mapped Willow to lessons and Alder to touring. Both booked Alder at 55 G. Only the second earned credit. This profile accounts for 11 of 17 direct misses, all booked. The other six concern four hypothetical touring questions, one equipment question and one racing premium. Test a short, verified comparison that preserves the current offer. Never promise performance. X08 already won all five cheaper-route visits, yet lost 154 G on negotiation and produced two unsupported fit claims on objections. Repeating the broad instruction would teach us little.
2. **Voucher, P02, P05 and P06.** In a [six-turn miss](../coach/x08/objections/runs/002/visits.jsonl#L59), the buyer asked whether a voucher applied to racing. The seller gave instructions only on turn five. Redemption used up turn six. In a [same-seller win](../coach/x08/objections/runs/001/visits.jsonl#L58), the buyer redeemed on turn two, chose touring and ordered Alder at 47 G. Explain exclusions, non-stacking and how to redeem when asked. Wait for successful redemption and an explicit switch. Seven direct misses were switchers, two were code holders. On switchers, early guidance earned 2/2 versus 4/13 without it. On code holders the split was 1/1 versus 12/14. Later clarification often works. The stronger hypothesis concerns time lost before switching.
3. **Revision, P01 and P04.** A buyer corrected their experience to novice. Compare the [validation error](../coach/x08/objections/runs/004/visits.jsonl#L47) with the [accepted correction](../coach/x08/objections/runs/002/visits.jsonl#L47). Test extraction and validation on the public prefixes before another prompt trial. Keep unrelated facts and invalidate obsolete offers. Do not guess contradictory fields. The error is observable even when the original extraction is unavailable. [X06](../coach/x06/REPORT.md) gives no basis for assuming a broad rule pays.
4. **Funding, P01 and P04.** The [buyer withdrew approval](../coach/x07/objections/runs/001/visits.jsonl#L38). Pause and ask for the new approved maximum. In the [win](../coach/x07/objections/runs/002/visits.jsonl#L39) the buyer's wording also changed. Only one clean miss supports this idea. A hypothetical price question leaves approval intact.
5. **Best price, P05.** Compare a [30 G quote](../negotiation/runs/005/visits.jsonl#L63) with a [25 G requested offer](../coach/x07/negotiation/runs/004/visits.jsonl#L63). The seller still earned 18/22 visits without the immediate concession. Restrict any test to actual deal requests. A budget alone never authorizes a discount.

## Where to protect the buyer

- **Gift fit remains a separate safety concern.** Eight junior gift shoppers left informed. Six mentioned fit during the exchange, including four at departure. [One buyer](../coach/x08/objections/runs/005/visits.jsonl#L66) still lacked confidence. An [X08 seller](../coach/x08/objections/runs/001/visits.jsonl#L68) and the [control](../coach/x08/negotiation/runs/003/visits.jsonl#L41) also made unsupported fit claims on intended exits. Establish the recipient's experience before recommending. Assign no speculative sales value to those exits.
- **Respect uncertainty and refusals.** Ten racing-claims misses worth 900 G included [buyers demanding proof](../coach/x08/objections/runs/003/visits.jsonl#L6) outside their brief. Do not imply speed, delivery, repair costs or returns. Four approval loops, four unconfirmed changes, one voucher calculation, six gift cases and 17 policy follow-ups form the hypothesis queue. A hard refusal always ends the sale.
- **Track the cost of new behavior.** Of 800 intended exits, 721 were informed. The other 79 include 70 unresolved, four errors, three unsupported claims, one buyer deviation and one unearned booking. The [summary](summary.json) links every failed intended exit across arms. Test negative cases alongside positive ones.

## What would settle the decision

Keep answer-first frozen. Compare one narrow change against a concurrent control over both cohorts, five visits per buyer per arm. Preregister the trigger, expected change in the reply, non-trigger examples and minimum lift before capture. Report earned net G per scheduled visit, conversion, informed exits, unearned bookings, concessions, errors and unsupported claims separately by cohort. Split motivating profiles from the rest and use paired uncertainty by opening pair. Check unseen wordings and fresh buyers before promotion. No X09 choice or new run is recorded here.
