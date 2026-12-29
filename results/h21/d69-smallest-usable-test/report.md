# D69: the smallest test that the matched deal can use, on made-up pools (report)

**Made-up data only.** Every failure and every group here was made by a program. No number below is a measurement on a real pool. The plan is `docs/research/experiments/d69-smallest-usable-test/protocol.md` (3f515ac9), committed before the program and the run. The only data file opened is the test pools' route manifest, so this is no
look at H28's pool, and H29's drives stay closed.

**One run,** 2026-12-28, 20:39 to 21:07 PST, two processes, 27 minutes. No shape was run twice.

## Answer

| Question | Word fixed in the plan | In numbers |
|---|---|---|
| 1. Can a pool of UniAD's size be read? (2 types, 10 failing pairs, six seeds) | `cannot be read`, so the prediction holds | No reading in 701 of 800 tries (88%). A 30% link is found in 23 of 800 |
| 2. Does a pool of H29's shape find a 30% link in at least 80% of tries? (5 types, 16 pairs, six seeds) | `too few`, so the prediction holds | Found in 424 of 800 tries, 53% [49.5%, 56.5%] |
| False alarms with a link of 0% | `as chance allows` | 3,354 of 68,316 readable tries, 4.9% [4.7%, 5.1%], where 5% are due. No shape is out of line. The highest is 6.8% |

**In one sentence:** with six seeds the matched deal needs 32 to 40 failing pairs to find a 30% link in 80% of tries and 40 to 80 pairs for a 20% link, and a pool with only 2 types and fewer than 20 failing pairs cannot be read by the plan's rule.

The first prediction was nearly known from D67 and is a repeat. Only the second was open.

## Words

- A **pair** is one Fail2Drive route with an unseen object and the same route without it. It **fails** if at least one of its drives with the object fails. A **seed** is one repeat of all drives with new traffic. A **failure type** counts if it has at least 5 failing drives.
- A **lead** is the score of the captions' groups minus the score of a rival's groups. A **link** of 30% means that 30% of the failing drives with the object have a description that names their failure type. The rival never has a link here.
- The **matched deal** hands the failing pairs out to the types again at random, 199 times, and only pairs with equally many failing drives trade places. It says **yes** if the real lead is among the top 5%.
- It gives **no reading** if more than a third of the pairs have nobody to trade with, or if there are too few different deals.

## The table for an appendix

**Caption.** *Smallest number of failing pairs with which the matched deal finds a link in at least 80% of tries, on made-up pools (800 pools a cell, 199 deals a pool; the 95% interval must lie above 80%). The sizes tried are 10, 16, 20, 32, 40, 80 and 160 pairs, in all and not for each type. In brackets: the next smaller size, and how often it finds the link. The true limit
lies between the two. In all these pools 30% of the drives fail. "Can be read from" is the smallest size with a reading in at least 80% of tries. A star marks a size whose interval includes 80%. "Smallest run" means that smaller pools were not run, because each type needs 5 failing drives (one seed) or 2 failing pairs, or for time (10 types, 20 pairs). A try without a reading counts as not found. The last column turns the smallest sizes
into drives, twins included, under a guessed failure rate.*

