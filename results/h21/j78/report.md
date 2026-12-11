# j78-j79: self-tuning diffusion maps of failing routes (exploratory, dev, H21b only)

Laptop worker 20261210-221409-32571, 2026-12-10. **No lead.** Neither scored row's rank-averaged difference from m23
has its 95% interval above zero: j78 −0.085 [−0.220, +0.007] and j79 −0.090 [−0.235, +0.004] (both measured). So
there is no `heldout-protocol.md`. The family stopped after 2 of its 5 tries under its stop rule. H21b has now been
read by 281 tries (another worker adds rows from j83 in parallel), so nothing here is a result. H27 was not read.

## Which family, and why

No earlier row uses diffusion maps or a self-tuning kernel. m15 groups failing routes by Ward on Euclidean points,
which uses one distance scale everywhere. So a small, tight group of failing routes next to a large, diffuse cloud is
merged into the cloud before the cuts reach it. A self-tuning Gaussian kernel (Zelnik-Manor and Perona 2004) gives each
route its own scale, sigma_i, the distance to its k-th nearest failing route. The affinity
W_ij = exp(−‖x_i − x_j‖² / (sigma_i sigma_j)) is then near zero between a tight group and the diffuse routes around it.
A random walk on W stays inside such a group for many steps. Diffusion coordinates (Coifman and Lafon 2006), the
walk's right eigenvectors scaled by their eigenvalues to the power t, put the group far from the cloud. Neither paper
is yet checked against the citation ledger.

## Method

The script is `src/discovery/j78_diffusion.py`; tests are in `tests/test_j78_diffusion.py` (5 pass). In the main
test, 8 routes with spread 0.05 sit inside the edge of one of three diffuse clouds of 50 routes (spread 1). In 5 of 5
draws the 8 are exactly one of the first 3 axes, while plain Ward on the same points never reaches Jaccard 0.6 with
them. numpy and scipy only; no dependency was added.

Each route is its valid L8 `driving_queries` frames, one RMS scale and unwhitened PCA 16 (as j71, j74 and j76). A
route's point is the mean of all its valid frames, m15's 50-frame window: m23 W20 and j76's last 10 frames both lost
PedestriansOnRoad, so the window was held at m15's to test the geometry alone. The kernel uses the 174 failing routes
only. The walk is P = D⁻¹W. Its eigenvectors come from D^−1/2 W D^−1/2 with the stationary vector removed. Ward groups
the failing routes on 10 diffusion coordinates at t = 1 with m15's cut schedule. The source is pooled round-robin with
whole-route L8, the source first, so each try is m23 with one change. The recipe was committed (`6a75b61`) before any
H21b output was seen.

