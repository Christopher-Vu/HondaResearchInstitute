# Chance floor for the rank-averaged best match

**Post hoc, not pre-registered.** Laptop worker 20261129-140859-13602, 2026-11-29. Script: `chance.py` (this folder).
Output: `chance.json`. Tests: `tests/test_chance_floor.py` (2 passed; 3 after the per-unit addition). The metric is imported from
`../rescore-final/score_views.py` (`run_unit_scores`, `first_distinct`, `membership`, `read_axes`, `load_model`,
`units_rule`, `unit_sets`); nothing in it is re-implemented, and that file was not edited.

## Answer

On UniAD primary units, **B3-behaviour (0.029) is not above the best-size random floor (0.0309).** It sits at chance:
10 disjoint random groups of 12 to 64 failing routes score at or above 0.029 in 48% to 57% of draws. **The caption
row (0.077) is above the floor** by +0.046. At every group size, at most 0.55% of random draws reach 0.077.
`query-mean` (0.078) and `img-mean` (0.069) clear the floor too; B3-infraction (0.044) clears the mean but not the
upper tail (up to 12% of draws reach it). m23 (0.020), m40 (0.027) and B7-pool (0.013) are at or below chance.

Per unit (added later, also post hoc): **caption's lead comes from PedestriansOnRoad.** Its conservative max share
there is 0.0045, which clears the Bonferroni bar of 0.05 / 8 = 0.00625. Caption is at chance on RightConstruction.
`query-mean` and `img-mean` score through RightConstruction, and neither clears the bar under null 2. Wall has no
floor. The mixed-size null 3 changes none of this; see "Per-unit floors" in section C.

## Nulls

