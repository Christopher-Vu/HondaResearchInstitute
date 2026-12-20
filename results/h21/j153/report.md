# j153-j154: self-organising map of frames, earth mover's distance on the lattice (exploratory, dev, H21b only)

Three laptop workers in a chain, 2026-12-13. Worker 20261213-111045-4693 wrote the recipe, its tests and the rules
(`f155f1e`) and ran j153's label-free pass. Worker 20261213-160247-19876 reproduced that pass, committed j153's row
before scoring (`54c5641`), scored j153 and wrote j154's code before the usage limit (`f2a2ace`). Worker
20261213-211634-21877 checked the saved outputs, committed j154's rule (`fa6dcdd`) and row (`cbc082a`) before scoring
it, scored j154 and wrote this report.

**No lead.** Both scored rows' rank-averaged differences from m23 have 95% intervals wholly below zero: j153 −0.088
[−0.229, −0.0002] and j154 −0.086 [−0.198, −0.0001] (measured). So there is no `heldout-protocol.md`. The family
stopped after 2 of its 5 tries under its stop rule. By this worker's count H21b has now been read by 313 tries
(`origin/main` at `f482bef` holds 311, with j148 and j149; j153 is 312 and j154 is 313). So nothing here is a result.
H27 was not read.

j153 and j154 score 0.201 and 0.202 rank-averaged, against m23's 0.288 (measured). The two groupings of the same
distances are very different, yet the scores are the same. Like the earlier frame-codebook and frame-mixture families
(j108-j109, j123-j124, j143-j145, j148-j149), both keep m23's level on CustomObstacles and fall short on
PedestriansOnRoad.

## Which family, and why

`grep -i` of `VARIANTS.md` for "self-organ", "Kohonen" and "SOM " found no row (2026-12-13). A self-organising map
(Kohonen 1982, Biological Cybernetics 43:59-69; not in `upstream-99p/docs/CITATION_AUDIT.md`; record verified
2026-12-19, body not read, `results/h21/cite-audit-neurips-20261219-r25.md`) is a codebook whose
nodes sit on a 2-D grid (the lattice). Training pulls each node and its lattice neighbours toward the frames that land
on it, so nodes that are near each other on the lattice hold similar frames.

The closest earlier rows, and how this one differs:

| family | what a failing route is | distance between two routes | groups |
|---|---|---|---|
| j108, j109 | counts over k-means codewords of frames | topics, or Hellinger (codewords all equally far apart) | LDA topics, or Ward |
| j123, j124 | counts over k-means codewords | information bottleneck merge cost | agglomerative information bottleneck |
| j51, j52 | the cloud of its frames in m15's 32-dimensional space | sliced 2-Wasserstein, frames move in that space | average linkage |
| j143-j145, j148-j149 | mean responsibility over mixture components | Hellinger (components all equally far apart) | Ward |
| **j153, j154** | **counts over the nodes of a 12×12 map** | **exact earth mover's distance, ground cost = lattice distance** | **average linkage (j153), Ward on classical scaling (j154)** |

The flat token codebooks u01 to u14 (64 codewords, pooled by max or top-k) are further away, since they quantise
tokens, not frames. In the flat codebooks and the mixtures, two routes whose frames fall on neighbouring codewords count as far apart as
two routes on opposite ends. Here, the cost of moving histogram mass between two nodes is their distance on the
lattice, so two routes that visit adjacent nodes count as close. From j51 and j52 it differs in where mass moves: there
frames move in the 32-dimensional space; here frames are first pooled into nodes and mass moves along the 2-D lattice.

## Method

The script is `src/discovery/j153_som.py`; the tests are in `tests/test_j153_som.py` (8 pass, measured). It uses numpy
and scipy only and adds no dependency. `commands.sh` lists every command in order.

- **Cache keys (checked on the files).** `results/savio/f2d-h21b/pool/frames.npz`: `frames` (593, 4, 50, 896, float16),
  `layers` [5, 8, 10, 20], `site` `driving_queries`, `n_frames` (21 to 50), `route_id`, `meta`.
  `results/savio/f2d-h21b/pool/cache-w50.npz`: `driving_queries` (593, 3, 24, 896), index 1 of axis 1 the 50-frame
  window mean, layer 8; `route_id`; `meta` (`success`, 174 of 593 failing).
