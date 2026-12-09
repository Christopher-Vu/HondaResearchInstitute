# Are the bootstrap floor-ratio intervals calibrated? (result)

**Post hoc, descriptive.** Protocol: `protocol.md` (b9b6d1d), committed before any coverage existed. Code: `run.py`
(e5edee7) and `tests/test_interval_calibration.py`. Outputs: `results.json` (per-sub-pool records and summaries) and
`run.log`. Every number below is **measured** by that run unless it is marked otherwise. This is a rescore of logged
rows, not a try: the `VARIANTS.md` count does not change. It uses H21b (dev seeds 24 to 26) only. H27 data was not
read. Nothing here changes H27's locked `no_conclusion`, and no cell here is a finding.

## Answer

- **No method is calibrated.** On the primary (rescaled) ends, percentile is calibrated in j09 only. Basic and BCa
  are calibrated in no row. Every method under-covers in every other row.
- **BCa and basic overcorrect in m23 and m40.** The full-pool m23 ratio falls below the BCa lower end in 37 of 300
  sub-pools (0.123, Bonferroni interval [0.074, 0.188]) and below the basic lower end in 31 (0.103 [0.059, 0.165]).
  A calibrated lower end misses about 0.025. Neither correction overcorrects in j09, B3-behaviour or B3-infraction.
- **Percentile never overcorrects, and it is biased low in every row.** Its lower end is above the truth in 0 of 300
  sub-pools for m23 and in at most 1 of 300 for any row. Its upper end is below the truth in 23 (j09) to 177
  (B3-infraction) of 300.
- **The raw ends give the same overcorrection calls.** Without the rescaling, BCa and basic still overcorrect in m23
  and m40 and nowhere else, and percentile still never overcorrects. So the reading of the lower ends does not depend
  on the rescaling. The two-sided coverage calls do depend on it (below).
- **So, by the fixed rule:** bca-floor readings (a) and (c) are not supported by a calibrated lower end. With the
  percentile end, (a) does not survive (H27's m23 is inside no24's range again) and (c) survives (H21b's m23 lower end
  1.06 clears 1.0). Reading (b) and the two-seed-floor and per-seed-floor "inside" and "neither unusual" readings are
  conservative, not wrong. Details are in "Decision rule, applied".

## Coverage, rescaled ends (primary)

Each end is moved toward the sub-pool point by c = √0.5 ≈ 0.707 (protocol, finite-population rescaling). Each cell is
the two-sided coverage with its Clopper-Pearson interval at the Bonferroni level 1 − 0.05/15 (99.67%), then the
lower-end miss rate (truth below the lower end) and the upper-end miss rate (truth above the upper end). n = 300
sub-pools per cell. A calibrated cell reads about 0.95, 0.025, 0.025. The 95% Clopper-Pearson intervals are in
`results.json`.

| Row | Percentile | Basic | BCa |
|---|---|---|---|
| m23 | 0.573 [0.487, 0.657]; 0.000; 0.427 | 0.597 [0.511, 0.679]; 0.103; 0.300 | 0.700 [0.617, 0.775]; 0.123; 0.177 |
| m40 | 0.627 [0.541, 0.707]; 0.003; 0.370 | 0.627 [0.541, 0.707]; 0.117; 0.257 | 0.693 [0.610, 0.769]; 0.113; 0.193 |
| j09 | 0.923 [0.868, 0.961]; 0.000; 0.077 | 0.817 [0.743, 0.877]; 0.017; 0.167 | 0.893 [0.831, 0.939]; 0.033; 0.073 |
| B3-behaviour | 0.660 [0.575, 0.738]; 0.000; 0.340 | 0.683 [0.600, 0.759]; 0.047; 0.270 | 0.780 [0.703, 0.846]; 0.050; 0.170 |
| B3-infraction | 0.410 [0.328, 0.496]; 0.000; 0.590 | 0.770 [0.692, 0.837]; 0.013; 0.217 | 0.877 [0.812, 0.926]; 0.017; 0.107 |
| **Call** | calibrated in j09 | not calibrated in any row | not calibrated in any row |

## Coverage, raw ends (secondary)

The same cells without rescaling. The protocol reads these against about 0.994, the coverage that a perfectly
calibrated unrescaled interval would give on half of a finite pool (approximate, for a normal statistic).
Descriptive only.

