# Why do the two rank-transfer scores disagree, and what is an H21b lead over m23 worth on H27? (protocol)

**Post hoc, exploratory, descriptive.** Written 2026-12-10 by laptop worker 20261210-002855-26458 and committed
before `run.py` exists and before any number in this folder is computed. Standing backlog item 4 (robustness).
Rescores only: no axis is refit, no row is added, so VARIANTS.md's count (273) does not change. Dev data only;
nothing reads `gaps/sealed/` or any UniAD file. Nothing here selects a method or changes H27's locked
`no_conclusion` read (`results/h27/report.md`).

**H27 is no longer held out for these 24 rows.** Their H27 scores were computed and read in
`results/h21/rank-transfer/` (ec09af8). H27 remains held out only for rows never scored on it. Every number below
uses the 24 rows' known H27 axes, so it describes how scores moved between two pools; it is not a fresh test.

## What was already seen before this protocol (disclosure)

- `results/h21/rank-transfer/report.md` and `rank-transfer.json`: both pools' row scores on the two scores, Spearman
  0.21 [−0.25, 0.59] (VARIANTS.md score) and 0.78 [0.47, 0.92] (floor ratio), the top-5 drops. Read in full.
- `results/h21/h27-unit-decomp/report.md`: per-unit scores of m23, m40, B3-behaviour and B3-infraction on both pools
  (for example m23's PedestriansOnRoad 0.325 on H21b and 0.061 on H27). No per-unit score of any other row has been
  computed by anyone.
- No per-unit rank correlation and no regression of H27 on H21b score has been computed.

## Rows, axes and scores (reused, not refit)

The 24 rows of `rank-transfer.json["rows"]`, with the same axes files: H21b axes as `rank-transfer/run.py` lists
them, H27 axes from `results/h21/rank-transfer/h27-axes/` (17 rows) and `results/h27/axes/` (m23, m40, j09 and the
four added rows). Pools are loaded with `rank-transfer/run.py`'s loaders (`score_views.load_model` on
`results/h21/h21b/` and `results/h27/`; pairs resampled with the `-sNN` suffix stripped, per prereg A1).

Per row, per pool, per unit, two per-unit scores from `score_views.model_row_scores` on the point weights (draw 0):

- **top-10**: best Jaccard between the unit's failing routes and any of the row's first 10 distinct axes. The
  VARIANTS.md score is its mean over the named units.
- **rank-averaged**: the mean over ranks 1 to 10 of the running best Jaccard. The floor ratio is its mean over the
  pool's primary units divided by the pool's random floor. The floor is one constant per pool, so within a pool
  the floor ratio ranks rows exactly as the rank-averaged primary mean does; rank statistics need no floor.

Units:
- **Named (search) units**: CustomObstacles, PedestriansOnRoad, Wall. Same on both pools.
- **Primary units**: each pool's own, as recorded in `rank-transfer.json` (H21b 6: Animals, BadParking,
  CustomObstacles, FullyBlocked, PedestriansOnRoad, RightConstruction; H27 7: Animals, BadParking,
  ConstructionPedestrian, ConstructionPermutations, CustomObstacles, FullyBlocked, PedestriansOnRoad).
- **Other primary units**: each pool's primary units minus CustomObstacles and PedestriansOnRoad (H21b 4, H27 5).
  Disjoint from the named units.
- **Single units**: every unit that is named or primary on either pool (9: Animals, BadParking, ConstructionPedestrian,
  ConstructionPermutations, CustomObstacles, FullyBlocked, PedestriansOnRoad, RightConstruction, Wall), each scored on
  both pools whether or not that pool admits it. A unit primary on only one pool is marked so in the report.

## Gate (before anything is written)

`run.py` recomputes, for every one of the 24 rows on both pools, the VARIANTS.md score (top-10 mean over named
units) and the rank-averaged primary mean from per-unit scores, and the floor ratio as that mean over the floor
recorded in `rank-transfer.json`. Each must equal `rank-transfer.json` within 1e-9, else the run stops and writes
nothing. It also recomputes the two headline Spearman values (0.2073…, 0.7803… as stored) from these and asserts
they equal the stored ones within 1e-9.

## (a) Unit decomposition

For each unit group below and each metric, Spearman's rho between the 24 rows' H21b and H27 scores (scipy, ties
averaged), with a 95% percentile interval from 2,000 bootstrap draws over rows (rows drawn with replacement,
`numpy.random.default_rng(0).integers(0, 24, (2000, 24))`, the same draws `rank-transfer/run.py` used). The same
draws are used for every cell, so differences between cells are paired. A draw in which either pool's scores are
all equal gives no value for that cell, and is counted.

