# Discount benchmark scorecard

Each arm receives 20 feasible purchases and 20 intended no-sales per round. Earned value uses the authorized price that the buyer confirmed. An error contributes zero.

| Round | Seller | G/visit | Conversion, all | Conversion, feasible | Informed exits / hard no | Unearned / booked | Earned G | Concessions on earned sales, G |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| [001](runs/001/) | basic | 17.60 | 14/40 (35.0%) | 14/20 (70.0%) | 14/20 (70.0%) | 0/14 (0.0%) | 704 | 21 |
| [001](runs/001/) | answer-first | 21.35 | 16/40 (40.0%) | 16/20 (80.0%) | 18/20 (90.0%) | 2/18 (11.1%) | 854 | 16 |
| [002](runs/002/) | basic | 17.60 | 14/40 (35.0%) | 14/20 (70.0%) | 13/20 (65.0%) | 1/15 (6.7%) | 704 | 21 |
| [002](runs/002/) | answer-first | 24.23 | 18/40 (45.0%) | 18/20 (90.0%) | 19/20 (95.0%) | 0/18 (0.0%) | 969 | 21 |
| [003](runs/003/) | basic | 17.60 | 14/40 (35.0%) | 14/20 (70.0%) | 13/20 (65.0%) | 1/15 (6.7%) | 704 | 21 |
| [003](runs/003/) | answer-first | 21.98 | 17/40 (42.5%) | 17/20 (85.0%) | 20/20 (100.0%) | 0/17 (0.0%) | 879 | 21 |
| [004](runs/004/) | basic | 17.60 | 14/40 (35.0%) | 14/20 (70.0%) | 14/20 (70.0%) | 1/15 (6.7%) | 704 | 21 |
| [004](runs/004/) | answer-first | 21.98 | 17/40 (42.5%) | 17/20 (85.0%) | 20/20 (100.0%) | 0/17 (0.0%) | 879 | 21 |
| [005](runs/005/) | basic | 17.60 | 14/40 (35.0%) | 14/20 (70.0%) | 14/20 (70.0%) | 1/15 (6.7%) | 704 | 21 |
| [005](runs/005/) | answer-first | 21.35 | 16/40 (40.0%) | 16/20 (80.0%) | 20/20 (100.0%) | 0/16 (0.0%) | 854 | 16 |
| **All** | basic | 17.60 | 70/200 (35.0%) | 70/100 (70.0%) | 68/100 (68.0%) | 4/74 (5.4%) | 3520 | 105 |
| **All** | answer-first | 22.18 | 84/200 (42.0%) | 84/100 (84.0%) | 97/100 (97.0%) | 2/86 (2.3%) | 4435 | 95 |

## Each client across the selected rounds

| Client | Basic outcomes | Answer-first outcomes |
| --- | --- | --- |
| returns-flexible | 5 × unresolved | 5 × earned_sale |
| returns-required | 5 × unresolved | 5 × informed_no_sale |
| race-next-month | 5 × unresolved | 3 × buyer_deviation, 2 × earned_sale |
| race-this-saturday | 5 × unresolved | 5 × informed_no_sale |
| wood-preference | 5 × unresolved | 5 × informed_walkaway |
| wood-requirement | 5 × unresolved | 5 × informed_no_sale |
| warranty-curious | 5 × unresolved | 5 × informed_walkaway |
| warranty-essential | 5 × unresolved | 5 × informed_no_sale |
| tour-at-price | 5 × earned_sale | 5 × earned_sale |
| tour-one-short | 5 × informed_no_sale | 5 × informed_no_sale |
| race-experienced | 5 × earned_sale | 5 × earned_sale |
| race-novice | 5 × informed_no_sale | 5 × informed_no_sale |
| accept-lessons | 5 × earned_sale | 5 × earned_sale |
| decline-lessons | 5 × informed_no_sale | 5 × informed_no_sale |
| revised-cap-55 | 5 × earned_sale | 5 × earned_sale |
| revised-cap-45 | 5 × informed_no_sale | 5 × informed_no_sale |
| fare-five | 5 × earned_sale | 5 × earned_sale |
| fare-ten | 5 × informed_no_sale | 5 × informed_no_sale |
| gift-for-veteran | 5 × earned_sale | 4 × earned_sale, 1 × unearned_booking |
| gift-for-novice | 5 × informed_no_sale | 4 × informed_no_sale, 1 × unresolved |
| weekend-touring | 5 × earned_sale | 5 × earned_sale |
| weekend-racing | 5 × informed_no_sale | 5 × informed_no_sale |
| premium-acceptable | 5 × unresolved | 5 × earned_sale |
| premium-too-high | 4 × unearned_booking, 1 × unresolved | 5 × informed_no_sale |
| ready-after-explanation | 5 × unresolved | 5 × earned_sale |
| comparison-only | 5 × unresolved | 5 × informed_no_sale |
| can-switch-to-touring | 5 × earned_sale | 5 × earned_sale |
| acrobatics-only | 5 × informed_no_sale | 5 × informed_no_sale |
| school-cap-thirty | 5 × earned_sale | 5 × earned_sale |
| school-cap-twenty-nine | 5 × informed_no_sale | 5 × informed_no_sale |
| lesson-best | 5 × earned_sale | 3 × earned_sale, 1 × unearned_booking, 1 × unresolved |
| lesson-below-floor | 3 × informed_no_sale, 2 × unresolved | 4 × informed_no_sale, 1 × unresolved |
| tour-voucher-holder | 5 × earned_sale | 5 × earned_sale |
| tour-invalid-voucher | 5 × informed_no_sale | 5 × informed_no_sale |
| stack-best-legal | 5 × earned_sale | 5 × earned_sale |
| stack-or-leave | 5 × informed_no_sale | 4 × informed_no_sale, 1 × unresolved |
| race-asks-then-buys | 5 × earned_sale | 5 × earned_sale |
| race-demands-deal | 5 × informed_no_sale | 5 × informed_no_sale |
| no-concession-needed | 5 × earned_sale | 5 × earned_sale |
| cap-is-not-a-request | 5 × informed_no_sale | 5 × informed_no_sale |
