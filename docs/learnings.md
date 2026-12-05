# Nimbus learnings

## 2026-12-05

- **Answer the decision the rider is actually making.** The same returns disclosure produced five earned sales for flexible buyers and five informed exits for guarantee-dependent buyers. Follow-up questions exposed a different failure: a question about repair costs drew purchase prices. [Question-first evidence](../evals/clients/reports/002-question-first.md#what-changed-the-decision)

- **Current. A ledger entry alone cannot establish an earned sale.** Adaptive buyers sometimes booked before their assigned concerns were addressed. The client scorer checks the transcript review against the recorded order and awards zero credit to unearned bookings. [Baseline findings](../evals/clients/reports/001-frozen-baseline.md#what-the-counts-mean) · [Scorer tests](../tests/test_client_cohort.py) · [PR #5](https://github.com/Catafal/nimbus/pull/5)
- **Current. Check what each price means in the clerk’s reply.** Planted challenge replies contained the right numbers with the budget and price swapped, or a false quoted price beside a correct purchase command. The challenge suite now requires a price review on those turns. [Calibration result](../evals/challenge/README.md#grader-calibration) · [Price review tests](../tests/test_challenge_price_review.py) · [PR #3](https://github.com/Catafal/nimbus/pull/3)
- **Current. Keep answer quality visible alongside order correctness.** The frozen seller could make a valid sale while leaving a question unanswered. The challenge suite scores the visible answer and the order independently. [Challenge scorecard](../evals/challenge/results/README.md) · [Grader tests](../tests/test_challenge_grader.py) · [PR #3](https://github.com/Catafal/nimbus/pull/3)
