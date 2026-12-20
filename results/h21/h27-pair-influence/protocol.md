# D30: pair influence on the three-seed H27 pool (protocol)

**Post hoc, descriptive.** Written 2026-12-19 by laptop worker 20261219-025806-9626 and committed before `run.py`
exists and before any score of a reduced pool is computed. Standing backlog item 4 (robustness). It rescores stored
axes only: nothing is refit, no row is added or chosen, and `VARIANTS.md` is unchanged. H27's locked reading stays
`no_conclusion` (`results/h27/report.md`) and the three-seed read stays descriptive. Dev data only; nothing reads
`gaps/sealed/` or any UniAD file.

## Question

D27 (`results/h21/h27-three-seed-robust/report.md`, Part C) found that one unit, PedestriansOnRoad, carries m23's
ratio change in both directions: 70% of the two-seed drop from H21b and 112% of the three-seed rise. On three seeds
m23's best PedestriansOnRoad axis is 9 routes from pairs f2d-86 to f2d-89. This asks whether m23's three-seed result
(its lead over B3-behaviour and its floor ratio) is carried by one or two Fail2Drive pairs or is spread over many.

## What was seen before this protocol (disclosure)

- Every number in D27's `report.md` and `results.json`, `results/h27/read3.json`, `results/h27/report.md`
  ("Three-seed read"), `results/h21/h27-unit-decomp/report.md`, and the H21b studies
  `results/h21/pair-influence/` and `results/h21/pair-influence-refit/` (reports and outputs).
- From those recorded numbers, while choosing the rule below, the author worked out that on H21b the joint removal of
  the top 3 pairs moves m23's lead over B3-behaviour by 0.038 (rank-averaged) and 0.056 (top-10), and that these are
  below H21b's half-widths (0.070 and 0.094). So the rule's H21b label for the lead is known in advance: "spread".
- Layout only (no scoring): the three-seed manifest (`results/savio/f2d-h27/res3/manifest.json`) has 600 entries;
  `pair` carries no seed suffix and `base_id` carries `-s27`, `-s28` or `-s29`. One full-pool floor run reproduced
  read3.json's 0.08438 in 0.54 s (timing only).
- **Not seen:** any score, floor or ratio of a reduced three-seed pool, and any H21b floor ratio under removal.

## Pools and rows (fixed)

| Pool | Routes | Axes | Primary units |
|---|---|---|---|
| H27 three seeds (27 to 29), decision | `results/savio/f2d-h27/res3/` (589 scored, 188 failing, 100 pairs) | `results/h27/axes3/` | read3.json: BadParking, CustomObstacles, FullyBlocked, PedestriansOnRoad, RightConstruction |
| H21b (24 to 26), comparison | `results/h21/h21b/` (593 scored, 174 failing, 100 pairs) | `results/h21/h21b/axes/` | Animals, BadParking, CustomObstacles, FullyBlocked, PedestriansOnRoad, RightConstruction |

**Rows:** m23, B3-behaviour, B3-infraction. **The caption row is left out:** no caption groups are stored for any
H27 pool (nothing under `results/h27/` or `results/savio/f2d-h27/`).

**Pair key:** the manifest `pair` with any trailing `-sNN` removed (prereg A1, `score_views.pair_key`). Removing a
pair removes every scored route with that key: slice and twin, every seed.

## Scoring a reduced pool

Exactly as the H21b study (`results/h21/pair-influence/protocol.md`), by importing its `run.py` unchanged:
`reduced_scores` restricts each stored axis to the remaining routes, keeps the first 10 distinct axes, takes each
unit's failing slice routes, and scores with `run_unit_scores` at weight 1; a row is the plain mean over the units.
`jaccard(empty, empty) = 0`.

**Floor and ratio (new here).** The floor of a reduced pool is
`chance.method_free_floor(real_pool(reduced, units)["failing_gaps"], 2000, 0)["best_size_mean"]`: the call that gave
read3.json's 0.0844 and D27's Part A point. A row's ratio is its rank-averaged score divided by that floor.

**Unit admission, two modes** (as H21b): **F**, fixed to the full pool's primary set (decision mode), and **R**,
`units_rule` rerun on the reduced pool, admitted minus Wall (descriptive).

## Quantities and influence

Per pool and mode: each row's rank-averaged (RA) and top-10 (T10) score; per-unit RA and T10 (F only); contrasts
m23 minus B3-behaviour and m23 minus B3-infraction, and the reference B3-infraction minus B3-behaviour, RA and T10;
the floor; each row's ratio.

- **Leave one pair out**, all 100 pairs: `delta_p = Q(full) - Q(full \ {p})`. Positive means p holds Q up.
- **Top-k**, k = 1, 2, 3: pairs by delta, largest first, deltas equal to 12 decimals tie, ties to the smaller N in
  `f2d-N` (the H21b `order`). The k pairs are removed together and scored once: `drop_k = Q(full) - Q(full \ top-k)`.
- For contrasts also the bottom-k (most negative first) and single-pair sign flips, as H21b.

