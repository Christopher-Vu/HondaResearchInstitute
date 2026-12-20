# D39: are the interval methods calibrated on a paired gap? (protocol)

**Post hoc, descriptive.** Written 2026-12-20 before any number below exists. Standing backlog item 4; review r40's
open item "a coverage test on a paired gap". This is a rescore of logged routes, not a try: no method is chosen,
tuned or ranked, the `VARIANTS.md` count does not change, and H27's locked `no_conclusion` stays. Dev data only;
nothing reads `gaps/sealed/` or any UniAD file. No stored axis file is changed: every refit writes to a temporary
folder.

Before this file, only a timing probe ran: it refit the rows on one 50-pair H21b sub-pool and scored 20 bootstrap
draws of it. It built no interval, no gap and no coverage.

## Why

D34 (`results/h21/h27-three-seed-bca/report.md`) found that the paired H21b-minus-three-seed m23 floor-ratio gap,
−0.67, includes 0 under the percentile interval [−1.38, +0.21] and the basic interval [−1.55, +0.04], but not under
the BCa interval [−1.68, −0.10]. So "three seeds above H21b" depends on the interval method. The two earlier coverage
tests (`results/h21/interval-calibration/`, H21b, and `results/h21/h27-interval-calibration/`, three-seed H27) scored
each pool's own floor ratio. Neither scored a difference between two pools. This test scores the three methods on
that difference, so that D34's split can be read against calibration evidence.

A gap is a new target. The pools' biases partly cancel in it, and D34 found that its BCa correction runs the other way
from the single-pool ones (m23 gap z0 −0.40, so BCa moves the interval down, away from 0). The single-pool results
therefore cannot be carried over.

## Target and truth

- **Pools.** H21b: routes and manifest `results/h21/h21b/`, caches `results/savio/f2d-h21b/pooled/`, stored axes
  `results/h21/h21b/axes/` (593 routes, 174 failing, 6 primary units). Three-seed H27: routes and manifest
  `results/savio/f2d-h27/res3/`, caches `results/savio/f2d-h27/pooled3/`, stored axes `results/h27/axes3/`
  (589 routes, 188 failing, 5 primary units). Pairs are keyed by `score_views.pair_key`, which strips the `-sNN`
  suffix (prereg A1). Both pools hold the same 100 pair keys (D34 gate 6).
- **Rows.** m23 (the row D34's reading is about), m40, and B3-behaviour as a control. B3-behaviour is an unsearched
  baseline, so a result it shares with m23 belongs to the interval method on these pools, not to m23's selection.
- **Score.** Each row's `pooled_row(...)["rank_averaged"]` over the best-size random floor, on each pool's own
  full-pool primary units, held fixed (as D34 and both coverage tests). The gap is H21b's ratio minus three-seed's.
- **Truth.** The full-pool gap with the stored axes: D34's point gaps, m23 −0.6706, m40 −0.1311, B3-behaviour
  −0.2961. Gate 2 checks it.

## Sub-pools

- **Size:** 50 of the 100 pairs (f = 0.5), all seeds of each, so about 297 H21b routes and 295 three-seed routes.
  The same 50 pairs in both pools.
- **Number:** N = 300. The pair sets are both earlier tests' (`interval-calibration`'s `subpool_pairs`:
  `numpy.random.default_rng(20261209).choice(sorted pairs, 50, replace=False)`, 300 times in order). So sub-pool k is
  the same 50 pairs here as in both earlier tests.

## Axes are refit on each sub-pool (primary)

