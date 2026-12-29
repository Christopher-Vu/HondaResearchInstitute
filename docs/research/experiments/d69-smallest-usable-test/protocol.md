# D69: how small may a test be before the matched deal can say nothing? On made-up pools only

**Made-up data, planned after D67's result.** Written 2026-12-28 at 20:38 PST and committed alone, before any D69 code is committed. It is step 3 of `results/h21/review-20261228-r72.md`. No number that comes out of it is a measurement on a real pool. The only data file
it opens is the test pools' route manifest, as D67 did. So it is no look at H28's pool, and H29's drives stay closed. It changes no pre-registered word and tunes no method.

## Words

- A **pair** is one Fail2Drive route with an unseen object and its **twin**, the same route without it. Each is driven once for each traffic **seed**. A pair **fails** if at least one of its drives with the object fails. A **failure type** counts if it has at least 5 failing drives.
- The **caption row** is six lists of 8 to 10 groups of failing drives. The **rival** is one list cut from a tree, as in D67. A **lead** is the caption row's score minus the rival's.
- A **link** of 30% means that 30% of the failing drives with the object have a description that names their failure type. Drives with the same name land in the same group. A link of 0% means that the captions know nothing about the types. The rival has no link anywhere in this study.
- The **matched deal** hands the failing pairs out to the failure types again at random, and only pairs with equally many failing drives trade places. The **share** is (deals with a lead at least as large, plus 1) over (deals plus 1). A **yes** is a share of 0.05 or less.
- The deal gives **no reading** if more than a third of the pairs have nobody to trade with, or if there are so few different deals that no share below 0.05 is possible (D66's rule, unchanged).
- **Power** is how often the test says yes when there is a link.

## Question

How many failure types, failing pairs and seeds does a team need before the matched deal can say anything? D67 answered this for 2 and 7 types with six seeds and one link: 40 pairs were enough, 20 were too few. H29's shape (5 types, 16 pairs) was never tried with this test, and neither were fewer seeds or weaker links.

## Is it worth it?

Yes. All four referees of round 72 name the tiny blind test, and the review asks for this table. A team that plans a test can use it, whatever it says. It costs no SU and no paid call.

## The made-up pools

D67's own functions make every pool and every list, imported and not copied: `made_up_pool`, `both_lists`, and through D67 the scorer, D63's `Table` with its matched deal, and D66's `unread`. The lists are D67's columns D and E: both follow routes, and the rival has 4 wasted places. New choices:

1. **How many roads.** The test manifest has 17 types with 5 or 10 pairs, about 6 each. A pool of size c has c new pairs in the place of each one. c is the smallest whole number with 6 x types x c at or above the number of failing pairs. This gives D67's own sizes, except at 2 types and 80 pairs (7 in place of 8).
   With one seed only about half of the pairs fail (D67's failure rates have a mean of 0.47), so c is taken for twice the number of failing pairs.
2. **How many failures.** 357 of every 1,200 drives, SimLingo's published total on its test pool. The drives that are not behind the counted types add noise to the lists, as in D67.
3. **One seed.** Then a failing pair has exactly one failing drive, so a type needs 5 failing pairs to count. D67's function asks for 2 pairs a type and would search for ever. So it is told to ask for no number of failing drives, and the whole pool is drawn again until every type has its 5.

## The grid, and what was cut

Types 2, 3, 5, 7, 10. Failing pairs behind them 10, 16, 20, 32, 40, 80, 160 (in all, not for each type). Seeds 1, 3, 6. Links 0%, 20%, 30%, 50%. Of the 105 shapes 84 are run.

| Left out | Shapes | Why |
|---|---:|---|
| One seed and fewer than 5 pairs a type | 13 | The types would not count, by the study's own rule of 5 failing drives |
| Three or six seeds and fewer than 2 pairs a type (7 types with 10 pairs, 10 types with 10 or 16) | 6 | D67's pools ask for 2 pairs a type |
| Three or six seeds, 10 types with 20 pairs | 2 | Cut for time. Every type would need exactly two pairs, and a random draw almost never does that |

The table prints these cells as `not run` with the reason, and never as a result.

Five more shapes, all with six seeds:

| Shape | Types, pairs, failing drives, c | What it is for |
|---|---|---|
| UniAD's size | 2, 10, 837, 1 | the first prediction. 10 is the most that its test pool can have |
| H29's shape | 5, 16, 340, 1 | the second prediction (printed totals only) |
| SimLingo's test pool | 7, 32, 357, 1 | the pool behind Finding 1 with the most types (32 pairs: D63's report) |
| Many failures, 2 types | 2, 40, 3348, 4 | the same as the grid's cell, with UniAD's level of failures (837 of 1,200) |
| Many failures, 7 types | 7, 40, 837, 1 | the same |

**Tries.** 800 new pools for each shape, 199 matched deals for each pool. The four links share the pool and its deals, and each has its own two lists. Six of the shapes are D67's own at six seeds (2 types with 10, 20 and 40 pairs, 7 types with 40, 80 and 160), so there the 0% and 30% columns are a repeat with new random numbers.

**The error this leaves** (exact 95% intervals): 5% is known to [3.6%, 6.7%], 20% to [17.3%, 22.9%] and 80% to [77.1%, 82.7%].

**Random numbers.** `numpy.random.default_rng` with [69, 0, shape, 0, try] for pools and deals and [69, 1, shape, link, try] for lists. The program runs once. If it must run again after a repair, both outputs are reported.

## How to read it, fixed now

A try without a reading counts as "not found".

| Word for a cell | When |
|---|---|
| `cannot be read` | the deal gives no reading in more than 20% of the tries (more than 160 of 800), whatever the link |
| `enough` | the 95% interval of the found links lies above 80% (663 tries or more) |
| `too few` | the interval lies below 80% (617 or fewer) |
| `at the line` | anything between |

- **The smallest usable test** for a number of types, a number of seeds and a link is the smallest number of pairs that is `enough`, if every larger number run is `enough` too. If there is none, the table says "more than 160". The true limit lies between that number and the next smaller one on the grid, so the smaller one's word is printed beside it.
- **Can be read from** is the smallest number of pairs that is not `cannot be read`, if no larger number is.
- **False alarms (the 0% column).** Two checks. (a) In no shape with 100 readable tries or more may the exact 99.9% interval of the yeses among the readable tries lie above 5%. With 89 shapes a fair test fails this in about 4% of runs. (b) Over all shapes together the 95% interval of the yeses may not lie above 5%.
  If one fails, the word is `too many false alarms`, a fault in the program is looked for first, and no number for a link is used until it is explained. If both pass, the word is `as chance allows`. A rate below 5% is no fault: small pools have few different deals.
- **Against D67.** In the six shared shapes the counts of 0% and 30% stand beside D67's (600 tries each). If a Fisher test gives p below 0.001 in one of the 12 comparisons, a fault is looked for first.
- **More failures.** If a word of the two "many failures" shapes differs from the grid's cell, the report says that the table holds for SimLingo's level of failures only.

## Predictions

| Prediction | Holds | Is wrong | Otherwise |
|---|---|---|---|
| 1. A pool of UniAD's size cannot be read | `cannot be read` | any other word | |
| 2. A pool of H29's shape finds a 30% link in fewer than 80% of tries | `too few` or `cannot be read` | `enough` | `at the line`: undecided |

**The first is nearly known.** D67 found no reading in 529 of 600 such pools. It is a repeat, and it should not be counted as a success of this plan. The second is open: D67's nearest cell (2 types, 20 pairs) found the link in 400 of 600.
My own guesses, with no bearing on a word: 32 pairs are enough for a 30% link with six seeds, a 20% link needs 80, one seed needs about twice the pairs of six, and the number of types matters less than the number of pairs.

**What a wrong prediction means.**
- *1 is wrong:* then D67's count does not come out again, and the program is checked first. If it stands, D66's check on UniAD's real pool can be expected to give a word, and "too small to read" may not be said of UniAD.
- *2 is wrong:* then the matched deal is strong enough at H29's size for a link of 30%. The plan's reason for larger pools (review r72, reasons 1 and 2) loses this support, and the paper may not excuse a missing link at that size with too little data.
- *Both hold:* then no pool of the sizes that this study used for its smallest tests can show that a link of 30% is absent. It does not say that a lead found there is false: a yes stays a yes.

## A column about cost

Failing pairs are not what a team pays for. Under D67's guess for how often a pair fails, 47% of pairs fail at least once with one seed, 71% with three and 82% with six. So one failing pair costs about 4.2, 8.5 and 14.7 drives, twins included. The report prints this product beside each smallest size, rounded to tens. It is arithmetic on a guess and has no word.

## What this study cannot show

- **Made-up pools are a model of the world.** D67 found that two such models with the same totals can disagree widely about the lead rule. The matched deal depends less on list shape, but its power depends on how drives, pairs and links are made here.
- **That the matched deal is safe on real pools.** Here pairs that fail equally often are alike by design, so the test is right by construction. Code audit r56 found small shares too often for lists that follow failing twins, and these pools have no such lists.
- **With one seed the matched deal has nothing to match.** Every failing pair has one failing drive, so it is the plain deal, which D63 found too generous on real pools with more seeds. The table can say that one seed can be read, and not that the reading is as safe.
- **That one method beats another.** The rival has no link here. D67's column F shows that the deal also says yes when both lists have the same link. A yes means "the lead goes with the types" and not "captions are the better method".
- **Anything about other numbers of groups, the top-10 score, types of very different size, or the study's lead rule.**

## Files, cost and order

`results/h21/d69-smallest-usable-test/run.py`, `results.json`, `report.md`, and `tests/test_d69_smallest_usable_test.py`. The test checks that a pool has the planned totals with every number of seeds, that D67's own yeses come out again when D69's code gets D67's random numbers, that the manifest is the only data file opened, and the words at the plan's limits.

**Time (estimate): about 25 minutes on two processes.** One try took 0.007 to 0.18 s in a scratch timing on this laptop. Each shape is saved when it is done, and the program stops after a given number of seconds, so that no step takes much longer than two minutes.

**What was seen before this plan was written.** The scratch timing printed seconds and the number of redraws of a pool, for 35 shapes with three tries each. It printed no share, no yes and no reading. All of D67's numbers were known.

**Order:** this plan, then the program and its test, then the run, then the report.