Cells:
1. The 2 x 2 grid {named units, primary units} x {top-10, rank-averaged}. Two corners reproduce the headline
   numbers: (named, top-10) is the VARIANTS.md score and (primary, rank-averaged) the floor ratio.
2. Other primary units, both metrics.
3. Each single unit, both metrics.

Contrasts (paired, same draws; a draw undefined in either cell is left out of the contrast):
- **Unit-set effect** under each metric: rho(other primary) − rho(named).
- **Metric effect** on each unit group (named, primary): rho(rank-averaged) − rho(top-10).

**Reading rule (a), fixed before any number.** The disagreement is attributed **to the unit set** if the unit-set
effect's 95% interval lies wholly above 0 under both metrics, and **to the metric** if the metric effect's interval
lies wholly above 0 on both unit groups. If both hold, it is attributed to both; if neither holds, the
disagreement is not attributed to either and the report says the decomposition gives no conclusion. Per-unit rhos
are descriptive: a single unit is said to carry rank over only if its interval lies wholly above 0, and to fail to
carry it only if its interval contains 0; no unit is singled out as "the cause" from per-unit rhos alone.

## (b) Regression to the mean, and the margin over m23

For each of the two headline scores (VARIANTS.md score, floor ratio), and each row r:
x_r = H21b score(r) − H21b score(m23), y_r = H27 score(r) − H27 score(m23). m23 sits at (0, 0).
Fit y = a + b x by ordinary least squares over the 24 rows. The slope b equals the slope of H27 score on H21b score.

- **Slope** b, with a 95% percentile interval from the same 2,000 row draws (a draw with all x equal is undefined
  and counted).
- **Break-even margin** d0 = −a / b: the H21b margin over m23 whose predicted H27 margin is zero. Defined only when
  b > 0. Its bootstrap interval is reported descriptively, with the number of draws in which b ≤ 0.
- **Leave-one-row-out prediction interval.** For each row i, refit on the other 23 rows and record the residual
  e_i = y_i − (a_(−i) + b_(−i) x_i). The 95% prediction interval for a new row at margin d is
  a + b d + [P2.5(e), P97.5(e)] (numpy percentiles, linear interpolation, over the 24 residuals).
- **Positive margin** d+ : the H21b margin at which that interval's lower end reaches 0,
  d+ = (−P2.5(e) − a) / b, defined only when b > 0.
- Beside them: the largest H21b margin over m23 among the 24 rows on that score, so the reader can see whether d0
  and d+ lie inside the range the fit saw (beyond it they are extrapolations, and the report says so).

**Reading rule (b), fixed before any number.** On each score separately: **if b's 95% interval lies wholly inside
(0, 1), H21b scores regress toward the mean** (part of a lead carries to H27, part does not); if it contains 0, an
H21b lead is not shown to carry over at all, and d0 and d+ are reported but not interpreted; if it lies above 0
but contains 1, carry-over is shown but shrinkage is not. When b's interval lies wholly above 0, **an H21b lead over
m23 is said to predict a positive H27 margin only from d+ upward**, and if d+ is larger than every H21b margin
over m23 among the 24 rows, the report says that no lead seen so far reached it. A line goes into
`research/findings.md` only if rule (a) attributes the disagreement, or if rule (b) gives the same reading on both
scores.

## Limits known now

- 24 rows, and they are not independent: 17 of the 20 searched rows pool their own axes with the same whole-route
  L8 view (`route-L8`), and many share the L8 50-frame window input. The row bootstrap treats near-copies as
  separate draws, so every interval is too narrow.
- The 20 searched rows were chosen on H21b, so their H21b scores are in-sample and selected high; this alone
  produces regression toward the mean, which is what (b) measures, but it is not separable here from pool change.
- A single unit has few failing routes (Wall 14 on H21b and 10 on H27), so a per-unit score moves in large steps
  and many rows tie; per-unit rhos are coarse.
- The pools differ in seeds per pair (3 against 2), primary unit sets (6 against 7) and GPUs (seed 28 drove on
  A5000s). Only SimLingo is tested.
- d+ uses 24 residuals, so its 2.5th percentile sits close to the smallest residual.

## Outputs

`run.py` (gate, cells, contrasts, regression; writes `why.json`), `check.py` (recounts the headline numbers from
`why.json` without scipy or `run.py`'s code), `report.md`, and `tests/test_rank_transfer_why.py` for the arithmetic
`run.py` adds.
