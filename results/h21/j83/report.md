# j83-j85: log-Euclidean geometry of frame covariances (exploratory, dev, H21b only)

Laptop worker 20261210-221431-14772, 2026-12-10. **No lead.** Both scored rows' rank-averaged differences from m23
have 95% intervals wholly below zero: j83 −0.105 [−0.229, −0.005] and j85 −0.099 [−0.224, −0.001] (both measured).
So there is no `heldout-protocol.md`. j84 ran label-free only and was not scored. The family stopped after 2 scored
tries of 5 under its stop rule. H21b has now been read by 281 tries (279 + 2, before the orchestrator reconciles a
parallel worker), so nothing here is a result. H27 was not read.

## Which family, and why

No earlier row groups routes by their frame covariance. Covariance appeared only as a whitening step (j04), inside a
mixture (j18) and as SFA's difference covariance (j76). Every window-mean or late-mean summary (m15, j76) keeps a
route's first moment. It drops which activation components move together over the route's frames. A covariance
matrix is symmetric positive definite (SPD). The log-Euclidean metric maps it to a flat space by the matrix
logarithm, so Ward can group the matrices like ordinary points.

## Method

The script is `src/discovery/j83_spd.py`; tests are in `tests/test_j83_spd.py` (4 pass). In the main test, 8 of 60
zero-mean routes have components 0 and 1 correlated at 0.9, with the same mean and variances as the white routes. In
5 of 5 draws one of the first 4 axes holds all 8 and at most 2 others. One draw adds 2 routes, so exact recovery is
not claimed. The eigh logarithm matches `scipy.linalg.logm`. numpy and scipy only; no dependency was added.

Each route is its valid L8 `driving_queries` frames, one RMS scale and unwhitened PCA 16 (as j71, j74 and j76). Its
covariance is taken about its own mean, so the route's position (m15's input) does not enter. One eps is added to
every route's diagonal: `shrink` times the mean eigenvalue of the average route covariance over all 593 routes. The
log is V diag(log λ) Vᵀ. The tangent coordinates are its 136 upper-triangle entries, with off-diagonals times √2.
Ward groups the 174 failing routes with m15's cut schedule. The source is pooled round-robin with whole-route L8,
the source first, so each try is m23 with one change. Window 20 and shrink 0.1 were committed (`f17afec`) before any
H21b output was seen.

- **j83**: the recipe as committed. The last 20 valid frames (5 s, the same count for every route); shrink 0.1.
- **j84** (label-free only): shrink 0.01. j83's eps sat above 66.8% of the route eigenvalues. Its grouping matched
  j83's at 0.80 to 1.00, so scoring it would re-read j83. It is not scored and not counted.
- **j85**: all valid frames (21 to 50) instead of the last 20. A label-free check (`diag.py`) showed that a
  20-frame covariance reads the window as much as the route. On the 160 failing routes with at least 40 frames, the
  window before the last 20 and the last 20 give pairwise distances with Spearman 0.35 only. Ward axes from the two
  windows match at 0.22 to 0.80. 95.6% of routes have all 50 frames. Over the whole run, frame count has Spearman
  −0.17 with log det and −0.02 with the first tangent direction, so a longer window adds little length confound.

## Label-free checks before each score (measured)

| id | eps; eigenvalues below eps | tangent variance: identity / off-diagonal | Spearman with m15's point distance | source sizes | stability, 80% subsamples, median | with Ward's co-membership | m15's 7-, 8-, 4-route axes matched |
|---|---|---|---|---|---|---|---|
| j83 | 0.123; 66.8% | 0.08 / 0.79 | 0.09 | 115, 59, 71, 44, 45, 38, 26, 21, 29, 15 | 1.00 | 0.16 | 0.24, 0.18, 0.14 |
| j84 | 0.012; 39.2% | 0.11 / 0.77 | 0.22 | 114, 60, 73, 41, 47, 40, 26, 20, 29, 12 | 0.90 | 0.18 | 0.24, 0.20, 0.14 |
| j85 | 0.196; 60.2% | 0.13 / 0.73 | 0.23 | 113, 61, 68, 45, 35, 35, 33, 10, 47, 14 | 0.84 | 0.13 | 0.20, 0.23, 0.11 |

