# D52: how does H28's caption lead move as the number of seeds grows? (report)

**Post hoc, descriptive.** Protocol `docs/research/experiments/d52-h28-seed-count/protocol.md` (273598c3) was committed alone,
before `run.py` and its test (ac88ed2a) and before any D52 number existed. Run 2026-12-25 PT: 6 seconds on the laptop. Every
number below is **measured** and stored in `results.json`. **H28 stays `not_shown`** (+0.0208 [-0.0270, 0.0618]). Nothing was
refit, chosen or added, and `VARIANTS.md` is unchanged. Nothing read `gaps/sealed/` or any UniAD file.

## Answer

1. **No subset of the five seeds puts caption minus B3-behaviour above 0.** All 31 intervals include 0. The mean lead per size is
   +0.016 (one seed), +0.014, +0.016, +0.019 and +0.021 (five seeds). The five-seed point is inside the range of every smaller
   size, and every size's mean is within 0.01 of it (the protocol's word: *centred*).
2. **The interval narrows more slowly than 1/sqrt(seeds).** The mean width is 0.124 on one seed, then 0.101, 0.099 and 0.097,
   and 0.089 on five seeds. The fitted log-log slope is -0.19 (check fit on all 31 subsets: -0.18), against -0.5 for
   1/sqrt(seeds). The protocol's word for this is *shrinks slower than 1/sqrt(seeds)*. The five-seed width is 0.71 of the
   one-seed width, where 1/sqrt(seeds) would give 0.45. Every rival, both metrics and both empty-group rules give the same word
   (slopes -0.17 to -0.23).
3. **The other two contrasts keep their five-seed reading at every size.** Caption minus B3-infraction has a mean of +0.005 on one
   seed and is within 0.001 of 0 from two seeds up. All 31 intervals include 0. Caption minus m23 is about -0.048 at
   every size (means -0.046 to -0.048). One subset of 31 has an interval below 0: seeds 28 + 30, -0.080 [-0.132, -0.010].
4. **Top-10 (secondary) leads behaviour on most subsets.** Its caption minus B3-behaviour is above 0 on 27 of 31 subsets, with
   means +0.102 to +0.106 per size. The four exceptions are seed 27 alone, 28 + 31, 27 + 28 + 31 and 27 + 28 + 29 + 31. Its
   caption minus B3-infraction is above 0 on 21 of 31. Its caption minus m23 includes 0 on all 31.
5. **The empty-group rule moves points but never an interval word.** If emptied groups are dropped (the secondary rule), the
   rank-averaged lead over B3-behaviour falls by up to 0.010. It falls by 0.006 to 0.010 on the 15 subsets without seed 28 and by
   at most 0.001 on the 16 with it. This follows from where the first emptied group sits. Without seed 28 it is always
   B3-behaviour's fourth group, a single `f2d-30` route of seed 28 (the group D50 and D51 name), so dropping it moves every later
   kept group up a place (3 to 6 groups, by subset; code audit r45). With seed 28 it is the seventh group or later, or there is
   none. Under the dropped rule, the one- and two-seed means sit 0.012 and 0.011 below the five-seed point. That is outside the
   0.01 band, so *centred* at those sizes holds only under the scorer's rule. Top-10 and m23 do not move.

Both guesses in the protocol held: *shrinks slower* (guessed at 60%) and *inside the spread* at every size (guessed at 80%).

## Gate: passed (measured)

All 14 checks agree to within 5.6e-17, against a tolerance of 1e-4, and 42 values were compared:

- On five seeds, caption minus B3-behaviour, B3-infraction and m23 (each delta and both interval ends) equal
  `results/h28/read-s27-31.json`. The lead is +0.020800, against H28's committed +0.0208.
- On five seeds, top-10 caption minus B3-behaviour equals `results/h28/order-free-s27-31.json`.
- Each leave-one-seed-out subset and each single seed equals D46's committed `results.json` (23845874; round 1, P5 groups).

`tests/test_d52_h28_seed_count.py` reruns the gate. It also recomputes, by hand on plain Python sets, every row's rank-averaged
point score and the three contrasts' points on seeds 27 + 30 under both empty-group rules. That subset has an emptied B3-behaviour
group, and the two rules give different scores on it. The test passes.

## How it was measured

- **Pool.** P5 is loaded as H28's `read.py` loads it, through D46's `load`. It has 963 routes, 315 of them failing, and 7 units.
  The units stay fixed on every subset.
