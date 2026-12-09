# Bootstrap intervals for floor ratios (result)

**Post hoc, descriptive.** Protocol: `protocol.md` (07efa8e), committed before any interval existed. Code: `run.py`
(97cbdb0). Outputs: `ratios.json`, `refit-draws.json` (the 2,000 H21b-67 refit draws), `h27-refit-draws.json`
(deviation D1), `run.log`. Every number below is **measured** by that run unless it is marked otherwise. Nothing here
changes H27's locked `no_conclusion`.

## Answer

- **By the protocol's rule, m23's drop on H27 is outside H21b's matched-size noise:** H27 minus H21b-67 is −0.70,
  interval [−1.70, −0.16], wholly below 0. m40, B3-infraction and B3-behaviour each cross 0, so their drops are
  inside the noise.
- **The answer depends on the finite-population correction.** The sensitivity interval for m23 is [−2.21, +0.29], which
  crosses 0. So does the D1 interval, which refits H27's rows inside every draw: [−1.50, +0.50].
- **The primary interval leans low.** H27's fixed-axes bootstrap median for m23 is 0.19 below its point (see Part 1),
  and that bias enters the difference. Read the m23 result as weak.
- The matched-size share does not use H27's bootstrap: 1.8% of H21b-67 draws put m23 at or below H27's 1.27. The
  unsearched rows also sit low (B3-infraction 7.5%, B3-behaviour 4.6%), so H27's pool is hard for every row, and m23
  most of all.

## Part 1: each pool's floor ratio, pair bootstrap

Both pools are SimLingo. H21b is seeds 24 to 26 (593 routes, 174 failing, 6 primary units). H27 is fresh seeds 27
and 28 (393 routes, 126 failing, 7 primary units). Axes and units are fixed; the floor is recomputed in every draw.
Cells: point (draw 0, the full pool), then the bootstrap median, then the 2.5th to 97.5th percentile over 2,000
draws.

| Row | H21b | H27 (axes fixed, protocol) | H27 (refit per draw, D1) |
|---|---|---|---|
| m23 | 2.11, med 1.82 [1.06, 2.63] | 1.27, med 1.08 [0.80, 1.41] | 1.27, med 1.48 [0.90, 2.22] |
| m40 | 1.86, med 1.66 [0.98, 2.48] | 1.38, med 1.17 [0.72, 1.67] | 1.38, med 1.40 [0.82, 2.16] |
| B3-infraction | 2.38, med 2.00 [1.60, 2.46] | 1.89, med 1.61 [1.29, 2.05] | 1.89, med 1.59 [1.26, 2.05] |
| B3-behaviour | 1.48, med 1.28 [0.82, 1.70] | 1.19, med 1.06 [0.79, 1.68] | 1.19, med 1.20 [0.84, 1.72] |
| Floor | 0.090, med 0.107 [0.087, 0.127] | 0.098, med 0.123 [0.105, 0.143] | same as fixed |

- **The points reproduce the recorded ratios** (H21b m23 2.11, `pool-size/report.md`; H27 1.27, 1.38, 1.89, 1.19,
  `results/h27/report.md`).
- **The percentile intervals are biased low.** With axes fixed, every bootstrap median is 0.13 to 0.37 below its point. A resampled
  pool holds fewer distinct failing routes, so its random floor rises: the floor medians are 0.107 against 0.090
  (H21b) and 0.123 against 0.098 (H27). This is the same pool-size effect that `pool-size/report.md` found. The
  intervals therefore sit too low and are not centred on the point.
- **D1 moves the refit rows up.** Refit on a resampled cache, a route drawn twice enters the fit twice, and m23's
  median rises to 1.48, above its point. The unrefit B3-infraction log barely moves (1.59 against 1.61), which
  confirms that the shift comes from the fit and not from the floor.

## Part 2: H27 minus H21b at matched pool size

