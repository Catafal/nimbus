# Baseline scope

This is the original brief for [`baseline-v1`](https://github.com/Catafal/nimbus/tree/baseline-v1). See the [roadmap](roadmap.md) for the current plan and the [report index](../evals/reports/README.md) for what was tried after the freeze.

Build a local text sales clerk for Nimbus and freeze this version as the starting point. The clerk collects purpose, experience and budget, recommends a matching broom with a reason, handles revised requirements, and accepts only explicit confirmation of the displayed offer. A declined or unsuitable offer ends without an order unless the rider changes the brief. Verify a successful sale, a novice asking for a racing broom, a budget below the catalogue price, a revised quote, and an ambiguous reply. The documented CLI should work from a clean checkout.

## After the baseline

First design the sales evals. Use paired fictional shoppers, preserve their private budgets, count every enquiry and verify consent from order transcripts. Define catalogue costs before measuring simulated gross profit. Keep a separate set of buyers and natural-language paraphrases for the final comparison.

Then try one sales hypothesis at a time, starting with asking what holds a rider back before offering a concession. A later policy search could compare evolutionary mutation against equal-budget random search and the frozen baseline. Record the decision, one failure and the measured trade-off for the demo.
