# D31: resampling unit on the three-seed H27 pool (report)

**Post hoc, exploratory, descriptive.** This follows `protocol.md` in this folder, committed (9b69fe7b) before any
code or number existed. Code: `run.py` and `tests/test_h27_three_seed_resample_key.py` (c559cd10, then 2a8b0e9c for
the one deviation below). Outputs: `results.json` (every cell under every key, gates, readings) and `run.log`. These
are rescores of stored axes: nothing was refit, tuned or chosen, `VARIANTS.md` does not change, H27's locked reading
stays `no_conclusion` and m23 stays frozen. Dev data only; nothing read `gaps/sealed/` or any UniAD file. Every number
is **measured** by `run.py` unless it is marked "recorded" (copied from an earlier file, which a gate reproduced).

## Answer

- **Locked reading: "key-sensitive" (a clear verdict under the rule).** Over the 50 cells of families B and C, the
  route key changes 15 verdicts (13 not marginal) and one direction; the scenario key changes 11 verdicts (8 not
  marginal) and two directions. Every change is in the pairwise score contrasts (family B). No point moves, because
  draw 0 is the full pool under every key.
- **None of D27's separations survives the scenario key.** D27 separated 5 row pairs under the rank-averaged metric
  and 5 under top-10 (pair key, recorded and reproduced). Resampling the 25 scenario classes keeps 0 of 5 under each
  metric: all 10 now include 0. Two of the 10 losses are marginal (rank-averaged j09 − query-mean and
  img-mean-allseq − B3-infraction); the other 8 are not. The scenario key adds one separation the pair key does not
  give, query-mean above B3-behaviour (rank-averaged, +0.059 [+0.002, +0.148]), and that one is marginal.
- **The route key keeps all 10 and adds 15.** Among the 15 are m23 above B3-behaviour and above B3-infraction under
  both metrics. Seed copies of a pair fail together, so route-key intervals are too narrow, and these are not evidence
  for any separation (protocol, Limits).
- **The floor-ratio verdicts hold under all three keys (family C: robust).** m23, m40, B3-infraction and B3-behaviour
  each sit above the random floor under route, pair and scenario resampling. Each of their three-seed minus H21b
  differences includes 0 under all three keys. For m23 that difference is +0.67: route [−0.19, +1.20], pair
  [−0.21, +1.38] (D27, recorded and reproduced), scenario [−0.67, +1.44].
- **So:** on three seeds the claims "m23 is above the floor" and "m23 is not outside H21b's noise" do not depend on
  the resampling unit. Every ordering of rows that D27 found depends on it, and holds under the pair key (the prereg
  A1 unit) only.

## Reproduction gates: passed (measured)

`run.py` asserted all of these to 1e-9 before writing anything (counts of checks in `results.json`):

- **D27, pair key (74 checks).** The floor and the four rows' ratio summaries (point, median, interval) on three
  seeds and on H21b, and the four three-seed minus H21b summaries, equal D27 Part A. The seven rows' scores under both
  metrics, the six `minus_B3_behaviour` contrasts, all 21 pairs (delta, interval, `separated`) under both metrics and
  the five units equal D27 Part B.
- **resample-key, H21b, every key (27 checks).** Cluster counts, the floor, five ratio summaries and statements D1
  and D2 equal `resample-key.json` under route, pair and scenario. This checks the route and scenario key
  construction end to end on a pool whose answer is recorded.
- **Points are key-free (6 checks).** Every score under both metrics and the floor at draw 0 agree across keys on
  both pools.
- **Structure (9 checks).** 589 / 100 / 25 clusters on three seeds; pair weights equal `build_pool(…, 2000, 0)` on
  both pools; the two pools' pair-to-scenario maps are equal; both pools have the same sorted clusters under the pair
  and scenario keys (joint draws), and different ones under the route key (independent draws).

## Keys (measured)

| | route | pair | scenario |
|---|---:|---:|---:|
| Clusters, three seeds / H21b | 589 / 593 | 100 / 100 | 25 / 25 |
| Routes per cluster, three seeds (min, median, max) | 1, 1, 1 | 2, 6, 6 | 6, 28, 60 |
| Floor point, three seeds | 0.084 | 0.084 | 0.084 |
| Floor median [interval], three seeds | 0.108 [0.094, 0.122] | 0.101 [0.080, 0.123] | 0.076 [0.040, 0.107] |
| Largest share of draws with a unit absent, three seeds | 0.001 | 0.054 | 0.385 |
| Draws with every unit absent, three seeds | 0 | 0 | 1 |
| m23 ratio, median minus point, three seeds / H21b | −0.57 / −0.42 | −0.39 / −0.29 | −0.18 / −0.20 |

