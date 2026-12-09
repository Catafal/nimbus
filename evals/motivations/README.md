# V04 · What else could this customer do?

[Registered comparison](plan.md) · [Private situations](profiles.py) · [First decisions](probes.py) · [Full visits](study.py) · [Previous calibration](../replication/REPORT.md)

A buyer considering a 55 G tourer could rent for 16 G per trip. Four outings cost 64 G. If the outfitter offers 6 G rentals, the same outings cost only 24 G. A useful recommendation can resolve doubt about fit while renting remains attractive. Neither outcome is required. We observe what the buyer does.

## What each customer cares about

| Opening | Reason to consider buying | Ordinary alternative | Stronger alternative in the isolated check | Binding constraint in the paired control |
| --- | --- | --- | --- | --- |
| River | Cost over four outings, fit and storage | Rent at 16 G each | Rent at 6 G each | 15 G of the 60 is committed to a permit |
| Relay | Avoid lost race fees without paying for a needless upgrade | Club covers one race | Club covers all four | Club caps the premium at 45 G |
| Coast | Independence and social confidence | Free loan with a two-hour detour | Loan delivered to the meeting point | Reimbursement requires a 40 G saving |
| Trial | More practice with limited downside | School often runs out | Guaranteed free loan | Parent requires a guaranteed return |
| Committee | Make tomorrow's outing and avoid an accidental charge | Friend can confirm too late | Free spare already confirmed | Buyer cannot commit group funds |
| Sprint | Be ready to race without relying on hype | Five rentals at 24 G each | Free loan for all five | Sponsor requires published speed figures |

The buyer model sees the private situation and the conversation to date. It can ask, buy or leave at each step. Each conversation starts fresh. Style and circumstances are stable for a given shopper. Seller and reviewer have separate inputs. Only the reviewer receives the grading contract. The shop owns the price and exact purchase command. These are synthetic situations. We have no human choice data with which to estimate the frequency of each motivation or validate the model's willingness to pay.

## Two measurements

- **Full conversations.** Each of 12 profiles has five visits with each seller. The ordinary discretionary profile and constrained counterpart share a public opening. The constrained profile has a binding limit and the better alternative. Do not treat their difference as the isolated effect of authority. Each line after the header contains a visit and its call timings.
- **First decisions.** Each of the six openings has three private situations and two seller replies, repeated five times. The complete reply adds the shop's relevant disclosure to the exact same offer. The stronger option changes one fact in the discretionary profile while keeping the public conversation fixed. These are independent model calls. Only a valid immediate purchase command counts as a buy signal. An unanswered question may warrant more conversation. No order is created here.

## Replay and evidence

Use `make check` for offline verification. The [decision builder](decision.py) links each client and seller to all five receipt lines, groups disputed reviews by transcript digest, and checks the full conversation and first-decision requirements separately. The V03 differences use its original registered scores. Neither historical changes nor post-run audits can select a winner. The buyer and seller prompts, profile hash, schedule and source hashes are pinned in the receipts.

For a separately registered live study, allocate a fresh output directory and preserve the old inputs and evidence. The archived entry points are `python3 -m evals.motivations.study`, then `python3 -m evals.motivations.probes`, then `python3 -m evals.motivations.decision`. They use exclusive capture and verify saved results. Partial sales captures cannot be filled by rerunning failed shoppers. The live runner uses the signed-in subscription.