On each sub-pool and each pool, the rows' axes are **refit exactly as the frozen method does**: the pool's
`cache.npz` and `cache-w50.npz` are cut to the sub-pool's routes (`pool-size`'s `cut_npz`, unchanged) and the
lines of `docs/research/experiments/h27-fresh-seeds/axes.sh` that build m15-source, route-L8, m39-source, route-L20,
B3-behaviour, m23 and m40 run on the cut, with the frozen `cache_methods.py`, `pool_axes.py` and `b3_behaviour.py`
called in-process on those command lines (D38's `run_main`). Nothing in the lines is changed: **the PCA settings are
the stored ones, seed 0 and sklearn's default solver** (randomized for these shapes; D38). The cut caches live in a
temporary folder and are deleted after the refit.

The refit axes are then held fixed through that sub-pool's bootstrap and jackknife, as D34 holds each pool's stored
axes fixed. So each sub-pool gets exactly D34's procedure as it would run on a real pool of 50 pairs: fit on the
pool, then a bootstrap with that fit held fixed. The refit noise is in the real spread of sub-pool gaps but, as in
D34, not in the intervals. That is the point: it scores the intervals as D34 used them.

**Secondary arm, fixed axes (descriptive only).** The same draws and floors scored with each pool's stored full-pool
axes, as both earlier coverage tests did. It shows how much of any miss comes from refitting. No rule reads it. Its
per-pool intervals also reproduce the earlier tests' records (gate 3).

## Each sub-pool's bootstrap and intervals

The earlier tests' streams and D34's interval code, imported unchanged:

- **Draws:** B = 2,000. Draw b resamples the sub-pool's 50 pairs with replacement,
  `numpy.random.default_rng((20261209, k)).integers(0, 50, size=(2000, 50))` (`interval-calibration`'s
  `counts_for`); each route is weighted by the times its pair was drawn. **The same pair counts apply to both
  pools**, so draw b of the gap is H21b's draw b minus three-seed's draw b, as in D34.
- **Floors:** point floor `chance.method_free_floor(present failing gaps, 2000, 0)["best_size_mean"]`; draw floors by
  `floor-ratio-ci`'s `weighted_floor` with inner seed `numpy.random.default_rng((20261209, k, b))` in each pool (D34
  also used one inner seed per draw in both pools). Floors do not depend on the axes, so both arms share them.
- **Jackknife:** leave one of the 50 pairs out in both pools (`interval-calibration`'s `jackknife`), floors by
  `bca-floor`'s `common_keys_floor` on keys `numpy.random.default_rng((20261210, k))` (2,000 by that pool's failing
  routes). The gap's jackknife value i is H21b's minus three-seed's, as D34's `gap`.
- **Intervals, 95%:** `bca-floor`'s `cell` on the gap draws and gap jackknife, as D34: (1) percentile, (2) basic,
  (3) BCa.
- A gap draw is undefined if either pool's draw is (score and floor both 0); it is left out and counted. An undefined
  BCa interval counts against two-sided coverage, not against either side, and is counted (the earlier tests'
  `coverage`).

## Rescaled ends (primary) and raw ends (secondary)

As both earlier tests: each end is moved toward the sub-pool's gap point, end' = θ̂ + c (end − θ̂), c = √0.5 ≈ 0.707,
because a sub-pool is half of a finite pool. Raw ends are read as secondary. Both earlier tests found this factor fits
few rows, so a reading is **clear** only if raw ends give the same reading (below).

## Outcome

Per method and row, 9 cells, each over the 300 sub-pools:

1. **Lower-end miss rate** L: the share with the truth below the lower end (the interval sits too high).
2. **Upper-end miss rate** U: the share with the truth above the upper end (the interval sits too low).
3. Two-sided coverage, the share with the truth inside.