Under the scenario key, RightConstruction is absent from 38.5% of draws, FullyBlocked from 37.4%, PedestriansOnRoad
from 36.1%, CustomObstacles from 12.9% and BadParking from 11.8%. An absent unit scores 0 for every row, which pulls
every contrast toward 0. That is why the scenario-key medians of the contrasts sit closer to 0 than the pair-key ones
(m23 − j09 rank-averaged: median +0.060 against +0.088). PedestriansOnRoad carries most of m23's three-seed score
(D27 Part C, recorded). It is absent in a third of the draws, so the scenario key weakens m23's contrasts most. That
link is a reading of the table, not a separate measurement.

## Family A: rows minus B3-behaviour (measured)

Bootstrap median, then the 95% percentile interval over 2,000 draws, then the class against 0. **Bold** marks a
class that differs from the pair key's; "dir" marks a median on the other side of 0 from the point.

| Row − B3-behaviour | Metric | Point | Route | Pair (D27) | Scenario |
|---|---|---:|---|---|---|
| m23 | rank-avg | +0.085 | +0.084 [+0.026, +0.139] **above** | +0.082 [−0.041, +0.157] includes | +0.060 [−0.018, +0.109] includes |
| m40 | rank-avg | +0.019 | +0.020 [−0.035, +0.090] includes | +0.021 [−0.090, +0.123] includes | +0.014 [−0.034, +0.051] includes |
| j09 | rank-avg | −0.004 | −0.004 [−0.051, +0.032] includes | −0.005 [−0.128, +0.044] includes | +0.001 [−0.031, +0.039] includes, dir |
| query-mean | rank-avg | +0.083 | +0.083 [+0.033, +0.131] **above** | +0.080 [−0.022, +0.148] includes | +0.059 [+0.002, +0.148] **above** (marginal) |
| img-mean-allseq | rank-avg | −0.045 | −0.043 [−0.089, −0.011] **below** | −0.042 [−0.156, +0.010] includes | −0.029 [−0.086, +0.024] includes |
| B3-infraction | rank-avg | +0.028 | +0.028 [−0.001, +0.056] includes | +0.029 [−0.034, +0.077] includes | +0.030 [−0.019, +0.086] includes |
| m23 | top-10 | +0.109 | +0.109 [+0.029, +0.194] **above** | +0.109 [−0.062, +0.226] includes | +0.062 [−0.028, +0.165] includes |
| m40 | top-10 | +0.055 | +0.063 [−0.015, +0.163] includes | +0.069 [−0.077, +0.214] includes | +0.043 [−0.049, +0.140] includes |
| j09 | top-10 | +0.001 | −0.001 [−0.070, +0.060] includes, dir | −0.002 [−0.165, +0.079] includes | +0.000 [−0.059, +0.083] includes |
| query-mean | top-10 | +0.134 | +0.134 [+0.056, +0.214] **above** | +0.133 [−0.012, +0.246] includes | +0.088 [−0.003, +0.208] includes |
| img-mean-allseq | top-10 | −0.072 | −0.066 [−0.130, −0.014] **below** | −0.057 [−0.220, +0.024] includes | −0.044 [−0.135, +0.041] includes |
| B3-infraction | top-10 | +0.014 | +0.014 [−0.012, +0.040] includes | +0.017 [−0.032, +0.067] includes | +0.019 [−0.038, +0.080] includes |

Reading: key-sensitive under each alternative key. No row clears B3-behaviour under the pair key (D27 B3). Under the
scenario key, only query-mean does, and only marginally (rank-averaged). Under the route key, m23 and query-mean
clear it and img-mean-allseq falls below it, under each metric.

## Family B: D27's separated pairs (measured)

Status under each alternative key of the 10 pair-key separations ("lost" = now includes 0). Pair-key cells are D27's.

