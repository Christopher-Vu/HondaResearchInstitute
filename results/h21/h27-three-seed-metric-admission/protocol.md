# D32: metric, unit-weighting and unit-admission sensitivity on the three-seed H27 pool (protocol)

**Post hoc, descriptive.** Written 2026-12-19 by laptop worker 20261219-193848-24393 (standing backlog item 4) and
committed before `run.py` exists and before any number below that is not marked "seen" is computed. Stored axes only:
nothing is refit, tuned or chosen, no row is added to `VARIANTS.md`, and no locked reading changes (H27 stays
`no_conclusion`, `results/h27/report.md`; the three-seed read stays descriptive). Dev data only; nothing reads
`gaps/sealed/` or any UniAD file.

## Question

`results/h21/metric-admission-sensitivity/` (protocol cc8f97a) rescored H21b and the two-seed H27 pool over a
144-cell grid of unit admission, unit weighting and metric. D27 (`results/h21/h27-three-seed-robust/`) then showed
that the two-seed readings do not carry to the three-seed H27 pool (fresh SimLingo seeds 27 to 29). This study runs
the same grid on the three-seed pool and asks four things about it:

1. Does m23 stay above B3-behaviour **at the point** in every cell? (Base: +0.085.)
2. In what share of cells does **any row clear B3-behaviour** (95% pair-bootstrap interval above 0), and which rows,
   B3-infraction and m23 especially? (Base: none.)
3. How do **m23's floor ratio** (base 2.78) and **PedestriansOnRoad's dominance** of m23's score (base share 0.57)
   move across unit weightings and admission rules?
4. Does **m23's ratio gap, three-seed H27 minus H21b** (base +0.67 [−0.21, +1.38]), stay positive with an interval
   that includes 0 in every one-factor cell?

## What was already seen before this protocol (disclosure)

- `results/h27/read3.json` in full: the five primary units, the per-type route counts (failing and total slice and
  twin routes, no pair counts), seven rows' rank-averaged and top-10 points, m23's per-unit scores, the floor
  (0.0844, best size 18), the ratios and every row's interval against B3-behaviour.
- D27's report and `results.json`: Part A (four rows' ratio intervals with the floor recomputed in every draw, and the
  paired three-seed minus H21b differences, m23 +0.67 [−0.21, +1.38]); Part B (top-10 scores, ratios and contrasts of
  seven rows, top-10 floor 0.1067); Part C (m23's per-unit table, including Wall 0.351, Animals 0.070 and
  PedestriansOnRoad 0.663 with share 0.57; the decompositions).
- The metric-admission-sensitivity protocol, code, report and `sensitivity.json` (every H21b and two-seed H27 cell).
- **Not seen:** failing-pair counts per type on the three-seed pool, any three-seed score or interval outside
  A0 / W0 / {J-RA10, J-T10}, any floor under a new metric, and any ratio interval outside A0 / W0 / J-RA10.

From the seen route counts alone: a type with at most 5 pairs cannot reach the 6-pair threshold, so A2 to A4 drop
PedestriansOnRoad on three seeds as on the other pools; and CustomObstacles (27 of 30 slice routes failing) may meet
A4's 10 pairs, so A4 may be defined on three seeds where it was not on two.

## Pools and rows

| Pool | Routes and outcomes | Axes (read-only) |
|---|---|---|
| H27-3, seeds 27 to 29 (589 scored routes, 188 failing) | `results/savio/f2d-h27/res3/` | `results/h27/axes3/{m23,m40,b3_behaviour,b3_infraction,query-mean,img-mean-allseq}.json` |
| H21b, seeds 24 to 26 (comparison, as in the earlier grid) | `results/h21/h21b/` | as `metric-admission-sensitivity/run.py` `POOLS["h21b"]` |

Rows: the earlier grid's six, **m23, m40, query-mean, img-mean-allseq, B3_behaviour, B3_infraction**; rival
B3_behaviour. j09 is in `axes3` but not in the grid, so it is left out. No caption groups exist for H27, so there is no
caption row. img-mean-allseq is never called img-mean.

Resampling is on Fail2Drive pairs, manifest `pair` with any `-sNN` suffix stripped (prereg A1): 2,000 draws of
`score_views.build_pool(..., 2000, seed=0)`, draw 0 the full pool. `run.py` asserts the two pools hold the same
sorted 100 pair keys, so draw b gives each pair the same count in both and cross-pool contrasts are paired.

## The grid: reused unchanged

`results/h21/metric-admission-sensitivity/run.py` is imported unchanged; the only addition is a third entry in its
`POOLS` table for H27-3. Its functions define every cell: 6 admissions x 3 weightings x 8 metrics = **144 cells**;
**base = A0 / W0 / J-RA10** (the prereg cell).