| Seeds | Types | Can be read from | 50% link | 30% link | 20% link | Drives for 50%, 30%, 20% |
|---:|---:|---:|---|---|---|---|
| 1 | 2 | 10 | 20 (16: 82%*) | 40 (32: 72%) | 80 (40: 52%) | 80, 170, 340 |
| 1 | 3 | 16 | 20 (16: 82%*) | 40 (32: 73%) | 80 (40: 49%) | 80, 170, 340 |
| 1 | 5 | 32 | 32 (smallest run) | 80 (40: 75%) | 160 (80: 78%*) | 140, 340, 680 |
| 1 | 7 | 40 | 40 (smallest run) | 80 (40: 70%) | 160 (80: 66%) | 170, 340, 680 |
| 1 | 10 | 80 | 80 (smallest run) | 80 (smallest run) | 160 (80: 53%) | 340, 340, 680 |
| 3 | 2 | 16 | 16 (10: 45% not read) | 32 (20: 70%) | 80 (40: 74%) | 140, 270, 680 |
| 3 | 3 | 10 | 16 (10: 66%) | 32 (20: 70%) | 80 (40: 73%) | 140, 270, 680 |
| 3 | 5 | 10 | 16 (10: 76%) | 40 (32: 83%*) | 80 (40: 62%) | 140, 340, 680 |
| 3 | 7 | 16 | 16 (smallest run) | 40 (32: 78%*) | 80 (40: 50%) | 140, 340, 680 |
| 3 | 10 | 32 | 32 (smallest run) | 80 (40: 78%*) | 80 (40: 40%) | 270, 680, 680 |
| 6 | 2 | 20 | 32 (20: 81%*) | 32 (20: 67%) | 40 (32: 67%) | 470, 470, 590 |
| 6 | 3 | 16 | 16 (10: 26% not read) | 32 (20: 76%) | 40 (32: 70%) | 240, 470, 590 |
| 6 | 5 | 16 | 16 (10: 44% not read) | 32 (20: 73%) | 80 (40: 78%*) | 240, 470, 1,180 |
| 6 | 7 | 16 | 16 (smallest run) | 32 (20: 62%) | 80 (40: 64%) | 240, 470, 1,180 |
| 6 | 10 | 32 | 32 (smallest run) | 40 (32: 78%*) | 80 (40: 50%) | 470, 590, 1,180 |

**With one seed the matched deal has nothing to match,** because every failing pair has exactly one failing drive. It is then the plain deal. D63 found the plain deal too generous on real pools with more seeds. So the first five rows say that one seed can be read, and not that the reading is as safe.

## The pools that this study has

| Made-up pool with the published size of | Types, pairs, failing drives | No reading | 20% link | 30% link | 50% link |
|---|---|---:|---:|---:|---:|
| UniAD's test pool | 2, at most 10, 837 | 88% | 2% | 3% | 7% |
| H29 | 5, 16, 340 | 1% | 21% | 53% | 93% |
| SimLingo's test pool | 7, 32, 357 | 0% | 48% | 92% | 100% |

- **UniAD.** In 475 tries more than a third of the pairs had no partner, and in 226 there were too few different deals. A pool with fewer than 10 failing pairs would have even fewer deals.
- **H29's shape finds a strong link, and misses a 30% link about every second time.** A yes on such a pool stays a yes. A missing yes there would show little. This says nothing about how strong the real link on H29 is.
- **SimLingo's size** is large enough for a 30% link and not for a 20% link. The grid holds the same shape once more by accident of the plan, and it gives 91% and 53%.

## What a team can take from it

1. **Few types are the hard case for a reading.** With 2 types and six seeds the deal gives no reading in 87% of tries at 10 pairs, 28% at 16 and 18% at 20. With 7 types and 16 pairs it always gives one.
2. **More seeds find weak links with fewer pairs, but they make small pools harder to read.** With six seeds a pair can fail 1 to 6 times, so fewer pairs have a partner with the same count. With 2 types and 10 pairs, no reading comes in 0% of tries with one seed, 29% with three and 87% with six.
3. **From 32 pairs on, the number of pairs matters more than the number of types.** With six seeds and 32 pairs a 30% link is found in 78% to 98% of tries for 2 to 10 types.
4. **New roads are cheaper than new seeds in this model.** For a 30% link one seed needs 170 to 340 drives and six seeds need 470 to 590. This is arithmetic on D67's guessed failure rate, it carries the warning about one seed above, and it needs about twice as many roads as failing pairs. It counts only the drives of the types that end up counting, and a team also pays for the others.

