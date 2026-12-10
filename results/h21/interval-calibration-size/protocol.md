# Does the interval-calibration finding depend on sub-pool size? (protocol)

**Post hoc, descriptive.** Written 2026-12-09 before any coverage below exists. Before this file, only three things
ran: gates 1 and 2 (below; `run.log`), and a timing probe of one sub-pool per size (f = 0.3: 178 routes, 46 failing,
10 s; f = 0.7: 414 routes, 130 failing, 46 s; B = 1,000, measured under a load average near 7). The probe built
intervals for one sub-pool but compared nothing with the truth. This is a rescore of logged rows, not a try: the
`VARIANTS.md` count does not change. It uses H21b (dev seeds 24 to 26) only. H27 data is not read, used or reported.
Nothing here changes H27's locked `no_conclusion`.

## Why

`results/h21/interval-calibration/` (protocol b9b6d1d, result cf5be8a; below "the first test") drew 300 real
sub-pools of 50 of H21b's 100 pairs. It found that BCa and basic overcorrect m23's and m40's lower end (m23 lower-end
miss 0.123 and 0.103, against 0.025), that the percentile lower end never overcorrected, and real-to-bootstrap spread
ratios of 1.12 (m23), 1.13 (m40), 0.71 (j09), 0.96 (B3-behaviour) and 0.79 (B3-infraction). Its report says:
"Calibration was tested only at 50 pairs; every reading used 100-pair pools." This analysis repeats the test at 30
and 70 pairs, to see whether the lower-end calls and the spread ratios move toward or away from the 100-pair case.

## What is the same as the first test

Everything except the size, the number of sub-pools, the number of draws and the seeds. `run.py` imports the first
test's `run.py` and uses its functions unchanged: `h21b` (pool, 6 primary units, 100 pairs with `-sNN` stripped,
prereg A1), `ratio_draws` (rows by `floor-ratio-ci`'s `row_scores`, the point floor by `chance.method_free_floor`,
draw floors by `floor-ratio-ci`'s `weighted_floor`), `jackknife` (leave one pair of the sub-pool out, floors by
`bca-floor`'s `common_keys_floor`), `intervals` (percentile, basic and BCa by `bca-floor`'s `cell`), `rescale`,
`side`, `clopper_pearson`, `coverage`, `method_call` and `summarise`. Axes and units are fixed at the full pool's fit.
Rows: m23, m40, j09, B3-behaviour, B3-infraction. A draw with an undefined ratio is left out and counted; an undefined
BCa interval counts as a miss and is counted.

## Sizes, sub-pools and draws (fixed now)

- **Fractions:** f = 0.3 (30 pairs, about 178 routes) and f = 0.7 (70 pairs, about 415 routes). f = 0.5 is not rerun;
  the first test's 300 sub-pools are its reading.
- **N = 100 sub-pools per size.** Sub-pool k of size n = 100 f is the k-th of
  `numpy.random.default_rng((20261209, n)).choice(sorted pairs, n, replace=False)`, repeated 100 times in order.
- **B = 1,000 bootstrap draws per sub-pool.** Draws by `default_rng((20261209, n, k)).integers(0, n, size=(1000, n))`;
  floor seeds `default_rng((20261209, n, k, b))`; jackknife keys `default_rng((20261210, n, k))`, 2,000 by 174.
  The seed prefixes carry n, so the two sizes and the first test use separate streams.
- **Why N and B are smaller than the first test's 300 and 2,000:** the compute cap (below). B = 1,000 puts the 2.5th
  percentile on the 25th draw instead of the 50th, which adds Monte Carlo noise to each end; it is a known difference
  from the first test (Limits).

## Finite-population rescaling, per size

