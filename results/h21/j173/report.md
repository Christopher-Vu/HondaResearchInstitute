# j173-j174: ordinal-pattern (Bandt-Pompe) histograms of frame trajectories (exploratory, dev, H21b only)

Laptop worker 20261214-020445-8045, 2026-12-14. **No lead.** Neither scored row's rank-averaged difference from m23 has
its 95% interval above zero: j173 −0.092 [−0.241, −0.0004] and j174 −0.076 [−0.224, +0.050] (both measured). j173's
interval lies just below zero, so on H21b it ranks the failure types worse than m23. There is no
`heldout-protocol.md`. The family stopped after 2 of its 5 tries under its stop rule. By this worker's count H21b has
now been read by 317 tries (`origin/main` holds 315). So nothing here is a result. H27 was not read.

Describing a route by how often each local up-and-down shape occurs gives a grouping unlike m23's. It scores in the
same band as the other frame rows: 0.197 and 0.212 rank-averaged (measured), against m23's 0.288. Like j71 to j159, it
keeps m23's level on CustomObstacles and Wall and loses PedestriansOnRoad.

## Which family, and why

`grep -i` in `VARIANTS.md` (2026-12-14) for ordinal, permutation entropy and Bandt found nothing. "Recurrence" found
only a candidate list, not a row, and recurrence quantification (RQA, j163) is an unscored script on another branch.
So this is a new family.

An ordinal pattern takes D values of a series at a fixed delay tau and keeps only their rank order. Bandt and Pompe
2002 (Phys. Rev. Lett. 88, 174102) introduced the patterns and the permutation entropy for consecutive values. Its
abstract speaks of comparing neighbouring values. A delay tau above 1 is a later extension. The ordpy paper (Pessa and
Ribeiro 2021, Chaos 31, 063110) says the original was restricted to tau = 1 and credits the delay to Cao et al. 2004 and
Zunino et al. 2010, which were not checked. None of these is in `upstream-99p/docs/CITATION_AUDIT.md`; see
`results/h21/cite-audit-methods-20261214-r21.md`. For example, (4, 7, 9) and
(1, 50, 51) are both "rising", and (9, 10, 6) is "middle, high, low". With D values there are D! possible orders. A
series becomes a histogram over these orders. The entropy of that histogram is the permutation entropy.

| family | what a route is | what it ignores |
|---|---|---|
| DTW, j53-j55 | its full sequence of frames | nothing; time may stretch inside a band |
| temporal motifs, j71-j73 | the short z-normalised stretches it shares with other routes | windows that recur nowhere |
| SAX, j158-j159 | one word per component: each segment's mean binned by its level, in time order | differences inside one symbol step |
| **ordinal patterns, j173-j174** | **per coordinate, how often each rank order of D consecutive values occurs** | **level, scale and when in the run-up a shape occurs** |

So SAX records where the trajectory sits. Ordinal patterns record only the shape of local up-and-down movement. Any
increasing map of a coordinate leaves the encoding unchanged (a test checks shift and positive scale).

## Method

The script is `src/discovery/j173_ordinal.py`. The tests are in `tests/test_j173_ordinal.py` (8 pass, measured). It uses
numpy and scipy and adds no dependency. `commands.sh` lists every command in order.

- **Cache keys (checked on the files).** `results/savio/f2d-h21b/pool/frames.npz` holds `frames` (593, 4, 50, 896,
  float16), `layers` [5, 8, 10, 20], `site` `driving_queries`, `n_frames` (21 to 50), `route_id` and `meta`.
  `results/savio/f2d-h21b/pool/cache-w50.npz` holds `driving_queries` (593, 3, 24, 896). Index 1 of its second axis is
  the 50-frame window mean, and m15 reads layer 8 of it.
- **Frames.** Each valid frame, `frames[:, layers.index(8), 50 − n_frames:]`, goes into m15's space (standardised PCA
  32) by j51's `m15_frame_clouds`, through j123's `route_clouds`. That gives 29,279 frames, 8,329 of them from the 174
  failing routes. All 26 routes under 50 frames are failing routes. The script stops unless j158's three gates pass:
  the two files agree on routes and outcomes; the frame space's route points equal m15's points (measured gap
  0.000111); Ward on m15's points reproduces `m15-source.json`.
- **Patterns.** For each of the first P coordinates, every window of D values at delay tau becomes the permutation
  that sorts it, numbered by its lexicographic rank (a rising window is 0). Ties go to first occurrence: of two equal
  values, the earlier one ranks lower. No window had a tie (measured).
- **Distance and grouping.** A route is its P normalised D!-bin histograms. The distance between two failing routes
  is the Jensen-Shannon distance (base 2) of the concatenated histograms divided by P. That is the square root of the
  mean, over coordinates, of the per-coordinate Jensen-Shannon divergence. Average linkage on the 174 failing routes
  gives one tree, cut on m15's schedule (cuts 2, 3, 5, then more until 10 distinct axes). The source is pooled with
  whole-route L8, source first.
