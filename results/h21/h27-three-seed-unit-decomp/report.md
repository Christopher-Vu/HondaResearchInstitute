# D37: per-unit decomposition of m23's floor-ratio change from H21b to the three-seed H27 pool (report)

**Post hoc, descriptive.** Protocol: `protocol.md` (be8b607b), committed before `run.py` existed and before any number
below was computed. Code: `run.py`; outputs: `results.json` (every number), `run.log`. Every number is **measured** by
that run unless marked "recorded". Stored axes only: nothing was refit, no method was chosen or tuned, `VARIANTS.md` is
unchanged, and H27's locked `no_conclusion` stays. Dev data only; nothing read `gaps/sealed/` or any UniAD file.

Pools: H21b (dev seeds 24 to 26, 593 routes, 174 failing, 6 units, floor 0.0901), two-seed H27 (fresh seeds 27 and 28,
393 routes, 126 failing, 7 units, floor 0.0985) and three-seed H27 (seeds 27 to 29, 589 routes, 188 failing, 100 pairs,
5 units, floor 0.0844). A "unit" is a Fail2Drive scenario type that the scoring rule admits; a row's score is the mean
over units of its best-matching axis, and its ratio is that score over the random-group floor.

## Answer

**PedestriansOnRoad is still the largest term of m23's change, but its interval includes 0, and without it m23's rise
over H21b becomes a fall.**

- **R1, rank keep: "top keeps" for m23, m40 and j09.** m23's two largest two-seed terms keep their rank on three seeds
  (PedestriansOnRoad 1st, RightConstruction 2nd); the third, ConstructionPedestrian, has no three-seed term because it
  is not a primary unit there. PedestriansOnRoad keeps rank 1 with its sign flipped: −0.586 on two seeds, +0.749 on
  three. This reading was already fixed by D27's recorded terms (protocol, disclosure).
- **R2, leave one unit out: m23's sign rests on PedestriansOnRoad.** m23's three-seed ratio is 2.778 against H21b's
  2.107 (+0.671). With PedestriansOnRoad left out of both pools it is 1.502 against 1.777 (−0.275). Leaving out any
  other unit keeps the rise (+0.82 to +1.09). The same unit flips the sign for j09 (−0.019) and B3-behaviour (−0.017),
  and for m40 PedestriansOnRoad and BadParking both do (−0.033, −0.129). No left-out ratio falls to 1 or below.
- **R3, intervals: no top-3 term of m23 is separated from 0.** PedestriansOnRoad +0.749 [−0.036, +1.554]
  (*includes*), RightConstruction −0.251 [−0.641, +0.035] (*includes*), Animals leaving +0.227 [−0.010, +0.404]
  (*edge*). The total, +0.671 [−0.212, +1.385] (recorded in D27 and reproduced), includes 0, so by the protocol no share
  interval is read; they run from about −3 to +6.
