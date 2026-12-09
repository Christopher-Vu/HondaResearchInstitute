# Single-seed floor ratios, SimLingo seeds 24 to 28 (result)

**Post hoc, descriptive.** Protocol: `protocol.md` (9bab6aa), committed before any single-seed number existed. Code:
`run.py`. Outputs: `ratios.json`, `run.log`. Every number below is **measured** by that run. These are rescores of
logged rows, not new tries: the `VARIANTS.md` tries count does not change. Nothing here changes H27's locked
`no_conclusion`. No cell here is significant or a finding.

## Answer

- **By the protocol's rule, neither fresh seed is unusual for m23.** The bar L is the lowest m23 lower interval end
  among seeds 24 to 26: 0.43 (seed 24). Seed 27's m23 point is 0.93 and seed 28's is 1.32. Both are above L.
- **The same holds for every row, the unfitted control included.** No fresh-seed point falls below its row's bar
  (m40 0.39, j09 0.68, B3-behaviour 0.57, B3-infraction 0.78). So the control cannot separate "the fresh seeds are
  hard" from "the drop is specific to the finalist", because neither shows at this size.
- **What the table shows, without a rule.** At single-seed size m23 sits near 1 on every seed, in-sample ones
  included: 1.09, 1.01 and 1.04 on seeds 24 to 26, against 0.93 and 1.32 on 27 and 28. Seed 27 is 0.08 below the
  in-sample range and seed 28 is above it. m23's 2.11 on H21b therefore appears only when three seeds are pooled. A
  single fresh seed shows no drop from it, because no single seed reaches it. This fits the pool-size result
  (`pool-size/report.md`: refit rows' ratios grow with pool size).
- **The rule is weak, as the protocol said in advance.** Single-seed intervals are wide (m23 spans about 0.4 to 1.5),
  and the fixed-axes intervals are biased low (every bootstrap median is 0.10 to 0.64 below its point). A fresh seed
  would need an m23 point under 0.43 to count as unusual. So "neither unusual" means "not distinguishable at this
  size", not "the same".
- **The unfitted rows lean lower on the fresh seeds.** B3-infraction is 2.01 to 2.42 on seeds 24 to 26, and 1.88
  and 1.65 on 27 and 28. B3-behaviour is 1.42 to 1.65, and 0.88 and 1.07. Both fresh points of both rows are below
  every in-sample point, but all are above the rule's bars. m23's fresh points are not below the in-sample range in
  this way. This is descriptive only.

## Table

Every row is refit on each seed's own rows with `h27-fresh-seeds/axes.sh`. **Refit:** m23, m40, j09, B3-behaviour.
**Fixed rule, no fit:** B3-infraction. Cells: point (the full single-seed pool), bootstrap median, then the 2.5th to
97.5th percentile over 2,000 pair-bootstrap draws, with axes and units fixed and the floor recomputed in every draw.
All values are measured.

| Seed | Routes | Failing | Pairs | Primary units | Floor | m23 | m40 | j09 | B3-behaviour | B3-infraction |
|---|---:|---:|---:|---|---|---|---|---|---|---|
| 24 | 200 | 52 | 100 | 1: CustomObstacles | 0.157, med 0.201 [0.162, 0.257] | 1.09, med 0.87 [0.43, 1.41] | 1.12, med 0.86 [0.39, 1.43] | 1.76, med 1.45 [0.78, 2.22] | 1.42, med 1.19 [0.57, 1.82] | 2.11, med 1.62 [0.78, 2.64] |
| 25 | 198 | 56 | 100 | 2: Animals, CustomObstacles | 0.145, med 0.195 [0.155, 0.239] | 1.01, med 0.77 [0.49, 1.10] | 0.96, med 0.73 [0.45, 1.03] | 1.46, med 1.19 [0.79, 1.71] | 1.65, med 1.26 [0.81, 1.81] | 2.42, med 1.78 [1.07, 2.56] |
| 26 | 195 | 66 | 99 | 2: BadParking, CustomObstacles | 0.136, med 0.184 [0.146, 0.223] | 1.04, med 0.84 [0.52, 1.48] | 1.03, med 0.90 [0.52, 1.37] | 1.11, med 0.97 [0.68, 1.34] | 1.51, med 1.14 [0.63, 1.89] | 2.01, med 1.53 [0.95, 2.19] |
| 27 | 199 | 61 | 100 | 2: ConstructionPermutations, CustomObstacles | 0.143, med 0.190 [0.150, 0.230] | 0.93, med 0.75 [0.49, 1.05] | 0.83, med 0.63 [0.39, 0.91] | 1.10, med 0.94 [0.65, 1.34] | 0.88, med 0.78 [0.51, 1.22] | 1.88, med 1.46 [0.94, 2.10] |
| 28 | 194 | 65 | 99 | 2: BadParking, CustomObstacles | 0.136, med 0.183 [0.144, 0.224] | 1.32, med 1.10 [0.58, 1.61] | 1.14, med 0.82 [0.45, 1.59] | 1.14, med 0.98 [0.67, 1.41] | 1.07, med 0.92 [0.60, 1.46] | 1.65, med 1.31 [0.86, 1.88] |
| **Rule bar L** | | | | | | 0.43 | 0.39 | 0.68 | 0.57 | 0.78 |
| **Fresh seeds below L** | | | | | | none | none | none | none | none |

The per-seed routes and failing counts sum to the pooled ones (H21b 593 and 174, H27 393 and 126). The seed 24 to
26 counts match `robust-h21b/report.md`.

## Gates (all passed before any single-seed number was read)

1. **H21b pooled.** Refit on `results/savio/f2d-h21b/pooled/` and scored by `run.py`: m23 2.107, m40 1.864, j09
   1.477, B3-behaviour 1.475, B3-infraction 2.376. These equal `floor-ratio-ci/ratios.json` and `pool-size/draws.json`
   n100-full within 1e-9.
2. **H27 pooled.** m23 1.271, m40 1.375, j09 1.615, B3-behaviour 1.186, B3-infraction 1.886. These equal
   `floor-ratio-ci/ratios.json` and `results/h27/read.json` within 1e-9.
3. **Seed 24 to 26 fits.** All nine axes files per seed equal `robust-h21b/s2N/axes/`.

## Deviations from the protocol

1. **D1, undefined draws.** Seed 24 admits one primary unit, CustomObstacles, with 8 failing routes. In 2 of its
   2,000 draws (1467 and 1783) none of those 8 routes is drawn, so the row score and the floor are both 0 and the ratio
   is undefined. The first run let those NaN draws into the percentiles. Seed 24's intervals came out as NaN, and the
   rule silently read "neither unusual" on a NaN bar. That run's output was discarded. `run.py` now leaves undefined
   draws out of the median and interval, counts them (`undefined_draws` in `ratios.json`: 2 for every row of seed
   24, 0 elsewhere), and refuses to apply the rule to a non-finite value. The points are the same in both runs. The
   protocol fixed no handling for undefined draws.
2. **Inputs.** The task named `results/savio/f2d-h21b/s24..s26/` as the single-seed inputs. The protocol chose to
   subset the pooled archives instead, for the reasons it gives (no `cache-w50.npz`, un-pooled ids, routes the pool
   dropped), so all five seeds are built one way. Whether a fit on those per-seed archives would match was not checked.
   `robust-h21b/report.md` also lists this as unverified.
3. **Extra refits.** `axes.sh` also builds query-mean and img-mean-allseq. They are built and not scored.

## Limits

- **The units differ from the pooled reads.** A single seed admits 1 or 2 primary units, and CustomObstacles is in
  every one. H21b pooled has 6 and H27 pooled has 7. A single-seed ratio mostly measures CustomObstacles plus one other
  type, and the other type changes between seeds. So this table cannot say which units drive the pooled drop.
- Each single-seed pool has fewer than read.py's 300 routes, and seed 24 also has fewer than its 2 units. H27's own
  rule would call each pool "untested".
- The fixed-axes intervals omit fit noise and are biased low (see Answer). The rule's bar therefore sits low.
- Seeds 24 to 26 are in-sample: m23 was selected with them visible. Seed 28 drove on A5000 GPUs.
- There is no multiplicity correction. Five rows by five seeds are read together, and no claim rides on any cell.

Command: `PYTHONPATH=src /opt/miniconda3/bin/python results/h21/per-seed-floor/run.py --workers 3` (about 45 minutes
on this laptop; the two pooled refits take about 16 minutes each).
