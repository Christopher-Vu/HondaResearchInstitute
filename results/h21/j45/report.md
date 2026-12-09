# j45-j47: sparse subspace clustering (exploratory, dev, H21b only)

Laptop worker 20261208-225137-10787, 2026-12-08. **No lead.** The three tries score 0.281, 0.347 and 0.269, all
below m23's 0.395, and no interval of the difference from m23 is above zero. H21b has now been read by 250 tries, so
nothing here is a result. H27 was not read, and there is no `protocol.md`.

## Which family, and why

No row in `VARIANTS.md` groups routes by the subspace they lie on. Every grouping so far works in one of three ways:

- **By distance or density.** Ward, average and complete linkage; k-means co-association (j28, j34); HDBSCAN (j15);
  Gaussian mixtures (m49, j18, j12); HMM states (j09).
- **By parts.** NMF (j40, j41); dictionaries (j22, B7).
- **By a learned embedding.** j20 and j26.

Sparse subspace clustering (Elhamifar and Vidal 2013, IEEE TPAMI 35:2765-2781; the citation has not been checked
against the ledger) writes each failing route as a sparse combination of the other failing routes. Routes that
rebuild each other are then grouped, however far apart they lie along a shared direction. The nearest rows differ as
follows:

- **m12 spectral** also uses spectral clustering, but its graph links routes that are near each other
  (k-nearest-neighbour affinity).
- **j13** fits a local subspace, but only to subtract it from a residual. It groups nothing by subspace.
- **j40-j41 NMF** fits shared non-negative atoms to all routes and groups each route by its largest atom. Here the
  failing routes themselves are the dictionary, with signed weights.

## Method

The script is `docs/research/experiments/f2d-dev-simlingo/j45_ssc.py`. Its tests are in `tests/test_j45_ssc.py`
(3 tests). On a toy with two lines through the origin, the method recovers both lines exactly, and Ward mixes them.

- **Input:** m15's input exactly. That is `results/savio/f2d-h21b/pool/cache-w50.npz`, `driving_queries` L8, the
  50-frame window mean, standardised, then PCA 32 on all routes. j45 also standardises the scores, as m15 does.
  j46 and j47 leave them unwhitened.