**Fail2Drive itself is small for this (added after the result, arithmetic on the manifest).** Without Wall it has three types with 10 pairs and thirteen with 5. So 2 types have at most 20 pairs, 3 types 30, 5 types 40, 7 types 50 and 10 types 65. With 2 types, 20 failing pairs find a 30% link in 67% of tries, and there are no more pairs. With 3 types, 20 pairs give 76%, and more exist only in
the three large types. For a 20% link, 5 types with all 40 pairs failing give 78%. The larger sizes in the table come from D67's way of adding made-up roads, so a team would have to build those roads.

## False alarms

Both checks of the plan pass. In no shape with 100 readable tries does the 99.9% interval lie above 5%, and over all shapes together the interval is [4.7%, 5.1%]. The test is right by construction in these pools, so this checks the program and does not show that the deal is safe on real pools. Very small pools with a reading are careful: 14 of 621 (2.3%) at 5 types, 10 pairs and six seeds.

## Checks

- **Against D67.** Six shapes are D67's own. All 12 comparisons of 0% and 30% agree (smallest p 0.08). Examples at 30%, D69 then D67: 67% and 67% (2 types, 20 pairs), 99% and 99% (2 types, 40), 98% and 98% (7 types, 40). The test also feeds D67's random numbers to this program and gets D67's yeses again, one by one.
- **A second count.** After the run I wrote a second program from the plan's text, with its own pools, lists, score, deals and random numbers, and nothing imported from the study. It counted all 88 different shapes with 400 tries each (H29's shape, UniAD's and two others with 800 before that). Of 445 comparisons, with one shape standing twice, 15 differ at p below 0.05 and 3 below 0.01, where chance gives
  about 22 and 4. The three lie at 5 types, 16 and 20 pairs. With 1,600 tries for the two that concern a 30% link, the second count gives 48% beside 52% and 70% beside 73%. No cell with the word `enough` falls below 80% in the second count, no cell with `too few` rises to it, and no shape changes between read and `cannot be read`. In cells between 10% and 97% its powers are 0.4 points lower on average, and 1.2 points at 5 types. H29's shape gives 421 of 800 beside 424, and its false alarms are 4.7%. It has the same
  writer as the first program, who knew the result, so it is no blind recount. The work session broke off in the middle of it, and it was finished later. That changes nothing, because every try has its own random numbers. It was temporary and is deleted.
- **More failures.** With UniAD's level of failures (70% of drives in place of 30%) one word of six changes: at 2 types, 40 pairs and a 20% link, 82% is `at the line` and 85% was `enough` (p = 0.12, so chance can do this). By the plan's rule the table therefore holds for SimLingo's level of failures only.
- **My guesses in the plan.** "32 pairs for a 30% link with six seeds" was right for 2 to 7 types and wrong for 10. "80 pairs for a 20% link" was right for 5 types or more, and 40 were enough for 2 and 3. "One seed needs twice the pairs of six" was mixed: 40 beside 32 for 2 and 3 types, and 80 beside 32 or 40 for more.
- `tests/test_d69_smallest_usable_test.py`: 16 tests in 6 seconds.

## Limits

- **Made-up pools are a model of the world.** The link is put in by hand, every failure type is equally easy to name, and the failure rates are D67's guesses. The second count shares all of these choices.
- **A yes does not say that captions are the better method.** The rival has no link here. In D67's column F both lists had the same 30% link, and the matched deal still said yes in 563 of 600 tries (7 types, 40 pairs). A yes means "the lead goes with the types".
- **Lists that follow failing routes without the object are missing.** Code audit r56 found small shares too often there, and these pools cannot show it.
- **The grid is coarse.** Between 40 and 80 pairs nothing was run, and many 20% links cross the line there. Two, four and five seeds were not run, so H28's pool of five seeds has no cell of its own.
- **The study's own lead rule was not run.** D67 reports it.

## For the paper (a proposal, nothing was edited)

The table above fits Appendix E beside D67's. One clause could stand where the blind test is called small: "on made-up pools of its size the matched deal gives no reading in 88% of tries". It must keep the words "on made-up pools".

