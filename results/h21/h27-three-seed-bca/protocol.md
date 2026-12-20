# D34: bias-corrected intervals for the floor ratios on the three-seed H27 pool (protocol)

**Post hoc, descriptive.** Written 2026-12-20 by laptop worker 20261220-004001-27615 and committed before `run.py`
exists and before any new number below is computed. Standing backlog item 4. It is a rescore of logged rows with
stored axes, not a try: it chooses, tunes or refits no method, the `VARIANTS.md` count does not change, and H27's
locked `no_conclusion` and every other locked read stay as they are. Dev data only; nothing reads `gaps/sealed/` or
any UniAD file.

## Why

`results/h21/bca-floor/` put BCa (bias-corrected and accelerated) and basic (reverse-percentile) intervals on the floor
ratios of H21b, the two-seed pools and two-seed H27, because the pair-bootstrap percentile intervals sit below their
points (a resampled pool holds fewer distinct failing routes, so its random floor rises). The three-seed H27 reads
(D27, `results/h21/h27-three-seed-robust/`) still use percentile intervals only, and they lean low again (D27: medians
0.22 to 0.39 below the points). This puts the same two corrections on the three-seed pool, on the seven rows of D27
Part B, and on the paired H21b gap.

## What was already seen before this protocol (disclosure)

- The three-seed point ratios of all seven rows (D27 `results.json` Part B, `results/h27/read3.json`): m23 2.78, m40
  2.00, j09 1.73, query-mean 2.75, img-mean-allseq 1.24, B3-behaviour 1.77, B3-infraction 2.11; floor 0.0844.
- The three-seed percentile intervals of m23, m40, B3-behaviour and B3-infraction, and of the floor (D27 Part A).
- The paired three-seed minus H21b percentile intervals of those four rows (D27 A2; m23 +0.67 [−0.21, +1.38]).
- bca-floor's H21b cells for m23, m40, j09, B3-behaviour and B3-infraction: percentile, basic and BCa. m23 is 2.11,
  BCa [1.68, 3.27] (upper end flagged unstable), basic [1.59, 3.15], percentile [1.06, 2.63].
- H21b's query-mean and img-mean-allseq points (2.32, 1.81; `pool-size/draws.json` n100-full,
  `top10-secondary/top10.json`).
- `results/h21/h27-interval-calibration/` and `results/h21/interval-calibration/` (coverage of the three methods on
  50-pair sub-pools of both pools).
- **So reading R2 below is already determined by recorded numbers**: 2.78 lies inside H21b's m23 BCa range
  [1.68, 3.27] and basic range [1.59, 3.15], and above its percentile range [1.06, 2.63]. The run recomputes it as a
  check; the report says it was known.
- **Not seen:** any basic or BCa interval on the three-seed pool, any three-seed percentile interval of j09,
  query-mean or img-mean-allseq, H21b's percentile, basic or BCa interval of query-mean or img-mean-allseq, and any
  basic or BCa interval of the H21b gap.

## Pools, rows and metric

| Pool | Routes and outcomes | Axes |
|---|---|---|
| H27, three seeds (27 to 29) | `results/savio/f2d-h27/res3/` (589 routes, 188 failing, 100 pairs) | `results/h27/axes3/`, all seven rows |
| H21b (seeds 24 to 26) | `results/h21/h21b/` (593 routes) | `results/h21/h21b/axes/` for m23, m40, j09, B3-behaviour, B3-infraction; `results/h21/top10-secondary/` for query-mean and img-mean-allseq (the stored `axes.sh` refit, whose gate passed there) |

