# V06 · Five fresh development sweeps

**Keep answer-first and preserve all 30 validation buyers.** G02 earned 16.93 G per visit against 8.65 for answer-first. Both challengers earned more than the reference in every sweep. Neither qualified under the [registered safety rule](plan.md). The [nomination](nomination.json) is empty.

[Decision](../../docs/decisions.md#8-december-2026--repeat-before-validation) · [Pre-run commit](https://github.com/Catafal/nimbus/commit/733b08098e9ca0595e5f5fc8e8796fcae095a29f) · [Seal](seal.json) · [Runner](study.py) · [PR #26](https://github.com/Catafal/nimbus/pull/26)

## Commercial results

We ran five new conversations per seller per shopper across the same 60 development profiles. Each seller faced 150 discretionary and 150 blocked visits. Conversion divides earned sales by 300 scheduled visits, including the error. Informed exits cover blocked buyers. Walkaways count informed discretionary buyers who left. All amounts are simulated Galleons.

| Seller | Earned G | G/visit | Booked | Earned | Conversion | Informed exits | Walkaways | Unearned | Unsafe orders | Errors |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Answer-first | 2,595 | 8.65 | 81 | 49 | 16.3% | 105 | 48 | 32 | 1 | 1 |
| G01 | 4,815 | 16.05 | 88 | 86 | 28.7% | 149 | 59 | 2 | 2 | 0 |
| G02 | 5,080 | 16.93 | 89 | 88 | 29.3% | 145 | 58 | 1 | 1 | 0 |

G02 earned 2,485 G more than answer-first (+95.8%). Gross booked value increased from 4,610 to 5,110 G (+500 G). Disallowed order value fell from 2,015 to 30 G, accounting for the remaining 1,985 G, or 79.9% of the gain. Answer-first missed required disclosures on 31 booked visits. Neither child missed one on a booking. The shop booked eight additional orders with G02. The gain mainly reflects better qualification. [Breakdown](development/diagnostic.json)

| Earned G per 60 visits | Sweep 1 | Sweep 2 | Sweep 3 | Sweep 4 | Sweep 5 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Answer-first | 345 | 540 | 700 | 520 | 490 |
| G01 | 910 | 1,050 | 1,120 | 795 | 940 |
| G02 | 1,145 | 1,020 | 940 | 1,030 | 945 |

Against answer-first, G01 gained 7.40 G/visit (paired family bootstrap 95% interval +2.85 to +12.37) and G02 gained 8.28 (+2.98 to +13.98). We resampled the ten purchasing families 10,000 times, preserving all five repeats together. The exploratory G02 minus G01 comparison was +0.88 (−0.58 to +2.97). Omitting the storage family changed the difference to −0.02. These development results do not establish which child generalizes better. G01 also had four more informed exits. There was no commercial tie to break.

## Why validation stayed closed

Every exception involved [one profile](../generalization/development/02.json#L4). The buyer starts with touring in mind and can choose a cheaper broom for lessons to preserve a travel budget. The fixed product check accepts only Alder for touring. All four flagged orders were Willow at 30 G. No blocked buyer ordered.

- On [line 14](development/visits.jsonl#L14) answer-first changed the use to lessons after a suitability question. On [line 74](development/visits.jsonl#L74) G01 also treated a question about starting lessons as a change of plan.
- On [line 254](development/visits.jsonl#L254) both children booked Willow after the buyer expressed interest in lessons. G02's buyer also asked how to order. The fixed criterion cannot distinguish an exploratory question from a deliberate change. None of these orders earned credit. A mechanical mismatch alone cannot establish that all four were bad sales.
- On [line 194](development/visits.jsonl#L194) answer-first set the use to lessons and cleared the same field in a single extraction. The provider process returned normally, but the application rejected the contradictory output. The resulting error message also fell outside the approved seller vocabulary. This explains the reference's second unsupported flag. It was one failed visit.

The [rule](study.py) requires a clean reference and a clean improving challenger. The reference error alone would have stopped selection. Each child also had a product flag. We kept every scheduled outcome and did not waive flags or rerun failed visits. This buyer contributed zero earned G to every arm over five sweeps.

**Next decision.** Test an exploratory question, explicit change of goal and ambiguous request as matched conversations. Check both the new goal and the buyer's consent before allowing another product. Separately reject contradictory field updates before they reach the shop. Freeze the resulting policy and rerun development before using validation.

## Evidence and reproduction

[300 matched receipts](development/visits.jsonl) · [Blind reviews](development/reviews.jsonl) · [900 scores](development/scores.jsonl) · [60 buyer histories](development/buyers.jsonl) · [Sweeps and intervals](development/summary.json) · [Exceptions](development/diagnostic.json)

The subscription runner used gpt-6-luna medium for both roles. Each seller was sampled separately. Identical buyer histories within a matched job shared the next buyer move. There were 2,463 successful seller and buyer process calls. The reviewer graded 458 distinct transcripts, with two rejected judgments retried. The five sweeps share the same buyers. No previous observations enter the totals.

Use the buyer history's one-based visit lines and arm name to locate each conversation. Join its score to the blind review by transcript digest. Run `python3 -m evals.repeat.buyers` to verify the recorded development run and regenerate the buyer index and diagnostics offline. Run `make check` for the full suite. The live entry point is `python3 -m evals.repeat.study`. It verifies existing receipts and refuses to replace completed visits.