A sub-pool of n of the N = 100 pairs, drawn without replacement, varies around the full pool less than a sample of n
from an unlimited supply. For a mean, the variance shrinks by the finite-population factor 1 − n/N = 1 − f (the
first test's choice; the exact (N − n)/(N − 1) differs by under 0.01 here). The bootstrap imitates the unlimited
supply. So every end is rescaled about the sub-pool point before coverage is read: end' = θ̂ + c (end − θ̂), with

    c = √(1 − f):  f = 0.3 → c = √0.7 ≈ 0.837;  f = 0.5 → √0.5 ≈ 0.707 (first test);  f = 0.7 → √0.3 ≈ 0.548.

- **Primary:** coverage with rescaled ends.
- **Secondary:** raw ends, read against the coverage that a perfectly calibrated unrescaled normal interval would give:
  2Φ(1.96 / c) − 1 ≈ 0.981 (f = 0.3), 0.994 (f = 0.5), 0.9997 (f = 0.7). Descriptive only.

The rescaling is exact for a mean and approximate for a ratio, and it scales the bootstrap's downward shift by c as
well. The first test found it fits j09 only. Its error grows with f, since c falls from 0.84 to 0.55.

## What is reported, per size, method and row

1. Two-sided coverage, lower-end miss rate (truth below the lower end: the interval sits too high, the correction
   overcorrects) and upper-end miss rate (truth above the upper end), each with an exact Clopper-Pearson interval at
   95% and at the Bonferroni level 1 − 0.05/15 ≈ 99.67%. The 15 cells (3 methods by 5 rows) are one family per size,
   as in the first test, so each size's calls are made on the same terms as the 50-pair calls.
2. Real against bootstrap shift and spread, as the first test: mean and SD over sub-pools of (sub-pool point − truth),
   mean of (bootstrap median − sub-pool point) and mean bootstrap SD. Plus **the spread ratio** real SD / mean
   bootstrap SD, and the same divided by c. The finite-population argument predicts a spread ratio of c, so the
   quotient is 1 when the bootstrap's spread is right for an unlimited supply.
3. Undefined draws and undefined BCa intervals, counted.
4. The f = 0.5 cells copied from the first test's `results.json` (N = 300, B = 2,000) beside them, and for the lower-end
   miss rates also recounted on its first 100 sub-pools (k = 0 to 99), so that N is matched.

## Decision rules (copied from the first test, applied at each size)

- A method is **calibrated in a row** if the Bonferroni Clopper-Pearson interval of its rescaled two-sided coverage
  contains 0.95; it **under-covers** if the interval is wholly below 0.95 and **over-covers** if wholly above.
  **Calibrated** if so in all 5 rows; **calibrated in some rows** otherwise, naming them.
- A method **overcorrects** in a row if the Bonferroni interval of its lower-end miss rate lies wholly above 0.025.
- A method is **biased low** in a row if the Bonferroni interval of its upper-end miss rate lies wholly above 0.025.

With N = 100, an overcorrection call needs at least 9 lower-end misses of 100 (the smallest count whose Bonferroni
lower bound exceeds 0.025). Zero misses give the interval [0.000, 0.062]. So a size where a method does **not**
overcorrect is "overcorrection not shown", not "calibrated", unless the miss rate is near 0.025.

## The question, and how the answer is read (fixed now)

**At 30, 50 and 70 pairs, do BCa and basic overcorrect m23's lower end, and does the percentile lower end stay
calibrated (not overcorrect)?** Read on the rescaled ends, by the rules above, at each size. Then, in order:

1. **BCa and basic overcorrect m23 at 30 and at 70 pairs, as at 50.** The overcorrection is not specific to 50
   pairs. The first test's reading of `bca-floor` (a) (the reversal of "inside" does not stand) holds across 30 to 70
   pairs, and the report says the 100-pair readings are more likely than not to share it; 100 pairs is still not
   tested. This strengthens `research/findings.md` item 5, which gets one sentence.
2. **They overcorrect m23 at 30 but not at 70, and m23's lower-end miss rate falls from 30 to 50 to 70.** The 50-pair
   call may be a small-pool effect that fades toward 100 pairs. The report says that the bca-floor reversal is then
   not ruled out at 100 pairs, and findings item 5 gets one sentence saying so.
3. **Any other pattern** (for example overcorrection at 70 but not at 30, or a non-monotone miss rate) is reported as
   it is, with no trend reading, and item 5 is not changed unless the 70-pair call contradicts it.
4. **Percentile:** if its lower end overcorrects in m23 at no size, the percentile "inside" reading rests on a lower
   end that was not too high at any tested size. If it overcorrects in m23 at any size, the report says the
   "inside" reading loses that support at that size.

The raw-end overcorrection calls are read beside the rescaled ones. At f = 0.7, c = 0.55 makes the rescaled ends
much tighter than the raw ends, so a call that holds on rescaled ends only is marked as resting on the rescaling.

**Spread ratio, descriptive:** for each row, whether the spread ratio over c moves toward 1 or away from it from 30
to 50 to 70 pairs. No rule reads it.

## Gates, checked before any coverage (passed, `run.log`)

1. **Truth.** The full pool's five ratio points, computed by this code with weight 1 on every route, equal the first
   test's `results.json` truth within 1e-9 (which equals `bca-floor/ratios.json` H21b within 1e-9, per the first
   report).