- **j78**: the recipe as committed, k = 7 (Zelnik-Manor and Perona's value).
- **j79**: k = 3 (`--k 3`). With k = 7, every member of a group smaller than 8 routes has a scale that reaches outside
  the group, so the kernel cannot isolate it. j78's source held m15's 8-route axis exactly but not its 7-, 4- and
  3-route axes, as that bound predicts. k = 3 lets a group of 4 or more be isolated.

## Label-free checks before each score (measured)

| id | local scale range | eigenvalues 1, 5, 10 | diffusion vs Euclidean distance, Spearman | source sizes | stability, 80% subsamples, median | with Ward's co-membership | m15's 8-, 7-, 4-, 3-route axes in the source |
|---|---|---|---|---|---|---|---|
| j78 | 1.51 to 7.80 | 0.953, 0.703, 0.453 | 0.75 | 166, 8, 155, 11, 90, 38, 27, 74, 16, 23 | 0.89 | 0.55 | 1.00, 0.18, 0.11, 0.13 |
| j79 | 0.55 to 5.05 | 0.979, 0.965, 0.820 | 0.49 | 170, 4, 164, 6, 154, 6, 4, 146, 8, 135 | 0.975 | 0.26 | 1.00, 0.05, 0.03, 0.02 |

At k = 3 the walk has many near-isolated groups (ten eigenvalues of 0.82 or more), and Ward on those coordinates peels a
small group off one large group at each cut, as average linkage did in j51 and j53. Neither source collapses to m15's
grouping (Ward's yardstick is 0.59 against route-mean distance; collapse would be above 0.9). j79's source matched to
j78's at 0.05 to 1.00. Neither pool holds m15's 7- and 4-route axes, which m23 carries into its top 10; j78's pool
holds m15's 8-route axis, j79's does not.

## Scores (measured, H21b, 593 routes, 174 failing)

Scoring is as in `results/h21/j76/commands.sh`: pair manifest with the `-sNN` suffix stripped, 2,000 pair replicates.
Brackets are 95% intervals; p is one-sided. The floor-ratio margin is freeze-rule candidate B, by `floor.py`; it is
descriptive and did not enter any decision.

| id | top-10 (CustomObstacles / Wall / PedestriansOnRoad) | minus B3-behaviour | minus m23 | rank-averaged, minus B3-behaviour / minus m23 | floor ratio; margin over m23 | methods tried |
|---|---|---|---|---|---|---|
| j78 | 0.286 (0.210 / 0.529 / 0.119) | +0.134 [+0.023, +0.299], p 0.008 | −0.108 [−0.273, +0.041], p 0.862 | 0.203: +0.088 [+0.005, +0.190] / −0.085 [−0.220, +0.007] | 1.730; −0.377 [−1.114, +0.227] | 279 + 1 |
| j79 | 0.269 (0.210 / 0.529 / 0.068) | +0.117 [−0.022, +0.278], p 0.059 | −0.125 [−0.316, +0.000], p 0.977 | 0.198: +0.083 [−0.004, +0.183] / −0.090 [−0.235, +0.004] | 1.414; −0.694 [−1.579, +0.183] | 279 + 2 |

The rivals on the same manifest and bootstrap: m23 0.288 rank-averaged (top-10 0.395, units 0.210 / 0.529 / 0.444),
B3-behaviour 0.116, B3-infraction 0.252. Recall at Jaccard 0.5 is 0.33 for both; the decoy hit rate is 0.0 for j78
and 0.3 for j79.

## Reading

- **Diffusion coordinates from a self-tuning kernel do not group failing routes better than m23 on H21b.** j78 is
  above B3-behaviour on both scores with intervals above zero; j79's intervals against B3-behaviour reach below zero.
  Both are below m23 at the point on every score.
- **The loss is again PedestriansOnRoad** (0.119 and 0.068 against 0.444); both rows keep m23's CustomObstacles and
  Wall. This unit carries most of this score's spread (`results/h21/rank-transfer-why/report.md`).
- **The kernel isolates small groups, but not the ones that matter here.** At k = 3 it finds four new groups of 4 to 6
  routes. m15's own small groups match none of them, and the row scores lower than j78.
- **Different groupings, same score**, for the fourth family in a row (j71-j73, j74-j75, j76-j77, now j78-j79). The
  reading from j76's report still fits and is still untested: a new source changes the large axes, while this score
  depends on whether m15's small 7-, 8- and 4-route axes reach the top 10, and every pooled source displaces some.
- **The floor ratio agrees in sign** (both margins negative at the point), but both intervals include zero.

## Not run

k between 3 and 7, a longer diffusion time, Coifman and Lafon's density normalisation (alpha = 1), and a last-frames
window. After two near-identical scores, each would pick a knob that the label-free output does not single out.

## Files and cost

`commands.sh` holds the commands in order (bash). `axes/` holds the sources, pools and rivals; `report-*.json` the
sprint scores; `rankavg-*.json` the rank-averaged scores; `*-labelfree.txt` and `*-score.txt` the printed output.
`match.py`, `summary.py` and `floor.py` are copied from `results/h21/j76/`. The j78 label-free run took 3 s
wall-clock and its score 2 s (measured), on the laptop CPU.
