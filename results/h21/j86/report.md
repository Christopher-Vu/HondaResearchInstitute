# j86-j87: Grassmannian geometry of frame subspaces (exploratory, dev, H21b only)

Laptop worker 20261211-025845-23357, 2026-12-11. **No lead.** Both scored rows' rank-averaged differences from m23
have 95% intervals wholly below zero: j86 −0.101 [−0.233, −0.0003] and j87 −0.106 [−0.229, −0.007] (both measured).
So there is no `heldout-protocol.md`. The family stopped after 2 scored tries of 5 under its stop rule. H21b has now
been read by 285 tries (283 + 2; a parallel worker adds j91 onward, and the orchestrator reconciles the count), so
nothing here is a result. H27 was not read.

## Which family, and why

No scored row groups routes by the subspace their frames span. j45-j47 clustered route means lying on shared
subspaces, and j58 used a projector onto DMD motion directions only in a label-free check. A window mean (m15) keeps
where a route sits. A covariance (j83) keeps how much it moves along each direction, and 60-67% of j83's eigenvalues
sat below its floor eps. Here a route is only which directions it moves along: the span of the top q right singular
vectors of its centred frames, a point on the Grassmannian Gr(q, 16) (the set of all q-dimensional subspaces). The
orthogonal projector P = U Uᵀ does not depend on the basis U. The Euclidean distance between projector upper
triangles, with off-diagonals times √2, equals ‖P_i − P_j‖_F = √2 · d_proj, where d_proj is the root sum of squared
sines of the principal angles between the two subspaces. So the point ignores frame order, route length, the route's
mean and its overall variance scale.

## Method

The script is `src/discovery/j86_grassmann.py`; tests are in `tests/test_j86_grassmann.py` (4 pass). The main test
plants 8 of 60 routes whose frames share one 3-dimensional subspace in 8 dimensions; every other route has its own
random subspace. Every route is centred to zero mean and scaled to the same total variance, so only the subspace
tells the 8 apart. In 5 of 5 test draws the 8 are exactly an axis among the first 2. Checked once over 30 draws
(measured), the recovery was exact in 29; the other draw added one random route whose subspace lay near the shared
one. Other tests: the coordinate distance equals ‖P_i − P_j‖_F and √2 times the root sum of squared sines from
`scipy.linalg.subspace_angles`; the point ignores frame order, offset and scale; axes are failing-only, deterministic
and distinct. numpy and scipy only; no dependency was added.

Each route is its valid L8 `driving_queries` frames, one RMS scale and unwhitened PCA 16 (as j76, j78 and j83). Each
failing route's frames are centred about their own mean; U_r is the top 3 right singular vectors. The 136
upper-triangle entries of U_r U_rᵀ, off-diagonals times √2, are the coordinates. Ward groups the 174 failing routes
with m15's cut schedule. The source is pooled round-robin with whole-route L8, the source first, so each try is m23
with one change. q = 3 and all valid frames were committed (`d9969e5`) before any H21b output was seen.

- **j86**: the recipe as committed. All valid frames (21 to 50); q = 3.
- **j87**: the last 20 valid frames (5 s, the same count for every route). j86's half split showed that a route's
  first and second halves span subspaces 0.89 of the between-route distance apart, so the whole-run subspace mixes
  phases. A label-free check (`diag.py`, `diag-q.txt`) found no q and no basis that makes the subspace more a route
  property, so q and the basis stayed. The last 20 frames are the phase that ends in the failure.

## Label-free checks before each score (measured)

| id | top-3 variance share, median | mean projector eigenvalues (top 4) | Spearman with m15 / j83 / j85 distance | half split: within over between; Spearman | source sizes | stability, routes / frames, median | with Ward's co-membership | m15's 7-, 8-, 4-route axes matched |
|---|---|---|---|---|---|---|---|---|
| j86 | 0.89 | 0.67, 0.47, 0.41, 0.30 | 0.39 / 0.47 / 0.74 | 0.89; 0.42 | 117, 57, 59, 58, 41, 39, 19, 16, 28, 11 | 0.92 / 0.84 | −0.02 | 0.12, 0.14, 0.07 |
| j87 | 0.93 | 0.58, 0.47, 0.34, 0.33 | 0.27 / 0.61 / 0.58 | 0.92; 0.34 (10 vs 10 frames) | 116, 58, 73, 43, 47, 32, 26, 26, 29, 14 | 0.92 / 0.86 | 0.17 | 0.17, 0.29, 0.14 |

