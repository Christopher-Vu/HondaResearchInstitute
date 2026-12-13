# j133-j134: Poincare-ball embedding of the routes' neighbour graph (exploratory, dev, H21b only)

Laptop workers 20261212-093455-19536 (first source), 20261212-143738-6363 (finished source, tests, recipe),
20261212-193609-13444 (j134's option), 20261213-004116-14359 (section header and this draft), 20261213-054630-10450
(both label-free runs, uncommitted at its usage limit) and 20261213-110009-7273 (check of those runs, both rows, both
scores, stop, this report), 2026-12-12 to 2026-12-13. **No lead.** Neither row's rank-averaged difference from m23 has
its 95% interval above zero: j133 −0.092 [−0.241, −0.000] and j134 −0.114 [−0.241, −0.005] (both measured, both
below zero). So there is no `heldout-protocol.md`. The family stopped after 2 of its 5 tries under its stop rule. By
this worker's count H21b has now been read by 310 tries, so nothing here is a result. H27 was not read.

The Poincare embedding does not keep the shape of the routes. Grouped by distance in the ball (j133), the failing
routes split into one group of about 170 and single routes, because the distance mostly records how deep each route
sits. Grouped by direction (j134), they split into balanced groups that are unlike m15's and unstable. Both rows score
like every recent family: CustomObstacles and Wall at m23's level, PedestriansOnRoad lost.

## Which family, and why

No earlier row embeds routes in a negatively curved space: `grep -i "hyperbolic\|poincar"` over
`docs/research/experiments/f2d-dev-simlingo/VARIANTS.md`, `docs/`, `research/` and `results/h21/` found nothing
(2026-12-13).

A tree with branching b has b^depth leaves. In a few flat (Euclidean) dimensions those leaves must crowd together. The
volume of a hyperbolic ball grows exponentially with its radius, so a tree fits there with low distortion. Poincare
embeddings (Nickel and Kiela 2017) use this. The citation is not in `upstream-99p/docs/CITATION_AUDIT.md`, so it is
unverified. In the Poincare ball a point's radius stands for its depth in a hierarchy, and its direction stands for its
branch. If the failing routes form nested families, such an embedding might keep m15's small groups apart from the
large cloud beside them.

The two nearest geometry families differ from it:

- **j78 (diffusion maps)** builds a dense Gaussian kernel on the 174 failing routes, with a width each route sets from
  its 7th nearest failing route. It embeds the kernel's random walk in flat diffusion coordinates. A distance there says
  how easily the walk travels between two routes.
- **j86 (Grassmannian)** uses no graph. Each route is the subspace its frames span.
- **j133** reads only m15's window mean, as m15 does. It builds an unweighted neighbour graph on all 593 routes and fits
  the graph's hop order in the curved ball.

## Method

The script is `src/discovery/j133_hyperbolic.py`. The tests are in `tests/test_j133_hyperbolic.py` (6 pass, 10 s, measured). It uses
torch, numpy, scipy and sklearn and adds no dependency. The exact commands are in `commands.sh`.

- **Cache keys (checked on the file).** `results/savio/f2d-h21b/pool/cache-w50.npz` holds `route_id`, `meta`
  (`success`; 174 of 593 routes fail) and `driving_queries` (593, 3, 24, 896). Index 1 of axis 1 is the 50-frame window
  mean, and layer 8 is read.
- **Points.** These are m15's exact Ward input: standardise, PCA 32 on all 593 routes, scores standardised (j91's
  `m15_points`). The script stops unless Ward on them reproduces `m15-source.json` exactly.
- **Graph.** Each route is joined to its 10 nearest routes, and an edge exists if either route is among the other's 10.
  The graph reads no outcome.
- **Fit.** Dimension 5. Every ordered pair joined by a path is a positive in each epoch. For each positive, 20 routes
  are drawn as negatives, and a draw counts only if it is more hops away than the positive. The loss is Nickel and
  Kiela's ranking loss. Riemannian stochastic gradient descent scales each gradient by (1 − |x|²)²/4 and pulls any
  point that leaves the ball back to radius 1 − 1e-5. The fit runs 100 epochs at rate 10 (the first 10 at rate 1), in
  float64 on one CPU thread with torch seed 0. These settings were set on synthetic graphs, not on H21b.
- **Grouping.** Average linkage on the failing routes' pairwise Poincare distances (j133) or on the angle between their
  directions from the ball's centre (j134). The tree is cut on m15's schedule (cuts 2, 3, 5, then 6, 7, ... until 10
  distinct axes, largest first within a cut). The pool puts the source first, then whole-route L8, as m23 does.
- **Scoring.** As `results/h21/j123/commands.sh`: `sprint_score.py` on the pair manifest with `-sNN` stripped, 2,000
  pair replicates, rivals B3-behaviour (primary) and m23, rank-averaged by `score_views.py`.

## Order of rows and scores

