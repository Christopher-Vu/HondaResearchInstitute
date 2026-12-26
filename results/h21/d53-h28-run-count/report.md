# D53: is H28's caption lead carried by one grouping run? (report)

**Post hoc, descriptive.** Protocol `docs/research/experiments/d53-h28-run-count/protocol.md` (4e1aa9bb, 2026-12-25 21:35 PT)
was committed alone, before `run.py` and its test (001d3851, 21:36 PT) and before any D53 number existed. Run 2026-12-25 PT:
under a second on the laptop. Every number below is **measured** and stored in `results.json`. **H28 stays `not_shown`**
(+0.0208 [-0.0270, 0.0618]). Nothing was refit, chosen or added, and `VARIANTS.md` is unchanged. Nothing read `gaps/sealed/` or
any UniAD file.

## Answer

1. **No run carries the lead.** Each of the six grouping runs leads B3-behaviour on its own, by +0.0116 to +0.0289, and every one
   of those six intervals includes 0. Leaving out any one run moves the locked +0.0208 to +0.0203 or +0.0213, never by more than
   0.0005. In the protocol's fixed words the lead is *not carried by one run*.
2. **The run-to-run spread is small against the interval.** The six run points span 0.0173 (SD 0.0059), against a six-run interval
   width of 0.0888, so q = 0.19, *small against the interval*. The run SD is 0.26 of the bootstrap SD of the locked contrast. All
   63 run subsets give an interval for caption minus B3-behaviour that includes 0.
3. **More runs steady the point but do not narrow the interval.** The range of points shrinks from 0.0173 (one run) to 0.0137,
   0.0101, 0.0055, 0.0009 and 0 (six runs). The mean width moves only from 0.0930 to 0.0888 (by 4.5%), because the bootstrap
   resamples pairs, not runs.
4. **The other two contrasts read the same at every run count.** Caption minus B3-infraction stays at -0.0094 to +0.0079 per run
   and minus m23 at -0.0575 to -0.0402. All 63 intervals of each include 0. The spread is the same 0.0173 for all three contrasts,
   because each rival has one run, so only the caption row varies.
5. **On top-10 (secondary) the runs split into two groups.** Runs 0 to 3 lead B3-behaviour by +0.104 to +0.119, and each of these
   intervals is above 0. Runs 4 and 5 lead by +0.039 and +0.031, and both intervals include 0. Runs 4 and 5 are the two runs that
   put people and animals into one group, at place 4. Their best top-10 match is 0.298 on Animals, against 0.636 in runs 0 to 3,
   and 0.302 on PedestriansOnRoad, against 0.414 to 0.448. The spread is 0.0875, q = 0.62, *a sizeable part of the interval*, and
   the run SD about equals the bootstrap SD (ratio 1.02). The six-run top-10 lead (+0.106 [0.033, 0.174]) is still *not carried by one run*,
   since leaving one out gives +0.104 or +0.108. But 7 of the 63 subsets include 0: run 4 alone, run 5 alone, runs 4 + 5, and
   runs 4 + 5 with any one other run. At the point, the median of each of these is run 4, run 5 or, for runs 4 + 5, their mean.

The protocol's guesses: *not carried by one run* (85%) held, and so did "every single-run interval includes 0" (70%). The spread
guess *a sizeable part of the interval* (55%) did not hold: the primary reads *small* (guessed at 35%).

## Gate: passed (measured)

The four comparisons with H28's committed files agree to within 5.6e-17 (12 values, tolerance 1e-4), and the scorer check agrees
exactly:

- The six-run subset gives caption minus B3-behaviour +0.020800 [-0.027037, 0.061781], equal to `results/h28/read-s27-31.json`.
  Caption minus B3-infraction and minus m23 also match it, each delta and both ends.
- The six-run top-10 caption minus B3-behaviour equals `results/h28/order-free-s27-31.json`.
- D48's `row_score` on all six runs equals `score_views.model_row_scores`' own score in all 2,001 draws, on both metrics, with a
  largest difference of 0.

`tests/test_d53_h28_run_count.py` reruns the gate. It also recomputes run 5 by hand on plain Python sets: its caption point and
the three contrasts' points, on both metrics. Run 5 has 9 groups, so the test covers the scorer's padding to 10. A third test checks the
median rule at the point. A two-run subset gives the mean of its two runs, the six-run subset gives the mean of the third and
fourth runs in sorted order, and every leave-one-out subset gives the third or the fourth. All 3 tests pass.

## How it was measured

