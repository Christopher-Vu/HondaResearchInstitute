# Are the bootstrap floor-ratio intervals calibrated on the three-seed H27 pool? (protocol)

**Post hoc, descriptive.** Written 2026-12-13 before any coverage below exists. Robustness analysis D18 (standing
backlog item 4). This is a rescore of logged rows, not a try: the `VARIANTS.md` count does not change. **Nothing here
chooses, tunes or ranks an interval method or a row on H27,** and nothing here changes H27's locked `no_conclusion`
(`results/h27/report.md`), which reads the two-seed pool only.

Before this file, only three things ran on H27: a read of the pool's shape (below), and a timing probe that scored
the five rows and the floor on 40 bootstrap draws of one random 50-pair H27 sub-pool. The probe built no interval and
did not compare anything with the full-pool ratio.

## Why

`results/h21/interval-calibration/` ("the H21b test") drew 300 real 50-pair sub-pools of H21b and asked whether each
sub-pool's bootstrap intervals contain the full-pool ratio. It found:

1. **No method is calibrated.** On rescaled ends, percentile is calibrated in j09 only; basic and BCa in no row.
2. **BCa and basic overcorrect m23's lower end** (lower-end miss 0.123 and 0.103 against 0.025), and m40's; in no
   other row.
3. **The percentile lower end overcorrects in no row,** and every method is biased low in every row.

`interval-calibration-size` repeated it at 30 and 70 pairs, on H21b again. Both tests used one pool. This analysis
asks the same question of the fresh three-seed H27 pool, so a reader can tell whether the finding is a property of the
interval methods or of H21b.

## Pool (paths verified 2026-12-13)

- **Routes and manifest:** `results/savio/f2d-h27/res3/` (`manifest.json`, `routes.jsonl`), the pool `read3.json`
  was read on. 589 routes, 188 failing, seeds 27 to 29. Its manifest `pair` field carries no seed suffix; pairs are
  keyed by `score_views.pair_key` (which strips `-sNN` in any case, prereg A1). 100 pairs: 93 hold 6 routes, 5 hold
  5, one holds 4 and one holds 2 (lost routes, `results/h27/report.md`).
- **Axes:** `results/h27/axes3/`, the stored fit on the full three-seed pool that `read3.json` scored. Nothing is
  refit. **Axes and units are held fixed at the full pool's fit,** as in the H21b test.
- **Units:** `floor-ratio-ci`'s `primary_units` (`units_rule` primary set, Wall removed): BadParking,
  CustomObstacles, FullyBlocked, PedestriansOnRoad, RightConstruction. These are `read3.json`'s 5 primary units.
  H21b's test used H21b's 6.
- **Rows:** m23, m40, j09, B3-behaviour, B3-infraction (`bca-floor`'s `ROWS`, stems `m23`, `m40`, `j09`,
  `b3_behaviour`, `b3_infraction`), the H21b test's five. `read3.json` also scores query-mean and img-mean-allseq,
  descriptively. They are left out: the H21b test has no cell for them, so they cannot say whether H27 agrees, and
  adding them would change the Bonferroni family from 15 cells.

## Truth

The full three-seed pool ratio per row: the row's `pooled_row(...)["rank_averaged"]` with weight 1 on every route,
over `chance.method_free_floor(failing gaps, 2000, 0)["best_size_mean"]`. Gate 1 checks it against `read3.json`.

## Sub-pools, draws and intervals: the H21b test's, unchanged

`run.py` imports the H21b test's `run.py` and calls its functions; only the pool changes.

- **Sub-pools:** f = 0.5, N = 300. `numpy.random.default_rng(20261209).choice(sorted pairs, 50, replace=False)`,
  repeated 300 times in order (`subpool_pairs`). H27's 100 sorted pair names equal H21b's, so **sub-pool k holds the
  same 50 pairs on both pools**. That is a deliberate paired design: differences between the two tables come from
  the pool, not from which pairs were drawn.
- **Draws:** B = 2,000 per sub-pool, `default_rng((20261209, k)).integers(0, 50, size=(2000, 50))`; floor seeds
  `default_rng((20261209, k, b))`; jackknife keys `default_rng((20261210, k))`, 2,000 by 188 failing routes. These are
  the H21b test's streams (`subpool`).
- **Sub-pool point:** row score with 0/1 weights over `method_free_floor(failing gaps of the present failing routes,
  2000, 0)["best_size_mean"]`. Draw floors by `floor-ratio-ci`'s `weighted_floor`, rows by its `row_scores`.
- **Intervals, 95%,** by `bca-floor`'s functions through the H21b test's `intervals`: (1) percentile, (2) basic,
  (3) BCa with a jackknife over the sub-pool's 50 pairs and floors by `common_keys_floor`.
- A draw whose ratio is undefined (score and floor both 0) is left out and counted. An undefined BCa interval counts
  as a miss and is counted.
- **N and B are the H21b test's.** The timing probe measured about 0.022 s per floor draw under a load average near
  14, so about 47 s per sub-pool; run time does not force a smaller design.

## Rescaling, coverage and calls: the H21b test's, unchanged

- **Rescaled ends (primary):** end' = θ̂ + c (end − θ̂), c = √(1 − 0.5) ≈ 0.707 (finite-population factor; H27 also
  has 100 pairs). **Raw ends (secondary),** read against about 0.994, descriptive.
