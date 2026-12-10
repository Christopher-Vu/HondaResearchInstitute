# Why do the two rank-transfer scores disagree, and what is an H21b lead over m23 worth on H27? (report)

**Post hoc, exploratory, descriptive.** Protocol: `protocol.md` (cd31474), committed before `run.py` existed and
before any number here was computed. Code: `run.py` and `tests/test_rank_transfer_why.py` (c1822cd). Outputs:
`why.json`, `run.log` (07d62cb). Independent recount: `check.py` (3ddc4f9). Every number below is **measured** by
that run unless marked otherwise. These are rescores of the 24 rank-transfer rows with their recorded axes; nothing
was refit, so VARIANTS.md's count stays 273. H27 is no longer held out for these 24 rows (their H27 scores were read
in `results/h21/rank-transfer/`); it stays held out only for rows never scored on it. H27's locked `no_conclusion`
read is unchanged, and nothing here selects a method.

## Answer

- **(a) By the protocol's rule, the decomposition gives no conclusion.** Neither the unit set nor the metric
  passes its test. Switching from the top-10 best match to the rank-averaged best match raises rho by 0.36 on the
  named units [−0.03, 0.81] and by 0.25 on the primary units [−0.02, 0.54]; both intervals just reach below 0.
  Switching from the three named units to the other primary units does not raise rho at all: −0.00 [−0.52, 0.52]
  under top-10, and −0.60 [−1.15, −0.01] under rank-averaged.
- **What the numbers do show (descriptive).** The VARIANTS.md score's weak transfer is not about the search units
  being special. It is about one small unit deciding the order. Among the 20 searched rows, the PedestriansOnRoad
  term carries 100% of the VARIANTS.md score's spread across rows on H21b and 98% on H27, because Wall and
  CustomObstacles take almost the same value for most of them. PedestriansOnRoad's top-10 match transfers poorly
  (rho 0.31 [−0.09, 0.64]); it has 9 failing routes on H21b and 6 on H27, so one axis hitting or missing three
  routes reorders the top. Scores that average over more units or over all ten ranks transfer better.
- **(b) On the floor ratio, H21b scores regress toward the mean; on the VARIANTS.md score, carry-over is not
  shown.** The slope of H27 on H21b is 0.56 [0.32, 0.72] for the floor ratio, wholly inside (0, 1): about half of
  an H21b lead survives on H27. For the VARIANTS.md score it is 0.33 [−0.18, 0.69], which contains 0, so by the
  rule no H21b lead on that score is shown to carry over, and its margins are not interpreted.
- **The margin over m23 is a low bar, because m23 itself fell furthest.** m23 has the most negative leave-one-out
  residual of all 24 rows on both scores (−0.083 and −0.328): it sits further below the H21b-to-H27 line than any
  other row. So on the floor ratio, a row predicts a positive H27 margin over m23 from an H21b margin of −0.09
  upward (d+), that is, even a row slightly below m23 on H21b. Every H21b lead over m23 seen so far (up to +0.40,
  j68) is above that.
- **For a generic rival, not m23 (descriptive arithmetic, not in the protocol):** with slope 0.56 and a lower
  residual end of −0.25, a row needs an H21b floor-ratio lead of about 0.44 over a row on the line before its
  predicted H27 lead clears the prediction interval's lower end. The H21b leader's floor-ratio lead over the
  runner-up is 0.13 (j68 2.51 over B3-infraction 2.38). So the current H21b lead is far too small to predict an
  H27 lead over a typical rival.
- Neither rule gives a clear answer on both scores, so no line is added to `research/findings.md`.

## Gate (passed, measured)

For all 24 rows on both pools, the VARIANTS.md score, the rank-averaged primary mean and the floor ratio, rebuilt
from per-unit scores, equal `rank-transfer.json`. The largest difference is 0.0 (limit 1e-9). The two stored
Spearman values (0.2073, 0.7771) are reproduced exactly. A second run from scratch wrote a byte-identical `why.json`.
`check.py` recounted every rho, the four contrasts, both slopes and intercepts, d0, d+ and the largest margin
without scipy, numpy or `run.py`'s code; all match to 1e-9.