2. **Same code path.** This file's `subpool_pairs` and `subpool`, given f = 0.5, B = 2,000 and the first test's seed
   prefixes (20261209) and (20261210), reproduce the first test's sub-pool 0 record: its pairs, route and failing
   counts, floor, and every point, median, SD, undefined count, percentile, basic and BCa end, z0 and acceleration
   for all five rows, 114 values, within 1e-9.
3. **Arithmetic.** The sub-pool draws, their sizes and seeds, and the rescaling factor get unit tests
   (`tests/test_interval_calibration_size.py`); the coverage arithmetic is the first test's, already tested.

## Limits, known now

- **Size and fraction move together.** The pool is fixed at 100 pairs, so n = 30, 50, 70 is f = 0.3, 0.5, 0.7. A trend
  over these three points mixes "more pairs" with "a larger share of a fixed pool". The readings' setting, a 100-pair
  pool from an unlimited supply, has f near 0 and n = 100, which no sub-pool here matches. The trend is an
  extrapolation, not a test at 100 pairs.
- **The truth is a 100-pair value,** not the unlimited-supply value. Refit rows score higher on bigger pools
  (pool-size test f231a1e), so part of the real shift at each size is that pool-size effect.
- **N = 100 and B = 1,000** against 300 and 2,000 at f = 0.5. Intervals per cell are wider than in the first test,
  and B = 1,000 adds noise to the ends.
- **The rescaling is approximate,** and more so at f = 0.7.
- **One population, fixed axes, in-sample rows,** as the first test.

## Compute (fixed now)

Estimate from the probe: 100 × (10 s + 46 s) ≈ 5,600 process-seconds, about 47 minutes on 2 processes; the cap is
about 60 minutes on at most 2 processes. Each shard takes every other job of the list (f = 0.3 sub-pools 0 to 99,
then f = 0.7 sub-pools 0 to 99), so each gets 50 of each size. BLAS is pinned to one thread (the first test's
`run.py` sets it). Shard files are written after every sub-pool and kept after the merge.

    PYTHONPATH=src nice -n 10 /opt/miniconda3/bin/python results/h21/interval-calibration-size/run.py gate
    for k in 0 1; do PYTHONPATH=src nice -n 10 /opt/miniconda3/bin/python results/h21/interval-calibration-size/run.py shard $k 2 & done; wait
    PYTHONPATH=src nice -n 10 /opt/miniconda3/bin/python results/h21/interval-calibration-size/run.py merge 2

## Outputs

`run.py`, `results.json` (per-sub-pool records and per-size summaries), `shards/` (kept), `run.log`, `report.md`, and
`tests/test_interval_calibration_size.py`.
