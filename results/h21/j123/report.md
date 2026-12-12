# j123-j124: agglomerative information bottleneck over quantised frames (exploratory, dev, H21b only)

Laptop worker 20261212-043519-16806, 2026-12-12. It resumed from the saved recipe of worker 20261212-000942-21244
(`cc35d01`, merged as `b8b31e2`). **No lead.** Neither scored row's rank-averaged difference from m23 has its 95%
interval above zero: j123 −0.114 [−0.243, +0.007] and j124 −0.116 [−0.251, −0.007] (both measured). So there is no
`heldout-protocol.md`. The family stopped after 2 of its 5 tries under its stop rule. By this worker's count H21b has
now been read by 297 tries. Parallel workers add rows from j113 and j118, and the orchestrator reconciles the count. So
nothing here is a result. H27 was not read.

The family adds one more negative to the bag-of-frames rows. Four such rows now use two codebooks, three grouping
rules and two codebook sizes (j108, j109, j123, j124). All four score 0.173 to 0.177 rank-averaged, and all four lose
PedestriansOnRoad.

## Which family, and why

j108 and j109 turned each frame into a codeword and each route into a bag of codeword counts. They grouped the bags by
topics (latent Dirichlet allocation, LDA) or by Ward on the square roots of the frequencies. The agglomerative
information bottleneck (aIB; Slonim and Tishby 1999, not in `upstream-99p/docs/CITATION_AUDIT.md`, so unverified)
groups the same kind of object with a different cost. Each route is a distribution p(c | route) over codewords. At
each step aIB merges the two clusters whose merge loses the least mutual information I(cluster; codeword). That loss
is the two clusters' total mass times their mass-weighted Jensen-Shannon divergence, in bits.

aIB differs from the earlier bag rows in three ways:

- **Cost.** The cost is bits of codeword information. j109 used squared Hellinger distance between group centres.
- **One tree.** aIB builds one deterministic tree. j108 fitted one seeded topic model per cut.
- **Codebook.** The codebook is fitted on every valid frame of all 593 routes (29,279 frames). j108 used the failing
  routes' frames only (8,329).

## Method

The script is `src/discovery/j123_aib.py`. The tests are in `tests/test_j123_aib.py` (4 pass). It uses numpy, scipy
and sklearn's `KMeans` and adds no dependency.

- **Cache keys (checked on the files).** `results/savio/f2d-h21b/pool/frames.npz` holds `frames` (593, 4, 50, 896,
  float16), `layers` [5, 8, 10, 20], `site` `driving_queries`, `n_frames` (21 to 50), `route_id` and `meta`.
  `results/savio/f2d-h21b/pool/cache-w50.npz` holds `driving_queries` (593, 3, 24, 896). Index 1 of its second axis
  is the 50-frame window mean, and m15 reads layer 8 of it.
- **Frames.** Each valid frame, `frames[:, layers.index(8), 50 − n_frames:]`, goes into m15's space by j51's
  `m15_frame_clouds`. The script stops unless three gates pass. The two files must agree on routes and outcomes. The
  frame space's route points must equal m15's points (measured gap 0.000111). Ward on m15's points must reproduce
  `m15-source.json` exactly.
- **j123.** k-means with 128 codewords (seed 0, `n_init` 4) is fitted on all 29,279 frames. 128 is the size that
  j108's rule picked, and it was fixed, not tuned. Each failing route is its frequency of frames per codeword, with
  mass 1/174. Greedy aIB on the 174 failing routes gives one tree. The tree is cut on m15's schedule (cuts 2, 3, 5,
  then more until 10 distinct axes). The source is pooled round-robin with whole-route L8, the source first. The
  recipe was committed (`cc35d01`) before any H21b output.
- **j124.** One change: the codebook has 16 codewords. A label-free scout after j123's score chose the size
  (`j124_scout.py`, `j124-scout.txt`). Its rule was committed (`1997453`) before it ran. The rule takes the size among
  16, 32 and 64 whose grouping stability beats 128's by at least 0.10 and whose split-half noise ratio is lower. If
  no size passes, the family stops.

The tests check four things:

- Routes drawn from 3 known overlapping codeword distributions are recovered exactly, in 5 of 5 draws.
- The Jensen-Shannon cost equals a brute-force loss of I(cluster; codeword), for every pair of 5 clusters.
- Each merge is the cheapest pair left.
- The source is deterministic and uses the failing routes only.