- **Subset.** A subset keeps the routes whose `seed` is in it (D46's `subset`). P5's stored groups are restricted to those routes
  inside the locked scorer (`score_views.model_row_scores`). Nothing is refit.
- **Empty groups.** The brief said "empty groups dropped, as D46 does". D46's code does not drop them. After the restriction,
  `first_distinct` keeps the first emptied group in its place, as one of the 10 distinct groups, and skips later ones as
  duplicates. For example, on seed 27 alone B3-behaviour keeps groups of 56, 5, 0, 51, 5 and 30 routes. Its third group equals
  its second after the cut, and its four single-route or two-route groups all become empty. The scorer's rule is primary,
  because only it reproduces D46. *Dropped* removes the emptied groups first, so on seed 27 the kept groups are 56, 5, 51, 5
  and 30.
- **Rows and metric.** The caption row uses round 1 and takes the median over its 6 grouping runs in every draw. B3-behaviour,
  B3-infraction and m23 use their P5 groups, which are local. The primary metric is the rank-averaged best match over
  k = 1..10. The secondary metric is top-10.
- **Interval.** For each subset: `build_pool` on that subset, 2,000 pair draws, seed 0, pairs with `-sNN` stripped, 95% percentile
  ends. All rows share the draws. 99 of the 100 pairs are present in the 7 subsets drawn only from seeds 28, 29 and 30, and all
  100 in the rest.

## All 31 subsets (primary: the scorer's rule, rank-averaged)

"Emptied" counts the rows whose first 10 distinct groups hold an emptied group. The columns are B3-behaviour, B3-infraction, m23
and the caption row, and for the caption row the count is in runs, out of 6.

| Seeds | n | Routes / failing / pairs | Caption | minus B3-behaviour | minus B3-infraction | minus m23 | Emptied |
|---|---:|---|---:|---|---|---|---|
| 27 | 1 | 199 / 61 / 100 | 0.175 | -0.0088 [-0.0688, +0.0755] | -0.0386 [-0.0987, +0.0360] | -0.0475 [-0.1357, +0.0652] | 1, 1, 0, 0 |
| 28 | 1 | 194 / 65 / 99 | 0.197 | +0.0406 [-0.0228, +0.1088] | +0.0317 [-0.0140, +0.0915] | -0.0620 [-0.1116, +0.0499] | 1, 1, 0, 0 |
| 29 | 1 | 196 / 62 / 99 | 0.180 | +0.0384 [-0.0146, +0.1030] | +0.0295 [-0.0231, +0.0928] | -0.0329 [-0.0980, +0.0479] | 1, 1, 0, 0 |
| 30 | 1 | 192 / 63 / 99 | 0.168 | +0.0040 [-0.0439, +0.0629] | -0.0068 [-0.0463, +0.0440] | -0.0869 [-0.1554, +0.0020] | 1, 1, 0, 2 |
| 31 | 1 | 182 / 64 / 100 | 0.184 | +0.0066 [-0.0477, +0.0739] | +0.0098 [-0.0276, +0.0603] | -0.0015 [-0.0797, +0.1057] | 1, 1, 0, 4 |
| 27 + 28 | 2 | 393 / 126 / 100 | 0.178 | +0.0199 [-0.0525, +0.0876] | -0.0014 [-0.0504, +0.0555] | -0.0518 [-0.1143, +0.0316] | 1, 1, 0, 0 |
| 27 + 29 | 2 | 395 / 123 / 100 | 0.164 | +0.0076 [-0.0328, +0.0678] | -0.0107 [-0.0549, +0.0449] | -0.0424 [-0.1137, +0.0361] | 1, 1, 0, 0 |
| 27 + 30 | 2 | 391 / 124 / 100 | 0.164 | -0.0072 [-0.0453, +0.0541] | -0.0264 [-0.0661, +0.0245] | -0.0651 [-0.1288, +0.0262] | 1, 1, 0, 0 |
| 27 + 31 | 2 | 381 / 125 / 100 | 0.164 | -0.0073 [-0.0427, +0.0496] | -0.0192 [-0.0558, +0.0286] | -0.0339 [-0.1110, +0.0488] | 1, 1, 0, 0 |
| 28 + 29 | 2 | 390 / 127 / 99 | 0.175 | +0.0331 [-0.0326, +0.0861] | +0.0187 [-0.0219, +0.0642] | -0.0572 [-0.1050, +0.0220] | 1, 1, 0, 0 |
| 28 + 30 | 2 | 386 / 128 / 99 | 0.176 | +0.0286 [-0.0124, +0.0767] | +0.0124 [-0.0219, +0.0529] | **-0.0802 [-0.1322, -0.0099]** | 1, 1, 0, 0 |
| 28 + 31 | 2 | 376 / 129 / 100 | 0.184 | +0.0281 [-0.0531, +0.0740] | +0.0153 [-0.0268, +0.0488] | -0.0308 [-0.0915, +0.0616] | 1, 1, 0, 0 |
| 29 + 30 | 2 | 388 / 125 / 99 | 0.165 | +0.0175 [-0.0200, +0.0651] | +0.0053 [-0.0327, +0.0475] | -0.0634 [-0.1190, +0.0058] | 1, 1, 0, 0 |
| 29 + 31 | 2 | 378 / 126 / 100 | 0.175 | +0.0214 [-0.0178, +0.0638] | +0.0139 [-0.0275, +0.0522] | -0.0144 [-0.0804, +0.0565] | 1, 1, 0, 0 |
| 30 + 31 | 2 | 374 / 127 / 100 | 0.166 | +0.0029 [-0.0325, +0.0468] | -0.0019 [-0.0368, +0.0355] | -0.0422 [-0.1072, +0.0297] | 1, 1, 0, 0 |
| 27 + 28 + 29 | 3 | 589 / 188 / 100 | 0.170 | +0.0234 [-0.0556, +0.0801] | +0.0022 [-0.0411, +0.0509] | -0.0521 [-0.1138, +0.0248] | 1, 1, 0, 0 |
| 27 + 28 + 30 | 3 | 585 / 189 / 100 | 0.172 | +0.0201 [-0.0284, +0.0731] | -0.0022 [-0.0419, +0.0419] | -0.0654 [-0.1205, +0.0099] | 1, 1, 0, 0 |
| 27 + 28 + 31 | 3 | 575 / 190 / 100 | 0.173 | +0.0166 [-0.0655, +0.0682] | -0.0015 [-0.0442, +0.0390] | -0.0353 [-0.1030, +0.0389] | 1, 1, 0, 0 |
| 27 + 29 + 30 | 3 | 587 / 186 / 100 | 0.161 | +0.0042 [-0.0314, +0.0571] | -0.0128 [-0.0486, +0.0345] | -0.0595 [-0.1210, +0.0175] | 1, 1, 0, 0 |
| 27 + 29 + 31 | 3 | 577 / 187 / 100 | 0.165 | +0.0055 [-0.0305, +0.0530] | -0.0072 [-0.0469, +0.0329] | -0.0299 [-0.0990, +0.0404] | 1, 1, 0, 0 |
| 27 + 30 + 31 | 3 | 573 / 188 / 100 | 0.163 | -0.0039 [-0.0368, +0.0452] | -0.0161 [-0.0508, +0.0232] | -0.0452 [-0.1104, +0.0300] | 1, 1, 0, 0 |
| 28 + 29 + 30 | 3 | 582 / 190 / 99 | 0.169 | +0.0293 [-0.0123, +0.0733] | +0.0111 [-0.0247, +0.0478] | -0.0683 [-0.1168, +0.0003] | 1, 1, 0, 0 |
| 28 + 29 + 31 | 3 | 572 / 191 / 100 | 0.175 | +0.0298 [-0.0532, +0.0685] | +0.0143 [-0.0292, +0.0482] | -0.0351 [-0.0952, +0.0349] | 0, 0, 0, 0 |
| 28 + 30 + 31 | 3 | 568 / 192 / 100 | 0.174 | +0.0254 [-0.0221, +0.0644] | +0.0101 [-0.0283, +0.0413] | -0.0505 [-0.1067, +0.0168] | 1, 1, 0, 0 |
| 29 + 30 + 31 | 3 | 570 / 189 / 100 | 0.166 | +0.0128 [-0.0219, +0.0515] | +0.0039 [-0.0335, +0.0382] | -0.0396 [-0.1000, +0.0282] | 1, 1, 0, 0 |
| 27 + 28 + 29 + 30 | 4 | 781 / 251 / 100 | 0.168 | +0.0234 [-0.0249, +0.0718] | +0.0006 [-0.0382, +0.0423] | -0.0609 [-0.1184, +0.0123] | 1, 1, 0, 0 |
| 27 + 28 + 29 + 31 | 4 | 771 / 252 / 100 | 0.168 | +0.0201 [-0.0672, +0.0661] | +0.0004 [-0.0426, +0.0406] | -0.0393 [-0.1024, +0.0324] | 0, 0, 0, 0 |
| 27 + 28 + 30 + 31 | 4 | 767 / 253 / 100 | 0.170 | +0.0185 [-0.0302, +0.0628] | -0.0017 [-0.0407, +0.0345] | -0.0482 [-0.1103, +0.0216] | 1, 1, 0, 0 |
| 27 + 29 + 30 + 31 | 4 | 769 / 250 / 100 | 0.163 | +0.0043 [-0.0298, +0.0486] | -0.0087 [-0.0455, +0.0282] | -0.0428 [-0.1062, +0.0280] | 1, 1, 0, 0 |
| 28 + 29 + 30 + 31 | 4 | 764 / 254 / 100 | 0.169 | +0.0264 [-0.0195, +0.0642] | +0.0086 [-0.0292, +0.0417] | -0.0498 [-0.1053, +0.0191] | 0, 0, 0, 0 |
| 27 + 28 + 29 + 30 + 31 | 5 | 963 / 315 / 100 | 0.167 | +0.0208 [-0.0270, +0.0618] | -0.0002 [-0.0384, +0.0361] | -0.0483 [-0.1084, +0.0215] | 0, 0, 0, 0 |

## Per-size summary

The SD is the population standard deviation of the points at that size (`numpy.std`, ddof 0). "Above" counts the intervals above
0. Every other interval includes 0, except the one m23 interval below 0 at size 2.

**Rank-averaged, the scorer's rule (primary)**

| Contrast | Size | Subsets | Mean point | Min | Max | SD | Mean width | Width range | Above / below 0 |
|---|---:|---:|---:|---:|---:|---:|---:|---|---|
| minus B3-behaviour | 1 | 5 | +0.0162 | -0.0088 | +0.0406 | 0.0198 | 0.1244 | 0.1068 to 0.1443 | 0 / 0 |
| | 2 | 10 | +0.0144 | -0.0073 | +0.0331 | 0.0139 | 0.1013 | 0.0793 to 0.1401 | 0 / 0 |
| | 3 | 10 | +0.0163 | -0.0039 | +0.0298 | 0.0109 | 0.0992 | 0.0734 to 0.1358 | 0 / 0 |
| | 4 | 5 | +0.0185 | +0.0043 | +0.0264 | 0.0076 | 0.0970 | 0.0784 to 0.1333 | 0 / 0 |
| | 5 | 1 | +0.0208 | | | | 0.0888 | | 0 / 0 |
| minus B3-infraction | 1 | 5 | +0.0051 | -0.0386 | +0.0317 | 0.0260 | 0.1069 | 0.0879 to 0.1347 | 0 / 0 |
| | 2 | 10 | +0.0006 | -0.0264 | +0.0187 | 0.0146 | 0.0850 | 0.0724 to 0.1060 | 0 / 0 |
| | 3 | 10 | +0.0002 | -0.0161 | +0.0143 | 0.0096 | 0.0787 | 0.0696 to 0.0921 | 0 / 0 |
| | 4 | 5 | -0.0002 | -0.0087 | +0.0086 | 0.0055 | 0.0767 | 0.0709 to 0.0832 | 0 / 0 |
| | 5 | 1 | -0.0002 | | | | 0.0745 | | 0 / 0 |
| minus m23 | 1 | 5 | -0.0462 | -0.0869 | -0.0015 | 0.0286 | 0.1702 | 0.1458 to 0.2009 | 0 / 0 |
| | 2 | 10 | -0.0481 | -0.0802 | -0.0144 | 0.0183 | 0.1412 | 0.1223 to 0.1598 | 0 / 1 |
| | 3 | 10 | -0.0481 | -0.0683 | -0.0299 | 0.0127 | 0.1328 | 0.1172 to 0.1419 | 0 / 0 |
| | 4 | 5 | -0.0482 | -0.0609 | -0.0393 | 0.0074 | 0.1312 | 0.1244 to 0.1347 | 0 / 0 |
| | 5 | 1 | -0.0483 | | | | 0.1299 | | 0 / 0 |

**Top-10, the scorer's rule (secondary; the empty-group rule cannot change it)**

| Contrast | Size | Mean point | Min | Max | SD | Mean width | Above / below 0 |
|---|---:|---:|---:|---:|---:|---:|---|
| minus B3-behaviour | 1 | +0.1020 | +0.0510 | +0.1526 | 0.0386 | 0.1918 | 4 of 5 / 0 |
| | 2 | +0.1028 | +0.0666 | +0.1386 | 0.0219 | 0.1676 | 9 of 10 / 0 |
| | 3 | +0.1044 | +0.0754 | +0.1293 | 0.0147 | 0.1589 | 9 of 10 / 0 |
| | 4 | +0.1054 | +0.0945 | +0.1160 | 0.0092 | 0.1523 | 4 of 5 / 0 |
| | 5 | +0.1061 | | | | 0.1401 | 1 of 1 / 0 |
| minus B3-infraction | 1 | +0.0916 | +0.0098 | +0.1415 | 0.0473 | 0.2025 | 4 of 5 / 0 |
| | 2 | +0.0905 | +0.0500 | +0.1263 | 0.0254 | 0.1732 | 5 of 10 / 0 |
| | 3 | +0.0918 | +0.0625 | +0.1209 | 0.0167 | 0.1642 | 7 of 10 / 0 |
| | 4 | +0.0923 | +0.0793 | +0.1079 | 0.0102 | 0.1573 | 4 of 5 / 0 |
| | 5 | +0.0921 | | | | 0.1454 | 1 of 1 / 0 |
| minus m23 | 1 | +0.0140 | -0.0207 | +0.0560 | 0.0295 | 0.2741 | 0 / 0 |
| | 2 | +0.0224 | -0.0062 | +0.0633 | 0.0189 | 0.2319 | 0 / 0 |
| | 3 | +0.0270 | +0.0033 | +0.0455 | 0.0145 | 0.2223 | 0 / 0 |
| | 4 | +0.0278 | +0.0145 | +0.0393 | 0.0086 | 0.2136 | 0 / 0 |
| | 5 | +0.0274 | | | | 0.2043 | 0 / 0 |

**Against the five-seed point, by the protocol's fixed words.** Under the scorer's rule, the five-seed point is *inside the spread*
at sizes 1 to 4 for all three contrasts on both metrics. Every size's mean is *centred on the five-seed point*, with one
exception: top-10 minus m23 at size 1, where the mean is below it by 0.013. For the primary contrast, 3 of 5, 6 of 10, 6 of 10
and 3 of 5 points lie below the five-seed point at sizes 1 to 4.

## Width against size

| Contrast | Metric | Slope, per-size means (primary) | Slope, all 31 (check) | Five-seed / one-seed width | Word |
|---|---|---:|---:|---:|---|
| minus B3-behaviour | rank-averaged | -0.188 | -0.184 | 0.714 | shrinks slower than 1/sqrt(seeds) |
| minus B3-infraction | rank-averaged | -0.223 | -0.229 | 0.697 | shrinks slower |
| minus m23 | rank-averaged | -0.169 | -0.181 | 0.763 | shrinks slower |
| minus B3-behaviour | top-10 | -0.183 | -0.171 | 0.730 | shrinks slower |
| minus B3-infraction | top-10 | -0.194 | -0.184 | 0.718 | shrinks slower |
| minus m23 | top-10 | -0.176 | -0.172 | 0.745 | shrinks slower |

Under the dropped rule, the two rank-averaged B3 slopes are -0.194 and -0.227 (checks -0.189 and -0.231), with the same word.
In every cell the primary fit and the check fit give the same word. 1/sqrt(seeds) would give a slope of -0.5 and a width ratio
of 0.447.

What this probably means (an inference, not measured here): the bootstrap resamples the same pairs at every size (100, or 99 on
the seven subsets drawn only from seeds 28 to 30), and a pair's seed copies are drawn together, so more seeds mostly average out
spread inside a pair. They do not add pairs. At the fitted slope, doubling the seeds to ten would narrow the primary interval by
about 12% (2^-0.19). That is an extrapolation beyond five seeds, which nothing here tests.

## The empty-group rule (secondary)

No interval word changes for any subset, contrast or metric. The largest point differences between the two rules are 0.0099
(minus B3-behaviour) and 0.0022 (minus B3-infraction). They are 0 for m23, which never has an emptied group, and 0 for top-10.
Top-10 cannot change because no run has more than 10 groups, so an emptied group with Jaccard 0 changes no best match.

Under the dropped rule, the primary contrast's means per size are +0.009, +0.009, +0.013, +0.017 and +0.021. The five-seed
point is still inside the spread at every size (3, 7, 6 and 3 points below it), but the one- and two-seed means are *below by*
0.012 and 0.011.

| Seeds | Dropped: minus B3-behaviour | Dropped: minus B3-infraction | Top-10: minus B3-behaviour | Top-10: minus B3-infraction | Top-10: minus m23 |
|---|---|---|---|---|---|
| 27 | -0.018 [-0.081, +0.066] | -0.039 [-0.099, +0.036] | +0.051 [-0.008, +0.198] | +0.010 [-0.063, +0.159] | -0.021 [-0.132, +0.162] |
| 28 | +0.040 [-0.024, +0.107] | +0.029 [-0.018, +0.090] | +0.137 [+0.046, +0.258] | +0.133 [+0.040, +0.256] | +0.024 [-0.072, +0.180] |
| 29 | +0.032 [-0.023, +0.097] | +0.029 [-0.023, +0.093] | +0.153 [+0.073, +0.275] | +0.142 [+0.055, +0.259] | +0.056 [-0.055, +0.192] |
| 30 | -0.006 [-0.054, +0.054] | -0.007 [-0.046, +0.044] | +0.100 [+0.039, +0.212] | +0.097 [+0.019, +0.215] | -0.018 [-0.140, +0.144] |
| 31 | -0.002 [-0.058, +0.065] | +0.010 [-0.027, +0.061] | +0.069 [+0.005, +0.170] | +0.077 [+0.015, +0.190] | +0.030 [-0.112, +0.182] |
| 27 + 28 | +0.019 [-0.054, +0.088] | -0.002 [-0.057, +0.054] | +0.102 [+0.005, +0.216] | +0.083 [-0.022, +0.196] | +0.020 [-0.084, +0.151] |
| 27 + 29 | +0.000 [-0.041, +0.061] | -0.011 [-0.055, +0.045] | +0.098 [+0.029, +0.206] | +0.072 [-0.006, +0.181] | +0.028 [-0.090, +0.147] |
| 27 + 30 | -0.017 [-0.055, +0.044] | -0.026 [-0.066, +0.025] | +0.074 [+0.021, +0.193] | +0.054 [-0.006, +0.171] | -0.006 [-0.115, +0.141] |
| 27 + 31 | -0.015 [-0.052, +0.041] | -0.019 [-0.056, +0.029] | +0.067 [+0.004, +0.160] | +0.050 [-0.015, +0.143] | +0.017 [-0.110, +0.142] |
| 28 + 29 | +0.033 [-0.033, +0.086] | +0.018 [-0.025, +0.064] | +0.139 [+0.033, +0.220] | +0.126 [+0.017, +0.206] | +0.032 [-0.061, +0.141] |
| 28 + 30 | +0.028 [-0.014, +0.076] | +0.012 [-0.024, +0.053] | +0.120 [+0.058, +0.216] | +0.118 [+0.049, +0.209] | -0.005 [-0.101, +0.127] |
| 28 + 31 | +0.028 [-0.054, +0.073] | +0.014 [-0.031, +0.048] | +0.102 [-0.001, +0.172] | +0.095 [-0.008, +0.170] | +0.035 [-0.081, +0.146] |
| 29 + 30 | +0.010 [-0.029, +0.057] | +0.005 [-0.033, +0.048] | +0.127 [+0.054, +0.211] | +0.115 [+0.040, +0.201] | +0.019 [-0.087, +0.130] |
| 29 + 31 | +0.014 [-0.027, +0.057] | +0.014 [-0.027, +0.052] | +0.116 [+0.051, +0.196] | +0.108 [+0.038, +0.192] | +0.063 [-0.060, +0.168] |
| 30 + 31 | -0.006 [-0.041, +0.038] | -0.002 [-0.037, +0.036] | +0.084 [+0.027, +0.166] | +0.084 [+0.024, +0.175] | +0.021 [-0.108, +0.132] |
| 27 + 28 + 29 | +0.023 [-0.056, +0.080] | +0.002 [-0.047, +0.050] | +0.118 [+0.007, +0.208] | +0.097 [-0.018, +0.186] | +0.028 [-0.077, +0.141] |
| 27 + 28 + 30 | +0.019 [-0.029, +0.072] | -0.002 [-0.043, +0.041] | +0.103 [+0.032, +0.202] | +0.090 [+0.016, +0.190] | +0.003 [-0.100, +0.131] |
| 27 + 28 + 31 | +0.016 [-0.066, +0.068] | -0.002 [-0.048, +0.038] | +0.091 [-0.015, +0.169] | +0.077 [-0.028, +0.155] | +0.036 [-0.076, +0.139] |
| 27 + 29 + 30 | -0.004 [-0.040, +0.050] | -0.013 [-0.049, +0.035] | +0.099 [+0.035, +0.195] | +0.079 [+0.009, +0.174] | +0.012 [-0.096, +0.128] |
| 27 + 29 + 31 | -0.002 [-0.038, +0.046] | -0.007 [-0.047, +0.033] | +0.095 [+0.026, +0.171] | +0.078 [+0.004, +0.157] | +0.045 [-0.077, +0.144] |
| 27 + 30 + 31 | -0.012 [-0.046, +0.036] | -0.016 [-0.051, +0.023] | +0.075 [+0.019, +0.161] | +0.063 [+0.003, +0.149] | +0.019 [-0.098, +0.127] |
| 28 + 29 + 30 | +0.029 [-0.012, +0.073] | +0.011 [-0.026, +0.048] | +0.129 [+0.057, +0.206] | +0.121 [+0.044, +0.196] | +0.014 [-0.081, +0.127] |
| 28 + 29 + 31 | +0.030 [-0.053, +0.068] | +0.014 [-0.029, +0.048] | +0.118 [+0.005, +0.181] | +0.108 [-0.006, +0.174] | +0.045 [-0.083, +0.142] |
| 28 + 30 + 31 | +0.025 [-0.023, +0.064] | +0.010 [-0.029, +0.041] | +0.105 [+0.042, +0.172] | +0.103 [+0.033, +0.174] | +0.023 [-0.105, +0.123] |
| 29 + 30 + 31 | +0.005 [-0.030, +0.044] | +0.004 [-0.033, +0.038] | +0.110 [+0.047, +0.180] | +0.102 [+0.034, +0.178] | +0.044 [-0.094, +0.135] |
| 27 + 28 + 29 + 30 | +0.023 [-0.026, +0.071] | +0.001 [-0.039, +0.042] | +0.115 [+0.037, +0.201] | +0.099 [+0.019, +0.186] | +0.014 [-0.086, +0.126] |
| 27 + 28 + 29 + 31 | +0.020 [-0.067, +0.066] | +0.000 [-0.043, +0.041] | +0.106 [-0.010, +0.175] | +0.090 [-0.025, +0.164] | +0.039 [-0.068, +0.137] |
| 27 + 28 + 30 + 31 | +0.018 [-0.031, +0.062] | -0.002 [-0.042, +0.034] | +0.096 [+0.027, +0.173] | +0.085 [+0.012, +0.161] | +0.022 [-0.082, +0.127] |
| 27 + 29 + 30 + 31 | -0.003 [-0.038, +0.041] | -0.009 [-0.045, +0.028] | +0.095 [+0.031, +0.170] | +0.079 [+0.011, +0.155] | +0.032 [-0.082, +0.130] |
| 28 + 29 + 30 + 31 | +0.026 [-0.020, +0.064] | +0.009 [-0.029, +0.042] | +0.116 [+0.048, +0.177] | +0.108 [+0.035, +0.173] | +0.030 [-0.105, +0.124] |
| 27 + 28 + 29 + 30 + 31 | +0.021 [-0.027, +0.062] | -0.000 [-0.038, +0.036] | +0.106 [+0.033, +0.174] | +0.092 [+0.016, +0.162] | +0.027 [-0.078, +0.126] |

## Plain reading against D46

- D46 scored sizes 4 and 1, and D52 reproduces both exactly (the gate). D46 found that "no single seed carries the five-seed
  lead". D52 extends that: no subset of any size puts the lead above 0 (all 31 intervals include 0), and the five-seed point sits
  inside the range of every smaller size.
- D46's largest drop came from leaving out seed 28. The tables show the same seed from the other side. At three seeds, the six
  subsets that contain seed 28 have the six highest leads (+0.017 to +0.030), and the four without it have +0.013 at most. At
  two seeds, the three highest leads all contain seed 28. This is read off the table and is not one of the protocol's fixed
  descriptions. It describes arithmetic on fixed groups, not a cause.
- D46 scored B3-behaviour only. D52 adds that the tie with B3-infraction and the deficit against m23 do not depend on the number
  of seeds.
- There are now three readings of "groups stay as on the pool" for a seed subset. Code audit r38 scored a third one, keeping the
  pool's first 10 groups in place with the emptied ones weighing 0. For single seeds it gives +0.001, +0.043, +0.045, +0.017 and
  +0.017 (`results/h21/code-audit-20261224-r38.md`, not recomputed here). On each of the five single seeds, r38's reading gives
  the highest lead, the scorer's rule the middle one and the dropped rule the lowest. For seed 27 these are +0.001, -0.009 and
  -0.018.

## What this cannot show

- The groups were fit on all five seeds, including the routes that each subset scores, and they also saw routes the subset does
  not hold. A subset score is not the score a pool of that size would get with groups fit on its own routes (D46's ladder showed
  the difference can be large on seeds 30 + 31).
- The 31 subsets overlap and share the same pairs, so they are not independent. The spread at one size is not a sampling
  distribution, and neither fit has a valid interval.
- Within a size, the subsets also differ in GPU type and in lost routes (seed 30 lost 8, seed 31 lost 18), so seed count is not
  separated from those differences.
- Only SimLingo and round 1 were scored. The test pools, the other models and round 2 are not covered.

## Deviations and slips

- **The brief's empty-group rule.** The brief described the rule as "empty groups dropped, as D46 does", but D46's code keeps one
  emptied group in place. The protocol named both rules before any number existed and made D46's rule primary, because only that
  rule can pass the gate.
- **Appendix E of the NeurIPS mock paper.** Its H28 paragraph says the scorer "skip[s] behaviour's groups that a seed cut leaves
  empty or equal to an earlier group". That holds for groups equal to an earlier group and for every emptied group after the
  first. The first emptied group keeps its place (on seed 27, B3-behaviour's kept groups are 56, 5, 0, 51, 5 and 30 routes). The
  numbers printed there are unaffected. This is for the next review; the paper was not edited.
- The protocol estimated under 5 minutes, and the run took 6 seconds.

## Proposed lines (not applied)

- **`research/findings.md`, item 1**, after the D50 sentence:
  > Post hoc and descriptive (D52, protocol 273598c3, measured, `results/h21/d52-h28-seed-count/report.md`; recounted by code
  > audit r45, `results/h21/code-audit-20261225-r45.md`): scored on all 31 subsets of the five fresh seeds with the five-seed
  > groups and units, caption minus B3-behaviour includes 0 on every subset. Its mean per size is +0.014 to +0.021 when a group
  > that a seed cut empties keeps its place, as the scorer does, and +0.009 to +0.021 when such groups are dropped. The
  > five-seed point lies inside every smaller size's range under both. The interval narrows more slowly than 1/sqrt(seeds) (mean
  > width 0.124 on one seed, 0.089 on five; log-log slope -0.19). The protocol guessed this because the same pairs are resampled
  > at every size, but that reason is not tested. Caption minus B3-infraction stays near 0 and minus m23 near -0.048 at every
  > size.
- **Appendix E of `docs/mock-paper/neurips/main.tex`**, in the H28 paragraph after the D50 sentences:
  > Post hoc (D52), scored on all 31 subsets of the five seeds with the five-seed groups, every interval of caption minus
  > behaviour includes 0; the mean lead per size is $+0.014$ to $+0.021$, and the mean width falls from 0.124 on one seed to
  > 0.089 on five, more slowly than $1/\sqrt{\text{seeds}}$ (slope $-0.19$ on log scales), where the bootstrap resamples the same
  > pairs at every size.

  The post hoc count printed in the paper would change with it. That is for the reviewer who applies the line. Since review r57
  printed D51, the line goes after D51's sentences, "D46 to D51 name six checks" becomes "D46 to D52 name seven checks", and the
  count goes from 51 to 52 at its five places (code audit r45). Consistency r16 put the findings line, with r45's changes, in
  `research/findings.md`.

## Commands

```bash
PYTHONPATH=src /opt/miniconda3/bin/python results/h21/d52-h28-seed-count/run.py | tee results/h21/d52-h28-seed-count/run.log
PYTHONPATH=src /opt/miniconda3/bin/python -m pytest -q tests/test_d52_h28_seed_count.py
/opt/miniconda3/bin/python scripts/check_sealed_imports.py
```

## Corrections (W1, 2026-12-26)

Wording only. No number in `results.json` changed, and nothing was rerun. Each fix is code audit r45's, part (4), and each
number was read again from the stored file named.

- The empty-group rule: the dropped rule's two-seed mean is +0.009, not +0.010. `results.json`
  `readings.empty_dropped:rank_averaged:B3_behaviour.per_size.2.mean_point` = 0.009457.
- Answer 5: dropping B3-behaviour's emptied fourth group moves 3 to 6 later kept groups up a place, not always six (3 groups
  on 3 subsets, 4 on 8 and 6 on 4 of the 15 without seed 28). `code-audit-20261225-r45/score.json`
  `audit_facts.b3_behaviour_first_emptied.*.moved_up_if_dropped`. On seed 27 it is 3, as this report's own example (kept
  groups 56, 5, 0, 51, 5 and 30) shows.