Each row was committed before its score, and no score of either row existed before that. The previous worker's
label-free output was saved uncommitted. This worker copied it and refitted the embedding once with the committed
code (72 s). The final loss (1.037) and the source and pool axes for both groupings were identical to the saved ones
(measured). j133's row went in `ef8cda8`, j134's row in `0920db6`, j133's score in `6cfb357` and j134's score in
`0237b9d`. So j134's row was fixed before j133's score was read, and its reason comes from label-free output only.
`2bd288c` added j134's option without changing j133's path: the fit is untouched, and the option defaults to the
Poincare distance.

## Label-free checks before each score (measured)

These come from `j133-labelfree.txt` and `j134-labelfree.txt`. Both rows share one graph and one embedding.

- **Graph.** 4,038 edges. Degree 10 at the least, 12 at the median and 38 at the most. One component, with a hop
  diameter of 8.
- **How tree-like the graph is.** Gromov's four-point delta measures how far a metric is from a tree; a tree has 0.
  Over 20,000 random quadruples of routes, the delta is at most 2 hops (0.25 of the diameter) and 0.35 on average. So
  the graph is only loosely tree-like.
- **How well the ball keeps the graph.** Mean average precision (MAP) asks, for each route, how high its graph
  neighbours rank among all routes by distance; 1 is perfect. The ball scores 0.393. A flat PCA with the same five
  dimensions scores 0.355, and the 32-dimensional points the graph was built from score 0.907. The Spearman of
  Poincare distance with hop distance is 0.78.
- **Where the failing routes sit.** Their radius is 0.596 at the least, 0.964 at the median and 0.999 at the most, so
  most sit near the rim of the ball.
- **What the distance records.** Over failing pairs, the Spearman of Poincare distance with m15's Euclidean distance
  is 0.0002, and with the two routes' summed depth (each route's distance from the centre, added) it is 0.784. The
  angle between two routes' directions has a Spearman of 0.080 with m15's distance.

| check | j133 (Poincare distance) | j134 (angle) |
|---|---|---|
| group sizes at cut 2 | 173, 1 | 89, 85 |
| group sizes at cut 3 | 172, 1, 1 | 89, 55, 30 |
| group sizes at cut 5 | 170 and four of 1 | 89, 55, 27, 2, 1 |
| group sizes at cut 12 | 159, 5 and ten of 1 | 85, 34, 15, 14, 12, 4, 3, 2, 2, 1, 1, 1 |
| source axis sizes | 173, 1, 172, 1, 170, 1, 1, 169, 1, 168 | 89, 85, 55, 30, 27, 2, 1, 88, 1, 53 |
| stability over 80% subsamples, median | 0.985 | 0.633 |
| co-membership Spearman with route-mean distance (Ward 0.59) | −0.05 | 0.10 |
| co-membership Spearman with m15 / m23 | −0.05 / −0.03 | 0.04 / 0.08 |
| m15's 7-, 8-, 4-, 3-route groups in the source | 0.04, 0.05, 0.02, 0.02 | 0.12, 0.09, 0.08, 0.25 |
| m15's small groups at any other dimension, neighbour count or seed, at most | 0.04, 0.12, 0.02, 0.02 | 0.29, 0.19, 0.17, 0.67 |
| pooled axis sizes | 173, 1, 8, 1, 12, 116, 1, 38, 1, 5 | 89, 166, 85, 8, 55, 30, 12, 116, 2, 38 |
| m23's axes found in the pool | 0.95, 0.25, 1.00, 0.08, 1.00, 1.00, 0.49, 1.00, 0.03, 1.00 | 0.95, 0.25, 1.00, 0.09, 1.00, 1.00, 0.49, 1.00, 0.07, 0.62 |

j133's high stability is the stability of a split that is nearly all one group. Its pool is m23's whole-route L8 axes,
one axis of 173 failing routes and four single routes. j134's source matches j133's at 0.01 to 1.00, so it is a
different grouping. Its pool holds m23's L8 axes and five balanced groups in place of m15's small ones. Average linkage
on m15's own Euclidean points also chains into one large group (172, 2, 169, 3, ...), so part of j133's shape comes
from average linkage, not only from the ball.

## Scores (measured, H21b, 593 routes, 174 failing)

Scoring follows `results/h21/j123/commands.sh`. It uses the pair manifest with the `-sNN` suffix stripped and 2,000
pair replicates. Brackets are 95% intervals, and p is one-sided. The floor-ratio margin is freeze-rule candidate B,
from `floor.py`. It is descriptive and did not enter any decision.

