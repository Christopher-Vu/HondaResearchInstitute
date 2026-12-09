# Bias-corrected intervals for the floor ratios (result)

**Post hoc, descriptive.** Protocol: `protocol.md` (9d2b0ce), committed before any interval existed. Code: `run.py`
(7d0547b) and `tests/test_bca_floor.py`. Outputs: `ratios.json`, `run.log`. Every number below is **measured** by
that run unless it is marked otherwise. These are rescores of logged rows, not new tries: the `VARIANTS.md` count does
not change. Nothing here changes H27's locked `no_conclusion`, and no cell here is significant or a finding.

## Answer

- **(a) Measured: H27's m23 is below no24's corrected range, on both corrections.** H27's m23 point is 1.27. no24's
  m23 lower end is 1.54 (BCa) and 1.44 (basic). This reverses `two-seed-floor` Q1, which read "inside" on the
  percentile lower end, 1.02. The BCa lower end is not flagged unstable (its level is 0.32).
- **(b) Measured: neither fresh seed is unusual for m23, on both corrections.** The bar L is 0.77 (BCa) and 0.61
  (basic), both from seed 26. Seed 27's m23 point is 0.93 and seed 28's is 1.32. This agrees with `per-seed-floor`.
  The control does not agree across corrections. For B3-infraction, BCa reads seed 28 as unusual, with a margin of
  0.002 (1.646 against a bar of 1.647). Basic reads neither as unusual (bar 1.58). The per-seed protocol says the
  control helps only when m23 is unusual, and m23 is not. So the primary answer stays "neither unusual".
  Descriptively, the unsearched behaviour rows lean low on the fresh seeds and m23 does not.
- **(c) Measured: the pooled H21b m23 interval still excludes 1.0.** The lower end is 1.68 (BCa) and 1.59 (basic),
  against 1.06 for the percentile interval. The BCa lower end is not flagged unstable (its level is 0.35).
- **The corrections move the intervals up a lot, and this is mostly the bias term.** The bias correction z0 ranges
  from 0.54 to 1.90 over the 50 cells. That means about 70% to 97% of the draws sit below the point. The acceleration is
  small (from -0.012 to 0.065), so BCa here is close to a plain bias-corrected interval.

## How far to trust the corrections

- **Every BCa upper end is flagged unstable.** Its level is between 0.9990 and 1.0000, so it rests on fewer than 10
  of the 2,000 draws, as the protocol said in advance. No rechecked reading uses an upper end. Read the BCa upper ends
  as "far above the point", not as numbers.
- **Where the bias is largest, the lower end is close to the point.** For B3-infraction on the two-seed pools, z0 is
  about 1.9, and the BCa lower end is 0.02 below the point (no24 2.16 against 2.18, no25 1.98 against 2.00, no26
  2.06 against 2.08). In that regime, a rule that compares a point with a lower end is close to comparing two points.
  This applies to the margin-0.002 control reading in (b), and it is the reason that reading is not used.
- **The two corrections mostly agree on lower ends.** They are within 0.17 of each other in 49 of the 50 cells. The
  one exception is H27 B3-behaviour (0.95 against 0.69). The largest gap on a rechecked row is s26 m23 (0.77 against
  0.61). Their upper ends often differ (s26 m23: 2.59 against 1.57).
- **Both corrections assume that the bootstrap's distortion mirrors the real one** (protocol, Limits). Here the
  downward shift comes from duplicated pairs. A resampled pool holds fewer distinct failing routes, so its floor rises.
  A real pool never duplicates a pair. So a correction can overcorrect, and this design cannot test whether it does.
  Read (a) as "the percentile 'inside' reading does not survive a bias correction", not as "H27 is below".

## Table

Cells are 95% intervals over the 2,000 pair-bootstrap draws (seed 0, the resampling unit is the pair with -sNN
stripped). Axes and units are fixed at the full pool's fit, and the floor is recomputed in every draw. The percentile
column also gives the bootstrap median. All values are measured. Seed 24 has 2 undefined draws, where the score and
the floor are both 0. They are left out of every interval and counted in `ratios.json`. The BCa upper ends are all
unstable (see above).

