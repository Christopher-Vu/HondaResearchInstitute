# H27 seed pairs: m23's rise comes with seed 29, not with a third seed (descriptive)

**Post hoc, descriptive.** Protocol: `protocol.md` (bddef9c), with two amendments committed before any interval
existed (34a26e8, rule order; c14eed3, pairing on shared pairs). Code: `run.py` (5cb5823, a2cf00e). Outputs:
`results.json`, `run.log`. Every number below is **measured** by that run unless it is marked "recorded". Nothing
here changes H27's locked `no_conclusion`, and no method was chosen, changed or tuned.

## Answer

- **By the protocol's rule, m23 reads "seed 29" on its primary units and on U4, so the answer is clear in the
  protocol's sense.** Both two-seed pools that hold seed 29 score m23 about as high as the three-seed pool: 2.79
  (seeds 27 + 29) and 2.66 (28 + 29), against 2.78 (27 to 29) and 1.27 (27 + 28). Both paired differences against
  27 + 28 have intervals wholly above 0: +1.52 [+0.31, +2.24] and +1.39 [+0.38, +1.78].
- **A third seed adds nothing clear once seed 29 is in the pool.** Three seeds minus 27 + 29 is −0.01
  [−0.62, +0.63], and three seeds minus 28 + 29 is +0.11 [−0.17, +0.48].
- **The same holds with the units fixed.** On U4, the four units every pool shares, m23 is 3.29 (27 + 29) and 2.66
  (28 + 29) against 1.35 (27 + 28); the paired differences are +1.93 [+0.46, +2.75] and +1.31 [+0.28, +1.69].
- **The pattern belongs to m23, not to the seeds' outcomes in general.** B3-infraction (a fixed rule, with no
  fitting and no search) shows no seed-29 rise: +0.19 [−0.20, +0.42] and −0.06 [−0.38, +0.30] against 27 + 28. Its
  rule label "not seed 29 alone" comes only from its two points falling on either side of m23's midpoint M = 2.02
  (2.08 and 1.82).

With three seeds, "seed 29 raises m23" and "seeds 27 and 28 together are low for m23" describe the same
observation, because 27 + 28 is the only pool without seed 29. The data cannot tell them apart.

## Gates and checks

- **Both gates passed.** The 27 + 28 pool rebuilt from the three-seed data gives 393 routes, 126 failing and the 7
  primary units of `results/h27/read.json`, with the floor and all four ratios within 0.002. The three-seed pool
  gives 589 routes, 188 failing and the 5 units of `read3.json`, also within 0.002. The two U4 cells that repeat
  `results/h27/fixed-units/results.json` match it within 0.002.
- **Every rebuilt row's axes equal the committed ones** (`results/h27/axes` for 27 + 28, `axes3` for 27 to 29).
- **The run reproduces.** A rerun at the merged branch head gave a `results.json` identical byte for byte to the
  saved output of the earlier run. A later session recomputed the 27 + 29 pool alone on both unit sets with the
  committed `run.py` and matched every point, median and interval in `results.json` exactly (largest gap 0.0).
- **Pairs.** Pair f2d-59 has no outcome on seeds 28 and 29 (startup crashes), so 28 + 29 holds 99 pairs and the
  other pools hold 100. The three differences with 28 + 29 are drawn on the 99 shared pairs (amendment 2). Dropping
  f2d-59's two seed-27 routes changes no point (gap 0.000 on every row and unit set): f2d-59 is a RightOfWay pair,
  and RightOfWay is not a scored unit in any pool.

## Ratios to the floor

Each cell gives the point (the full pool), then the bootstrap median, then the 2.5th to 97.5th percentile over
2,000 pair-bootstrap draws. Axes and units are fixed; the floor is recomputed in every draw.

**Primary units** (each pool admits its own):

| Row | 27 + 28 | 27 + 29 | 28 + 29 | 27 + 28 + 29 |
|---|---|---|---|---|
| m23 | 1.27, med 1.08 [0.80, 1.41] | 2.79, med 2.29 [1.36, 3.35] | 2.66, med 2.22 [1.48, 2.86] | 2.78, med 2.39 [1.51, 3.13] |
| m40 | 1.38, med 1.17 [0.72, 1.67] | 1.59, med 1.30 [0.64, 2.26] | 1.33, med 1.11 [0.69, 1.98] | 2.00, med 1.73 [1.08, 2.94] |
| B3-infraction | 1.89, med 1.61 [1.28, 2.05] | 2.08, med 1.71 [1.27, 2.23] | 1.82, med 1.56 [1.11, 2.18] | 2.11, med 1.86 [1.37, 2.51] |
| B3-behaviour | 1.19, med 1.06 [0.79, 1.68] | 1.19, med 0.97 [0.68, 1.41] | 1.50, med 1.28 [0.86, 2.04] | 1.77, med 1.55 [1.00, 2.75] |
| Floor | 0.098, med 0.123 [0.105, 0.143] | 0.099, med 0.123 [0.097, 0.149] | 0.101, med 0.126 [0.099, 0.151] | 0.084, med 0.101 [0.080, 0.123] |
| Routes, failing | 393, 126 | 395, 123 | 390, 127 | 589, 188 |
| Units | 7 | 5 | 4 | 5 |

