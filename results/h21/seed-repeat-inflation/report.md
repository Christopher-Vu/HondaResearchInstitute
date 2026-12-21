# Seed-repeat inflation on H21b and H27 (report)

**Post hoc, exploratory, descriptive.** This follows `protocol.md` in this folder, committed (edc3999) before any
number below was computed. Code: `run.py` and `test_run.py` (5663c3f). Outputs: `seed-repeat.json`, `run.log`, and
`check.py`, which recounts the headline numbers without importing `run.py` (ebfae39). These are rescores of stored
axes: nothing was refit, nothing was tuned on H27, and the `VARIANTS.md` count stays 283. H27's locked reading stays
`no_conclusion`. Dev data only. Every number is **measured** by `run.py` unless marked "recorded" (copied from an
earlier file, which the gate reproduced) or "post hoc" (worked out after the numbers were seen).

## Answer

- **Seed copies are in every row and in the units themselves, so they are not special to m23.** On H21b, every
  row's first 10 axes hold fewer distinct pairs than random groups of failing routes of the same sizes. m23 has 0.36
  pairs per route, against 0.52 for random groups; the unfitted B3-infraction has 0.46 against 0.68. The failing units
  are also seed copies: PedestriansOnRoad's 9 failing routes come from 4 pairs, and CustomObstacles' 28 from 10. An
  axis that matches a unit must therefore hold copies too.
- **Locked reading for the lead: "seed repeats carry part of it" (clear by the rule).** Scoring distinct pairs cuts
  m23's ratio lead over B3-behaviour on H21b from 0.632 to 0.326 (share 0.48). Scoring distinct scenarios (slice and
  twin kept apart) cuts it to 0.426 (share 0.33). Both shares fall in the "part" band.
- **But the cut comes from the floor, not from m23 losing ground.** m23's score barely moves when pairs are merged
  (0.190 to 0.193). The floor rises from 0.090 to 0.134, because 174 failing routes become 59 failing pairs. In
  score units the lead falls only from 0.057 to 0.044 (post hoc). Check (c) shows the same thing at matched pool size.
  With one seed per pair, m23's median ratio lead is 0.380. With 33 whole pairs, which keep their repeats, it is
  0.367. So removing repeats at a fixed pool size does not shrink the lead (share −0.03). The rule's "part" clause
  only asked that (c) be readable, so (c) did not enter the reading. Read "part" as "the ratio lead shrinks with the
  failing pool". It is not evidence that seed copies inflate m23 in particular.
- **Drop to H27: no clear finding.** Under distinct pairs, m23's H21b-to-H27 ratio drop is 0.376, against 0.837 at
  route level (share 0.55, "most"). Under distinct scenarios it is 0.530 (share 0.37, "part"). The two bands differ,
  so the rule gives no reading.
