# D42: are the gap-interval methods calibrated at the full 100-pair size? (protocol)

**Post hoc, descriptive.** Written 2026-12-20 before any number below exists. Standing backlog item 4; review r44's
open item "whether the methods are calibrated on the full 100-pair gap". This is a rescore of logged routes, not a
try: no method is chosen, tuned or ranked, the `VARIANTS.md` count does not change, and H27's locked
`no_conclusion` stays. Dev data only; nothing reads `gaps/sealed/` or any UniAD file. No stored axis file changes:
every refit writes to a temporary folder, deleted after use.

Before this file, only a timing probe ran (a throwaway script in `$TMPDIR`, not kept). On one outer pool of 100 pairs
drawn with replacement (seed 999, not a run seed) it cut and refit the rows in both pools, scored 50 inner draws with
their floors, and computed 100 leave-one-out jackknife floors. It built no interval and no gap, and compared nothing
with the truth. Its times are under Compute.

## Why

D39 (`results/h21/paired-gap-coverage/`, protocol 8d5ca84d) and D41 (`results/h21/paired-gap-coverage-size/`,
protocol 6629ece9) scored the percentile, basic and BCa (bias-corrected and accelerated) 95% intervals of the
floor-ratio gap H21b minus three-seed H27 on real sub-pools of 30, 50 and 70 of the 100 pairs, with the full-pool gap
as the truth. BCa's upper end on m23's gap sat too low at every size on rescaled ends (11, 37 of 300, 14 of 100;
recorded), but at 70 pairs raw ends did not repeat it (7 of 100). A sub-pool design cannot reach 100 pairs: a
sub-pool of all 100 pairs is the pool itself, and its gap is the truth. D34's intervals are on 100 pairs.

The standard way to score an interval at the data's own size is a **double (nested) bootstrap**. Treat the observed
pools as the population. Draw outer pools of 100 pairs from them with replacement. On each outer pool, build each
interval exactly as D34 built it on the real pools, from inner draws of that outer pool. Count how often each
interval misses the observed gap, the population value in this bootstrap world.

## Target, rows, arms and truth (as D39 and D41)

- **Pools:** H21b (`results/h21/h21b/`, 593 routes) and three-seed H27 (`results/savio/f2d-h27/res3/`, 589 routes),
  through D39's `pools`. Pairs are keyed with the `-sNN` suffix stripped (prereg A1); both pools hold the same 100
  pair keys (checked by `pools`).