- **Findings line: added**, because both protocol conditions hold (the PedestriansOnRoad term interval is not *above*
  0, and m23's sign rests on that unit).

So "PedestriansOnRoad carries 112% of the three-seed rise" is a statement about point terms. Under pair resampling the
unit's term has m23's sign in 96.6% of draws and is the largest unit term in 79.3%, but its 95% interval reaches
−0.036.

## Gates: all passed (measured)

- **G1, two-seed per-unit numbers.** `h27-unit-decomp`'s own gate passes on H21b and two seeds, and both pools'
  per-unit descriptions and the H21b-to-two-seed decomposition of its four rows equal `h27-unit-decomp/decomp.json`
  in every number (1e-9).
- **G2, D27's three-seed numbers.** The three-seed per-unit scores, units and floor equal `results/h27/read3.json`;
  the three-seed description and the H21b-to-three-seed decomposition of the four rows equal D27's `results.json`
  (Part C) in every number; m23's three-seed ratio equals D27's 2.7779.
- **G3, j09.** Its row score equals `rescore-final/h21b-check/score-seed0.json` (H21b), `results/h27/read.json` (two
  seeds) and `read3.json` (three seeds), and its three-seed per-unit scores equal `read3.json`'s.
- **G4, bootstrap.** The pair bootstrap reproduces D27's three-seed and H21b ratio summaries; the two pools share the
  same 100 pair keys, so draws are paired. For the four D27 rows, the per-draw ratio rebuilt from per-unit scores
  equals the bootstrap's in every draw, and the per-draw sum of terms reproduces D27's paired difference summary
  (m23 +0.671, median +0.537 [−0.212, +1.385]). Draw 0 equals the point decomposition for all five rows.
- **G5.** With no unit left out, the recomputed floor equals each pool's joint floor.

## Per-unit scores on the three pools

Rank-averaged best match; `*` marks a unit that is not primary on that pool (shown, not counted in the row score).
In brackets: the best axis's rank among the row's first 10 distinct axes, its size, and the unit's failing routes it
holds.

**m23** (ratio 2.107 → 1.271 → 2.778)

| Unit | H21b | Two seeds | Three seeds |
|---|---|---|---|
| PedestriansOnRoad | 0.325 (#9, 4, 4 of 9) | 0.061 (#1, 98, 6 of 6) | 0.663 (#3, 9, 9 of 11) |
| RightConstruction | 0.248 (#4, 8, 4 of 8) | 0.159* | 0.134 (#9, 16, 5 of 6) |
| CustomObstacles | 0.189 | 0.177 | 0.165 |
| BadParking | 0.174 | 0.174 | 0.090 |
| FullyBlocked | 0.116 | 0.129 | 0.120 |
| Animals | 0.088 | 0.082 | 0.070* |
| ConstructionPedestrian | 0.062* | 0.182 | 0.164* |
| ConstructionPermutations | 0.077* | 0.071 | 0.060* |

**B3-behaviour** (ratio 1.475 → 1.186 → 1.771)

| Unit | H21b | Two seeds | Three seeds |
|---|---|---|---|
| PedestriansOnRoad | 0.066 (#10, 78, 8 of 9) | 0.088 (#10, 17, 6 of 6) | 0.211 (#6, 27, 10 of 11) |
| RightConstruction | 0.216 | 0.145* | 0.136 |
| CustomObstacles | 0.178 | 0.163 | 0.167 |
| BadParking | 0.177 | 0.168 | 0.148 |
| FullyBlocked | 0.077 | 0.116 | 0.086 |
| Animals | 0.084 | 0.092 | 0.146* |
| ConstructionPedestrian | 0.161* | 0.118 | 0.108* |
| ConstructionPermutations | 0.051* | 0.073 | 0.057* |

**Secondary rows**, same units in the same order (PedestriansOnRoad, RightConstruction, CustomObstacles, BadParking,
FullyBlocked, Animals):

| Row | H21b | Two seeds | Three seeds |
|---|---|---|---|
| m40 (1.864 → 1.375 → 1.995) | 0.138, 0.302, 0.169, 0.197, 0.121, 0.081 | 0.237, 0.249*, 0.154, 0.175, 0.103, 0.067 | 0.209, 0.100, 0.160, 0.281, 0.091, 0.060* |
| j09 (1.477 → 1.615 → 1.726) | 0.123, 0.087, 0.186, 0.147, 0.110, 0.147 | 0.224, 0.129*, 0.216, 0.114, 0.125, 0.164 | 0.234, 0.108, 0.163, 0.119, 0.104, 0.199* |

- **B3-behaviour, an unfitted baseline, also gains most on PedestriansOnRoad** (0.066 → 0.211), through a larger
  27-route axis, not a small one.
- **j09 never fell.** Its ratio rose from H21b on both H27 pools (+0.138 on two seeds, +0.249 on three), and
  PedestriansOnRoad is its largest term both times (+0.225, +0.248).

## R1: do the two-seed top contributors keep their rank?

Ranks by |term| among unit terms (the floor is not a unit). "Absent" means the unit is primary on neither H21b nor
three seeds, so it has no three-seed term.

| Row | Two-seed top 3 (term) | Three-seed rank (term) | Reading |
|---|---|---|---|
| m23 | PedestriansOnRoad −0.586; RightConstruction −0.128; ConstructionPedestrian +0.091 | 1 (+0.749); 2 (−0.251); absent | top keeps |
| m40 | RightConstruction −0.298; PedestriansOnRoad +0.219; ConstructionPermutations −0.135 | 1 (−0.449); 4 (+0.158); absent | top keeps |
| j09 | PedestriansOnRoad +0.225; RightConstruction +0.103; ConstructionPermutations −0.078 | 1 (+0.248); 4 (+0.047); absent | top keeps |
| B3-behaviour (not read) | RightConstruction −0.184; FullyBlocked +0.087; ConstructionPermutations −0.084 | 2 (−0.177); 6 (+0.021); absent | changes |

Every row loses its third contributor because the two construction units are admitted only on the two-seed pool. For
m23 the top unit keeps rank 1 but changes sign.

## R2: leave one unit out

Ratios with one three-seed unit removed from both pools; the floor is recomputed on the remaining units (its best size
stays 18 on three seeds and 17 on H21b). The full-pool line is the ordinary ratio.

| Unit left out | m23: three seeds, H21b, difference | m40 | j09 | B3-behaviour (not read) |
|---|---|---|---|---|
| none (full) | 2.778, 2.107, **+0.671** | 1.995, 1.864, +0.131 | 1.726, 1.477, +0.249 | 1.771, 1.475, +0.296 |
| PedestriansOnRoad | 1.502, 1.777, **−0.275** | 1.866, 1.898, −0.033 | 1.456, 1.476, −0.019 | 1.580, 1.597, −0.017 |
| BadParking | 3.230, 2.144, +1.086 | 1.673, 1.802, −0.129 | 1.819, 1.449, +0.370 | 1.790, 1.378, +0.412 |
| CustomObstacles | 3.182, 2.209, +0.973 | 2.153, 1.950, +0.203 | 1.786, 1.423, +0.363 | 1.835, 1.439, +0.396 |
| FullyBlocked | 3.084, 2.265, +0.819 | 2.200, 1.962, +0.238 | 1.829, 1.525, +0.304 | 1.939, 1.596, +0.343 |
| RightConstruction | 2.916, 1.929, +0.987 | 2.084, 1.526, +0.558 | 1.743, 1.541, +0.203 | 1.718, 1.258, +0.459 |
| Reading | sign rests on PedestriansOnRoad | sign rests on BadParking, PedestriansOnRoad | sign rests on PedestriansOnRoad | sign rests on PedestriansOnRoad |

- **m23's rise from H21b is a PedestriansOnRoad rise.** Without that unit, m23 is lower on three seeds than on H21b.
  For m40, j09 and B3-behaviour the difference without it is within 0.04 of 0. B3-infraction, the one row that fell
  (−0.269), falls with every unit left out (stored, not read).
- **m23's three-seed ratio without PedestriansOnRoad, 1.502, is above 1** but below every other left-out value of
  m23.

## R3: pair-bootstrap intervals on the top-3 terms (H21b to three seeds)

2,000 paired pair-resampling draws (seed 0), axes and unit sets fixed, floors recomputed in every draw. Term: point,
median, 95% interval, label against 0 (edge band 0.02). "Same sign": share of draws in which the term has the point's
sign. "Largest": share of draws in which it is the largest unit term by size. Shares are not read for any row,
because every row's total interval includes 0 (protocol rule).

| Row: total | Top-3 term | Term | Label | Same sign | Largest | Share, point (95%, not read) |
|---|---|---|---|---:|---:|---|
| m23: +0.671 [−0.212, +1.385] | PedestriansOnRoad | +0.749, med +0.585 [−0.036, +1.554] | includes | 0.966 | 0.793 | 1.12 [−3.19, +6.42] |
| | RightConstruction | −0.251, med −0.148 [−0.641, +0.035] | includes | 0.892 | 0.065 | −0.37 [−4.02, +3.05] |
| | Animals (leaves) | +0.227, med +0.201 [−0.010, +0.404] | edge | 0.967 | 0.063 | 0.34 [−2.86, +3.58] |
| m40: +0.131 [−0.702, +1.031] | RightConstruction | −0.449, med −0.315 [−0.939, +0.000] | edge | 0.943 | 0.511 | −3.42 [−11.6, +12.5] |
| | Animals (leaves) | +0.193, med +0.136 [−0.146, +0.356] | includes | 0.869 | 0.038 | 1.47 [−5.23, +6.06] |
| | BadParking | +0.188, med +0.087 [−0.310, +0.620] | includes | 0.678 | 0.172 | 1.43 [−4.70, +5.30] |
| j09: +0.249 [−0.192, +0.465] | PedestriansOnRoad | +0.248, med +0.195 [+0.000, +0.438] | edge | 0.972 | 0.670 | 1.00 [−10.1, +11.9] |
| | BadParking | −0.062, med −0.045 [−0.209, +0.115] | includes | 0.753 | 0.048 | −0.25 [−5.02, +6.03] |
| | CustomObstacles | −0.052, med −0.045 [−0.148, +0.042] | includes | 0.849 | 0.022 | −0.21 [−4.47, +3.92] |
| B3-behaviour (not read): +0.296 [−0.167, +1.508] | PedestriansOnRoad | +0.323, med +0.265 [+0.064, +0.547] | above | 0.995 | 0.661 | 1.09 [−7.16, +7.13] |

- **Only B3-behaviour's PedestriansOnRoad term is separated from 0**, and B3-behaviour is the comparator, not a read
  row. m23's PedestriansOnRoad term misses by 0.036 at the lower end; m40's (+0.158 [+0.013, +0.566], not a top-3
  term) and j09's sit on the edge band.
- **The term medians sit below the points**, as every fixed-axes interval on these pools has (D27, D34): m23's
  PedestriansOnRoad median is +0.585 against a point of +0.749.
- **The floor term**, not a unit, is +0.178 [−0.161, +0.437] for m23.

## Deviations from the protocol

None. B3-infraction's readings are computed and stored in `results.json` but not shown, as the protocol says.

## Limits

- **Post hoc.** D27's point decomposition and every row total were known first, so R1 for m23, m40 and B3-behaviour
  and every point term were fixed before this run. New here are j09's table and terms, the left-out ratios and the
  intervals.
- **Axes and unit sets are fixed in every draw,** so fit noise and admission noise are left out. On two seeds,
  refitting inside each draw moved m23's median ratio by +0.40 (D1, recorded).
- **Leaving a unit out is not a valid score.** It changes the unit set that the admission rule picks; it shows how much
  the row depends on one unit.
- **The decomposition order is fixed** (floor first, then units), as in `h27-unit-decomp`. Another order moves weight
  between the floor term and the unit terms.
- **H21b is the pool m23 was selected on.** Seeds 28 and 29 drove on A5000 GPUs and seed 27 on A40s.
- **Descriptive intervals.** No multiplicity correction is applied, and no claim rides on them.

## Commands

```bash
export OMP_NUM_THREADS=3 MKL_NUM_THREADS=3 OPENBLAS_NUM_THREADS=3 VECLIB_MAXIMUM_THREADS=3 PYTHONPATH=src
/opt/miniconda3/bin/python -m pytest -q tests/test_h27_three_seed_unit_decomp.py
/opt/miniconda3/bin/python results/h21/h27-three-seed-unit-decomp/run.py > results/h21/h27-three-seed-unit-decomp/run.log 2>&1   # 4 min 12 s
/opt/miniconda3/bin/python scripts/check_sealed_imports.py
```

## Consistency note, 2026-12-20 (consistency round 5)

Code audit r32 (`results/h21/code-audit-20261220-r32.md`, Still open) listed this check's PedestriansOnRoad axis
among H27 analyses that rest on the seed-0 randomized PCA. D38 (`results/h21/pca-solver-sensitivity/`) has since
rebuilt m23 on H21b and on the three-seed pool under exact PCA and PCA seeds 1 to 4: on both pools all six arms give
the same 10 axes (`axes/<pool>/<arm>/m23.json`), so every m23 number above is the same under any of those arms. m40's
axes change with the PCA seed on both pools (D38, `cross_check.kept`), so its rows here describe the stored seed-0
axes. No number or label in this report changes.