## Commands

```bash
export OMP_NUM_THREADS=1 PYTHONPATH=src; D=results/h21/d69-smallest-usable-test
python $D/run.py 80      # runs shapes that are missing and stops after 80 seconds; repeat until all 89 are done
python $D/run.py read    # the tables and the words
python -m pytest -q tests/test_d69_smallest_usable_test.py
```

The longest part took 109 seconds. After the run only the printing was changed: the first table now shows the next smaller size's power and the drives without a decimal. No count and no word changed.

## Every shape

False alarms are counted among the readable tries, with exact 95% intervals in percent. The other columns count all 800 tries. "Cannot trade" means that more than a third of the pairs have no partner.

| Shape | Failing drives | No reading: cannot trade, too few deals | False alarms, of the readable | 20% link | 30% link | 50% link |
|---|---:|---:|---|---|---|---|
| UniAD's size | 837 | 475, 226 | 2/99 [0.2, 7.1] | 2% cannot be read | 3% cannot be read | 7% cannot be read |
| H29's shape | 340 | 5, 0 | 36/795 [3.2, 6.2] | 21% too few | 53% too few | 93% enough |
| SimLingo's test pool | 357 | 0, 0 | 45/800 [4.1, 7.5] | 48% too few | 92% enough | 100% enough |
| many failures, 2 types | 3,348 | 5, 0 | 28/795 [2.4, 5.1] | 82% at the line | 98% enough | 99% enough |
| many failures, 7 types | 837 | 0, 0 | 35/800 [3.1, 6.0] | 64% too few | 95% enough | 100% enough |
| 1 seed, 2 types, 10 pairs | 119 | 0, 0 | 32/800 [2.8, 5.6] | 11% too few | 22% too few | 51% too few |
| 1 seed, 2 types, 16 pairs | 178 | 0, 0 | 42/800 [3.8, 7.0] | 20% too few | 39% too few | 82% at the line |
| 1 seed, 2 types, 20 pairs | 238 | 0, 0 | 38/800 [3.4, 6.5] | 25% too few | 50% too few | 90% enough |
| 1 seed, 2 types, 32 pairs | 357 | 0, 0 | 42/800 [3.8, 7.0] | 42% too few | 72% too few | 97% enough |
| 1 seed, 2 types, 40 pairs | 416 | 0, 0 | 39/800 [3.5, 6.6] | 52% too few | 86% enough | 98% enough |
| 1 seed, 2 types, 80 pairs | 833 | 0, 0 | 39/800 [3.5, 6.6] | 86% enough | 100% enough | 100% enough |
| 1 seed, 2 types, 160 pairs | 1,606 | 0, 0 | 35/800 [3.1, 6.0] | 100% enough | 100% enough | 100% enough |
| 1 seed, 3 types, 16 pairs | 119 | 0, 0 | 42/800 [3.8, 7.0] | 17% too few | 40% too few | 82% at the line |
| 1 seed, 3 types, 20 pairs | 178 | 0, 0 | 49/800 [4.6, 8.0] | 24% too few | 50% too few | 88% enough |
| 1 seed, 3 types, 32 pairs | 238 | 0, 0 | 42/800 [3.8, 7.0] | 41% too few | 73% too few | 97% enough |
| 1 seed, 3 types, 40 pairs | 298 | 0, 0 | 37/800 [3.3, 6.3] | 49% too few | 84% enough | 99% enough |
| 1 seed, 3 types, 80 pairs | 536 | 0, 0 | 27/800 [2.2, 4.9] | 89% enough | 99% enough | 100% enough |
| 1 seed, 3 types, 160 pairs | 1,071 | 0, 0 | 34/800 [3.0, 5.9] | 100% enough | 100% enough | 100% enough |
| 1 seed, 5 types, 32 pairs | 178 | 0, 0 | 40/800 [3.6, 6.7] | 36% too few | 62% too few | 96% enough |
| 1 seed, 5 types, 40 pairs | 178 | 0, 0 | 38/800 [3.4, 6.5] | 42% too few | 75% too few | 98% enough |
| 1 seed, 5 types, 80 pairs | 357 | 0, 0 | 38/800 [3.4, 6.5] | 78% at the line | 98% enough | 100% enough |
| 1 seed, 5 types, 160 pairs | 654 | 0, 0 | 34/800 [3.0, 5.9] | 99% enough | 100% enough | 100% enough |
| 1 seed, 7 types, 40 pairs | 119 | 0, 0 | 46/800 [4.2, 7.6] | 38% too few | 70% too few | 99% enough |
| 1 seed, 7 types, 80 pairs | 238 | 0, 0 | 47/800 [4.3, 7.7] | 66% too few | 95% enough | 100% enough |
| 1 seed, 7 types, 160 pairs | 476 | 0, 0 | 38/800 [3.4, 6.5] | 99% enough | 100% enough | 100% enough |
| 1 seed, 10 types, 80 pairs | 178 | 0, 0 | 32/800 [2.8, 5.6] | 53% too few | 90% enough | 100% enough |
| 1 seed, 10 types, 160 pairs | 357 | 0, 0 | 46/800 [4.2, 7.6] | 95% enough | 100% enough | 100% enough |
| 3 seeds, 2 types, 10 pairs | 178 | 111, 121 | 21/568 [2.3, 5.6] | 9% cannot be read | 20% cannot be read | 45% cannot be read |
| 3 seeds, 2 types, 16 pairs | 357 | 20, 0 | 34/780 [3.0, 6.0] | 27% too few | 56% too few | 89% enough |
| 3 seeds, 2 types, 20 pairs | 357 | 7, 0 | 44/793 [4.1, 7.4] | 39% too few | 70% too few | 98% enough |
| 3 seeds, 2 types, 32 pairs | 536 | 2, 0 | 54/798 [5.1, 8.7] | 63% too few | 90% enough | 100% enough |
| 3 seeds, 2 types, 40 pairs | 714 | 1, 0 | 43/799 [3.9, 7.2] | 74% too few | 97% enough | 100% enough |
| 3 seeds, 2 types, 80 pairs | 1,250 | 0, 0 | 49/800 [4.6, 8.0] | 96% enough | 100% enough | 100% enough |
| 3 seeds, 2 types, 160 pairs | 2,499 | 0, 0 | 45/800 [4.1, 7.5] | 100% enough | 100% enough | 100% enough |
| 3 seeds, 3 types, 10 pairs | 178 | 18, 19 | 27/763 [2.3, 5.1] | 13% too few | 28% too few | 66% too few |
| 3 seeds, 3 types, 16 pairs | 178 | 3, 0 | 51/797 [4.8, 8.3] | 26% too few | 55% too few | 89% enough |
| 3 seeds, 3 types, 20 pairs | 357 | 1, 0 | 38/799 [3.4, 6.5] | 37% too few | 70% too few | 96% enough |
| 3 seeds, 3 types, 32 pairs | 357 | 0, 0 | 47/800 [4.3, 7.7] | 57% too few | 92% enough | 100% enough |
| 3 seeds, 3 types, 40 pairs | 536 | 0, 0 | 31/800 [2.6, 5.5] | 73% too few | 98% enough | 100% enough |
| 3 seeds, 3 types, 80 pairs | 892 | 0, 0 | 35/800 [3.1, 6.0] | 98% enough | 100% enough | 100% enough |
| 3 seeds, 3 types, 160 pairs | 1,606 | 0, 0 | 38/800 [3.4, 6.5] | 100% enough | 100% enough | 100% enough |
| 3 seeds, 5 types, 10 pairs | 178 | 0, 0 | 40/800 [3.6, 6.7] | 18% too few | 32% too few | 76% too few |
| 3 seeds, 5 types, 16 pairs | 178 | 3, 0 | 40/797 [3.6, 6.8] | 21% too few | 52% too few | 88% enough |
| 3 seeds, 5 types, 20 pairs | 178 | 0, 0 | 42/800 [3.8, 7.0] | 28% too few | 56% too few | 96% enough |
| 3 seeds, 5 types, 32 pairs | 357 | 0, 0 | 47/800 [4.3, 7.7] | 50% too few | 83% at the line | 99% enough |
| 3 seeds, 5 types, 40 pairs | 357 | 0, 0 | 41/800 [3.7, 6.9] | 62% too few | 94% enough | 100% enough |
| 3 seeds, 5 types, 80 pairs | 536 | 0, 0 | 33/800 [2.9, 5.7] | 96% enough | 100% enough | 100% enough |
| 3 seeds, 5 types, 160 pairs | 1,071 | 0, 0 | 42/800 [3.8, 7.0] | 100% enough | 100% enough | 100% enough |
| 3 seeds, 7 types, 16 pairs | 178 | 0, 0 | 38/800 [3.4, 6.5] | 21% too few | 43% too few | 90% enough |
| 3 seeds, 7 types, 20 pairs | 178 | 0, 0 | 42/800 [3.8, 7.0] | 23% too few | 52% too few | 93% enough |
| 3 seeds, 7 types, 32 pairs | 178 | 0, 0 | 41/800 [3.7, 6.9] | 38% too few | 78% at the line | 99% enough |
| 3 seeds, 7 types, 40 pairs | 178 | 0, 0 | 49/800 [4.6, 8.0] | 50% too few | 91% enough | 100% enough |
| 3 seeds, 7 types, 80 pairs | 357 | 0, 0 | 43/800 [3.9, 7.2] | 94% enough | 100% enough | 100% enough |
| 3 seeds, 7 types, 160 pairs | 714 | 0, 0 | 38/800 [3.4, 6.5] | 100% enough | 100% enough | 100% enough |
| 3 seeds, 10 types, 32 pairs | 178 | 0, 0 | 33/800 [2.9, 5.7] | 29% too few | 62% too few | 98% enough |
| 3 seeds, 10 types, 40 pairs | 178 | 0, 0 | 41/800 [3.7, 6.9] | 40% too few | 78% at the line | 100% enough |
| 3 seeds, 10 types, 80 pairs | 357 | 0, 0 | 36/800 [3.2, 6.2] | 83% enough | 99% enough | 100% enough |
| 3 seeds, 10 types, 160 pairs | 536 | 0, 0 | 32/800 [2.8, 5.6] | 100% enough | 100% enough | 100% enough |
| 6 seeds, 2 types, 10 pairs | 357 | 486, 209 | 3/105 [0.6, 8.1] | 2% cannot be read | 4% cannot be read | 8% cannot be read |
| 6 seeds, 2 types, 16 pairs | 714 | 226, 0 | 30/574 [3.6, 7.4] | 24% cannot be read | 46% cannot be read | 67% cannot be read |
| 6 seeds, 2 types, 20 pairs | 714 | 143, 0 | 26/657 [2.6, 5.7] | 38% too few | 67% too few | 81% at the line |
| 6 seeds, 2 types, 32 pairs | 1,071 | 20, 0 | 46/780 [4.3, 7.8] | 67% too few | 93% enough | 97% enough |
| 6 seeds, 2 types, 40 pairs | 1,428 | 3, 0 | 43/797 [3.9, 7.2] | 85% enough | 99% enough | 100% enough |
| 6 seeds, 2 types, 80 pairs | 2,499 | 0, 0 | 45/800 [4.1, 7.5] | 99% enough | 100% enough | 100% enough |
| 6 seeds, 2 types, 160 pairs | 4,998 | 0, 0 | 40/800 [3.6, 6.7] | 100% enough | 100% enough | 100% enough |
| 6 seeds, 3 types, 10 pairs | 357 | 308, 170 | 11/322 [1.7, 6.0] | 4% cannot be read | 11% cannot be read | 26% cannot be read |
| 6 seeds, 3 types, 16 pairs | 357 | 82, 0 | 36/718 [3.5, 6.9] | 25% too few | 59% too few | 86% enough |
| 6 seeds, 3 types, 20 pairs | 714 | 33, 0 | 31/767 [2.8, 5.7] | 41% too few | 76% too few | 95% enough |
| 6 seeds, 3 types, 32 pairs | 714 | 0, 0 | 40/800 [3.6, 6.7] | 70% too few | 98% enough | 100% enough |
| 6 seeds, 3 types, 40 pairs | 1,071 | 0, 0 | 45/800 [4.1, 7.5] | 83% enough | 99% enough | 100% enough |
| 6 seeds, 3 types, 80 pairs | 1,785 | 0, 0 | 35/800 [3.1, 6.0] | 100% enough | 100% enough | 100% enough |
| 6 seeds, 3 types, 160 pairs | 3,213 | 0, 0 | 49/800 [4.6, 8.0] | 100% enough | 100% enough | 100% enough |
| 6 seeds, 5 types, 10 pairs | 357 | 105, 74 | 14/621 [1.2, 3.8] | 8% cannot be read | 16% cannot be read | 44% cannot be read |
| 6 seeds, 5 types, 16 pairs | 357 | 7, 0 | 42/793 [3.8, 7.1] | 22% too few | 50% too few | 94% enough |
| 6 seeds, 5 types, 20 pairs | 357 | 1, 0 | 29/799 [2.4, 5.2] | 32% too few | 73% too few | 98% enough |
| 6 seeds, 5 types, 32 pairs | 714 | 0, 0 | 32/800 [2.8, 5.6] | 62% too few | 96% enough | 100% enough |
| 6 seeds, 5 types, 40 pairs | 714 | 0, 0 | 43/800 [3.9, 7.2] | 78% at the line | 99% enough | 100% enough |
| 6 seeds, 5 types, 80 pairs | 1,071 | 0, 0 | 34/800 [3.0, 5.9] | 99% enough | 100% enough | 100% enough |
| 6 seeds, 5 types, 160 pairs | 2,142 | 0, 0 | 35/800 [3.1, 6.0] | 100% enough | 100% enough | 100% enough |
| 6 seeds, 7 types, 16 pairs | 357 | 0, 0 | 30/800 [2.5, 5.3] | 22% too few | 43% too few | 90% enough |
| 6 seeds, 7 types, 20 pairs | 357 | 0, 0 | 43/800 [3.9, 7.2] | 27% too few | 62% too few | 95% enough |
| 6 seeds, 7 types, 32 pairs | 357 | 0, 0 | 43/800 [3.9, 7.2] | 53% too few | 91% enough | 100% enough |
| 6 seeds, 7 types, 40 pairs | 357 | 0, 0 | 45/800 [4.1, 7.5] | 64% too few | 98% enough | 100% enough |
| 6 seeds, 7 types, 80 pairs | 714 | 0, 0 | 38/800 [3.4, 6.5] | 98% enough | 100% enough | 100% enough |
| 6 seeds, 7 types, 160 pairs | 1,428 | 0, 0 | 30/800 [2.5, 5.3] | 100% enough | 100% enough | 100% enough |
| 6 seeds, 10 types, 32 pairs | 357 | 0, 0 | 45/800 [4.1, 7.5] | 37% too few | 78% at the line | 100% enough |
| 6 seeds, 10 types, 40 pairs | 357 | 0, 0 | 39/800 [3.5, 6.6] | 50% too few | 92% enough | 100% enough |
| 6 seeds, 10 types, 80 pairs | 714 | 0, 0 | 40/800 [3.6, 6.7] | 95% enough | 100% enough | 100% enough |
| 6 seeds, 10 types, 160 pairs | 1,071 | 0, 0 | 54/800 [5.1, 8.7] | 100% enough | 100% enough | 100% enough |
