# D37: per-unit decomposition of m23's floor-ratio change from H21b to the three-seed H27 pool (protocol)

**Post hoc, descriptive.** Written 2026-12-20 by laptop worker 20261220-055336-3701d and committed before `run.py`
exists and before any number in this folder is computed (an earlier attempt's protocol and partial `run.py` were lost
before any number was computed; this protocol is written fresh). Standing backlog item 4 (robustness). It rescores
stored axes only: nothing is refit, no method is chosen, tuned or added, `VARIANTS.md` does not change, and H27's
locked `no_conclusion` stays. Nothing reads `gaps/sealed/` or any UniAD file.

## The question

`results/h21/h27-unit-decomp/` split m23's ratio change from H21b (dev seeds 24 to 26, 2.107) to the two-seed H27
pool (fresh seeds 27 and 28, 1.271, a drop) into one term per scoring unit. D27 (`h27-three-seed-robust/`, Part C)
ran the same split from H21b to the three-seed H27 pool (seeds 27 to 29, 2.778, a rise). Both gave point terms only.
This check asks, for the change from H21b to three seeds:

1. Per unit, what m23 and B3-behaviour score on each of the three pools (H21b, two seeds, three seeds).
2. Do the two-seed decomposition's top contributors keep their rank on three seeds?
3. How does m23's three-seed ratio move when one unit is left out, and does its sign against H21b survive?
4. How wide are pair-resampled intervals on the top-3 unit terms and their shares?

m40 and j09 get the same readings as secondary rows. The word "drop" in the backlog item refers to the two-seed sign;
on three seeds m23's change is a rise, so this protocol says "change" throughout.

## What was known before this protocol (disclosure)

- **Read:** D27's report and `results.json`, which hold, for m23, m40, B3-behaviour and B3-infraction: every per-unit
  score on all three pools, the H21b-to-three-seed decomposition (m23: PedestriansOnRoad +0.749, RightConstruction
  −0.251, Animals leaving +0.227, BadParking −0.187, floor +0.178; total +0.671), and the paired pair-bootstrap
  interval of m23's ratio difference, three seeds minus H21b, +0.67 [−0.21, +1.38]. So for those four rows readings
  R1 below and the point terms of R3 are already determined by recorded numbers, and because the total's interval
  includes 0 the share intervals of R3 will not be read for m23 (rule below). The R1 and R3 rows are still recomputed
  and gated; they are not new findings for those rows.
- **Read:** `h27-unit-decomp/` (report and `decomp.json`), D34 (`h27-three-seed-bca/`, journal entry), D36
  (findings summary: PedestriansOnRoad carries most of m23's rank-averaged lead over B3-behaviour), the
  method-search synthesis's summary in `research/findings.md`.
- **Not seen:** j09's per-unit scores or decomposition on any pool (only its three-seed row total 0.146 and ratio 1.73
  in D27's Part B table), any leave-one-unit-out floor or ratio on any pool, and any per-term interval.

## Pools and rows

| Pool | Routes and outcomes | Axes | Primary units |
|---|---|---|---|
| H21b, seeds 24 to 26 (reference) | `results/h21/h21b/` (593 routes, 174 failing) | `results/h21/h21b/axes/` | six (Animals, BadParking, CustomObstacles, FullyBlocked, PedestriansOnRoad, RightConstruction) |
| H27, two seeds (27, 28) | `results/h27/` | `results/h27/axes/` | seven |
| H27, three seeds (27 to 29) | `results/savio/f2d-h27/res3/` (589 routes, 188 failing, 100 pairs) | `results/h27/axes3/` | five (H21b's minus Animals) |

Rows: m23 (primary), m40 and j09 (secondary), B3-behaviour (the comparator; per-unit table, readings computed and
stored, not read), B3-infraction (computed and stored only, because `describe_pool` scores it).

Described units: D27's list (the sprint's named gaps and decoys from `results/h21/h21b/report-m23.json` and the
primary units of any of the three pools). Primary units per pool by `units_rule` minus named gaps, unchanged.

## Code reused unchanged

- `results/h21/h27-unit-decomp/run.py`: `describe_pool`, `unit_scores`, `decompose`, `level_timing`, `carriers`,
  `gate`.
- `results/h21/h27-three-seed-robust/run.py`: `label`, `same_numbers`, `gate_three`, `assert_paired`.
- `results/h21/floor-ratio-ci/run.py`: `bootstrap` (pair bootstrap with the floor recomputed in every draw, null 2
  weighted by pair counts, inner seed `default_rng((1, b))`), `summary`.
- `score_views` (`run_unit_scores`, `membership`, `first_distinct`, `read_axes`, `pair_key`) and `chance`
  (`method_free_floor`, `real_pool`).

`describe_pool` scores only its four fixed rows; j09 is added by calling `unit_scores` and the same share and ratio
arithmetic on `results/*/axes*/j09.json`. That small function is new and tested.

## Reproduction gates (all to 1e-9; `run.py` writes nothing if one fails)

- **G1, two-seed per-unit numbers.** `unit_decomp.gate` passes on H21b and two seeds, and the two pools' descriptions
  and the H21b-to-two-seed decomposition of the four rows equal `h27-unit-decomp/decomp.json` (`pools`,
  `decomposition`) in every number.
- **G2, D27's three-seed numbers.** `gate_three` passes (units, per-unit scores and floor equal `results/h27/read3.json`);
  the three-seed description and the H21b-to-three-seed decomposition of the four rows equal D27's `results.json`
  (`C.pools.h27x3`, `C.decomposition.h21b_to_three_seed`) in every number; m23's three-seed ratio equals D27's
  (2.7779…).
- **G3, j09.** Its rank-averaged score (mean of its per-unit scores over the primary units) equals
  `rescore-final/h21b-check/score-seed0.json` on H21b, `results/h27/read.json` on two seeds and `read3.json` on three
  seeds; its three-seed per-unit scores equal `read3.json`'s.
- **G4, bootstrap.** `bootstrap` on three seeds and on H21b reproduces D27's `A.three_seed` and `A.h21b` summaries; the
  sorted pair keys of the two pools are identical (`assert_paired`), so draw b gives each pair the same count in both.
  For the four rows and every draw, the mean of the per-draw per-unit scores over the primary units divided by the
  draw's floor equals `bootstrap`'s per-draw ratio; the per-draw sum of decomposition terms equals the per-draw ratio
  difference, and its summary equals D27's `A.rows.<row>.three_minus_h21b`. Draw 0 equals the point.
- **G5, leave-one-unit-out.** With no unit left out, the recomputed floor equals the pool's joint floor.

## What is computed

1. **Per-unit table.** For every row and described unit on each pool: rank-averaged and top-10 best match, timing, the
   unit's floor at the joint best size, unit ratio, share of the row total, best axis (rank, size, failing-slice
   overlap, overlap pairs). From `describe_pool` (plus the j09 addition).
