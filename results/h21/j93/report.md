# j93-j94: isolation-tree mass dissimilarity on failing routes (exploratory, dev, H21b only)

Laptop worker 20261211-082814-12764, 2026-12-11, resumed from the saved recipe of worker 20261211-065817-32187.
**No lead.** Neither scored row's rank-averaged difference from m23 has its 95% interval above zero: j93 −0.086
[−0.195, −0.001] and j94 −0.025 [−0.083, +0.024] (both measured). So there is no `heldout-protocol.md`. The family
stopped after 2 of its 5 tries under its stop rule. H21b has now been read by 289 tries by this count (a parallel
worker adds rows from j98, and the orchestrator reconciles the count), so nothing here is a result. H27 was not read.

## Which family, and why

Every family from j40 to j92 measured how close two failing routes are by a distance in some representation. A
mass-based dissimilarity (Ting et al. 2016, KDD, pp. 1205-1214, built on the isolation trees of Liu, Ting and Zhou 2008,
ICDM, pp. 413-422; both records verified 2026-12-19, bodies not read) measures it by how many routes lie between them.
Random isolation trees cut the space on random coordinates at random thresholds. For two routes, the smallest tree node
that holds both is the smallest region that covers them, and its mass is the share of all failing routes that fall in
it. Two routes in a tight group far from the rest share a small node, so they are close. Two routes the same distance
apart inside a dense region share a node with many routes, so they are further apart. To test this alone, the input is
m15's exact Ward input, so each try is m15 with its grouping swapped out, pooled as m23 is.

## Method

The script is `src/discovery/j93_isolation.py`; the tests are in `tests/test_j93_isolation.py` (3 pass). It uses
numpy, scipy and sklearn and adds no dependency.

- **Input.** m15's points, made by m15's own code path (`cache_methods`, method m03): the 50-frame window mean of
  `driving_queries` L8, standardised, PCA 32, scores standardised. Ward on these points gives `m15-source.json`
  exactly (checked by the script's `--m15` gate on the real H21b cache, for both rows).
- **Grouping.** Isolation trees on the 174 failing routes, each grown on a random 64-route subsample to depth 6. The
  mass dissimilarity D_mass is the mass of the lowest shared node, averaged over the trees. Average linkage groups the
  routes on D_mass at m15's cut schedule (cuts 2, 3, 5, then 6, 7, ... until 10 distinct axes, largest first within a
  cut). The source is pooled round-robin with whole-route L8, the source first.
- **j93.** 500 trees, psi 64, seed 0. All three were committed (`18cf762`) before any H21b output.
- **j94.** One change: 5,000 trees. The reason came only from j93's label-free forest-seed check. Refitted at forest
  seeds 1 and 2, j93's 5-, 3- and 7-route axes came back at Jaccard 0.06 to 0.29, so the random forest, not the data,
  set its small groups. One disclosure: this worker had read j91's post hoc finding that m15's 4- and 7-route groups
  carry PedestriansOnRoad. The tree count was chosen from the seed check, not to recover them, but the row is not
  blind to that finding.

## Label-free checks before each score (measured)

| id | source sizes | stability, 80% subsamples, median | forest seeds 1 and 2, the source's axes recovered | co-membership with Ward's | m15's 7-, 8-, 4-, 3-route groups in the source | m23's 7-, 8-, 4-route axes in the pool |
|---|---|---|---|---|---|---|
| j93 | 139, 35, 21, 14, 131, 5, 3, 124, 7, 17 | 0.82 | 0.06 to 1.00; small axes 0.06 to 0.29 | 0.46 | 0.33, 0.57, 0.19, 0.18 | 0.33, 0.57, 0.19 |
| j94 | 134, 40, 36, 4, 20, 12, 4, 94, 40, 12 | 0.94 | 0.30 to 1.00 | 0.57 | 0.57, 0.67, 1.00, 0.25 | 0.57, 0.67, 1.00 |

- D_mass ranks route pairs much as m15's own distance does: Spearman 0.82 (j93) and 0.84 (j94). So mass mostly
  re-ranks m15's geometry instead of finding a new one.
- Average linkage often peels off single outliers. Here no group of 1 or 2 routes appears at any cut from 2 to 12, in
  either row (`j93-partitions.txt`, `j94-partitions.txt`).
- Neither source collapses to m15's grouping. Its co-membership Spearman with route-mean distance is 0.74 (j93) and
  0.71 (j94); Ward's own is 0.59, and collapse would be above 0.9.
- At 5,000 trees two cut-6 axes (94 and 40 routes) still change with the forest seed (0.30 to 0.84).

