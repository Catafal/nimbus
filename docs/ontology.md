# Broom shop ontology

A **rider** describes one intended use, their experience and their spending limit. **Use** is lessons, touring or racing. **Experience** is novice or experienced. A **budget** is the most the rider will pay, inclusive, in whole Galleons.

A **broom model** has a stable catalogue code, name, supported use, minimum experience and fixed unit price. The fictional house catalogue has three entries.

| Code | Model | Use | Minimum experience | Price in Galleons |
| --- | --- | --- | --- | ---: |
| willow | Willow Wisp | Lessons | Novice | 30 |
| alder | Alder Rambler | Touring | Novice | 55 |
| ash | Ash Comet | Racing | Experienced | 90 |

A **match** meets the requested use, experience and budget together. An experienced rider may use a novice model. A **quote** identifies one fitting model at its catalogue price. A changed requirement voids the previous quote as soon as the agent understands the change. When nothing fits, the agent explains the binding constraint and the rider may revise it.

An **order** is one rider's explicit acceptance of the currently displayed quote, for one broom, within one conversation. A decline closes the conversation. Ordering is simulated; closing the program ends the session.

A price or use revision made alongside assent takes precedence. The rider sees the resulting quote and confirms it in a separate turn.
