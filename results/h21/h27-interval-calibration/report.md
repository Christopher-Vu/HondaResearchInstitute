# Are the bootstrap floor-ratio intervals calibrated on the three-seed H27 pool? (result)

**Post hoc, descriptive.** Protocol: `protocol.md` (be81cc0), committed before any coverage existed. Code: `run.py`
(de6f3d1), which imports `results/h21/interval-calibration/run.py` and changes only the pool, and
`tests/test_h27_interval_calibration.py`. Outputs: `results.json` (per-sub-pool records, summaries, the agreement
reading and H21b's numbers beside them) and `run.log`. Every number below is **measured** by that run unless it is
marked otherwise. This is a rescore of logged rows, not a try: the `VARIANTS.md` count does not change. Nothing here
chooses, tunes or ranks an interval method or a row, and H27's locked `no_conclusion` is unchanged.

"The H21b test" is `results/h21/interval-calibration/`. This run repeats it on the three-seed H27 pool (seeds 27 to
29, 589 routes, 188 failing, 5 primary units): 300 sub-pools of 50 of the 100 pairs, 2,000 bootstrap draws each, the
same pair sets and random streams. Sub-pool k holds the same 50 pairs on both pools (checked: 300 of 300).

## Answer

- **By the protocol's fixed rule, H27 disagrees with H21b in part, and the answer is clear.** Of the three
  components, A and C hold and B fails. The raw ends give the same verdict on B and C as the rescaled ends.
- **A holds: no method is calibrated.** On rescaled ends, no method is calibrated in any row on H27; every one of the
  15 cells under-covers. (On H21b, percentile was calibrated in j09.)
- **B fails: overcorrection of m23 by both corrections is not shown.** "Overcorrect" means the lower end of the
  interval sits above the truth too often: a calibrated lower end misses about 0.025 of the time. On H27 the m23
  truth fell below the BCa lower end in 18 of 300 sub-pools (0.060, Bonferroni interval [0.027, 0.111]) and below the
  basic lower end in 15 (0.050 [0.021, 0.098]). BCa is called; basic is not, because its interval reaches 0.025.
  On H21b the counts were 37 and 31. On raw ends neither correction overcorrects m23 on H27 (9 and 8 of 300). By the
  protocol, this reads as "overcorrection not shown", not as "calibrated".
- **C holds: the percentile lower end overcorrects in no row.** Its m23 lower end was above the truth in 0 of 300
  sub-pools, as on H21b. Over all five rows it was above the truth in at most 3 of 300 (B3-behaviour), and in 0 on raw
  ends.
- **The corrections overcorrect in other rows on H27.** BCa and basic both overcorrect m40 on both pools and on both
  sets of ends, the one row where H21b's pattern repeats in full. On H27 they also overcorrect B3-behaviour (both
  sets of ends) and B3-infraction (rescaled ends only), which they did not on H21b.
- **Every method is biased low in every row on rescaled ends, on both pools.** "Biased low" means the upper end sits
  below the truth more often than 0.025. All 15 cells match H21b on this flag.

**What it means for `research/findings.md` item 5, by the protocol's fixed text.** The percentile "inside" reading
keeps a lower end that was not too high on both pools. The m23 overcorrection, on which "the reversal does not stand"
rests, is shown on H21b only, so that half of item 5 has support from one pool. The intervals that the reversal used
were built on dev seeds, so the H21b test stays the direct check of them; H27 says whether that check repeats on
another pool, and for m23 it does not show that it does.

## Coverage, rescaled ends (primary)

Each end is moved toward the sub-pool point by c = √0.5 ≈ 0.707, as in the H21b test. Each cell is the two-sided
coverage with its Clopper-Pearson interval at the Bonferroni level 1 − 0.05/15 (99.67%), then the lower-end miss rate
(truth below the lower end) and the upper-end miss rate (truth above the upper end). A lower-end miss rate in **bold**
is called "overcorrects". n = 300 sub-pools per cell. A calibrated cell reads about 0.95, 0.025, 0.025. H21b rows are
copied from the H21b test's `results.json`.