- **Per method and row:** two-sided coverage, lower-end miss rate (truth below the lower end: the interval sits too
  high, the correction overcorrects), upper-end miss rate (truth above the upper end), each with an exact
  Clopper-Pearson interval at 95% and at the **Bonferroni level 1 − 0.05/15 ≈ 99.67%** (15 cells: 3 methods by 5
  rows). Real against bootstrap shift and spread, and undefined counts, as the H21b test (its `summarise`).
- **Calls** (the H21b test's `coverage` and `method_call`): a method is **calibrated in a row** if the Bonferroni
  interval of its rescaled two-sided coverage contains 0.95, **under-covers** if wholly below, **over-covers** if
  wholly above; **calibrated** if so in all 5 rows. It **overcorrects** in a row if the Bonferroni interval of its
  lower-end miss rate lies wholly above 0.025, and is **biased low** if the same holds for the upper-end miss rate.

## What counts as "H27 agrees with H21b" (fixed now)

Three components, each read on H27's rescaled ends by the calls above. They are the three claims of the H21b test that
`research/findings.md` item 5 and the H21b report rest on.

- **A, no method is calibrated:** no method is called calibrated (in all 5 rows) on H27.
- **B, the corrections overcorrect m23:** BCa and basic are each called overcorrecting in m23 on H27.
- **C, the percentile lower end does not overcorrect:** percentile is called overcorrecting in no row on H27.

The reading, in words:

- **If A, B and C all hold, H27 agrees with H21b.** The report says the finding is seen on two pools of one model,
  so it is not a property of H21b alone; it is still one model.
- **If any fails, H27 disagrees in part,** and the report names which component failed and what that means:
  - **B fails:** the m23 overcorrection is not shown on H27, so it rests on H21b alone, and item 5's "the reversal
    does not stand" has support from one pool only. With N = 300, a component-B call needs at least 18 misses of 300 (the smallest count whose Bonferroni lower bound exceeds 0.025);
    a failure is "overcorrection not shown", not "calibrated".
  - **C fails:** in the named row, the percentile lower end was too high on H27, so the "inside" reading's support
    from a non-overcorrecting percentile end holds on H21b only.
  - **A fails:** a method calibrated in all 5 rows on H27 means "no method is calibrated" was H21b-specific.
- **Clear or not.** The answer is **clear** if the raw ends give the same verdict as the rescaled ends on B and C.
  If they do not, the report marks the component as resting on the rescaling, and `research/findings.md` gets no
  sentence. If the answer is clear, item 5 gets one sentence stating it.
- **Descriptive only, no rule reads it:** the number of the 15 cells whose two-sided call, overcorrection flag and
  biased-low flag each match H21b's; whether m40 repeats H21b's overcorrection; and the shift-and-spread table beside
  H21b's.

## Gates, checked before any coverage is computed

The run stops if any fails.

1. **Truth.** The full pool's floor and five ratios, computed by this code with weight 1 on every route, equal
   `results/h27/read3.json` (`floor.best_size_mean` and `ratios`) within 1e-6. The test
   `tests/test_h27_interval_calibration.py` checks the same.
2. **Same code path.** `run.py` makes one change to the H21b test's `run.py`: its pool loader takes the routes and
   axes folders as arguments, so the same functions read H27. Behaviour on H21b is unchanged. This is checked by
   recomputing the H21b test's sub-pool 0 through the changed code and comparing it with its `results.json` record
   (every point, median, SD, undefined count, interval end, z0 and acceleration, for all 5 rows) within 1e-9.
3. **Arithmetic.** The agreement rule gets a unit test; the coverage arithmetic is the H21b test's, already tested.

## Limits, known now

- **One model.** Both pools are SimLingo. Agreement says the finding is not specific to one pool of this model; it
  says nothing about other models.
- **One sub-pool size,** 50 of 100 pairs, as the H21b test. The readings used 100-pair pools.
- **One population per pool.** The Clopper-Pearson interval covers the Monte Carlo error of 300 sub-pools, not the
  chance that H27 itself is unusual.
- **The unit sets differ** (H27 5, H21b 6), and seeds 28 and 29 drove on A5000s. A difference between the pools
  cannot be traced to either.
- **The rescaling is approximate** (exact for a mean). The H21b test found it fits j09 only.
- **Fixed axes** omit fit noise. On H27 the axes were fit on the full three-seed pool, as on H21b.
- **The pools share their sub-pool pair sets and bootstrap streams,** so their Monte Carlo errors are correlated.
  The two tables are compared descriptively, not tested against each other.

## Compute

300 sub-pools × (2,000 draws + 50 jackknife floors) ≈ 615,000 floors at about 0.022 s ≈ 14,000 core seconds. Six
shard processes with BLAS pinned to one thread, run in the foreground in pieces of at most 9 minutes (`shard` stops
before starting a sub-pool it cannot finish in its time budget; a rerun skips finished sub-pools): about 40 to 50
minutes. Gates add about 1 minute.

    PYTHONPATH=src /opt/miniconda3/bin/python results/h21/h27-interval-calibration/run.py gate
    for k in 0 1 2 3 4 5; do PYTHONPATH=src /opt/miniconda3/bin/python results/h21/h27-interval-calibration/run.py shard $k 6 520 & done; wait   # repeat until done
    PYTHONPATH=src /opt/miniconda3/bin/python results/h21/h27-interval-calibration/run.py merge 6

## Outputs

`run.py`, `results.json` (per-sub-pool records, summaries, the agreement reading and the H21b numbers beside them),
`report.md`, `run.log`, and `tests/test_h27_interval_calibration.py`.
