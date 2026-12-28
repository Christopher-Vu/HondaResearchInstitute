# Chance floor for the rank-averaged best match

**Post hoc, not pre-registered.** Laptop worker 20261129-140859-13602, 2026-11-29. Script: `chance.py` (this folder).
Output: `chance.json`. Tests: `tests/test_chance_floor.py` (6 passed at the refresh below). The metric is imported
from `../rescore-final/score_views.py` (`run_unit_scores`, `first_distinct`, `membership`, `read_axes`, `load_model`,
`units_rule`, `unit_sets`); nothing in it is re-implemented, and that file was not edited.

Refreshed 2026-11-30 by laptop worker 20261130-153142-21510 for commit f4685f0: the UniAD floors now use 100,000
draws, and UniAD is tested as one family of 16 comparisons. SimLingo (section A) and H21b (section B) still use
2,000 draws and are unchanged.

## Answer

On UniAD primary units, **B3-behaviour (0.029) is not above the best-size random floor (0.0306).** It sits at
chance: 10 disjoint random groups of 12 to 64 failing routes score at or above 0.029 in 48% to 54% of draws.
Caption (0.077), `query-mean` (0.078) and `img-mean` (0.069) are above the floor. B3-infraction (0.044) is above
the floor's mean but not its upper tail, since up to 14% of draws reach it. m23 (0.020), m40 (0.027) and B7-pool
(0.013) are at or below chance.

Whether a row beats chance is tested once, over **16 comparisons with chance**: the 8 table rows on the two-unit
mean and the 8 row-unit cells. The Bonferroni bar is 0.05 / 16 = **0.003125**. A comparison clears it when its
conservative share of random draws is at most 0.003125 (definitions in section C, "Multiplicity").

- Under null 2, the generous floor, **only `query-mean` on the two-unit mean clears the bar** (share 0.00304).
  Caption on the two-unit mean misses it narrowly (0.00325).
- Those two sit **within their 95% interval of the bar**: `query-mean` [0.00271, 0.00340] and caption
  [0.00291, 0.00362] both contain 0.003125. So 100,000 draws cannot tell either one from the bar. Read both as at
  the bar, not as one pass and one fail.
- **Caption on PedestriansOnRoad does not clear the bar** (0.00371). Its interval, [0.00334, 0.00411], lies wholly
  above 0.003125. No other cell comes close: the next smallest shares are 0.00911 (`img-mean` on
  RightConstruction) and 0.00995 (`img-mean` on the two-unit mean).
- Over each set of 8 alone, the bar would be 0.05 / 8 = 0.00625. Caption (0.00325) and `query-mean` (0.00304)
  would clear it on the two-unit mean. Caption (0.00371) would clear it on PedestriansOnRoad. No other cell would.
- Null 3, with mixed group sizes, is less generous. Under it four comparisons clear 0.003125: caption (0.00142)
  and `query-mean` (0.00124) on the two-unit mean, caption on PedestriansOnRoad (0.00097), and `img-mean` on
  RightConstruction (0.00204). This report does not claim the extra two, because null 2 is the binding floor.

Per unit, caption scores through PedestriansOnRoad and is at chance on RightConstruction. `query-mean` and
`img-mean` score through RightConstruction, and neither clears either bar there under null 2. Wall has no floor.

## Nulls

