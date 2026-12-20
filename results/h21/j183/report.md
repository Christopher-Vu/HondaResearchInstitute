# j183-j184: kernel two-sample distance (MMD) between frame clouds, under Ward (exploratory, dev, H21b only)

Laptop worker 20261214-180000-a31 (task A31), 2026-12-14. **No lead.** Neither scored row's rank-averaged difference
from m23 has its 95% interval above zero: j183 −0.089 [−0.236, +0.003] and j184 −0.089 [−0.229, +0.014] (both
measured). There is no `heldout-protocol.md`, and H27 was not read. The family stopped after 2 of its 5 tries under its
stop rule. H21b has now been read by 321 tries (`origin/main` holds 319; j183 and j184 are tries 320 and 321, renumbered 2026-12-14 from 325-326: the Fisher-vector worker (j178) stopped before scoring, so no try used 320-324). So nothing here is a result.

Comparing routes by the whole distribution of their frames, through a Gaussian kernel, gives m15's grouping back until
the kernel is narrow. When it is narrow enough to see past the mean, the grouping changes, but the score falls into the
same band as the other frame rows: 0.200 and 0.199 rank-averaged (measured), against m23's 0.288. Both rows keep m23's
level on CustomObstacles and Wall and lose PedestriansOnRoad.

## Which family, and why

`grep -i` in `VARIANTS.md` (2026-12-14) for MMD, maximum mean discrepancy, two-sample, kernel mean and mean embedding
found only j51's family note, which named MMD among its search words and then ran the sliced Wasserstein distance.
Diffusion maps (j78-j79), sliced optimal transport (j51-j52) and earth mover's distance on a self-organising map
(j153-j154) are tried. Fisher vectors belong to another worker. So the MMD is a new family.

The maximum mean discrepancy (MMD; Gretton, Borgwardt, Rasch, Schoelkopf and Smola 2012, JMLR 13:723-773; not in
`upstream-99p/docs/CITATION_AUDIT.md`; record and abstract verified in `results/h21/cite-audit-methods-20261214-r21.md`;
formulas verified against the 2012 text, Lemma 4, eq. 5 and Sec. 8, in `results/h21/cite-audit-neurips-20261219-r25.md`) is the distance between two distributions' average positions in a
kernel's feature space (their "mean embeddings"). With a Gaussian kernel of width sigma:

    MMD²(i, j) = G_ii + G_jj − 2 G_ij,   G_ij = the mean kernel value between a frame of route i and a frame of route j.

**The mechanistic reason it could group failures differently from m23.** m15, m23's window source, is Ward on each
route's mean frame. A mean frame is the mean embedding under the linear kernel. Under a Gaussian kernel, MMD² × sigma²
tends to the squared distance between the cloud means as sigma grows, so Ward on the MMD tends to m15. At a finite
sigma the embedding sees the whole distribution of a route's frames. Two routes are then close when their frames fill
the same regions, not only when their averages agree. Suppose a route spends a few frames in a rare state, such as
while a hazard comes into view, and the rest in ordinary driving. Its mean is almost that of a route that never enters
the state. A narrow kernel lets those few frames count only towards routes that also visit the state.

So one parameter, sigma, moves the grouping from m15 to "which frame regions do two routes share", and nothing else
changes. The linkage stays Ward. Ward is exact here, because the MMD is a Euclidean distance in the feature space.

