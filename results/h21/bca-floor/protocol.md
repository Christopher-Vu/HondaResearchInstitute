# Bias-corrected intervals for the floor ratios (protocol)

**Post hoc, descriptive.** Written 2026-12-09 before any interval below exists. Standing backlog item 4. These are
rescores of rows already logged, not new tries: the `VARIANTS.md` tries count does not change. Nothing here changes
H27's locked `no_conclusion`, and no number here will be called significant or a finding.

## Why

Three analyses put pair-bootstrap percentile intervals on floor ratios: `results/h21/floor-ratio-ci/`,
`results/h21/per-seed-floor/` and `results/h21/two-seed-floor/`. In every cell the bootstrap median sits 0.10 to 0.64
below the point. A resampled pool holds fewer distinct failing routes, so its random floor rises and the ratio falls.
So the percentile intervals are biased low, and all three reports call the rules built on them weak. This analysis
puts two standard corrected intervals on the same draws and rechecks three conclusions with them.

## Pools, inputs and axes

The same inputs and axes the three analyses used. Axes and units are held fixed across draws at the full pool's fit.

| Pool | Routes and manifest | Axes |
|---|---|---|
| H21b (seeds 24-26) | `results/h21/h21b/` | `results/h21/h21b/axes/` |
| H27 (seeds 27, 28) | `results/h27/` | `results/h27/axes/` |
| no24, no25, no26 | `robust-h21b/pool_inputs.py subset` of `results/savio/f2d-h21b/pooled/` with `results/h21/h21b/routes.jsonl` and `results/h21/robust-h21b/manifest.json`, as `two-seed-floor/run.py` | `results/h21/robust-h21b/<pool>/axes/` (`two-seed-floor` checked its rebuild equals these) |
| s24, s25, s26 | the same subset, manifest `results/h21/h21b/manifest.json`, as `per-seed-floor/run.py` | `results/h21/robust-h21b/s2N/axes/` (`per-seed-floor` gate 3 checked its refit equals these) |
| s27, s28 | the same subset of `results/savio/f2d-h27/pooled/` with `results/savio/f2d-h27/res/` | refit with `h27-fresh-seeds/axes.sh`, as `per-seed-floor/run.py`; no committed copy exists |

**Rows:** m23, m40, j09, B3-behaviour, B3-infraction. **Metric:** as `floor-ratio-ci/run.py` Part 1: units are the
full pool's primary units (`units_rule`, Wall excluded); a row's score is `pooled_row(...)["rank_averaged"]`; the
point floor is `method_free_floor(failing_gaps, 2000, 0)["best_size_mean"]`; the ratio is score over floor.

## Bootstrap draws

Exactly `floor-ratio-ci/run.py`'s `bootstrap`, imported, not copied: 2,000 draws of
`build_pool(models, 2000, seed=0)`, resampling unit the Fail2Drive pair (manifest `pair` with `-sNN` stripped,
prereg A1), axes and units fixed, floor recomputed inside every draw by `weighted_floor` with inner seed
`numpy.random.default_rng((1, b))`. A draw whose ratio is undefined (score and floor both 0, as in 2 of seed 24's
draws) is left out and counted, as `per-seed-floor` deviation D1 did.

## Intervals per cell (pool by row), 95%