- **Self-expression:** each failing route is scaled to unit length and rebuilt by a Lasso from the other 173 failing
  routes. The Lasso has no intercept. Its penalty is 1/ratio of the value that sets every weight to zero for that
  route. The ratio is 20 in j45 and j46 (Elhamifar and Vidal's value) and 10 in j47.
- **Graph and groups:** each weight column is scaled by its largest value, and the affinity is |C| + |C|^T. Spectral
  clustering on that affinity (`random_state` 0) gives k = 2, 3 and 5, then 6, 7 and so on until there are 10
  distinct axes (A2). Within a k, the largest group comes first. The cut schedule is
  `cache_methods.axes_from_partitions`, which was split out of `axes_from` unchanged. The other tests still pass, and
  the plumbing check below still prints True.
- **Pooling:** `pool_axes.py` in m23's order, the subspace source first and then whole-route L8. So each try is m23
  with its window grouping replaced.
- **Plumbing check:** Ward on the same input gives m15-source's axes exactly (label-free, printed True).

## Scores (measured, H21b, 593 routes, 174 failing, 100 pairs)

Scoring is the same as in `results/h21/j42/`:

- `sprint_score.py`, top-10 mean best Jaccard on CustomObstacles, Wall and PedestriansOnRoad.
- The six decoys.
- 2,000 pair-bootstrap replicates on `results/h21/j18/manifest-pair-fixed.json`, where each pair has its `-sNN`
  suffix stripped.
- The rank-averaged score from `results/h21/rescore-final/score_views.py`.

Brackets are 95% intervals, and p is one-sided.

| id | change | top-10 (CustomObstacles / Wall / PedestriansOnRoad) | minus B3-behaviour | minus m23 | minus B3-infraction | rank-averaged, minus B3-behaviour / minus m23 | methods tried |
|---|---|---|---|---|---|---|---|
| j45 | SSC on m15's whitened input, ratio 20 | 0.281 (0.210 / 0.529 / 0.103); chance 0.119; decoy hit rate 0.1 | +0.129 [−0.016, +0.287], p 0.047 | −0.114 [−0.316, +0.044], p 0.828 | −0.006 [−0.168, +0.180], p 0.495 | 0.201: +0.085 [−0.002, +0.186] / −0.088 [−0.234, +0.024] | 247 + 1 |
| j46 | unwhitened input | 0.347 (0.179 / 0.529 / 0.333); chance 0.121 | +0.195 [+0.038, +0.446], p 0.005 | −0.048 [−0.128, +0.096], p 0.733 | +0.060 [−0.097, +0.329], p 0.214 | 0.195: +0.080 [+0.019, +0.168] / −0.093 [−0.217, +0.027] | 247 + 2 |
| j47 | unwhitened, ratio 10 | 0.269 (0.210 / 0.529 / 0.068); chance 0.122 | +0.117 [+0.019, +0.287], p 0.011 | −0.125 [−0.300, +0.058], p 0.858 | −0.018 [−0.137, +0.174], p 0.476 | 0.203: +0.087 [+0.017, +0.195] / −0.085 [−0.222, +0.037] | 247 + 3 |

These are the rivals on the same manifest and bootstrap (measured). They equal the recorded H21b values.

| rival | top-10 | rank-averaged |
|---|---|---|
| m23 | 0.395 (0.210 / 0.529 / 0.444) | 0.288 |
| B3-behaviour | 0.152 | 0.116 |
| B3-infraction | 0.287 | 0.252 |

Recall at Jaccard 0.5 is 0.33 for all three tries. Decoy hits are 0, except j45 at 0.1.

## How each try was chosen

Each row was committed before its score (`f1f48e9`, `6f1c6b2`, `9271a22`).

- **j46.** A label-free check after j45's score (`diag/graph-diag.json`) shows the problem. Nine principal components
  hold 80% of the window variance, but m15's input gives all 32 components unit variance. Then a route is rebuilt
  from a median of 14 others. In unwhitened units it takes 7, both on the raw 896 units and on unwhitened PCA 32. A
  subspace method needs few neighbours from the route's own subspace. j25 and j26 found the same scaling pitfall.
- **j47.** From j45 to j46, the weights per route halved (14 to 7) and PedestriansOnRoad rose from 0.103 to 0.333.
  So j47 took one more step toward a sparser graph. Ratio 5 was checked label-free first and rejected: it leaves a
  median of 2 weights per route, which is close to a nearest-neighbour graph (m12's method). Ratio 10 leaves 4.

## Reading

- **Wall never moves.** It is 0.529 in every row, the whole-route L8 view's value.
- **CustomObstacles moves once, through pooling.** In j46 it falls to 0.179. j46's 137-route first axis overlaps
  whole-route L8's 116-route axis at Jaccard 0.82, so `pool_axes.py` skips that axis.
- **PedestriansOnRoad is not monotone in sparsity.** It is 0.103 with 14 weights per route, 0.333 with 7 and 0.068
  with 4. One step in either direction from j46 loses the gain, so j46 sits on a narrow peak. With 250 tries on this
  pool, a single peak like this is what selection noise looks like.
- **Why the batch stopped at 3 of the 5 allowed tries.** The moves left are other penalty ratios and pooling orders.
  Both would tune one knob around j46 by its score.

## Unverified

- **Spectral seeds.** Whether j46's 0.333 holds under other spectral-clustering `random_state` values was not run.
- **Affine subspaces.** Affine SSC adds a constraint that the weights sum to one. It was not tried, so routes are
  modelled on subspaces through the pool mean only.
- **Other layers.** Only L8 was tried.

## Files

- `axes/` holds the axis files. `j4N-source.json` is the subspace source, and it records `nonzero_per_route`.
- `report-<id>.json` are the sprint reports. `rankavg-<id>-vs-<rival>.json` are the rank-averaged reports.
- `match.py` gives the label-free best-match Jaccard between two axis files.
- `diag/graph_diag.py` and `diag/graph-diag.json` hold the graph check behind j46.
- `summary.py` is a copy of `results/h21/j42/summary.py`.
- `commands.sh` lists every command, in order. Run it with bash; under zsh the unquoted option strings do not split.
