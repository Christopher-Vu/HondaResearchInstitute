# j42-j44: change-point windows (exploratory, dev, H21b only)

Laptop worker 20261208-172430-21669, 2026-12-08. **No lead.** The three tries score 0.330, 0.283 and 0.316, all
below m23's 0.395. H21b has now been read by 247 tries, so nothing here is a result. H27 was not read.

## Which family, and why

No row in `VARIANTS.md` places a route's window at a change point. The nearest rows keep the fixed window and change
what is read from it:

- m07 and r05 subtract the route's early mean from the window.
- m26 subtracts the whole-route mean.
- m29 uses several fixed window lengths.
- m30 reads the slope over time.
- j16 and j17 read step-size statistics.

So change-point windows are untried, and this batch ran them.

## Method

`docs/research/experiments/f2d-dev-simlingo/j42_changepoint.py`, tests in `tests/test_j42_changepoint.py` (3 tests).

- **Input:** the per-frame file `results/savio/f2d-h21b/pool/frames.npz`, `driving_queries` L8. It holds the last 50
  frames of each route at most, so every window lies inside those 50 frames.
- **Projection, used only to find the change point:** one root-mean-square scale over every valid frame, then
  unwhitened PCA 16. This is j09's projection, which j16 also uses.
- **Change point (j42, j43):** the split t that maximises t (T − t) / T × |mean before − mean after|². T is the number
  of valid frames, and each side keeps at least 5 frames. This is one step of binary segmentation for a shift in the
  mean.
- **Local jump (j44):** the frame where the mean of the 5 frames from it differs most from the mean of the 5 frames
  before it.
- **Window:** 20 frames centred on that frame, shifted to stay inside the valid frames (j42, j44). In j43 the window is
  the whole segment after the split.
- **Grouping:** the mean of the raw L8 frames in the window goes through m03 exactly as m15, m23's window source. That
  is standardise, PCA 32 on all routes, standardised scores, and Ward on the failing routes at cuts 2, 3 and 5,
  continued to 10 distinct axes (A2).
- **Pooling:** `pool_axes.py` in m23's order, the window source first and then whole-route L8. So each try is m23
  with its window replaced.
- **Plumbing check:** with a 50-frame window the script gives m15-source's axes exactly (label-free, printed True).

## Scores (measured, H21b, 593 routes, 174 failing, 100 pairs)

Scoring follows `results/h21/j40/commands.sh`:

- `sprint_score.py`, top-10 mean best Jaccard on CustomObstacles, Wall and PedestriansOnRoad.
- The six decoys.
- 2,000 pair-bootstrap replicates on `results/h21/j18/manifest-pair-fixed.json`, where the pair has its `-sNN` suffix
  stripped.
- The rank-averaged score from `results/h21/rescore-final/score_views.py`.

Brackets are 95% intervals; p is one-sided.

| id | window | top-10 (CustomObstacles / Wall / PedestriansOnRoad) | minus B3-behaviour | minus m23 | minus B3-infraction | rank-averaged, minus B3-behaviour / minus m23 | methods tried |
|---|---|---|---|---|---|---|---|
| j42 | 20 frames centred on the split | 0.330 (0.210 / 0.529 / 0.250); chance 0.124 | +0.178 [+0.012, +0.394], p 0.016 | −0.065 [−0.162, +0.022], p 0.887 | +0.043 [−0.132, +0.276], p 0.311 | 0.244: +0.129 [+0.018, +0.276] / −0.044 [−0.097, +0.014] | 244 + 1 |
| j43 | the segment after the split | 0.283 (0.210 / 0.529 / 0.109); chance 0.122 | +0.130 [+0.002, +0.307], p 0.021 | −0.112 [−0.285, +0.051], p 0.787 | −0.004 [−0.145, +0.190], p 0.428 | 0.195: +0.079 [+0.011, +0.165] / −0.094 [−0.219, +0.003] | 244 + 2 |
| j44 | 20 frames centred on the local jump | 0.316 (0.210 / 0.529 / 0.208); chance 0.126 | +0.164 [+0.020, +0.335], p 0.009 | −0.079 [−0.238, +0.036], p 0.869 | +0.029 [−0.126, +0.222], p 0.351 | 0.233: +0.117 [+0.023, +0.231] / −0.055 [−0.168, +0.021] | 244 + 3 |

