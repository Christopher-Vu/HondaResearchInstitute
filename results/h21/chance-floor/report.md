# Chance floor for the rank-averaged best match

**Post hoc, not pre-registered.** Laptop worker 20261129-140859-13602, 2026-11-29. Script: `chance.py` (this folder).
Output: `chance.json`. Tests: `tests/test_chance_floor.py` (2 passed). The metric is imported from
`../rescore-final/score_views.py` (`run_unit_scores`, `first_distinct`, `membership`, `read_axes`, `load_model`,
`units_rule`, `unit_sets`); nothing in it is re-implemented, and that file was not edited.

## Answer

On UniAD primary units, **B3-behaviour (0.029) is not above the best-size random floor (0.0309).** It sits at chance:
10 disjoint random groups of 12 to 64 failing routes score at or above 0.029 in 48% to 57% of draws. **The caption
row (0.077) is above the floor** by +0.046. At every group size, at most 0.55% of random draws reach 0.077.
`query-mean` (0.078) and `img-mean` (0.069) clear the floor too; B3-infraction (0.044) clears the mean but not the
upper tail (up to 12% of draws reach it). m23 (0.020), m40 (0.027) and B7-pool (0.013) are at or below chance.

## Nulls

- **Null 1, label permutation.** Keep a real row's first 10 distinct axes exactly. Apply one random bijection to
  route identities: failing among failing, passing among passing. 2,000 permutations, seed 0.
  p = (1 + #null >= observed) / 2,001, so the smallest possible p is 0.0005.
- **Null 2, method-free floor.** 10 disjoint random axes of s failing routes each, 2,000 draws per s, seed 0.
  s in {1, 2, 3, 5, 8, 12, 16, 24, 32, 48, 64, 96, 128} plus floor(failing / 10). A size with 10s above the failing
  pool cannot be drawn, so it is skipped. **The max over s ("best-size random") is a generous floor**, because it
  picks the size after seeing the scores.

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
- Null 1 was not run on UniAD (no axes may be read) or on SimLingo rows other than B3-infraction (no other axes
  files are in this clone).

## Commands

```bash
PYTHONPATH=src /opt/miniconda3/bin/python -m pytest -q tests/test_chance_floor.py tests/test_rescore_views.py
PYTHONPATH=src /opt/miniconda3/bin/python results/h21/chance-floor/chance.py --output results/h21/chance-floor/chance.json
```
