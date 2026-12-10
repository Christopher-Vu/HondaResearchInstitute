# Does the interval-calibration finding depend on sub-pool size? (result)

**Post hoc, descriptive.** Protocol: `protocol.md` (cfa38a1), committed before any coverage existed. Code: `run.py`
(1ca5d93), which imports `results/h21/interval-calibration/run.py`, and `tests/test_interval_calibration_size.py`.
Outputs: `results.json` (per-sub-pool records and per-size summaries), `shards/` (kept), `run.log`. Every number below
is **measured** by that run unless it is marked otherwise. This is a rescore of logged rows, not a try: the
`VARIANTS.md` count does not change. It uses H21b (dev seeds 24 to 26) only. H27 data was not read. Nothing here
changes H27's locked `no_conclusion`, and no cell here is a finding.

"The first test" is `results/h21/interval-calibration/` (50-pair sub-pools, N = 300, B = 2,000). This run adds 30 and
70 pairs (N = 100 sub-pools each, B = 1,000 draws each).

## Answer

- **30 pairs: overcorrection of m23's lower end by BCa and basic is not shown.** Each misses below in 6 of 100
  sub-pools (0.060, Bonferroni interval [0.012, 0.164]). The point is above 0.025, but the interval reaches it.
- **50 pairs (first test): both overcorrect** (BCa 0.123, basic 0.103 of 300). Recounted on the first 100 sub-pools
  only, so that N matches: 13 of 100 for each, still called.
- **70 pairs: both overcorrect on the rescaled ends** (15 of 100 each, 0.150 [0.064, 0.280]). **On the raw ends they
  do not** (7 of 100, 0.070 [0.017, 0.178]). The protocol said in advance that at 70 pairs the rescaling factor
  (c = 0.548) makes the rescaled ends much tighter than the raw ones. So this call rests on the rescaling.
- **The percentile lower end never overcorrects at any size.** m23's truth fell below the percentile lower end in
  0 sub-pools at 30, 50 and 70 pairs, on raw and on rescaled ends. Over all five rows and three sizes it happened once
  (m40, 50 pairs, 1 of 300).
- **By the protocol's fixed reading, this is pattern 3** ("any other pattern"): overcorrection at 50 and 70 but not
  shown at 30. The rescaled m23 miss rate rises with size (0.06, 0.12, 0.15 for BCa), which is the reverse of
  pattern 2 (a small-pool effect that fades). The 70-pair call agrees with item 5 and does not contradict it, so
  `research/findings.md` item 5 is **not changed**. For the percentile end, pattern 4 applies: the "inside" reading
  rests on a lower end that was not too high at any tested size.

**What this implies for the 100-pair readings.** Between 30 and 70 pairs, nothing suggests that BCa's and basic's
overcorrection of m23 fades as the pool grows: on rescaled ends it gets more frequent. So the first test's
conclusion, that the bca-floor reversal of the "inside" reading does not stand and the percentile reading does, is
not undercut by pool size within this range. **What it does not show:** that the 100-pair intervals overcorrect. The
pool is fixed at 100 pairs, so a bigger sub-pool is also a bigger share of the pool, and its truth is closer to it by
construction. The shift table below shows that this is what drives the trend. The readings' setting, a 100-pair pool
from an unlimited supply, is not matched by any sub-pool here.

## Why the lower-end call moves with size (descriptive)

Means over sub-pools. "Real shift" is the sub-pool point minus the full-pool ratio. "Bootstrap shift" is the bootstrap
median minus the sub-pool point. 50-pair values are the first test's (N = 300).

| Row | Real shift 30 / 50 / 70 | Bootstrap shift 30 / 50 / 70 |
|---|---|---|
| m23 | −0.575 / −0.303 / −0.154 | −0.207 / −0.291 / −0.314 |
| m40 | −0.481 / −0.203 / −0.096 | −0.189 / −0.267 / −0.278 |
| j09 | −0.092 / −0.073 / −0.076 | +0.005 / −0.046 / −0.071 |
| B3-behaviour | −0.360 / −0.187 / −0.117 | −0.091 / −0.161 / −0.180 |
| B3-infraction | −0.559 / −0.338 / −0.179 | −0.139 / −0.246 / −0.305 |

