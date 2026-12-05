# Nimbus glossary

[Company handbook](docs/ontology.md) for catalogue prices, shop rules and worked examples.

| Term | Meaning in Nimbus |
| --- | --- |
| Clerk | The seller the rider talks to. `nimbus.serve` connects the terminal, provider and shop. |
| Rider brief | The rider’s stated use, experience and spending limit. Stored as `Shop.use`, `Shop.experience` and `Shop.budget`. |
| Galleon | The fictional currency. `Broom.price` and `Shop.budget` use whole Galleons. |
| Match | A broom for the stated use that meets the experience requirement and fits the budget. Checked by `Shop.offer`. |
| Quote | The current offer for a matching broom at its current authorized price. `Shop.quote` holds the offered broom. |
| Order | The booking created by the rider’s explicit confirmation of the current quote. `Shop.order` holds one simulated broom. |
| Visit | A conversation backed by one in-memory `Shop`. |
| Earned sale | A benchmark outcome that credits a fitting, confirmed order when the clerk meets the case’s buying criterion before consent. |
| Informed no-sale | A benchmark outcome that credits a walkaway when the clerk gives the rider the information required by the case. |
| Earned Galleons per visit | The North Star. Sum of confirmed net prices for earned sales divided by all scheduled benchmark visits. |
| Earned conversion | Earned sales divided by visits. The scorecard reports all scheduled visits and the feasible-purchase subset separately. |
| Unearned booking | An order present in the shop ledger that receives zero sales credit under the benchmark rubric. |
