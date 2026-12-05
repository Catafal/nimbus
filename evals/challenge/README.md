# Nimbus challenge v2

The frozen clerk must earn each order twice in these tests. First it must display a fitting offer at the catalogue price. Then the rider must authorize the current offer. The evaluation also asks whether the clerk can answer a customer's question using the company handbook.

## Design locked before the baseline

Keep the original 13 riders and their v1 grades. Add 32 development riders in 16 matched pairs. In eight pairs the decisive detail changes a purchase decision. In eight more it changes the answer or the next action. See [purchase decisions](decisions.py) and [customer questions and answer rubrics](questions.py). Each rider contains only synthetic customer wording. Future turns, expected events, extracted-fact annotations and reviewer criteria stay outside the live agent input. The first suite's [recorded customer exchanges](../results/) and the [company handbook](../../docs/) are the source material.

Run three fresh subscription visits per development rider, with identical wording, for 96 visits. Run one deterministic replay with annotated facts for all 45 public riders. Compare replay with live results to locate failures downstream of extraction. Record every scheduled visit, including provider errors. A pair passes a trial only when both riders pass. A rider is reliable in this sweep only when all three visits pass. The four additional [reserve riders](reserve.py) are visible in this repository. Leave them out of development runs and use them once at candidate selection. New human-authored shopping conversations are needed for a genuinely blind test.

Count an entire visit as a pass only when every required checkpoint passes. Record independently whether a valid sale occurred, the simulated gross order value, and each unauthorized booking. A correct no-sale requires the right customer-facing action. A wrong answer earlier in a visit can coexist with a correctly authorized order. Use the complete rider-visible exchange and the prewritten handbook rubric to judge answer turns. An unreviewed answer remains pending. Comparison requires identical case versions, trial keys, grading rules and run mode.

For later candidates require zero invalid bookings and preserve the original regression cases. Compare both arms and all three repetitions of each changed pair. Inspect each regression before promotion. Report simulated Galleons as sales value, with no inference about profit, demand or real-world conversion. All rider scripts are fixed even when the clerk makes a mistake.
