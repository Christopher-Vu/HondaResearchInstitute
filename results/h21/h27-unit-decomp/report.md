# Per-unit decomposition of H27's m23 drop (report)

**Post hoc, exploratory, descriptive.** This follows `protocol.md` in this folder, committed (e878421) before any
number was computed. H27's locked read stays `no_conclusion`; nothing here selects a method or adds a claim about H27.
Dev data only. Every number is **measured** by `run.py` and stored in `decomp.json`.

## Answer

**For m23, one unit carries the drop: PedestriansOnRoad, at 70% of it.** m23's ratio falls by 0.837, from 2.107 on
H21b to 1.271 on H27. The PedestriansOnRoad term is −0.586. The rest is small and partly cancels: the floor rises
(14%), the unit set changes (15% net), and the other four common units add 2%.

**Pool size explains little of the row's drop at the median.** At H27's size (the ten 67-pair draws), m23's median
ratio is 2.018, so the median accounts for 11% of the drop. The ten draws range from 1.332 to 2.566, and H27's 1.271
is below all of them.

**PedestriansOnRoad changed its best-matching axis.** On H21b, m23's best match for the unit is a 4-route axis (rank
9) that holds 4 of the 9 failing PedestriansOnRoad routes. Three of those 4 come from one pair, f2d-86, which
failed under all three seeds. On H27, no small axis matches the unit. The best match is m23's first axis, 98 routes
that hold all 6 failing PedestriansOnRoad routes (Jaccard 0.061). The unit's change, −0.264, is almost all level
(−0.280), not timing (+0.016). At matched size this pattern is within the in-sample spread. PedestriansOnRoad's
score over the ten 67-pair draws runs from 0.010 to 0.800 (median 0.283). In 7 of the 8 draws that admit the unit,
a 3- or 4-route axis matches it. One draw (n67-d5, 0.055) looks like H27.

## Reproduction gate: passed (measured)

`run.py` asserts all of these to 1e-9 before it writes anything:

- **Units, scores and floors.** On both pools, the primary units, the four rows' rank-averaged scores and the joint
  floor equal the committed values. For H21b those are `rescore-final/h21b-check/score-seed0.json` and
  `chance-floor/chance.json`; for H27, `results/h27/read.json`.
- **Per-unit scores.** Each row's mean of per-unit scores over the primary units equals its row score. Each unit
  score equals the unweighted hand form (`rank_averaged_best_match`).
- **Per-unit floors.** The mean over primary units of the per-unit floors, taken at the joint best size, equals the
  joint floor.
- **The ten 67-pair draws.** Each was recomputed from `pool-size/run.py`'s own plan (the same pair sets, not
  redrawn). Each reproduces its stored units, floor and all seven stored row ratios in `pool-size/draws.json`.
- **Decomposition.** For every row, the terms sum to R27 − R21.

## Pools

| | Routes | Failing | Primary units | Joint floor (best size) |
|---|---:|---:|---|---|
| H21b | 593 | 174 | Animals, BadParking, CustomObstacles, FullyBlocked, PedestriansOnRoad, RightConstruction | 0.0901 (17) |
| H27 | 393 | 126 | Animals, BadParking, ConstructionPedestrian, ConstructionPermutations, CustomObstacles, FullyBlocked, PedestriansOnRoad | 0.0985 (12) |

## m23, per unit

Score is the rank-averaged best match. Share is the unit's part of the row total. Floor is the unit's random-group
floor at the pool's joint best size, and ratio is score divided by floor. Best is the rank of the best axis, its
size, and the failing-slice routes it holds out of the unit's total.