| id | top-10 (CustomObstacles / Wall / PedestriansOnRoad) | top-10 minus B3-behaviour | top-10 minus m23 | rank-averaged (per unit), minus B3-behaviour / minus m23 | floor ratio; margin over m23 | methods tried |
|---|---|---|---|---|---|---|
| j133 | 0.269 (0.210 / 0.529 / 0.068) | +0.117 [−0.025, +0.276], p 0.062 | −0.125 [−0.318, +0.000], p 0.997 | 0.197 (0.183 / 0.350 / 0.057): +0.081 [−0.006, +0.180] / −0.092 [−0.241, −0.000] | 1.192; −0.915 [−1.783, −0.153] | 308 + 1 |
| j134 | 0.275 (0.210 / 0.529 / 0.085) | +0.122 [+0.000, +0.289], p 0.025 | −0.120 [−0.298, +0.019], p 0.908 | 0.175 (0.177 / 0.274 / 0.073): +0.059 [+0.005, +0.136] / −0.114 [−0.241, −0.005] | 1.276; −0.831 [−1.551, +0.004] | 308 + 2 |

The rivals were scored on the same manifest and bootstrap. m23 is at 0.288 rank-averaged (0.189 / 0.351 / 0.325;
top-10 0.395, with PedestriansOnRoad 0.444). B3-behaviour is at 0.116 (top-10 0.152) and B3-infraction at 0.252
(top-10 0.287). Both rows have a recall at Jaccard 0.5 of 0.33. The decoy hit rate is 0.0 for j133 and 0.1 for j134.
The failing-only chance level is 0.112 for j133 and 0.122 for j134.

## Reading

- **A Poincare embedding of the routes' neighbour graph does not group failing routes better than m23 on H21b.** Both
  rows are below m23, and both rank-averaged intervals end at or below zero.
- **The pattern of j71 to j129 repeats.** CustomObstacles and Wall stay at m23's top-10 level (0.210 and 0.529),
  because the pool keeps m23's whole-route L8 axes. PedestriansOnRoad is lost (0.068 and 0.085, against m23's 0.444).
- **The premise did not hold, by label-free checks.** The graph is only loosely tree-like, and the ball keeps it
  little better than a flat embedding of the same size (MAP 0.39 against 0.36). In the ball the distance between two
  failing routes mostly records their depth, so j133 has no real groups to offer.
- **Removing depth gave real groups, but not useful ones.** j134's groups are balanced and unlike m15's, m23's and
  j133's, but unstable (0.63), and the score did not move: j134 is 0.022 below j133 rank-averaged.
- **The floor ratio agrees in sign.** Both margins are negative. j133's interval is wholly below zero, and j134's
  reaches just above zero (+0.004).

## Not run

- **Other dimensions, neighbour counts or seeds as rows.** They were run as report-only checks. They change j134's
  groups (its chosen axes are matched at 0.01 to 0.97 across them), but none brings back m15's 7-, 8- or 4-route
  groups (at most 0.29, 0.19 and 0.17), and none lifts the graph reconstruction near the points' own (MAP at most
  0.495, at 5 neighbours, against 0.907). Picking one would be tuning on the score.
- **Ward instead of average linkage on the Poincare distances.** Ward assumes a flat space, and the distance would
  still record depth. No label-free output points to it.
- **A pool order that brings a small source axis into the pool.** It would be chosen only because the post hoc
  readings of j91 to j129 say m15's small groups carry PedestriansOnRoad, so it would fit the score.

## Limits

- This is dev-only and post-selection. By this worker's count H21b has been read by 310 tries. SimLingo's outcomes
  were read before scoring.
- The Poincare fit is not the reference implementation. The hop order stands in for Nickel and Kiela's transitive
  closure, which an undirected neighbour graph does not have. The fit settings were set on synthetic graphs, not on
  H21b. Seed 0 only for the scored rows. The citation is unverified.
- j134's label-free output was run beside j133's and before either score. Its option was coded after an earlier,
  uncommitted j133 label-free run had been seen, so j134 is not blind to j133's label-free output; that is allowed by
  the stop rule.
- Pair copies across seeds inflate route-level groupings on H21b (`results/h21/seed-repeat-inflation/report.md`).
- The tried count (309, 310) is this worker's own. `origin/main` counts 304. j143, j144 and j145 on
  `origin/lw/20261213-054626-31695` take 305 to 307, and j148 on `origin/lw/20261213-054642-17529` takes 305. No other
  `origin/lw/*` branch in this clone counts past 304. The orchestrator reconciles on landing.

## Files and cost

- `commands.sh` lists the commands in order (bash), with which worker ran which.
- `axes/` holds the sources, the pools and the rivals.
- `report-*.json` holds the sprint scores, and `rankavg-*.json` the rank-averaged scores.
- `*-labelfree.txt` and `*-score.txt` hold the printed output.
- `match.py`, `summary.py` and `floor.py` are copied from `results/h21/j76/`.

All times are measured wall-clock on the laptop CPU, with other jobs running:

| step | wall-clock |
|---|---|
| tests (6) | 10 s |
| j133 label-free run (the source and 11 refits) | 46 min 56 s |
| j134 label-free run (the same) | 46 min 46 s |
| check of the saved output (one fit, both groupings) | 72 s |
| j133 score | 2.0 s |
| j134 score | 2.3 s |