## Scores (measured, H21b, 593 routes, 174 failing)

Scoring follows `results/h21/j91/commands.sh`: the pair manifest with the `-sNN` suffix stripped and 2,000 pair
replicates. Brackets are 95% intervals, and p is one-sided. The floor-ratio margin is freeze-rule candidate B, from
`floor.py`. It is descriptive and did not enter any decision.

| id | top-10 (CustomObstacles / Wall / PedestriansOnRoad) | minus B3-behaviour | minus m23 | rank-averaged (per unit), minus B3-behaviour / minus m23 | floor ratio; margin over m23 | methods tried |
|---|---|---|---|---|---|---|
| j93 | 0.313 (0.210 / 0.529 / 0.200) | +0.161 [+0.025, +0.333], p 0.006 | −0.081 [−0.250, +0.036], p 0.885 | 0.202 (0.180 / 0.272 / 0.154): +0.086 [+0.019, +0.174] / −0.086 [−0.195, −0.001] | 1.664; −0.443 [−1.093, +0.285] | 287 + 1 |
| j94 | 0.395 (0.210 / 0.529 / 0.444) | +0.242 [+0.044, +0.459], p 0.003 | +0.000 [−0.014, +0.033], p 0.752 | 0.264 (0.181 / 0.313 / 0.298): +0.148 [+0.030, +0.278] / −0.025 [−0.083, +0.024] | 1.835; −0.273 [−0.750, +0.201] | 287 + 2 |

The rivals on the same manifest and bootstrap: m23 0.288 rank-averaged (0.189 / 0.351 / 0.325; top-10 0.395),
B3-behaviour 0.116 and B3-infraction 0.252. Recall at Jaccard 0.5 is 0.33 for both rows, and the decoy hit rate is 0.0
for both.

## Reading

- **Mass-based grouping does not beat m23 on H21b.** Both rows are above B3-behaviour with intervals above zero. Both
  are below m23 on the rank-averaged score; j93's interval is wholly below zero.
- **j94 comes closest of today's rows.** Its top-10 equals m23's on all three units, and its rank-averaged gap
  (−0.025) is smaller than any row of the j86 and j91 families (−0.042 to −0.106). It is still lower on every unit.
- **Why, post hoc and descriptive** (point estimate, `position.py`, `position.txt`). On PedestriansOnRoad, j94 holds
  m15's 4-route group (Jaccard 0.444, at pool position 5, earlier than m23's 9) but not its 7-route group, which gives
  m23 0.333 at position 2. On Wall, the 12-route whole-route L8 axis (0.529) sits at m23's position 5, j94's 6 and
  j93's 7, because each source puts more of its own axes first. This fits the j76 and small-axis-displacement readings.
- **The floor ratio agrees in sign.** Both margins are negative at the point estimate, and both intervals include zero.

## Not run

More trees again (for the two cut-6 axes that still move with the seed), another psi, or Ward instead of average
linkage on D_mass would each pick a knob after two scores. The label-free output does not single any of them out, so
each would fit the score.

## Limits

- Exploratory and in-sample: H21b outcomes were read by 289 tries before these, and these rows were tuned on it.
- Pair copies across seeds inflate route-level groupings on H21b (`results/h21/seed-repeat-inflation/report.md`).
- The citations above are not in the citation ledger. Their records were verified on 2026-12-19; neither body was
  read. The tree rule (random coordinate, uniform threshold between the node's minimum and maximum, depth
  ceil(log2 psi)) matches sklearn's `IsolationForest`, which cites Liu et al. 2008. The mass definition is taken on
  trust from Ting et al. 2016, whose abstract does not state it (`results/h21/cite-audit-neurips-20261219-r26.md`).
- The 5,000-tree setting is one draw of the forest; at seeds 1 and 2 two of its axes change (0.30 to 0.84), and those
  refits were not scored.

## Files and cost

- `commands.sh` lists the commands in order (bash).
- `axes/` holds the sources, the pools, the rivals and the forest-seed refits.
- `report-*.json` holds the sprint scores, and `rankavg-*.json` the rank-averaged scores.
- `*-labelfree.txt`, `*-partitions.txt`, `*-forest-seed-check.txt`, `*-score.txt` and `position.txt` hold the printed
  output.
- `partitions.py` is the label-free near-singleton check. `position.py` is copied from `results/h21/j91/`, and
  `match.py`, `summary.py` and `floor.py` from `results/h21/j76/`.

The j93 label-free run took 2.8 s of wall-clock time and j94's 15.4 s; each score took about 2 s (measured, laptop
CPU). One j94 seed refit took about 16 minutes while other jobs held the load average near 6.
