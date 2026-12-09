# Floor-ratio intervals on H21b's two-seed pools (result)

**Post hoc, descriptive.** Protocol: `protocol.md` (02b39b4), committed before any number existed. Code: `run.py`.
Outputs: `ratios.json`, `run.log`. Every number below is **measured** by that run unless it is marked otherwise. This
is a rescore of logged rows, not a try: the `VARIANTS.md` count does not change. It cannot change H27's locked
`no_conclusion`, and nothing here is significant or a finding.

## Answer

- **Q1. H27's m23 is inside the selection-free pool's resampling range.** H27's m23 point, 1.27 (from
  `floor-ratio-ci/report.md`, not recomputed), is above no24's m23 2.5th percentile, 1.02. The bias-matched check
  agrees: H27's bootstrap median, 1.08, is also above 1.02, though only just. So on these intervals, H27's m23 is not
  below what a selection-free two-seed SimLingo pool can give.
- **Q2. The gap between no24 and the two pools that contain seed 24 is inside noise for m23 and m40.** no24's m23
  point (2.00) is below no25's 97.5th percentile (2.06), and the paired differences cross 0: no24 − no25 +0.36
  [−0.20, +0.99], no24 − no26 +0.13 [−0.35, +0.79]. m40 reads the same.
- **The controls do not single out the finalists.** The only row that passes the primary Q2 rule is B3-infraction, a
  fixed rule that no search touched. That pass comes from the low bias of the fixed-axes bootstrap, not from a real
  gap: B3-infraction's 97.5th percentiles sit at or just above their points (2.02 against 2.00, 2.10 against 2.08), and
  its paired differences both cross 0. So the primary Q2 rule is lenient for rows with a tight interval, and the paired
  check is the more reliable of the two here. Neither one shows a selection-specific gap.

## Pools and rows

Every pool holds the same 100 Fail2Drive pairs under two SimLingo seeds. Each row is built once on the pool's own
routes, then held fixed across draws. m23, m40 and j09 are refit (activation or frame-sequence clustering).
B3-behaviour is rebuilt (Ward clustering of logged features). B3-infraction is rebuilt by a fixed rule with no
fitting. The floor is recomputed in every draw. Cells: point (the full pool), bootstrap median, and 2.5th to 97.5th
percentile over 2,000 pair-bootstrap draws.

| Pool | Failing / routes | Units | m23 | m40 | j09 | B3-behaviour | B3-infraction | Floor |
|---|---|---:|---|---|---|---|---|---|
| no24 (25+26) | 122 / 393 | 6 | 2.00, 1.71 [1.02, 2.55] | 1.95, 1.70 [1.02, 2.51] | 1.60, 1.43 [1.12, 1.73] | 1.44, 1.23 [0.84, 1.59] | 2.18, 1.78 [1.41, 2.21] | 0.102, 0.125 [0.102, 0.148] |
| no25 (24+26) | 118 / 395 | 7 | 1.64, 1.33 [0.79, 2.06] | 1.65, 1.37 [0.79, 2.20] | 1.60, 1.36 [1.03, 1.70] | 1.17, 1.01 [0.65, 1.41] | 2.00, 1.63 [1.29, 2.02] | 0.099, 0.124 [0.104, 0.146] |
| no26 (24+25) | 108 / 398 | 6 | 1.86, 1.52 [0.93, 2.19] | 1.90, 1.53 [0.91, 2.27] | 1.77, 1.50 [1.17, 1.84] | 1.51, 1.22 [0.78, 1.61] | 2.08, 1.68 [1.30, 2.10] | 0.105, 0.130 [0.104, 0.156] |
| H27 (27+28), from `floor-ratio-ci` | 126 / 393 | 7 | 1.27, 1.08 [0.80, 1.41] | | | | | |

**Paired differences** (the same pair draws in every pool; point, median, 95% interval):

| Row | no24 − no25 | no24 − no26 |
|---|---|---|
| m23 | +0.36, +0.36 [−0.20, +0.99] | +0.13, +0.18 [−0.35, +0.79] |
| m40 | +0.30, +0.31 [−0.34, +0.99] | +0.05, +0.14 [−0.36, +0.77] |
| j09 | −0.00, +0.06 [−0.18, +0.33] | −0.18, −0.07 [−0.33, +0.18] |
| B3-behaviour | +0.26, +0.21 [−0.06, +0.50] | −0.07, +0.01 [−0.30, +0.31] |
| B3-infraction | +0.18, +0.16 [−0.09, +0.40] | +0.11, +0.10 [−0.17, +0.37] |

## Checks

- **The points reproduce `in-sample-reference.json`.** For all three pools, the routes, failing counts, primary units,
  floors and all five ratios match to 1e-6. The run stops if they do not.
- **The rebuilt axes equal the committed ones.** For every pool and row, the axes that `run.py` builds are the same
  route groups as `results/h21/robust-h21b/<pool>/axes/`.
- **The draws are paired.** All three pools hold the same 100 pairs, so draw b gives the same pair counts in each pool.

## Limits

- **The intervals are biased low,** as `floor-ratio-ci` found: every bootstrap median is 0.16 to 0.40 below its point,
  because a resampled pool has fewer distinct failing routes and so a higher random floor (floor medians 0.124 to
  0.130 against points 0.099 to 0.105). Fixed axes also leave out fit noise. Q1's primary rule compares an unbiased
  point with a biased-low percentile, which makes "inside" easier to reach. The bias-matched check removes that
  asymmetry and gives the same answer, but with a margin of only 0.06.
- **H27 is compared through its committed summary only.** H27's per-draw values were not read, so no paired H27 − no24
  difference exists. H27's draws would share pair counts with these pools, because they use the same 100 pairs and the
  same bootstrap seed.
- **no24 is outside the finalists' selection, not outside everyone's view.** Whether anyone read the outcomes of seeds
  25 and 26 before the freeze is **unverified** (review r6, concern 42). When j09 was built is not checked.
- **The pools overlap.** no24 shares seed 26 with no25 and seed 25 with no26. The primary Q2 rule ignores this; the
  paired check uses it.
- **The unit sets differ.** no25 admits a seventh unit, F2D_ConstructionPedestrian, which no24 and no26 do not;
  H27 also has 7 units. So no25's lower m23 is not a like-for-like comparison with no24.
- **No multiplicity correction.** These are descriptive intervals.

Command: `PYTHONPATH=src /opt/miniconda3/bin/python results/h21/two-seed-floor/run.py`