H21b-67 is 2,000 draws of 67 of H21b's 100 pairs, without replacement, each one refit and re-scored (median 117
failing routes; floor median 0.104 [0.096, 0.114]). The draws re-admit units: 63 draws had 2 or 3 units, 1,805 had 4
to 6, and 132 had 7. The sensitivity column stretches the H21b-67 draws by 1/√0.33 = 1.74 about their median.

| Row | H27 point | H21b-67 median [2.5–97.5] | Share of H21b-67 ≤ H27 point | Difference | Interval | Sensitivity | D1 interval | D1 sensitivity |
|---|---:|---|---:|---:|---|---|---|---|
| m23 | 1.27 | 1.97 [1.30, 2.75] | 1.8% | −0.70 | [−1.70, −0.16] | [−2.21, +0.29] | [−1.50, +0.50] | [−1.94, +0.87] |
| m40 | 1.38 | 1.90 [1.33, 2.68] | 4.2% | −0.53 | [−1.61, +0.03] | [−2.13, +0.40] | [−1.46, +0.47] | [−1.93, +0.77] |
| B3-infraction | 1.89 | 2.21 [1.75, 2.67] | 7.5% | −0.32 | [−1.16, +0.04] | [−1.45, +0.31] | [−1.18, +0.04] | [−1.47, +0.31] |
| B3-behaviour | 1.19 | 1.57 [1.13, 2.11] | 4.6% | −0.38 | [−1.10, +0.21] | [−1.47, +0.45] | [−1.03, +0.33] | [−1.40, +0.61] |

**Cross-check passed.** A refit on the pair set of `pool-size/draws.json` n67-d0 gave m23 1.992, m40 1.951,
B3-infraction 2.083 and B3-behaviour 1.566. These are the recorded values exactly (difference 0).

## Deviations from the protocol

1. **D1, H27 refit per draw.** The protocol says H27 could not be refit, because `cache-w50.npz` was missing in this
   clone. It is now present (`results/savio/f2d-h27/pooled/`), so `run.py` also refits H27's four rows inside every
   pair-bootstrap draw, using the same `axes.sh` lines. A route that is drawn k times enters the fit k times. This
   column is reported beside the protocol's fixed-axes column, not in its place. It answers the protocol's first
   listed limit ("H27's interval holds axes fixed, so it omits fit noise"). On draw 0, the refit reproduces the
   fixed-axes scores (checked in `run.py`, tolerance 1e-9).
2. **Draw pairing.** The difference pairs H27 draw b+1 with H21b-67 draw b, for b from 0 to 1,999. The protocol says
   b with b, for b from 1 to 2,000. The two streams are independent, so this changes no distribution.
3. **The run was split across two sessions.** One worker ran the bootstrap and all 2,000 H21b-67 refit draws, then
   stopped before the H27 refit and the outputs. A second worker resumed with `run.py`'s own resume logic and reused
   `refit-draws.json`. Before resuming, it recomputed draws 0, 1 and 1,999 from `matched_pair_sets()` (seed 0, 67
   pairs): failing count, units, floor and all four ratios matched exactly. The bootstrap and the floors were
   recomputed in the second run, not reused. Both runs are in `run.log`.
4. **Compute.** The run used 3 workers, not 8 (limit set for this laptop). This has no effect on the results.

## Limits

- The fixed-axes H27 interval omits fit noise, and D1's refit on duplicated routes inflates refit rows. The truth for
  H27 is probably between the two columns.
- Both Part 1 intervals are biased low (see above). A bias-corrected interval was not fixed in the protocol, so none
  is reported.
- H21b is the pool on which m23 was selected, so its intervals are in-sample. H21b and H27 also differ in their unit
  sets, their GPUs (seed 28 drove on A5000s) and their seeds per pair (3 against 2).
- These intervals are descriptive. They have no multiplicity correction, and no claim depends on them.

Command: `PYTHONPATH=src /opt/miniconda3/bin/python results/h21/floor-ratio-ci/run.py --workers 3`