| Pool | Row | Point | Percentile (median) | BCa | Basic |
|---|---|---:|---|---|---|
| H21b | m23 | 2.11 | [1.06, 2.63] (1.82) | [1.68, 3.27] | [1.59, 3.15] |
| H21b | m40 | 1.86 | [0.98, 2.48] (1.66) | [1.37, 3.30] | [1.25, 2.75] |
| H21b | j09 | 1.48 | [1.10, 1.65] (1.36) | [1.32, 1.90] | [1.30, 1.86] |
| H21b | B3-behaviour | 1.48 | [0.82, 1.70] (1.28) | [1.27, 2.07] | [1.25, 2.13] |
| H21b | B3-infraction | 2.38 | [1.60, 2.46] (2.00) | [2.28, 2.93] | [2.29, 3.15] |
| H27 | m23 | 1.27 | [0.80, 1.41] (1.08) | [1.16, 1.75] | [1.13, 1.74] |
| H27 | m40 | 1.38 | [0.72, 1.67] (1.17) | [1.10, 2.10] | [1.08, 2.03] |
| H27 | j09 | 1.62 | [1.09, 1.67] (1.37) | [1.55, 1.95] | [1.56, 2.14] |
| H27 | B3-behaviour | 1.19 | [0.79, 1.68] (1.06) | [0.95, 2.14] | [0.69, 1.58] |
| H27 | B3-infraction | 1.89 | [1.28, 2.05] (1.61) | [1.74, 2.62] | [1.72, 2.49] |
| no24 | m23 | 2.00 | [1.02, 2.55] (1.71) | [1.54, 2.93] | [1.44, 2.97] |
| no24 | m40 | 1.95 | [1.02, 2.51] (1.70) | [1.48, 3.05] | [1.39, 2.88] |
| no24 | j09 | 1.60 | [1.12, 1.73] (1.43) | [1.49, 2.15] | [1.46, 2.07] |
| no24 | B3-behaviour | 1.44 | [0.84, 1.59] (1.23) | [1.29, 1.98] | [1.29, 2.04] |
| no24 | B3-infraction | 2.18 | [1.41, 2.21] (1.78) | [2.16, 2.69] | [2.15, 2.96] |
| no25 | m23 | 1.64 | [0.79, 2.06] (1.33) | [1.27, 2.78] | [1.21, 2.48] |
| no25 | m40 | 1.65 | [0.79, 2.20] (1.37) | [1.21, 2.88] | [1.09, 2.51] |
| no25 | j09 | 1.60 | [1.03, 1.70] (1.36) | [1.49, 2.09] | [1.49, 2.16] |
| no25 | B3-behaviour | 1.17 | [0.65, 1.41] (1.01) | [0.98, 2.04] | [0.94, 1.70] |
| no25 | B3-infraction | 2.00 | [1.29, 2.02] (1.63) | [1.98, 2.31] | [1.98, 2.71] |
| no26 | m23 | 1.86 | [0.93, 2.19] (1.52) | [1.56, 2.80] | [1.53, 2.79] |
| no26 | m40 | 1.90 | [0.91, 2.27] (1.53) | [1.60, 2.97] | [1.53, 2.88] |
| no26 | j09 | 1.77 | [1.17, 1.84] (1.50) | [1.71, 2.08] | [1.71, 2.38] |
| no26 | B3-behaviour | 1.51 | [0.78, 1.61] (1.22) | [1.43, 1.95] | [1.41, 2.24] |
| no26 | B3-infraction | 2.08 | [1.30, 2.10] (1.68) | [2.06, 2.45] | [2.06, 2.86] |
| s24 | m23 | 1.09 | [0.43, 1.41] (0.87) | [0.80, 1.99] | [0.76, 1.75] |
| s24 | m40 | 1.12 | [0.39, 1.43] (0.86) | [0.84, 1.99] | [0.82, 1.86] |
| s24 | j09 | 1.76 | [0.78, 2.22] (1.45) | [1.32, 2.70] | [1.30, 2.74] |
| s24 | B3-behaviour | 1.42 | [0.57, 1.82] (1.19) | [1.10, 2.46] | [1.02, 2.27] |
| s24 | B3-infraction | 2.11 | [0.78, 2.64] (1.62) | [1.65, 3.39] | [1.58, 3.44] |
| s25 | m23 | 1.01 | [0.49, 1.10] (0.77) | [0.93, 1.50] | [0.92, 1.53] |
| s25 | m40 | 0.96 | [0.45, 1.03] (0.73) | [0.89, 1.45] | [0.88, 1.47] |
| s25 | j09 | 1.46 | [0.79, 1.71] (1.19) | [1.22, 2.30] | [1.21, 2.13] |
| s25 | B3-behaviour | 1.65 | [0.81, 1.81] (1.26) | [1.50, 2.35] | [1.49, 2.48] |
| s25 | B3-infraction | 2.42 | [1.07, 2.56] (1.78) | [2.28, 3.32] | [2.27, 3.76] |
| s26 | m23 | 1.04 | [0.52, 1.48] (0.84) | [0.77, 2.59] | [0.61, 1.57] |
| s26 | m40 | 1.03 | [0.52, 1.37] (0.90) | [0.72, 2.05] | [0.68, 1.54] |
| s26 | j09 | 1.11 | [0.68, 1.34] (0.97) | [0.91, 1.79] | [0.88, 1.54] |
| s26 | B3-behaviour | 1.51 | [0.63, 1.89] (1.14) | [1.16, 3.20] | [1.13, 2.39] |
| s26 | B3-infraction | 2.01 | [0.95, 2.19] (1.53) | [1.88, 3.17] | [1.84, 3.07] |
| s27 | m23 | 0.93 | [0.49, 1.05] (0.75) | [0.80, 1.89] | [0.80, 1.37] |
| s27 | m40 | 0.83 | [0.39, 0.91] (0.63) | [0.75, 1.26] | [0.75, 1.27] |
| s27 | j09 | 1.10 | [0.65, 1.34] (0.94) | [0.91, 1.73] | [0.87, 1.56] |
| s27 | B3-behaviour | 0.88 | [0.51, 1.22] (0.78) | [0.65, 1.62] | [0.54, 1.25] |
| s27 | B3-infraction | 1.88 | [0.94, 2.10] (1.46) | [1.68, 3.48] | [1.65, 2.81] |
| s28 | m23 | 1.32 | [0.58, 1.61] (1.10) | [1.07, 2.46] | [1.03, 2.06] |
| s28 | m40 | 1.14 | [0.45, 1.59] (0.82) | [0.77, 3.00] | [0.68, 1.82] |
| s28 | j09 | 1.14 | [0.67, 1.41] (0.98) | [0.91, 2.01] | [0.87, 1.61] |
| s28 | B3-behaviour | 1.07 | [0.60, 1.46] (0.92) | [0.81, 2.32] | [0.68, 1.54] |
| s28 | B3-infraction | 1.65 | [0.86, 1.88] (1.31) | [1.42, 2.94] | [1.41, 2.44] |

