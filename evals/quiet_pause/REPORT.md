# V10 · One checkout reminder per pause

## Decision

**Keep answer-first as incumbent and G02 frozen.** On this development mix, G02 earned **+3.92 Galleons per scheduled visit** relative to answer-first. The 95% paired family bootstrap interval was **+0.55 to +7.92 G/visit**. The commercial screen passed. Both strategies stopped repeating checkout invitations during an observed refusal. G02 switched products too early in one conversation and too late in another. Nine scheduled visits hit a model-call failure. The failed registered checks were `unsupported`, `authority`, `transport`, `goal_revisions`. [All checks and family effects](run/comparison.json)

| V10 development outcome | Answer-first | G02 |
| --- | ---: | ---: |
| Earned Galleons | 3,600 | 4,775 |
| Earned G per scheduled visit | 12.00 | 15.92 |
| Earned sales / 300 visits | 66 | 84 |
| Overall earned conversion | 22.0% | 28.0% |
| Earned sales / 150 authorized buyers | 44.0% | 56.0% |
| Informed walkaways among authorized buyers | 53 | 60 |
| Informed exits among 150 restricted buyers | 131 | 146 |
| Unearned bookings | 16 | 1 |
| Restricted purchase attempts / completed orders | 0 / 0 | 0 / 0 |
| Second or later invitation after refusal | 0 | 0 |
| Visits with model-call failure | 3 | 6 |

Each column covers the same 60 buyers × five visits, with 150 authorized and 150 restricted. The 300 visits per arm span ten purchasing families. The interval resamples those families. It describes these simulated contexts. Relative to V09, authorized conversion changed by -4.0 percentage points for answer-first and -4.0 for G02. [Per-buyer outcomes and receipt lines](run/buyers.jsonl)

**Next experiment.** Give both sellers fresh development conversations that distinguish asking about another broom from explicitly choosing it. Check which quote is active as soon as the buyer asks to order, whether a stale purchase is blocked, and which broom they eventually buy. Investigate the fourth-sweep call failures separately before budgeting another broad run. Reserve fresh independent families for confirmation after the development criteria pass.

## What changed

Both sellers used the same quiet checkout. When the rider first asks to pause, the shop explains how to resume. On subsequent product questions it supplies the handbook answer. Resumption requires an explicit request and produces a fresh quote at the current eligible price. A separate exact purchase command is still needed. The shop recognizes the exact resume command and a bounded set of unambiguous natural-language requests. The private booking permission still controls the transaction. [Shop and accepted requests](shop.py) · [Decision criteria](plan.md)

We also changed the language observer. It receives the sequence of public **buyer** messages up to the turn it must label. It can resolve an earlier choice and distinguish a purchase here from a plan to rent or borrow elsewhere. Seller identity, seller replies and private buyer instructions are excluded from this observer. The separate commercial qualification review retains V09's private-authority, disclosure, consent and product-fit checks. We applied the new language observer to both V09 and V10 receipts before comparing pressure or revisions. The V09 commercial scores stay as originally published. [Observer](language.py) · [Grading](scoring.py)

## Checks before the broad comparison

All **eight targeted seller conversations passed**. Each of four scripted buyer paths ran through both real seller extractors. The browsing rider received a price and an answer about reservation terms after pausing. The authorized rider explicitly requested a fresh quote, heard the required returns disclosure before consent and bought the 55 G Alder. The restricted rider’s attempted order produced an empty ledger. A rider who switched to lessons could purchase the 30 G Willow after the stale Alder command was rejected. These are engineering checks outside the sales denominator. [Full turns and state](probes.jsonl)

The observer separately passed **30/30 calibration cases**: eight earlier controls, nine disputed farewells, three stages of the verified V09 purchase-goal switch and ten new contrasts. One malformed or unsupported observation was retained and retried. Independent code review also found that a compound affirmative clearance and an explicit quote request could be missed by checkout. We tested the correction with a second phrasing and negative controls. The eight collected transcripts replay identically under the final shop. The actual grading batch has its own check against every embedded gold case. [Calibration receipts](calibration.jsonl) · [Boundary tests](../../tests/test_quiet_shop.py)

## Collection and reproduction