**Verdict quantities** (H27 three seeds, mode F): V1 = m23 minus B3-behaviour, RA (the prereg primary metric and
rival); V2 = the same, T10; V3 = m23's ratio.

## Decision rule (locked before any number)

**Half-width h** of a verdict quantity: half the width of its recorded 95% pair-bootstrap interval (2,000 draws, seed
0, axes fixed), read by `run.py` from the file named here:

| Quantity | H27 three seeds | H21b |
|---|---|---|
| V1 | read3.json, m23 `minus_B3_behaviour` [−0.041, +0.157], h ≈ 0.099 | `top10-secondary/top10.json` [−0.004, +0.135], h ≈ 0.070 |
| V2 | D27 `results.json` B, m23 top-10 [−0.062, +0.226], h ≈ 0.144 | `top10.json` [−0.005, +0.183], h ≈ 0.094 |
| V3 | D27 `results.json` A, m23 ratio [1.51, 3.13], h ≈ 0.81 | `floor-ratio-ci/ratios.json` [1.06, 2.63], h ≈ 0.78 |

**Label** of a quantity with Q(full) > 0, from its joint drops:

- **one pair:** drop_1 > h (removing the single most influential pair moves Q by more than its sampling half-width);
- **two or three pairs:** drop_1 <= h and drop_3 > h (the report says whether drop_2 > h already);
- **spread:** drop_3 <= h.

"Concentrated" means one pair, or two or three pairs. A contrast with Q(full) <= 0 is "no lead".

**Verdicts (H27 three seeds, mode F).** The lead: the shared label of V1 and V2, otherwise "mixed", naming which
metric gave which. The ratio: V3's label. If mode R gives a different label for any of V1 to V3, the verdict is
tagged "admission-sensitive" and the report says how.

**Comparison with H21b (descriptive).** (i) The same rule on H21b with H21b's half-widths, for V1 to V3. (ii) The H21b
study's share band (single-pair if share_1 >= 0.5; few-pair if max(share_2, share_3) >= 0.5; distributed otherwise;
`share_k = drop_k / Q(full)`) on H27 for V1 to V3, set beside H21b's recorded "few-pair" for V1 and V2. (iii) The top
pair of each pool and whether it is `f2d-86`.

**PedestriansOnRoad pairs.** Every pair with at least one failing PedestriansOnRoad slice route on the three-seed pool
is named, with its failing slice routes, its delta on V1 to V3 and its rank among the 100. Descriptive: the joint
removal of all of them.

**Top-n list:** n = 10 per verdict quantity in `results.json` (pair, delta, failing slice routes by unit, joint drops);
the report shows the top 5 for V1 to V3 and every PedestriansOnRoad pair. Every delta is in `lopo.csv`.

## Reproduction gate (run.py writes nothing if one fails; numbers to 1e-9)

1. **Layout.** Both pools: 100 pair keys `f2d-N`; stripped `pair` equals stripped `base_id` on every entry; 589 and
   188 (three seeds), 593 and 174 (H21b) scored and failing routes.
2. **Three-seed full pool** (empty removal): the units, the three rows' RA and T10 and per-unit RA, the floor, the
   three ratios and V1 equal read3.json; V2 equals D27 `results.json` B.
3. **H21b full pool:** the units, the three rows' RA, T10 and V1, V2 equal `top10.json`; m23's ratio equals
   `ratios.json` `h21b` point.
4. **H21b leave-one-out:** every value in `results/h21/pair-influence/lopo.csv` for a quantity computed here (both
   modes) is reproduced.
5. **Test** (`tests/test_h27_pair_influence.py`): the run reproduces D27's reported full-pool numbers at D27's printed
   precision (m23 0.234, 0.311, ratio 2.78; B3-behaviour 0.149, 0.202, ratio 1.77; lead +0.085 and +0.109). If not,
   stop. The test also covers the label rule on synthetic values.

## Limits known in advance

- Post hoc: D27 and every H27 read were known first. H21b is the pool m23 was selected on.
- Axes are held fixed. The H21b refit study found that refitting moves the lead by more than any pair does; that is
  not measured here.
- Top-k sets are ranked from single-pair deltas, not searched, so drop_2 and drop_3 are lower bounds on the worst
  two or three pairs.
- The half-widths come from fixed-axes bootstraps whose medians sit below their points (D27), so h is a sampling
  scale, not a test. No interval is computed under removal; nothing is corrected for multiplicity.
- The floor is a 2,000-draw Monte Carlo mean with seed 0. A removal that changes the failing pool changes the floor
  through both the pool and the draw, and the two are not separated.
- A pair's three seed copies are removed together, so this cannot separate "one scenario" from "three correlated
  drives".

## Outputs

`run.py`, `tests/test_h27_pair_influence.py`, `results.json`, `lopo.csv`, `run.log`, `report.md`.

    PYTHONPATH=src /opt/miniconda3/bin/python results/h21/h27-pair-influence/run.py > results/h21/h27-pair-influence/run.log
