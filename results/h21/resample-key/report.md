# Resampling unit: route, pair or scenario (report)

**Post hoc, exploratory, descriptive.** This follows `protocol.md` in this folder, committed (e678768) before any code
or number existed. Code: `run.py` and `test_run.py` (d72c111). Outputs: `resample-key.json`, `statements.csv` and
`run.log`. `check.py` recounts every decision statement without importing `run.py`. These are rescores of stored
axes: nothing was refit, nothing was tuned on H27, and `VARIANTS.md` does not change. H27's locked reading stays
`no_conclusion`. Dev data only. Every number is **measured** by `run.py`, except where it is marked "recorded" (copied
from an earlier file, which the gate reproduced).

## Answer

- **Locked reading: "key-sensitive" (a clear verdict under the rule).** Of the 15 decision statements, 4 change
  without a marginal flag: 3 under the route key and 1 under the scenario key. One more change is marginal. No point
  estimate moves, because draw 0 is the full pool under every key.
- **The scenario key removes the only m23 separation.** Under the pair key, B3-infraction is above m23 on H27:
  −0.061 [−0.120, −0.019]. Resampling the 25 scenarios gives −0.061 [−0.133, +0.010], which includes 0. That
  separation therefore depends on the resampling unit.
- **The route key adds two separations that the pair key does not give.** On H21b, m23 is above B3-behaviour:
  +0.057 [+0.007, +0.103], against [−0.004, +0.135] for pairs. m23's H21b-to-H27 floor-ratio drop also clears 0:
  0.837 [0.107, 1.229], against [−0.050, 1.626]. A route is not an independent unit, because the seed copies of one
  pair fail together (`seed-repeat-inflation/report.md`). So these narrower intervals understate the noise, and they
  are not evidence for either claim.
- **The ties do not change.** m23 against B3-infraction on H21b and m23 against B3-behaviour on H27 include 0
  under all three keys.
- **The floor-ratio verdicts mostly hold.** The ratio interval is above 1 under all three keys for m23, j09 and
  B3-infraction on H21b, and for j09 and B3-infraction on H27. It includes 1 under all three keys for B3-behaviour
  (both pools), and for m23 and m40 on H27. Two cells move:
  - m40 on H21b goes from "includes" (pair lower end 0.980) to "above" under both other keys. The rule marks this
    as marginal (δ = 0.038).
  - B3-behaviour on H27 has its route-key median at 0.950, below 1, while its point is 1.186. This counts as a
    direction change. It comes from the known low bias of these intervals (below), not from a shift of the point.
- **What this means for the headline statements.** The pair key is the prereg A1 unit, and these results leave it
  standing. Read the one m23 separation on H27, "B3-infraction above m23", as holding under the pair key only.

## Reproduction gate: passed (measured)

`run.py` asserted all of these to 1e-9 on both pools before writing anything:

- **Pair-key points.** The five rows' rank-averaged scores, their point ratios, the floor and the primary units equal
  `top10-secondary/top10.json`. On H27 the scores, the floor and the units also equal `results/h27/read.json`.
- **Points under every key.** Every point equals the pair-key point under the route and scenario keys.
- **Pair-key intervals.**
  - Every row's `minus_B3_behaviour` (delta and interval) equals `top10.json`.
  - The floor and the ratio summaries of m23, m40, B3-behaviour and B3-infraction equal `floor-ratio-ci/ratios.json`.
  - m23 − B3-infraction (score and ratio) and the floor-ratio drops of those four rows equal `seed-repeat.json`.
  - The pair-key draw weights equal `score_views.build_pool(…, 2000, 0)` exactly.

`check.py` rebuilt the clusters, the draws, the scores and the floor with its own code. It agreed with `run.py` on
the point, median, interval ends and class of all 15 decision statements under all 3 keys. See "Independent check"
below for its largest difference.

## Keys (measured)

| | route | pair | scenario |
|---|---:|---:|---:|
| Clusters, H21b / H27 | 593 / 393 | 100 / 100 | 25 / 25 |
| Joint draws across pools | no (different routes) | yes | yes |
| Floor point (both keys) H21b / H27 | 0.090 / 0.098 | 0.090 / 0.098 | 0.090 / 0.098 |
| Floor bootstrap median, H21b / H27 | 0.115 / 0.129 | 0.107 / 0.123 | 0.083 / 0.096 |
| Largest share of draws with a unit absent, H21b / H27 | 0.001 / 0.003 | 0.054 / 0.018 | 0.385 / 0.374 |
| m23 ratio, median minus point, H21b / H27 | −0.42 / −0.27 | −0.29 / −0.19 | −0.20 / −0.02 |