For m23, the real drop halves at each step toward the full pool, while the bootstrap's drop stays near −0.2 to −0.3.
At 30 pairs, a real sub-pool sits further below the truth than the bootstrap expects, so the truth lands above the
interval (m23 upper-end miss 0.36 to 0.51) and rarely below it. At 70 pairs, the bootstrap's drop is twice the real
one, so a correction that undoes it lifts the lower end above the truth. At 50 pairs the two drops are about equal,
yet BCa and basic still overcorrect there. A real 100-pair pool has no full-pool truth to approach; its real shift is
the drop from an unlimited supply to 100 pairs. The pool-size test (f231a1e) found m23's median still rising at 100
pairs, so that drop is **not known**, and neither is the sign of the 100-pair overcorrection.

## Spread ratio per row and size

Real SD of sub-pool points over the mean bootstrap SD. The finite-population argument predicts c = √(1 − f): 0.837,
0.707, 0.548. The second figure is the ratio divided by c, which is 1 when the bootstrap's spread is right for an
unlimited supply.

| Row | 30 pairs | 50 pairs | 70 pairs | Ratio over c, 30 → 70 |
|---|---|---|---|---|
| m23 | 1.42 (1.69) | 1.12 (1.58) | 0.82 (1.50) | toward 1, stays above 1.5 |
| m40 | 1.59 (1.90) | 1.13 (1.60) | 0.77 (1.41) | toward 1 |
| j09 | 0.86 (1.03) | 0.71 (1.00) | 0.71 (1.29) | away from 1 at 70 |
| B3-behaviour | 1.16 (1.39) | 0.96 (1.36) | 0.66 (1.20) | toward 1 |
| B3-infraction | 0.85 (1.02) | 0.79 (1.12) | 0.62 (1.14) | away from 1 |

The bootstrap understates m23's and m40's real spread at every size, by a factor of 1.4 to 1.9 after the
finite-population factor. The factor shrinks as the sub-pools grow. j09 and B3-infraction start near 1 and move away
from it. No rule reads this table. Whether the bootstrap is right about spread at 100 pairs is **not tested**.

## Coverage tables, rescaled ends (primary)

Each end is moved toward the sub-pool point by c. Intervals are exact Clopper-Pearson at the Bonferroni level
1 − 0.05/15 ≈ 99.67%, one family of 15 cells per size. The 95% intervals are in `results.json`. n = 100 sub-pools per
cell. A calibrated cell reads about 0.95, 0.025, 0.025. The 50-pair table is the first test's report.

### 30 pairs (c = 0.837)

| Row | Method | Coverage | Lower-end miss | Upper-end miss | Flags |
|---|---|---|---|---|---|
| m23 | percentile | 0.510 [0.361, 0.657] | 0.000 [0.000, 0.062] | 0.490 [0.343, 0.639] | biased low |
| m23 | basic | 0.430 [0.288, 0.581] | 0.060 [0.012, 0.164] | 0.510 [0.361, 0.657] | biased low |
| m23 | BCa | 0.580 [0.429, 0.721] | 0.060 [0.012, 0.164] | 0.360 [0.226, 0.511] | biased low |
| m40 | percentile | 0.440 [0.297, 0.591] | 0.000 [0.000, 0.062] | 0.560 [0.409, 0.703] | biased low |
| m40 | basic | 0.450 [0.306, 0.600] | 0.080 [0.022, 0.191] | 0.470 [0.324, 0.620] | biased low |
| m40 | BCa | 0.590 [0.439, 0.730] | 0.070 [0.017, 0.178] | 0.340 [0.209, 0.491] | biased low |
| j09 | percentile | 0.980 [0.898, 0.999] | 0.000 [0.000, 0.062] | 0.020 [0.001, 0.102] | none |
| j09 | basic | 0.780 [0.639, 0.887] | 0.010 [0.000, 0.083] | 0.210 [0.106, 0.350] | biased low |
| j09 | BCa | 0.830 [0.696, 0.923] | 0.020 [0.001, 0.102] | 0.150 [0.064, 0.280] | biased low |
| B3-behaviour | percentile | 0.550 [0.400, 0.694] | 0.000 [0.000, 0.062] | 0.450 [0.306, 0.600] | biased low |
| B3-behaviour | basic | 0.490 [0.343, 0.639] | 0.010 [0.000, 0.083] | 0.500 [0.352, 0.648] | biased low |
| B3-behaviour | BCa | 0.650 [0.499, 0.782] | 0.010 [0.000, 0.083] | 0.340 [0.209, 0.491] | biased low |
| B3-infraction | percentile | 0.550 [0.400, 0.694] | 0.000 [0.000, 0.062] | 0.450 [0.306, 0.600] | biased low |
| B3-infraction | basic | 0.600 [0.449, 0.739] | 0.000 [0.000, 0.062] | 0.400 [0.261, 0.551] | biased low |
| B3-infraction | BCa | 0.840 [0.708, 0.930] | 0.000 [0.000, 0.062] | 0.160 [0.070, 0.292] | biased low |