| A − B | Metric | Pair (D27) | Route | Scenario |
|---|---|---|---|---|
| m23 − j09 | rank-avg | +0.088 [+0.022, +0.151] | kept [+0.051, +0.132] | lost [−0.020, +0.103] |
| m23 − img-mean-allseq | rank-avg | +0.128 [+0.037, +0.188] | kept [+0.075, +0.172] | lost [−0.025, +0.161] |
| j09 − query-mean | rank-avg | −0.086 [−0.138, −0.033] | kept [−0.122, −0.054] | lost, marginal [−0.131, +0.002] |
| query-mean − img-mean-allseq | rank-avg | +0.122 [+0.052, +0.202] | kept [+0.081, +0.172] | lost [−0.010, +0.205] |
| img-mean-allseq − B3-infraction | rank-avg | −0.072 [−0.133, −0.026] | kept [−0.106, −0.043] | lost, marginal [−0.137, +0.001] |
| m23 − j09 | top-10 | +0.109 [+0.016, +0.217] | kept [+0.047, +0.179] | lost [−0.024, +0.144] |
| m23 − img-mean-allseq | top-10 | +0.168 [+0.043, +0.282] | kept [+0.098, +0.250] | lost [−0.040, +0.241] |
| m40 − img-mean-allseq | top-10 | +0.127 [+0.011, +0.278] | kept [+0.054, +0.224] | lost [−0.018, +0.202] |
| j09 − query-mean | top-10 | −0.136 [−0.231, −0.049] | kept [−0.196, −0.077] | lost [−0.185, +0.006] |
| query-mean − img-mean-allseq | top-10 | +0.193 [+0.071, +0.308] | kept [+0.123, +0.276] | lost [−0.023, +0.286] |

The middle number of each pair-key cell is the bootstrap median; D27's report prints the point instead (for example
m23 − j09 rank-averaged +0.089). The orientation follows `itertools.combinations` order, so D27's "B3-infraction −
img-mean-allseq" appears here as img-mean-allseq − B3-infraction.

| Count | Route, rank-avg | Route, top-10 | Scenario, rank-avg | Scenario, top-10 |
|---|---:|---:|---:|---:|
| kept | 5 | 5 | 0 | 0 |
| lost | 0 | 0 | 5 (2 marginal) | 5 (0 marginal) |
| flipped | 0 | 0 | 0 | 0 |
| new | 8 | 7 | 1 (marginal) | 0 |

**New under the route key** (not separated under the pair key): rank-averaged m23 − B3-behaviour, m23 − B3-infraction,
m40 − img-mean-allseq, j09 − img-mean-allseq, j09 − B3-infraction (marginal), query-mean − B3-behaviour,
query-mean − B3-infraction, img-mean-allseq − B3-behaviour; top-10 m23 − B3-behaviour, m23 − B3-infraction,
j09 − img-mean-allseq, query-mean − B3-behaviour, query-mean − B3-infraction, img-mean-allseq − B3-behaviour,
img-mean-allseq − B3-infraction (marginal). **Direction changes:** j09 − B3-behaviour top-10 under the route key;
m23 − query-mean and j09 − B3-behaviour rank-averaged under the scenario key. All three have points within 0.004 of 0.
All 42 cells under all three keys are in `results.json` (`families.B`).

## Family C: floor ratios (measured)

| Cell | Point | Route | Pair (D27) | Scenario |
|---|---:|---|---|---|
| C1 m23 ratio | 2.778 | 2.209 [1.736, 2.636] above | 2.390 [1.513, 3.130] above | 2.596 [1.122, 3.508] above |
| C2 m40 ratio | 1.995 | 1.603 [1.160, 2.267] above | 1.734 [1.085, 2.936] above | 1.908 [1.333, 2.655] above |
| C3 B3-infraction ratio | 2.107 | 1.688 [1.357, 2.032] above | 1.856 [1.369, 2.514] above | 2.108 [1.174, 3.373] above |
| C4 B3-behaviour ratio | 1.771 | 1.412 [1.066, 1.845] above | 1.551 [1.004, 2.751] above | 1.748 [1.083, 2.481] above |
| C5 m23, three seeds − H21b | +0.671 | +0.528 [−0.186, +1.197] includes | +0.537 [−0.212, +1.385] includes | +0.645 [−0.675, +1.441] includes |
| C6 m40, three seeds − H21b | +0.131 | +0.067 [−0.643, +0.858] includes | +0.128 [−0.702, +1.031] includes | +0.219 [−0.305, +0.903] includes |
| C7 B3-infraction, three seeds − H21b | −0.269 | −0.199 [−0.624, +0.277] includes | −0.153 [−0.605, +0.378] includes | −0.207 [−1.227, +0.466] includes |
| C8 B3-behaviour, three seeds − H21b | +0.296 | +0.221 [−0.241, +0.769] includes | +0.268 [−0.167, +1.508] includes | +0.288 [−0.289, +0.826] includes |

Reading: robust to the resampling unit (no verdict or direction change under either key). The scenario-key cells
are over 1,999 defined draws (see Deviations). Placing the undefined draw at either extreme gives the same class in
all eight cells. B3-behaviour's pair-key lower end, 1.004, is D27's "edge" cell. It stays above 1 under both other
keys, but it is not marginal by this rule, because the rule only marks verdict changes. The ratio medians fall below
their points under every key (m23: −0.57 route, −0.39 pair, −0.18 scenario). That is the known low bias of these
percentile intervals, so the "above floor" classes are conservative.