- **j173: D, tau and P by a label-free rule** committed before any H21b output (`dfdb5b3`):
  1. tau is the smallest delay in 1, 2, 3 at which, at D = 3, the median coordinate has at most half of its windows
     monotone (rising or falling). Half is a random walk's share; above it, the patterns mostly say that a trend
     continues.
  2. D is the largest of 3, 4, 5 at which a failing route's histogram has at most half of its bins empty (median).
  3. P is chosen from 4, 8, 16 and 32: the fewest groups of 1 or 2 routes over cuts 2 to 12, then the highest
     stability, then the larger P.

  The rule reads no m15 or m23 match. It chose tau = 1, D = 4 and P = 8.
- **j174: one change.** Every route reads only its last 21 valid frames (`--last 21`; 21 is the fewest any route has),
  with D, tau and P kept (`--fixed 8 4 1`). The recipe and row were committed (`00da944`) before any j174 output. The
  reason is label-free and is given in the next section.

## Label-free checks before each score (measured)

The rule's numbers, from j173's run:

| step | candidates | measured | chosen |
|---|---|---|---|
| tau: median share of monotone windows at D = 3 | 1 / 2 / 3 | 0.488 / 0.442 / 0.394 | 1 (line 0.5) |
| D: median share of empty bins in a route's histogram | 3 / 4 / 5 | 0.000 / 0.208 / 0.717 | 4 (line 0.5) |
| P: groups of 1 or 2 routes, cuts 2 to 12 | 4 / 8 / 16 / 32 | 58 / 52 / 62 / 61 | 8 |
| P: stability, 80% subsamples | 4 / 8 / 16 / 32 | 1.00 at every P | |

| check | j173 (all frames) | j174 (last 21 frames) |
|---|---|---|
| windows per failing route | 18 to 47 (median 47) | 18 |
| patterns used, per coordinate (of 24) | all 24 | all 24 |
| empty-bin share of a route's histogram, median per coordinate | 0.21 to 0.25 | 0.50 to 0.54 |
| permutation entropy / log 24, median route | 0.83 to 0.86 | 0.71 to 0.73 |
| distance range (median) | 0.338 to 0.735 (0.475) | 0.486 to 0.849 (0.672) |
| Spearman, distance with m15 point distance | 0.19 | 0.13 |
| cut 2 / cut 5 group sizes | 173, 1 / 166, 4, 2, 1, 1 | 160, 14 / 157, 8, 5, 3, 1 |
| groups of 1 or 2 routes, cuts 2 to 12 | 52 | 37 |
| source sizes | 173, 1, 171, 2, 166, 4, 1, 165, 1, 159 | 160, 14, 13, 1, 157, 8, 5, 3, 153, 4 |
| stability, 80% subsamples, median | 1.00 | 0.74 |
| co-membership Spearman with m15's (Ward's) / m23's | −0.07 / −0.06 | −0.05 / −0.04 |
| m15's 7-, 8-, 4-, 3-route groups in the source | 0.04, 0.05, 0.03, 0.02 | 0.22, 0.05, 0.14, 0.17 |
| pool sizes | 173, 1, 8, 2, 12, 116, 4, 38, 1, 5 | 160, 14, 8, 1, 12, 116, 8, 38, 5, 5 |

- **j173 peeled short routes, not shapes.** Average linkage split one route off at a time. The small groups held routes
  of 22; 21 and 21; four 50-frame routes; 25; and 27 frames. 11 of the 26 routes under 50 frames sat in groups under
  10 at cut 12. A route's frame count and its mean distance to the others had a Spearman of −0.33
  (`j173-short-routes.txt`). A 24-bin histogram from 18 windows is noisier than one from 47. So a short route sits far
  from every other route, whatever its dynamics. That is the reason for j174.
- **j174 removed the peeling but not the noise.** With 18 windows each, the routes now split 160 and 14 at cut 2. But
  half of each route's 24 bins are empty, and stability fell from 1.00 to 0.74.
- **Stability 1.00 in j173 says little.** A large group that holds almost every route matches itself in any
  subsample. The singletons are the axes that move (one at 0.00).
- **Both groupings are unlike m23's.** Co-membership with m23's is about zero in both rows.

## Scores (measured, H21b, 593 routes, 174 failing)

Scoring follows `results/h21/j123/commands.sh`. It uses the pair manifest with the `-sNN` suffix stripped and 2,000
pair replicates. Brackets are 95% intervals, and p is one-sided. The floor-ratio margin is freeze-rule candidate B,
from `floor.py`. It is descriptive and did not enter any decision.

| id | top-10 (CustomObstacles / Wall / PedestriansOnRoad) | top-10 minus B3-behaviour | top-10 minus m23 | rank-averaged (per unit), minus B3-behaviour / minus m23 | floor ratio; margin over m23 | methods tried |
|---|---|---|---|---|---|---|
| j173 | 0.269 (0.210 / 0.529 / 0.068) | +0.117 [−0.025, +0.276], p 0.061 | −0.125 [−0.318, +0.000], p 0.998 | 0.197 (0.183 / 0.350 / 0.057): +0.081 [−0.006, +0.179] / −0.092 [−0.241, −0.0004] | 1.350; −0.757 [−1.689, +0.046] | 315 + 1 |
| j174 | 0.278 (0.235 / 0.529 / 0.068) | +0.125 [−0.012, +0.291], p 0.042 | −0.117 [−0.288, +0.053], p 0.867 | 0.212 (0.224 / 0.353 / 0.060): +0.096 [+0.004, +0.207] / −0.076 [−0.224, +0.050] | 1.382; −0.725 [−1.581, +0.199] | 315 + 2 |