**Rows:** m23, m40, j09, query-mean, img-mean-allseq, B3-behaviour, B3-infraction (the seven of D27 Part B, stems as
`top10-secondary`'s `STEMS`). **Metric:** as `floor-ratio-ci/run.py` Part 1 and D27 Part A. Units are the full pool's
primary units (`units_rule` admitted minus Wall), held fixed in every draw. A row's score is
`pooled_row(...)["rank_averaged"]`. The point floor is `method_free_floor(failing_gaps, 2000, 0)["best_size_mean"]`.
The ratio is score over floor.

## Bootstrap draws

Exactly `floor-ratio-ci/run.py`'s `bootstrap`, imported, not copied: 2,000 draws of `build_pool(models, 2000,
seed=0)`, resampling unit the Fail2Drive pair (manifest `pair` with any `-sNN` suffix stripped, `score_views.pair_key`,
prereg A1), axes and units fixed, the floor recomputed inside every draw by `weighted_floor` with inner seed
`numpy.random.default_rng((1, b))`. Draw 0 is the full pool. A draw whose ratio is undefined (score and floor both 0)
is left out and counted, as bca-floor did.

## Intervals, 95%, per cell

bca-floor's functions, imported unchanged (`cell`, `bca`, `basic`, `jackknife`, `common_keys_floor`):

1. **Percentile:** 2.5th and 97.5th percentile of the defined draws, with the median.
2. **Basic:** [2θ̂ − q97.5, 2θ̂ − q2.5], θ̂ the point.
3. **BCa** (Efron and Tibshirani 1993, §14.3, scipy's conventions): z0 = Φ⁻¹ of the mid-rank share of draws below the
   point; acceleration a from a jackknife over pairs (each pair removed with all its seeds, the floor on each
   leave-one-pair-out pool from one fixed key set per pool, seed `default_rng((2, 0))`, so the leave-one-out floors
   share random partitions); ends read off the defined draws at the adjusted levels by linear interpolation.

**Flags, as bca-floor defined them.** BCa is **undefined** if the share is 0 or 1, any jackknife value is undefined,
or a is not finite. A BCa end is **unstable** if its level α1 < 0.005 or α2 > 0.995 (fewer than 10 of 2,000 draws
beyond it). z0, a and both levels are reported per cell.

**The H21b gap.** Per row, gap = H21b ratio − three-seed ratio (the sign of D27 A2 flipped). Both pools hold the same
100 pair keys and `build_pool` sorts them, so draw b gives each pair the same count in both; `run.py` asserts the
sorted pair lists are identical. Point: point minus point. Draws: draw b minus draw b. Jackknife: for removed pair i,
H21b's leave-one-out ratio minus the three-seed one, the same pair removed from both pools. The three intervals then
follow from the same `cell`.

## Gates, to 1e-9, checked before any new number is written

The run stops if any fails.

1. **Three-seed points.** The floor point and the seven point ratios equal D27 `results.json` (Part A floor point,
   Part B rank-averaged ratios).
2. **Three-seed draws.** Point, median and percentile interval of the floor and of m23, m40, B3-behaviour and
   B3-infraction equal D27 Part A (`A.three_seed`), so these are the same draws.
3. **H21b, bca-floor's intervals.** The floor summary and, for m23, m40, j09, B3-behaviour and B3-infraction, the
   point, median, percentile interval, undefined count, basic interval and BCa interval, z0, acceleration, levels and
   unstable flags equal bca-floor `ratios.json` (`pools.H21b`). This also checks the jackknife.
4. **H21b, the two other rows.** query-mean and img-mean-allseq points equal `pool-size/draws.json` n100-full.
5. **Paired gap.** For the four D27 Part A rows, the percentile summary of the gap equals D27 `A.rows[row].three_minus_h21b`
   with the sign flipped (point and median negated, ends negated and swapped).
6. **Pairing.** Same 100 sorted pair keys on both pools.
7. **Code.** A unit test pins the paired-gap BCa construction against `scipy.stats.bootstrap(paired=True,
   method="BCa")` on a known case; bca-floor's own test already pins `bca` and `basic` to scipy.

## Locked readings

BCa is the primary corrected interval and basic the secondary; percentile is the recorded comparator. A label is read
with D27's `label` rule, imported: against a bar with an inclusive edge band of 0.02 in ratio units, *above* (lower end
> bar + 0.02), *below* (upper end < bar − 0.02), *edge* (an end within 0.02 of the bar), *includes* (otherwise). A BCa
label **rests on** the end(s) that decide it: above → lower end, below → upper end, includes → both, edge → the end(s)
in the band. A label that rests on an unstable end says so.

- **R1, the three-seed floor ratio, per row.** Point; percentile (with median), basic and BCa intervals; each labelled
  against 1. The row is **method-stable** if the three labels agree and **method-dependent** otherwise, naming each.
  m23 is the primary row; the other six are descriptive.
- **R2, three-seed m23 against H21b's BCa range.** *inside* if H21b's m23 BCa lower end ≤ three-seed m23 point ≤ its
  upper end; *below* if the point is under the lower end; *above* if over the upper end. It rests on the deciding end
  (inside → both, below → lower, above → upper) and says so if that end is unstable. The same rule with H21b's basic
  interval is the secondary, and with the percentile interval the comparator. This reading is known in advance (see
  disclosure). **Descriptive reverse:** H21b's m23 point against the three-seed m23 BCa and basic ranges, same rule.
- **R3, the paired H21b gap.** For m23 (primary; the other six descriptive): point; percentile (with median), basic and
  BCa intervals; each labelled against 0; method-stable or method-dependent as in R1.
- **R4, flags.** Per cell, z0, a, the BCa levels, undefined and unstable flags, and the count of unstable lower and
  upper ends over all cells.

**findings.md line.** One sentence is added to `research/findings.md` item 5 only if R1 for m23 or R3 for m23 is
method-dependent, that is, if a correction changes an m23 label that the percentile interval gives. R2 alone does not
warrant one, since its outcome follows from recorded numbers. Otherwise no findings line is added and the result is
recorded in the report and the journal only.

## Limits, known now

- **The corrections are not shown to be calibrated on this pool.** On three-seed H27 50-pair sub-pools no method was
  calibrated; BCa's m23 lower end missed in 18 of 300 (called "overcorrects", at the threshold), basic's in 15 (not
  called); both overcorrected m40, B3-behaviour and, on rescaled ends, B3-infraction; the percentile lower end
  overcorrected in no row (`h27-interval-calibration/report.md`). On H21b both corrections overcorrected m23. A
  corrected lower end above the bar is therefore weaker evidence than a percentile one.
- Every bca-floor BCa upper end was unstable; the same is expected here, so upper ends are read as "far above the
  point", not as numbers.
- Fixed axes omit fit noise; post hoc (seed 29 and every three-seed read were known first); H21b is the pool m23 was
  selected on; seeds 28 and 29 drove on A5000 GPUs and seed 27 on A40s; unit sets differ (three-seed 5, H21b 6).
- No multiplicity correction: 7 rows by 2 pools plus 7 gaps are read together, and no claim rides on any cell.

## Code and outputs

`run.py` in this folder, one command; it imports bca-floor's, floor-ratio-ci's and D27's `run.py` and copies none of
them. New code is the H21b axes folder assembly (links to the stored files), the paired gap, the gates and the reading
rules; they are tested in `tests/test_h27_three_seed_bca.py`. At most 3 threads, BLAS pinned to 1 thread. Outputs:
`results.json`, `run.log`, `report.md`.

    OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 PYTHONPATH=src \
        /opt/miniconda3/bin/python results/h21/h27-three-seed-bca/run.py --workers 2
