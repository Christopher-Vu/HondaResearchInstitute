# j65-j66: biclustering failing routes with the components they share (exploratory, dev, H21b only)

Laptop workers 20261209-154513-7885 (j65) and 20261209-185835-12266 (j66), 2026-12-09. **No lead.** Neither row's
rank-averaged difference from m23 has its 95% interval above zero: j65 −0.087 [−0.228, +0.010] and j66 −0.039
[−0.132, +0.069] (both measured). So there is no `heldout-protocol.md`. The family stopped after 2 of its 5 tries under
its stop rule. H21b has now been read by 269 tries, so nothing here is a result. H27 was not read.

## Which family, and why

Every earlier family groups routes on a distance over the whole vector (Ward on route means in m15 and m23, DTW in
j53, DMD in j56, topology in j59, signatures in j62-j64). A bicluster is a block of routes together with the subset
of components on which they are alike, so two routes in one block may differ on every other component. `grep -i`
for bicluster, co-cluster, plaid and Cheng found no earlier row on 2026-12-09.

## Method

The script is `docs/research/experiments/f2d-dev-simlingo/j65_bicluster.py`; tests are in
`tests/test_j65_bicluster.py` (9 pass). The input is m15's point for each of the 174 failing routes (window mean of
L8 `driving_queries`, standardised, PCA 32 fitted on all routes, scores standardised). Each score is split into its
positive and negative parts, so the matrix is 174 routes x 64 non-negative columns, and a column is one component in
one direction. Each source is pooled round-robin with whole-route L8, the source first, as j59 and j62 did.

- **j65, spectral co-clustering** (Dhillon 2001, sklearn `SpectralCoclustering`). At k = 2, 3, 5, continued to 10
  distinct axes, it cuts routes and columns into k paired blocks. Each route is in exactly one block at each k; an
  axis is a block's routes. Co-clustering scales each route by its total mass. (Added 2026-12-20, cite audit r28:
  that scaling does not make the grouping blind to a route's size. Rescaling every failing route to unit mass changes
  the k = 2 and k = 3 partitions almost completely, adjusted Rand index −0.04 and 0.03, and k = 5 to 0.32, while
  other seeds and a global rescaling leave them unchanged, 0.97 to 1.00; measured.)
- **j66, plaid layers** (Lazzeroni and Owen 2002, binary least squares as Turner et al. 2005), on the same matrix
  minus its grand mean. No route effect is removed, so a route's size is kept. A layer is a block of routes and
  columns with one constant excess mu > 0. A route or column joins if its mean over the other side exceeds mu / 2,
  and stays only if the layer fits at least 70% of its block sum of squares (biclust's default release 0.7; biclust
  also divides each sum by its degrees of freedom, which j66 does not; for a constant layer that multiplies the 30%
  by 1 − 1 / (cells in the block)). The
  search starts once from each route. A layer is kept while its importance (routes x columns x mu²) beats a layer
  fitted on each of 3 shuffles of the residual, up to 10 layers. An axis is one layer's routes, so a route can be in
  several axes or in none.

