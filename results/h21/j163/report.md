# j163-j164: recurrence quantification analysis (RQA) of frame trajectories (exploratory, dev, H21b only)

Laptop worker 20261214-020422-10375, 2026-12-14. **No lead.** Neither scored row's rank-averaged difference from m23
has its 95% interval above zero: j163 −0.091 [−0.221, −0.002] (wholly below zero) and j164 −0.081 [−0.222, +0.021]
(both measured). So there is no `heldout-protocol.md`. The family stopped after 2 of its 5 tries under its stop rule.
H21b has now been read by 319 tries (j163 and j164 are tries 318 and 319; renumbered 2026-12-14 because j173 and j174 (another worker) landed on main first as tries 316 and 317). So nothing here is a
result. H27 was not read.

Describing each route by how its trajectory revisits its own earlier states gives groupings unlike m23's. They score
in the same band as the other frame rows: 0.198 and 0.207 rank-averaged (measured), against m23's 0.288. Both keep
Wall at m23's level and CustomObstacles near it, and both lose PedestriansOnRoad.

## Which family, and why

`grep -i` in `VARIANTS.md` (2026-12-14) found 2 "recurrence" lines (j71's stop note and j138's family line) and no
"RQA". So no row had described a route by its recurrence plot.

A recurrence plot of a route marks every pair of its frames (i, j) that lie within a distance eps of each other.
Recurrence quantification analysis sums the plot up in six numbers. Marwan, Romano, Thiel and Kurths 2007 (Physics
Reports 438:237-329) defines all six. The measures built on recurrence density and diagonal lines go back to Zbilut and
Webber, among them Webber and Zbilut 1994 (J. Appl. Physiol. 76:965-973). Laminarity and trapping time come from
Marwan, Wessel, Meyerfeldt, Schirdewan and Kurths 2002 (Phys. Rev. E 66:026702). None of the three is in
`upstream-99p/docs/CITATION_AUDIT.md`. The attributions were checked against the 2002 and 2007 texts in
`results/h21/cite-audit-methods-20261214-r21.md`. Which of RR, DET, L and ENTR the 1994 paper itself defines is
unverified, because its body is closed:

- **RR**, recurrence rate: the share of frame pairs that are close.
- **DET**, determinism: the share of close pairs that lie on diagonal lines. A diagonal line means the route retraces
  an earlier stretch in step.
- **L**, the mean length of those diagonal lines, and **ENTR**, the entropy of their lengths.
- **LAM**, laminarity: the share of close pairs on vertical lines. A vertical line means the route stays put.
- **TT**, trapping time: the mean length of those vertical lines.

| family | what a route is | how two routes are compared |
|---|---|---|
| DTW, j53-j55 | its full sequence of frames | frame against frame, with time allowed to stretch |
| temporal motifs, j71-j73 | windows that recur across failing routes | shared windows |
| DMD, j56-j58 | one linear operator fitted to its frames | distance between operators or their eigenvalues |
| persistent homology, j59-j61 | the shape of its frame cloud, time order dropped | distance between landscapes |
| SAX, j158-j159 | one coarse word per component, in time order | sum of MINDIST |
| **RQA, j163-j164** | **six numbers on how it revisits its own states** | **Euclidean distance of the six, standardised** |

RQA compares each route only with itself. Where a route sits in the space, and in which direction it moves, does not
enter. Only the pattern of its revisits does.

## Method

The script is `src/discovery/j163_rqa.py`. The tests are in `tests/test_j163_rqa.py` (8 pass, measured). It uses numpy
and scipy and adds no dependency. `commands.sh` lists every command in order.

- **Cache keys (checked on the files).** `results/savio/f2d-h21b/pool/frames.npz` holds `frames` (593, 4, 50, 896,
  float16), `layers` [5, 8, 10, 20], `site` `driving_queries`, `n_frames` (21 to 50), `route_id`, `meta` and
  `ego_speed` (unused). `results/savio/f2d-h21b/pool/cache-w50.npz` holds `driving_queries` (593, 3, 24, 896). Index 1
  of its second axis is the 50-frame window mean, and m15 reads layer 8 of it.