- **Pool.** P5 is loaded as H28's `read.py` loads it, through D52's `load_pool` (D46's `load`). It has 963 routes, 315 of them
  failing, and 7 units: Animals, BadParking, CustomObstacles, FullyBlocked, PedestrianCrowd, PedestriansOnRoad and
  RightConstruction.
- **Runs and subsets.** The runs are the six round-1 grouping runs in `results/h28/axes-s27-31.json`, numbered by their `run`
  field (0 to 5). Every non-empty subset is scored, 63 in all. A subset's caption score is, in every draw, the median over its
  runs of each run's mean over units. This is `score_views.py` line 206, so an even-sized subset takes the mean of its two middle
  runs. The groups are used as stored.
- **Rows.** B3-behaviour scores 0.1467, B3-infraction 0.1677 and m23 0.2158 (rank-averaged). Each uses its P5 groups, with one
  run.
- **Interval.** One `build_pool` on P5 with 2,000 pair draws and seed 0, pairs with `-sNN` stripped, and 95% percentile ends.
  These are H28's own draws. All subsets and rows share them.

## Each run (primary metric: rank-averaged)

"Place" ranks the six runs by their own lead over B3-behaviour. Runs 5 and 2 are the two middle runs, as D47 found by run mean.

| Run | Groups | Place | Caption | minus B3-behaviour | minus B3-infraction | minus m23 | Width (B3-b.) |
|---:|---:|---:|---:|---|---|---|---:|
| 0 | 10 | 5 | 0.1595 | +0.0128 [-0.0354, +0.0605] | -0.0082 [-0.0459, +0.0343] | -0.0563 [-0.1170, +0.0170] | 0.0959 |
| 1 | 10 | 6 | 0.1583 | +0.0116 [-0.0369, +0.0590] | -0.0094 [-0.0487, +0.0339] | -0.0575 [-0.1174, +0.0145] | 0.0959 |
| 2 | 10 | 4 | 0.1670 | +0.0203 [-0.0280, +0.0668] | -0.0006 [-0.0393, +0.0431] | -0.0487 [-0.1064, +0.0233] | 0.0948 |
| 3 | 10 | 2 | 0.1696 | +0.0229 [-0.0265, +0.0692] | +0.0019 [-0.0401, +0.0476] | -0.0462 [-0.1050, +0.0265] | 0.0957 |
| 4 | 10 | 1 | 0.1756 | +0.0289 [-0.0186, +0.0699] | +0.0079 [-0.0253, +0.0401] | -0.0402 [-0.1012, +0.0322] | 0.0886 |
| 5 | 9 | 3 | 0.1680 | +0.0213 [-0.0260, +0.0613] | +0.0003 [-0.0309, +0.0319] | -0.0478 [-0.1069, +0.0246] | 0.0873 |
| all six (median) | | | 0.1675 | +0.0208 [-0.0270, +0.0618] | -0.0002 [-0.0384, +0.0361] | -0.0483 [-0.1084, +0.0215] | 0.0888 |

The table below gives each run's score on each unit. It is not one of the protocol's outputs. It was added to explain the split,
and no reading uses it. Runs 4 and 5 score higher than runs 0 to 3 on Animals, and higher than runs 0, 2 and 3 on
PedestriansOnRoad, because their merged group comes early. Run 1 scores higher still on PedestriansOnRoad (0.231), because its
people group sits at place 6. Runs 4 and 5 score lower on FullyBlocked:

| Run | Animals | BadParking | CustomObstacles | FullyBlocked | PedestrianCrowd | PedestriansOnRoad | RightConstruction |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 0.169 | 0.117 | 0.338 | 0.180 | 0.070 | 0.188 | 0.054 |
| 1 | 0.113 | 0.118 | 0.347 | 0.167 | 0.078 | 0.231 | 0.055 |
| 2 | 0.175 | 0.120 | 0.371 | 0.190 | 0.070 | 0.189 | 0.054 |
| 3 | 0.175 | 0.121 | 0.372 | 0.210 | 0.073 | 0.175 | 0.060 |
| 4 | 0.216 | 0.127 | 0.376 | 0.139 | 0.099 | 0.215 | 0.057 |
| 5 | 0.217 | 0.128 | 0.333 | 0.128 | 0.098 | 0.215 | 0.057 |

**Top-10 (secondary).** The last two columns are each run's top-10 score on the two units where the runs differ most. This is
also an addition beyond the protocol.

| Run | Caption | minus B3-behaviour | minus B3-infraction | minus m23 | Animals | PedestriansOnRoad |
|---:|---:|---|---|---|---:|---:|
| 0 | 0.2951 | **+0.1044 [+0.0320, +0.1729]** | **+0.0905 [+0.0155, +0.1634]** | +0.0257 [-0.0775, +0.1242] | 0.636 | 0.448 |
| 1 | 0.2983 | **+0.1077 [+0.0414, +0.1783]** | **+0.0937 [+0.0228, +0.1663]** | +0.0290 [-0.0729, +0.1310] | 0.636 | 0.448 |
| 2 | 0.3086 | **+0.1179 [+0.0434, +0.1898]** | **+0.1040 [+0.0264, +0.1778]** | +0.0392 [-0.0628, +0.1387] | 0.636 | 0.448 |
| 3 | 0.3093 | **+0.1186 [+0.0375, +0.1885]** | **+0.1047 [+0.0230, +0.1775]** | +0.0399 [-0.0648, +0.1380] | 0.636 | 0.414 |
| 4 | 0.2294 | +0.0387 [-0.0273, +0.0830] | +0.0248 [-0.0399, +0.0704] | -0.0400 [-0.1300, +0.0463] | 0.298 | 0.302 |
| 5 | 0.2218 | +0.0312 [-0.0345, +0.0760] | +0.0172 [-0.0454, +0.0610] | -0.0476 [-0.1360, +0.0385] | 0.298 | 0.302 |
| all six (median) | 0.2967 | **+0.1061 [+0.0335, +0.1736]** | **+0.0921 [+0.0164, +0.1619]** | +0.0274 [-0.0778, +0.1265] | | |

Bold intervals are above 0. In runs 0 to 3, people and animals are separate groups. The people group is at place 6 or 7, and the
animal group at place 9 or 10. Runs 4 and 5 have one group, "Hit pedestrian, cyclist or animal", at place 4 (read from the axes
file). So on rank-averaged the merged group earns more because it comes earlier. On top-10, where order does not count, it earns
less because it matches each unit worse. The two metrics order the runs differently: run 4 has the highest
rank-averaged lead and the second-lowest top-10 lead.

## Spread against interval width

D is the range of the six single-run points. W6 is the width of the six-run interval, and q = D / W6. The last column divides the
SD of the six run points by the SD of the six-run contrast over the 2,000 draws.

| Metric | Contrast | Range D | SD | W6 | Mean single-run width | q | Word | SD / bootstrap SD |
|---|---|---:|---:|---:|---:|---:|---|---:|
| rank-averaged | minus B3-behaviour | 0.0173 | 0.0059 | 0.0888 | 0.0930 | 0.195 | small against the interval | 0.26 |
| rank-averaged | minus B3-infraction | 0.0173 | 0.0059 | 0.0745 | 0.0768 | 0.232 | small against the interval | 0.31 |
| rank-averaged | minus m23 | 0.0173 | 0.0059 | 0.1299 | 0.1320 | 0.133 | small against the interval | 0.18 |
| top-10 | minus B3-behaviour | 0.0875 | 0.0368 | 0.1401 | 0.1327 | 0.624 | a sizeable part of the interval | 1.02 |
| top-10 | minus B3-infraction | 0.0875 | 0.0368 | 0.1454 | 0.1357 | 0.601 | a sizeable part of the interval | 0.99 |
| top-10 | minus m23 | 0.0875 | 0.0368 | 0.2043 | 0.1934 | 0.428 | a sizeable part of the interval | 0.72 |

## Leave one run out

At the point, every leave-one-out value is the third or the fourth of the six sorted run points, as the protocol's arithmetic says.

| Metric | Contrast | Six runs | Without 0 | Without 1 | Without 2 | Without 3 | Without 4 | Without 5 | Word |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| rank-averaged | minus B3-behaviour | +0.0208 | +0.0213 | +0.0213 | +0.0213 | +0.0203 | +0.0203 | +0.0203 | not carried by one run |
| rank-averaged | minus B3-infraction | -0.0002 | +0.0003 | +0.0003 | +0.0003 | -0.0006 | -0.0006 | -0.0006 | not applied (point at or below 0) |
| rank-averaged | minus m23 | -0.0483 | -0.0478 | -0.0478 | -0.0478 | -0.0487 | -0.0487 | -0.0487 | not applied (point at or below 0) |
| top-10 | minus B3-behaviour | +0.1061 | +0.1077 | +0.1044 | +0.1044 | +0.1044 | +0.1077 | +0.1077 | not carried by one run |
| top-10 | minus B3-infraction | +0.0921 | +0.0937 | +0.0905 | +0.0905 | +0.0905 | +0.0937 | +0.0937 | not carried by one run |
| top-10 | minus m23 | +0.0274 | +0.0290 | +0.0257 | +0.0257 | +0.0257 | +0.0290 | +0.0290 | not carried by one run |

All six leave-one-out intervals of the primary include 0. All six top-10 intervals against B3-behaviour and B3-infraction are
above 0, and all six against m23 include 0 (`results.json`, `readings.*.leave_one_run_out`).

## Per number of runs

**Arithmetic, not a measurement.** Each run appears equally often among the subsets of one size. So the mean point over subsets of
size 2 equals the mean of the six runs. Sizes 3 and 4 both give weights 0.2, 0.3, 0.3 and 0.2 to the second to fifth sorted runs,
and the mean at size 5 equals the six-run point. The mean point therefore comes in equal pairs (sizes 1 = 2, 3 = 4, 5 = 6). The
word *centred* compares the six-run median with a mean of the same six numbers, so it shows only how far the runs are from
symmetric.

**Rank-averaged, minus B3-behaviour (primary; six-run point +0.0208)**

| Runs | Subsets | Mean point | Min | Max | Range | SD | Mean width | Width range | Words | Six-run point | Below it | Centre |
|---:|---:|---:|---:|---:|---:|---:|---:|---|---|---|---:|---|
| 1 | 6 | +0.0196 | +0.0116 | +0.0289 | 0.0173 | 0.0059 | 0.0930 | 0.0873 to 0.0959 | 6 include 0 | inside the spread | 3 | centred |
| 2 | 15 | +0.0196 | +0.0122 | +0.0259 | 0.0137 | 0.0037 | 0.0905 | 0.0862 to 0.0958 | 15 include 0 | inside the spread | 8 | centred |
| 3 | 20 | +0.0196 | +0.0128 | +0.0229 | 0.0101 | 0.0035 | 0.0908 | 0.0861 to 0.0955 | 20 include 0 | inside the spread | 10 | centred |
| 4 | 15 | +0.0196 | +0.0166 | +0.0221 | 0.0055 | 0.0023 | 0.0893 | 0.0860 to 0.0934 | 15 include 0 | inside the spread | 6 | centred |
| 5 | 6 | +0.0208 | +0.0203 | +0.0213 | 0.0009 | 0.0005 | 0.0887 | 0.0874 to 0.0904 | 6 include 0 | inside the spread | 3 | centred |
| 6 | 1 | +0.0208 | | | | | 0.0888 | | 1 includes 0 | | | |

**Rank-averaged, the other contrasts.** Every one of the 63 intervals includes 0 for both. Their ranges and SDs per size are the
primary's, because the rival is fixed.

| Contrast | Runs | Mean point | Min | Max | Mean width |
|---|---:|---:|---:|---:|---:|
| minus B3-infraction | 1 | -0.0014 | -0.0094 | +0.0079 | 0.0768 |
| | 2 | -0.0014 | -0.0088 | +0.0049 | 0.0743 |
| | 3 | -0.0014 | -0.0082 | +0.0019 | 0.0754 |
| | 4 | -0.0014 | -0.0044 | +0.0011 | 0.0744 |
| | 5 | -0.0002 | -0.0006 | +0.0003 | 0.0752 |
| | 6 | -0.0002 | | | 0.0745 |
| minus m23 | 1 | -0.0495 | -0.0575 | -0.0402 | 0.1320 |
| | 2 | -0.0495 | -0.0569 | -0.0432 | 0.1310 |
| | 3 | -0.0495 | -0.0563 | -0.0462 | 0.1307 |
| | 4 | -0.0495 | -0.0525 | -0.0470 | 0.1310 |
| | 5 | -0.0483 | -0.0487 | -0.0478 | 0.1299 |
| | 6 | -0.0483 | | | 0.1299 |

For both, the six-run point is *inside the spread* and the mean is *centred* at every size.

**Top-10, minus B3-behaviour (secondary; six-run point +0.1061)**

| Runs | Subsets | Mean point | Min | Max | Range | SD | Mean width | Above / include 0 | Centre |
|---:|---:|---:|---:|---:|---:|---:|---:|---|---|
| 1 | 6 | +0.0864 | +0.0312 | +0.1186 | 0.0875 | 0.0368 | 0.1327 | 4 / 2 | below by 0.0196 |
| 2 | 15 | +0.0864 | +0.0350 | +0.1183 | 0.0833 | 0.0233 | 0.1258 | 14 / 1 | below by 0.0196 |
| 3 | 20 | +0.0950 | +0.0387 | +0.1179 | 0.0792 | 0.0285 | 0.1356 | 16 / 4 | below by 0.0111 |
| 4 | 15 | +0.0950 | +0.0716 | +0.1128 | 0.0412 | 0.0180 | 0.1313 | 15 / 0 | below by 0.0111 |
| 5 | 6 | +0.1061 | +0.1044 | +0.1077 | 0.0033 | 0.0016 | 0.1409 | 6 / 0 | centred |
| 6 | 1 | +0.1061 | | | | | 0.1401 | 1 / 0 | |

On top-10, caption minus B3-infraction is above 0 on 42 of 63 subsets, and caption minus m23 includes 0 on all 63. Their per-size
tables are in `results.json` (`readings.top10:*.per_size`). On top-10 the six-run point is *inside the spread* at every size for
all three contrasts. The mean is *below by* 0.0196 at sizes 1 and 2 and 0.0111 at sizes 3 and 4, because the two low runs pull
the mean down but not the median.

## All 63 subsets

Bold intervals are above 0. The caption column and the three contrasts are rank-averaged.

| Runs | n | Caption | minus B3-behaviour | minus B3-infraction | minus m23 | Top-10: minus B3-behaviour |
|---|---:|---:|---|---|---|---|
| 0 | 1 | 0.1595 | +0.0128 [-0.0354, +0.0605] | -0.0082 [-0.0459, +0.0343] | -0.0563 [-0.1170, +0.0170] | **+0.1044 [+0.0320, +0.1729]** |
| 1 | 1 | 0.1583 | +0.0116 [-0.0369, +0.0590] | -0.0094 [-0.0487, +0.0339] | -0.0575 [-0.1174, +0.0145] | **+0.1077 [+0.0414, +0.1783]** |
| 2 | 1 | 0.1670 | +0.0203 [-0.0280, +0.0668] | -0.0006 [-0.0393, +0.0431] | -0.0487 [-0.1064, +0.0233] | **+0.1179 [+0.0434, +0.1898]** |
| 3 | 1 | 0.1696 | +0.0229 [-0.0265, +0.0692] | +0.0019 [-0.0401, +0.0476] | -0.0462 [-0.1050, +0.0265] | **+0.1186 [+0.0375, +0.1885]** |
| 4 | 1 | 0.1756 | +0.0289 [-0.0186, +0.0699] | +0.0079 [-0.0253, +0.0401] | -0.0402 [-0.1012, +0.0322] | +0.0387 [-0.0273, +0.0830] |
| 5 | 1 | 0.1680 | +0.0213 [-0.0260, +0.0613] | +0.0003 [-0.0309, +0.0319] | -0.0478 [-0.1069, +0.0246] | +0.0312 [-0.0345, +0.0760] |
| 0 + 1 | 2 | 0.1589 | +0.0122 [-0.0373, +0.0585] | -0.0088 [-0.0464, +0.0336] | -0.0569 [-0.1162, +0.0149] | **+0.1061 [+0.0383, +0.1759]** |
| 0 + 2 | 2 | 0.1633 | +0.0166 [-0.0314, +0.0624] | -0.0044 [-0.0424, +0.0380] | -0.0525 [-0.1115, +0.0211] | **+0.1112 [+0.0392, +0.1817]** |
| 0 + 3 | 2 | 0.1645 | +0.0178 [-0.0307, +0.0638] | -0.0031 [-0.0433, +0.0396] | -0.0513 [-0.1089, +0.0218] | **+0.1115 [+0.0344, +0.1800]** |
| 0 + 4 | 2 | 0.1675 | +0.0208 [-0.0261, +0.0634] | -0.0001 [-0.0330, +0.0352] | -0.0483 [-0.1078, +0.0253] | **+0.0716 [+0.0055, +0.1224]** |
| 0 + 5 | 2 | 0.1637 | +0.0170 [-0.0298, +0.0600] | -0.0040 [-0.0369, +0.0325] | -0.0521 [-0.1111, +0.0217] | **+0.0678 [+0.0021, +0.1192]** |
| 1 + 2 | 2 | 0.1627 | +0.0160 [-0.0321, +0.0618] | -0.0050 [-0.0432, +0.0373] | -0.0531 [-0.1108, +0.0185] | **+0.1128 [+0.0444, +0.1826]** |
| 1 + 3 | 2 | 0.1639 | +0.0172 [-0.0303, +0.0624] | -0.0037 [-0.0437, +0.0379] | -0.0519 [-0.1100, +0.0195] | **+0.1132 [+0.0414, +0.1812]** |
| 1 + 4 | 2 | 0.1669 | +0.0202 [-0.0256, +0.0620] | -0.0007 [-0.0343, +0.0345] | -0.0489 [-0.1079, +0.0220] | **+0.0732 [+0.0138, +0.1244]** |
| 1 + 5 | 2 | 0.1631 | +0.0164 [-0.0293, +0.0594] | -0.0045 [-0.0379, +0.0319] | -0.0527 [-0.1110, +0.0190] | **+0.0694 [+0.0099, +0.1212]** |
| 2 + 3 | 2 | 0.1683 | +0.0216 [-0.0270, +0.0678] | +0.0006 [-0.0399, +0.0450] | -0.0475 [-0.1053, +0.0249] | **+0.1183 [+0.0422, +0.1899]** |
| 2 + 4 | 2 | 0.1713 | +0.0246 [-0.0220, +0.0658] | +0.0036 [-0.0306, +0.0396] | -0.0445 [-0.1026, +0.0284] | **+0.0783 [+0.0136, +0.1302]** |
| 2 + 5 | 2 | 0.1675 | +0.0208 [-0.0241, +0.0621] | -0.0002 [-0.0339, +0.0364] | -0.0483 [-0.1063, +0.0241] | **+0.0745 [+0.0098, +0.1263]** |
| 3 + 4 | 2 | 0.1726 | +0.0259 [-0.0217, +0.0666] | +0.0049 [-0.0310, +0.0421] | -0.0432 [-0.1019, +0.0285] | **+0.0787 [+0.0116, +0.1289]** |
| 3 + 5 | 2 | 0.1688 | +0.0221 [-0.0245, +0.0630] | +0.0011 [-0.0342, +0.0368] | -0.0470 [-0.1057, +0.0257] | **+0.0749 [+0.0066, +0.1257]** |
| 4 + 5 | 2 | 0.1718 | +0.0251 [-0.0217, +0.0650] | +0.0041 [-0.0278, +0.0354] | -0.0440 [-0.1034, +0.0292] | +0.0350 [-0.0309, +0.0791] |
| 0 + 1 + 2 | 3 | 0.1595 | +0.0128 [-0.0347, +0.0603] | -0.0082 [-0.0449, +0.0347] | -0.0563 [-0.1148, +0.0179] | **+0.1077 [+0.0399, +0.1780]** |
| 0 + 1 + 3 | 3 | 0.1595 | +0.0128 [-0.0350, +0.0605] | -0.0082 [-0.0449, +0.0347] | -0.0563 [-0.1150, +0.0179] | **+0.1077 [+0.0359, +0.1766]** |
| 0 + 1 + 4 | 3 | 0.1595 | +0.0128 [-0.0347, +0.0603] | -0.0082 [-0.0444, +0.0340] | -0.0563 [-0.1148, +0.0170] | **+0.1044 [+0.0316, +0.1726]** |
| 0 + 1 + 5 | 3 | 0.1595 | +0.0128 [-0.0347, +0.0594] | -0.0082 [-0.0444, +0.0333] | -0.0563 [-0.1150, +0.0170] | **+0.1044 [+0.0316, +0.1726]** |
| 0 + 2 + 3 | 3 | 0.1670 | +0.0203 [-0.0283, +0.0668] | -0.0006 [-0.0403, +0.0426] | -0.0487 [-0.1073, +0.0232] | **+0.1179 [+0.0385, +0.1870]** |
| 0 + 2 + 4 | 3 | 0.1670 | +0.0203 [-0.0278, +0.0635] | -0.0006 [-0.0385, +0.0381] | -0.0487 [-0.1071, +0.0222] | **+0.1044 [+0.0320, +0.1729]** |
| 0 + 2 + 5 | 3 | 0.1670 | +0.0203 [-0.0281, +0.0610] | -0.0006 [-0.0398, +0.0343] | -0.0487 [-0.1096, +0.0211] | **+0.1044 [+0.0320, +0.1729]** |
| 0 + 3 + 4 | 3 | 0.1696 | +0.0229 [-0.0265, +0.0643] | +0.0019 [-0.0392, +0.0394] | -0.0462 [-0.1057, +0.0227] | **+0.1044 [+0.0302, +0.1725]** |
| 0 + 3 + 5 | 3 | 0.1680 | +0.0213 [-0.0274, +0.0613] | +0.0003 [-0.0401, +0.0346] | -0.0478 [-0.1095, +0.0213] | **+0.1044 [+0.0302, +0.1725]** |
| 0 + 4 + 5 | 3 | 0.1680 | +0.0213 [-0.0251, +0.0616] | +0.0003 [-0.0304, +0.0330] | -0.0478 [-0.1066, +0.0246] | +0.0387 [-0.0273, +0.0827] |
| 1 + 2 + 3 | 3 | 0.1670 | +0.0203 [-0.0280, +0.0662] | -0.0006 [-0.0403, +0.0423] | -0.0487 [-0.1077, +0.0232] | **+0.1179 [+0.0430, +0.1875]** |
| 1 + 2 + 4 | 3 | 0.1670 | +0.0203 [-0.0263, +0.0630] | -0.0006 [-0.0383, +0.0383] | -0.0487 [-0.1070, +0.0224] | **+0.1077 [+0.0398, +0.1763]** |
| 1 + 2 + 5 | 3 | 0.1670 | +0.0203 [-0.0272, +0.0597] | -0.0006 [-0.0385, +0.0339] | -0.0487 [-0.1099, +0.0211] | **+0.1077 [+0.0396, +0.1763]** |
| 1 + 3 + 4 | 3 | 0.1696 | +0.0229 [-0.0264, +0.0642] | +0.0019 [-0.0389, +0.0391] | -0.0462 [-0.1063, +0.0224] | **+0.1077 [+0.0349, +0.1751]** |
| 1 + 3 + 5 | 3 | 0.1680 | +0.0213 [-0.0272, +0.0601] | +0.0003 [-0.0392, +0.0345] | -0.0478 [-0.1090, +0.0212] | **+0.1077 [+0.0349, +0.1751]** |
| 1 + 4 + 5 | 3 | 0.1680 | +0.0213 [-0.0248, +0.0613] | +0.0003 [-0.0304, +0.0325] | -0.0478 [-0.1067, +0.0258] | +0.0387 [-0.0273, +0.0827] |
| 2 + 3 + 4 | 3 | 0.1696 | +0.0229 [-0.0258, +0.0668] | +0.0019 [-0.0388, +0.0429] | -0.0462 [-0.1044, +0.0250] | **+0.1179 [+0.0375, +0.1867]** |
| 2 + 3 + 5 | 3 | 0.1680 | +0.0213 [-0.0264, +0.0662] | +0.0003 [-0.0391, +0.0426] | -0.0478 [-0.1057, +0.0247] | **+0.1179 [+0.0375, +0.1867]** |
| 2 + 4 + 5 | 3 | 0.1680 | +0.0213 [-0.0217, +0.0649] | +0.0003 [-0.0293, +0.0361] | -0.0478 [-0.1035, +0.0279] | +0.0387 [-0.0273, +0.0827] |
| 3 + 4 + 5 | 3 | 0.1696 | +0.0229 [-0.0229, +0.0650] | +0.0019 [-0.0296, +0.0375] | -0.0462 [-0.1026, +0.0279] | +0.0387 [-0.0273, +0.0827] |
| 0 + 1 + 2 + 3 | 4 | 0.1633 | +0.0166 [-0.0305, +0.0629] | -0.0044 [-0.0428, +0.0376] | -0.0525 [-0.1105, +0.0213] | **+0.1128 [+0.0396, +0.1812]** |
| 0 + 1 + 2 + 4 | 4 | 0.1633 | +0.0166 [-0.0304, +0.0609] | -0.0044 [-0.0418, +0.0357] | -0.0525 [-0.1115, +0.0203] | **+0.1061 [+0.0375, +0.1752]** |
| 0 + 1 + 2 + 5 | 4 | 0.1633 | +0.0166 [-0.0304, +0.0600] | -0.0044 [-0.0418, +0.0339] | -0.0525 [-0.1125, +0.0194] | **+0.1061 [+0.0370, +0.1752]** |
| 0 + 1 + 3 + 4 | 4 | 0.1645 | +0.0178 [-0.0293, +0.0616] | -0.0031 [-0.0412, +0.0367] | -0.0513 [-0.1099, +0.0203] | **+0.1061 [+0.0335, +0.1736]** |
| 0 + 1 + 3 + 5 | 4 | 0.1637 | +0.0170 [-0.0295, +0.0599] | -0.0040 [-0.0412, +0.0340] | -0.0521 [-0.1121, +0.0200] | **+0.1061 [+0.0335, +0.1736]** |
| 0 + 1 + 4 + 5 | 4 | 0.1637 | +0.0170 [-0.0287, +0.0604] | -0.0040 [-0.0366, +0.0330] | -0.0521 [-0.1106, +0.0220] | **+0.0716 [+0.0055, +0.1224]** |
| 0 + 2 + 3 + 4 | 4 | 0.1683 | +0.0216 [-0.0270, +0.0645] | +0.0006 [-0.0398, +0.0400] | -0.0475 [-0.1068, +0.0231] | **+0.1112 [+0.0342, +0.1788]** |
| 0 + 2 + 3 + 5 | 4 | 0.1675 | +0.0208 [-0.0271, +0.0624] | -0.0002 [-0.0398, +0.0375] | -0.0483 [-0.1080, +0.0224] | **+0.1112 [+0.0342, +0.1788]** |
| 0 + 2 + 4 + 5 | 4 | 0.1675 | +0.0208 [-0.0240, +0.0627] | -0.0002 [-0.0336, +0.0353] | -0.0483 [-0.1066, +0.0241] | **+0.0716 [+0.0055, +0.1226]** |
| 0 + 3 + 4 + 5 | 4 | 0.1688 | +0.0221 [-0.0238, +0.0635] | +0.0011 [-0.0333, +0.0357] | -0.0470 [-0.1057, +0.0257] | **+0.0716 [+0.0055, +0.1227]** |
| 1 + 2 + 3 + 4 | 4 | 0.1683 | +0.0216 [-0.0261, +0.0644] | +0.0006 [-0.0389, +0.0407] | -0.0475 [-0.1066, +0.0229] | **+0.1128 [+0.0381, +0.1802]** |
| 1 + 2 + 3 + 5 | 4 | 0.1675 | +0.0208 [-0.0271, +0.0623] | -0.0002 [-0.0393, +0.0371] | -0.0483 [-0.1082, +0.0221] | **+0.1128 [+0.0381, +0.1802]** |
| 1 + 2 + 4 + 5 | 4 | 0.1675 | +0.0208 [-0.0238, +0.0622] | -0.0002 [-0.0335, +0.0349] | -0.0483 [-0.1068, +0.0244] | **+0.0732 [+0.0118, +0.1243]** |
| 1 + 3 + 4 + 5 | 4 | 0.1688 | +0.0221 [-0.0246, +0.0628] | +0.0011 [-0.0333, +0.0351] | -0.0470 [-0.1062, +0.0249] | **+0.0732 [+0.0089, +0.1239]** |
| 2 + 3 + 4 + 5 | 4 | 0.1688 | +0.0221 [-0.0226, +0.0638] | +0.0011 [-0.0330, +0.0391] | -0.0470 [-0.1044, +0.0265] | **+0.0783 [+0.0093, +0.1288]** |
| 0 + 1 + 2 + 3 + 4 | 5 | 0.1670 | +0.0203 [-0.0274, +0.0630] | -0.0006 [-0.0398, +0.0383] | -0.0487 [-0.1077, +0.0214] | **+0.1077 [+0.0359, +0.1763]** |
| 0 + 1 + 2 + 3 + 5 | 5 | 0.1670 | +0.0203 [-0.0277, +0.0608] | -0.0006 [-0.0403, +0.0350] | -0.0487 [-0.1102, +0.0207] | **+0.1077 [+0.0359, +0.1763]** |
| 0 + 1 + 2 + 4 + 5 | 5 | 0.1670 | +0.0203 [-0.0272, +0.0605] | -0.0006 [-0.0385, +0.0340] | -0.0487 [-0.1092, +0.0211] | **+0.1044 [+0.0316, +0.1726]** |
| 0 + 1 + 3 + 4 + 5 | 5 | 0.1680 | +0.0213 [-0.0266, +0.0608] | +0.0003 [-0.0389, +0.0346] | -0.0478 [-0.1090, +0.0211] | **+0.1044 [+0.0302, +0.1717]** |
| 0 + 2 + 3 + 4 + 5 | 5 | 0.1680 | +0.0213 [-0.0264, +0.0630] | +0.0003 [-0.0383, +0.0375] | -0.0478 [-0.1067, +0.0228] | **+0.1044 [+0.0302, +0.1725]** |
| 1 + 2 + 3 + 4 + 5 | 5 | 0.1680 | +0.0213 [-0.0260, +0.0628] | +0.0003 [-0.0381, +0.0379] | -0.0478 [-0.1067, +0.0229] | **+0.1077 [+0.0349, +0.1745]** |
| 0 + 1 + 2 + 3 + 4 + 5 | 6 | 0.1675 | +0.0208 [-0.0270, +0.0618] | -0.0002 [-0.0384, +0.0361] | -0.0483 [-0.1084, +0.0215] | **+0.1061 [+0.0335, +0.1736]** |

## Plain reading against D52

D52 cut the same pool by seed. D53 cuts the same caption row by grouping run. The groups, units, draws and six-run interval are
the same in both: the five-seed width in D52 and the six-run width here are both 0.0888. The D52 numbers below are read from its
committed `results.json` and were not recomputed.

- **Runs vary less than seeds on the locked metric.** On one seed, D52's leads span 0.0494 (SD 0.0198), so q = 0.56 against the
  five-seed width. On one run they span 0.0173 (SD 0.0059), so q = 0.19. The run spread is about a third of the seed spread. This
  is not a like-for-like test of noise sources. A single seed holds a fifth of the routes, and its interval is wider (0.124 on
  average, against 0.093 for a single run on the full pool).
- **On top-10 the two spreads are about the same.** Single seeds span 0.1017 (q 0.73), and single runs span 0.0875 (q 0.62). So the
  secondary top-10 lead over behaviour depends on which runs are kept about as much as on which seeds are kept. As on the
  primary, this is not like for like: a single seed holds a fifth of the routes. Runs 0 to 3 average +0.112 and runs 4 and 5
  average +0.035, so the two runs that put people and animals in one group trail the other four by 0.077 on top-10, 0.068 of
  it on Animals and PedestriansOnRoad (code audit r46).
- **Neither cut carries the lead.** D52: no seed subset puts caption minus B3-behaviour above 0, and the five-seed point lies inside
  the range of every smaller size. D53: no run subset does either, and leaving out one run moves the point by 0.0005 at most.
- **Widths behave differently.** D52's width narrows slowly with seeds (0.124 to 0.089, a log-log slope of -0.19). D53's width
  hardly narrows with runs (0.093 to 0.089), because the bootstrap resamples pairs, not runs. More runs steady the point and do not
  shrink the interval. More grouping runs like these are not expected to turn H28's `not_shown` into `replicates` on their own.
  This is an inference from these widths, not a test.

## What this cannot show

- The six runs group one set of descriptions, each with its own fixed order (`agents.py`'s `order`). Their spread says nothing
  about a second set of descriptions (round 2, not rescored) or another describing model.
- Six runs are few, and the 63 subsets overlap. The spread at one size is not a sampling distribution of grouping noise, and D and
  q have no interval.
- The pair-bootstrap interval holds the groups fixed. It does not cover regrouping, and the run spread here is a description, not
  an interval for it.
- Only SimLingo and P5 are covered. The test pools, the other models and the secondary pools P3 and P2 are not.

## Deviations and slips

- **Per-unit points.** `results.json` stores each run's per-unit point scores on both metrics (`per_run.*.per_unit_point`). The
  protocol does not list them. They were added to explain the top-10 split, and no fixed reading uses them. The first run stored
  only the rank-averaged ones. The top-10 ones were added to `run.py`, and the run was repeated. Every other value in
  `results.json` was identical between the two runs (checked by comparing the files with that field and the timing removed).
- **The word *centred*.** The arithmetic above makes it nearly automatic at sizes 1 to 4. The protocol did not foresee this. The
  word is reported as fixed, with this caveat.
- The protocol estimated under 2 minutes. The run took 0.6 seconds (`run.log`).

## Proposed lines (not applied)

- **`research/findings.md`, item 1**, after the D50 sentence (or after D52's proposed line, if that lands first):
  > Post hoc and descriptive (D53, protocol 4e1aa9bb, measured, `results/h21/d53-h28-run-count/report.md`; recounted by code
  > audit r46, `results/h21/code-audit-20261226-r46.md`): no grouping run carries
  > the caption lead. Each of the six runs leads B3-behaviour on its own by +0.012 to +0.029, every interval including 0, and leaving
  > one run out moves the locked +0.021 by at most 0.0005. The run-to-run range (0.017) is a fifth of the interval width (0.089), and
  > all 63 run subsets include 0. On top-10 the runs split: the four that keep people and animals apart lead by +0.104 to +0.119,
  > above 0, and the two that merge them lead by +0.031 and +0.039, including 0.
- **Appendix E of `docs/mock-paper/neurips/main.tex`**, in the H28 paragraph after the D51 sentences (and after D52's, if applied):
  > Post hoc (D53), each of the six grouping runs leads behaviour on its own by $+0.012$ to $+0.029$, every interval including 0, and
  > leaving one run out moves the lead by at most $0.0005$; on top-10 the two runs that put people and animals in one group lead by
  > only $+0.031$ and $+0.039$, against $+0.104$ to $+0.119$ for the other four.

  The post hoc count printed in the paper would change with it. That is for the reviewer who applies the line.

## Commands

```bash
PYTHONPATH=src /opt/miniconda3/bin/python -m pytest -q tests/test_d53_h28_run_count.py
PYTHONPATH=src /opt/miniconda3/bin/python results/h21/d53-h28-run-count/run.py > results/h21/d53-h28-run-count/run.log 2>&1
/opt/miniconda3/bin/python scripts/check_sealed_imports.py
```

## Corrections (W1, 2026-12-26)

Wording only. No number in `results.json` changed, and nothing was rerun. Each fix is code audit r46's, part (4), and each
number was read again from the stored file named.

- Per-unit text: runs 4 and 5 do not beat run 1 on PedestriansOnRoad (0.231 against 0.215). `results.json`
  `per_run.*.per_unit_point.rank_averaged`, PedestriansOnRoad: 0.188, 0.231, 0.189, 0.175, 0.215 and 0.215 for runs 0 to 5.
  Run 1's "Hit pedestrian or cyclist" group is at place 6, against 7 in runs 0, 2 and 3 (`results/h28/axes-s27-31.json`).
- Deviations: the run took 0.6 seconds, not 0.3. `results.json` `seconds` = 0.6, and `run.log` says the same.
- Plain reading, top-10: the merged people-and-animals group is no longer given as the cause, since four runs against two
  cannot isolate it. The gap is 0.077 (+0.112 against +0.035, `per_run.*.top10.minus.B3_behaviour.delta`), and 0.068 of it
  is on Animals (0.048) and PedestriansOnRoad (0.020): the run-group difference of `per_run.*.per_unit_point.top10`,
  divided by 7.
- Plain reading, top-10: the like-for-like caveat from the primary bullet now also applies here. A single seed holds 182 to
  199 of 963 routes (`d52-h28-seed-count/results.json` `subsets.*.routes`).
- Plain reading, widths: "is not expected to" replaces "cannot", because this is an inference, not a test.
- Gate: the test checks points, not intervals (`tests/test_d53_h28_run_count.py`, `test_one_run_by_hand`).
- Answer 5: at the point, the median of runs 4 + 5 is their mean (+0.0350), not one run.
- Findings line: it names code audit r46 as the recount.
- Not applied: r46's placement and count changes for `main.tex`, since review r59 already printed D53. Also not applied:
  r46's optional note that the protocol's closest gap between two run means (0.0002) is 0.0009 on P5 round 1. The
  protocol is committed and is not edited, and r46 records the value (runs 2 and 5, 0.00092, from
  `per_run.*.rank_averaged.caption`).