| family | what a route is | grouping |
|---|---|---|
| m15 (m23's window source) | its mean frame | Ward |
| sliced Wasserstein, j51-j52 | its frame cloud, through 200 random 1-D projections | average linkage |
| diffusion maps, j78-j79 | its mean frame, then a kernel between routes | Ward on diffusion coordinates |
| **MMD, j183-j184** | **the mean of its frames' Gaussian-kernel features** | **Ward** |

j51's distance ranked pairs as the means do (Spearman 0.97) and changed the linkage too. Here only the embedding
changes.

## Method

The script is `src/discovery/j183_mmd.py`. The tests are in `tests/test_j183_mmd.py` (10 pass, measured). It uses numpy
and scipy and adds no dependency. `commands.sh` lists every command in order.

- **Cache keys (checked on the files, as j123).** `results/savio/f2d-h21b/pool/frames.npz` holds `frames` (593, 4, 50,
  896, float16), `layers` [5, 8, 10, 20], `site` `driving_queries`, `n_frames` (21 to 50), `route_id` and `meta`.
  `results/savio/f2d-h21b/pool/cache-w50.npz` holds `driving_queries` (593, 3, 24, 896). Index 1 of its second axis is
  the 50-frame window mean, and m15 reads layer 8 of it.
- **Frames.** Each valid frame, `frames[:, layers.index(8), 50 − n_frames:]`, goes into m15's space (standardised PCA
  32) by j51's `m15_frame_clouds`, through j123's `route_clouds`. The 174 failing routes have 8,329 frames. The script
  stops unless j158's three gates pass: the two files agree on routes and outcomes; the frame space's route points
  equal m15's points (measured gap 0.000111); Ward on m15's points reproduces `m15-source.json`.
- **Kernel.** Gaussian, sigma = c × h. h is the median heuristic: the median distance over all pairs of distinct
  failing-route frames, computed exactly (measured h = 13.78). The kernel means are computed with `expm1`, because the
  constant 1 cancels in the MMD and leaving it out keeps the precision at a large sigma.
- **Large-bandwidth gate.** At c = 1000, Ward on the MMD must reproduce `m15-source.json` exactly, or the script stops.
  It passed. This checks that the family really starts from m15.