The subspaces are spread, not shared: no mean-projector eigenvalue is near 1. j86's geometry is closest to j85's
(log-Euclidean covariance over all frames, Spearman 0.74). The label-free q check (`diag-q.txt`, j86's window) gave
half-split Spearman 0.29 at q = 1, 0.41 to 0.44 at q = 2 to 6, and 0.35 at q = 3 after whitening on all frames. The
q = 2 to 6 distances rank pairs as j86's do at 0.84 to 0.91. No source collapses to m15's grouping. j87's source
matched j86's at 0.24 to 0.94. No pool holds m23's m15 axes of 7, 8 and 4 routes (best match 0.07 to 0.25).

## Scores (measured, H21b, 593 routes, 174 failing)

Scoring is as in `results/h21/j83/commands.sh`: pair manifest with the `-sNN` suffix stripped, 2,000 pair
replicates. Brackets are 95% intervals; p is one-sided. The floor-ratio margin is freeze-rule candidate B, by
`floor.py`. It is descriptive and did not enter any decision.

| id | top-10 (CustomObstacles / Wall / PedestriansOnRoad) | minus B3-behaviour | minus m23 | rank-averaged, minus B3-behaviour / minus m23 | floor ratio; margin over m23 | methods tried |
|---|---|---|---|---|---|---|
| j86 | 0.285 (0.229 / 0.529 / 0.097) | +0.133 [+0.015, +0.297], p 0.011 | −0.110 [−0.284, +0.025], p 0.889 | 0.187: +0.071 [+0.013, +0.141] / −0.101 [−0.233, −0.0003] | 1.307; −0.800 [−1.527, +0.030] | 283 + 1 |
| j87 | 0.282 (0.210 / 0.529 / 0.106) | +0.130 [+0.006, +0.294], p 0.015 | −0.113 [−0.289, +0.012], p 0.940 | 0.182: +0.066 [+0.012, +0.139] / −0.106 [−0.229, −0.007] | 1.399; −0.708 [−1.450, +0.078] | 283 + 2 |

The rivals use the same manifest and bootstrap. m23 scores 0.288 rank-averaged (top-10 0.395; 0.210 / 0.529 / 0.444).
B3-behaviour scores 0.116 and B3-infraction 0.252. Recall at Jaccard 0.5 is 0.33 for both rows, and the decoy hit
rate is 0.0 for both.

## Reading

- **Subspace geometry does not group failing routes better than m23 on H21b.** Both rows are above B3-behaviour on
  both scores, with intervals above zero. Both are below m23 on every score, and on the rank-averaged score both
  intervals are wholly below zero (j86's upper end is −0.0003, so only just).
- **The loss is again PedestriansOnRoad** (0.097 and 0.106 against m23's 0.444). Wall stays at 0.529 and
  CustomObstacles near 0.210.
- **Different groupings, same score, for the sixth family in a row** (after j71, j74, j76, j78 and j83). The
  untested reading from j83's report still fits: the score seems to depend on whether m15's small 7-, 8- and 4-route
  axes reach the pooled top 10, and every pooled source so far pushes them out.
- **A route's frame subspace is only partly a property of the route.** Its two halves are nearly as far apart as two
  different routes (0.89), and no q or whitening changes that.

## Not run

- Another q, a whitened basis, or the subspace joined with m15's point. After two scores that the label-free output
  does not separate, each would pick a knob after reading them.

## Files and cost

- `commands.sh` lists the commands in order (bash).
- `axes/` holds the sources, pools and rivals.
- `report-*.json` hold the sprint scores and `rankavg-*.json` the rank-averaged scores.
- `*-labelfree.txt` and `*-score.txt` hold the printed output.
- `diag.py` and `diag-q.txt` hold the label-free q and whitening check.
- `match.py`, `summary.py` and `floor.py` are copied from `results/h21/j83/`.
- The j86 label-free run took 3.0 s of wall-clock time and its score took 2.3 s (measured).