| Row | Pool | Percentile | Basic | BCa |
|---|---|---|---|---|
| m23 | H27 | 0.463 [0.379, 0.550]; 0.000; 0.537 | 0.780 [0.703, 0.846]; 0.050; 0.170 | 0.783 [0.706, 0.848]; **0.060**; 0.157 |
|  | H21b | 0.573 [0.487, 0.657]; 0.000; 0.427 | 0.597 [0.511, 0.679]; **0.103**; 0.300 | 0.700 [0.617, 0.775]; **0.123**; 0.177 |
| m40 | H27 | 0.693 [0.610, 0.769]; 0.000; 0.307 | 0.553 [0.467, 0.637]; **0.103**; 0.343 | 0.693 [0.610, 0.769]; **0.107**; 0.200 |
|  | H21b | 0.627 [0.541, 0.707]; 0.003; 0.370 | 0.627 [0.541, 0.707]; **0.117**; 0.257 | 0.693 [0.610, 0.769]; **0.113**; 0.193 |
| j09 | H27 | 0.697 [0.614, 0.772]; 0.003; 0.300 | 0.680 [0.596, 0.756]; 0.030; 0.290 | 0.823 [0.751, 0.883]; 0.043; 0.133 |
|  | H21b | 0.923 [0.868, 0.961]; 0.000; 0.077 | 0.817 [0.743, 0.877]; 0.017; 0.167 | 0.893 [0.831, 0.939]; 0.033; 0.073 |
| B3-behaviour | H27 | 0.797 [0.721, 0.860]; 0.010; 0.193 | 0.670 [0.586, 0.747]; **0.077**; 0.253 | 0.817 [0.743, 0.877]; **0.093**; 0.090 |
|  | H21b | 0.660 [0.575, 0.738]; 0.000; 0.340 | 0.683 [0.600, 0.759]; 0.047; 0.270 | 0.780 [0.703, 0.846]; 0.050; 0.170 |
| B3-infraction | H27 | 0.743 [0.663, 0.813]; 0.007; 0.250 | 0.720 [0.638, 0.793]; **0.067**; 0.213 | 0.837 [0.766, 0.894]; **0.077**; 0.087 |
|  | H21b | 0.410 [0.328, 0.496]; 0.000; 0.590 | 0.770 [0.692, 0.837]; 0.013; 0.217 | 0.877 [0.812, 0.926]; 0.017; 0.107 |
| **Call** | H27 | not calibrated in any row | not calibrated in any row | not calibrated in any row |
| **Call** | H21b | calibrated in j09 | not calibrated in any row | not calibrated in any row |

Of the 15 cells, 14 give the same two-sided call on both pools (all under-cover, except percentile j09 on H21b), 10
the same overcorrection flag, and 15 the same biased-low flag.

## Coverage, raw ends (secondary)

The same cells without rescaling, read against about 0.994 (the H21b test's approximate target for an unrescaled
interval on half of a finite pool). Descriptive only.

| Row | Pool | Percentile | Basic | BCa |
|---|---|---|---|---|
| m23 | H27 | 0.653 [0.568, 0.732]; 0.000; 0.347 | 0.877 [0.812, 0.926]; 0.027; 0.097 | 0.890 [0.827, 0.936]; 0.030; 0.080 |
|  | H21b | 0.717 [0.635, 0.790]; 0.000; 0.283 | 0.713 [0.631, 0.787]; **0.080**; 0.207 | 0.807 [0.732, 0.868]; **0.087**; 0.107 |
| m40 | H27 | 0.783 [0.706, 0.848]; 0.000; 0.217 | 0.650 [0.565, 0.729]; **0.080**; 0.270 | 0.803 [0.728, 0.866]; **0.090**; 0.107 |
|  | H21b | 0.730 [0.649, 0.802]; 0.000; 0.270 | 0.737 [0.656, 0.808]; **0.077**; 0.187 | 0.817 [0.743, 0.877]; **0.080**; 0.103 |
| j09 | H27 | 0.887 [0.823, 0.934]; 0.000; 0.113 | 0.830 [0.758, 0.888]; 0.007; 0.163 | 0.907 [0.847, 0.949]; 0.013; 0.080 |
|  | H21b | 0.997 [0.971, 1.000]; 0.000; 0.003 | 0.917 [0.859, 0.956]; 0.003; 0.080 | 0.950 [0.902, 0.979]; 0.010; 0.040 |
| B3-behaviour | H27 | 0.880 [0.816, 0.929]; 0.000; 0.120 | 0.777 [0.699, 0.843]; **0.070**; 0.153 | 0.880 [0.816, 0.929]; **0.077**; 0.043 |
|  | H21b | 0.757 [0.677, 0.825]; 0.000; 0.243 | 0.793 [0.717, 0.857]; 0.010; 0.197 | 0.847 [0.777, 0.902]; 0.030; 0.123 |
| B3-infraction | H27 | 0.893 [0.831, 0.939]; 0.000; 0.107 | 0.863 [0.796, 0.915]; 0.047; 0.090 | 0.930 [0.876, 0.966]; 0.047; 0.023 |
|  | H21b | 0.593 [0.507, 0.676]; 0.000; 0.407 | 0.893 [0.831, 0.939]; 0.013; 0.093 | 0.967 [0.924, 0.989]; 0.013; 0.020 |
| **Call, against 0.95** | H27 | not calibrated in any row | not calibrated in any row | calibrated in B3-infraction |
| **Call, against 0.95** | H21b | none (j09 over-covers) | calibrated in j09 | calibrated in j09, B3-infraction |

On raw ends 12 of 15 cells give the same two-sided call, 11 the same overcorrection flag and 12 the same biased-low
flag. No H27 cell reaches 0.994.

