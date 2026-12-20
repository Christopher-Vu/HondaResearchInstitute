# D41: does D39's paired-gap coverage finding depend on sub-pool size? (protocol)

**Post hoc, descriptive.** Written 2026-12-20 before any number below exists. Standing backlog item 4; review r42's
open item "whether the methods are calibrated on the full 100-pair gap (D39 tests half pools only)". This is a rescore
of logged routes, not a try: no method is chosen, tuned or ranked, the `VARIANTS.md` count does not change, and H27's
locked `no_conclusion` stays. Dev data only; nothing reads `gaps/sealed/` or any UniAD file. No stored axis file is
changed: every refit writes to a temporary folder, deleted after use.

Before this file, only a timing probe ran (a throwaway script in `$TMPDIR`, not kept). On one sub-pool of 30 and one
of 70 pairs per pool it cut and refit the rows and timed 100 bootstrap draws with their floors and both jackknives. It
built no interval, no gap and no coverage, and compared nothing with the truth. Its times are under Compute.

## Why

D39 (`results/h21/paired-gap-coverage/`, protocol 8d5ca84d) scored the percentile, basic and BCa 95% intervals of the
floor-ratio gap H21b minus three-seed H27 on 300 sub-pools of 50 of the 100 pairs, rows refit on each sub-pool. It
found BCa's upper end on m23's gap too low (37 of 300 misses, 0.123, against 0.025) and basic's too (33), the
percentile upper end not shown off (2), and no method calibrated. By its fixed rule (case 1) that does not support
BCa's "below 0" for D34's 100-pair gap, so the gap is not shown. But D34's intervals are on 100 pairs and D39 tested
50. `results/h21/interval-calibration-size/` (below "the size test") asked the same size question for single-pool
intervals, at 30 and 70 pairs. This test copies its design for the gap.

## What is the same as D39

Everything except the size, the number of sub-pools, the number of draws and the seeds. `run.py` imports D39's
`run.py` and uses, unchanged: `pools` (both pools, pair keys with `-sNN` stripped, prereg A1), `refit` (the cut caches
and `axes.sh`'s lines for m15-source, route-L8, m39-source, route-L20, B3-behaviour, m23 and m40, run in-process with
the stored PCA settings, seed 0), `gap_cells` (D34's `gap`, draw b minus draw b, then bca-floor's `cell`), `reading`
(the end calls, the case rule, the clear rule and the control), and through it interval-calibration's `ratio_draws`,
`jackknife`, `intervals`, `coverage` and `summarise`.

- **Pools, rows, score:** as D39. H21b (593 routes) and three-seed H27 (589 routes), the same 100 pair keys. Rows m23,
  m40 and B3-behaviour (the control: an unsearched baseline). Each row's rank-averaged score over the best-size random
  floor on each pool's own full-pool primary units, held fixed. The gap is H21b's ratio minus three-seed's.
- **Truth:** the full-pool gap with the stored axes, D39's truth: m23 −0.6706, m40 −0.1311, B3-behaviour −0.2961
  (recorded; gate 2 recomputes it).