| Unit | H21b score | share | floor | ratio | best | H27 score | share | floor | ratio | best |
|---|---:|---:|---:|---:|---|---:|---:|---:|---:|---|
| PedestriansOnRoad | 0.325 | 0.29 | 0.082 | 3.94 | #9, 4 routes, 4 of 9 | 0.061 | 0.07 | 0.087 | 0.70 | #1, 98 routes, 6 of 6 |
| RightConstruction | 0.248 | 0.22 | 0.078 | 3.16 | #4, 8, 4 of 8 | (0.159, not primary: 4 failing) | | 0.075 | 2.11 | #5, 19, 4 of 4 |
| CustomObstacles | 0.189 | 0.17 | 0.110 | 1.71 | #6, 116, 25 of 28 | 0.177 | 0.20 | 0.116 | 1.52 | #9, 7, 4 of 18 |
| BadParking | 0.174 | 0.15 | 0.091 | 1.92 | #2, 7, 3 of 12 | 0.174 | 0.20 | 0.101 | 1.73 | #7, 9, 4 of 9 |
| FullyBlocked | 0.116 | 0.10 | 0.089 | 1.31 | #5, 12, 3 of 11 | 0.129 | 0.15 | 0.095 | 1.35 | #8, 9, 3 of 7 |
| Animals | 0.088 | 0.08 | 0.090 | 0.97 | #6, 116, 12 of 12 | 0.082 | 0.09 | 0.099 | 0.82 | #1, 98, 8 of 8 |
| ConstructionPedestrian | (0.062, not primary) | | 0.082 | 0.76 | #10, 5, 1 of 9 | 0.182 | 0.21 | 0.095 | 1.92 | #5, 19, 5 of 7 |
| ConstructionPermutations | (0.077, not primary) | | 0.078 | 0.98 | #7, 20, 3 of 8 | 0.071 | 0.08 | 0.095 | 0.75 | #1, 98, 7 of 7 |
| Wall (named, not primary) | 0.351 | | 0.094 | 3.75 | #5, 12, 9 of 14 | 0.288 | | 0.103 | 2.79 | #8, 9, 6 of 10 |
| RightOfWay (decoy) | 0.022 | | 0.050 | 0.43 | | 0.041 | | 0.076 | 0.54 | |

The decoys ImageOnObject, ObscuredStop and PassableObstacles have no failing slice routes on either pool, so they
score 0 and have no floor. Animals and ConstructionPermutations are decoys in the sprint view but primary units on
H27.

## Decomposition of the ratio change, all four rows

Terms are in ratio units and sum to R27 − R21. The percentage is each term's share of the drop; a negative share
means the term worked against the drop.

| Term | m23 | m40 | B3-behaviour | B3-infraction |
|---|---|---|---|---|
| R21 → R27 | 2.107 → 1.271 | 1.864 → 1.375 | 1.475 → 1.186 | 2.376 → 1.886 |
| Total | −0.837 | −0.489 | −0.289 | −0.490 |
| Floor | −0.118 (14%) | −0.128 (26%) | −0.110 (38%) | −0.175 (36%) |
| PedestriansOnRoad | **−0.586 (70%)** | +0.219 (−45%) | +0.050 (−17%) | +0.050 (−10%) |
| CustomObstacles | −0.027 (3%) | −0.033 (7%) | −0.034 (12%) | +0.033 (−7%) |
| Animals | −0.013 (2%) | −0.031 (6%) | +0.018 (−6%) | −0.243 (50%) |
| BadParking | +0.001 (0%) | −0.049 (10%) | −0.021 (7%) | −0.033 (7%) |
| FullyBlocked | +0.028 (−3%) | −0.041 (8%) | +0.087 (−30%) | +0.030 (−6%) |
| RightConstruction leaves | −0.128 (15%) | **−0.298 (61%)** | **−0.184 (64%)** | +0.146 (−30%) |
| ConstructionPermutations joins | −0.084 (10%) | −0.135 (28%) | −0.084 (29%) | −0.191 (39%) |
| ConstructionPedestrian joins | +0.091 (−11%) | +0.007 (−1%) | −0.012 (4%) | −0.107 (22%) |
| Unit-set change, net | 14% | 87% | 97% | 31% |
| Reading (protocol rule) | one unit: PedestriansOnRoad | one unit (RightConstruction); the unit-set change also carries it | one unit (RightConstruction); the unit-set change also carries it | spread |

How to read the table:

- **m23** is the only row whose drop sits mainly in a common unit.
- **m40 and B3-behaviour** lose most through the unit set. RightConstruction, a unit where both score high, leaves
  H27's primary set: it has 4 failing slice routes there, under the rule's 5.
- **B3-infraction** reads as spread. Its largest term, Animals, is 49.6% of the drop, just under the rule's half.
- **For m40**, PedestriansOnRoad moves the other way (0.138 to 0.237). On H27, m40's best match for the unit is a
  2-route axis made of pair f2d-86's two seeds.