| Row | Percentile | Basic | BCa |
|---|---|---|---|
| m23 | 0.717 [0.635, 0.790]; 0.000; 0.283 | 0.713 [0.631, 0.787]; 0.080; 0.207 | 0.807 [0.732, 0.868]; 0.087; 0.107 |
| m40 | 0.730 [0.649, 0.802]; 0.000; 0.270 | 0.737 [0.656, 0.808]; 0.077; 0.187 | 0.817 [0.743, 0.877]; 0.080; 0.103 |
| j09 | 0.997 [0.971, 1.000]; 0.000; 0.003 | 0.917 [0.859, 0.956]; 0.003; 0.080 | 0.950 [0.902, 0.979]; 0.010; 0.040 |
| B3-behaviour | 0.757 [0.677, 0.825]; 0.000; 0.243 | 0.793 [0.717, 0.857]; 0.010; 0.197 | 0.847 [0.777, 0.902]; 0.030; 0.123 |
| B3-infraction | 0.593 [0.507, 0.676]; 0.000; 0.407 | 0.893 [0.831, 0.939]; 0.013; 0.093 | 0.967 [0.924, 0.989]; 0.013; 0.020 |
| **Call, against 0.95** | none (j09 over-covers) | calibrated in j09 | calibrated in j09, B3-infraction |

Even unrescaled, 12 of the 15 cells are below 0.95, and only percentile j09 reaches 0.994.

## Real against bootstrap shift and spread (protocol item 3)

Means over the 300 sub-pools. "Real" is the sub-pool point minus the full-pool ratio (the truth). "Bootstrap" is
each sub-pool's bootstrap median minus its point, and its bootstrap standard deviation (SD).

| Row | Truth | Real shift, mean | Bootstrap shift, mean | Real SD | Bootstrap SD, mean | Real SD / bootstrap SD |
|---|---:|---:|---:|---:|---:|---:|
| m23 | 2.107 | −0.303 | −0.291 | 0.457 | 0.409 | 1.12 |
| m40 | 1.864 | −0.203 | −0.267 | 0.429 | 0.379 | 1.13 |
| j09 | 1.477 | −0.073 | −0.046 | 0.145 | 0.206 | 0.71 |
| B3-behaviour | 1.475 | −0.187 | −0.161 | 0.264 | 0.275 | 0.96 |
| B3-infraction | 2.376 | −0.338 | −0.246 | 0.238 | 0.300 | 0.79 |

- **The bootstrap's downward shift mirrors a real one.** A real 50-pair sub-pool scores below the 100-pair pool on
  average, in every row, by about as much as the bootstrap median sits below the sub-pool point (m23 −0.30 against
  −0.29). `bca-floor` said its design could not test this; this table shows the shift is not only an artefact of
  duplicated pairs. For B3-infraction the real shift is larger than the bootstrap's (−0.34 against −0.25), and for
  m40 it is smaller (−0.20 against −0.27).
- **The rescaling fits j09 only.** The finite-population argument predicts real SD / bootstrap SD ≈ 0.71. j09 gives
  0.71. m23 and m40 give 1.12 and 1.13: their sub-pool points vary more than the bootstrap says, not less. That is why
  every rescaled interval except j09 is too narrow, and why the two-sided calls depend on the rescaling while the
  lower-end calls do not. Why the bootstrap understates the real spread for these rows is **not tested** here.

## Undefined counts

- **Undefined draws:** 1 per row, all in sub-pool 216 (one of its 2,000 draws has score and floor both 0). Left out
  of that sub-pool's intervals, as the protocol says.
- **Undefined BCa intervals:** 0 of 1,500.
- Sub-pools held 293 to 300 routes and 65 to 112 failing routes.

## Decision rule, applied

The protocol's rule, fixed before any coverage, read on the rescaled ends:

- **Calibrated in a row** (Bonferroni interval of two-sided coverage contains 0.95): percentile in j09. No other cell.
  Every other cell **under-covers** (interval wholly below 0.95). No rescaled cell over-covers.
- **Per method:** percentile is **calibrated in some rows** (j09). Basic and BCa are calibrated in no row.
- **Overcorrects** (Bonferroni interval of the lower-end miss rate wholly above 0.025): basic in m23 [0.059, 0.165]
  and m40 [0.069, 0.181]; BCa in m23 [0.074, 0.188] and m40 [0.066, 0.177]. Percentile in no row.