- **Frames.** Each valid frame, `frames[:, layers.index(8), 50 − n_frames:]`, goes into m15's space (standardised PCA
  32) by j51's `m15_frame_clouds` through j123's `route_clouds`, as in j123 and j158. That gives 29,279 frames, 8,329 of
  them from the 174 failing routes. W is every valid frame of a route (21 to 50). All 26 routes with fewer than 50
  frames are failing routes. The three gates of j158 pass (route-point gap 0.000111, measured).
- **Recurrence plot.** On the first d components, Euclidean, with no time-delay embedding (a frame is already a
  d-dimensional state) and the line of identity left out. Diagonal lines are counted in one triangle, since the plot is
  symmetric. One minimum line length, lmin, serves diagonal and vertical lines.
- **j163.** eps is the q-quantile of all within-route frame distances of all 593 routes, so no failure label enters.
  The six measures are standardised over all 593 routes. The distance between two failing routes is the Euclidean
  distance of their six standardised measures. Average linkage on the 174 failing routes gives one tree, cut on m15's
  schedule. The source is pooled round-robin with whole-route L8, source first. d, q and lmin come from a label-free
  rule committed before any H21b output (`bd95631`). The grid is d in 4, 8, 16, 32, q in 0.05, 0.10, 0.20 and lmin in 2,
  3. A setting is admissible when at most 10% of failing routes lack a diagonal or a vertical line of length lmin and
  every measure varies. Among those, the rule takes the fewest groups of 1 or 2 routes over cuts 2 to 12, then
  stability, then lmin 2, then q nearest 0.10, then the larger d. It chose d = 32, q = 0.20 and lmin = 2 (eps 4.95).
- **j164.** One change: each route gets its own eps, the 0.20-quantile of its own frame distances. Every route then
  revisits at the same rate, and the other five numbers describe only how the revisits are arranged. d, q and lmin stay
  at j163's values. The rule was committed (`e502bc0`) before any j164 output, and the change left j163's axes
  byte-identical (rerun checked).

The tests check six things:

- RR, both line histograms, DET, L, ENTR, LAM and TT match a 6-frame plot counted by hand.
- Diagonal and vertical line lengths match a brute-force loop on random plots of 2 to 50 frames.
- A period-10 orbit has DET above 0.9 and white noise below 0.3, at the same recurrence rate.
- Failing routes of three planted dynamics (orbit, stay-then-jump, noise) are grouped back exactly at cut 3, in 3 of
  3 draws.
- The axes hold failing routes only, reordering passing routes changes nothing, and passing routes do enter eps.
- With per-route eps every route's RR is q, and with pooled eps it is not.

## Label-free checks before each score (measured)

The rule's grid, from j163's run. At q 0.05 and 0.10, 11% to 71% of the failing routes lack a line of length lmin, so
only the 8 settings at q 0.20 are admissible.

| d (q 0.20) | 4 | 8 | 16 | 32 |
|---|---|---|---|---|
| groups of 1 or 2, cuts 2 to 12, lmin 2 / lmin 3 | 11 / 16 | 16 / 14 | 28 / 15 | **7** / 17 |
| stability, lmin 2 / lmin 3 | 1.00 / 0.96 | 0.95 / 1.00 | 0.98 / 0.95 | **0.86** / 0.90 |

