# j67-j68: community detection on a mutual nearest-neighbour graph of failing routes (exploratory, dev, H21b only)

Laptop worker 20261209-192924-17486, 2026-12-09. **No lead.** Neither row's rank-averaged difference from m23 has its
95% interval above zero: j67 −0.101 [−0.253, +0.062] and j68 −0.051 [−0.143, +0.089] (both measured). So there is no
`heldout-protocol.md`. The family stopped after 2 of its 5 tries under its stop rule. H21b has now been read by 271
tries, so nothing here is a result. H27 was not read.

## Which family, and why

The brief's first family was local residuals: subtract from each failing route the mean of its k nearest passing
routes, then group the residuals. That was already run as j05 (10 nearest passing routes, PCA 32, Ward), j11 (the same
residual at unit length), j13 (minus a local tangent projection), j14 (neighbours matched on early-route context),
j30 (matched on driving) and m38 (j05 on the w50 L8 window, m15's input). So this section ran the brief's fallback.
`grep -i` for leiden, louvain and community found no earlier row. The nearest rows cut a nearest-neighbour graph with
spectral clustering at a fixed number of groups (m12, m03's spectral variant; j45-j47 on a self-expression graph).
Community detection instead picks the number of groups itself, by modularity: the share of edges that fall inside
groups minus the share expected by chance.

## Method

The script is `docs/research/experiments/f2d-dev-simlingo/j67_community.py`; tests are in
`tests/test_j67_community.py` (5 pass). The input is m15's point for each of the 174 failing routes (window mean of L8
`driving_queries`, standardised, PCA 32 fitted on all routes, scores standardised). Two failing routes are linked when
each is among the other's 10 nearest (Euclidean, unweighted). Louvain (Blondel et al. 2008, networkx 3.6.1
`louvain_communities`, seed 0) splits the graph. Leiden (Traag et al. 2019) is not installed here: there is no
leidenalg or igraph, and networkx's `leiden_communities` only hands the work to backends that are absent. Traag et
al. show that Louvain communities can be badly connected and, in the worst case, disconnected; Leiden guarantees
connected communities. Here each community is split into its connected parts, which removes only the disconnected case
(corrected 2026-12-20, cite audit r27; this text said the split handles "the defect Leiden fixes"). One-route parts are not axes. Axes come from resolution gamma = 1, then 2, 4, 8, ... until 10
distinct ones (on H21b all 10 came from gamma 1). Each source is pooled round-robin with whole-route L8, the source
first, as j59, j62 and j65 did. The pool keeps 10 axes, so only the source's first 5 enter it.

- **j67** orders the parts largest first.
- **j68** orders them most self-contained first: lowest conductance (the edges leaving a part over the smaller of its
  edge volume and the rest of the graph's, networkx's definition; 0 for a part that is a whole connected component of
  the graph), then largest. On H21b the largest gamma 1 part has edge volume 153 of 992, so the part's own volume is
  always the smaller (measured 2026-12-20, cite audit r27).

Both records are verified (Crossref and OpenAlex, 2026-12-20, `results/h21/cite-audit-neurips-20261220-r27.md`):
Blondel et al. 2008, J. Stat. Mech. P10008, and Traag, Waltman and van Eck 2019, Sci. Rep. 9:5233. k = 10, unweighted edges, the gamma schedule and
the split rule were fixed and committed (`6135a4f`) before any H21b output was seen.

## Label-free checks before each score (measured)

The graph: 496 edges, median degree 6, 1 isolated route, connected components of 135, 8, 7, 6, 5, 3, 3, 2, 2, 2 and 1
routes. At gamma 1 Louvain gives 20 parts (20, 19, 17, 12, 12, 12, 11, 10, 8, 8, 8, 7, 6, 6, 5, 3, 3, 2, 2, 2) with
modularity 0.818. Its partition is stable over Louvain seeds: the median adjusted Rand index between seed 0 and seeds
1-9 is 0.970 (1 means identical). The co-membership distance between two routes is the number of a source's axes that
hold exactly one of the two.

| id | Spearman with route-mean distance, all pairs / pairs both in an axis (Ward yardstick 0.59) | source sizes | routes in no axis | m15's 7 / 8 / 4 / 3-route axes matched at | m23's axes matched in the pool at |
|---|---|---|---|---|---|
| j67 | −0.34 / 0.37 | 20, 19, 17, 12, 12, 12, 11, 10, 8, 8 | 45 | 0.00 / 0.00 / 0.00 / 0.00 | 0.95, 0.25, 1.00, 0.07, 1.00, 1.00, 0.60, 0.41, 0.03, 0.62 |
| j68 | 0.57 / 0.46 | 8, 7, 6, 5, 3, 3, 2, 2, 2, 6 | 130 | 0.50 / 1.00 / 0.80 / 1.00 | 0.95, 0.50, 1.00, 1.00, 1.00, 1.00, 0.12, 0.23, 0.80, 0.62 |