Per-cell z0, acceleration, BCa levels and unstable flags are in `ratios.json`.

## Gates (passed before any corrected interval was computed)

1. **Points.** For all 10 pools, every floor and ratio point equals the recorded one within 1e-6. The recorded values
   are in `floor-ratio-ci/ratios.json` (H21b, H27), `pool-size/draws.json` n100-full and `results/h27/read.json`
   (j09), `two-seed-floor/ratios.json` (no24 to no26) and `per-seed-floor/ratios.json` (s24 to s28).
2. **Draws.** Every recorded percentile summary (median, 2.5th and 97.5th percentile) of every floor and row is
   reproduced within 1e-6, so these are the same draws. The exceptions are H21b j09 and H27 j09, which had no recorded
   interval.
3. **The BCa and basic functions** equal `scipy.stats.bootstrap` (method "BCa" and "basic") on the same draws of a
   lognormal mean, to a relative tolerance of 1e-12 (`tests/test_bca_floor.py`, 4 tests pass).

## Deviations from the protocol

None in method. For the record:

1. **Compute.** `run.py` ran in one process with 3 threads, and BLAS was pinned to 1 thread (`OMP_NUM_THREADS=1`
   and similar). The run took about 3.5 minutes. The gate shows that the pinning changed no number.
2. **Workers.** `run.py` and the test were written by an earlier worker that stopped on a usage limit. This session
   merged those commits unchanged and ran them.

## Limits

These are the protocol's limits, unchanged. Fixed axes omit fit noise (`floor-ratio-ci` D1). Seeds 24 to 26 and
H21b are in-sample. Seed 28 drove on A5000 GPUs. There is no multiplicity correction over the 10 pools by 5 rows. In
(a), H27's own corrected interval [1.16, 1.75] (BCa) overlaps no24's, but no pre-set rule reads that overlap.