1. **Percentile** (as before): 2.5th and 97.5th percentile of the defined draws.
2. **Basic** (reverse percentile): [2θ̂ − q97.5, 2θ̂ − q2.5], θ̂ the point.
3. **BCa** (bias-corrected and accelerated, Efron and Tibshirani 1993, §14.3):
   - Bias correction z0 = Φ⁻¹(p), p = (#{θ*_b < θ̂} + #{θ*_b ≤ θ̂}) / (2B) over the B defined draws (scipy's
     convention).
   - Acceleration a from a jackknife over pairs: for each pair i, the ratio on the pool with pair i removed (all its
     seeds; every other route weight 1). a = Σ U_i³ / (6 (Σ U_i²)^1.5), U_i = mean_j θ_(j) − θ_(i).
   - Ends: percentiles α1 = Φ(z0 + (z0 + z.025)/(1 − a(z0 + z.025))) and α2 likewise with z.975, read off the
     defined draws by linear interpolation (`numpy.percentile`, as scipy).
   - **Jackknife floor.** The jackknife needs the floor on each leave-one-pair-out pool. `method_free_floor` reseeds
     on a pool of different size, so its Monte Carlo noise would be of the same order as the leave-one-out changes
     and would swamp a. Instead each pool draws one fixed set of uniform keys (2,000 × failing routes, seed
     `numpy.random.default_rng((2, 0))`); a leave-one-out pool drops the removed routes' columns and ranks the rest,
     so every leave-one-out floor uses the same random partitions of the routes it shares (common random numbers).
     Sizes and scoring are `chance.floor_sizes` and `floor-ratio-ci`'s `random_axes_scores`, imported. The row score
     on a leave-one-out pool is `pooled_row` with 0/1 weights, exact.
   - The BCa function is checked against `scipy.stats.bootstrap(method="BCa")` on a known case in a unit test.
   - **Flags fixed now.** BCa is undefined if p is 0 or 1 or any jackknife value is undefined. An end is flagged
     **unstable** if its level α1 < 0.005 or α2 > 0.995 (fewer than 10 of 2,000 draws beyond it).

## Gates, checked before any corrected interval is computed

The run stops if any fails.

1. **Points.** Every cell's point (and floor) equals the recorded one within 1e-6: H21b and H27 against
   `floor-ratio-ci/ratios.json` (j09: `pool-size/draws.json` n100-full and `results/h27/read.json`); no24-no26 against
   `two-seed-floor/ratios.json`; s24-s28 against `per-seed-floor/ratios.json`.
2. **Draws.** Every recorded percentile summary (median, 2.5th, 97.5th) is reproduced within 1e-6, so the draws are
   the same draws. H21b j09 and H27 j09 had no recorded interval and are exempt.

## Conclusions rechecked, and the decisions, fixed now

BCa is the primary corrected interval and basic the secondary. Where they give different readings, the report says
the answer depends on the correction and gives both. A reading that rests on an end flagged unstable says so.

- **(a) H27's m23 against no24's lower end** (`two-seed-floor` Q1, read "inside" on percentile ends). H27's m23 is
  **below no24's corrected range** if H27's m23 point is below no24's m23 BCa lower end; otherwise **inside**. Same
  rule with the basic lower end as the secondary.
- **(b) Is either fresh seed unusual against seeds 24-26** (`per-seed-floor` rule, read "neither unusual" on
  percentile ends). Per row, L = the lowest BCa lower end of seeds 24, 25, 26. A fresh seed (27 or 28) is
  **unusual** if its point is below L; the reading is both, one (named) or neither. m23 is the primary row and
  B3-infraction (no fit) the control, read as in the per-seed protocol; m40, j09 and B3-behaviour descriptively.
  Same rule with basic lower ends as the secondary. The rule stays one-sided, as the original: it asks about a drop.
- **(c) Does the pooled H21b m23 interval still exclude 1.0** (percentile [1.06, 2.63]). **Still excludes** if the
  BCa lower end is above 1.0; otherwise **no longer excludes**. Same with basic as the secondary.

## Limits, known now

- Both corrections assume the bootstrap's distortion mirrors the real sampling distortion. Here the downward shift
  comes from duplicated pairs, which a real pool never has, so a correction may overcorrect or undercorrect; there is
  no ground truth in this design to tell which.
- Basic intervals can be wide and can reach below 0 when the bootstrap is skewed; that is reported, not trimmed.
- Fixed axes omit fit noise (`floor-ratio-ci` D1 showed refitting moves refit rows up).
- Seeds 24-26 and H21b are in-sample: m23 was selected with them visible. Seed 28 drove on A5000s.
- No multiplicity correction: 10 pools by 5 rows are read together and no claim rides on any cell.

## Outputs

`run.py`, `ratios.json`, `report.md` (table of point, percentile, BCa and basic per cell, then the rechecks, each
marked measured), `run.log`, and `tests/test_bca_floor.py`. At most 3 worker threads.

    PYTHONPATH=src /opt/miniconda3/bin/python results/h21/bca-floor/run.py --workers 3