## Label-free checks before each score (measured)

| check | j123 (128 codewords) | j124 (16 codewords) |
|---|---|---|
| I(route; codeword) | 4.17 bits | 1.71 bits |
| share of it kept at cuts 2 / 3 / 5 / 12 | 0.17 / 0.28 / 0.42 / 0.63 | 0.28 / 0.44 / 0.57 / 0.76 |
| Spearman, Jensen-Shannon with m15 point distance | 0.48 | 0.53 |
| cut 2 / cut 5 group sizes | 104, 70 / 44, 40, 33, 31, 26 | 145, 29 / 63, 62, 20, 20, 9 |
| smallest group, cuts 2 to 12 | 8 | 5 |
| source sizes | 104, 70, 64, 40, 44, 33, 31, 26, 23, 21 | 145, 29, 83, 62, 63, 20, 20, 9, 52, 10 |
| stability, 80% subsamples, median | 0.51 | 0.70 |
| co-membership Spearman with Ward's (m15's) / m23's | −0.01 / 0.03 | 0.25 / 0.08 |
| m15's 7-, 8-, 4-route groups in the source | 0.22, 0.24, 0.11 | 0.70, 0.40, 0.40 |
| m23's 7-, 8-, 4-route m15 axes in the pool | 0.25, 0.24, 0.06 | 0.25, 0.40, 0.06 |

- **No near-singletons.** No group of 1 or 2 routes appears at any cut from 2 to 12 in either row.
- **j123 splits evenly.** At 128 codewords, the tree splits the failing routes about as evenly as j108's topics did.
  m15 splits them 167 and 7 at cut 2.
- **The tree has no natural cut.** j123's last 12 merge costs rise from 0.073 to 0.705 bits. Each is at most 1.6 times
  the one before.
- **Codewords recur across routes.** At 128 codewords, a codeword appears in a median of 10 failing routes. A route
  holds a codeword for a median of 2 frames.