The scenario key nests pairs into the CARLA scenario class of the slice route. The class holds 1 to 10 pairs, and the
two pools have the same 25 classes with the same pairs (asserted). Some units sit in only one or two scenarios. In
those draws the unit is absent for every row and for the floor, and it scores 0 for all of them. That pulls the floor
median below its point and shrinks contrasts toward 0. So a scenario-key interval can be narrower than the pair-key
one (D3, below).

## Decision statements (measured)

Cells: bootstrap median, then the 95% percentile interval over 2,000 draws, then the class against the null.
Score contrasts are in score units, and drops and ratios in floor-ratio units. A bold class differs from the pair
key's class.

| # | Statement | Point | Route | Pair (recorded) | Scenario |
|---|---|---:|---|---|---|
| D1 | H21b m23 − B3-behaviour | +0.057 | +0.056 [+0.007, +0.103] **above** | +0.058 [−0.004, +0.135] includes | +0.038 [−0.008, +0.071] includes |
| D2 | H21b m23 − B3-infraction | −0.024 | −0.022 [−0.077, +0.031] includes | −0.021 [−0.093, +0.060] includes | −0.043 [−0.113, +0.019] includes |
| D3 | H27 m23 − B3-behaviour | +0.008 | +0.005 [−0.033, +0.034] includes | +0.002 [−0.075, +0.039] includes | +0.007 [−0.020, +0.036] includes |
| D4 | H27 m23 − B3-infraction | −0.061 | −0.064 [−0.099, −0.030] below | −0.066 [−0.120, −0.019] below | −0.062 [−0.133, +0.010] **includes** |
| D5 | m23 ratio drop, H21b − H27 | 0.837 | 0.685 [0.107, 1.229] **above** | 0.736 [−0.050, 1.626] includes | 0.654 [−0.077, 1.210] includes |
| D6 | H21b m23 ratio | 2.107 | 1.688 [1.155, 2.180] above | 1.821 [1.064, 2.626] above | 1.908 [1.219, 2.456] above |
| D7 | H21b m40 ratio | 1.864 | 1.532 [1.102, 2.079] **above** (marginal) | 1.663 [0.980, 2.482] includes | 1.682 [1.030, 2.282] **above** (marginal) |
| D8 | H21b j09 ratio | 1.477 | 1.214 [1.023, 1.424] above | 1.363 [1.097, 1.653] above | 1.634 [1.324, 2.162] above |
| D9 | H21b B3-behaviour ratio | 1.475 | 1.200 [0.886, 1.510] includes | 1.281 [0.817, 1.698] includes | 1.489 [0.919, 2.005] includes |
| D10 | H21b B3-infraction ratio | 2.376 | 1.878 [1.584, 2.176] above | 2.004 [1.600, 2.461] above | 2.396 [1.704, 3.471] above |
| D11 | H27 m23 ratio | 1.271 | 1.002 [0.790, 1.230] includes | 1.077 [0.796, 1.407] includes | 1.252 [0.842, 1.613] includes |
| D12 | H27 m40 ratio | 1.375 | 1.105 [0.759, 1.484] includes | 1.174 [0.717, 1.671] includes | 1.220 [0.837, 1.592] includes |
| D13 | H27 j09 ratio | 1.615 | 1.265 [1.042, 1.510] above | 1.366 [1.094, 1.666] above | 1.639 [1.251, 1.988] above |
| D14 | H27 B3-behaviour ratio | 1.186 | 0.950 [0.744, 1.307] includes, **median below 1** | 1.058 [0.791, 1.679] includes | 1.172 [0.880, 1.521] includes |
| D15 | H27 B3-infraction ratio | 1.886 | 1.493 [1.230, 1.817] above | 1.605 [1.285, 2.053] above | 1.883 [1.290, 2.816] above |

**The rule applied.** The pair key is the reference. δ is 0.025 times the pair-key interval width.

| Key | Non-marginal changes | Marginal | Per-key reading |
|---|---|---|---|
| route | D1 stronger, D5 stronger, D14 direction | D7 stronger | key-sensitive |
| scenario | D4 weaker | D7 stronger | key-sensitive |
| both | 4 | 2 (D7 under each key) | **key-sensitive** |