- **Biased low** (same test on the upper-end miss rate): all three methods in all five rows.

What it means for the earlier readings, by the rule's fixed text:

- **"If BCa (and, separately, basic) does not overcorrect in m23 and B3-infraction, the bca-floor readings (a), (b)
  and (c) rest on lower ends that are not too high at this pool size."** This does not hold for either correction.
  Both overcorrect in m23. Neither overcorrects in B3-infraction (BCa and basic lower-end miss 0.017 [0.003, 0.052]).
- **"If it overcorrects in m23, readings (a) and (c), which say a point is below an m23 lower end or that a lower end
  clears 1.0, are not supported by a calibrated lower end, and the report says which reading survives with the
  percentile end instead."** Both BCa and basic overcorrect in m23, so (a) and (c) are not supported by a calibrated
  lower end. With the percentile end, which does not overcorrect in m23 (0 of 300, [0.000, 0.021]):
  - **(a) does not survive.** H27's m23 point, 1.27, is above no24's percentile m23 lower end, 1.02. This is
    `two-seed-floor` Q1's "inside" reading again. `bca-floor`'s reversal of it rested on the corrected ends 1.54
    (BCa) and 1.44 (basic), which this test finds too high in m23.
  - **(c) survives.** H21b's percentile m23 lower end is 1.06, above 1.0. The percentile lower end was never above
    the truth here, so it is not too high. The margin is 0.06.
- **"If the percentile interval is biased low but does not overcorrect, the two-seed-floor and per-seed-floor
  'inside' and 'neither unusual' readings are conservative, not wrong."** The percentile interval is biased low in
  every row and overcorrects in none. So `two-seed-floor` Q1 ("inside") and `per-seed-floor` ("neither unusual",
  bar L 0.43) are conservative, not wrong.
- **Reading (b)** is not named in the overcorrection branch. It says "neither fresh seed is unusual for m23" on the
  corrected bars (BCa 0.77, basic 0.61). A lower end that is too high would make "unusual" easier, not harder, so the
  overcorrection does not weaken "neither unusual". It also agrees with the percentile reading in `per-seed-floor`.
  The B3-infraction BCa control reading (seed 28 unusual by 0.002), which `bca-floor` already set aside, uses a row
  where BCa does not overcorrect but is biased low and under-covers.

## Verification of `results.json`

An independent script (not `run.py`) recounted every cell from the 300 per-sub-pool records: inside, below, above
and undefined counts; the three shares; Clopper-Pearson intervals at 95% and 99.67% from `scipy.stats.beta`; the
calibrated, overcorrects and biased-low flags; and the shift table. Rescaled and raw, all 15 cells each.
**0 mismatches.** The truth equals `bca-floor/ratios.json` H21b within 1e-9. The run's gates 1 and 2 had passed
before any coverage (`run.log`: 36 values within 1e-6), so the intervals tested are the intervals the readings used.

## Limits

The protocol's limits, unchanged:

- **One pool size.** Sub-pools are 50 pairs and 3 seeds. Every reading used 100-pair pools with 1, 2 or 3 seeds.
  Whether m23's overcorrection holds at 100 pairs is **not tested**.
- **One population.** The Clopper-Pearson interval covers the Monte Carlo error of 300 sub-pools, not the chance that
  H21b itself is unusual.
- **The rescaling is approximate.** The shift-and-spread table shows it fits j09 only. For the other rows it
  shrinks intervals whose bootstrap spread is already near or below the real spread, so the rescaled two-sided calls
  are harsher than intended. The overcorrection and biased-low calls hold on both raw and rescaled ends.
- **Fixed axes** omit fit noise, as in `bca-floor`. This checks the intervals as they were computed, not the full
  uncertainty of a refit row.
- **In-sample.** m23 was selected with seeds 24 to 26 visible. The rows are not a random sample of methods.

Commands (compute already run; not rerun by the report session):

    PYTHONPATH=src /opt/miniconda3/bin/python results/h21/interval-calibration/run.py gate
    for k in 0 1 2 3 4 5; do PYTHONPATH=src /opt/miniconda3/bin/python results/h21/interval-calibration/run.py shard $k 6 & done; wait
    PYTHONPATH=src /opt/miniconda3/bin/python results/h21/interval-calibration/run.py merge 6