| check | j163 (pooled eps) | j164 (own eps) |
|---|---|---|
| eps | 4.95 for every route | 0.29 to 12.35 (median 6.20) |
| RR over failing routes, 0 / 50 / 100% | 0.018 / 0.102 / 1.000 | 0.200 / 0.200 / 0.204 |
| Spearman of RR with the other five measures | 0.35 to 0.75 | −0.07 to 0.06 |
| Spearman among DET, L, ENTR, LAM, TT | 0.65 to 0.93 | 0.84 to 0.96 |
| Spearman of the measures with frame count | 0.12 to 0.35 | −0.11 to 0.12 |
| recurrence points within 3 frames of the diagonal (cells there: 0.121) | 0.241 | 0.362 |
| Spearman, RQA distance with m15 point distance | 0.55 | 0.065 |
| cut 2 / cut 5 group sizes | 145, 29 / 69, 54, 22, 22, 7 | 168, 6 / 150, 17, 5, 1, 1 |
| groups of 1 or 2 routes, cuts 2 to 12 | 7 | 32 |
| source sizes | 145, 29, 123, 22, 69, 54, 22, 7, 5, 2 | 168, 6, 167, 1, 150, 17, 5, 1, 140, 10 |
| stability, 80% subsamples, median | 0.86 | 1.00 |
| co-membership Spearman with m15's (Ward's) / m23's | 0.43 / 0.09 | −0.08 / −0.05 |
| pool sizes | 145, 29, 8, 154, 22, 12, 69, 116, 54, 38 | 168, 6, 8, 1, 12, 116, 17, 38, 5, 1 |
| m23's axes in the pool | 0.88, 0.25, 1.00, 0.28, 1.00, 1.00, 0.49, 1.00, 0.13, 0.62 | 0.93, 0.25, 1.00, 0.08, 1.00, 1.00, 0.49, 1.00, 0.11, 1.00 |

- **Under one pooled eps, RQA partly measures how far a route moves.** A route that barely moves has every frame
  pair within eps, so its RR reaches 1.0 and its lines grow long. RR then drags the other numbers with it. The RQA
  distance follows m15's point distance (Spearman 0.55), and the grouping is partly m15's (co-membership 0.43).
- **Own-route eps removes that, and leaves little.** With every route at RR 0.20, the RQA distance has nothing to do
  with m15's (0.065). The five remaining numbers move almost as one (0.84 to 0.96), and average linkage peels small
  groups off one group of 168. Those small groups are short routes: the 6-route group at cut 2 holds routes of 22 to
  32 frames, and the 5-route group at cut 5 holds routes of 27 to 32. The pool carries two single-route axes.
- **Recurrences crowd the diagonal.** The share of recurrence points within 3 frames of the diagonal is 2 to 3 times
  the share of cells there. Neighbouring frames are close, so part of DET and LAM counts slow motion, not revisits.
- **Both groupings are unlike m23's** (co-membership 0.09 and −0.05).

## Scores (measured, H21b, 593 routes, 174 failing)

Scoring follows `results/h21/j123/commands.sh`. It uses the pair manifest with the `-sNN` suffix stripped and 2,000
pair replicates. Brackets are 95% intervals, and p is one-sided. The floor-ratio margin is freeze-rule candidate B,
from `floor.py`. It is descriptive and did not enter any decision.

| id | top-10 (CustomObstacles / Wall / PedestriansOnRoad) | top-10 minus B3-behaviour | top-10 minus m23 | rank-averaged (per unit), minus B3-behaviour / minus m23 | floor ratio; margin over m23 | methods tried |
|---|---|---|---|---|---|---|
| j163 | 0.293 (0.242 / 0.529 / 0.107) | +0.141 [+0.008, +0.304], p 0.016 | −0.102 [−0.262, +0.030], p 0.831 | 0.198 (0.191 / 0.313 / 0.089): +0.082 [+0.012, +0.163] / −0.091 [−0.221, −0.002] | 1.533; −0.574 [−1.301, +0.201] | 317 + 1 |
| j164 | 0.290 (0.210 / 0.529 / 0.130) | +0.138 [+0.003, +0.307], p 0.019 | −0.105 [−0.289, +0.040], p 0.866 | 0.207 (0.178 / 0.351 / 0.093): +0.092 [+0.010, +0.204] / −0.081 [−0.222, +0.021] | 1.305; −0.802 [−1.655, +0.015] | 317 + 2 |