- **Two arms:** refit (primary; axes refit on the sub-pool, then held fixed through its bootstrap and jackknife) and
  fixed (descriptive; each pool's stored full-pool axes). Floors do not depend on the axes; both arms share them.
- **The same pair counts in both pools,** so gap draw b is H21b's draw b minus three-seed's. A gap draw is undefined
  if either pool's is; it is left out and counted. An undefined BCa interval counts against two-sided coverage, not
  against either side, and is counted.

## Sizes, sub-pools and draws (fixed now; the size test's design)

- **Sizes:** 30 and 70 of the 100 pairs (f = 0.3 and 0.7), all seeds of each pair, the same pairs in both pools.
  50 pairs is not rerun: D39's 300 sub-pools are its reading, recorded.
- **N = 100 sub-pools per size.** Sub-pool k of size n is the k-th of
  `numpy.random.default_rng((20261209, n)).choice(sorted pairs, n, replace=False)`, repeated 100 times in order. These
  are the size test's sub-pools, so its H21b records are a check (gate 4).
- **B = 1,000 bootstrap draws per sub-pool,** the size test's streams: pair counts
  `default_rng((20261209, n, k)).integers(0, n, size=(1000, n))`, floor seeds `default_rng((20261209, n, k, b))`,
  jackknife keys `default_rng((20261210, n, k))` (2,000 by each pool's failing routes). The same streams serve both
  pools, as in D39. The seed prefixes carry n, so the sizes and D39 use separate streams.
- **Why N and B are below D39's 300 and 2,000:** the compute cap (below). B = 1,000 puts the 2.5th percentile on the
  25th draw, which adds Monte Carlo noise to each end (Limits).

## Rescaled ends (primary) and raw ends (secondary), per size

As the size test: each end is moved toward the sub-pool's gap point, end' = θ̂ + c (end − θ̂), with
c = √(1 − f): 0.837 at 30 pairs, 0.707 at 50 (D39), 0.548 at 70. This is exact for a mean and approximate for a gap
of ratios; D39 found it fits no row at 50 pairs (real over bootstrap spread 0.96 to 1.19 against 0.71). Raw ends are
read as secondary.

## Outcome, per size

As D39, per method and row (9 cells per size, each over the 100 sub-pools): lower-end miss rate L (truth below the
lower end: the interval sits too high), upper-end miss rate U (truth above the upper end: it sits too low), and
two-sided coverage. Each rate gets an exact Clopper-Pearson interval at 95% and at the Bonferroni level
1 − 0.05/9 ≈ 99.44%, one family of 9 cells per size, as D39. Calls on the Bonferroni interval, as D39: an end **sits
too high** (lower) or **too low** (upper) if its miss-rate interval lies wholly above 0.025; **too wide** if wholly
below; otherwise **not shown off**. Two-sided: calibrated, under-covers or over-covers against 0.95.

**What N = 100 can call.** "Too high" or "too low" needs at least 9 misses of 100. "Too wide" cannot be called at all:
0 misses of 100 give the interval [0, 0.057], which includes 0.025. So D39's case 2 (percentile and basic upper ends
too wide) cannot occur at 30 or 70 pairs; each size reads case 1 or case 3.

Descriptive, per size and arm, no rule reads them: the real against bootstrap shift and spread of the gap (D39's
table), **the spread ratio** real SD / mean bootstrap SD and the same over c (the size test's column), mean BCa z0,
undefined counts, and the fixed-axes arm's 9 cells.

**The 50-pair middle point** is D39's refit-arm summary, copied from its `results.json` (N = 300, B = 2,000), and
also recounted on its first 100 sub-pools (k = 0 to 99) so that N matches. B stays 2,000 there.

## How "the finding depends on size" is read (fixed now)

D39's case rule is applied at each size to the refit arm's m23 upper-end calls (its `reading`, unchanged): case 1 if
BCa's upper end sits too low, case 3 otherwise (case 2 is unreachable at N = 100). D39's recorded 50-pair case is 1,
clear. The deciding size is **70 pairs**, the one nearest D34's 100.

1. **The finding does not depend on size** if the 70-pair case on rescaled ends is 1, that is, the Bonferroni
   interval of BCa's m23 upper-end miss rate lies wholly above 0.025 at 70 pairs. Then D39's reading of D34 (BCa's
   "below 0" is not supported; the gap is not shown) stands at the size nearest 100 pairs. The report adds whether
   30 pairs is also case 1 ("from 30 to 70 pairs") or not ("at 50 and 70 pairs, not at 30"); no trend reading either
   way.
2. **The finding depends on size** if the 70-pair case on rescaled ends is 3: BCa's m23 upper-end miss-rate interval
   includes 0.025 at 70 pairs. Then D39's case 1 is a result about half-size and smaller pools that is not shown at
   the size nearest D34's. The report says that D39's reading of D34 does not carry to 100 pairs and that D34's gap
   goes back to its own reading, method-dependent: no interval method is shown to be the one to read at 100 pairs.
   It also says whether 30 pairs is case 1 (the call fades with size) or not.

**Clear or not.** The 70-pair reading is clear if raw ends give the same case at 70 pairs. If not, the report says
the reading rests on the rescaling, gives both, and says descriptively which of the two the 70-pair spread ratio
favours: rescaled ends if real SD / bootstrap SD is nearer c = 0.548 than 1, raw ends if nearer 1.

**Overlap at 70 pairs, and how it is read.** A 70-pair sub-pool shares 70 of the truth's 100 pairs. Its gap point
therefore sits near the truth by construction, and its bootstrap, which imitates drawing from an unlimited supply, is
too wide for that by about 1/c (1.8). The rescaling corrects this for a mean only, and at c = 0.548 a small error in
it moves the rescaled ends a lot. So: (a) a 70-pair miss is a statement about pools that share most of their pairs
with the truth's pool, not about a 70-pair pool drawn from an unlimited supply; (b) a 70-pair call that holds on raw
ends too does not rest on the rescaling, and one that holds on rescaled ends only does; (c) because size and overlap
move together (n = 30, 50, 70 is f = 0.3, 0.5, 0.7), the three points do not separate "more pairs" from "a larger
share of a fixed pool", and none of them matches D34's setting, a 100-pair pool whose truth is a population gap. The
test says whether D39's call survives as the sub-pool grows toward the full pool. It cannot test D34's own intervals.

**Control.** At each size, if B3-behaviour's upper-end calls (per method) equal m23's, the m23 result is read as a
property of the interval methods on this pair of pools; if not, as specific to m23 (D39's rule). Descriptive.

**Two-sided, descriptive.** At each size the report says whether any method is calibrated on the gap in any row
(D39: none at 50 pairs).

**Findings line.** Whatever the outcome, one sentence goes under D39's line in `research/findings.md` item 5,
labelled post hoc and descriptive, stating outcome 1 or 2, whether it is clear, and BCa's m23 upper-end miss rate at
30 and 70 pairs.

## Gates, checked before any coverage is computed

The run stops if any fails.

1. **Refit is the frozen method.** Refit on each full pool through D39's `refit` (no cut), the m23, m40 and
   B3-behaviour axis lists equal the stored files' on both pools (D39's gate 1, rerun).
2. **Truth.** The full-pool gap and both pools' ratio points computed by D39's code equal D39's `results.json` truth
   and `gate.full_pool_ratios` within 1e-9 (9 values); m23's gap is −0.67.
3. **Same code path.** This file's sub-pool function, given 50 pairs, B = 2,000 and D39's seed prefixes (20261209)
   and (20261210), reproduces D39's sub-pool 0 record (pairs, route and failing counts, floors, and every gap and
   per-pool interval value in both arms) within 1e-9.
4. **Same sub-pools and streams as the size test.** Before any shard: the pair lists of all 100 sub-pools per size
   equal the size test's records. At merge: each H21b fixed-axes record (pairs, route and failing counts, floor, and
   every interval value of m23, m40 and B3-behaviour) equals the size test's record for the same size and k within
   1e-9, all 200.
