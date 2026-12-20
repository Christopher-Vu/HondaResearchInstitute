# D33: seed copies on the three-seed H27 pool, beside H21b (report)

**Post hoc, descriptive.** Protocol: `protocol.md` (5cb35616), committed before `run.py` existed and before any
number below was computed. Code: `run.py` (5410b427). Outputs: `results.json` (every number), `run.log`. Every number
below is **measured** by that run unless it is marked "recorded". Stored axes only: nothing was refit, chosen or
tuned, `VARIANTS.md` is unchanged, and no locked reading changes (H27 stays `no_conclusion`; m23 stays frozen). Dev
data only; nothing read `gaps/sealed/` or any UniAD file.

Terms. A **seed copy** of a route is a route of the same pair and role under another seed. A **scenario** is a
(pair, role). The **floor** is the null-2 random-axes floor; a **ratio** is score / floor. H21b is dev seeds 24 to 26
(593 scored routes, 174 failing, 6 units), the pool m23 was selected on. Three-seed H27 is fresh seeds 27 to 29 (589
routes, 188 failing, 5 units). Both hold the same 100 pairs, so the bootstrap draws are paired by pair.

## Answer

| Reading (locked) | H21b | Three-seed H27 | Result |
|---|---|---|---|
| R1-random: rows that group seed copies above random | all rows | all rows | agrees, **clear** |
| R1-m23: m23's excess against the two logs | between | between | agrees (descriptive) |
| R2-carrier: what moves m23's ratio when copies count once | floor, in all 3 cells | floor, in all 3 cells | **clear** on both |
| R2-gap: m23's paired gap, three-seed H27 minus H21b | | includes 0 in all 3 cells, as at route level | **clear** |
| R3: m23's ratio, full pool against one seed per pair | pool size carries it | seed copies carry part of it | not clear |
| R3: m23's lead over B3-behaviour, same | pool size carries it | pool size carries it | **clear** |

- **Every row groups seed copies, the unfitted logs included.** On both pools, each of the seven rows puts a route's
  seed copies in the same top-10 axis more often than random axes of the same sizes do. No random draw out of 2,000
  reached any row's observed rate. m23 does this more than B3-behaviour and less than B3-infraction on both pools. So
  grouping copies is a property of the pool, not something m23 adds.
- **Counting copies once lowers every ratio, and the floor does it.** The floor rises by a factor of 1.25 to 1.60.
  m23's score moves by at most 0.022, so its ratio falls by 0.53 to 0.98, and in every pool and cell the floor part of
  that fall is the larger one.
- **The three-seed-minus-H21b gap for m23 keeps its label.** At route level it is +0.67 [−0.21, +1.38] (D27,
  reproduced). With copies collapsed it is +0.36 to +0.56, still with an interval that includes 0. So collapsing
  copies keeps 54% to 84% of the gap and changes no reading of it.
- **m23's lead over B3-behaviour follows pool size, not seed copies.** A sub-pool with one seed per pair and a
  sub-pool of whole pairs with the same number of failing routes give about the same lead (H21b 0.38 and 0.34;
  three-seed H27 0.57 and 0.63). Most of the drop from the full pool comes with the smaller pool. For m23's ratio by
  itself the two pools disagree: on three-seed H27, copies carry 43% of the drop.

## Gates: all passed (measured)

`run.py` asserts each of these before it writes anything (to 1e-9; gate 6 to 1e-12; gate 1 exactly):

1. The route cell's per-draw scores equal `score_views.pooled_row` for all seven rows on both pools.
2. H21b route level: the seven scores, the floor and the units equal `top10-secondary/top10.json`; the floor summary
   and m23's, m40's and both logs' ratio summaries equal `floor-ratio-ci/ratios.json`.
3. Three-seed route level: the seven scores, the floor and the units equal `results/h27/read3.json`; the floor and the
   four rows' ratio summaries and paired gaps against H21b equal D27's `results.json` (`A`).
4. H21b pair-any and scenario-any equal `seed-repeat-inflation/seed-repeat.json` (`scoring.pair`,
   `scoring.scenario`) in every listed field for its six rows.
5. The 200 one-seed-per-pair H21b sub-pools reproduce that file's floors and six ratios, draw for draw.
6. Scenario-any and scenario-majority scores, unit item counts and minus-m23 contrasts of m23, m40, j09 and both logs
   equal D26's `results.json` on both pools.