Rivals on the same manifest and bootstrap (measured; they equal the recorded H21b values):

| rival | top-10 | rank-averaged |
|---|---|---|
| m23 | 0.395 (0.210 / 0.529 / 0.444) | 0.288 |
| B3-behaviour | 0.152 | 0.116 |
| B3-infraction | 0.287 | 0.252 |

Decoy hits are 0 for all three tries, and recall at Jaccard 0.5 is 0.33.

## Reading

- **Only PedestriansOnRoad moves.** CustomObstacles and Wall equal the whole-route L8 view's values in every row.
- **Each step away from the fixed window lowers PedestriansOnRoad.** It is 0.444 for m23's 50 frames, 0.250 for j42,
  0.208 for j44 and 0.109 for j43, whose segment after the split is a median 23 frames long.
- **What this suggests (inference, not tested):** on this pool, the pedestrian groups need the whole 50-frame run-up.
  The frames around the largest activation shift do not carry them.
- **Change points are not concentrated near the end.** The split lies a median 23 frames before the last frame
  (quartiles 11 and 33), and the local jump a median 24. So the largest shift in L8 is often not the failure itself.
- **Why the batch stopped at 3 of the 5 allowed tries.** The moves left in this family are a wider window or more
  segments. They bring the window back toward m15's 50 frames, so they would be fitting toward m23 itself.
- **No lead, so nothing is frozen.** There is no `protocol.md`, and H27 was not scored.

## Unverified

- **Which axis gives each PedestriansOnRoad value** was not attributed, so whether a change-point axis or a whole-route
  axis supplies it is unknown.
- **Other layers were not tried.** The change point was found on L8 only. The frames file also has L5, L10 and L20.
- **Smoothing was not tried.** The local jump uses raw 5-frame means, and smoothing before detection might move it.
- **j44's stated reason** (audit r30, 2026-12-20, measured; the row is unchanged). The row says the weight
  t (T − t) / T "favours splits near the middle". The statistic equals the drop in within-segment sum of squares from
  the split (the gain ruptures' `Binseg` maximises with `CostL2`; equal to 1.7e-13 on a real route), and under no
  change its expected value is the same at every split. Simulated with T 50 and 16 dimensions, its maximum lands in
  the outer 20% of each side 45.5% of the time against 29.3% for a uniform split. A short late event can still lose
  to a slow drift, because its gain grows with its length: in a toy with a shift in the last 5 frames and an equal
  linear drift, the global split found the event (within 2 frames) in 78% of draws and the local jump in 98%. On H21b, j42's split lies
  at a median 0.54 of the route's valid frames, with 38.8% in the outer 20% of each side.
- **Plumbing and outputs rechecked** (audit r30): the 50-frame window gives m15-source's axes, all three sources and
  their `frames_from_split_to_end` maps reproduce, and the split statistics in the rows reproduce (median 23,
  quartiles 11 and 33; local jump median 24, 10th to 90th percentile 5 to 44; same frame on 33.9% of routes, within
  5 frames on 64.9%).
- **Longer histories were not available.** The local frames file keeps at most 50 frames, so a change point earlier
  in the route could not be found.

## Files

- Axis files are in `axes/`. The sprint reports are `report-<id>.json`.
- The rank-averaged reports are `rankavg-<id>-vs-<rival>.json`.
- Each `axes/j4N-source.json` lists every route's distance from split to end under `frames_from_split_to_end`.
- `summary.py` prints a row; it is a copy of `results/h21/j40/summary.py`.
- `commands.sh` lists every command, in order.