- **Grouping.** Ward on the 174 failing routes' distances, cut on m15's schedule (cuts 2, 3, 5, then more until 10
  distinct axes). The source is pooled with whole-route L8, source first (m23's order).
- **j183: c by a label-free rule** committed before any H21b output (`b6a4d29`). For each c in 4, 2, 1, 0.5 and 0.25,
  the rule reads rho (the Spearman of the MMD with the distance between m15's points over failing-route pairs) and the
  stability of the Ward axes over five 80% subsamples. It picks the largest c with rho at most 0.9 and stability at
  least 0.6. Above 0.9 the distance ranks pairs as the means do, which is m15 again (j51's lesson). The rule reads no
  m15 or m23 match.
- **j184: one change.** Ward on the mean embeddings scaled to unit length: distance sqrt(2 − 2 G_ij / sqrt(G_ii G_jj)),
  with c = 0.25 kept. This is still a Euclidean distance in the feature space. The recipe and row were committed
  (`43a2a8f`) before any j184 output. The reason is label-free and is given below.

## Label-free checks before each score (measured)

The rule's numbers, from j183's run:

| c | 4 | 2 | 1 | 0.5 | 0.25 |
|---|---|---|---|---|---|
| rho, MMD with m15's point distance | 1.000 | 0.999 | 0.992 | 0.928 | **0.800** |
| stability, 80% subsamples, median | 0.94 | 0.94 | 0.97 | 0.98 | 1.00 |
| groups of 1 or 2 routes, cuts 2 to 12 | 6 | 6 | 5 | 3 | 18 |

At c = 1, 2 and 4 the Ward axes have m15's sizes but for one route (166, 8, 159, 7, 139, 20, 4, 3, 120, 19; m15 has
167, 7, ...). So a kernel at or above the usual median-heuristic width is m15 again. Only c = 0.25 (sigma 3.44) crosses
the line.

| check | j183 (plain MMD, c 0.25) | j184 (unit-length, c 0.25) |
|---|---|---|
| route pairs with no shared kernel mass (normalised G_ij under 0.05) | 77% | 77% |
| Spearman of plain MMD² with G_ii + G_jj / with G_ij | 0.98 / −0.50 | (same kernel) |
| distance range (median) | 0.087 to 1.353 (0.522) | 0.149 to 1.414 (1.403) |
| Spearman of a route's frame count with its mean distance | 0.18 | 0.14 |
| cut 2 / cut 5 group sizes | 166, 8 / 160, 4, 4, 3, 3 | 136, 38 / 108, 38, 11, 9, 8 |
| groups of 1 or 2 routes, cuts 2 to 12 | 18 | 0 |
| source sizes | 166, 8, 163, 3, 160, 4, 4, 3, 158, 2 | 136, 38, 127, 9, 108, 11, 8, 100, 8, 94 |
| stability, 80% subsamples, median | 1.00 | 0.95 |
| co-membership Spearman with m15's (Ward's) / m23's | 0.51 / 0.26 | 0.004 / 0.017 |
| m15's 8-, 4-, 3-route groups in the source | 1.00, 0.03, 1.00 | 1.00, 0.04, 0.03 |
| pool sizes | 166, 8, 8, 3, 12, 116, 4, 38, 4, 5 | 136, 166, 38, 8, 9, 12, 108, 116, 11, 38 |

- **At c = 0.25, j183 measured each route's own concentration, not shared regions.** Most pairs share no kernel mass.
  For such a pair, MMD² is close to G_ii + G_jj, the two routes' own self-similarity. A label-free rerun with two added
  diagnostics (`diag/j183-rerun.txt`, same axes, not scored, not a try) gave a Spearman of 0.98 between MMD² and
  G_ii + G_jj. So Ward peeled small groups of tightly concentrated routes off one large group. That is the opposite of
  the family's mechanism, and it is the reason for j184.
- **j184 removed that, and the grouping changed completely.** On unit-length embeddings, a pair with no shared mass
  sits at sqrt(2), whatever its own concentration (a test checks this). The groups became balanced (no group of 1 or 2
  at any cut), stable (0.95), and unlike m15's and m23's (co-membership Spearman 0.004 and 0.017).
- **Neither source keeps m15's 4-route group.** That group carries m23's PedestriansOnRoad score
  (`results/h21/small-axis-displacement/report.md`). It is matched at 0.03 in j183's source and 0.04 in j184's.

## Scores (measured, H21b, 593 routes, 174 failing)

Scoring follows `results/h21/j173/commands.sh`. It uses the pair manifest with the `-sNN` suffix stripped and 2,000
pair replicates. Brackets are 95% intervals, and p is one-sided. The floor-ratio margin is freeze-rule candidate B,
from `floor.py`. It is descriptive and did not enter any decision.

| id | top-10 (CustomObstacles / Wall / PedestriansOnRoad) | top-10 minus B3-behaviour | top-10 minus m23 | rank-averaged (per unit), minus B3-behaviour / minus m23 | floor ratio; margin over m23 | try |
|---|---|---|---|---|---|---|
| j183 | 0.269 (0.210 / 0.529 / 0.068) | +0.117 [−0.025, +0.276], p 0.062 | −0.125 [−0.318, +0.000], p 0.999 | 0.200 (0.189 / 0.351 / 0.058): +0.084 [−0.003, +0.185] / −0.089 [−0.236, +0.003] | 1.919; −0.189 [−1.085, +0.635] | 320 |
| j184 | 0.271 (0.210 / 0.529 / 0.073) | +0.119 [−0.004, +0.281], p 0.032 | −0.124 [−0.312, +0.021], p 0.902 | 0.199 (0.178 / 0.356 / 0.064): +0.084 [+0.007, +0.172] / −0.089 [−0.229, +0.014] | 1.189; −0.919 [−1.733, −0.114] | 321 |

The rivals were scored on the same manifest and bootstrap. m23 is at 0.288 rank-averaged (0.189 / 0.351 / 0.325;
top-10 0.395). B3-behaviour is at 0.116 and B3-infraction at 0.252. Both rows have a recall at Jaccard 0.5 of 0.33 and
a decoy hit rate of 0.0. Failing-only chance is 0.120 (j183) and 0.127 (j184).

## Reading

- **The MMD does not group failing routes better than m23 on H21b.** Both rows are below m23 at the point estimate,
  with intervals that include zero. j184 is above B3-behaviour on the rank-averaged score, with an interval above zero;
  j183's interval reaches just below zero.
- **The distribution beyond the mean adds nothing at a wide kernel.** At c = 1 to 4 the MMD ranks pairs as m15's
  points do (Spearman 0.99 or more) and Ward gives m15's axes but for one route. On H21b's L8 frames, the shape of a
  route's frame cloud does not move the grouping until the kernel is narrower than a quarter of a typical frame
  distance.
- **At a narrow kernel two different groupings score the same.** j183 (concentration-driven) and j184 (shared-mass,
  balanced) have co-membership Spearman 0.26 and 0.017 with m23, yet score 0.200 and 0.199. Both lose
  PedestriansOnRoad. This is the band that `results/h21/j173/report.md` gives for the frame rows before it (DTW under
  Ward, codebook bags, wavelets, frame mixtures, SAX, ordinal patterns: 0.17 to 0.22). j51 (0.263) is the exception;
  its own control traced its PedestriansOnRoad gain to m15's points.

## Why the family stopped

The stop rule (copied from j173) stops after two tries at or below m23 whose intervals include or are below zero, with
no label-free sign of a different grouping.

- **j184 was the label-free sign that j183 left,** and it scored the same as j183.
- **The one setting left is a wider kernel, and that moves back to m15.** The 4-route group comes back only when the
  distance ranks pairs as the means do (the rule's c = 0.5 to 4), which is m23's own source. Choosing c by its score
  would be tuning, not a new grouping.

## Not run

- **c = 0.5 (rho 0.928, just above the line).** Its report-only axes differ from m15's (166, 8, 163, 3, 148, 11, 4, 127,
  21, 6), but it sits on the m15 side of the rule's line, and its only reason to run would be j183's score.
- **Unbiased MMD.** It removes each route's own frame pairs from G_ii, which would reduce the short-route effect. But
  it is not a Euclidean distance, so Ward would no longer be exact. The frame-count Spearman was low (0.18), so no
  label-free output pointed to it.
- **Other layers or a learned kernel.** Each is a new family, not one change.

## Limits

- This is dev-only and post-selection. H21b has been read by 321 tries. SimLingo's outcomes
  were read before scoring.
- The Gretton et al. 2012 citation is not in the citation ledger. Its record and abstract were verified on the JMLR
  page on 2026-12-14. The 2012 body was read on 2026-12-19 (`results/h21/cite-audit-neurips-20261219-r25.md`): the MMD as the distance
  between mean embeddings (Lemma 4), the biased V-statistic form used here (eq. 5) and the median distance as kernel
  width (Sec. 8, "this remains a heuristic") all hold. Gretton et al. take that median over the two samples being
  compared; one median over all failing routes' frames, shared by every pair, is this report's choice.
- The rule's grid is coarse (factors of 2). The pick, c = 0.25, was the only scale under the line.
- j184 was chosen after j183's score. Its reason is label-free, and its row was committed before its output. But its
  author had read j183's score.
- The diagnostic rerun of j183 (`diag/`) was made after j183's score and before j184's row. It added two printed
  numbers and reproduced j183's axes exactly (best match 1.00 for all 10).
- Pair copies across seeds inflate route-level groupings on H21b (`results/h21/seed-repeat-inflation/report.md`).
- The tried count: 319 on `origin/main` (`ca0448d`), then j183 and j184 as 320 and 321. They were first scored as 325 and
  326; the rescore under the new numbers is byte-identical apart from the try label (checked with `diff`).

## Files and cost

- `commands.sh` lists the commands in order (bash).
- `axes/` holds the sources, the pools and the rivals.
- `report-*.json` holds the sprint scores, and `rankavg-*.json` the rank-averaged scores.
- `*-labelfree.txt`, `diag/j183-rerun.txt` and `*-score.txt` hold the printed output.
- `match.py`, `summary.py` and `floor.py` are copied from `results/h21/j123/`.

All times are measured wall-clock on the laptop CPU:

| step | wall-clock |
|---|---|
| j183 label-free run (gates, rule over 5 scales, kernel on 8,329 frames) | 5.3 s |
| j183 score | 2.1 s |
| j184 label-free run | 4.7 s |
| j184 score | 2.3 s |