## (a) Rank correlation by unit group and metric

Spearman's rho between the 24 rows' H21b and H27 scores; 95% interval from 2,000 row draws (seed 0, the same draws
as rank-transfer). No draw was undefined in any cell.

| Units | top-10 | rank-averaged |
|---|---|---|
| Named three (CustomObstacles, PedestriansOnRoad, Wall) | **0.21 [−0.25, 0.59]** (VARIANTS.md score) | 0.56 [0.16, 0.86] |
| Primary (H21b 6, H27 7) | 0.53 [0.11, 0.83] | **0.78 [0.47, 0.92]** (floor ratio) |
| Other primary (H21b 4, H27 5; no named unit) | 0.21 [−0.27, 0.59] | −0.04 [−0.46, 0.38] |

Paired contrasts (same draws):

| Contrast | Value | Rule needs |
|---|---|---|
| Unit set, top-10: other minus named | −0.00 [−0.52, 0.52] | wholly above 0 |
| Unit set, rank-averaged: other minus named | −0.60 [−1.15, −0.01] | wholly above 0 |
| Metric, named: rank-averaged minus top-10 | 0.36 [−0.03, 0.81] | wholly above 0 |
| Metric, primary: rank-averaged minus top-10 | 0.25 [−0.02, 0.54] | wholly above 0 |
| More units, top-10: primary minus named (not in protocol) | 0.32 [−0.21, 0.83] | descriptive |
| More units, rank-averaged: primary minus named (not in protocol) | 0.21 [−0.18, 0.63] | descriptive |

Single units (each scored on both pools whether or not that pool admits it):

| Unit | Primary on | top-10 | rank-averaged |
|---|---|---|---|
| Wall | neither (named) | 0.997 [0.97, 1.00] | 0.66 [0.24, 0.89] |
| PedestriansOnRoad | both | 0.31 [−0.09, 0.64] | 0.65 [0.29, 0.86] |
| CustomObstacles | both | 0.07 [−0.54, 0.56] | 0.41 [−0.09, 0.78] |
| Animals | both | 0.67 [0.31, 0.90] | 0.66 [0.28, 0.89] |
| BadParking | both | 0.45 [0.04, 0.78] | 0.29 [−0.16, 0.70] |
| FullyBlocked | both | −0.30 [−0.76, 0.32] | 0.15 [−0.34, 0.60] |
| RightConstruction | H21b only | 0.59 [0.18, 0.89] | 0.58 [0.09, 0.95] |
| ConstructionPedestrian | H27 only | 0.10 [−0.34, 0.51] | 0.13 [−0.29, 0.54] |
| ConstructionPermutations | H27 only | 0.53 [0.15, 0.80] | 0.75 [0.49, 0.89] |

Why one unit decides the VARIANTS.md order (descriptive, not in the protocol):
- **Wall's near-perfect rho is a two-level split, not a ranking.** 17 of the 20 searched rows have the same Wall
  top-10 value, 0.529 on H21b and 0.462 on H27; j38, m40 and j09 sit lower and the four added rows lower still.
  Among the 20 searched rows Wall takes only 3 distinct values on each pool. Whether the 17 share one axis was not
  checked.
- **CustomObstacles is nearly flat too**: 11 of the 20 searched rows score 0.210 on H21b, and 12 of 20 score 0.178 on
  H27.
- **So PedestriansOnRoad sets the order.** As a share of the VARIANTS.md score's variance across rows
  (cov(term, total)/var(total), shares sum to 1), PedestriansOnRoad's term takes 1.00 among the 20 searched rows on
  H21b and 0.98 on H27; across all 24 rows, 0.53 on H21b (Wall 0.46, from the searched-against-added split) and 0.91
  on H27. Its values jump between pools: j51 and j53 0.556 to 0.167, m23 0.444 to 0.061, j42 0.250 to 0.667, j44
  0.208 to 0.667, j09 0.261 to 0.625. These are the same moves that rank-transfer saw at the top of the
  VARIANTS.md score.
