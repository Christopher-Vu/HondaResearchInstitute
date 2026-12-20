# j40-j41: NMF of window activations, routes grouped by dominant atom (exploratory, dev, H21b only)

Laptop worker 20261208-143903-32478, 2026-12-08. **No lead.** Both tries score 0.269, below m23's 0.395, and level
with B3-infraction. H21b has now been read by 244 tries, so nothing here is a result. H27 was not read.

## Which family, and why

The brief named three families in order. All three already appear in `VARIANTS.md`:

- Sparse dictionary learning: v1, m01, m14 and j22. j22 trained a dictionary on frames and grouped its codes with Ward.
- Density clustering with HDBSCAN: planned in m03, run as j15.
- Spectral clustering on a k-nearest-neighbour graph: m12, through `SpectralClustering(affinity="nearest_neighbors")`.

Non-negative matrix factorisation (NMF) appears nowhere in the log. No row assigns each route to one dominant atom
either: B7 and m01 read overlapping fire sets of autoencoder latents, and j22 used Ward on its codes. So this batch ran
NMF with dominant-atom grouping, which is the only untried part of the first family.

## Method

`docs/research/experiments/f2d-dev-simlingo/j40_nmf.py`, tests in `tests/test_j40_nmf.py` (3 tests).

- **Input:** m15's input. It is `driving_queries` L8, the mean of the last 50 frames, standardised. PCA 32 is fitted on
  all routes and the scores are standardised.
- **Making the data non-negative:** NMF needs non-negative data. Each score is split into its positive part and its
  negative part, which gives 64 columns.
- **Fit:** sklearn NMF (`nndsvda` start, `random_state` 0, at most 5,000 iterations) is fitted on all 593 routes. It
  never sees pass or fail.
- **Grouping:** each atom is scaled to unit length. A route's dominant atom is its largest rescaled loading. An axis is
  the failing routes that share a dominant atom.
- **Pooling:** the axes are pooled by `pool_axes.py` with whole-route L8 first, as in the other j rows.
- **j40:** K = 2, 3 and 5 atoms, then 6, 7 and so on until there are 10 distinct axes (amendment A2).
- **j41:** one change from j40. A single fit with K = 10, so each atom is one axis slot. The reason came from j40's own
  outputs, with no key read (`diag/j40-diagnostic.json`). At K of 6 or fewer, every group of failing routes had at
  least 5 routes, and most had 20 or more. m15's small window groups (7, 8, 4 and 3 routes) had no counterpart, with a
  best-match Jaccard of 0.12 to 0.27.

## Scores (measured, H21b, 593 routes, 174 failing, 100 pairs)

Scoring follows `results/h21/j28/report.md`:

- `sprint_score.py`, top-10 mean best Jaccard on CustomObstacles, Wall and PedestriansOnRoad.
- The six decoys.
- 2,000 pair-bootstrap replicates on `results/h21/j18/manifest-pair-fixed.json`, where the pair has its `-sNN` suffix
  stripped.
- The rank-averaged score from `results/h21/rescore-final/score_views.py`.

Brackets are 95% intervals; p is one-sided.

| id | top-10 (CustomObstacles / Wall / PedestriansOnRoad) | minus B3-behaviour | minus m23 | minus B3-infraction | rank-averaged, minus B3-behaviour / minus m23 | methods tried |
|---|---|---|---|---|---|---|
| j40 | 0.269 (0.210 / 0.529 / 0.068); chance 0.124 | +0.117 [−0.009, +0.280], p 0.038 | −0.125 [−0.315, +0.012], p 0.929 | −0.018 [−0.167, +0.161], p 0.546 | 0.201: +0.085 [+0.007, +0.187] / −0.087 [−0.227, +0.011] | 242 + 1 |
| j41 | 0.269 (0.210 / 0.529 / 0.068); chance 0.126 | +0.117 [−0.005, +0.278], p 0.033 | −0.125 [−0.314, +0.014], p 0.948 | −0.018 [−0.159, +0.160], p 0.534 | 0.196: +0.080 [+0.012, +0.166] / −0.092 [−0.236, +0.016] | 242 + 2 |

Rivals on the same manifest and bootstrap (measured; they equal the recorded H21b values):

| rival | top-10 | rank-averaged |
|---|---|---|
| m23 | 0.395 (0.210 / 0.529 / 0.444) | 0.288 |
| B3-behaviour | 0.152 | 0.116 |
| B3-infraction | 0.287 | 0.252 |

Decoy hits are 0 for both tries, and recall at Jaccard 0.5 is 0.33.

## Reading

- **The NMF source adds nothing on any gap.** CustomObstacles and Wall are the whole-route L8 view's own values.
  PedestriansOnRoad is 0.068, close to the failing-only chance of 0.12. m23's window view reaches 0.444 there.
- **More atoms did not help.** After j41's score, a check on the axis files only (`diag/j41-diagnostic.json`) looked at
  j41's atoms. They match m15's small window groups better than j40's did: 0.57 for the 8-route group, 0.50 for the
  4-route group and 0.91 for the 20-route group. The gap scores still did not move.
- **What splits first is speed.** At K 2, the larger group's mean route speed is 7.95, against 3.25 for the other
  failing routes. B3-behaviour already reads speed.
- **Why the batch stopped at 2 of the 5 allowed tries.** A third change would have to steer the atoms toward m15's
  groups. j34's reading already called that fitting to m23's axes.
- **No lead, so nothing is frozen.** There is no `protocol.md`, and there is nothing for H27.

## Unverified

- **j41's fit did not converge.** NMF reached its 5,000-iteration cap at K 10 (sklearn ConvergenceWarning). A fully
  converged fit might give different atoms. This was not run.
- **Random starts were not tried.** The fit is deterministic for a given seed: the `nndsvda` start and coordinate
  descent without shuffling. A seed rerun does not give the same axes, though (corrected by audit r30, 2026-12-20,
  measured): the seed drives PCA's randomized solver and the randomized SVD inside `nndsvda`. With `--seed 1` or
  `--seed 2`, at most one failing route changes atom at K 2, 3 and 5 (adjusted Rand 0.98 or more), but j41's K 10
  partition moves (adjusted Rand 0.45 to 0.71 with only the NMF seed changed). Neither rerun was scored.
- **What "relative reconstruction error" means** (audit r30): `diag/j40_diag.py` reports the share of the squared
  norm left, ‖X − WH‖² / ‖X‖² (0.646 at K 2, 0.521 at K 8, 0.455 at K 12, which j41's row rounds to 0.65, 0.52 and
  0.46). sklearn's `reconstruction_err_` is the unsquared norm (about 0.80, 0.72 and 0.67 of ‖X‖).
- **Other inputs were not tried.** NMF on the raw 896 units (no PCA), or on the failing routes only, may group routes
  differently.
- **Unknown which axis gives PedestriansOnRoad 0.068.** Both pooled rows give exactly 0.068. Whether that axis is
  whole-route L8's or an NMF axis was not attributed.

## Files

- Axis files are in `axes/`. The sprint reports are `report-<id>.json`.
- The rank-averaged reports are `rankavg-<id>-vs-<rival>.json`.
- The label-free diagnostics are in `diag/`.
- `summary.py` prints a row.
- `commands.sh` lists every command, in order.