Citations: Dhillon 2001 (KDD pp. 269-274), Lazzeroni and Owen 2002 (Statistica Sinica 12(1):61-86) and Turner,
Bailey and Krzanowski 2005 (Comput. Stat. Data Anal. 48(2):235-254): records verified on 2026-12-20 (cite audit r28,
`results/h21/cite-audit-neurips-20261220-r28.md`). Turner et al.'s abstract and body were not read; the binary
least-squares update, the release rule, the default 0.7 and the 3 shuffles were checked against biclust's code
(`R/plaid.r`, an adaptation of Turner's code, as its help page says).

Two design changes were made to j66 after running it on H21b but before any score. Both used activations only, not
labels. First, release applied once at the end emptied every layer. Applied at each update, it still
emptied the layer grown from the leading singular pair of the residual. (Corrected 2026-12-20, cite audit r28: this
sentence first said "as biclust does". biclust's `plaid.r` updates membership for `iter.layer` steps and only then
prunes, alternating rows and columns, in a separate phase that adds no member; that is closer to the first version.) That start grows a diffuse block of 37 routes
x 19 columns at mu 0.67 (measured with release off). This happened both on H21b and on its shuffles, so j66 had no
layer at all. Second, one start per route fixed this. The first layer on H21b had importance 236, and the shuffles gave
0 to 37 (measured).

The tests use planted data. j66 recovers a planted 7-route block on components +3, +11 and −20 as its first layer in
10 of 10 draws. It recovers two overlapping planted blocks as two layers that share routes in 5 of 5 draws.

## Label-free checks before each score (measured)

The co-membership distance between two routes is the number of a source's axes that hold exactly one of the two.

| id | Spearman with route-mean distance (Ward yardstick 0.59) | source sizes | routes in no axis / in two or more | m15's 7 / 4 / 3-route axes matched at | m23's 7 / 4 / 20 / 38-route axes matched in the pool at |
|---|---|---|---|---|---|
| j65 | 0.17 | 166, 8, 144, 22, 86, 40, 21, 19, 48, 48 | 0 / all (one block at each k) | 0.08 / 0.06 / 0.06 | 0.25 / 0.05 / 0.91 / 1.00 |
| j66 | 0.70 | 3, 3, 8, 2, 3, 4, 3, 3, 3, 3 | 139 / 0 | 0.43 / 0.75 / 1.00 | 0.43 / 0.75 / 0.20 / 0.23 |

Neither row is above the 0.9 collapse line. m15's 7-route and 4-route axes are outlying groups. Their routes have
about twice the median norm of m15's points (median 12.1 and 11.9 against 5.6, measured), and they are extreme on
several components in mixed signs. That is why j65 missed them and why j66 was tried.

## Scores (measured, H21b, 593 routes, 174 failing)

Scoring is as in `results/h21/j62/commands.sh`. It uses the pair manifest with the `-sNN` suffix stripped and 2,000
pair replicates. Brackets are 95% intervals, and p is one-sided.

| id | top-10 (CustomObstacles / Wall / PedestriansOnRoad) | minus B3-behaviour | minus m23 | minus B3-infraction | rank-averaged, minus B3-behaviour / minus m23 | methods tried |
|---|---|---|---|---|---|---|
| j65 | 0.273 (0.210 / 0.529 / 0.080); chance 0.123 | +0.121 [+0.009, +0.284], p 0.015 | −0.122 [−0.292, +0.030], p 0.890 | −0.014 [−0.149, +0.167], p 0.500 | 0.201: +0.085 [+0.008, +0.187] / −0.087 [−0.228, +0.010] | 267 + 1 |
| j66 | 0.358 (0.210 / 0.529 / 0.333); chance 0.119 | +0.205 [−0.003, +0.436], p 0.027 | −0.037 [−0.146, +0.000], p 0.984 | +0.071 [−0.140, +0.322], p 0.305 | 0.249: +0.133 [−0.006, +0.345] / −0.039 [−0.132, +0.069] | 267 + 2 |

The rivals on the same manifest and bootstrap: m23 0.288 rank-averaged (top-10 0.395: 0.210 / 0.529 / 0.444),
B3-behaviour 0.116, B3-infraction 0.252. Recall at Jaccard 0.5 is 0.33 and the decoy hit rate is 0 in both rows.

## How each try was chosen

Each row was committed before its score: j65 in `5079e51` and j66 in `09b295c`.

- **j65** is the recipe as briefed.
- **j66** changes one thing, the algorithm. Its reason is j65's label-free output: m23's 7-route and 4-route axes
  were missing from j65's pool. Co-clustering's scaling removes route size, and these groups are defined by their
  size. (The first half is wrong, cite audit r28: the scaling does not remove size; see the Method. The reason as
  written is kept, because it is the reason j66 was chosen for.) Plaid keeps size and lets a route sit in no layer.

## Reading

- **Biclustering does not group failing routes better than m23 on H21b.** j65 finds a grouping unlike m15's
  (Spearman 0.17), but it loses m23's pedestrian match (0.080 against 0.444). j66 keeps route size. It then finds
  mostly m15's own small outlying groups again, and its pool holds 5 of m23's 10 axes at Jaccard 0.95 or more. It
  equals m23 on CustomObstacles and Wall and is lower on PedestriansOnRoad (0.333 against 0.444).
- **On this input, the extra routes that plaid layers add are small.** The 10 plaid layers that pass the shuffle test
  hold 2 to 8 routes each, and 139 of 174 failing routes are in none. The layers that m15 does not already have are
  groups of 2 to 4 routes. These are too small to match a failure type of tens of routes.
- **Why stop at two.** Both tries sit below m23 with intervals that include zero. j66 converged back onto m15's
  groups instead of showing a different one. The moves left (a minimum layer size, another release threshold,
  another k list, Cheng-Church's residue threshold) would each pick a knob after reading these scores.

## Not run

- Cheng-Church (mean squared residue) search.
- SpectralBiclustering (checkerboard).
- Plaid with route and column effects inside each layer.
- j66 at other release thresholds or shuffle counts.

## Files

`commands.sh` holds the exact commands in order. `axes/` holds the sources, pools and rivals. `report-j65.json` and
`report-j66.json` are the sprint scores. `rankavg-*.json` are the rank-averaged scores. `match.py` and `summary.py`
are copied from `results/h21/j62/`.