D7 is marginal because the pair-key lower end, 0.980, lies 0.020 from 1, which is within δ = 0.038.

## Descriptive rows (outside the decision set, measured)

| Statement | Route | Pair | Scenario |
|---|---|---|---|
| H21b m40 − B3-behaviour (+0.035) | [+0.008, +0.080] above | [−0.002, +0.102] includes | [−0.014, +0.050] includes |
| H21b j09 − B3-infraction (−0.081) | [−0.110, −0.043] below | [−0.115, −0.023] below | [−0.121, −0.001] below |
| H21b B3-infraction − B3-behaviour (+0.081) | [+0.046, +0.109] above | [+0.036, +0.121] above | [+0.021, +0.130] above |
| H27 m40 − B3-infraction (−0.050) | [−0.100, +0.004] includes | [−0.121, +0.010] includes | [−0.128, −0.013] below |
| H27 j09 − B3-behaviour (+0.042) | [−0.007, +0.074] includes | [−0.042, +0.079] includes | [+0.006, +0.079] above |
| H27 B3-infraction − B3-behaviour (+0.069) | [+0.037, +0.097] above | [+0.021, +0.105] above | [+0.019, +0.123] above |
| B3-infraction ratio drop (0.490) | [−0.045, 0.796] includes | [0.001, 0.742] above | [0.066, 1.033] above |
| m23 score drop (0.065) | [−0.003, 0.128] includes | [−0.032, 0.160] includes | [−0.049, 0.112] includes |

B3-infraction's lead over B3-behaviour holds on both pools under all three keys. The other rows (m40 and j09
against both rivals, the drops of m40, j09 and B3-behaviour) are in `statements.csv`.

## Independent check

`check.py` passed (measured, 190 s). All 45 decision cells (15 statements × 3 keys) matched `run.py`'s point,
median and interval ends, and the largest difference was 8.9e-16. Every class agreed. It also listed the same five
class changes against the pair key: D1 route, D4 scenario, D5 route, and D7 under both keys. D14's direction change
is not a class change, so it does not appear in that list.

## Deviations from the protocol

- **The first run was killed, then rerun unchanged.** The first run used 3 math-library threads. It passed the H21b
  gate after about 60 minutes and was stopped at the 90-minute background limit during H27. Nothing it computed was
  kept. One floor draw took 0.03 s with 1 thread against 0.15 s with 3, so this was thread oversubscription. The
  rerun used the same code and seeds with 1 thread and took 776 s. This changes no number.
- **The gate also checked the pair-key draw weights against `build_pool`.** The protocol listed this under "Draws"
  but not under the gate.

## Limits

- **The route key ignores known dependence.** Seed copies of a pair, and a slice with its twin, fail together. Its
  narrower intervals are expected, not informative. It is reported because the task asked for it.
- **The scenario key has few, unequal clusters.** There are 25 clusters of 1 to 10 pairs. Percentile cluster
  bootstraps with few clusters tend to under-cover. Units are held fixed, so in up to 38% of draws a unit is absent
  and scores 0 for every row. That shrinks contrasts toward 0 and pulls the floor down. A scenario-key interval
  therefore mixes "unit absent" with "rows match worse".
- **The intervals are percentile intervals and biased low for ratios.** The bias is largest under the route key and
  smallest under the scenario key (m23 median minus point: −0.42, −0.29 and −0.20 on H21b). That is why D14 shows a
  direction change: its point did not move.
- **The axes are held fixed.** The intervals leave out fit noise, as in `floor-ratio-ci`.
- **H21b is in-sample for m23 and m40.** No multiplicity correction is applied, and no claim rests on one interval.
- **The route-key drop uses independent draws.** The two pools share no routes. The pair-key and scenario-key drops
  use joint draws.

## Commands

```bash
export PATH=/opt/miniconda3/bin:$PATH PYTHONPATH=src
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
python -m pytest -q results/h21/resample-key/test_run.py                  # 12 passed
python results/h21/resample-key/run.py > results/h21/resample-key/run.log # 776 s, gate passed on both pools
python results/h21/resample-key/check.py                                  # 190 s, check passed, max diff 8.88e-16
python scripts/check_sealed_imports.py                                    # ok, 26 files clean
```
