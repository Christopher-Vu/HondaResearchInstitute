# j76-j77: slow feature analysis of failing routes (exploratory, dev, H21b only)

Laptop worker 20261210-165627-13961, 2026-12-10. **No lead.** Neither scored row's rank-averaged difference from m23
has its 95% interval above zero: j76 −0.103 [−0.236, +0.013] and j77 −0.104 [−0.239, +0.007] (both measured). So
there is no `heldout-protocol.md`. The family stopped after 2 of its 5 tries under its stop rule. H21b has now been
read by 279 tries, so nothing here is a result. H27 was not read.

## Which family, and why

No earlier row uses slow feature analysis (SFA). The earlier temporal families model linear dynamics (DMD j56),
recurring windows (motifs j71), change points (j42), path signatures (j62), warped distances (DTW j53) and a
routes x frames x components tensor (CP j74). Linear SFA finds the directions in activation space that change most
slowly from frame to frame. A slow feature has unit variance over all frames but small frame-to-frame change, so a
route's level on it is a state the route holds. A window mean mixes that state with fast noise.

## Method

The script is `src/discovery/j76_sfa.py`; tests are in `tests/test_j76_sfa.py` (3 pass). In the main test, a slow drift
is planted in 8 of 60 white-noise routes. In 5 of 5 draws it is the slowest feature (pattern cosine above 0.9), and
the 8 carriers are exactly one of the first 4 axes. SFA is numpy only; no dependency was added.

Each route is its valid L8 `driving_queries` frames, one RMS scale and unwhitened PCA 16 (as j71 and j74). The frames
are centred and whitened on all 593 routes. The slow features are the eigenvectors of the covariance of
consecutive-frame differences with the smallest eigenvalues. A failing route's summary is its mean on the slowest
features over its last 10 valid frames (2.5 s). Ward groups the 174 failing routes' summaries with m15's cut schedule.
The source is pooled round-robin with whole-route L8, the source first, so each try is m23 with one change. The
recipe was committed (`3a9ea23`) before any H21b output was seen.

- **j76**: the recipe as committed, 5 slow features.
- **j77**: 13 slow features (`--features 13`). j76's slowness spectrum has no gap after feature 5; its first clear
  gap is after feature 13 (0.249, then 0.485).

## Label-free checks before each score (measured)

Slowness is the mean squared frame difference per unit variance; white noise sits at 2.

| id | slowness of kept features | PCA component carrying each | source sizes | stability, 80% subsamples, median | with Ward's co-membership | best-match Jaccard to m15's axes |
|---|---|---|---|---|---|---|
| j76 | 0.017 to 0.076 | 0, 1, 0, 0, 0 | 135, 39, 76, 59, 51, 44, 25, 15, 26, 13 | 0.91 | 0.18 | 0.10 to 0.77 |
| j77 | 0.017 to 0.249 | 0, 1, 0, 0, 0, 3, 6, 5, 7, 4, 15, 10, 7 | 138, 36, 120, 18, 53, 41, 26, 19, 17, 43 | 0.82 | 0.15 | 0.12 to 0.75 |

No slow feature tracks the clock: the Spearman with frames before the end is between −0.13 and +0.13 for all 13.
Neither source collapses to m15's grouping. j77's source matched to j76's at 0.34 to 0.96. Neither pool holds m23's
m15 axes of 7, 8 and 4 routes (best match 0.03 to 0.44).

## Scores (measured, H21b, 593 routes, 174 failing)

Scoring is as in `results/h21/j74/commands.sh`: pair manifest with the `-sNN` suffix stripped, 2,000 pair replicates.
Brackets are 95% intervals; p is one-sided. The floor-ratio margin is freeze-rule candidate B, by `floor.py`; it is
descriptive and did not enter any decision.

| id | top-10 (CustomObstacles / Wall / PedestriansOnRoad) | minus B3-behaviour | minus m23 | rank-averaged, minus B3-behaviour / minus m23 | floor ratio; margin over m23 | methods tried |
|---|---|---|---|---|---|---|
| j76 | 0.300 (0.295 / 0.529 / 0.076) | +0.148 [+0.027, +0.306], p 0.004 | −0.094 [−0.269, +0.048], p 0.817 | 0.186: +0.070 [+0.020, +0.144] / −0.103 [−0.236, +0.013] | 1.354; −0.753 [−1.529, +0.080] | 277 + 1 |
| j77 | 0.275 (0.227 / 0.529 / 0.068) | +0.123 [+0.006, +0.287], p 0.017 | −0.120 [−0.302, +0.031], p 0.864 | 0.184: +0.068 [+0.012, +0.156] / −0.104 [−0.239, +0.007] | 1.425; −0.682 [−1.435, +0.066] | 277 + 2 |

The rivals on the same manifest and bootstrap: m23 0.288 rank-averaged (top-10 0.395, units 0.210 / 0.529 / 0.444),
B3-behaviour 0.116, B3-infraction 0.252. Recall at Jaccard 0.5 is 0.33 for both; the decoy hit rate is 0.0 for both.

## Reading

- **Slow-feature levels do not group failing routes better than m23 on H21b.** Both rows are above B3-behaviour on
  both scores with intervals above zero, and below m23 at the point on every score.
- **The loss is again PedestriansOnRoad** (0.076 and 0.068 against 0.444). This unit carries most of this score's
  spread (`results/h21/rank-transfer-why/report.md`). j76 is the first row in the last four families to raise
  CustomObstacles above m23 (0.295 against 0.210), but this does not make up the loss.
- **Different groupings, same score.** j76 and j77 group the routes differently, yet their scores differ by 0.002.
  The same happened in j71-j73 and j74-j75. A plausible reading (not tested): the source changes the large axes,
  while the score depends on whether m15's small 7-, 8- and 4-route axes reach the top 10, and every pooled source
  displaces them.
- **The floor ratio agrees in sign** (both margins negative at the point), but both intervals include zero.

## Not run

- The drift summary (last frame minus first; `--summary drift` in the script). The task named it as a candidate,
  but after two near-identical scores it would be a knob picked after reading them.
- Slow features fitted on failing routes only, nonlinear (quadratic) SFA, and a longer or shorter late window.

## Files and cost

`commands.sh` holds the commands in order (bash). `axes/` holds the sources, pools and rivals; `report-*.json` the
sprint scores; `rankavg-*.json` the rank-averaged scores; `*-labelfree.txt` and `*-score.txt` the printed output.
`match.py`, `summary.py` and `floor.py` are copied from `results/h21/j74/`. The j76 label-free run took 6 s
wall-clock and its score 6 s (measured).
