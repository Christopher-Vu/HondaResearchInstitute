# H27 sensitivity to the window W and the top-k (protocol)

**Post hoc, descriptive.** Written 2026-12-13 by laptop worker 20261213-110025-22695 (standing backlog item 4,
robustness analysis D17), and committed before `run.py` exists or any number below is computed. It changes no
locked reading: H27 stays `no_conclusion` (`results/h27/report.md`) whatever the grid shows. Nothing here chooses or
tunes a method or a setting, `VARIANTS.md` is unchanged, and the count of methods tried does not move. Dev data only;
nothing reads `gaps/sealed/` or any UniAD file.

## Question

H27's locked read is m23's ratio to the random-group floor on fresh SimLingo seeds 27 and 28: 1.27, between the bars
(held at 1.7 or above, fell at 1.2 or below), so `no_conclusion`. That ratio was read at two settings the search
fixed: the approach window **W = 50** frames and the axis budget **k = 10** (the top-k a row is scored on). Does the
`no_conclusion` depend on those two settings? `results/h21/robust-h21b/` asked the same of H21b; this asks it of H27.

## Already seen before this protocol (disclosure)

- H27's locked and three-seed reads: `results/h27/read.json`, `read3.json`, `report.md` (m23 1.27 two-seed, 2.78
  three-seed; floors 0.0985 and 0.0844; every row's score and ratio at W 50, k 10).
- `results/h21/robust-h21b/report.md`: on H21b, with the sprint scorer (three named gaps, top-10 mean best), m23
  scores 0.395 at W 50, 0.308 at W 20, 0.343 at M 5 and 0.395 at M 15. Not the metric used here.
- `results/h21/floor-ratio-ci/report.md`: the fixed-axes pair-bootstrap interval of H27's ratios at W 50, k 10
  (m23 1.27, median 1.08 [0.80, 1.41]).
- `research/findings.md`, including the one-line summary of `results/h21/metric-admission-sensitivity/`: m23's
  H21b-to-H27 drop keeps its sign in every one-factor cell. That study scored a horizon of 5 on fixed axes with a
  floor of 10 random axes cut to 5. Its per-cell H27 numbers were **not** read.
- Data layout only, no outcome: `frames.npz` stores 27 to 50 frames per route (H27 two-seed pool), at
  driving-queries layers 5, 8, 10 and 20 only. `cache-w50.npz` differs from `cache.npz` only in the driving-queries
  window slot; the all-tokens window slot is the same in both.
- Not seen: any H27 or H21b score, floor or ratio under `read.py`'s metric at W 20 or at k 5 or 15.

## Pools

| Pool | Role | Routes and outcomes | Recorded axes | Inputs for refits |
|---|---|---|---|---|
| H27 two-seed (27 + 28) | the locked read | `results/savio/f2d-h27/res/` | `results/h27/axes/` | `results/savio/f2d-h27/pooled/` |
| H27 three-seed (27 + 28 + 29) | descriptive | `results/savio/f2d-h27/res3/` | `results/h27/axes3/` | `results/savio/f2d-h27/pooled3/` |
| H21b (24 + 25 + 26) | in-sample reference for Rule B only, m23 only | `results/h21/h21b/` | `results/h21/h21b/axes/` | `results/savio/f2d-h21b/pooled/` |

Pairs are resampled on the manifest `pair` with the `-sNN` suffix stripped (`score_views.pair_key`, prereg A1).

## Grid

- **W in {20, 50}.** 50 is locked; 20 is robust-h21b's neighbour. robust-h21b's other neighbour, W = 100, cannot be
  computed: `frames.npz` stores at most 50 frames per route, so a last-100 window would repeat W = 50. It is reported
  as not run.
- **k in {5, 10, 15}.** 10 is locked; 5 and 15 are robust-h21b's neighbours.
- **The full cross, 6 cells per pool.** robust-h21b changed one setting at a time (W 20 / k 10, W 50 / k 5,
  W 50 / k 15). The two corners W 20 / k 5 and W 20 / k 15 cost nothing more and are added. All five cells other
  than W 50 / k 10 count in the rule below.

### What W changes

The driving-queries window slot (cache index 1) at the stored layers 5, 8, 10 and 20 becomes the mean of the last W
stored frames, NaN frames skipped (`results/h21/robust-h21b/pool_inputs.py window`, unchanged). The rows that read
that slot are refit on the W cache with the lines of `docs/research/experiments/h27-fresh-seeds/axes.sh`, unchanged:
m15-source (so m23), m39-source (so m40) and query-mean. Every other row does not read that slot and keeps its
recorded axes at both W values: route-L8 and route-L20 (route slot), B3-behaviour and B3-infraction (`cache.npz`),
j09 (the stored frame sequence, not a window mean), and img-mean-allseq (the all-tokens window slot, which the
50-frame rebuild does not touch and `frames.npz` cannot rebuild).

### What k changes

- **Row score.** The rank-averaged best match is the mean over k' = 1..k of the best Jaccard among the row's first k'
  distinct axes, over a row's first k distinct axes; a row with fewer than k axes carries its last best match to k
  (`score_views.py` with its axis budget set to k). The top-k best match is reported beside it.
