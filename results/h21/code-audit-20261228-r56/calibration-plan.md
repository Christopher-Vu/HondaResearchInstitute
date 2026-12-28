# Plan of code audit r56's calibration test of the matched deal

Written on 2026-12-28 and committed alone, before any code of this test exists and before any made-up list of it was scored. Post hoc and descriptive. No
locked word can change, and no deal or method is chosen by it. Known when this was written: every number in D63's report and in H29's two reports, and this audit's own recount (b28bfe2a).
I had also looked at the shapes of the feature files, at how often each pair fails, and at how many pools of H29's shape can be cut from seeds 27 to 31.

## Question

If two lists follow routes, or how often a route fails, but no failure type, how often is the matched share of their lead 0.05 or less? It should be about 5% of the time.

## What D63's own check could not show

The matched deal lets two pairs trade places if they have equally many failing drives with the unseen situation. If a list was made without regard to which pair is which among such pairs, every deal is as
likely as the real units, so the share must be right. D63's made-up lists (C3) and its second reader's give each pair a random speed or a random place, so they are of this kind. They test the code. Only one thing in C3
could go wrong: the failing base twins, which sit in the lists and which the matched deal does not match. This test uses real features, puts the base twins in, and adds lists for which the pairs are not interchangeable.

## Pools

- **H28's three pools and H27's two-seed pool**, with their real units: seeds 27 to 31, 27 to 29, 30 and 31, 27 and 28.
- **Pools of H29's shape.** From seeds 27 to 31, for every list pair anew: 5 of the types other than Wall and 16 of their failing pairs, at random, drawn again until every type has a pair and at least 5 failing drives and exactly one
  of the 16 cannot move in the matched deal. The other failing pairs stay in the lists and in no unit. H29's own split is not used and I do not know it. SimLingo has five seeds and H29 has six.

## Features, all real

- **Pictures:** the driving model's `vision_bridge` activations in the approach window, first 32 principal components. **Motion:** speeds before the failure and over the drive, time standing, length, and the counts of logged infractions.
- Both come from the stored caches of H27 and H27b (`results/savio/f2d-h27/pooled3`, `pooled-s30-31`), for the failing drives of the pool, base twins included.

## Four ways to make two lists that know no type

Each drive's features are split, by regression and by means, into a part that goes with how often its pair fails (its number of failing drives with the situation and of failing base twins), a part of the pair, a part of
the pair's two roles, and the rest.

| | What a drive gets | What the lists follow |
|---|---|---|
| **L1** | A new pair part and a new role part: random mixes of all pairs' real ones, so they keep the real spread and correlations. The rest comes from a random drive. | routes |
| **L2** | L1 plus the real part for how often the pair fails | routes, and how often they fail |
| **L3** | L2 with that part three times as large in the pictures only | the same, one list strongly |
| **L4** | The real features of the pair's base twins (a random choice of its seeds, a random site, layer and window of the activations and a random half of their dimensions), plus the rest from a random drive | the road. A base twin never holds the inserted object |

Then the lists are built with my own code. **The caption-like row:** six k-means runs on the pictures, with 8, 9, 10, 8, 9 and 10 groups, largest first. **The rival-like row:** one Ward tree on the motion features, cut at 2, 3, 5, 6, 7 and so on,
largest first within a cut, first ten distinct groups. No setting is tuned. How often two failures of one pair share a group is printed beside the real lists' number.

In L1 to L3 pairs with the same two counts are interchangeable. So the matched deal can fail there only through the base twins. In L4 the features and the units are both real, so it can fail through anything that the roads of one type share.

## What is counted

- **Primary: the rate of matched shares of 0.05 or less, for the lead of the caption-like row over the rival-like one, on the locked score.** For each of L1 to L4: the four stored pools together, and the pools of H29's shape.
- L1 to L3: 2,000 list pairs on each stored pool and 4,000 of H29's shape. L4: 1,000 and 2,000. Each list pair gets 1,999 deals of its own of every kind.
- Beside it: each pool, each row alone, top-10, the main deal, the matched deal with the failing base twins matched too (stored pools only), the rate of shares of 0.01 and of 0.001 or less, and how often a made-up lead reaches H29's +0.0927.
- **D63's own C3 on seeds 27 to 31, top-10.** Its matched rate was 0.073, called `too many`. Again with 4,000 new list pairs from its own code, then with the failing base twins taken out of the lists.

## How it will be read

- D63's words: `about right` from 0.04 to 0.06, `too many` above, `too few` below, with an exact 95% interval.
- **L1 to L3:** if a primary rate is `too many`, the report says that the matched deal is not calibrated for such lists, and the H29 sentences need that limit. If none is, the report says that no fault was found, and that these lists are nearly fair by construction.
- **The main deal under L3 on seeds 27 to 31** should read `too many`, as in D63's C2. If it does not, this test cannot see the fault that D63 found, and its other readings are weak.
- **L4 is not a calibration.** If its rate is `too many`, a small matched share does not show that a list follows the failure or its object: following the road is enough to get one now and then. If it is not, no sign of that on these pools.
- A rate says nothing about H29's own drives, whose features I may not open.

## Guesses

L1 `about right` in both (90%). L2 and L3 matched `about right` or `too few` in all four (75%). Main deal under L3 on seeds 27 to 31 `too many` (85%). L4 `too many` on the stored pools (75%) and on H29's shape (60%). C3's 0.073 falls to 0.06 or less (65%).

## Added after the results above were known: two follow-ups

Written after `calibration.txt` was read and committed, and committed before the code below ran. They explain two results and change neither. L3 read `too many` on H29's shape (0.072), and the main deal
under L3 did **not** read `too many` on seeds 27 to 31 (0.035), so the test did not see the fault that D63 found in C2.

- **F1. Is L3's 0.072 due to the failing base twins?** By design nothing else is left. The same 4,000 list pairs and pools (same random numbers), with the base twins taken out of the groups, and with the deal that matches them too.
  If either rate is `about right` or `too few`, yes. Guess: yes (85%).
- **F2. Is D63's C2 a fair picture of "no link"?** C2 uses matched deals as the truth. But a matched deal leaves more pairs in their real unit than a main deal does (13.4 against 7.0 of 40 on seeds 27 to 31), and the real lists follow the types. So some of
  C2's excess may be link that is left, and not the number of drives. For each lead of the locked score on the five pools: 200,000 matched deals and 200,000 main deals, the C2 rate, and the same rate with the matched deals weighted so that the
  number of failing drives still in their real unit is spread as in main deals. If the weighted rate is at most half as far above 0.05 as the plain one on seeds 27 to 31, link that is left explains most of the excess. Guess: yes for m23 over B3-behaviour (60%).