- **Null 1, label permutation.** Keep a real row's first 10 distinct axes exactly. Apply one random bijection to
  route identities: failing among failing, passing among passing. 2,000 permutations, seed 0.
  p = (1 + #null >= observed) / 2,001, so the smallest possible p is 0.0005.
- **Null 2, method-free floor.** 10 disjoint random axes of s failing routes each, 2,000 draws per s, seed 0.
  s in {1, 2, 3, 5, 8, 12, 16, 24, 32, 48, 64, 96, 128} plus floor(failing / 10). A size with 10s above the failing
  pool cannot be drawn, so it is skipped. **The max over s ("best-size random") is a generous floor**, because it
  picks the size after seeing the scores.
- **Null 3, mixed sizes** (UniAD only, added later). 10 disjoint random axes of failing routes. Each size is drawn
  on its own, log-uniform on [4, 120] and rounded, and the draw is redrawn if the sizes sum above the pool. 2,000
  draws, seed 0. See "Per-unit floors" in section C.

## A. SimLingo test pool

1,185 scored routes, 357 failing. Primary units (7, from `units_rule` plus named gaps, minus Wall; equal to the
rescore's list): BadParking, CustomObstacles, FullyBlocked, PedestrianCrowd, PedestrianOtherBlocker,
PedestriansOnRoad, RightConstruction.

| Null 1 | Observed | Null mean | Null 2.5–97.5% | p |
|---|---:|---:|---|---:|
| B3-infraction | 0.1474 | 0.0658 | 0.0579–0.0753 | 0.0005 |

| s | 1 | 2 | 3 | 5 | 8 | 12 | 16 | 24 | 32 | 35 |
|---|---|---|---|---|---|---|---|---|---|---|
| Null 2 mean | 0.0135 | 0.0222 | 0.0283 | 0.0366 | 0.0441 | 0.0501 | 0.0539 | 0.0588 | 0.0617 | **0.0625** |

Skipped sizes: 48, 64, 96, 128. Best-size floor: 0.0625 (s = 35). The B2 oracle ceiling is 0.312.

| Row | Score | (score − 0.0625) / (0.312 − 0.0625) |
|---|---:|---:|
| caption | 0.169 | 0.427 |
| `query-mean` | 0.157 | 0.379 |
| m40 | 0.154 | 0.367 |
| m23 | 0.150 | 0.351 |
| B3-infraction (rescored 0.1474) | 0.147 | 0.340 |
| B3-behaviour | 0.131 | 0.275 |
| `img-mean` | 0.121 | 0.235 |
| B7-pool | 0.076 | 0.054 |

## B. Three-seed H21b dev pool

593 scored routes, 174 failing. Nothing is resampled, so `pair` is never read. Two unit sets:

- **Reports' units** (used here as primary, per the task): CustomObstacles, PedestriansOnRoad, Wall. These are the
  `gaps` of every `results/h21/h21b/report-*.json` and the SUMMARY.md score table. They include Wall, so they are
  not "primary" in the rescore's sense. The reports printed the top-10 term; this file uses the rank average, which
  matches the rescore's `h21b-check/score-seed0.json` "named" set to 1e-9 for all five rows.
- **Rescore primary** (rule units without Wall, 6): Animals, BadParking, CustomObstacles, FullyBlocked,
  PedestriansOnRoad, RightConstruction. It matches `h21b-check` "primary" to 1e-9.

| Null 1, reports' units | Observed | Null mean | Null 2.5–97.5% | p |
|---|---:|---:|---|---:|
| m23 | 0.2884 | 0.1117 | 0.0993–0.1384 | 0.0005 |
| B3-infraction | 0.2523 | 0.1113 | 0.0932–0.1348 | 0.0005 |
| m40 | 0.1992 | 0.1089 | 0.0964–0.1331 | 0.0005 |
| j09 | 0.1871 | 0.1141 | 0.0992–0.1334 | 0.0005 |
| B3-behaviour | 0.1157 | 0.1087 | 0.0958–0.1328 | **0.18** |

| Null 1, rescore primary | Observed | Null mean | Null 2.5–97.5% | p |
|---|---:|---:|---|---:|
| B3-infraction | 0.2142 | 0.0961 | 0.0828–0.1124 | 0.0005 |
| m23 | 0.1900 | 0.0952 | 0.0822–0.1147 | 0.0005 |
| m40 | 0.1680 | 0.0925 | 0.0801–0.1106 | 0.0005 |
| j09 | 0.1332 | 0.0967 | 0.0861–0.1092 | 0.0005 |
| B3-behaviour | 0.1330 | 0.0919 | 0.0807–0.1093 | 0.0005 |

| Null 2 mean, s | 1 | 2 | 3 | 5 | 8 | 12 | 16 | 17 |
|---|---|---|---|---|---|---|---|---|
| Reports' units | 0.0241 | 0.0382 | 0.0480 | 0.0616 | 0.0746 | 0.0860 | 0.0939 | **0.0955** |
| Rescore primary | 0.0258 | 0.0409 | 0.0510 | 0.0635 | 0.0745 | 0.0835 | 0.0890 | **0.0901** |

Skipped sizes: 24 and up (10s > 174).

## C. UniAD final read, from table counts only

No UniAD file was read. Synthetic pool: 837 failing ids and two disjoint units of 16 (PedestriansOnRoad) and 11
(RightConstruction), from `docs/research/comparison-table.md` lines 6–7:

> (598 of 600 twin pairs; 10301059 and 10501067 have no valid attempt), 837 failing, all with frames. The rule now
> admits **PedestriansOnRoad (16/30 vs 0/30), RightConstruction (11/30 vs 6/30) and Wall**; FullyBlocked drops out

| Null 2, s | 1 | 2 | 3 | 5 | 8 | 12 | 16 | 24 | 32 | 48 | 64 | 83 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Mean | 0.0067 | 0.0119 | 0.0158 | 0.0216 | 0.0261 | 0.0289 | 0.0303 | 0.0309 | **0.0309** | 0.0300 | 0.0293 | 0.0282 |
| 97.5% | 0.0409 | 0.0505 | 0.0551 | 0.0558 | 0.0599 | 0.0589 | 0.0578 | 0.0539 | 0.0528 | 0.0461 | 0.0436 | 0.0400 |

Skipped sizes: 96, 128. Best-size floor: 0.0309 (s = 32; s = 24 gives the same to 4 decimals).

Row absolutes are recomputed by `chance.py` from the "UniAD, primary" column of lines 12–19 (B3-behaviour score
plus each row's delta; 3-decimal rounding as printed):

| Line | Row | Cell quoted | Absolute | Minus floor | Max share of random draws ≥ it, over s |
|---:|---|---|---:|---:|---:|
| 19 | B3-behaviour | `0.029` | 0.029 | −0.002 | 0.565 (s = 32) |
| 12 | caption | `+0.048 [0.010, 0.114]` | 0.077 | +0.046 | 0.0055 (s = 5) |
| 13 | `query-mean` | `+0.049 [−0.006, 0.138]` | 0.078 | +0.047 | 0.0055 (s = 5) |
| 14 | `img-mean` | `+0.040 [−0.019, 0.160]` | 0.069 | +0.038 | 0.0105 (s = 16) |
| 17 | B3-infraction | `+0.015 [0.002, 0.042]` | 0.044 | +0.013 | 0.12 (s = 16) |
| 16 | m40 | `−0.002 [−0.012, 0.003]` | 0.027 | −0.004 | 0.65 (s = 48) |
| 15 | m23 | `−0.009 [−0.025, −0.002]` | 0.020 | −0.011 | 0.98 (s = 83) |
| 18 | B7-pool | `−0.016 [−0.045, 0.005]` | 0.013 | −0.018 | 1.00 (s ≥ 64) |

The last column is a single-draw tail share, not a p-value for the row: the row is one fixed grouping, while the
random groups have one fixed size per column. Full per-size shares are in `chance.json`
(`uniad.null2.share_at_or_above`).

### Per-unit floors (post hoc, not pre-registered)

Laptop worker 20261129-151537-13525 added this subsection. The joint floor (0.031 over two units) hides which unit a
row finds, so each unit gets its own floor here. Per-unit scores come from the "Reading" bullets of
`docs/research/comparison-table.md`. `chance.py` parses them from the text and checks the column order. Quoted:

> line 30: (+0.001 [−0.082, 0.082]) and \`img-mean\`. Per unit on UniAD: caption 0.11 / 0.03 / 0.15 (Ped / RightConstr / Wall).
>
> lines 36–37: routes among 837 failures; per-unit final scores: \`query-mean\`
> 0.07 / 0.09 / 0.05 (Ped / RightConstr / Wall), \`img-mean\` 0.03 / 0.11 / 0.05, B3-behaviour 0.04 / 0.02 / 0.07.

These match the task's figures. **Wall gets no floor.** The table does not print Wall's failing count, and this
file does not guess it.

The table prints 2 decimals. So each share is given twice: at the score, and at score − 0.005, the lowest value
that rounds to it. The second share is the conservative one, and the verdicts below use it.

Consistency check against the joint absolutes: the mean of the two per-unit values is 0.070 (caption), 0.080
(`query-mean`), 0.070 (`img-mean`) and 0.030 (B3-behaviour). The joint absolutes are 0.077, 0.078, 0.069 and
0.029. Three agree within rounding. **Caption does not.** Per-unit values of 0.11 and 0.03 give a mean of at most
0.075, below 0.077. A likely cause is that caption is a median over 6 grouping runs, and a median of per-unit
scores need not average to the median joint score. That cause is **unverified**, because no UniAD file may be read.

**Null 2 per unit.** The null-2 draws (seed 0, 2,000 per size, the same sizes as above) are scored on one unit at a
time. Row shares are "at score / at score − 0.005".

PedestriansOnRoad (16 failing routes):

| s | Mean | 2.5% | 97.5% | caption 0.11 | `query-mean` 0.07 | `img-mean` 0.03 | B3-behaviour 0.04 |
|---:|---:|---:|---:|---|---|---|---|
| 1 | 0.0062 | 0.0000 | 0.0563 | 0 / 0 | 0 / 0 | 0.112 / 0.128 | 0.069 / 0.093 |
| 2 | 0.0115 | 0.0000 | 0.0588 | 0.0020 / 0.0020 | 0.0025 / 0.0025 | 0.184 / 0.220 | 0.140 / 0.184 |
| 3 | 0.0153 | 0.0000 | 0.0556 | 0.0015 / 0.0015 | 0.0040 / 0.0040 | 0.267 / 0.310 | 0.167 / 0.222 |
| 5 | 0.0210 | 0.0000 | 0.0505 | 0.0005 / **0.0045** | 0.017 / 0.018 | 0.404 / 0.451 | 0.279 / 0.340 |
| 8 | 0.0257 | 0.0000 | 0.0727 | 0.0010 / 0.0010 | 0.029 / 0.031 | 0.486 / 0.558 | 0.191 / 0.317 |
| 12 | 0.0288 | 0.0000 | 0.0729 | 0.0010 / 0.0015 | 0.030 / 0.048 | 0.455 / 0.652 | 0.128 / 0.310 |
| 16 | 0.0310 | 0.0000 | 0.0667 | 0.0010 / 0.0010 | 0.013 / **0.049** | 0.450 / 0.695 | 0.211 / 0.252 |
| 24 | 0.0323 | 0.0103 | 0.0649 | 0 / 0 | 0.018 / 0.025 | 0.459 / 0.667 | 0.288 / 0.378 |
| 32 | 0.0329 | 0.0128 | 0.0667 | 0.0005 / 0.0005 | 0.009 / 0.029 | 0.576 / 0.673 | 0.261 / **0.398** |
| 48 | 0.0326 | 0.0159 | 0.0566 | 0 / 0 | 0.003 / 0.009 | 0.548 / 0.772 | 0.227 / 0.317 |
| 64 | 0.0321 | 0.0179 | 0.0526 | 0 / 0 | 0.0015 / 0.0035 | 0.531 / 0.775 | 0.143 / 0.344 |
| 83 | 0.0313 | 0.0197 | 0.0500 | 0 / 0 | 0 / 0.0005 | 0.511 / **0.798** | 0.124 / 0.264 |

RightConstruction (11 failing routes):

| s | Mean | 2.5% | 97.5% | caption 0.03 | `query-mean` 0.09 | `img-mean` 0.11 | B3-behaviour 0.02 |
|---:|---:|---:|---:|---|---|---|---|
| 1 | 0.0072 | 0.0000 | 0.0818 | 0.101 / 0.115 | 0.0145 / 0.0145 | 0 / 0 | 0.115 / 0.126 |
| 2 | 0.0123 | 0.0000 | 0.0833 | 0.179 / 0.204 | 0.0030 / 0.0030 | 0.0020 / 0.0025 | 0.204 / 0.227 |
| 3 | 0.0164 | 0.0000 | 0.0769 | 0.260 / 0.260 | 0.0040 / 0.0050 | 0.0040 / 0.0040 | 0.298 / 0.329 |
| 5 | 0.0222 | 0.0000 | 0.0667 | 0.359 / 0.416 | 0.0095 / 0.0125 | 0.0075 / 0.0080 | 0.456 / 0.456 |
| 8 | 0.0265 | 0.0000 | 0.0706 | 0.462 / 0.508 | 0.0185 / 0.0195 | 0.0060 / **0.0110** | 0.567 / 0.619 |
| 12 | 0.0290 | 0.0000 | 0.0807 | 0.533 / 0.608 | 0.0125 / **0.0235** | 0.0010 / 0.0010 | 0.665 / 0.727 |
| 16 | 0.0297 | 0.0000 | 0.0758 | 0.553 / **0.652** | 0.0045 / 0.0045 | 0.0040 / 0.0040 | 0.723 / 0.822 |
| 24 | 0.0296 | 0.0029 | 0.0606 | 0.287 / 0.628 | 0.0040 / 0.0055 | 0.0005 / 0.0005 | 0.811 / 0.861 |
| 32 | 0.0290 | 0.0073 | 0.0596 | 0.379 / 0.448 | 0.0015 / 0.0015 | 0 / 0 | 0.777 / 0.894 |
| 48 | 0.0275 | 0.0121 | 0.0536 | 0.378 / 0.570 | 0.0005 / 0.0005 | 0 / 0 | 0.725 / 0.933 |
| 64 | 0.0264 | 0.0135 | 0.0463 | 0.258 / 0.492 | 0 / 0 | 0 / 0 | 0.792 / 0.928 |
| 83 | 0.0251 | 0.0152 | 0.0421 | 0.208 / 0.441 | 0 / 0 | 0 / 0 | 0.762 / **0.987** |

Bold marks each row's max conservative share over s. A share of 0 means no draw out of 2,000 reached the score
(below 0.0005). Shares jump between sizes because a unit of 11 or 16 routes allows only a few Jaccard values.

**Null 3, mixed sizes.** Each draw makes 10 disjoint random axes from the 837 failing routes. Each axis size is
drawn on its own, log-uniform on [4, 120] and rounded. A draw is redrawn if the sizes sum above 837. There are 2,000
draws with seed 0. Every draw is scored on each unit alone and on both units jointly, using the same axes.

| Null 3 | Mean | 2.5% | 97.5% | caption | `query-mean` | `img-mean` | B3-behaviour |
|---|---:|---:|---:|---|---|---|---|
| PedestriansOnRoad | 0.0321 | 0.0098 | 0.0650 | 0.0005 / 0.0010 | 0.0145 / 0.0255 | 0.525 / 0.689 | 0.243 / 0.365 |
| RightConstruction | 0.0288 | 0.0045 | 0.0648 | 0.406 / 0.535 | 0.0030 / 0.0045 | 0.0010 / 0.0015 | 0.683 / 0.826 |
| Joint (two units) | 0.0305 | 0.0128 | 0.0541 | 0.0010 / 0.0015 | 0.0010 / 0.0010 | 0.0030 / 0.0030 | 0.522 / 0.569 |

The joint row tests 0.077 / 0.078 / 0.069 / 0.029. Its conservative share uses score − 0.001, because each joint
absolute is a 3-decimal B3-behaviour score plus a 3-decimal delta. Null 2's joint max shares, from the table above,
are 0.0055, 0.0055, 0.0105 and 0.565.

**Null 3 changes no conclusion drawn from null 2.** It is less generous than null 2's best size, not more. Its
joint mean (0.0305) is below the best-size floor (0.0309). In every cell, its share is at or below null 2's max share
over s. Mixing sizes averages over sizes, while the max over s picks the worst size for each row after seeing the
scores. So the max over s of null 2 stays the binding floor. Under null 3 alone, two more cells clear the
Bonferroni bar below. That result rests on the less generous null, so this report does not claim them.

**Multiplicity.** 4 rows × 2 units = **8 row-unit cells** are tested. The Bonferroni bar is 0.05 / 8 = 0.00625.
A cell clears the bar when its conservative share is at most 0.00625. A share is a tail share, not a p-value, and the
max over s is chosen after looking.

| Row | Unit | Score | Null 2 max share, at score / conservative (s) | Null 3 share, at score / conservative | Clears 0.00625 (null 2 / null 3) |
|---|---|---:|---|---|---|
| caption | PedestriansOnRoad | 0.11 | 0.0020 / 0.0045 (s = 5) | 0.0005 / 0.0010 | **yes / yes** |
| caption | RightConstruction | 0.03 | 0.553 / 0.652 (s = 16) | 0.406 / 0.535 | no / no |
| `query-mean` | PedestriansOnRoad | 0.07 | 0.030 / 0.049 (s = 16) | 0.0145 / 0.0255 | no / no |
| `query-mean` | RightConstruction | 0.09 | 0.0185 / 0.0235 (s = 12) | 0.0030 / 0.0045 | no / yes |
| `img-mean` | PedestriansOnRoad | 0.03 | 0.576 / 0.798 (s = 83) | 0.525 / 0.689 | no / no |
| `img-mean` | RightConstruction | 0.11 | 0.0075 / 0.0110 (s = 8) | 0.0010 / 0.0015 | no / yes |
| B3-behaviour | PedestriansOnRoad | 0.04 | 0.288 / 0.398 (s = 32) | 0.243 / 0.365 | no / no |
| B3-behaviour | RightConstruction | 0.02 | 0.811 / 0.987 (s = 83) | 0.683 / 0.826 | no / no |

Null 2's "at score" column shows the max over s of the plain share. The conservative column shows the max over s of
the conservative share, and s is where that max falls. The two can fall at different sizes.

Reading: **caption's joint lead over the floor comes from PedestriansOnRoad.** Caption is at chance on
RightConstruction. **`query-mean` and `img-mean` reach their joint scores through RightConstruction.** Their
RightConstruction shares are small (0.011 to 0.024, conservative) but do not clear the Bonferroni bar under null 2.
`img-mean` is at chance on PedestriansOnRoad. B3-behaviour is at chance on both units. Full per-size figures are in
`chance.json` under `uniad.null2_per_unit`, `uniad.null3` and `uniad.multiplicity`.

### Does the failing-only synthetic pool match the scorer?

Yes for null 2. `score_views.py` builds the index from all of a model's scored routes, passing and failing
(`model_row_scores`: `index = {r: i for i, r in enumerate(model.ids)}`). Axis members outside the index are dropped,
so **passing routes stay in an axis and count in the Jaccard union**. Units are failing slice routes only
(`Model.failing_slice`). Random null-2 axes draw only failing routes, so every passing column is zero in both axis
and unit, and dropping those columns changes no intersection or union. A real row whose axes carried passing routes
would lose Jaccard that the floor never loses, which makes the floor more generous. Measured here: the SimLingo
B3-infraction axes and all five H21b rows carry 0 passing routes. Whether the UniAD rows' axes carry any is
**unverified**, because no UniAD file may be read.

## Caveats

- UniAD absolutes are 3-decimal table values, so the B3-behaviour gap to the floor (−0.002) is within rounding of
  zero. The conclusion "at chance, not above it" does not depend on that sign: half the random draws reach 0.029.
- The UniAD caption row is a median over 6 grouping runs per draw; the floor treats every row as a single grouping.
- Monte Carlo standard error of a null-2 mean at 2,000 draws is 0.0002 to 0.0003 on UniAD (s = 16 to 32), from a
  one-off inline call of `random_floor_scores` (not saved).
- Per-unit floors use the same synthetic pool. They inherit its open question: do the UniAD rows' axes carry any
  passing routes? That is **unverified**. Wall is a third rule unit on UniAD, and it is not in the primary set. Its
  floor is not computed, because its failing count is not printed.
- Null 1 was not run on UniAD (no axes may be read) or on SimLingo rows other than B3-infraction (no other axes
  files are in this clone).

## Commands

```bash
PYTHONPATH=src /opt/miniconda3/bin/python -m pytest -q tests/test_chance_floor.py tests/test_rescore_views.py
PYTHONPATH=src /opt/miniconda3/bin/python results/h21/chance-floor/chance.py --output results/h21/chance-floor/chance.json
```