## Pool size: H21b at 67 pairs

The ten 67-pair draws hold 395 to 399 routes and 101 to 127 failing routes; H27 has 393 and 126. Pool-size share is
(median at 67 pairs − H21b) / (H27 − H21b).

| Row | H21b ratio | Median at 67 pairs (range) | H27 ratio | Pool-size share |
|---|---:|---|---:|---:|
| m23 | 2.107 | 2.018 (1.332 to 2.566) | 1.271 | 11% |
| m40 | 1.864 | 1.824 (1.468 to 2.572) | 1.375 | 8% |
| B3-behaviour | 1.475 | 1.464 (1.066 to 2.303) | 1.186 | 4% |
| B3-infraction | 2.376 | 2.091 (1.984 to 2.330) | 1.886 | 58% |

**m23's common units at 67 pairs.** Every H27 value is inside the range of the ten draws.

| Unit | H21b | Median at 67 pairs (range) | Admitted in | H27 |
|---|---:|---|---:|---:|
| PedestriansOnRoad | 0.325 | 0.283 (0.010 to 0.800) | 8 of 10 | 0.061 |
| CustomObstacles | 0.189 | 0.167 (0.122 to 0.204) | 10 | 0.177 |
| BadParking | 0.174 | 0.264 (0.074 to 0.360) | 8 | 0.174 |
| FullyBlocked | 0.116 | 0.187 (0.111 to 0.316) | 9 | 0.129 |
| Animals | 0.088 | 0.079 (0.028 to 0.122) | 6 | 0.082 |

**What this says, descriptively.**

- **By the median, pool size accounts for little of m23's drop.** It covers 11% of the row's drop and 16% of
  PedestriansOnRoad's.
- **The spread at that size is wide.** H27's PedestriansOnRoad value sits inside it. m23's row ratio at H27 (1.271)
  is just below the lowest draw (1.332).
- **B3-infraction is the row whose drop is most like a pool-size effect.** That row is not refit. Its median at 67
  pairs covers 58% of its drop.

## Deviations from the protocol

- **`overlap_pairs` was added after the first run.** It records the pair keys of the routes in a unit's best axis
  that are failing unit routes. It was added after seeing the PedestriansOnRoad numbers, to say which pairs the
  match rests on. Every other number in the first run's output is identical to the final one (checked).
- **The first run described only each pool's own primary units.** The protocol asks for the primary units of
  either pool, so RightConstruction on H27 and ConstructionPedestrian on H21b were missing. Fixed and re-run;
  nothing else changed.
- **The draw gate is stricter than the protocol.** It checks all seven stored row ratios per draw, not four.
- **The per-unit pool-size share is unstable when a unit barely moved.** BadParking's m23 share is 211 because its
  H27 value equals its H21b value to three decimals. Only the row shares and PedestriansOnRoad's are quoted here.
  The rest are in `decomp.json`.
- **The draw plan of `pool-size/run.py` was moved into a function, `draw_plan`.** Its behaviour is unchanged: the
  gate reproduces every stored draw.

## Limits

- **The 67-pair draws are not independent tests.** They are in-sample subsets of the pool m23 was selected on, and
  ten of them give a range, not an interval.
- **The order of the decomposition matters.** It takes the floor first, then the score at H21b's floor, then
  common units against units that join or leave. Another order would move a little weight between the floor term
  and the others.
- **The unit-set terms follow from the admission rule.** RightConstruction leaves H27 because 4 of its slice routes
  failed, one under the rule's minimum of 5.
- **The f2d-86 observation is a description of one pool.** It is not tested here as a cause.

## Commands

```bash
export OMP_NUM_THREADS=3 MKL_NUM_THREADS=3 OPENBLAS_NUM_THREADS=3 VECLIB_MAXIMUM_THREADS=3 PYTHONPATH=src
/opt/miniconda3/bin/python results/h21/h27-unit-decomp/run.py --work $TMPDIR/h27ud   # 5 min 50 s cold
/opt/miniconda3/bin/python -m pytest -q tests/test_h27_unit_decomp.py
/opt/miniconda3/bin/python scripts/check_sealed_imports.py
```