2. **Decompositions.** `decompose` for H21b to two seeds and H21b to three seeds, every row, with `level_timing` and
   `carriers` as before.
3. **Leave-one-unit-out (LOUO).** For each row and each three-seed primary unit U: the row's ratio on three seeds with U
   removed from the primary set (score = mean of the other four units' per-unit scores; floor =
   `method_free_floor` on the other four units' failing slices, 2,000 draws, seed 0, best size chosen again) and the
   same on H21b with U removed from its six units. Points only, no interval.
4. **Pair-bootstrap term intervals.** 2,000 draws, `build_pool` seed 0 inside `bootstrap`, axes and unit sets held
   fixed. In each draw: every row's per-unit rank-averaged scores on both pools (`run_unit_scores` on that draw's
   weights), each pool's floor from `bootstrap`, and `decompose` H21b to three seeds. For each row the top-3 unit
   terms are the three largest |term| of the point decomposition (floor excluded). For each: term point, median and
   2.5th to 97.5th percentile; share (term / total) point, median and percentiles; the share of draws in which the
   term has the point's sign; and the share of draws in which the unit is the largest |unit term|.

## Locked readings

- **R1, rank keep** (m23, m40, j09). Unit terms of the H21b-to-two-seed decomposition ranked by |term|, floor
  excluded; take the top 3. For each, its rank by |term| among the H21b-to-three-seed unit terms, or *absent* if the
  unit has no term there (not primary on H21b or on three seeds). Label: **keeps** if all three hold their rank;
  **top keeps** if rank 1 holds and some other does not; **changes** if the rank-1 unit differs. The report gives each
  term's sign beside its rank, since a unit can keep its rank with its sign flipped.
- **R2, leave one unit out** (m23, m40, j09). Per U: three-seed LOUO ratio, H21b LOUO ratio, their difference, and
  whether the difference has the same sign as the full-pool difference (three seeds minus H21b). Label: **sign holds**
  if it does for every U; otherwise **sign rests on** the set of U whose removal flips it or makes it exactly 0.
  Also listed: any U whose removal puts the three-seed LOUO ratio at or below 1.
- **R3, term intervals** (m23, m40, j09, top-3 terms each). Each term interval is labelled against 0 by D27's
  `label` (edge band 0.02 in ratio units): *above*, *below*, *edge* or *includes*. A share interval is read only when
  the row's total interval (three seeds minus H21b, the same draws) is *above* or *below*; otherwise the share
  interval is printed but marked **not read: the total's interval includes 0**, because the share is unbounded in
  draws where the total is near 0.
- **Findings line.** One line is added to `research/findings.md` item 5 if either (a) m23's PedestriansOnRoad term
  interval is not *above* 0, or (b) R2 says m23's sign rests on PedestriansOnRoad. Either qualifies the existing
  sentence that PedestriansOnRoad "carries 112% of the three-seed rise". If neither holds, no findings line is added
  and the report alone records the check.

## What this cannot show

- Post hoc: seed 29's outcomes, D27's decomposition and every row total were known first (see disclosure).
- Axes and unit sets are fixed inside the bootstrap, so fit noise and unit-admission noise are left out; earlier
  fixed-axes intervals on these pools leaned low (D27, D34).
- The decomposition order (floor first, then unit terms) and the unit-set terms follow fixed choices from
  `h27-unit-decomp`; another order moves weight between terms.
- LOUO changes the unit set the scoring rule would admit; it describes sensitivity, it is not another valid score.
- H21b is the pool m23 was selected on. Seeds 28 and 29 drove on A5000 GPUs and seed 27 on A40s.
- Descriptive intervals with no multiplicity correction; no claim rides on them.

## Outputs

`run.py`, `results.json` (every number), `run.log`, `report.md` in this folder; tests in
`tests/test_h27_three_seed_unit_decomp.py`. No existing file changes.

    PYTHONPATH=src /opt/miniconda3/bin/python results/h21/h27-three-seed-unit-decomp/run.py > results/h21/h27-three-seed-unit-decomp/run.log 2>&1