- **Null 1, label permutation.** Keep a real row's first 10 distinct axes exactly. Apply one random bijection to
  route identities: failing among failing, passing among passing. 2,000 permutations, seed 0.
  p = (1 + #null >= observed) / 2,001, so the smallest possible p is 0.0005.
- **Null 2, method-free floor.** 10 disjoint random axes of s failing routes each, seed 0. There are 2,000 draws
  per s on SimLingo and H21b and 100,000 per s on UniAD.
  s in {1, 2, 3, 5, 8, 12, 16, 24, 32, 48, 64, 96, 128} plus floor(failing / 10). A size with 10s above the failing
  pool cannot be drawn, so it is skipped. **The max over s ("best-size random") is a generous floor**, because it
  picks the size after seeing the scores.
- **Null 3, mixed sizes** (UniAD only). 10 disjoint random axes of failing routes. Each size is drawn on its own,
  log-uniform on [4, 120] and rounded, and the draw is redrawn if the sizes sum above the pool. 100,000 draws,
  seed 0. See "Per-unit floors" in section C.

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

Every UniAD floor below uses 100,000 draws per size, seed 0.

| Null 2, s | 1 | 2 | 3 | 5 | 8 | 12 | 16 | 24 | 32 | 48 | 64 | 83 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Mean | 0.0063 | 0.0112 | 0.0151 | 0.0206 | 0.0254 | 0.0285 | 0.0298 | 0.0306 | **0.0306** | 0.0300 | 0.0292 | 0.0284 |
| 97.5% | 0.0409 | 0.0480 | 0.0541 | 0.0550 | 0.0586 | 0.0587 | 0.0561 | 0.0539 | 0.0516 | 0.0470 | 0.0433 | 0.0401 |

Skipped sizes: 96, 128. Best-size floor: 0.0306 (s = 32; s = 24 gives the same to 4 decimals).

Row absolutes are recomputed by `chance.py` from the "UniAD, primary" column of lines 12–19 (B3-behaviour score
plus each row's delta; 3-decimal rounding as printed):

| Line | Row | Cell quoted | Absolute | Minus floor | Max share of random draws ≥ it, over s |
|---:|---|---|---:|---:|---:|
| 19 | B3-behaviour | `0.029` | 0.029 | −0.002 | 0.543 (s = 32) |
| 12 | caption | `+0.048 [0.010, 0.114]` | 0.077 | +0.046 | 0.00304 (s = 5) |
| 13 | `query-mean` | `+0.049 [−0.006, 0.138]` | 0.078 | +0.047 | 0.00279 (s = 5) |
| 14 | `img-mean` | `+0.040 [−0.019, 0.160]` | 0.069 | +0.038 | 0.00799 (s = 8) |
| 17 | B3-infraction | `+0.015 [0.002, 0.042]` | 0.044 | +0.013 | 0.124 (s = 16) |
| 16 | m40 | `−0.002 [−0.012, 0.003]` | 0.027 | −0.004 | 0.630 (s = 48) |
| 15 | m23 | `−0.009 [−0.025, −0.002]` | 0.020 | −0.011 | 0.984 (s = 83) |
| 18 | B7-pool | `−0.016 [−0.045, 0.005]` | 0.013 | −0.018 | 1.000 (s = 83) |

The last column is the share at the printed absolute, a single-draw tail share and not a p-value for the row: the
row is one fixed grouping, while the random groups have one fixed size per column. The shares that the verdicts use
are the conservative ones in the 16-cell table under "Multiplicity". Full per-size shares are in `chance.json`
(`uniad.null2.share_at_or_above`).

### Per-unit floors (post hoc, not pre-registered)

Laptop worker 20261129-151537-13525 added this subsection. The joint floor (0.031 over two units) hides which unit a
row finds, so each unit gets its own floor here. Per-unit scores come from the "Reading" bullets of
`docs/research/comparison-table.md`. `chance.py` parses them from the text and checks the column order. Quoted:

> line 30: (+0.001 [−0.082, 0.082]) and \`img-mean\`. Per unit on UniAD: caption 0.11 / 0.03 / 0.15 (Ped / RightConstr / Wall).
>
> lines 36–37: routes among 837 failures; per-unit final scores: \`query-mean\`
> 0.07 / 0.09 / 0.05 (Ped / RightConstr / Wall), \`img-mean\` 0.03 / 0.11 / 0.05, B3-behaviour 0.04 / 0.02 / 0.07.

**Wall gets no floor.** The table does not print Wall's failing count, and this file does not guess it.

The table prints 2 decimals. So each share is given twice: at the score, and at score − 0.005, the lowest value
that rounds to it. The second share is the conservative one, and the verdicts below use it.

Consistency check against the joint absolutes: the mean of the two per-unit values is 0.070 (caption), 0.080
(`query-mean`), 0.070 (`img-mean`) and 0.030 (B3-behaviour). The joint absolutes are 0.077, 0.078, 0.069 and
0.029. Three agree within rounding. **Caption does not.** Per-unit values of 0.11 and 0.03 give a mean of at most
0.075, below 0.077. The cause is in the table's scorer, read in code on 2026-11-30 after Chris's agent pointed to
it (issue 9, 2026-12-01 00:09Z): a row with several grouping runs prints its per-unit numbers from one run, the
lower middle by score, while its score is the median over runs of each run's unit mean
(`docs/research/experiments/f2d-unpooled/view_score.py:107`, `:128-131`, `per_unit_note` at `:182`). The two need
not agree, so this is not an error. It is **not yet confirmed on the data**: the rescorer now prints the same run's
per-unit numbers (`per_unit_table_run`) and will check it when the rows' groups arrive. It also means caption's 0.11
on PedestriansOnRoad is one run's number, not a median over runs.

**Null 2 per unit.** The null-2 draws (the same sizes as above) are scored on one unit at a time. Row shares are
"at score / at score − 0.005".

PedestriansOnRoad (16 failing routes):

| s | Mean | 2.5% | 97.5% | caption 0.11 | `query-mean` 0.07 | `img-mean` 0.03 | B3-behaviour 0.04 |
|---:|---:|---:|---:|---|---|---|---|
| 1 | 0.0062 | 0.0000 | 0.0563 | 0 / 0 | 0 / 0 | 0.109 / 0.126 | 0.075 / 0.092 |
| 2 | 0.0112 | 0.0000 | 0.0588 | 0.00075 / 0.00076 | 0.00182 / 0.00188 | 0.177 / 0.210 | 0.144 / 0.177 |
| 3 | 0.0151 | 0.0000 | 0.0556 | 0.00125 / 0.00224 | 0.00561 / 0.00588 | 0.257 / 0.298 | 0.163 / 0.212 |
| 5 | 0.0207 | 0.0000 | 0.0500 | 0.00024 / **0.00371** | 0.015 / 0.016 | 0.393 / 0.448 | 0.266 / 0.332 |
| 8 | 0.0258 | 0.0000 | 0.0727 | 0.00102 / 0.00106 | 0.031 / 0.034 | 0.485 / 0.560 | 0.192 / 0.309 |
| 12 | 0.0292 | 0.0000 | 0.0729 | 0.00153 / 0.00246 | 0.029 / **0.051** | 0.453 / 0.649 | 0.139 / 0.312 |
| 16 | 0.0309 | 0.0000 | 0.0667 | 0.00051 / 0.00058 | 0.014 / 0.047 | 0.438 / 0.689 | 0.206 / 0.244 |
| 24 | 0.0324 | 0.0103 | 0.0674 | 0.00091 / 0.00096 | 0.021 / 0.027 | 0.454 / 0.668 | 0.285 / 0.370 |
| 32 | 0.0329 | 0.0130 | 0.0667 | 0.00025 / 0.00030 | 0.00867 / 0.028 | 0.578 / 0.675 | 0.253 / **0.392** |
| 48 | 0.0328 | 0.0159 | 0.0598 | 0.00001 / 0.00001 | 0.00390 / 0.014 | 0.556 / 0.790 | 0.224 / 0.324 |
| 64 | 0.0323 | 0.0191 | 0.0526 | 0 / 0 | 0.00161 / 0.00672 | 0.539 / 0.788 | 0.138 / 0.347 |
| 83 | 0.0316 | 0.0206 | 0.0503 | 0 / 0 | 0.00061 / 0.00096 | 0.529 / **0.814** | 0.130 / 0.268 |

RightConstruction (11 failing routes):

| s | Mean | 2.5% | 97.5% | caption 0.03 | `query-mean` 0.09 | `img-mean` 0.11 | B3-behaviour 0.02 |
|---:|---:|---:|---:|---|---|---|---|
| 1 | 0.0064 | 0.0000 | 0.0818 | 0.089 / 0.101 | 0.013 / 0.013 | 0 / 0 | 0.101 / 0.113 |
| 2 | 0.0113 | 0.0000 | 0.0833 | 0.172 / 0.194 | 0.00113 / 0.00113 | 0.00077 / 0.00101 | 0.194 / 0.215 |
| 3 | 0.0151 | 0.0000 | 0.0769 | 0.248 / 0.248 | 0.00262 / 0.00277 | 0.00212 / 0.00212 | 0.277 / 0.306 |
| 5 | 0.0205 | 0.0000 | 0.0667 | 0.335 / 0.379 | 0.00686 / 0.00819 | 0.00481 / 0.00502 | 0.420 / 0.420 |
| 8 | 0.0251 | 0.0000 | 0.0631 | 0.427 / 0.486 | 0.014 / 0.015 | 0.00523 / **0.00911** | 0.541 / 0.590 |
| 12 | 0.0278 | 0.0000 | 0.0762 | 0.502 / 0.580 | 0.012 / **0.022** | 0.00119 / 0.00146 | 0.642 / 0.698 |
| 16 | 0.0288 | 0.0000 | 0.0720 | 0.529 / **0.620** | 0.00325 / 0.00382 | 0.00196 / 0.00209 | 0.695 / 0.804 |
| 24 | 0.0289 | 0.0029 | 0.0606 | 0.270 / 0.600 | 0.00352 / 0.00403 | 0.00032 / 0.00036 | 0.789 / 0.851 |
| 32 | 0.0284 | 0.0095 | 0.0574 | 0.354 / 0.434 | 0.00107 / 0.00121 | 0.00011 / 0.00013 | 0.753 / 0.895 |
| 48 | 0.0273 | 0.0121 | 0.0536 | 0.367 / 0.548 | 0.00020 / 0.00028 | 0 / 0 | 0.716 / 0.933 |
| 64 | 0.0262 | 0.0135 | 0.0447 | 0.246 / 0.482 | 0.00002 / 0.00005 | 0 / 0 | 0.795 / 0.929 |
| 83 | 0.0251 | 0.0152 | 0.0424 | 0.214 / 0.445 | 0 / 0.00001 | 0 / 0 | 0.760 / **0.986** |

Bold marks each row's max conservative share over s. A share of 0 means no draw out of 100,000 reached the score.
Shares jump between sizes because a unit of 11 or 16 routes allows only a few Jaccard values.

**Null 3, mixed sizes.** Each draw makes 10 disjoint random axes from the 837 failing routes. Each axis size is
drawn on its own, log-uniform on [4, 120] and rounded. A draw is redrawn if the sizes sum above 837. Every draw is
scored on each unit alone and on both units jointly, using the same axes.

| Null 3 | Mean | 2.5% | 97.5% | caption | `query-mean` | `img-mean` | B3-behaviour |
|---|---:|---:|---:|---|---|---|---|
| PedestriansOnRoad | 0.0318 | 0.0095 | 0.0640 | 0.00052 / 0.00097 | 0.016 / 0.023 | 0.513 / 0.687 | 0.226 / 0.351 |
| RightConstruction | 0.0287 | 0.0039 | 0.0644 | 0.402 / 0.539 | 0.00464 / 0.00597 | 0.00153 / 0.00204 | 0.688 / 0.824 |
| Joint (two units) | 0.0302 | 0.0126 | 0.0537 | 0.00124 / 0.00142 | 0.00105 / 0.00124 | 0.00351 / 0.00393 | 0.509 / 0.552 |

The joint row tests 0.077 / 0.078 / 0.069 / 0.029. Its conservative share uses score − 0.001, because each joint
absolute is a 3-decimal B3-behaviour score plus a 3-decimal delta. Null 3 also scores the other four joint rows;
their shares are in the 16-cell table below.

**Null 3 changes no conclusion drawn from null 2.** It is less generous than null 2's best size, not more. Its
joint mean (0.0302) is below the best-size floor (0.0306). In all 16 cells, both its share at the score and its
conservative share are at or below null 2's max share over s. Mixing sizes averages over sizes, while the max over
s picks the worst size for each row after seeing the scores. So the max over s of null 2 stays the binding floor.

**Multiplicity.** Every comparison with chance counts in one family of **16**: the 8 table rows on the two-unit
mean (rounding 0.001) and the 4 rows × 2 units = 8 row-unit cells (rounding 0.005). The Bonferroni bar is
0.05 / 16 = **0.003125**. A cell clears the bar when its conservative share is at most 0.003125. For null 2 that
share is the max over s, and s is where the max falls. The interval is the exact binomial (Clopper–Pearson) 95%
interval of that share from 100,000 draws. It covers Monte Carlo noise only, not the choice of s after looking. A
share is a tail share, not a p-value.

| Row | Score on | Score | Null 2 conservative share [95% interval] (s) | Null 3 conservative share | Clears 0.003125, null 2 / null 3 |
|---|---|---:|---|---:|---|
| B3-behaviour | two-unit mean | 0.029 | 0.586 [0.583, 0.589] (s = 32) | 0.552 | no / no |
| caption | two-unit mean | 0.077 | 0.00325 [0.00291, 0.00362] (s = 5) | 0.00142 | **no / yes** |
| `query-mean` | two-unit mean | 0.078 | 0.00304 [0.00271, 0.00340] (s = 5) | 0.00124 | **yes / yes** |
| `img-mean` | two-unit mean | 0.069 | 0.00995 [0.00934, 0.0106] (s = 8) | 0.00393 | no / no |
| m23 | two-unit mean | 0.020 | 0.993 [0.993, 0.994] (s = 83) | 0.881 | no / no |
| m40 | two-unit mean | 0.027 | 0.682 [0.679, 0.685] (s = 48) | 0.639 | no / no |
| B3-infraction | two-unit mean | 0.044 | 0.138 [0.136, 0.141] (s = 16) | 0.106 | no / no |
| B7-pool | two-unit mean | 0.013 | 1 [0.99996, 1] (s = 83) | 0.979 | no / no |
| caption | PedestriansOnRoad | 0.11 | 0.00371 [0.00334, 0.00411] (s = 5) | 0.00097 | **no / yes** |
| `query-mean` | PedestriansOnRoad | 0.07 | 0.051 [0.050, 0.052] (s = 12) | 0.023 | no / no |
| `img-mean` | PedestriansOnRoad | 0.03 | 0.814 [0.812, 0.817] (s = 83) | 0.687 | no / no |
| B3-behaviour | PedestriansOnRoad | 0.04 | 0.392 [0.389, 0.395] (s = 32) | 0.351 | no / no |
| caption | RightConstruction | 0.03 | 0.620 [0.617, 0.623] (s = 16) | 0.539 | no / no |
| `query-mean` | RightConstruction | 0.09 | 0.022 [0.021, 0.023] (s = 12) | 0.00597 | no / no |
| `img-mean` | RightConstruction | 0.11 | 0.00911 [0.00853, 0.00972] (s = 8) | 0.00204 | **no / yes** |
| B3-behaviour | RightConstruction | 0.02 | 0.986 [0.985, 0.987] (s = 83) | 0.824 | no / no |

What the table shows:

- **Clears 0.003125 under null 2:** `query-mean` on the two-unit mean, only.
- **Within its 95% interval of the bar:** `query-mean` and caption on the two-unit mean. Both intervals contain
  0.003125, so more draws could move either one to the other side. Caption on PedestriansOnRoad is not within its
  interval of the bar; its whole interval is above it.
- **Over each set of 8 alone** the bar would be 0.05 / 8 = 0.00625. Caption and `query-mean` on the two-unit mean
  would clear it, and so would caption on PedestriansOnRoad. `img-mean` would not, on the two-unit mean (0.00995)
  or on RightConstruction (0.00911).
- **Under null 3 only,** caption on the two-unit mean, caption on PedestriansOnRoad and `img-mean` on
  RightConstruction also clear 0.003125. This report does not claim them, for the reason given above.

The same bar can be read as a score. `uniad.null2_joint_tail` and `uniad.null2_per_unit` give, at each s, the
score that a share of 0.003125 of the draws exceeds. Its max over s is 0.0764 on the two-unit mean, 0.1053 on
PedestriansOnRoad and 0.1286 on RightConstruction, each at s = 5. This agrees with the table: `query-mean`'s
lowest joint value (0.077) reaches 0.0764, caption's (0.076) does not, and caption's lowest PedestriansOnRoad value
(0.105) falls just short of 0.1053.

Reading: **caption's joint lead over the floor comes from PedestriansOnRoad.** Caption is at chance on
RightConstruction. **`query-mean` and `img-mean` reach their joint scores through RightConstruction.** Their
RightConstruction shares are small (0.022 and 0.00911, conservative) but clear neither bar under null 2.
`img-mean` is at chance on PedestriansOnRoad. B3-behaviour is at chance on both units. Full per-size figures are
in `chance.json` under `uniad.null2_joint_tail`, `uniad.null2_per_unit`, `uniad.null3` and `uniad.multiplicity`.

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

- UniAD absolutes are 3-decimal table values. The B3-behaviour gap to the floor (0.029 − 0.0306 = −0.0016) is larger
  than that rounding can move it (0.0005), so its sign holds, but it is small beside the spread of the random draws.
  The conclusion "at chance, not above it" does not depend on that sign: about half the random draws reach 0.029.
  (Corrected 2026-12-28; the line said "within rounding of zero".)
- The UniAD caption row is a median over 6 grouping runs per draw; the floor treats every row as a single grouping.
- **Null 2 and null 3 do not model nested groups.** Null 2 draws disjoint groups of one size. Real rows hold nested
  groups of mixed sizes: m03, for example, cuts one Ward tree at 2, 3 and 5 groups
  (`docs/paper/appendix-tries.tex`). Null 3 covers mixed sizes but not nesting. So "the floor is generous to
  chance" holds only inside those two families. Neither null says how often random nested groups reach these
  scores.
- **The family of 16 was fixed after the read.** The per-unit cells were added after the per-unit scores had been
  seen, and the choice of one family of 16 came later still. The bar 0.05 / 16 is therefore a post hoc choice too.
- **The pre-registered chance rival B1 is not in the final UniAD table.** `docs/paper/methods.tex` ("Rivals")
  defines B1 as random axes of the same sizes as the method's own, drawn from failing routes, averaged over 50
  draws. The rows of `docs/research/comparison-table.md` lines 12–19 have no B1. B1 needs each row's axes, which
  this file may not read, so it waits for the rescore. Nulls 2 and 3 here do not replace it.
- **F2D_Wall has no floor.** Wall is a third rule unit on UniAD, not in the primary set, and the table does not
  print its failing count.
- Monte Carlo standard error of a null-2 mean at 100,000 draws is 0.00003 to 0.00004 on UniAD (s = 16 to 32). It
  is the standard deviation of the first 2,000 draws of the same seeded stream over √100,000, from a one-off
  inline call of `random_floor_scores` (not saved). The binomial intervals in the 16-cell table cover share noise.
- Per-unit floors use the same synthetic pool. They inherit its open question: do the UniAD rows' axes carry any
  passing routes? That is **unverified**.
- Null 1 was not run on UniAD (no axes may be read) or on SimLingo rows other than B3-infraction (no other axes
  files are in this clone).

## Commands

```bash
PYTHONPATH=src /opt/miniconda3/bin/python -m pytest -q tests/test_chance_floor.py tests/test_rescore_views.py
PYTHONPATH=src /opt/miniconda3/bin/python results/h21/chance-floor/chance.py --uniad-draws 100000 \
    --output results/h21/chance-floor/chance.json   # SimLingo and H21b keep the default --draws 2000
PYTHONPATH=src /opt/miniconda3/bin/python results/h21/chance-floor/figure.py   # writes docs/paper/fig-chance.tex
```