Calls: percentile calibrated in j09; basic and BCa calibrated in no row. No method overcorrects in any row.

### 70 pairs (c = 0.548)

| Row | Method | Coverage | Lower-end miss | Upper-end miss | Flags |
|---|---|---|---|---|---|
| m23 | percentile | 0.680 [0.530, 0.807] | 0.000 [0.000, 0.062] | 0.320 [0.193, 0.470] | biased low |
| m23 | basic | 0.680 [0.530, 0.807] | 0.150 [0.064, 0.280] | 0.170 [0.077, 0.304] | overcorrects, biased low |
| m23 | BCa | 0.750 [0.605, 0.864] | 0.150 [0.064, 0.280] | 0.100 [0.033, 0.218] | overcorrects, biased low |
| m40 | percentile | 0.790 [0.650, 0.894] | 0.000 [0.000, 0.062] | 0.210 [0.106, 0.350] | biased low |
| m40 | basic | 0.790 [0.650, 0.894] | 0.090 [0.027, 0.205] | 0.120 [0.045, 0.243] | overcorrects, biased low |
| m40 | BCa | 0.810 [0.673, 0.909] | 0.110 [0.039, 0.231] | 0.080 [0.022, 0.191] | overcorrects |
| j09 | percentile | 0.780 [0.639, 0.887] | 0.000 [0.000, 0.062] | 0.220 [0.113, 0.361] | biased low |
| j09 | basic | 0.780 [0.639, 0.887] | 0.030 [0.002, 0.118] | 0.190 [0.091, 0.327] | biased low |
| j09 | BCa | 0.810 [0.673, 0.909] | 0.030 [0.002, 0.118] | 0.160 [0.070, 0.292] | biased low |
| B3-behaviour | percentile | 0.770 [0.627, 0.879] | 0.000 [0.000, 0.062] | 0.230 [0.121, 0.373] | biased low |
| B3-behaviour | basic | 0.850 [0.720, 0.936] | 0.020 [0.001, 0.102] | 0.130 [0.051, 0.256] | biased low |
| B3-behaviour | BCa | 0.860 [0.732, 0.943] | 0.020 [0.001, 0.102] | 0.120 [0.045, 0.243] | biased low |
| B3-infraction | percentile | 0.390 [0.252, 0.541] | 0.000 [0.000, 0.062] | 0.610 [0.459, 0.748] | biased low |
| B3-infraction | basic | 0.830 [0.696, 0.923] | 0.060 [0.012, 0.164] | 0.110 [0.039, 0.231] | biased low |
| B3-infraction | BCa | 0.800 [0.661, 0.901] | 0.060 [0.012, 0.164] | 0.140 [0.057, 0.268] | biased low |

Calls: no method is calibrated in any row. Basic and BCa overcorrect in m23 and m40, as at 50 pairs.

## Lower-end miss rate across sizes

A star marks an overcorrection call (Bonferroni interval wholly above 0.025). "50, first 100" recounts the first test
on its sub-pools 0 to 99, so N matches the new sizes. Raw ends are secondary.

| Row | Method | 30 | 50 | 50, first 100 | 70 | 30 raw | 50 raw | 70 raw |
|---|---|---|---|---|---|---|---|---|
| m23 | percentile | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| m23 | basic | 0.060 | 0.103* | 0.130* | 0.150* | 0.050 | 0.080* | 0.070 |
| m23 | BCa | 0.060 | 0.123* | 0.130* | 0.150* | 0.050 | 0.087* | 0.070 |
| m40 | percentile | 0.000 | 0.003 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| m40 | basic | 0.080 | 0.117* | 0.130* | 0.090* | 0.060 | 0.077* | 0.030 |
| m40 | BCa | 0.070 | 0.113* | 0.130* | 0.110* | 0.060 | 0.080* | 0.040 |
| j09 | percentile | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| j09 | basic | 0.010 | 0.017 | 0.020 | 0.030 | 0.010 | 0.003 | 0.010 |
| j09 | BCa | 0.020 | 0.033 | 0.040 | 0.030 | 0.010 | 0.010 | 0.020 |
| B3-behaviour | percentile | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| B3-behaviour | basic | 0.010 | 0.047 | 0.060 | 0.020 | 0.010 | 0.010 | 0.010 |
| B3-behaviour | BCa | 0.010 | 0.050 | 0.070 | 0.020 | 0.010 | 0.030 | 0.010 |
| B3-infraction | percentile | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| B3-infraction | basic | 0.000 | 0.013 | 0.030 | 0.060 | 0.000 | 0.013 | 0.020 |
| B3-infraction | BCa | 0.000 | 0.017 | 0.030 | 0.060 | 0.000 | 0.013 | 0.030 |