No row is above the 0.9 collapse line. The all-pairs value for j67 is negative because two routes that are both in no
axis count as together however far apart they are; the second value leaves those pairs out. The routes the graph leaves
out are large: their median norm is 10.6 against 5.6 for all failing routes. `diag.py` showed that m15's 8- and 3-route
outlying groups were whole gamma-1 parts (Jaccard 1.00), but ranked 11th or later by size, so j67's pool never saw
them. That is why j68 was tried. Before its score, j68's pool already matched m23's axes almost as j66's did (0.95,
0.43, 1.00, 1.00, 1.00, 1.00, 0.20, 0.23, 0.75, 0.62), a sign that it converges back onto m15's own groups.

## Scores (measured, H21b, 593 routes, 174 failing)

Scoring is as in `results/h21/j65/commands.sh`. It uses the pair manifest with the `-sNN` suffix stripped and 2,000
pair replicates. Brackets are 95% intervals, and p is one-sided. Rank-averaged is the best match within the first k
axes, averaged over k = 1 to 10; top-10 is the k = 10 term.

| id | top-10 (CustomObstacles / Wall / PedestriansOnRoad) | minus B3-behaviour | minus m23 | minus B3-infraction | rank-averaged, minus B3-behaviour / minus m23 | methods tried |
|---|---|---|---|---|---|---|
| j67 | 0.290 (0.210 / 0.529 / 0.130); chance 0.122 | +0.138 [+0.018, +0.311], p 0.009 | −0.105 [−0.301, +0.095], p 0.731 | +0.003 [−0.137, +0.200], p 0.393 | 0.188: +0.072 [+0.026, +0.163] / −0.101 [−0.253, +0.062] | 269 + 1 |
| j68 | 0.432 (0.210 / 0.529 / 0.556); chance 0.118 | +0.279 [+0.054, +0.503], p 0.004 | +0.037 [−0.033, +0.327], p 0.371 | +0.145 [−0.076, +0.395], p 0.104 | 0.238: +0.122 [+0.020, +0.229] / −0.051 [−0.143, +0.089] | 269 + 2 |

The rivals on the same manifest and bootstrap: m23 0.288 rank-averaged (top-10 0.395: 0.210 / 0.529 / 0.444),
B3-behaviour 0.116, B3-infraction 0.252. Recall at Jaccard 0.5 is 0.33 for j67 and 0.67 for j68; the decoy hit rate
is 0 for j67 and 0.1 for j68.

## How each try was chosen

Each row was committed before its score: j67 in `064da83` and j68 in `26cda4e`.

- **j67** is the recipe as fixed before any output.
- **j68** changes one thing, the order of the parts. Its reason is j67's label-free output: the size order cut m15's
  small outlying groups, which the graph had found whole. j67 then lost the pedestrian match (0.130 against 0.444).

## Reading

- **Community detection does not group failing routes better than m23 on H21b.** j67's communities inside the core
  component are a grouping unlike m15's (best-match Jaccard 0.07 to 0.60), but they lose the pedestrian match.
- **j68 has the highest top-10 PedestriansOnRoad of this family (0.556 against m23's 0.444), but not a better
  ranking.** Its top-10 difference from m23 is +0.037 [−0.033, +0.327]. Its rank-averaged score is lower (0.238 against
  0.288), because its first axes hold 8, 7 and 6 routes, while m23's first axis holds 167 routes and matches large
  failure types at once. The criterion fixed before the search is the rank-averaged interval, so this is not a lead.
- **The small outlying groups keep coming back.** j66 (plaid layers) and j68 (conductance) both converge on m15's 8-,
  3- and 4-route groups. These are routes far from the rest (about twice the median norm), and any method that
  separates them finds them. What carries the pedestrian match in m23 seems to be these groups, not a new structure.
- **Why stop at two.** Both tries sit below m23 on the rank-averaged score with intervals that include zero. j68
  converged back onto m15's groups, and j67's different grouping lost. The moves left (another k, shared-neighbour
  weights, another gamma list, mixing the two orders) would each pick a knob after reading these scores.

## Not run

- Leiden (not installed; installing needs the network).
- Shared-nearest-neighbour (Jaccard) edge weights, as PhenoGraph uses.
- Other k (5, 15, 20) or other resolution schedules.
- An order that mixes the core communities and the separate components.

## Files

`commands.sh` holds the exact commands in order. `axes/` holds the sources, pools and rivals. `report-j67.json` and
`report-j68.json` are the sprint scores. `rankavg-*.json` are the rank-averaged scores. `match.py` and `summary.py`
are copied from `results/h21/j65/`. `diag.py` is the label-free check of where m15's axes sit in the graph.