- **Rows:** m23 (the row D34's reading is about), m40, and B3-behaviour as the control (an unsearched baseline).
- **Score:** each row's rank-averaged score over the best-size random floor, on each pool's own full-pool primary
  units, held fixed (D34, D39, D41). The gap is H21b's ratio minus three-seed's.
- **Two arms, both kept.** *Refit (primary):* on each outer pool and each pool, the lines of
  `docs/research/experiments/h27-fresh-seeds/axes.sh` that build m15-source, route-L8, m39-source, route-L20,
  B3-behaviour, m23 and m40 run in-process (D39's `LINES`, `SCRIPTS` and D38's `run_main`, stored PCA settings, seed
  0) on the pool's `cache.npz` and `cache-w50.npz` cut to the outer pool's routes, **each route repeated as many times
  as its pair was drawn** (`floor-ratio-ci`'s `resampled_rows`, its deviation D1's convention: "a route drawn twice
  enters the fit twice"). The refit axes are then held fixed through that outer pool's inner draws and jackknife, as
  D34 held each pool's stored axes fixed. This arm is D34's procedure applied to the outer pool as if it were the
  data. *Fixed (descriptive):* each pool's stored full-pool axes. No rule reads it; it shows how much comes from
  refitting. Floors do not depend on the axes, so both arms share them.
- **Truth:** the observed full-pool gap with the stored axes, D39's truth and D34's point: m23 −0.6706, m40 −0.1311,
  B3-behaviour −0.2961 (recorded; gate 2 recomputes it). Gate 1 shows the full-pool refit equals the stored axes, so
  the truth is the same for both arms.

## Outer pools, inner draws and intervals (fixed now)

New seeds, separate from D39's and D41's streams: S = 20261220, K = 20261221.

- **Outer pools: J = 200.** Outer pool j holds 100 pair slots,
  `numpy.random.default_rng(20261220).integers(0, 100, size=(200, 100))`, row j sorted (indices into the sorted pair
  keys). The same slots apply to both pools, so the pairing is kept. A pair drawn m times weighs m in both pools.
  An outer pool holds about 63 distinct pairs on average.
- **Outer point** θ*_j: each pool's rows scored with the outer route weights, over that pool's floor by
  `floor-ratio-ci`'s `weighted_floor` with seed `default_rng((20261220, j, 0))`. This is how D34 scores one of its
  bootstrap draws, and the outer pool is such a draw. (D34's own point floor, `chance.method_free_floor` on the
  distinct failing routes, has no weights. The two differ only by the floor's Monte Carlo noise; gate 4 bounds it.)
- **Inner draws: B = 500 per outer pool.** Draw b resamples the outer pool's 100 slots with replacement,
  `default_rng((20261220, j))` through the size test's `counts_for` (`results/h21/interval-calibration-size/run.py`),
  with each route weighted by the times its pair was drawn; draw floors by `weighted_floor` with seed
  `default_rng((20261220, j, b))`. The same pair counts and floor seeds serve both pools, as in D34 and D39, so gap
  draw b is H21b's draw b minus three-seed's.
- **Jackknife:** leave one of the outer pool's 100 slots out (its pair's weight drops by one; a pair drawn twice has
  two equal jackknife values), in both pools at once. Floors by `bca-floor`'s `common_keys_floor` on keys
  `default_rng((20261221, j)).random((2000, failing routes of that pool))`. The gap's jackknife value i is H21b's
  minus three-seed's (D34's `gap`).
- **Intervals, 95%:** `bca-floor`'s `cell` through interval-calibration's `intervals` on the gap draws and gap
  jackknife: percentile, basic, BCa. A gap draw is undefined if either pool's draw is; it is left out and counted.
  An undefined BCa interval counts against two-sided coverage, not against either end, and is counted. An undefined
  outer point (expected never; D41 saw no undefined draw at 70 pairs) stops the shard with an error.
- **No rescaling.** Outer pools are drawn with replacement, the way the inner draws are, so the bootstrap's sampling
  matches the outer sampling and ends are read raw (factor c = 1; the size test's `summarise` at f = 0). D39's
  "clear" check across rescaled and raw ends therefore does not apply.

## Outcome

Per arm, method and row (9 cells per arm, each over the J outer pools), as D39: the lower-end miss rate L (the truth
below the lower end: the interval sits too high), the upper-end miss rate U (the truth above the upper end: it sits
too low), and two-sided coverage. Each rate gets an exact Clopper-Pearson interval at 95% and at the Bonferroni level
1 − 0.05/9 ≈ 99.44%, one family of 9 cells per arm. Calls on the Bonferroni interval, D39's `end_call`: an end **sits
too high** (lower) or **too low** (upper) if its miss-rate interval lies wholly above 0.025, **too wide** if wholly
below, otherwise **not shown off**. Two-sided: calibrated, under-covers or over-covers against 0.95.

**What J = 200 can call (computed for this protocol, binomial).** "Too high" or "too low" needs at least 13 misses of
200 (0.065; Bonferroni interval [0.026, 0.129]). "Too wide" cannot be called: 0 misses of 200 give [0, 0.029], which
includes 0.025. If an end's true miss rate is 0.05, 0.075, 0.10 or 0.123 (D39's BCa m23 rate), it is called with
probability 0.20, 0.74, 0.97 or 0.998. The Monte Carlo error of a calibrated end's rate is about 0.011 (SD at 0.025);
5 misses of 200 have the 95% interval [0.008, 0.057].

**Monte Carlo error of the inner draws.** With B = 500 the 2.5th percentile sits on the 12.5th draw, so each end's
tail level varies by about 0.007 (SD) from draw noise, against 0.0035 at D34's B = 2,000. This adds noise to every
end; its effect on the miss rates is small but its direction is not fixed in advance.

**Descriptive, per arm, no rule reads them:** the real against bootstrap shift and spread of the gap (θ*_j − θ̂
against each outer pool's inner median minus θ*_j; SD of θ*_j over the mean inner SD), mean BCa z0, undefined counts,
and the double bootstrap's level check: for each outer pool, the share u_j of its inner gap draws at or below the
truth. The 2.5th and 97.5th percentiles of u_j over the outer pools are the percentile-interval levels that would
have missed 2.5% per end in the bootstrap world (nominal: 0.025 and 0.975).

## The fixed rule: "calibrated at 100 pairs"

Read on the **refit arm** (primary), per method and row:

- the cell is **calibrated at 100 pairs** if both its ends are "not shown off", that is, each end's Bonferroni
  miss-rate interval includes 0.025;
- otherwise it is **not calibrated at 100 pairs**, and the report names the end that sits too high or too low.

A method is **calibrated at 100 pairs** if its cell is calibrated in all three rows; the headline is m23's row (the
row of D34's reading). Since "too wide" cannot be called at J = 200, "calibrated at 100 pairs" means no end was shown
to miss more than 0.025 at this precision. It does not show an end to be exactly right; the report gives the counts.

**D34's gap.** D39's case rule (its `reading`, unchanged) is applied to the refit arm's m23 upper-end calls:
**case 1** if BCa's upper end sits too low (BCa's "below 0" lacks a calibrated upper end at 100 pairs too, so the gap
is not shown and "three seeds above H21b" is not supported); **case 2** cannot occur (it needs "too wide");
**case 3** otherwise (the test does not decide between the methods at 100 pairs). The report then says, fixed now:

- case 1: D39's reading of D34 holds at 30, 50, 70 and, in the bootstrap world, 100 pairs;
- case 3: D39's reading of D34 rests on real sub-pools of 30 to 70 pairs and is not repeated at 100 pairs in the
  bootstrap world; it is not reversed either, since case 3 supports no method's reading.

**Control.** If B3-behaviour's upper-end calls (per method) equal m23's, the m23 result is read as a property of the
interval methods on this pair of pools; if not, as specific to m23 (D39's rule). Descriptive.

**Trend, descriptive, no rule.** A table of m23's refit-arm lower-end and upper-end miss rates per method at 30, 50
and 70 pairs (recorded, D39 and D41, rescaled and raw ends) and at 100 pairs (this test, raw ends). The designs
differ (real sub-pools against the bootstrap world; sub-pools share pairs with the truth's pool), so the report
states the 100-pair point beside the others without fitting a trend through them.

**Findings line.** Whatever the outcome, one sentence goes under D41's line in `research/findings.md` item 5,
labelled post hoc and descriptive, stating which methods are calibrated at 100 pairs on m23's gap, the case, and BCa's
m23 upper-end miss rate.

## Gates, checked before any coverage is computed

The run stops if any fails.

1. **Refit is the frozen method.** On each full pool, D39's `refit` (no cut) and this file's repeated-rows refit with
   every pair drawn once both give m23, m40 and B3-behaviour axis lists equal to the stored files' (12 checks).
2. **Truth.** The full-pool gaps and both pools' ratio points computed by D39's code equal D39's `results.json` truth
   and `gate.full_pool_ratios` within 1e-9 (9 values); m23's gap is −0.67.
3. **Same code path.** This file's per-pool function, given D39's sub-pool 0 (50 distinct pairs as the slots),
   B = 2,000 and D39's seed prefixes (20261209) and (20261210), reproduces every field of D39's sub-pool 0 record that
   does not depend on the point floor, within 1e-9: for each pool and the gap, both arms and three rows, the median,
   SD, undefined count, percentile ends and BCa acceleration. (The point, basic and BCa ends and z0 use the point
   floor, which this file takes from `weighted_floor`; gate 4 covers it.)
4. **Outer point convention.** With every pair drawn once (the observed pools as an outer pool, floor seed
   `default_rng((20261220, 200, 0))`), the outer point gap differs from the truth by at most 0.05 in every row and arm
   (a tenth of the gap's bootstrap SD, about 0.5 in D34). The differences are recorded.
5. **Before any shard:** every outer pool's slots are 100 integers in 0..99, sorted, and the identical array is used
   for both pools.
6. **Tests.** `tests/test_paired_gap_double_bootstrap.py` checks the outer streams, the weights and jackknife with
   repeated pairs, two toy cases with known answers (the sample mean, where each percentile end misses about 0.025;
   the sample maximum, where the percentile lower end never misses and the upper end misses with probability
   (1 − 1/n)^n ≈ 0.366 at n = 100), the end calls at J = 200, and the fixed rule.

## Limits, known now

- **The bootstrap world, not the real sampling process.** The test treats the 100 observed pairs as the population
  and scores the intervals when pools are drawn from them with replacement. It cannot see variation the observed
  pairs do not contain: other scenarios, seeds and routes. A calibrated result here says the methods behave in the
  world the bootstrap assumes; it does not show coverage of the real, unknown population gap.
- **Repeated routes in the refit.** A pair drawn twice enters the fit twice with identical rows, where a real pool
  would hold two different pairs. Refits on outer pools may therefore differ from refits on real pools. D41 found
  refitting widens the real spread; how faithfully repeated rows reproduce that is unknown. The fixed arm has no such
  artifact.
- **Fewer distinct pairs.** An outer pool holds about 63 distinct pairs and an inner draw about 40. That is what the
  bootstrap does to any 100-pair pool, so it is part of the world being scored, but it makes the outer pools less
  varied than real 100-pair pools.
- **The outer point uses the weighted floor** (D34's draw convention) while the truth uses D34's point floor; gate 4
  bounds the difference.
- **J = 200 and B = 500**: "too wide" cannot be called; inner ends are noisier than D34's (B = 2,000).
- **Units fixed** at each full pool's primary units, as D34, D39 and D41.
- **In-sample.** m23 was selected on H21b; D34's split and D39's and D41's results were known before this protocol.

## Compute (fixed now)

The probe (this laptop, load average near 10, one process, BLAS pinned to one thread): per pool and outer pool, cut
and refit with repeated rows 2.6 to 3.0 s; each inner draw 0.037 to 0.038 s, nearly all of it the floor (row scores
under 0.001 s per draw for both arms); 100 jackknife floors 3.0 to 4.2 s. So one outer pool, both pools and both
arms, costs about 2 × (2.8 + 3.6 + 0.038 × 500) ≈ 51 s, and 200 outer pools about 10,200 process-seconds. The gate
adds about 3 minutes (four full-pool refits, and D39's sub-pool 0 at B = 2,000). **Estimate: about 10,400
process-seconds, 2.9 CPU-hours; cap 4 CPU-hours.**

Five shard processes; shard i takes outer pools j with j mod 5 = i, in j order. Each shard has a time budget of
2,700 s (5 × 2,700 s = 3.75 CPU-hours, with the gate under the cap) and stops before an outer pool it cannot finish
in it. **If any shard stops for time, the run is not extended:** it reads the first J' outer pools, J' the largest
count with every j < J' done, and says so. `nice` is not permitted in this sandbox (measured: `setpriority:
Operation not permitted`), so the run uses five processes at normal priority. Disk: one cut cache pair per shard at a
time (about 300 MB) in `$TMPDIR`. Shard files are kept after the merge.

    PYTHONPATH=src /opt/miniconda3/bin/python results/h21/paired-gap-double-bootstrap/run.py gate
    for i in 0 1 2 3 4; do PYTHONPATH=src /opt/miniconda3/bin/python results/h21/paired-gap-double-bootstrap/run.py shard $i 5 2700 & done; wait
    PYTHONPATH=src /opt/miniconda3/bin/python results/h21/paired-gap-double-bootstrap/run.py merge 5

## Outputs

`run.py`, `results.json` (gates, per-outer-pool records for both arms, summaries and readings), `shards/` (kept),
`run.log`, `report.md`, and `tests/test_paired_gap_double_bootstrap.py`.