- **(a) Admission**, fixed at the full pool: A0 prereg rule minus Wall (on H27-3 this is `read3.json`'s five units);
  A1 to A4 at least 4, 6, 8, 10 failing pairs plus the ratio test, minus Wall; A5 the fixed nine types, **Wall
  included**, no count or ratio test. Wall enters only through A5, as in the earlier grid. A cell with no admitted
  unit is undefined on that pool and left out of every count.
- **(b) Weighting**, recomputed in every draw: W0 equal per unit; W1 by draw-weighted failing slice routes; W2 by
  draw-weighted failing slice pairs.
- **(c) Metric**: {Jaccard J, Dice D} x {RA10, RA5, T5, T10} over the first 10 distinct axes.
- **Point floor** (draw 0): the earlier grid's `floor_for`, null 2 of `chance.py` with its random stream, each cell's
  own metric, units and full-pool unit weights, best size chosen per cell.
- **One-factor slices**: (a) A1 to A5 at W0 / J-RA10; (b) W1, W2 at A0 / J-RA10; (c) the 7 other metrics at A0 / W0.
  14 cells, plus the base.

## New in this study: the floor inside every draw

Readings 3 and 4 need ratio intervals in every one-factor cell, so the floor is recomputed in each draw, generalising
`floor-ratio-ci/run.py`'s `weighted_floor` (which D27 used for the base cell) with its random stream unchanged:

- In draw b = 1 to 2,000, the failing routes present (draw weight > 0) are ordered by
  `argsort(default_rng((1, b)).random((2000, n_present)))`, one order per draw shared by all sizes; for each size s in
  `floor_sizes(n_present)`, axis k takes positions k*s to (k+1)*s − 1. Intersections, axis sizes and unit sizes are
  draw-weighted.
- Per unit of all 17 types, per metric and size: the mean over the 2,000 inner draws of the per-unit score (J or D,
  each horizon). Because a cell's score is a weighted mean over units with weights fixed inside draw b, the cell's
  floor in draw b is the max over sizes of the draw-b-weighted mean of these per-unit means over the cell's units.
- Draw 0 uses the point floor above. Per-draw ratio = row score in draw b / floor in draw b. Summary: point (draw 0),
  median and 2.5th to 97.5th percentile over draws 1 to 2,000, as `floor_ratio_ci.summary`.
- At A0 / W0 / J-RA10 this is `weighted_floor` exactly (gate G3). Axes and admission stay fixed inside draws, as in
  every recorded interval; fit noise is left out.
- The same is computed on H21b, so the ratio gap has a paired interval in every cell defined on both pools.

Cost: about 10 minutes of laptop CPU at 3 threads, no Savio.

## Reproduction gates (`run.py` asserts all of these to 1e-9 before writing any output)

- **G1, earlier grid.** Every one of the 144 H21b cells (units, floor with best size and every size's mean, every
  row's score, ratio and interval against B3-behaviour, all 15 pairs, point order) equals
  `metric-admission-sensitivity/sensitivity.json` `cells[key]["h21b"]`.
- **G2, three-seed points (`read3.json`, D27 Part B).** H27-3 A0 units equal `read3.json` `primary_units`. At
  A0 / W0 the six rows' J-RA10 and J-T10 scores equal `read3.json` `rank_averaged` and `top10`; m23 minus
  B3-behaviour (J-RA10) equals `read3.json`; the J-RA10 and J-T10 floors (best size and mean) equal D27 `B.three_seed`
  `floor`; every row minus B3-behaviour and every pair among the six rows, under J-RA10 and J-T10, equals D27
  `B.three_seed` (its `rows` and `pairs`).
- **G3, three-seed ratio intervals (D27 Part A).** At A0 / W0 / J-RA10, the summaries of the floor and of the ratios of
  m23, m40, B3_infraction and B3_behaviour equal D27 `A.three_seed`; the same on H21b equal D27 `A.h21b`; and the
  paired difference, three-seed minus H21b, of each of the four equals D27 `A.rows[row].three_minus_h21b`.
- **G4, shared scorer.** At A0 / W0, the H27-3 J-RA10 and J-T10 per-draw arrays of all six rows equal
  `score_views.pooled_row` (the earlier grid's `gate_shared_scorer`, unchanged).

If any assertion fails, nothing is written and the report says the gate failed.

## Locked readings

All four are read on H27-3; reading 4 also needs H21b. "Grid" means every H27-3-defined cell of the 144 (every cell
defined on both pools for reading 4); "slices" means the 14 one-factor cells. Every count is reported for both.

**Reading 1, m23 above B3-behaviour at the point.** Per cell, lead = m23 score − B3_behaviour score at draw 0.

- *holds everywhere*: lead > 0 in every grid cell;
- *holds in the slices*: lead > 0 in the base and all defined slice cells, but not in every grid cell;
- *fails in a slice*: lead ≤ 0 in at least one defined slice cell (named).

Cells with |lead| ≤ 0.002 (D27's score edge band) are counted and named as near ties; they do not change the label.
The same per-cell lead on two-seed H27 (from `sensitivity.json`, recorded) is printed beside it.

**Reading 2, rows clearing B3-behaviour.** A row clears in a cell when its interval against B3-behaviour has lower
end > 0 (the prereg rule, as in the earlier grid). Reported: the share of grid cells in which any row clears, and each
row's share, with H21b and two-seed H27 shares beside them (H21b recomputed and gated; two-seed recorded). Per row:
*never* (0 cells), *minority* (fewer than half), *majority* (at least half, not all), *all*. Slice reading:
*base kept* if no row clears in any defined slice cell (the base has none, D27), otherwise *base not kept*, naming each
cell and row. Intervals with an end within 0.002 of 0 are counted as edge cases beside the shares; they do not change
a label.

**Reading 3, m23's ratio and PedestriansOnRoad's dominance, across admission (a) and weighting (b).**

- *Ratio level*, per cell, by the H27 protocol's own bars (fixed before H27 drove, applied here descriptively):
  *held level* at 1.7 or above, *fell level* at 1.2 or below, *between* otherwise. Factor reading for (a) and for (b):
  *stays at held level* if every defined slice cell is at held level; otherwise the cells below 1.7 are named with their
  level. The per-draw ratio interval is printed beside each point, with D27's `label` against 1 (edge band 0.02).
- *PedestriansOnRoad share*, per cell, at draw 0: `w_P s_P / sum_u w_u s_u` over the cell's units, with s m23's
  per-unit score and w the cell's full-pool unit weight. Label: *dominant* (share ≥ 0.5), *largest* (below 0.5 but
  the largest single-unit share), *minor* (admitted, not largest), *absent* (not admitted). Factor reading for (a) and
  (b): *kept* if every defined slice cell that admits PedestriansOnRoad is dominant; *weakened* if some such cell is
  largest and none is minor; *lost* if any such cell is minor. Absent cells are listed separately and never count as
  kept or lost.
- Descriptive, entering no label: PedestriansOnRoad's contribution to m23's lead over B3-behaviour,
  `w_P (s_P^m23 − s_P^B3b) / sum_u w_u`, beside the lead; and m23's point ratio with PedestriansOnRoad left out of the
  cell's units (its own point floor on the remaining units). Factor (c) cells and the full grid are reported the
  same way, descriptively.

**Reading 4, the ratio gap.** Per cell defined on both pools: gap = m23's ratio on H27-3 minus on H21b, point (draw 0)
and paired per-draw interval, labelled by D27's `label` against 0 with edge band 0.02 (*above*, *below*, *edge*,
*includes*). At the base this is D27's +0.67 [−0.21, +1.38], *includes* (gate G3).

- *robust*: in every slice cell defined on both pools, gap > 0 and the label is *includes*;
- otherwise the reading lists every deviating cell under *sign changes* (gap ≤ 0), *separates* (label above or
  below) and *edge* (label edge). If the only deviations are edge cells, the reading is *robust up to edge*.

The full-grid share of cells with gap > 0 and with each label is reported beside it, descriptively. The same per-cell
gap for B3_infraction, B3_behaviour and m40 is printed beside m23's, descriptively.

**Earlier grid rule, descriptive.** The earlier grid's locked change and reversal rule (`compare`, `factor_verdict`,
`overall_verdict`, unchanged) is also applied to H27-3 alone against its own base, so its factor verdicts can be read
beside the two-seed ones. It enters none of the four readings above.

No multiplicity correction. There are many cells and the readings count them, so a single edge separation can flip a
label; the report says when that happens.

## Findings

If every gate passes, one sub-bullet goes under the existing metric-admission bullet in `research/findings.md`'s
"Lessons and constraints", stating readings 1 to 4 as measured, post hoc and descriptive, whatever they read. If a
gate fails, nothing is added there.

## What this cannot show

- Post hoc: seed 29's outcomes, both H27 reads, D27 and the earlier grid were all known first.
- Axes fixed in every interval, so fit noise is out; D27's medians sat 0.22 to 0.39 below their points.
- Admission fixed at the full pool, as in every recorded interval.
- A5 is the earlier grid's interpretation of "all nine types, decoys included" (its protocol); Wall is in it.
- The H27 bars (1.7, 1.2) were set for the base cell; on other cells they are a descriptive yardstick only.
- Seeds 28 and 29 drove on A5000s and seed 27 on A40s; H21b is the pool m23 was selected on.

## Outputs

In this folder: `run.py`, `results.json`, `run.log`, `report.md`. Tests in
`tests/test_h27_three_seed_metric_admission.py` (the in-draw floor against `weighted_floor`, the share arithmetic and
every label rule).

    PYTHONPATH=src /opt/miniconda3/bin/python results/h21/h27-three-seed-metric-admission/run.py