- **Descriptive, post hoc: at matched pool size, m23 still falls and the unfitted rows do not.** Under distinct
  pairs, both pools have the same 100 pairs and almost the same floor (0.134 and 0.137). There m23 falls from 1.44 to
  1.07. B3-infraction goes from 1.56 to 1.63 and B3-behaviour from 1.12 to 1.22. The intervals are wide (m23's drop
  0.376 [−0.162, +0.844]), and no interval was computed for the difference between drops. This does not change H27's
  locked `no_conclusion`.
  *Correction, 2026-12-20 (review r44, from the mock paper's appendix fact check):* B3-behaviour's H27 pair ratio was
  printed 1.23 here and in table (b); it is 1.2247 (`seed-repeat.json` pools.h27.scoring.pair.rows.B3_behaviour.ratio.point),
  so 1.22. The 1.23 came from rounding 1.225 a second time. No reading changes.

## Reproduction gate: passed (measured)

`run.py` asserts all of these to 1e-9 before it writes anything:

- Route level, both pools: the six rows' rank-averaged scores, the best-size floors and the primary unit lists equal
  `results/h21/top10-secondary/top10.json`. The H27 scores, floor and units also equal `results/h27/read.json`.
- Route level, both pools: m23 minus B3-behaviour (point and 95% interval, 2,000 draws, seed 0) equals `top10.json`.
- The collapse code with the identity key reproduces `score_views.pooled_row` draw for draw. It is the same code
  that produces the two gates above.
- Stricter than the protocol: for m23, m40, B3-behaviour and B3-infraction, the per-draw floors and ratio summaries
  (point, median, interval) equal `results/h21/floor-ratio-ci/ratios.json` on both pools.

`check.py` recounted the following with plain sets and its own null-2 floor, and all matched to 1e-9: every
score, floor and ratio under all three keys on both pools; the shares s_lead, s_drop and s_c; and single-seed draw 0
rebuilt from scratch.

## (a) Pair concentration

Pair fraction is distinct pairs per route, summed over a row's first 10 distinct axes. Largest-pair share is the
number of routes from the most common pair in each axis, summed and divided by routes. The random columns are the
expectation for groups of the same sizes drawn from the pool's failing routes (2,000 draws per size). Multi-seed
counts the pairs present in an axis under two or more seeds, summed over axes.

| Row | H21b routes | pair fraction (random) | largest-pair share (random) | multi-seed | H27 routes | pair fraction (random) | largest-pair share (random) | multi-seed |
|---|---:|---|---|---:|---:|---|---|---:|
| m23 | 385 | 0.361 (0.521) | 0.109 (0.063) | 106 | 318 | 0.541 (0.674) | 0.088 (0.068) | 107 |
| m40 | 216 | 0.384 (0.493) | 0.144 (0.078) | 62 | 280 | 0.511 (0.588) | 0.093 (0.065) | 92 |
| query-mean | 596 | 0.367 (0.467) | 0.076 (0.053) | 169 | 379 | 0.504 (0.603) | 0.066 (0.058) | 127 |
| img-mean-allseq | 484 | 0.376 (0.631) | 0.101 (0.064) | 139 | 407 | 0.531 (0.667) | 0.081 (0.061) | 136 |
| B3-behaviour | 584 | 0.397 (0.455) | 0.062 (0.053) | 167 | 358 | 0.522 (0.629) | 0.075 (0.062) | 111 |
| B3-infraction | 224 | 0.460 (0.680) | 0.125 (0.081) | 60 | 163 | 0.571 (0.777) | 0.117 (0.085) | 46 |

Every row is below random on pair fraction and above random on largest-pair share, on both pools. On H21b the
unfitted B3-infraction is as far below random as m23, and img-mean-allseq is the furthest below. On H27
B3-infraction is the furthest below.

**The units collapse too.** Failing slice routes, and the distinct pairs behind them:

| Pool | Animals | BadParking | CustomObstacles | FullyBlocked | PedestriansOnRoad | RightConstruction | ConstructionPedestrian | ConstructionPermutations |
|---|---|---|---|---|---|---|---|---|
| H21b | 12 → 5 | 12 → 6 | 28 → 10 | 11 → 4 | 9 → 4 | 8 → 3 | | |
| H27 | 8 → 5 | 9 → 5 | 18 → 9 | 7 → 4 | 6 → 5 | | 7 → 4 | 7 → 5 |

**PedestriansOnRoad on H21b, the motivating case.** m23's best axis (rank 9) has 4 routes from 2 pairs, and 3 of them
are `f2d-86`. A random 4-route group would hold 3.9 pairs, with at most 1.1 routes from any one pair. m40's best axis
(rank 8) is 3 routes, all `f2d-86`. query-mean's (rank 4) is 5 routes from 3 pairs, 3 of them `f2d-86`. On H27,
m40's best axis for the unit is `f2d-86`'s two seeds, and 2 of the 4 routes in query-mean's are `f2d-86`. B3-infraction's best axis (rank 3, 29 routes)
holds 8 of the unit's failing routes from 4 pairs. The per-unit tables for all rows and units are in
`seed-repeat.json` (`pools.*.concentration`).

## (b) Distinct-pair and distinct-scenario scoring

Score is the rank-averaged best match. Ratio is score / floor, with the point first and then the 95% interval over
2,000 pair-bootstrap draws (floor recomputed in every draw). Both pools hold the same 100 pairs, so the draws are
joint across pools.

| | H21b route (recorded) | H21b pair | H21b scenario | H27 route (recorded) | H27 pair | H27 scenario |
|---|---|---|---|---|---|---|
| Failing items | 174 routes | 59 pairs | 81 scenarios | 126 routes | 58 pairs | 82 scenarios |
| Floor (best size) | 0.090 (17) | 0.134 (5) | 0.113 (8) | 0.098 (12) | 0.137 (5) | 0.114 (8) |
| m23 | 0.190, 2.11 [1.06, 2.63] | 0.193, 1.44 [0.72, 1.63] | 0.178, 1.58 [0.68, 1.82] | 0.125, 1.27 [0.80, 1.41] | 0.146, 1.07 [0.69, 1.04] | 0.119, 1.05 [0.63, 1.07] |
| m40 | 0.168, 1.86 [0.98, 2.48] | 0.172, 1.29 [0.63, 1.57] | 0.159, 1.41 [0.63, 1.79] | 0.135, 1.38 [0.72, 1.67] | 0.146, 1.07 [0.63, 1.22] | 0.115, 1.01 [0.55, 1.21] |
| query-mean | 0.209, 2.32 [1.18, 2.87] | 0.231, 1.73 [0.81, 1.77] | 0.214, 1.90 [0.85, 1.97] | 0.167, 1.70 [0.95, 1.87] | 0.175, 1.28 [0.70, 1.32] | 0.153, 1.35 [0.71, 1.44] |
| img-mean-allseq | 0.163, 1.81 [1.09, 2.38] | 0.192, 1.44 [0.76, 1.63] | 0.151, 1.34 [0.70, 1.61] | 0.163, 1.66 [1.05, 1.85] | 0.200, 1.47 [0.85, 1.42] | 0.154, 1.36 [0.82, 1.39] |
| B3-behaviour | 0.133, 1.48 [0.82, 1.70] | 0.149, 1.12 [0.59, 1.20] | 0.130, 1.15 [0.57, 1.31] | 0.117, 1.19 [0.79, 1.68] | 0.167, 1.22 [0.69, 1.35] | 0.124, 1.09 [0.60, 1.34] |
| B3-infraction | 0.214, 2.38 [1.60, 2.46] | 0.209, 1.56 [0.92, 1.46] | 0.191, 1.69 [1.00, 1.61] | 0.186, 1.89 [1.29, 2.05] | 0.223, 1.63 [1.00, 1.57] | 0.182, 1.61 [0.99, 1.61] |

The route-level intervals are the recorded `floor-ratio-ci` ones for m23, m40 and the B3 rows, which the gate
reproduced; query-mean and img-mean-allseq are new. As `floor-ratio-ci/report.md` found, the percentile intervals are
biased low: a resampled pool holds fewer distinct failing items, so its floor rises. The bias is larger after the
collapse (pair floor bootstrap median 0.185 against the point 0.134 on H21b), so several points sit above their
intervals. Read the intervals as spread, not as calibrated coverage.

**m23 minus each B3 row**, in score units, then ratio units:

| | H21b route | H21b pair | H21b scenario | H27 route | H27 pair | H27 scenario |
|---|---|---|---|---|---|---|
| − B3-behaviour | +0.057 [−0.004, +0.135]; +0.63 | +0.044 [−0.033, +0.147]; +0.33 | +0.048 [−0.042, +0.143]; +0.43 | +0.008 [−0.075, +0.039]; +0.09 | −0.022 [−0.084, +0.023]; −0.16 | −0.005 [−0.076, +0.035]; −0.04 |
| − B3-infraction | −0.024 [−0.093, +0.060]; −0.27 | −0.016 [−0.081, +0.089]; −0.12 | −0.013 [−0.089, +0.086]; −0.11 | **−0.061 [−0.120, −0.019]**; −0.62 | **−0.077 [−0.129, −0.030]**; −0.56 | **−0.063 [−0.117, −0.018]**; −0.56 |

Bold marks an interval that excludes 0. No separation appears or disappears through the collapse. The only one is
B3-infraction above m23 on H27, and it holds under all three keys.

**H21b minus H27 ratio drop**, point and 95% interval (joint draws):

| Row | Route | Pair | Scenario |
|---|---|---|---|
| m23 | 0.837 [−0.050, +1.626] | 0.376 [−0.162, +0.844] | 0.530 [−0.194, +1.038] |
| m40 | 0.489 [−0.147, +1.275] | 0.220 [−0.272, +0.694] | 0.400 [−0.184, +0.952] |
| query-mean | 0.621 [−0.196, +1.440] | 0.455 [−0.191, +0.775] | 0.552 [−0.204, +0.919] |
| img-mean-allseq | 0.146 [−0.359, +0.913] | −0.026 [−0.421, +0.493] | −0.014 [−0.382, +0.456] |
| B3-behaviour | 0.289 [−0.446, +0.676] | −0.109 [−0.545, +0.343] | 0.062 [−0.499, +0.510] |
| B3-infraction | 0.490 [+0.001, +0.742] | −0.068 [−0.359, +0.175] | 0.086 [−0.282, +0.288] |

## (c) One seed per pair on H21b

200 subsets keep one seed of every pair (median 198 routes, 58 failing). 200 controls keep 33 whole pairs with all
their repeats (median 196 routes, 57 failing). Units stay H21b's six; the stored axes are restricted to each subset.
Cells: the median ratio, then the 2.5th to 97.5th percentiles over the 200 draws.

| | One seed per pair | 33 whole pairs (control) |
|---|---|---|
| Floor | 0.132 [0.126, 0.142] | 0.115 [0.075, 0.150] |
| m23 | 1.46 [1.19, 1.92] | 1.60 [0.77, 2.68] |
| m40 | 1.32 [1.09, 1.90] | 1.57 [0.71, 2.66] |
| query-mean | 1.58 [1.25, 2.07] | 1.73 [0.89, 2.92] |
| img-mean-allseq | 1.25 [1.07, 1.48] | 1.61 [1.01, 2.40] |
| B3-behaviour | 1.09 [0.88, 1.47] | 1.26 [0.61, 1.81] |
| B3-infraction | 1.66 [1.44, 1.91] | 1.90 [1.25, 2.61] |
| m23 − B3-behaviour | 0.380 [0.044, 0.804]; m23 above in 99.0% | 0.367 [−0.300, 1.277]; above in 85.0% |
| m23 − B3-infraction | −0.207 [−0.530, 0.312]; above in 19.0% | −0.252 [−1.121, 0.644]; above in 32.5% |

Both kinds of subset put m23's lead over B3-behaviour near 0.37 to 0.38, against 0.63 on the full pool. In score
units (post hoc, ratio × floor, medians over draws) the lead is 0.050 with one seed per pair and 0.041 in the control.
Removing repeats does not shrink it. Every row's ratio is a little lower with one seed per pair than in the control,
and the unfitted rows drop as much as m23.

## Reading rule applied

| Quantity | Route | Pair (b) | Scenario (b′) | One seed (c) | Result |
|---|---|---|---|---|---|
| m23 lead over B3-behaviour (ratio) | 0.632 | 0.326, s 0.48, part | 0.426, s 0.33, part | 0.380 vs control 0.367, s_c −0.03, not | **clear: "seed repeats carry part of it"** |
| m23 drop H21b → H27 (ratio) | 0.837 | 0.376, s 0.55, most | 0.530, s 0.37, part | | no clear finding (bands differ) |
| m23 − B3-infraction (ratio) | −0.269 | −0.120, E −0.149, little or none | −0.112, E −0.157, little or none | | m23 loses no ground; it gains a little |

## Deviations from the protocol

- **The gate is stricter than the protocol.** It also checks the per-draw floors and ratio summaries against
  `floor-ratio-ci/ratios.json`, and checks the collapse path against `pooled_row` in every draw.
- **Post hoc additions, after the numbers were seen.** The score-unit leads (0.057 to 0.044; 0.050 against 0.041 in
  (c)) and the matched-floor drop comparison (m23 falls while both B3 rows rise) were not in the protocol. They are
  labelled post hoc wherever they appear.
- **The rule's "part" clause was weak.** It required only that (c) be readable, so a share of −0.03 in (c) did not
  block the "part" reading. The protocol fixed this in advance, and the reading is reported as the rule gives it. The
  answer above says why it should not be read as a seed-specific effect.

## Limits

- **H21b is in-sample.** m23 was selected on it.
- **Ratio leads depend on the floor.** The floor depends on the size of the failing pool. Collapsing seeds shrinks
  the pool from 174 routes to 59 pairs, so every ratio falls toward 1 whatever the rows do. The locked rule measures
  leads in ratio units, which is why (c)'s matched-size control matters more than the size of the cut in (b).
- **The pair key merges slice and twin.** Failing twin routes are a quarter to a third of the routes in the axes. Under the pair key, a
  twin can bring its pair into an axis and match a unit through the slice. The scenario variant keeps them apart,
  and it moves the lead less (0.426 against 0.326).
- **Stored axes were fit on all seeds.** Collapsing or restricting them is not what a method fit on one seed per
  pair would produce.
- **The intervals are biased low and uncorrected.** They are percentile intervals with no multiplicity correction.
  The bias grows after the collapse. No claim rests on them.
- **H27 still differs in other ways.** Its unit set is different (7 against 6) and seed 28 drove on A5000s. Collapsing
  changes neither.

## Commands

```bash
export PATH=/opt/miniconda3/bin:$PATH PYTHONPATH=src
export OMP_NUM_THREADS=3 MKL_NUM_THREADS=3 OPENBLAS_NUM_THREADS=3 VECLIB_MAXIMUM_THREADS=3
python -m pytest -q results/h21/seed-repeat-inflation/test_run.py        # 9 passed
python results/h21/seed-repeat-inflation/run.py > results/h21/seed-repeat-inflation/run.log   # 5 min 7 s
python results/h21/seed-repeat-inflation/check.py                        # check passed
python scripts/check_sealed_imports.py
```