- **Frames.** Each valid frame, `frames[:, layers.index(8), 50 − n_frames:]`, goes into m15's space (standardised PCA
  32) by j51's `m15_frame_clouds`, as in j123: 29,279 frames, 8,329 of them from failing routes. Three gates must pass
  or the script stops: both files agree on routes and outcomes; the frame space's route points equal m15's points
  (measured gap 0.000111); Ward on m15's points reproduces `m15-source.json` exactly. All passed in every run.
- **Map.** A batch self-organising map on all 29,279 frames of the 593 routes, so no failure label enters the fit.
  Weights start at distinct frames drawn with seed 0. Each epoch sets every node to the mean of the frames, weighted by a
  Gaussian of the lattice distance from the node to each frame's best-matching node. The Gaussian's width shrinks
  geometrically from half the lattice's longer side to 1 node.
- **Lattice and epochs, by a label-free rule fixed before any output.** A scout fits 6×6, 8×8, 10×10 and 12×12 at 20,
  50 and 100 epochs. Per lattice, epochs = the fewest whose quantisation error is within 1% of the 100-epoch value and
  whose topographic error is within 0.02 of it. Lattice = the largest whose failing routes use at least 90% of nodes,
  whose median node holds frames of at least 5 failing routes, and whose topographic error is at most 6×6's plus 0.05.
- **Route description and distance.** Each failing route is the histogram of all its valid frames (at most 50, as
  j123) over the nodes. The distance between two routes is the exact earth mover's distance between their histograms,
  ground cost the Euclidean lattice distance, solved as a linear program on the two supports (scipy HiGHS).
- **Grouping.** j153: average linkage on the 174 × 174 distances. j154: Ward linkage on the routes' classical
  multidimensional scaling coordinates (Torgerson 1952, Psychometrika 17:401-419, record and abstract verified 2026-12-19; Torgerson scaling: coordinates on
every positive eigenvalue of −½ J D² J, with D
  the distance matrix and J the centring matrix), since Ward needs a Euclidean space. Both cut on m15's schedule (cuts
  2, 3, 5, then 6, 7, ... until 10 distinct axes) and pool source first, then whole-route L8, as j123.
- **Scoring** exactly as `results/h21/j123/commands.sh`: `sprint_score.py` with gaps CustomObstacles, Wall and
  PedestriansOnRoad, six decoys, 2,000 pair-bootstrap replicates, manifest `results/h21/j18/manifest-pair-fixed.json`
  (pair without the `-sNN` seed suffix), rivals B3-behaviour (primary) and m23; rank-averaged by `score_views.py`.

## Label-free checks before each score (measured)

The scout picked **12×12 at 50 epochs** (all four lattices passed, so the rule took the largest). At the pick:
quantisation error 6.36, topographic error 0.043, 143 of 144 nodes hold a frame; a failing route visits 14 distinct
nodes at the median (1 to 27). The earth mover's distance has Spearman 0.617 with the distance between m15's route
points. Classical scaling of the distances keeps 78 dimensions, puts 0.11 of the eigenvalues' absolute mass on
negative eigenvalues (dropped), and its Euclidean distances have Spearman 0.997 with the earth mover's distances.

| check | j153 (average linkage) | j154 (Ward on scaling) |
|---|---|---|
| cut 2 sizes | 170, 4 | 147, 27 |
| cut 5 sizes | 112, 54, 4, 3, 1 | 85, 31, 27, 19, 12 |
| groups of 1 or 2 routes, cuts 2 to 12 | 1 from cut 3, 3 at cut 12 | none |
| source axis sizes | 170, 4, 169, 1, 112, 54, 3, 31, 23, 102 | 147, 27, 116, 31, 85, 19, 12, 52, 33, 31 |
| 80% subsample stability, median | 0.586 | 0.522 |
| map seeds 1 and 2, median | 0.792 | 0.488 |
| co-membership Spearman with route-mean distance (Ward yardstick 0.59) | 0.58 | 0.32 |
| co-membership Spearman with m15 / with m23 | 0.55 / 0.24 | 0.25 / 0.11 |
| m15's 7-, 8-, 20-route groups matched in the source | 0.30, 0.35, 0.55 | 0.26, 0.30, 0.86 |
| flat-codebook control: co-membership Spearman with the source | 0.34 | 0.21 |
| pooled axis sizes | 170, 4, 8, 1, 12, 112, 116, 54, 38, 3 | 147, 27, 8, 116, 154, 31, 12, 85, 116, 19 |

