# Are the bootstrap floor-ratio intervals calibrated? (protocol)

**Post hoc, descriptive.** Written 2026-12-09 before any coverage below exists. Only a timing probe ran before this
file (one 50-pair sub-pool's floor, about 0.015 s per bootstrap draw on one core; no interval and no coverage). This
is a rescore of logged rows, not a try: the `VARIANTS.md` count does not change. It uses H21b (dev seeds 24 to 26)
only. H27 data is not read, used or reported. Nothing here changes H27's locked `no_conclusion`.

## Why

`results/h21/bca-floor/report.md` found that the percentile, BCa and basic intervals on the floor ratios disagree a
lot. A resampled pool duplicates pairs, so it holds fewer distinct failing routes and its random floor rises. The
report said that its design "cannot test whether a correction overcorrects". This analysis tests it.

The idea: a real sub-pool never duplicates a pair. Draw many real sub-pools from H21b without replacement. The
full-pool ratio is then a known truth for every sub-pool. Each sub-pool gets its own bootstrap and its own three
intervals, built exactly as the prior analyses built them on their pools. Coverage is the share of sub-pools whose
interval contains the full-pool ratio.

## Pool, rows and ratio

As `bca-floor` for its H21b pool. Routes and manifest `results/h21/h21b/`, axes `results/h21/h21b/axes/`, 593
routes, 100 pairs (manifest `pair` with `-sNN` stripped, prereg A1). Rows m23, m40, j09, B3-behaviour, B3-infraction.
Units are the full pool's 6 primary units. The ratio is the row's `pooled_row(...)["rank_averaged"]` over the
best-size random floor.

**Axes and units are held fixed at the full pool's fit**, as `bca-floor` does. A sub-pool is the full model with
route weight 1 for routes of its pairs and 0 otherwise. So each sub-pool is scored exactly the way a bootstrap draw is
scored (`pooled_row` with weights; a route of weight 0 is absent from every Jaccard).

**Truth.** The full-pool ratio per row (the H21b point). Gate 1 checks it.

## Sub-pools

- **Fraction:** one, f = 0.5. Each sub-pool is 50 of the 100 pairs, all three seeds of each, about 297 routes.
- **Number:** N = 300 sub-pools. `numpy.random.default_rng(20261209).choice(sorted pairs, 50, replace=False)`,
  repeated 300 times in order. Sub-pools are independent draws from the one H21b pool; they may share pairs.
- **Sub-pool point:** the row score with 0/1 weights over the floor `chance.method_free_floor(failing gaps of the
  present failing routes, 2000, 0)["best_size_mean"]`, the same point rule every prior pool used.

## Each sub-pool's bootstrap and intervals

- **Draws:** B = 2,000, as every prior analysis. Draw b resamples the sub-pool's 50 pairs with replacement:
  `numpy.random.default_rng((20261209, k)).integers(0, 50, size=(2000, 50))` for sub-pool k. Each route is weighted
  by the times its pair was drawn.
- **Floor in every draw:** `floor-ratio-ci`'s `weighted_floor`, imported, with inner seed
  `numpy.random.default_rng((20261209, k, b))`. Rows by `floor-ratio-ci`'s `row_scores`, imported.
- **Intervals, 95%**, by `bca-floor`'s functions, imported:
  1. **Percentile:** 2.5th and 97.5th percentile of the defined draws.
  2. **Basic:** `bca-floor`'s `basic`.
  3. **BCa:** `bca-floor`'s `bca`. Its jackknife is over the sub-pool's 50 pairs (leave one pair out, 0/1 weights),
     with floors by `bca-floor`'s `common_keys_floor` on uniform keys from `numpy.random.default_rng((20261210, k))`
     (2,000 by 174 failing routes; the absent columns are dropped).
- A draw whose ratio is undefined (score and floor both 0) is left out and counted, as before. A BCa interval that is
  undefined (`bca` returns none) counts as a miss and is counted separately.

## Finite-population rescaling (primary) and raw intervals (secondary)

The sub-pools are half of a finite pool. Their real spread around the full-pool ratio is smaller than the spread
from an unlimited supply of pairs, which is what a bootstrap imitates. For a mean the variance shrinks by
1 − f = 0.5. So an unadjusted, perfectly calibrated interval would over-cover here (about 0.994 for a normal
statistic). To remove that, every end is rescaled about the sub-pool point before coverage is read:
end' = θ̂ + c (end − θ̂), with c = √(1 − f) ≈ 0.707.

- **Primary:** coverage with rescaled ends.
- **Secondary:** coverage with raw ends, read against about 0.994, descriptive only.

The rescaling is exact for a mean and approximate for a ratio. It scales the bootstrap's downward shift by c as well.
A shift that comes from duplicated pairs is not a finite-population effect, so this may shrink it too much or too
little. That is a limit, and the secondary column shows how much the reading depends on it.

## What is reported, per method and row

1. **Two-sided coverage:** the share of the 300 sub-pools whose interval contains the truth, with an exact
   Clopper-Pearson interval (`chance.binomial_ci`'s method), at 95% and at the Bonferroni level below.
2. **Lower-end miss rate:** the share where the truth is below the lower end (the interval sits too high: the
   correction overcorrects). **Upper-end miss rate:** the share where the truth is above the upper end (the interval
   sits too low). A calibrated interval has about 0.025 on each side. Every prior reading (bca-floor (a), (b) and (c);
   two-seed-floor Q1; per-seed-floor) compares a point with a **lower end**, so the lower-end miss rate is the number
   that says whether those readings were too eager.
3. **Real against bootstrap shift and spread, descriptive:** the mean and standard deviation over sub-pools of
   (sub-pool point − truth), against the mean over sub-pools of (bootstrap median − sub-pool point) and of the
   bootstrap standard deviation. This says whether the bootstrap's downward shift mirrors any real one.
4. Undefined draws and undefined BCa intervals, counted.

## Decision rule, fixed now

There are 15 coverage cells (3 methods by 5 rows). The call uses Clopper-Pearson intervals at the Bonferroni level
1 − 0.05/15 (about 99.67%), so that a fully calibrated method is not rejected by chance in one cell of 15.

- A method is **calibrated in a row** if that interval of its rescaled two-sided coverage contains 0.95.
  It **under-covers** if the interval is wholly below 0.95 and **over-covers** if wholly above.
- A method is **calibrated** if it is calibrated in all 5 rows; **calibrated in some rows** otherwise, naming them.
- A method **overcorrects** in a row if the Bonferroni interval of its lower-end miss rate lies wholly above 0.025;
  it is **biased low** in a row if the same holds for the upper-end miss rate.
- **What it means for the earlier readings**, fixed now: if BCa (and, separately, basic) does not overcorrect in m23
  and B3-infraction, the bca-floor readings (a), (b) and (c) rest on lower ends that are not too high at this pool
  size. If it overcorrects in m23, readings (a) and (c), which say a point is below an m23 lower end or that a lower
  end clears 1.0, are not supported by a calibrated lower end, and the report says which reading survives with the
  percentile end instead. If the percentile interval is biased low but does not overcorrect, the two-seed-floor and
  per-seed-floor "inside" and "neither unusual" readings are conservative, not wrong.

## Gates, checked before any coverage is computed

The run stops if any fails.

1. **Truth.** The full pool's floor and five ratio points, computed by this code with weight 1 on every route, equal
   `bca-floor/ratios.json` H21b within 1e-6.
2. **Same draws, same method.** This code's bootstrap, given `score_views.build_pool(model, 2000, 0)`'s weights and
   inner seeds `numpy.random.default_rng((1, b))` in place of the sub-pool streams, reproduces `bca-floor`'s H21b
   percentile, basic and BCa ends for all 5 rows within 1e-6. So the intervals tested here are the intervals the
   readings used.
3. **Arithmetic.** The rescaling and the coverage and miss counts get a unit test.

## Limits, known now

- **One pool size.** Sub-pools are 50 pairs. Every reading used 100-pair pools (with 1, 2 or 3 seeds). This checks
  calibration at 50 pairs and 3 seeds only.
- **One population.** Coverage is for sub-pools of this H21b pool. The Clopper-Pearson interval covers the Monte Carlo
  error of 300 sub-pools, not the chance that H21b itself is unusual.
- **The rescaling is approximate** (above).
- **Fixed axes** omit fit noise, as in bca-floor. A refit row on a real smaller pool would also move its axes
  (`floor-ratio-ci` D1), so this checks the intervals as they were computed, not the full uncertainty of a refit row.
- **In-sample.** m23 was selected with seeds 24 to 26 visible; that does not affect coverage of a known truth, but the
  rows are not a random sample of methods.

## Compute

Estimate: 300 sub-pools × (2,000 draws + 50 jackknife floors) ≈ 615,000 floors at about 0.015 s each ≈ 9,200 core
seconds. Run as 6 shard processes (the sandbox blocks Python's process pool) with BLAS pinned to one thread: about
26 minutes, up to 40 under load. Gate 2 adds about 2 minutes.

    PYTHONPATH=src /opt/miniconda3/bin/python results/h21/interval-calibration/run.py gate
    for k in 0 1 2 3 4 5; do PYTHONPATH=src /opt/miniconda3/bin/python results/h21/interval-calibration/run.py shard $k 6 & done; wait
    PYTHONPATH=src /opt/miniconda3/bin/python results/h21/interval-calibration/run.py merge 6

## Outputs

`run.py`, `results.json` (per sub-pool records and the summaries), `report.md`, `run.log`, and
`tests/test_interval_calibration.py`.