- Width against size, the findings line and the Appendix E text: "the same pairs" replaces "the same 100 pairs". Seven
  subsets hold 99 pairs. `results.json` `subsets.*.pairs` is 99 on 28, 29, 30, 28 + 29, 28 + 30, 29 + 30 and 28 + 29 + 30.
  The missing pair is `f2d-59` (r45 `audit_facts.missing_pairs`; checked again in
  `results/savio/f2d-h27/res-s27-31all/`, where seeds 28, 29 and 30 have no scored `f2d-59` route).
- Plain reading against D46: "puts the lead above 0" replaces "carries", because an interval that includes 0 does not show
  that a subset fails to carry the lead. `subsets.*.scorer.rank_averaged.minus.B3_behaviour.word` is "includes 0" on all 31.
- Gate: the test checks rank-averaged points and contrast points, not intervals (`tests/test_d52_h28_seed_count.py`,
  `test_one_subset_by_hand`).
- Findings line: it names the empty-group rule its means depend on (+0.014 to +0.021 under the scorer's rule, +0.009 to
  +0.021 dropped; `readings.*:rank_averaged:B3_behaviour.per_size`), and it gives the slow narrowing's reason as the
  protocol's guess (`protocol.md:113`), not a cause.
- Not applied: r45's placement and count changes for `main.tex`. Review r58 already printed D52 with "the same pairs".