## Two seeds beside three seeds (descriptive, no rule)

`resample-key`'s two-seed H27 classes (recorded) next to the three-seed class under each key (route / pair /
scenario):

| Question | Two seeds | Three seeds |
|---|---|---|
| m23 − B3-behaviour, rank-avg | includes / includes / includes (point +0.008) | above / includes / includes (point +0.085) |
| m23 − B3-infraction, rank-avg | below / below / includes (point −0.061) | above / includes / includes (point +0.057) |
| m23 floor ratio | includes ×3 (1.27) | above ×3 (2.78) |
| m40 floor ratio | includes ×3 (1.38) | above ×3 (2.00) |
| B3-behaviour floor ratio | includes ×3 (1.19) | above ×3 (1.77) |
| B3-infraction floor ratio | above ×3 (1.89) | above ×3 (2.11) |
| m23 across pools | H21b − two seeds 0.837: above / includes / includes | three seeds − H21b +0.671: includes ×3 |

The cross-pool rows differ in sign convention and in matching: the two-seed study took H21b minus two-seed H27 over
pairs present in both; this one takes three-seed H27 minus H21b at equal size. The two-seed "B3-infraction above m23"
separation, which `resample-key` already found to need the pair key, has its point reversed on three seeds.

## Deviations from the protocol

- **One scenario-key draw has no unit in it, so its ratios are 0/0.** In draw 1,128 of the three-seed pool under the
  scenario key, none of the five units has a failing route. Every row and the floor score 0, so every floor ratio and
  every three-seed minus H21b ratio difference is undefined. The protocol did not foresee this. Its rule "a unit
  absent from a draw scores 0" covers the score contrasts (families A and B), which therefore keep that draw as a 0.
  It does not define a ratio of 0 to 0. The first run (code c559cd10) kept the NaN. The ratio summaries came out as
  NaN, the rule classed them "includes", and family C under the scenario key printed "key-sensitive". The overall
  reading was already "key-sensitive" on family B alone. The fix (2a8b0e9c) drops undefined ratio draws from the
  ratio summaries, records their count (`undefined_draws`, 1 here, 0 everywhere else), and records the class each
  cell would have with the draw placed at −∞ and at +∞ (`class_if_undefined_at_ends`). That class equals the reported
  class in all eight scenario-key C cells, so the choice changes no verdict. The rerun is the one reported. The fix
  touches only the ratio summaries. Both runs passed the same gates and printed the same family A and B readings and
  the same survival counts; the first run's `results.json` was overwritten, so no other number was compared.
- **The first test file had no check for this case.** A test was added (undefined draw dropped, the bounds recorded,
  and draw 0 can never be undefined).

## Limits

- **Post hoc.** D27's pair-key intervals and `resample-key`'s two-seed key-sensitivity were known before this
  protocol was written.
- **The route key ignores known dependence** (`seed-repeat-inflation`): its 15 new separations are expected, not
  evidence.
- **25 scenario clusters of 1 to 10 pairs is few.** Units sit in few scenarios, so a unit is absent in up to 38.5% of
  draws. The scenario key's losses mix "rows match differently" with "the unit is missing and every row scores 0". A
  percentile cluster bootstrap with few, unequal clusters also tends to under-cover. So this study cannot tell how
  much of the loss is real uncertainty about scenarios and how much is this design.
- **Axes and units are held fixed,** so fit noise is left out, as in D27.
- **H21b is in-sample for m23 and m40.** No multiplicity correction; 50 cells under two keys.
- **One pool.** The three-seed pool is the only fresh H27 data; no other pool checks these readings.

## Commands

```bash
cd ~/autoresearch-local/wt/20261219-193836-17155
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 PYTHONPATH=src
/opt/miniconda3/bin/python -m pytest -q tests/test_h27_three_seed_resample_key.py      # 9 passed
/opt/miniconda3/bin/python results/h21/h27-three-seed-resample-key/run.py \
  > results/h21/h27-three-seed-resample-key/run.log                                   # 510 s, gates passed
/opt/miniconda3/bin/python scripts/check_sealed_imports.py
```

## Consistency note, 2026-12-20 (consistency round 5)

The Answer read "scenario [−0.68, +1.44]"; the stored lower end is −0.6748 (`results.json`, `families.C`), so it
is −0.67 at two decimals. The table keeps −0.675. No other number changes.
