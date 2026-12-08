# Bootstrap intervals for floor ratios (protocol)

**Post hoc, descriptive.** Written 2026-12-08 before any interval below exists. The ratios it covers were already
read as points: H21b m23 2.11 (`results/h21/pool-size/report.md`), H27 m23 1.27, m40 1.38, B3-infraction 1.89,
B3-behaviour 1.19 (`results/h27/report.md`). Nothing here changes H27's locked `no_conclusion`.

**Ratio.** A row's rank-averaged best-match score on the pool's primary units divided by the best-size random floor,
exactly as `docs/research/experiments/h27-fresh-seeds/read.py` defines both. Rows: m23, m40, B3-infraction,
B3-behaviour.

## Pools

- **H21b**, three SimLingo seeds: routes and manifest `results/h21/h21b/`, axes `results/h21/h21b/axes/`; refit
  inputs `results/savio/f2d-h21b/pooled/`. 593 scored routes, 100 pairs.
- **H27**, fresh seeds 27 and 28: routes, manifest and axes `results/h27/` (fit on the full fresh pool by Savio job
  42759540). 393 scored routes, 100 pairs. `results/savio/f2d-h27/pooled/` in this clone has no `cache-w50.npz`, so
  H27 rows **cannot be refit here**; H27 is resampled with its axes held fixed.

## Part 1: pair-bootstrap interval of each ratio, per pool

- **What is resampled.** Fail2Drive pairs: the manifest `pair` with any `-sNN` suffix stripped (`score_views.pair_key`,
  prereg A1). 100 pairs drawn with replacement, all seeds of a drawn pair come with it, each route weighted by the
  times its pair was drawn. 2,000 draws, `score_views.build_pool(models, 2000, seed=0)`, the same draws as the scorer's
  existing intervals. Draw 0 is the full pool and gives the point.
- **Axes** are held fixed (no refit). **Units** are held fixed at the full pool's primary units
  (`units_rule` admitted, minus Wall): 6 on H21b, 7 on H27. Row scores per draw: `score_views.pooled_row`, which
  weights routes inside the Jaccard.
- **Floor recomputed inside every draw.** Random axes are drawn from the failing routes present in the draw
  (weight > 0), and their Jaccard with each unit is weighted by the same pair counts. So a duplicated route is never
  split, the same way the row scorer treats it. The construction is null 2 of `results/h21/chance-floor/chance.py`:
  10 disjoint random axes of s routes, rank-averaged best match, mean over units.
- **Best size chosen inside every draw.** Sizes are `chance.floor_sizes(n)` with n the number of distinct failing
  routes present in that draw. Each size gets 2,000 inner random draws; the same 2,000 permutations serve every size
  within a bootstrap draw (as in `chance.py`, where every size restarts the same seed). Inner seed for bootstrap draw b
  is `numpy.random.default_rng((1, b))`. The floor is the max over sizes of the inner mean.
- **Point** (draw 0) uses `chance.method_free_floor(…, 2000, 0)` unchanged, so it reproduces the recorded ratios.
- **Interval:** 2.5th and 97.5th percentile of the ratio over draws 1 to 2,000. The bootstrap median is reported next
  to the point: fewer distinct failing routes per draw can move the floor, so a median far from the point would mean
  the percentile interval is biased, and the report will say so.

## Part 2: H27 minus H21b at matched pool size

The pool-size test (f231a1e) showed refit rows' ratios grow with pool size, so H27 is compared with H21b cut to its
size, not with the full H21b pool.

- **Matched size:** 67 of H21b's 100 pairs (3 seeds each, about 400 routes), against H27's 100 pairs of 2 seeds (393
  routes). This is the 67-pair size the pool-size report matched to H27.
- **H21b side, the pool-size draws approach:** 2,000 draws of 67 pairs without replacement,
  `numpy.random.default_rng(0).choice(sorted pairs, 67, replace=False)` repeated. Each draw cuts `cache.npz` and
  `cache-w50.npz` to the drawn pairs (`pool-size/run.py`'s `cut_npz`), refits the four rows with the exact command
  lines of `h27-fresh-seeds/axes.sh` (m15-source, route-L8, m39-source, route-L20, b3_behaviour, b3_infraction,
  pool_axes m23 and m40; j09 and the two descriptive rows are skipped, being unused), then scores as `read.py` does:
  units re-admitted by `units_rule` on the drawn pairs, floor `method_free_floor(…, 2000, 0)` with its best size
  chosen inside the draw.
- **H27 side:** Part 1's pair-bootstrap draws.
- **Difference:** draw b of H27 minus draw b of H21b-67, b = 1 to 2,000 (independent streams). Percentile 95%
  interval. Point: H27's point minus the H21b-67 median.
- **Also reported:** the share of H21b-67 draws at or below H27's point ratio, and H21b-67's 2.5th to 97.5th range.
- **Sensitivity, fixed now.** 67 of 100 pairs without replacement overlap heavily between draws, so their spread
  understates a fresh 67-pair pool's. The standard finite-population factor for a mean is 1 − 67/100 on the
  variance. As a sensitivity check only, the H21b-67 draws are stretched about their median by
  1/√0.33 ≈ 1.74 and the difference interval recomputed.
- **Cross-check:** one of the refit draws is repeated on the pair set of `pool-size/draws.json` n67-d0; its four
  ratios must equal the recorded ones.

## How it will be read

- **H27's m23 drop is outside H21b's matched-size noise** if the m23 difference interval lies wholly below 0.
  Otherwise it is inside. The same rule is applied to m40, B3-infraction and B3-behaviour, to see whether the
  finalists differ from the unsearched rows.
- The sensitivity interval is reported beside it; if the two disagree, the report says the answer depends on the
  finite-population correction.
- These are descriptive intervals, not tests; there is no multiplicity correction and no claim rides on them.

## Limits, known now

- H27's interval holds axes fixed, so it omits fit noise; H21b-67's includes it. The difference interval is
  therefore too narrow on H27's side.
- Part 1 holds units fixed; Part 2's H21b side re-admits them. Both follow the existing code they reuse.
- Pairs of three seeds (H21b) and two seeds (H27) are matched on routes, not on pairs.
- H21b is the pool m23 was selected on; its intervals are in-sample.
- Compute: about 2,000 × 10 s of refits on this laptop, run 8 at a time.

## Outputs

`run.py` (one command, below), `ratios.json`, `refit-draws.json` (the 2,000 H21b-67 draws, kept so a rerun reuses
them), `report.md`.

    PYTHONPATH=src /opt/miniconda3/bin/python results/h21/floor-ratio-ci/run.py