The rivals were scored on the same manifest and bootstrap. m23 is at 0.288 rank-averaged (0.189 / 0.351 / 0.325;
top-10 0.395). B3-behaviour is at 0.116 and B3-infraction at 0.252. Both rows have a recall at Jaccard 0.5 of 0.33.
j173's decoy hit rate is 0.1, and j174's is 0.0.

## Reading

- **Ordinal-pattern histograms do not group failing routes better than m23 on H21b.** Both rows are below m23 at the
  point estimate. j173's interval is just below zero, and j174's includes zero. j174 is above B3-behaviour, with an
  interval above zero. j173's interval reaches just below zero.
- **The encoding is short of data per route.** A route has at most 47 windows per coordinate, against 24 bins at
  D = 4. D = 3 has only 6 bins, but at D = 3 average linkage again gives one large group with single routes peeled off
  (report-only output of both runs). The rule's D step chose 4 because D = 4 still left most bins filled.
- **The frame rows sit in one band.** DTW under Ward, the codebook bags, the wavelet rows, the frame mixtures, SAX
  and this family all score 0.17 to 0.22 rank-averaged (measured, from their reports and rows). They keep
  CustomObstacles and Wall at the level that the whole-route L8 axes in every pool give, and lose PedestriansOnRoad.

## Why the family stopped

The stop rule (copied from j123) stops after two tries at or below m23 whose intervals include or are below zero, with
no label-free sign of a different grouping.

- **j174 was the label-free sign that j173 left, and it scored in the same band** (0.212 against 0.197).
- **One variation groups visibly differently: tau = 3 at 21 frames.** j174's report-only output gives 170, 4, 134, 36,
  97, 37, 21, 15 and more. The rule's tau step also sat just under its line (0.488 against 0.5). This worker does not
  count it as a new sign, for two reasons. tau = 3 leaves 12 windows per route for 24 bins, which makes the shortage
  above worse. And it is an edge of the same fixed rule. The orchestrator may judge otherwise.

## Not run

- **tau = 3 at 21 frames.** See above.
- **Permutation entropy as a feature.** The brief allowed it as an option. It is one number per coordinate and is
  printed as a diagnostic. With 18 to 47 windows, its spread across routes would partly reflect window count, so it
  was not added.
- **Pooling windows across coordinates.** One histogram over all P coordinates would have more windows per bin, but
  it would be a new encoding, not one change.
- **Ward linkage.** Ward on the Jensen-Shannon distance has a footing, because the squared distance can be embedded in
  a Euclidean space. But no label-free output pointed to the linkage. The peeling came from the window count.

## Limits

- This is dev-only and post-selection. By this worker's count, H21b has been read by 317 tries. SimLingo's outcomes
  were read before scoring.
- The Bandt and Pompe 2002 citation is not in the citation ledger. Its record and abstract were checked on 2026-12-14
  (`results/h21/cite-audit-methods-20261214-r21.md`). Its body was not read. The report credits it with tau = 1
  only. That the test's series (4, 7, 9, 10, 6, 11, 3) is the paper's example is unverified.
- The rule's tau choice sits on its line (0.488 against 0.5), so it is fragile.
- j174 was chosen after j173's score. Its reason is label-free, and its row was committed before its output. But its
  author had read j173's score.
- `short_routes.py` was written after j173's first label-free output and before any score.
- In j174 the `failing_routes_under_50_frames` diagnostic reads 174, because every route was cut to 21 frames after the
  gates. It is not a data change.
- Pair copies across seeds inflate route-level groupings on H21b (`results/h21/seed-repeat-inflation/report.md`).
- The tried count is this worker's own. `origin/main` (`725c6c9`) holds 315. Of the `origin/lw/*` branches ahead of it
  (checked 2026-12-14), none adds a scored row; j163 (RQA) and j168 (VLAD) were unscored wip scripts. The orchestrator
  reconciles.

## Files and cost

- `commands.sh` lists the commands in order (bash).
- `axes/` holds the sources, the pools and the rivals.
- `report-*.json` holds the sprint scores, and `rankavg-*.json` the rank-averaged scores.
- `*-labelfree.txt`, `j173-short-routes.txt` and `*-score.txt` hold the printed output.
- `short_routes.py` is the label-free frame-count check.
- `match.py`, `summary.py` and `floor.py` are copied from `results/h21/j123/`.

All times are measured wall-clock on the laptop CPU:

| step | wall-clock |
|---|---|
| j173 label-free run, rule included | 3.5 s |
| j173 score | 2.1 s |
| j174 label-free run | 2.5 s |
| j174 score | 2.3 s |
