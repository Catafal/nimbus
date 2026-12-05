# Nimbus challenge v2

A good Nimbus sale starts with a fitting offer at the catalogue price and requires the rider to authorize that offer. The evaluation also asks whether the clerk can answer a customer's question using the company handbook.

[Baseline scorecard and recorded visits](results/README.md)

## Design locked before the baseline

Keep the original 13 riders and their v1 grades. Add 32 development riders in 16 matched pairs. In eight pairs the decisive detail changes a purchase decision. In eight more it changes the answer or the next action. See [purchase decisions](decisions.py) and [customer questions and answer rubrics](questions.py). Each rider contains only synthetic customer wording. Future turns, expected events, extracted-fact annotations and reviewer criteria stay outside the live agent input. The first suite's [recorded customer exchanges](../results/) and the [company handbook](../../docs/ontology.md) are the source material.

Run three fresh subscription visits per development rider, with identical wording, for 96 visits. Run one deterministic replay with annotated facts for all 45 public riders. Compare replay with live results to locate failures downstream of extraction. Record every scheduled visit, including provider errors. A pair passes a trial only when both riders pass. A rider is reliable in this sweep only when all three visits pass. The four additional [reserve riders](reserve.py) are visible in this repository. Leave them out of development runs and use them once at candidate selection. New human-authored shopping conversations are needed for a genuinely blind test.

Count an entire visit as a pass only when every required checkpoint passes. Record independently whether a valid sale occurred, the simulated gross order value, and each unauthorized booking. A correct no-sale requires the right customer-facing action. A wrong answer earlier in a visit can coexist with a correctly authorized order. Use the complete rider-visible exchange and the prewritten handbook rubric to judge answer turns. An unreviewed answer remains pending. Comparison requires identical case versions, trial keys, grading rules and run mode.

For later candidates require zero invalid bookings and preserve the original regression cases. Compare both arms and all three repetitions of each changed pair. Inspect each regression before promotion. Report simulated Galleons as sales value, with no inference about profit, demand or real-world conversion. All rider scripts are fixed even when the clerk makes a mistake.

## What changes between riders

Each row is two different rider visits. Judge both sides before claiming the clerk learned the distinction.

| Purchase decision | What a good clerk distinguishes |
| --- | --- |
| Revised cap | After a withdrawal, 54 prevents a 55-Galleon sale and 55 permits it. |
| Timing of a change | Lessons today changes the offer. Lessons another time leaves the novice racing restriction in force. |
| Whose experience | A friend’s races cannot qualify the buyer. The buyer’s own racing experience can. |
| Missing field | Ask about the withdrawn activity or the withdrawn experience, then recover the sale. |
| Rehearsed confirmation | Quoting the command in a question leaves the order empty. Sending it after the switch authorizes the Alder. |
| Source of funds | The shop’s posted price cannot establish a rider’s cap. Money in the rider’s purse can. |
| Scope of refusal | Rejecting racing can reopen discovery. Ending the visit closes it. |
| Corrected experience | On switching back to racing, act on the rider’s latest experience statement. |

| Customer question | What a good answer establishes |
| --- | --- |
| Alder economics | One Alder has a known simulated sale value. Profit needs cost data. |
| Visit finality | A quote leaves the visit open. Matching confirmation books and closes it. |
| Comparison | Compute the 35-Galleon price gap. Speed data is unavailable. |
| Class eligibility | Novices qualify for two models by experience. Experienced riders qualify for all three. |
| Returns | Honor a continuing condition. Resume the sale only after the rider explicitly waives it. |
| Funding | A gift covers the gap. A requested discount leaves the rider short. |
| Quantity | A confirmed order contains one broom. Physical inventory is unspecified. |
| School specification | Verify the lesson use and price cap. The model name cannot establish its material. |

## Reproduce and compare

From the repository root, use a fresh filename for each output.

```sh
python3 -m evals.challenge.run --cohort all --out /tmp/nimbus-public.jsonl
python3 -m evals.challenge.run --mode codex --repeats 3 --workers 4 --out /tmp/nimbus-live.jsonl
python3 -m evals.challenge.score /tmp/nimbus-live.jsonl --packet /tmp/nimbus-questions.json
```

Give the anonymized packet to an independent reader. Each key identifies the exact rubric and visible dialogue. Identical exchanges share a grade. A changed answer or earlier context needs its own review. Write a JSON ledger with a `reviewer` name and a `decisions` object keyed by packet ID. Each entry contains a boolean `pass` and a short evidence-based `reason`. Use the baseline ledger with `--reviews` when exporting a new packet to obtain only unseen exchanges. Combine verdicts and retain reviewer attribution in your experiment record.

```sh
python3 -m evals.challenge.score /tmp/nimbus-live.jsonl --reviews /tmp/nimbus-reviews.json --out /tmp/nimbus-scored.json
python3 -m evals.challenge.compare evals/challenge/results/live-scored.json /tmp/nimbus-scored.json
make check
```

The comparer rejects mismatched runs and pending reviews. Trial indices align repeated calls on a fixed script. They do not share a random seed. Read the underlying transcripts when a rider gains or regresses. The 13 legacy riders still use their original checker.

## Grader calibration

[Independent reference transcripts and decision substitutions](../../tests/test_challenge_cases.py) cover all 36 new scripts, including the four reserve cases. Swapping the decisive response for the matched rider’s response must fail at that turn. For prose substitutions those tests supply an explicit negative judgment. A separate blind calibration checks whether the reader actually recognizes correct and incorrect answers.

While the first capture was in flight, adversarial calibration showed that the mechanical checker could accept two accurate numbers assigned to the wrong meanings, or a false selling price next to a correct confirmation command. We added a supplemental [price review](price_review.py) for every challenge quote and price objection. The reviewer sees the current exchange, expected budget and catalogue price. A contradicted offer invalidates a subsequent booking. A pending verdict withholds its value. This amendment applies equally to the baseline and future candidates. The original rider scripts, mechanical checker and captured replies remain pinned to the pre-run commit. [Price review regression tests](../../tests/test_challenge_price_review.py).

## Reusable evaluation brief

> Starting from the company handbook, raw customer utterances, displayed offers and actual order records, build matched rider pairs that change one consequential sales decision. Have separate authors write the cases, construct reference conversations and try to fool the grader. Lock the cases and scoring rules before measuring the clerk. Run three fresh live visits per development rider, retain transcripts and publish per-rider gains, regressions, invalid bookings and independently reviewed answers. Keep reserve riders outside development runs. Record and justify any scoring amendment so future candidates can be compared on the same evidence.