The flat-codebook control (same histograms, every pair of distinct nodes equally far apart) groups differently from
the lattice distance in both rows, so the lattice does change the grouping. j154's own source matches j153's at 0.25
to 0.86.

## Scores (measured, H21b, 593 routes, 174 failing)

| row | top-10 (CustomObstacles / Wall / PedestriansOnRoad) | rank-averaged (per unit, same order) | minus B3-behaviour, rank-averaged [95%] | minus m23, rank-averaged [95%] |
|---|---|---|---|---|
| j153 | 0.282 (0.210 / 0.529 / 0.105) | 0.201 (0.183 / 0.351 / 0.069) | +0.085 [−0.001, +0.184] | −0.088 [−0.229, −0.0002] |
| j154 | 0.300 (0.210 / 0.529 / 0.161) | 0.202 (0.185 / 0.275 / 0.148) | +0.087 [+0.020, +0.169] | −0.086 [−0.198, −0.0001] |
| m23 | 0.395 (0.210 / 0.529 / 0.444) | 0.288 (0.189 / 0.351 / 0.325) | | |
| B3-behaviour | 0.152 (0.191 / 0.165 / 0.101) | 0.116 | | |

Top-10 minus m23: j153 −0.113 [−0.300, +0.006], j154 −0.094 [−0.259, +0.019]. The floor-ratio margin over m23
(descriptive only): j153 −0.831 [−1.626, +0.155], j154 −0.656 [−1.289, +0.016]. Decoy hit rate 0.0 for both.

## Reading

Ward removes the chaining of j153's average-linkage tree: no near-singletons, and m15's 20-route group comes back
(0.86). It trades Wall for PedestriansOnRoad (rank-averaged per unit 0.351 to 0.275 and 0.069 to 0.148), and the total
does not move (0.201 to 0.202). Neither row reaches m23's PedestriansOnRoad (0.325). This is the same pattern as
j108, j109, j123, j124 and j148, j149: on H21b, how frames are quantised and how the bags are grouped does not lift the
score above m23. A neighbourhood on the codebook does not change that.

## Why the family stopped

The stop rule (copied from j123) ends the family after two tries at or below m23 whose intervals include or are below
zero, when no label-free output points to a different grouping. Both conditions hold. j154's Ward axes are less stable
than j153's (subsample 0.522 against 0.586; map seed 0.488 against 0.792). Every lattice passed the size rule, so the
lattice offers no label-free reason to change. The remaining knobs (the window, the ground cost, the lattice shape)
have no label-free reason either, and choosing one now would follow the scores already read.

## Limits

- This is dev-only and post-selection. By this worker's count H21b has been read by 313 tries. SimLingo's outcomes
  were read before scoring.
- The Kohonen 1982 citation is not in the citation ledger. Its record was verified on 2026-12-19; no abstract was
  reachable and the body was not read, so the SOM description is not checked against it. The batch map and the
  topographic error are named here without a source (`results/h21/cite-audit-neurips-20261219-r25.md`).
- j154 was chosen after j153's score was read. Its reason is label-free (the chaining in j153's tree), and its rule
  was committed before its output, but its author had read j153's score.
- j154's coordinates drop the negative eigenvalues (0.11 of the absolute mass), so Ward groups an approximation of the
  earth mover's distance (Spearman 0.997 with it).
- Pair copies across seeds inflate route-level groupings on H21b (`results/h21/seed-repeat-inflation/report.md`).
- j153's score report says `--tried 311` because it was run before j149 landed; the count is a label only, and the
  scores do not depend on it.
- The tried count is this worker's own; the orchestrator reconciles it.

## Files and cost

- `commands.sh` lists the commands in order (bash). Sourcing it as a whole also runs the run lines at its end; to get
  only the functions, source the part above `# Run by this worker` (its last lines show how).
- `axes/` holds the sources, the pools and the rivals.
- `report-*.json` holds the sprint scores, `rankavg-*.json` the rank-averaged scores, `*-labelfree.txt` and
  `*-score.txt` the printed output.
- `match.py`, `summary.py` and `floor.py` are copied from `results/h21/j76/`.

Measured wall-clock on the laptop CPU:

| step | wall-clock |
|---|---|
| j153 source refit alone at 12×12, 50 epochs | 22 s |
| j153 whole recipe rerun (tests, label-free pass, score, then a second score) | 4 min 22 s |
| j154 label-free pass | 4 min 49 s |
| j154 score | 3.6 s |