## Real against bootstrap shift and spread

Means over the 300 sub-pools. "Real shift" is the sub-pool point minus the full-pool ratio (the truth). "Bootstrap
shift" is each sub-pool's bootstrap median minus its point. The last column is the SD of the real points over the
mean bootstrap SD; the rescaling assumes about 0.71.

| Row | Truth H27 / H21b | Real shift H27 / H21b | Bootstrap shift H27 / H21b | Real SD / bootstrap SD H27 / H21b |
|---|---:|---:|---:|---:|
| m23 | 2.778 / 2.107 | −0.432 / −0.303 | −0.356 / −0.291 | 0.95 / 1.12 |
| m40 | 1.995 / 1.864 | −0.200 / −0.203 | −0.269 / −0.267 | 1.21 / 1.13 |
| j09 | 1.726 / 1.477 | −0.204 / −0.073 | −0.107 / −0.046 | 0.91 / 0.71 |
| B3-behaviour | 1.771 / 1.475 | −0.137 / −0.187 | −0.199 / −0.161 | 1.12 / 0.96 |
| B3-infraction | 2.107 / 2.376 | −0.199 / −0.338 | −0.191 / −0.246 | 0.96 / 0.79 |

- **The rescaling fits no row on H27.** The spread ratio is 0.91 to 1.21 (H21b: j09 at 0.71, the others 0.79 to
  1.13). So every rescaled interval is too narrow, which is why all 15 rescaled cells under-cover.
- **m23's real drop is larger on H27 than the bootstrap's** (−0.43 against −0.36). A bias correction lifts the
  interval by about the bootstrap's drop, so on H27 it lifts m23's lower end less than the real drop, and the truth
  falls below it less often. In m40 and B3-behaviour the bootstrap's drop is the larger one on H27 (−0.27 against
  −0.20, −0.20 against −0.14), and both corrections overcorrect there. On H21b m23's two drops were about equal and
  the corrections still overcorrected. Why the drops differ between pools is **not tested**.

## Undefined counts

- **Undefined draws:** 5 per row, in sub-pools 64, 151 and 216 (1 each) and 250 (2). Each has score and floor both 0
  and is left out of that sub-pool's intervals, as the protocol says.
- **Undefined BCa intervals:** 0 of 1,500.
- Sub-pools held 289 to 300 routes and 68 to 115 failing routes.

## Gates and verification

- **Gate 1, truth:** the full pool's floor (0.08438) and five ratios computed by `run.py` equal `results/h27/read3.json`
  within 1e-6 (difference 0.0 for all six). The test reproduces them to the reported precision (m23 2.78, m40 2.00,
  j09 1.73, B3-behaviour 1.77, B3-infraction 2.11).
- **Gate 2, same code path:** the H21b test's sub-pool 0, recomputed through the changed pool loader, equals its
  `results.json` record in all 114 values within 1e-9 (`run.log`, passed before any coverage).
- **Saved shards:** three sessions computed the 300 sub-pools (30, then 82, then 188), resuming from saved shard
  files. The resuming session recomputed sub-pool 112, the last one saved before a usage-limit stop: all 114 values
  equal the saved record.
- **Recount:** an independent script (not `run.py`) recounted every cell from the 300 records: inside, below, above
  and undefined counts; Clopper-Pearson intervals at 95% and 99.67% from `scipy.stats.beta`; the calibrated,
  overcorrects and biased-low flags; and the shift table. Rescaled and raw, 15 cells each. **0 mismatches.**

## Limits

- **One model.** Both pools are SimLingo. The disagreement says the m23 overcorrection is not a stable property of
  these interval methods across two pools of one model; it says nothing about other models.
- **One sub-pool size,** 50 of 100 pairs. The readings used 100-pair pools.
- **One population per pool.** The Clopper-Pearson interval covers the Monte Carlo error of 300 sub-pools, not the
  chance that either pool is unusual.
- **The unit sets differ** (H27 5, H21b 6), and seeds 28 and 29 drove on A5000s. A difference between the pools
  cannot be traced to either.
- **The two tables are correlated.** They share sub-pool pair sets and random streams, so they are compared
  descriptively, not tested against each other.
- **B is near its threshold.** BCa's m23 call rests on 18 misses, the smallest count that is called; basic's 15 is
  three short. A different set of 300 sub-pools could flip either call.
- **Fixed axes** omit fit noise. On H27 the axes were fit on the full three-seed pool.

Commands (run across three sessions; `run.log` has the times):

    PYTHONPATH=src /opt/miniconda3/bin/python results/h21/h27-interval-calibration/run.py gate
    for k in 0 1 2 3 4 5; do PYTHONPATH=src /opt/miniconda3/bin/python results/h21/h27-interval-calibration/run.py shard $k 6 520 & done; wait   # repeated until all shards finished
    PYTHONPATH=src /opt/miniconda3/bin/python results/h21/h27-interval-calibration/run.py merge 6