- The other primary units alone do not transfer better (rho −0.04 rank-averaged). The primary set's 0.78 needs
  CustomObstacles and PedestriansOnRoad averaged over ranks (0.41 and 0.65) together with the other units. This
  fits "averaging over more units and ranks smooths out single-route jumps" better than "the search units are the
  problem", but neither was tested by the rule.

## (b) Regression of H27 margin over m23 on H21b margin over m23

Ordinary least squares over the 24 rows; m23 sits at (0, 0). The slope equals the slope of H27 score on H21b score.
Slope interval from the same 2,000 row draws. Prediction interval: H21b margin's fitted value plus the 2.5th and
97.5th percentiles of the 24 leave-one-row-out residuals.

| | VARIANTS.md score | Floor ratio |
|---|---|---|
| Slope b | 0.33 [−0.18, 0.69] | **0.56 [0.32, 0.72]** |
| Draws with b ≤ 0 | 145 of 2,000 | 1 of 2,000 |
| Intercept a (predicted H27 margin at H21b margin 0) | +0.075 | +0.299 |
| Leave-one-out residuals, 2.5th to 97.5th percentile | [−0.076, +0.155] | [−0.250, +0.348] |
| d0: H21b margin predicting H27 margin 0 | −0.228 (not interpreted) | −0.530; bootstrap [−0.70, −0.41] |
| d+: H21b margin where the interval's lower end reaches 0 | +0.002 (not interpreted) | −0.087 |
| Largest H21b margin over m23 among the 24 rows | +0.037 (j51, j53, j68) | +0.40 (j68) |
| m23's own leave-one-out residual | −0.083 (lowest of 24) | −0.328 (lowest of 24) |
| Reading | lead not shown to carry over | regresses toward the mean |

Reading the floor-ratio column: an H21b lead of Δ floor-ratio units predicts about 0.56Δ on H27. d0 and d+ are
negative only because m23 fell further than the line predicts. The intercept +0.30 is mostly m23's own shortfall,
so "beat m23 on H27" is easy for any row near m23 on H21b. The 2.5th residual percentile sits between the two
lowest residuals, and the lowest is m23's, so d+ leans on m23 as well. The 0.44 threshold for a generic rival
(−P2.5 / b = 0.250 / 0.565) is arithmetic on these numbers and was not fixed in the protocol.

## What failed and deviations from the protocol

- **`nice` was refused** by the sandbox (`setpriority: Operation not permitted`); BSD `nice` then ran the command
  at normal priority. The run used 4.5 s of CPU.
- **Added after the first run, not in the protocol, marked in `why.json` as `post_protocol_descriptive`:** the
  "more units" contrast (primary minus named), the variance shares of the three named terms, and the count of
  distinct named-unit values among the searched rows. They explain the result; they do not enter either reading.
- The 0.44 generic-rival threshold and the leader's 0.13 lead over the runner-up are arithmetic on
  reported numbers, also outside the protocol.

## Limits

- 24 rows, not independent. 17 of the 20 searched rows share the same Wall value, and most share the whole-route L8
  view and the L8 50-frame window input. The row bootstrap treats near-copies as separate draws, so every interval
  is too narrow, and the contrasts that barely miss 0 would miss by more.
- The searched rows were chosen on H21b, so their H21b scores are selected high; this produces part of the slope
  below 1 by itself, and cannot be separated here from the change of pool.
- A single unit has few failing routes (PedestriansOnRoad 9 and 6, Wall 14 and 10), so per-unit scores move in
  large steps and many rows tie.
- Margins are measured against m23, whose own H27 score is the furthest below the line; a margin over a different
  reference row would give different d0 and d+.
- Pools differ in seeds per pair (3 against 2), primary units (6 against 7) and GPUs (seed 28 on A5000s). Only
  SimLingo is tested.

## Commands

```bash
export PATH=/opt/miniconda3/bin:$PATH
PYTHONPATH=src python -m pytest -q tests/test_rank_transfer_why.py tests/test_rank_transfer.py
PYTHONPATH=src python scripts/check_sealed_imports.py
nice -n 10 env PYTHONPATH=src python results/h21/rank-transfer-why/run.py   # nice refused here; ran unprioritised
python results/h21/rank-transfer-why/check.py
```