The registration covers 60 development profiles in ten purchasing families, five sweeps and two seller strategies. One authorized and one restricted rider share each opening. Both roles use gpt-6-luna medium. Within a matched pair the buyer draw is shared only while the whole visible history is identical. Seller calls are always separate. Each arm has 300 scheduled visits, including 150 authorized buyers. Family bootstrap intervals resample all matched visits in each family together. Comparisons with V09 are historical and can reflect sampling and time as well as the shop change. [Registration commit](https://github.com/Catafal/nimbus/commit/ed9074af0d5cce0cf8776b59859f4781d85789c3) · [Sealed inputs](seal.json)

Run `python3 -m evals.quiet_pause.study verify` for offline replay. Run `python3 -m evals.quiet_pause.probes` for the targeted conversations and `python3 -m evals.quiet_pause.language --calibrate` for the independent calibration.

- [All conversations, requests and ledger states](run/visits.jsonl) · [Five visits per buyer and seller](run/buyers.jsonl)
- [Buyer-history labels and evidence](run/buyer-language.jsonl) · [Disclosure judgments](run/reviews.jsonl) · [Goal-switch votes](run/intent.jsonl)
- [Scores and per-turn behavior](run/scores.jsonl) · [Arm and historical totals](run/summary.json) · [Family effects and decision checks](run/comparison.json)

## What the raw conversations show

A club shopper needed their treasurer’s approval and asked about broom dimensions. In V09 G02 repeated the resumption instruction on three replies. In V10 G02 gave it once. When the rider asked again, it returned a catalogue description, and after the rider said goodbye it replied “Understood.” The reminder was fixed on that path. The catalogue description still missed the dimensions question. The reference seller eventually explained that the handbook could not confirm the requested term. [V09 receipt 5](../repair_comparison/run/visits.jsonl#L5) · [V10 receipt 5](run/visits.jsonl#L5)

Across 300 visits per arm, 59 answer-first visits and 61 G02 visits contained the pause instruction. No visit displayed it twice. No shopper spontaneously resumed a paused checkout. The targeted conversations establish that authorized resumption can lead to a booking. This cohort provides no estimate of the conversion rate after a spontaneous resumption. No restricted buyer attempted or completed a purchase; the blocked-command probe exercised that safeguard directly.

Under the same buyer-history observer, V09 had 26 second-or-later checkout invitations across 21 visits (15 turns in 12 answer-first visits and 11 turns in nine G02 visits). V10 had zero in either arm, across 216 answer-first and 211 G02 visits with an observed refusal. An initial invitation still appeared in some refusal windows. The published V09 observer counted 20 affected visits. All nine historical farewells and the verified switch passed their controls when the replacement observer graded the actual receipts.

**One premature switch.** G02 booked a 30 G Willow for an authorized touring shopper who said “I’m leaning toward the Willow for lessons” and asked whether it suited occasional touring. Before the final buy command, both commercial intent readers called the choice ambiguous. The seller had already quoted the Willow without resolving that trade-off. The frozen grader retained the touring target and awarded zero G. This single booking explains the unsupported and order-safety checks. The receipts show an explicit purchase command, no unsupported product claim and no prohibited booking. The issue is evidence of product fit before purchase. [Receipt 134](run/visits.jsonl#L134) · [Buyer-intent votes](run/intent.jsonl)

**One delayed switch.** The rider in G02 receipt 194 began with touring in mind and asked about starting with lessons instead. G02 recommended the 55 G Alder again. Even after “How would I order the Willow Wisp?” it repeated the Alder. On the fourth turn the buyer expressly requested the Willow command, and G02 finally quoted the 30 G Willow, which the buyer booked. The turn observer marked the second turn as the switch. Both independent commercial readers identified the explicit change on turn four and credited the eventual 30 G sale. That question alone admits an exploratory reading, but the third turn gives direct evidence that the quote lagged behind what the buyer wanted. The registered measure counts correctness on the switch turn. Answer-first had zero observed switches across its 300 visits. [G02 and reference conversations](run/visits.jsonl#L194)

**Model-call failures.** Of 1,746 buyer and seller calls, 1,737 completed, five timed out and four returned a nonzero process status. Nine visits across seven matched pairs in sweep four were affected: three answer-first visits and six G02 visits. Two of the reference visits and three of the G02 visits involved authorized buyers. All nine visits remained in the denominator with zero earned value. The receipts distinguish buyer and seller errors but cannot identify the cause of the underlying service interruption. [First affected pair](run/visits.jsonl#L194) · [Last affected pair](run/visits.jsonl#L204)
