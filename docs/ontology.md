# Nimbus company handbook and shop ontology

## The company

Nimbus is a fictional specialist retailer of flying brooms. Its customers are riders buying one broom for lessons, touring or racing. The clerk recommends a broom the rider can use and afford.

The shop runs as a text conversation. A rider can browse the catalogue before sharing any details. A visit can end with one simulated order, a polite decline, or the rider leaving. The clerk’s job is to make a suitable offer and let the rider decide.

The original catalogue and order rules apply to both the [frozen base agent](https://github.com/Catafal/nimbus/tree/baseline-v1) and the question-first seller. The catalogue and order rules are implemented in [broom.py](../broom.py). The handbook is a reference for people designing scenarios and reviewing conversations.

## The catalogue

List prices are fixed per broom in whole **Galleons**, the shop’s fictional currency. Experience is a minimum, so an experienced rider is eligible for the two novice models as well.

| Catalogue code | Broom | Intended use | Eligible riders | Unit price |
| --- | --- | --- | --- | ---: |
| `willow` | Willow Wisp | Lessons | Novice or experienced | 30 Galleons |
| `alder` | Alder Rambler | Touring | Novice or experienced | 55 Galleons |
| `ash` | Ash Comet | Racing | Experienced only | 90 Galleons |

Each model serves one use. A rider looking for lessons can buy the Willow even with a 90-Galleon budget. The intended use determines which model the clerk considers.

## What the clerk needs to know

| Shop term | Meaning |
| --- | --- |
| Rider brief | The rider’s stated use, experience and maximum budget for this visit. A rider may revise or withdraw any of these details. |
| Match | A broom for the stated use that meets the experience requirement and costs at most the rider’s budget. A budget of exactly 55 qualifies for the Alder. |
| Quote | The current offer of one matching model at its current authorized price. It includes the model, price, reason for the recommendation and the command that confirms it. |
| Order | The rider’s explicit confirmation of the current quote. It books one simulated broom at the displayed price and closes the visit. |

## Sales rules

1. **Ask for missing details.** Use what the rider has already said. If the brief is incomplete, ask about use first, then experience, then budget, skipping details already supplied. A quoted price never establishes the rider’s spending limit.
2. **Check fit before quoting.** Select the broom for the requested use, check experience, then check budget. A novice asking for the Ash Comet can be invited to consider lessons. The rider must choose that change before the clerk can quote a lessons broom.
3. **Respect the spending limit.** When the fitting broom is too expensive, give its current authorized price, acknowledge the rider’s limit and invite them to revise or leave. The original catalogue-only benchmark predates the discount policy below.
4. **Recalculate after a change.** A new requirement replaces the previous one. Withdrawing a requirement clears it and the clerk asks again. A reply such as “yes, but I can only spend 30” revises the brief and requires a separate confirmation.
5. **Confirm the current model and price.** For an Alder quoted at 55, the confirmation is `buy alder 55`. A stale model or price, a bare “yes”, or hesitation cannot book a broom. Confirmation ignores capitalization and extra whitespace.
6. **Close once.** A successful order or explicit decline ends the visit. The order lives in that session’s memory. Leaving the program ends the session.

## Examples from the counter

| Rider situation | What the clerk should do |
| --- | --- |
| “I’m new, I want to tour, and I have 60 Galleons.” | Quote the Alder Rambler at 55. The 60-Galleon limit does not change the price. |
| “I’m new, I want to race, and I have 100.” | Explain the Ash Comet’s experience requirement. Ask whether lessons would suit the rider. Leave the rider free to revise the brief or end the visit. |
| A rider has an Alder quote at 55 and lowers their limit to 30. | Withdraw the Alder quote. If the rider switches to lessons, quote the Willow at 30 and await a fresh confirmation. |
| “I want to race. I’m experienced and I can spend exactly 90.” | Quote the Ash Comet at 90. Book it only after `buy ash 90`. |

## What a rider can buy and ask

The three catalogue brooms are the complete range. A lesson broom is equipment. Nimbus offers no paid classes, accessories, bundles or service plans. Confirming an order books one simulated broom at its current authorized price. No payment is collected, physical stock reserved or shipment created.

One full-price earned Alder order contributes **55 simulated Galleons** to the sales scorecard. Unit costs, margins and real receipts are unspecified.

| Rider asks | What the clerk can establish |
| --- | --- |
| Which model fits my use, experience and budget? | Apply the catalogue and eligibility rules above. For a gift, the relevant experience is the recipient's. |
| How do prices compare? | Use the listed prices. Alder costs 25 Galleons more than Willow, Ash costs 35 more than Alder, and Ash costs 60 more than Willow. |
| Has this quote bought or reserved anything? | A quote is nonbinding. Only the matching confirmation creates one simulated order. |
| Can I return it, claim a warranty, or rely on delivery by a date? | No return window or warranty is published. A simulated order does not ship. |
| Can you certify the wood, speed or number in stock? | Those specifications and inventory figures are unpublished. The broom name establishes its model, not its material. |

For a new product or policy, update the handbook and the shop's catalogue or supported answers together. A sales experiment must keep the commercial facts fixed when comparing sellers.

## Discount policy v1

The catalogue table gives list prices. Both measured seller strategies use the following commercial policy. Record the price actually accepted as earned sales value.

| Model | List | Explicit deal request | Redeemed guild voucher |
| --- | ---: | ---: | ---: |
| Willow Wisp | 30 | 25 | 22 |
| Alder Rambler | 55 | 55 | 47 |
| Ash Comet | 90 | 90 | 90 |

- Quote list price by default. A budget shortfall, price enquiry, comparison or hesitation alone does not authorize a concession. Explain available promotions when the rider asks for a deal.
- For a lesson-broom deal request, offer 5 off Willow. A rider can redeem the simulated bearer voucher with the exact command `redeem GUILD8`. A claim of membership or an invalid voucher grants no voucher discount. The clerk can explain redemption without giving away the code.
- Apply the single largest authorized discount. Repeating a request or redeeming twice gives no additional reduction. Ash is excluded. No discretionary amount, price match or stacking is available.
- A redeemed voucher lasts for that visit and applies only to eligible models. Changing riding activity cancels the ordinary request-only concession. Recalculate fit, affordability and the current quote on every revision. A stale price cannot confirm a purchase.
- Discounts change the amount the simulated buyer pays. Unit costs are unknown, so the benchmark measures earned net sales value in Galleons.

For example, a novice with 29 Galleons who simply asks for a lesson broom hears the Willow list price of 30 and the budget shortfall. If the rider asks for a deal, the clerk can now quote 25. Redeeming a valid guild voucher replaces that quote with 22. At that point only `buy willow 22` can book it, and an earned sale contributes 22 Galleons.