The subsample stability is weak evidence for this family. Each route's point is fixed, and only eps moves with the
subsample, so the check tests Ward's sensitivity to which routes are present, not frame noise. The time-split check
above is the frame-noise test. No source collapses to m15's grouping. j85's source matched j83's at 0.17 to 0.97.
No pool holds m23's m15 axes of 7, 8 and 4 routes (best match 0.09 to 0.25).

## Scores (measured, H21b, 593 routes, 174 failing)

Scoring is as in `results/h21/j76/commands.sh`: pair manifest with the `-sNN` suffix stripped, 2,000 pair replicates.
Brackets are 95% intervals; p is one-sided. The floor-ratio margin is freeze-rule candidate B, by `floor.py`. It is
descriptive and did not enter any decision.

| id | top-10 (CustomObstacles / Wall / PedestriansOnRoad) | minus B3-behaviour | minus m23 | rank-averaged, minus B3-behaviour / minus m23 | floor ratio; margin over m23 | methods tried |
|---|---|---|---|---|---|---|
| j83 | 0.281 (0.210 / 0.529 / 0.104) | +0.129 [+0.004, +0.294], p 0.018 | −0.113 [−0.290, +0.013], p 0.939 | 0.183: +0.067 [+0.012, +0.141] / −0.105 [−0.229, −0.005] | 1.432; −0.675 [−1.418, +0.118] | 279 + 1 |
| j85 | 0.291 (0.215 / 0.529 / 0.128) | +0.139 [+0.007, +0.307], p 0.015 | −0.104 [−0.269, +0.020], p 0.917 | 0.189: +0.074 [+0.013, +0.148] / −0.099 [−0.224, −0.001] | 1.340; −0.767 [−1.483, +0.055] | 279 + 2 |

The rivals use the same manifest and bootstrap. m23 scores 0.288 rank-averaged (top-10 0.395; 0.210 / 0.529 / 0.444).
B3-behaviour scores 0.116 (top-10 0.152) and B3-infraction 0.252 (top-10 0.287). Recall at Jaccard 0.5 is 0.33 for
both rows, and the decoy hit rate is 0.0 for both.

## Reading

- **Covariance geometry does not group failing routes better than m23 on H21b.** Both rows are above B3-behaviour on
  both scores, with intervals above zero. Both are below m23 on every score. On the rank-averaged score, both
  intervals are wholly below zero.
- **The loss is again PedestriansOnRoad** (0.104 and 0.128 against m23's 0.444). Wall stays at 0.529 and
  CustomObstacles near 0.210, as in j71 to j77.
- **Different groupings, same score, for the fourth family in a row.** j83 and j85 group routes partly differently
  (0.17 to 0.97), and both differ from m15 (co-membership 0.16 and 0.13). Yet their scores differ by 0.006. A
  plausible reading, not tested: the score depends on whether m15's small 7-, 8- and 4-route axes reach the pooled
  top 10, and every pooled source pushes them out.
- **A 20-frame covariance is only partly a property of the route** (time-split Spearman 0.35). A longer window did not
  change the score.

## Not run

- Correlation matrices instead of covariance, which would drop per-component variance and keep only co-variation.
- A whitened basis, another eps, or another PCA width.
- After two scores that the label-free output does not separate, each of these would pick a knob after reading them.

## Files and cost

- `commands.sh` lists the commands in order (bash).
- `axes/` holds the sources, pools and rivals.
- `report-*.json` hold the sprint scores and `rankavg-*.json` the rank-averaged scores.
- `*-labelfree.txt` and `*-score.txt` hold the printed output.
- `diag.py` and `diag-shrink0.1.txt` hold the time-split check.
- `match.py`, `summary.py` and `floor.py` are copied from `results/h21/j76/`.
- The j83 label-free run took 3 s of wall-clock time and its score took 2 s (measured).