The schema facts in the protocol's disclosure were also asserted: every stored axis of the seven rows holds only
scored failing routes, and each (pair, role, seed label) names one route. H21b has one pair with two seed labels and 99
with three; three-seed H27 has one pair with one label and 99 with three.

## Part 1: seed copies inside the top-10 axes

The rate is the share of the routes in a row's first 10 distinct axes that have a seed copy in the same axis. The
random reference replaces each axis by a random set of the same size drawn from the pool's failing routes (2,000
draws). Excess is the observed rate divided by the random mean. In every cell below, 0 of 2,000 random draws reached
the observed rate.

| Row | H21b observed | H21b random [2.5, 97.5] | H21b excess | H27 x3 observed | H27 x3 random [2.5, 97.5] | H27 x3 excess |
|---|---|---|---|---|---|---|
| m23 | 0.831 | 0.627 [0.595, 0.660] | 1.33 | 0.846 | 0.673 [0.647, 0.697] | 1.26 |
| m40 | 0.847 | 0.665 [0.644, 0.694] | 1.27 | 0.837 | 0.694 [0.670, 0.718] | 1.21 |
| j09 | 0.766 | 0.470 [0.429, 0.512] | 1.63 | 0.778 | 0.478 [0.436, 0.518] | 1.63 |
| query-mean | 0.839 | 0.701 [0.678, 0.727] | 1.20 | 0.868 | 0.624 [0.594, 0.654] | 1.39 |
| img-mean-allseq | 0.826 | 0.477 [0.432, 0.521] | 1.73 | 0.844 | 0.607 [0.577, 0.637] | 1.39 |
| B3-behaviour | 0.813 | 0.719 [0.695, 0.741] | 1.13 | 0.813 | 0.657 [0.628, 0.685] | 1.24 |
| B3-infraction | 0.746 | 0.411 [0.348, 0.478] | 1.81 | 0.756 | 0.398 [0.339, 0.459] | 1.90 |

Context: 86% of H21b's failing routes and 88% of three-seed H27's have at least one failing seed copy in the pool.
The random rate depends strongly on axis size (B3-infraction keeps 8 small axes, so its random rate is low). The
role-merged rate (a copy of either role) gives the same picture: every row is above its random 97.5th percentile on
both pools, with excess 1.10 to 1.55 on H21b and 1.17 to 1.60 on three-seed H27 (`results.json`,
`part1.pools.*.rows.*.role_merged`).

## Part 2: copies counted once