The rivals were scored on the same manifest and bootstrap. m23 is at 0.288 rank-averaged (0.189 / 0.351 / 0.325;
top-10 0.395). B3-behaviour is at 0.116 and B3-infraction at 0.252. Both rows have a recall at Jaccard 0.5 of 0.33 and
a decoy hit rate of 0.0.

## Reading

- **RQA does not group failing routes better than m23 on H21b.** Both rows are below m23 at the point estimate.
  j163's interval is wholly below zero, and j164's includes zero. Both are above B3-behaviour, with intervals above
  zero.
- **The two groupings differ, and the scores do not.** j163 groups partly like m15 and j164 not at all, yet both land
  near 0.20 rank-averaged. j164 matches m23 on Wall (0.351), and j163 is level with m23 on CustomObstacles (0.191
  against 0.189). Both lose PedestriansOnRoad (0.089 and 0.093 against 0.325), as every frame row since j71 did.
- **The frame rows sit in one band.** DTW under Ward (j54, j55), the codebook bags (j108 to j124), the wavelet rows
  (j103, j104), the frame mixtures (j128 to j149), the SOM (j153, j154), SAX (j158, j159) and now RQA score 0.17 to
  0.22 rank-averaged (measured, from their reports and rows).

## Why the family stopped

The stop rule (copied from j123) stops after two tries at or below m23 whose intervals include or are below zero,
with no label-free sign of a different grouping.

- **j164 was the label-free sign that j163 left**: the recurrence rate was tied to how far a route moves. j164 grouped
  differently and scored the same.
- **The output left after j164 points at route length and slow motion, not at a new grouping.** Its small groups are
  short routes. The crowding near the diagonal suggests a wider Theiler window (an exclusion band around the diagonal,
  so that neighbouring frames do not count as revisits). But nothing in the output says that would group the routes
  unlike j163 and j164.

## Not run

- **A Theiler window wider than 1.** See above. It is the most natural next knob if the family is reopened.
- **Time-delay embedding.** Each frame is already a 32-dimensional state, and no output pointed to it.
- **Another linkage.** The RQA distance is Euclidean, so Ward would be valid. But no output pointed to it, and the
  brief fixes average linkage.

## Limits

- This is dev-only and post-selection. H21b has been read by 319 tries. SimLingo's outcomes
  were read before scoring.
- The RQA citations (Marwan et al. 2007; Marwan et al. 2002; Webber and Zbilut 1994) are not in the citation ledger.
  Their attributions were checked on 2026-12-14 (`results/h21/cite-audit-methods-20261214-r21.md`). What the 1994
  paper itself defines is unverified.
- Pooling within-route distances to set eps weights long routes more, since a route of N frames gives N(N − 1)/2
  pairs.
- The rule's chosen setting had the lowest stability of the admissible ones (0.86 against 0.90 to 1.00), because
  near-singletons came first in its order.
- j164 was chosen after j163's score. Its reason is label-free, and its rule was committed before its output. But its
  author had read j163's score.
- Pair copies across seeds inflate route-level groupings on H21b (`results/h21/seed-repeat-inflation/report.md`).
- The tried count: `origin/main` (`725c6c9`) held 315 after j159, then j173 and j174 landed first as 316 and 317, so j163 and j164 are 318 and 319 (renumbered 2026-12-14 because j173 and j174 (another worker) landed on main first as tries 316 and 317; scores rerun, byte-identical apart from the try number). Of the `origin/lw/*` branches
  ahead of it (fetched 2026-12-14), none adds a scored row. The orchestrator reconciles.

## Files and cost

- `commands.sh` lists the commands in order (bash). The label-free runs took 7.9 s and 2.3 s, and the scores 2.3 s and
  2.1 s (measured, laptop).
- `axes/` holds the sources, the pools and the rivals.
- `report-*.json` holds the sprint scores, and `rankavg-*.json` the rank-averaged scores.
- `*-labelfree.txt` and `*-score.txt` hold the printed output.
- `match.py`, `summary.py` and `floor.py` are copied from `results/h21/j123/`.