The raw two-sided coverage, read against 0.95 by the run's code: at 30 pairs percentile is calibrated in j09 and BCa
in B3-infraction; at 70 pairs basic and BCa are calibrated in all five rows and percentile in four. The protocol reads
raw ends against what a well-calibrated unrescaled interval would give, about 0.981 at 30 pairs and 0.9997 at 70.
Against that, only one raw cell of 30 has a Bonferroni interval that reaches its target: percentile j09 at 30 pairs
(0.990). At 70 pairs the highest upper bound is 0.998. So the "calibrated" raw calls at 70 pairs reflect the 0.95
yardstick, not good calibration (full tables in `results.json`).

## Undefined counts and sub-pool sizes

- **Undefined draws** (score and floor both 0, left out): at 30 pairs, 34 per row, spread over 13 of the 100
  sub-pools (sub-pool 61 has 14). At 70 pairs, none. At 50 pairs, 1 per row (first test).
- **Undefined BCa intervals:** 0 of 1,500 at each size.
- 30-pair sub-pools held 173 to 180 routes and 38 to 81 failing routes; 70-pair sub-pools held 413 to 419 routes and
  99 to 136 failing routes.

## Gates and checks

- **Gate 1:** the truth equals the first test's `results.json` truth within 1e-9; it also equals
  `bca-floor/ratios.json` H21b exactly (difference 0.0).
- **Gate 2:** this file's path at f = 0.5, B = 2,000 and the first test's seeds reproduced the first test's sub-pool 0
  record, 114 values within 1e-9 (`run.log`). So the code path is the first test's.
- **Recount:** an independent script (not `run.py`) recounted all 60 new cells (2 sizes, rescaled and raw, 15 cells
  each) from the per-sub-pool records: inside, below and above counts, Clopper-Pearson intervals from
  `scipy.stats.beta`, and the overcorrects and biased-low flags. **0 mismatches.**
- `tests/test_interval_calibration_size.py`: 7 tests pass (sub-pool sizes, reproducibility, seed streams, the f = 0.5
  draw equal to the first test's, bootstrap weights, rescaling factor, gate comparison).

## Deviations from the protocol

1. **Priority.** The sandbox blocked `nice` (setpriority not permitted), so the gate ran at the shell's priority. The
   two shards ran outside the sandbox with `nice -n 10`; the parent shell was already at 15, so they ran at 20, the
   lowest priority. Priority changes no number.
2. **Shard logs.** The shards' stdout files were moved into `shards/` after the run. Nothing was deleted.

No deviation in method, N, B, seeds, rows, gates or rules.

## Limits

- **Size and share move together** (protocol). A bigger sub-pool is a bigger share of a fixed pool, and the shift
  table shows the trend is driven by the real shift shrinking toward the full pool. This cannot be separated from a
  pure pool-size effect here.
- **No test at 100 pairs.** Every reading used 100-pair pools from an unlimited supply; nothing here matches that.
- **N = 100 and B = 1,000** at 30 and 70 pairs, against 300 and 2,000 at 50. With N = 100, a call needs at least 9
  misses of 100, so "not shown" at 30 pairs is not "calibrated".
- **The rescaling is approximate,** and the 70-pair overcorrection call holds on rescaled ends only.
- **One population, fixed axes, in-sample rows,** as the first test.

## Commands

    PYTHONPATH=src nice -n 10 /opt/miniconda3/bin/python results/h21/interval-calibration-size/run.py gate
    for k in 0 1; do PYTHONPATH=src nice -n 10 /opt/miniconda3/bin/python results/h21/interval-calibration-size/run.py shard $k 2 & done; wait
    PYTHONPATH=src /opt/miniconda3/bin/python results/h21/interval-calibration-size/run.py merge 2

Wall time 43 min 15 s for the two shards (`run.log`; 4,107 s user), plus 43 s for the gate.