- **m23 and m40.** Their lists are `pool_axes.py`'s round-robin with the cap set to k
  (`pool_inputs.py round-robin --cap k`). At k = 5 this is the first 5 of the 10-axis list.
- **Every other row** emits at most 10 axes (`cache_methods.py` cuts at 10; B3-infraction has 7). At k = 15 it keeps
  them and carries its best match to 15. So at k = 15 only m23 and m40 can gain axes, which favours them.
- **Floor.** Null 2 of `results/h21/chance-floor/chance.py` at budget k: k disjoint random axes of s failing routes,
  over the sizes of `chance.floor_sizes(n)` with k * s <= n, rank-averaged over k, 2,000 draws, seed 0, best-size
  mean. At k = 10 this is the locked floor. It is not metric-admission-sensitivity's horizon-5 floor, which cut 10
  random axes to 5.
- **How.** `run.py` sets the axis budget in `score_views`, `chance` and `floor-ratio-ci/run.py` for the length of
  one cell and restores it afterwards. None of those files is edited.

## Statistic, per pool, cell and row

- **Ratio** = rank-averaged score on the pool's primary units / floor at the same k, exactly as `read.py` defines
  both. Units do not depend on W or k (`units_rule` reads outcomes only), so `untested` cannot trigger.
- **m23 minus B3-behaviour**, the locked read's interval: 2,000-draw pair bootstrap, seed 0, 95% percentile
  (`score_views.contrast`, as in `read.json`).
- **Ratio interval:** `results/h21/floor-ratio-ci/` Part 1, unchanged except the budget: axes fixed, floor recomputed
  in every draw over the failing routes present, inner stream `default_rng((1, b))`, 2,000 draws. Point, bootstrap
  median, and 2.5th to 97.5th percentile. That report found this interval biased low (median below the point), so
  the median is printed next to it.
- **In-sample reference (m23 only):** m23's ratio on the full H21b pool at the same cell, by the same computation.
  At W 20 H21b's m15-source is refit on its own W 20 cache; route-L8 keeps its recorded axes. At W 50 / k 10 it must
  give 0.1900 / 0.0901 = 2.11.

## Reproduction gate (before any other cell is read)

`test_run.py` runs `run.py`'s cell function at W 50 / k 10 on recorded axes. On the two-seed pool it must equal
`results/h27/read.json`, and on the three-seed pool `read3.json`: routes, failing, primary units, the floor's best-size
mean, and every row's rank-averaged score, top-10 score, ratio, and minus-B3-behaviour delta and interval, each to
within 1e-12. Also:
- the W 50 rebuild from `frames.npz` equals `cache-w50.npz` (driving queries) byte for byte, on all three pools;
- m15-source, m39-source and query-mean refit on `cache-w50.npz` equal the recorded axes (two- and three-seed);
  H21b's m15-source refit equals its recorded axes;
- the round-robin at cap 10 equals the recorded `m23.json` and `m40.json`.

If any of these fails, the run stops and the mismatch is reported; no grid number is read.

## How it will be read (decided now)

Only m23 on the two-seed pool, the locked decision row and pool, enters the answer.

- **Rule A, the locked bars as written.** m23's ratio at the cell goes through `read.py`'s `decide()`: `held` at
  1.7 or above, `fell` at 1.2 or below, else `no_conclusion`.
- **Rule B, the bars re-derived per cell the way the protocol derived them.** `held` at 0.8 x m23's in-sample H21b
  ratio at the same cell; `fell` at 1.2, unchanged. Rule B exists because k and W move every ratio, the in-sample
  one included, so a fixed 1.7 can be crossed without any change relative to the in-sample level.
- **Answer.**
  - **"The read does not depend on W or k"** if all five non-locked cells read `no_conclusion` under both rules.
  - **"The read depends on W or k"** if at least one non-locked cell reads `held` or `fell` under both rules. The
    report names the cells and the direction.
  - **"It depends only through the bar"** if some cell flips under exactly one rule and none flips under both.
- Every cell's distance to its nearest bar is printed. A flip by 0.01 is still a flip under this rule.
- The intervals are context only and do not enter the rule. The three-seed pool, the other rows and the in-sample
  rows are descriptive.

## Limits, known now

- One model (SimLingo) and one fresh two-seed pool; the three-seed read is descriptive.
- Two W values only: W = 100 cannot be computed, and nothing shorter than 20 is in robust-h21b's grid.
- At k = 15 only m23 and m40 gain axes; j09 and img-mean-allseq do not vary with W.
- The ratio intervals hold axes fixed, so they omit fit noise, and they are biased low.
- The cells are not independent tests and there is no multiplicity correction.

## Outputs

`run.py`, `test_run.py`, `results.json`, `run.log`, `report.md`. Commands:

    PYTHONPATH=src /opt/miniconda3/bin/python -m pytest -q results/h21/h27-window-topk/test_run.py
    PYTHONPATH=src /opt/miniconda3/bin/python results/h21/h27-window-topk/run.py