Cells: **scenario-any** (an item is a scenario; it fails when any copy fails), **scenario-majority** (it fails when
more than half of its scored copies fail), **pair-any** (an item is a pair, which also merges a pair's slice and twin).
Each cell gives the point, then the bootstrap median in parentheses, then the 2.5th to 97.5th percentile
over 2,000 pair-bootstrap draws, axes and units fixed.

### The floor

| Cell | H21b failing items | H21b floor (size) | H27 x3 failing items | H27 x3 floor (size) |
|---|---|---|---|---|
| route | 174 | 0.0901 (17) | 188 | 0.0844 (18) |
| scenario-any | 81 | 0.1126 (8), ×1.25 | 88 | 0.1062 (8), ×1.26 |
| scenario-majority | 57 | 0.1344 (5), ×1.49 | 65 | 0.1256 (6), ×1.49 |
| pair-any | 59 | 0.1336 (5), ×1.48 | 60 | 0.1354 (6), ×1.60 |

### m23's ratio shift and its split

The shift is collapsed minus route. It splits exactly into a floor part, S_route × (1/F_cell − 1/F_route), and a score
part, (S_cell − S_route) / F_cell.

| Pool | Cell | m23 score | Ratio | Shift [interval] | Floor part | Score part | Carrier |
|---|---|---|---|---|---|---|---|
| H21b | route | 0.190 | 2.11 (1.82) [1.06, 2.63] | | | | |
| H21b | scenario-any | 0.178 | 1.58 (1.23) [0.68, 1.82] | −0.53 [−1.07, −0.11] | −0.42 | −0.11 | floor |
| H21b | scenario-majority | 0.184 | 1.37 (1.06) [0.56, 1.71] | −0.74 [−1.19, −0.33] | −0.69 | −0.04 | floor |
| H21b | pair-any | 0.193 | 1.44 (1.16) [0.72, 1.63] | −0.67 [−1.22, −0.16] | −0.69 | +0.02 | floor |
| H27 x3 | route | 0.234 | 2.78 (2.39) [1.51, 3.13] | | | | |
| H27 x3 | scenario-any | 0.212 | 2.00 (1.56) [0.93, 2.05] | −0.78 [−1.16, −0.54] | −0.57 | −0.21 | floor |
| H27 x3 | scenario-majority | 0.242 | 1.93 (1.53) [0.96, 2.03] | −0.85 [−1.23, −0.43] | −0.91 | +0.06 | floor |
| H27 x3 | pair-any | 0.244 | 1.80 (1.43) [0.91, 1.84] | −0.98 [−1.40, −0.55] | −1.05 | +0.07 | floor |

Every other row also falls in every cell (−0.28 to −0.99 in ratio units), and in every row and cell the floor part is
the larger term. The other rows carry no reading; their numbers are in `results.json` (`part2.shifts`).

m23 minus the logs, in ratio units (point, interval):

| Pool | Cell | m23 − B3-behaviour | m23 − B3-infraction |
|---|---|---|---|
| H21b | route | +0.63 [−0.04, +1.27] | −0.27 [−0.87, +0.57] |
| H21b | scenario-any | +0.43 [−0.28, +0.96] | −0.11 [−0.59, +0.55] |
| H21b | scenario-majority | +0.27 [−0.13, +0.77] | −0.34 [−0.71, +0.40] |
| H21b | pair-any | +0.33 [−0.18, +0.80] | −0.12 [−0.44, +0.48] |
| H27 x3 | route | +1.01 [−0.41, +1.68] | +0.67 [−0.30, +1.34] |
| H27 x3 | scenario-any | +0.51 [−0.42, +1.12] | +0.39 [−0.34, +0.93] |
| H27 x3 | scenario-majority | +0.72 [+0.07, +1.12] | +0.45 [−0.12, +0.85] |
| H27 x3 | pair-any | +0.48 [−0.27, +0.94] | +0.36 [−0.21, +0.79] |

One interval, three-seed H27 scenario-majority against B3-behaviour, clears 0. It is one of 16 uncorrected intervals
and carries no reading.

### The paired gap, three-seed H27 minus H21b

| Row | route (D27) | scenario-any | scenario-majority | pair-any |
|---|---|---|---|---|
| m23 | +0.67 [−0.21, +1.38] includes | +0.42 [−0.18, +0.92] includes | +0.56 [−0.28, +1.11] includes | +0.36 [−0.17, +0.75] includes |
| m40 | +0.13 [−0.70, +1.03] | +0.06 [−0.63, +0.91] | +0.06 [−0.52, +0.60] | +0.38 [−0.37, +0.94] |
| j09 | +0.25 [−0.19, +0.47] | +0.15 [−0.07, +0.34] | +0.31 [−0.17, +0.54] | +0.17 [−0.06, +0.31] |
| query-mean | +0.43 [−0.26, +1.05] | +0.21 [−0.21, +0.57] | +0.63 [−0.15, +1.12] | +0.03 [−0.26, +0.42] |
| img-mean-allseq | −0.57 [−1.24, +0.04] | −0.54 [−0.94, −0.02] edge | −0.30 [−0.65, +0.14] | −0.57 [−0.87, −0.01] edge |
| B3-behaviour | +0.30 [−0.17, +1.51] | +0.33 [−0.32, +0.95] | +0.12 [−0.30, +0.51] | +0.21 [−0.27, +0.75] |
| B3-infraction | −0.27 [−0.60, +0.38] | −0.09 [−0.38, +0.35] | −0.23 [−0.50, +0.28] | −0.11 [−0.32, +0.27] |

m23's collapsed gaps keep 62% (scenario-any), 84% (scenario-majority) and 54% (pair-any) of the route gap. All other
rows' gaps include 0 except img-mean-allseq, whose upper end comes within 0.02 of 0 in two cells (edge, no reading).

## Part 3: one seed per pair against whole pairs, at a matched failing count

The single-seed arm keeps one seed label per pair (200 sub-pools, about 198 routes and 100 pairs). The control keeps
every seed of a random set of whole pairs with exactly the same number of failing routes (about 197 routes and 33
pairs). Each cell gives the median over 200 sub-pools and the 2.5th to 97.5th percentile.

| Pool | Arm | Failing (median) | Floor | m23 ratio | B3-behaviour | B3-infraction | m23 − B3-beh. | share m23 above B3-beh. |
|---|---|---|---|---|---|---|---|---|
| H21b | one seed per pair | 58 | 0.132 | 1.46 [1.19, 1.92] | 1.09 [0.88, 1.47] | 1.66 [1.43, 1.90] | +0.38 [+0.04, +0.80] | 0.99 |
| H21b | whole pairs | 58 | 0.113 | 1.55 [0.84, 2.55] | 1.14 [0.72, 2.07] | 1.90 [1.33, 2.63] | +0.34 [−0.35, +1.33] | 0.80 |
| H27 x3 | one seed per pair | 63 | 0.125 | 1.87 [1.55, 2.24] | 1.29 [1.04, 1.57] | 1.46 [1.22, 1.71] | +0.57 [+0.17, +1.09] | 1.00 |
| H27 x3 | whole pairs | 63 | 0.106 | 2.26 [0.90, 3.14] | 1.49 [0.79, 2.69] | 1.82 [1.13, 3.06] | +0.63 [−1.07, +1.71] | 0.82 |

The one-seed-per-pair sub-pools share most of their pairs and differ only in which seed each pair keeps, so their
spread is narrow and is not a confidence interval.

Decomposition: total T = full − single = size part (full − control) + copy part (control − single).

| Pool | Quantity | Full | Control | Single | T | Size part | Copy part | Copy share | R3 |
|---|---|---|---|---|---|---|---|---|---|
| H21b | m23 ratio | 2.11 | 1.55 | 1.46 | 0.64 | 0.56 | 0.09 | 0.13 | pool size carries it |
| H27 x3 | m23 ratio | 2.78 | 2.26 | 1.87 | 0.90 | 0.52 | 0.39 | 0.43 | seed copies carry part of it |
| H21b | m23 lead over B3-beh. | 0.63 | 0.34 | 0.38 | 0.25 | 0.29 | −0.04 | −0.16 | pool size carries it |
| H27 x3 | m23 lead over B3-beh. | 1.01 | 0.63 | 0.57 | 0.44 | 0.38 | 0.06 | 0.14 | pool size carries it |

The lead's reading is clear. The ratio's is not: the pools give different labels. On H21b the 200 single-seed draws
are seed-repeat-inflation's own (gate 5), and its recorded medians (0.38 lead) are reproduced; the whole-pair control
here is new and replaces that report's 33-pair control, which did not match the failing count.

## What this changes

- Seed-repeat-inflation's H21b finding, that merging copies cuts m23's ratio mostly through the floor and that the
  lead follows pool size, now also holds on a fresh three-seed pool of the same shape.
- The D27 gap for m23 (three-seed H27 above H21b, interval including 0) does not depend on whether copies are counted
  once. So the gap does not come from seed copies, and it stays inside the bootstrap noise in every cell.
- With copies counted once, every row's ratio is 0.28 to 0.99 lower than at route level, mostly through the floor.
  Leads between rows shrink too: m23's lead over B3-behaviour falls by 0.20 to 0.36 on H21b and by 0.29 to 0.53 on
  three-seed H27. Route-level ratios in this project are therefore the higher reading of the two.

## Limits

- Post hoc: every outcome on both pools was known, and D26's collapsed three-seed scores had been seen.
- H21b is the pool m23 was selected on, so its numbers are in-sample.
- Stored axes were fit on all seeds. Collapsing or restricting them is a rescore, not what a method fit on one seed per
  pair would give.
- The pools differ in units (six against five) and in GPUs (three-seed H27's seeds 28 and 29 drove on A5000s), so the
  paired gap compares pools that differ in both.
- Fixed-axes percentile intervals were biased low on both pools (D27, floor-ratio-ci), and more so after a collapse.
  All intervals here are descriptive and uncorrected for multiplicity.
- The control matches failing routes, not total routes or pairs (both are printed above).

## Reproduce

    export OMP_NUM_THREADS=3 MKL_NUM_THREADS=3 OPENBLAS_NUM_THREADS=3 VECLIB_MAXIMUM_THREADS=3 PYTHONPATH=src
    /opt/miniconda3/bin/python results/h21/h27-three-seed-seed-repeat/run.py > results/h21/h27-three-seed-seed-repeat/run.log
    /opt/miniconda3/bin/python -m pytest -q tests/test_h27_three_seed_seed_repeat.py

One run took 10.5 minutes on the laptop.

## Consistency note, 2026-12-20 (consistency round 5)

Part 2's bullet read "a factor of 1.25 to 1.61"; the largest stored factor is 1.6047 (three-seed pair-any floor
over the route floor, `results.json`, `part2.cells`), so it is 1.60, as the table prints. No other number changes.