- **Codebook size (report only, in j123's output).** At 32, 64 and 256 codewords, j123's axes are matched at 0.19 to
  0.71, 0.17 to 0.93 and 0.29 to 0.83. So the grouping depends on the codebook size.

The scout before j124 measured, at 16, 32, 64 and 128 codewords:

| measure | 16 | 32 | 64 | 128 |
|---|---|---|---|---|
| grouping stability (mean of the next two rows) | 0.665 | 0.616 | 0.580 | 0.541 |
| codebook-seed stability | 0.634 | 0.586 | 0.601 | 0.575 |
| subsample stability | 0.697 | 0.646 | 0.559 | 0.507 |
| split-half ratio | 0.049 | 0.052 | 0.064 | 0.082 |

The split-half ratio is the median Jensen-Shannon divergence between a route's own even-frame and odd-frame halves,
over the median between halves of different routes. The rule picked 16. Two caveats apply to the scout:

- **The split-half ratio is low at every size.** Adjacent frames share codewords, so the ratio does not show that
  noise dominates.
- **Routes are less distinct at 16.** The share of routes whose odd half is nearest their own even half falls from
  0.655 at 128 to 0.586 at 16.

## Scores (measured, H21b, 593 routes, 174 failing)

Scoring follows `results/h21/j98/commands.sh`. It uses the pair manifest with the `-sNN` suffix stripped and 2,000
pair replicates. Brackets are 95% intervals, and p is one-sided. The floor-ratio margin is freeze-rule candidate B,
from `floor.py`. It is descriptive and did not enter any decision.

| id | top-10 (CustomObstacles / Wall / PedestriansOnRoad) | top-10 minus B3-behaviour | top-10 minus m23 | rank-averaged (per unit), minus B3-behaviour / minus m23 | floor ratio; margin over m23 | methods tried |
|---|---|---|---|---|---|---|
| j123 | 0.274 (0.210 / 0.529 / 0.082) | +0.122 [+0.012, +0.297], p 0.011 | −0.121 [−0.288, +0.033], p 0.847 | 0.174 (0.177 / 0.271 / 0.074): +0.058 [+0.014, +0.139] / −0.114 [−0.243, +0.007] | 1.236; −0.871 [−1.542, +0.051] | 295 + 1 |
| j124 | 0.272 (0.210 / 0.529 / 0.076) | +0.119 [−0.004, +0.283], p 0.032 | −0.123 [−0.296, +0.009], p 0.926 | 0.173 (0.177 / 0.271 / 0.069): +0.057 [+0.005, +0.128] / −0.116 [−0.251, −0.007] | 1.452; −0.655 [−1.399, +0.141] | 295 + 2 |

The rivals were scored on the same manifest and bootstrap. m23 is at 0.288 rank-averaged (0.189 / 0.351 / 0.325;
top-10 0.395). B3-behaviour is at 0.116 and B3-infraction at 0.252. Both rows have a recall at Jaccard 0.5 of 0.33
and a decoy hit rate of 0.0.

## Reading

- **aIB over codeword distributions does not group failing routes better than m23 on H21b.** Both rows are below m23
  at the point estimate. j124's interval is wholly below zero. Both rows are above B3-behaviour on the rank-averaged
  score.
- **The pattern of j71 to j109 repeats.** CustomObstacles and Wall stay at m23's top-10 level, and PedestriansOnRoad
  is lost (0.082 and 0.076, against m23's 0.444).
- **A more stable grouping did not change the score.** j124's coarser codebook gave a steadier, less even tree (0.70
  against 0.51). Its source held a group close to m15's 7-route group (0.70). That group is the 9-route source axis 8,
  and the pool keeps only source axes 1 to 6. So it never reached the score, and j124 scored the same as j123 (0.173
  against 0.174).
- **Across the bag rows, neither the grouping rule nor the codebook moves the score.** j108 (topics), j109 (Ward on
  Hellinger), j123 (aIB, 128) and j124 (aIB, 16) score 0.175, 0.177, 0.174 and 0.173 rank-averaged (all measured).
- **The floor ratio agrees in sign.** Both margins are negative, and both intervals reach above zero.

## Not run

- **An order that brings j124's 9-route axis into the pool.** It would be chosen only because the post hoc readings
  of j91 to j109 say that m15's small groups carry PedestriansOnRoad, so it would fit the score. By
  `results/h21/j98/report.md`, j92's top-10 equals m23's, but its rank-averaged score is still lower.
- **Route mass by frame count instead of 1/174.** 148 of 174 failing routes have all 50 frames, and nothing in the
  label-free output points to it.
- **Codewords from a second site.** `frames.npz` holds only `driving_queries`, so no other site has per-frame data on
  the laptop.

## Limits

- This is dev-only and post-selection. By this worker's count, H21b has been read by 297 tries. SimLingo's outcomes
  were read before scoring.
- The aIB citation (Slonim and Tishby 1999) is not in the citation ledger.
- j124 was chosen after j123's score. Its rule was committed before the scout ran. This worker had read the post hoc
  findings that m15's small groups carry PedestriansOnRoad. j123's report-only output printed m15's small groups at
  32, 64 and 256 codewords. So j124 is not blind to that reading, although 16 was not among those sizes.
- The scout's split-half check is weak: adjacent frames share codewords, so it understates noise at every size.
- Both rows use codebook seed 0. The codebook seed moves the axes (codebook-seed stability 0.58 at 128 and 0.63 at 16).
- Pair copies across seeds inflate route-level groupings on H21b (`results/h21/seed-repeat-inflation/report.md`).
- The tried count (296, 297) is this worker's own. The orchestrator reconciles it with the parallel j113+ and j118+.

## Files and cost

- `commands.sh` lists the commands in order (bash).
- `axes/` holds the sources, the pools and the rivals.
- `report-*.json` holds the sprint scores, and `rankavg-*.json` the rank-averaged scores.
- `*-labelfree.txt`, `*-score.txt` and `j124-scout.txt` hold the printed output.
- `j124_scout.py` is the label-free scout run after j123's score.
- `match.py`, `summary.py` and `floor.py` are copied from `results/h21/j76/`.

All times are measured wall-clock on the laptop CPU, under a load average near 10 from other jobs:

| step | wall-clock |
|---|---|
| j123 tests and label-free run | 15 s |
| j123 score | 3.3 s |
| scout | 27 s |
| j124 label-free run | 8.6 s |
| j124 score | 2.3 s |

The previous worker's uncommitted j123 output was not trusted as is. This worker reran j123, and the rerun is
byte-identical to it (measured).