The units are: 27 + 28, Animals, BadParking, ConstructionPedestrian, ConstructionPermutations, CustomObstacles,
FullyBlocked and PedestriansOnRoad; 27 + 29, Animals, BadParking, CustomObstacles, FullyBlocked and
PedestriansOnRoad; 28 + 29, the U4 set; 27 to 29, U4 and RightConstruction.

**U4** (BadParking, CustomObstacles, FullyBlocked, PedestriansOnRoad). The 28 + 29 column equals its primary
column, because that pool's primary units are U4.

| Row | 27 + 28 | 27 + 29 | 28 + 29 | 27 + 28 + 29 |
|---|---|---|---|---|
| m23 | 1.35, med 1.16 [0.81, 1.63] | 3.29, med 2.68 [1.53, 4.04] | 2.66, med 2.22 [1.48, 2.86] | 2.92, med 2.50 [1.49, 3.39] |
| m40 | 1.67, med 1.47 [0.71, 2.34] | 1.81, med 1.49 [0.68, 2.70] | 1.33, med 1.11 [0.69, 1.98] | 2.08, med 1.82 [1.09, 3.22] |
| B3-infraction | 2.10, med 1.76 [1.28, 2.50] | 2.11, med 1.74 [1.21, 2.37] | 1.82, med 1.56 [1.11, 2.18] | 2.23, med 1.96 [1.42, 2.74] |
| B3-behaviour | 1.34, med 1.16 [0.76, 2.30] | 1.30, med 1.04 [0.69, 1.57] | 1.50, med 1.28 [0.86, 2.04] | 1.72, med 1.51 [1.00, 2.98] |
| Floor | 0.100, med 0.125 [0.099, 0.152] | 0.101, med 0.125 [0.096, 0.153] | 0.101, med 0.126 [0.099, 0.151] | 0.089, med 0.107 [0.084, 0.128] |

## Paired differences

Draw b gives both pools the same pair counts, so each cell is the per-draw difference: point, median, 2.5th to
97.5th percentile. Columns with 28 + 29 use the 99 shared pairs.

**Primary units:**

| Row | 27+29 − 27+28 | 28+29 − 27+28 | 27-29 − 27+29 | 27-29 − 28+29 | 27+29 − 28+29 |
|---|---|---|---|---|---|
| m23 | +1.52, med +1.20 [+0.31, +2.24] | +1.39, med +1.15 [+0.38, +1.78] | −0.01, med +0.10 [−0.62, +0.63] | +0.11, med +0.17 [−0.17, +0.48] | +0.13, med +0.05 [−0.51, +0.90] |
| m40 | +0.21, med +0.17 [−0.56, +0.89] | −0.05, med +0.02 [−0.70, +0.64] | +0.41, med +0.46 [+0.07, +0.96] | +0.67, med +0.59 [+0.04, +1.40] | +0.26, med +0.12 [−0.36, +0.85] |
| B3-infraction | +0.19, med +0.09 [−0.20, +0.42] | −0.06, med −0.04 [−0.38, +0.30] | +0.03, med +0.15 [−0.16, +0.53] | +0.29, med +0.28 [+0.06, +0.52] | +0.26, med +0.14 [−0.20, +0.47] |
| B3-behaviour | +0.01, med −0.07 [−0.60, +0.18] | +0.31, med +0.24 [−0.13, +0.60] | +0.58, med +0.54 [+0.14, +1.65] | +0.27, med +0.24 [−0.07, +0.76] | −0.31, med −0.31 [−0.88, +0.08] |

**U4:**