5. **Tests.** `tests/test_paired_gap_coverage_size.py` checks the rescaling factor per size, the streams, the job
   order, the case and clear readings per size and the size rule.

## Limits, known now

- **Size and overlap move together** (above). The trend is an extrapolation toward 100 pairs, not a test at 100.
- **The truth is a 100-pair value** between these two finite pools, not a population gap. Refit rows score higher on
  bigger pools (pool-size test f231a1e), so part of each size's real shift is that pool-size effect.
- **N = 100 and B = 1,000** against D39's 300 and 2,000. Each cell's interval is wider; "too wide" and so case 2 cannot
  be called; B = 1,000 adds noise to each end. The 50-pair point is read at N = 300 and at N = 100 (first 100), both
  with B = 2,000.
- **The rescaling is approximate,** and more so at 70 pairs (c = 0.548).
- **Correlated with the size test:** the same H21b sub-pools and streams. The three-seed pool has no size test.
- **Units fixed** at each full pool's primary units, as D34 and D39.
- **In-sample.** m23 was selected on H21b; D34's split and D39's result were known before this protocol.

## Compute (fixed now)

The probe (measured on this laptop at a load average near 8 of 18 cores, one process): per pool, cut and refit about
2 s at both sizes; 100 draws with their floors 0.7 to 0.8 s at 30 pairs and 3.3 to 3.4 s at 70; both jackknives
0.6 to 0.7 s at 30 pairs and 5.4 to 6.1 s at 70. At B = 1,000 that is about 20 s per 30-pair sub-pool and 84 s per
70-pair sub-pool for both pools and both arms, so about 100 × (20 + 84) ≈ 10,400 process-seconds. The gate adds about
100 s (two full-pool refits and one 50-pair sub-pool at B = 2,000; D39 measured 59 to 129 s, mean 84 s, per sub-pool). **Estimate:
about 10,500 process-seconds, 2.9 CPU-hours; cap 4 CPU-hours.**

Five shard processes, BLAS pinned to one thread (D39's `run.py` sets it), wall time about 40 minutes. The jobs are
listed as (k, size) for k = 0 to 99, 30 pairs before 70 within each k, and shard i takes jobs j with j mod 5 = i, so
each shard gets about 20 of each size and finishes them in k order. Each shard has a time budget of 2,700 s
(5 × 2,700 s = 3.75 CPU-hours with the gate under the cap) and stops before a job it cannot finish in it. **If any
shard stops for time, the run is not extended:** it reads the first N' sub-pools of each size, N' the largest count
with every k < N' done at both sizes, and says so. Disk: one cut cache pair per shard at a time (about 200 MB at 70
pairs) in `$TMPDIR`. `nice` is not permitted in this sandbox (the size test's log shows the same); the run uses five
of 18 cores. Shard files are kept after the merge, as the size test.

    PYTHONPATH=src /opt/miniconda3/bin/python results/h21/paired-gap-coverage-size/run.py gate
    for k in 0 1 2 3 4; do PYTHONPATH=src /opt/miniconda3/bin/python results/h21/paired-gap-coverage-size/run.py shard $k 5 2700 & done; wait
    PYTHONPATH=src /opt/miniconda3/bin/python results/h21/paired-gap-coverage-size/run.py merge 5

## Outputs

`run.py`, `results.json` (per-sub-pool records, per-size summaries and readings, D39's middle point), `shards/`
(kept), `run.log`, `report.md`, and `tests/test_paired_gap_coverage_size.py`.
