# Why does the per-unit median margin over m23 reverse rank between H21b and H27? (protocol)

**Post hoc, exploratory, descriptive.** Written 2026-12-10 by laptop worker 20261210-074127-9898 and committed
before `run.py` exists and before any number in this folder is computed. Standing backlog item 4 (robustness).
Rescores only: no axis is refit and no row is added, so VARIANTS.md's count does not change. Dev data only;
nothing reads `gaps/sealed/` or any UniAD file.

**This chooses no method and changes no locked reading.** H27's locked `no_conclusion` read stands, and the
freeze-rule reading (the 24 rows do not decide the freeze score) stands. Its use is to say whether candidate D
should ever be used to pick methods, and whether the reason says something about the units or about m23.

## What was already seen before this protocol (disclosure)

- `results/h21/freeze-rule/report.md` and `freeze.json`: candidate D (in each pool, the median over that pool's
  primary units of the per-unit rank-averaged margin row − m23) has Spearman −0.69 [−0.89, −0.35] between the 24
  rows' H21b and H27 values; the floor ratio (the mean over primary units, divided by a per-pool constant) has
  0.78 [0.47, 0.92]. Every row's D point margin on both pools is stored there.
- `results/h21/rank-transfer-why/report.md` and `why.json`: per-unit point scores (top-10 and rank-averaged) of all
  24 rows on all nine units on both pools, and single-unit rank-averaged Spearman values, all positive (Animals
  0.66, BadParking 0.29, CustomObstacles 0.41, FullyBlocked 0.15, PedestriansOnRoad 0.65, RightConstruction 0.58,
  ConstructionPedestrian 0.13, ConstructionPermutations 0.75). A per-unit margin over m23 differs from the
  per-unit score by a constant, so each unit's own margin transfers rank positively. This suggests the reversal
  comes from taking the median, not from any single unit's order; it was not tested.
- `results/h21/h27-unit-decomp/report.md`: m23's PedestriansOnRoad score falls from 0.325 on H21b to 0.061 on H27,
  70% of m23's drop; its other common units barely move.
- `results/h21/rank-transfer/report.md`: the 20 searched rows (all j rows, m23 and m40) against the four added rows
  (B3-behaviour, B3-infraction, query-mean, img-mean-allseq); Spearman of the floor ratio on the 20 searched rows
  alone is 0.67 [0.26, 0.89].
- Nobody has looked at which unit sits at the median, at D against another reference, or at D on a subset of units
  or rows.

## Data (reused, not refit)

Per-unit rank-averaged point scores from `results/h21/rank-transfer-why/why.json["scores"]` (24 rows, both pools,
all nine units). Primary units per pool from `results/h21/freeze-rule/freeze.json["units"]["primary"]` (H21b 6,
H27 7; 5 common: Animals, BadParking, CustomObstacles, FullyBlocked, PedestriansOnRoad; RightConstruction on H21b
only; ConstructionPedestrian and ConstructionPermutations on H27 only). No pair bootstrap is rerun.

**Variant of D.** D(ref, units) for row r on a pool = median over `units` of (score_r,u − score_ref,u). The
freeze-rule D is D(m23, pool's primary units).

**Spearman.** Between the 24 rows' H21b and H27 values of the variant (the reference row is 0 on both pools), with a
95% percentile interval from the 2,000 row draws `numpy.random.default_rng(0).integers(0, n, (2000, n))` (n = number
of rows; the same draws freeze-rule used when n = 24). A draw with a constant side is undefined and counted.
**"The reversal is removed"** means the variant's Spearman interval is not wholly below 0 (its upper end is at or
above 0).

## Gate (before anything is written)

`run.py` rebuilds D(m23, primary) for all 24 rows on both pools and asserts each equals `freeze.json`'s D point
margin within 1e-9, and that the Spearman equals `freeze.json`'s −0.689… and its interval equals the stored one,
each within 1e-9. On failure it stops and writes nothing.

## Candidate explanations (fixed: four) and their tests

- **(a) The unit set changes between pools.** H21b's median runs over a different set of units than H27's
  (RightConstruction out, two construction units in), so a different unit sits at the median.
  **Test:** D(m23, the 5 common units) on both pools. Supported if the reversal is removed.
  Descriptive: for each row and pool, the unit(s) at the median of D(m23, primary) (with 6 units, the 3rd and 4th
  values; with 7, the 4th), and the number of rows whose median unit set shares no unit between pools.
- **(b) The margin is mostly m23's own per-unit profile.** m23's per-unit scores change shape between pools
  (PedestriansOnRoad falls), which shifts every row's margin on one unit by the same amount and moves which unit is
  the median for all rows at once.
  **Test:** D(B3-behaviour, primary) on both pools. Supported if the reversal is removed.
  Descriptive: the Spearman point value of D(ref, primary) with each of the 24 rows as reference, and of the
  reference-free median of the row's own per-unit scores.
- **(c) Few units: the median is one unit's noise.** With 6 or 7 units, one unit can decide the median.
  **Test:** leave one unit out: for each of the 8 primary units, drop it from every pool where it is primary and
  recompute D(m23, remaining primary units). Supported if any single removal removes the reversal; the report names
  every unit whose removal does.
- **(d) Selection on H21b and a group split.** The searched rows were chosen on H21b, so they sit high on H21b and
  fall on H27, while the four added rows do not; the reversal would then be between groups, not within them.
  **Test:** D(m23, primary) on the 20 searched rows only (n = 20 in the row draws). Supported if the reversal is
  removed. Descriptive: the mean H27 − H21b change in D for the searched and the added rows.

## Reading rule (fixed before any number)

**If exactly one of (a) to (d) is supported, the report names it as the reason D reverses on these rows; if two or
more are supported, the report says the reasons are not separable on these rows and lists them; if none is
supported, the report says the reason is not among these four.** In every case D's reversal stands as measured, so
D must not be used to pick methods. Only a single supported explanation puts a line in `research/findings.md`. The
descriptive items cannot change the reading.

## Limits known now

- 24 rows, not independent: 17 of the 20 searched rows pool their axes with the same whole-route L8 view, so
  near-copies count as separate rows and intervals are too narrow.
- The searched rows were selected on H21b; every H21b value of a searched row is in-sample.
- Test (c) has eight tries, so "supported" there is lenient; test (d) has only 20 rows.
- The H27 scores of all 24 rows and D's reversal were known before this protocol. This is a description of known
  rows.
- Only SimLingo; pools differ in seeds per pair (3 against 2) and in primary units.

## Outputs

`run.py` (gate, the four tests, descriptive items; writes `reversal.json`), `check.py` (recounts the headline rhos
and the median units from `why.json` without numpy, scipy or `run.py`'s code), `report.md`, and
`tests/test_median_reversal.py` for the arithmetic `run.py` adds.