A calibrated interval has L ≈ U ≈ 0.025. Each rate gets an exact Clopper-Pearson interval at 95% and at the
Bonferroni level 1 − 0.05/9 ≈ 99.44% (9 cells; the earlier tests' rule with this family size). Calls, on the
Bonferroni interval:

- an end **sits too high** (lower end; earlier tests' "overcorrects") or **too low** (upper end; "biased low") if its
  miss-rate interval lies wholly above 0.025;
- an end **sits too wide** if its miss-rate interval lies wholly below 0.025 (at N = 300 this needs 0 misses);
- otherwise it is **not shown off**.
- Two-sided: calibrated, under-covers or over-covers against 0.95, as the earlier tests' `coverage`.

Descriptive, no rule reads them: the real against bootstrap shift and spread of the gap (as the earlier tests'
table), per arm; undefined counts; the fixed-axes arm's 9 cells.

## How D34's gap will be read (fixed now)

D34's labels for m23's gap rest on one end each. BCa's "below 0" rests on its **upper end** (−0.10). The percentile
and basic "includes 0" readings are kept by their upper ends being above 0 (+0.21, +0.04). So the deciding number is
each method's **upper-end miss rate on m23's gap**, on rescaled ends:

1. **If BCa's upper end sits too low:** BCa's "below 0" is not supported by a calibrated upper end. The test supports
   the percentile and basic reading: **the gap is not shown, and "three seeds above H21b" is not supported.**
2. **If BCa's upper end is not shown off or sits too wide, and the percentile and basic upper ends both sit too wide:**
   those two "includes 0" readings are too cautious and BCa's is not undermined. The test supports **BCa's reading:
   three seeds above H21b.**
3. **Otherwise** (BCa's upper end is not shown off or too wide, and at least one of the other two is not too wide):
   **the test does not decide between the methods**; D34's gap stays method-dependent. The report then says,
   descriptively, which methods' upper ends were closest to 0.025.

**Clear or not.** The reading is clear if raw ends give the same case (1, 2 or 3). If not, the report says the
reading rests on the rescaling and gives both.

**Control.** If B3-behaviour's upper-end calls (per method) equal m23's, the report reads the m23 result as a
property of the interval methods on this pair of pools; if not, as specific to m23. Descriptive.

**Findings line.** Whatever the case, one sentence goes under the D34 sentence of `research/findings.md` item 5,
labelled post hoc and descriptive, stating the case, whether it is clear, and the three m23 upper-end miss rates.

## Gates, checked before any coverage is computed

The run stops if any fails.

1. **Refit reproduces the stored fit.** Refit on each full pool (no cut), the m23, m40 and B3-behaviour axis lists
   equal the stored files' (`results/h21/h21b/axes/`, `results/h27/axes3/`). So the refit is the frozen method.
2. **Truth.** The full-pool gap computed by this code (weight 1 on every route, stored axes) equals D34's
   `results.json` gap point for all three rows within 1e-9, and each pool's ratio point equals D34's; m23 is −0.67.
3. **Same code path.** For sub-pool 0, the fixed-axes arm's per-pool intervals (point, median, SD, undefined count,
   percentile, basic, BCa ends, z0, acceleration; 3 rows) equal `interval-calibration`'s H21b record and
   `h27-interval-calibration`'s three-seed record within 1e-9. At merge the same check runs on all 300 sub-pools.
4. **Tests.** `tests/test_paired_gap_coverage.py` checks the gap construction against D34's `gap` and `cell`, the
   side calls, the case rule and the clear rule.

## Limits, known now

- **One sub-pool size,** 50 of 100 pairs. D34's intervals are on 100 pairs.
- **One pair of pools.** The Clopper-Pearson interval covers the Monte Carlo error of 300 sub-pools, not the chance
  that either pool is unusual. The truth is the gap between these two finite pools, not a population gap.
- **Correlated with the earlier tests:** same pair sets and random streams.
- **Units fixed** at each full pool's primary units, as D34; a real 50-pair pool might admit other units.
- **The rescaling is approximate,** exact for a mean.
- **In-sample.** m23 was selected on H21b, and D34's split was known before this protocol.
- **Power.** "Sits too wide" needs 0 misses of 300, so case 2 is hard to reach; case 3 is the likely outcome if the
  methods are close to calibrated.

## Compute

The timing probe measured about 0.027 s per bootstrap draw on one H21b sub-pool (five rows and the floor) and about
2 s to cut and refit. So about 120 s per sub-pool for both pools, about 36,000 core seconds. Six shard processes,
BLAS pinned to one thread, each with a time budget so a rerun skips finished sub-pools: about 1.5 to 2 hours. Disk:
each shard holds one cut cache pair (about 150 MB) in `$TMPDIR` at a time; `results.json` is a few MB.

    PYTHONPATH=src /opt/miniconda3/bin/python results/h21/paired-gap-coverage/run.py gate
    for k in 0 1 2 3 4 5; do PYTHONPATH=src /opt/miniconda3/bin/python results/h21/paired-gap-coverage/run.py shard $k 6 3000 & done; wait   # repeat until done
    PYTHONPATH=src /opt/miniconda3/bin/python results/h21/paired-gap-coverage/run.py merge 6

## Outputs

`run.py`, `results.json` (per-sub-pool records and summaries), `run.log`, `report.md`, and
`tests/test_paired_gap_coverage.py`.