| Row | 27+29 − 27+28 | 28+29 − 27+28 | 27-29 − 27+29 | 27-29 − 28+29 | 27+29 − 28+29 |
|---|---|---|---|---|---|
| m23 | +1.93, med +1.53 [+0.46, +2.75] | +1.31, med +1.06 [+0.28, +1.69] | −0.37, med −0.18 [−0.99, +0.35] | +0.25, med +0.29 [−0.07, +0.66] | +0.62, med +0.46 [−0.25, +1.52] |
| m40 | +0.13, med +0.10 [−0.99, +0.91] | −0.35, med −0.23 [−1.25, +0.38] | +0.28, med +0.37 [−0.05, +0.91] | +0.76, med +0.67 [+0.08, +1.63] | +0.48, med +0.29 [−0.25, +1.18] |
| B3-infraction | +0.01, med −0.03 [−0.41, +0.28] | −0.28, med −0.20 [−0.49, +0.04] | +0.13, med +0.22 [+0.02, +0.52] | +0.41, med +0.39 [+0.21, +0.61] | +0.28, med +0.17 [−0.14, +0.50] |
| B3-behaviour | −0.04, med −0.07 [−1.12, +0.16] | +0.16, med +0.12 [−0.30, +0.47] | +0.42, med +0.43 [+0.15, +1.88] | +0.22, med +0.21 [+0.02, +0.62] | −0.20, med −0.24 [−0.78, +0.18] |

## Readings under the protocol's rules

| Row | Primary | U4 |
|---|---|---|
| m23 | seed 29 | seed 29 |
| m40 | pool size | no clear answer |
| B3-infraction | not seed 29 alone | not seed 29 alone |
| B3-behaviour | no clear answer | pool size |

I checked each label by hand against the tables, in the amended order (both, seed 29, pool size, not seed 29 alone,
no clear answer). For m23, "both" fails because three seeds minus 27 + 29 crosses 0. "Seed 29" holds because both
seed-29 points are at or above 2.02 and both differences against 27 + 28 are wholly above 0.

## What the numbers say beyond the labels

- **m23's rise between two-seed pools is a rise in its score, not a fall in the floor.** The three two-seed floors
  are 0.098, 0.099 and 0.101. The three-seed floor is lower (0.084), and that lower floor lifts every row's ratio on
  three seeds. A pool with more failing routes has a lower random floor, as `results/h21/floor-ratio-ci/report.md`
  found for resampled pools.
- **The controls rise with the third seed, not with seed 29.** m40, B3-infraction and B3-behaviour have at least one
  three-seed difference wholly above 0, and no difference against 27 + 28 is wholly above 0. Part of their three-seed
  rise can come from the lower floor. m23 shows the opposite pattern.
- **Seed 28 alone does not pull m23 down.** Seeds 28 and 29 drove on A5000 GPUs and seed 27 on A40s (Savio job
  records, `sacct` AllocTRES, read 2026-12-14; this line said seed 29 drove on A40s until then). 28 + 29, the pair with
  only A5000 seeds, is high (2.66), so A5000 seeds are not enough to give a low pool. Only the pair without seed 29 is low.
- **The two seed-29 pools agree.** 27 + 29 minus 28 + 29 is +0.13 [−0.51, +0.90] on primary units and +0.62
  [−0.25, +1.52] on U4.
- **The swing between fresh two-seed pools is wide.** m23 ranges from 1.27 to 2.79 across them. The H27 report
  (recorded) gives m23 on the three in-sample two-seed H21b pools as 2.00, 1.64 and 1.86, a narrower range. Those
  are dev seeds, so the comparison is loose.

## Limits

- **Three pools, one model, descriptive.** Each two two-seed pools share a seed, so the three are not independent.
  All are SimLingo on one route set. No multiplicity correction; no claim rides on these intervals.
- **Post hoc.** Seed 29's outcomes and both H27 reads were known before the protocol was written.
- **Seed 29 or "27 + 28 low".** With three seeds these cannot be told apart (see the Answer).
- **Intervals lean low.** Axes are fixed inside the bootstrap, so fit noise is left out, and every bootstrap median
  is below its point (for m23, by 0.19 to 0.61). The paired-difference medians for m23 are also below their points
  (+1.20 against +1.52, +1.15 against +1.39), so sharing draws did not remove that bias here. The lower ends of
  both m23 differences against 27 + 28 are still above 0.
- **Units differ by pool on the primary read** (7, 5, 4 and 5 units). U4 holds them fixed and gives the same m23
  reading.
- **M = 2.02 is m23's midpoint**, and the protocol applies it to every row. For the controls, whose points sit near
  2, the rule labels depend on that threshold more than on the data; read the controls from the paired differences.
- **Seed 28 and GPU type** cannot be told apart, as in every H27 read.
