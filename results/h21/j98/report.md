# j98-j99: OPTICS xi reachability clustering of failing routes (exploratory, dev, H21b only)

Laptop worker 20261211-082818-9010, 2026-12-11, resumed from the saved recipe of worker 20261211-065842-32745
(`9378881`, cherry-picked as `fd9263e`). **No lead.** Neither scored row's rank-averaged difference from m23 has its 95%
interval above zero: j98 −0.094 [−0.230, +0.027] and j99 −0.134 [−0.279, −0.027] (both measured). So there is no
`heldout-protocol.md`. The family stopped after 2 of its 5 tries under its stop rule. H21b has now been read by 289
tries (a parallel worker adds rows from j93, and the orchestrator reconciles the count), so nothing here is a result.
H27 was not read.

## Which family, and why

Ward (m15) builds one tree over the whole pool. j15's HDBSCAN kept the most stable clusters of a single-linkage tree,
and j91-j92's affinity propagation swept one global preference. OPTICS (Ankerst et al. 1999, SIGMOD, pp. 49-60; record
and abstract verified 2026-12-19, body not read) walks the failing routes in a reachability order: each next route is
the unwalked one with the lowest reachability. A route's reachability is the smallest, over the routes already walked,
of the larger of that route's core distance and the distance between the two. A core distance is the distance to the 4th
nearest neighbour (itself included). So a reachability is at least the core distance of the route it is reached from,
not its own: 115 of the 173 finite reachabilities here are below the route's own core distance (checked 2026-12-19 on
sklearn 1.9.0; an earlier version of this paragraph said the opposite,
`results/h21/cite-audit-neurips-20261219-r26.md`). A dense group shows as a valley in the reachability plot. The xi
method cuts a cluster from a steep drop to a matching steep rise, at every depth. So the clusters are nested intervals,
each at its own density, with no global cut. The input is m15's exact Ward input, so each try is m23 with only its
grouping changed.

## Method

The script is `src/discovery/j98_optics.py`; the tests are in `tests/test_j98_optics.py` (6 pass). It uses sklearn's
`OPTICS` and adds no dependency.

- **Input.** m15's points by j91's `m15_points`: the 50-frame window mean of `driving_queries` L8, standardised, PCA 32
  on all 593 routes, scores standardised. Ward on these points gives `m15-source.json` exactly (checked on the real
  H21b cache by the script, which stops otherwise).
- **Grouping.** OPTICS with min_samples 4 and min_cluster_size 3 (Euclidean), fitted once on the 174 failing routes.
  For xi 0.05, then 0.03, then 0.01, every interval of the cluster hierarchy is a candidate group. A group already
  listed, or one that holds every failing route, adds no axis. The first 10 are kept. The source is pooled
  round-robin with whole-route L8, the source first.
- **j98.** Within an xi, the groups go largest first, then the denser one (lower mean internal reachability), then
  the smallest route id. This recipe was committed (`9378881`) before any H21b output. One fix came after the first
  H21b run and before any score. The nesting-depth diagnostic was a numpy integer, which stopped the JSON write
  (`9a6d851`). The grouping did not change.
- **j99.** One change: within an xi, the groups go densest first, then larger, then the smallest id (`--order
  density`, committed in `e49a359` before j99's output). The reason came from j98's label-free output and a label-free
  scout after its score (`j99_scout.py`). xi 0.05 alone has 22 distinct groups, and the size order kept its 10 largest.
  So OPTICS's own output, the density of each valley, was only a tie-break. All 12 groups of 7 routes or fewer never
  reached the source, and the densest groups were among them.

## Label-free checks before each score (measured)

Reachability quantiles (0, 10, 25, 50, 75, 90 and 100%) are 0.97, 2.90, 3.35, 4.24, 5.21, 7.99 and 12.68. The median
distance between failing routes is 8.83. xi 0.05 gives 23 hierarchy clusters, nested 6 deep, with 97 of 174 routes in
no leaf. xi 0.03 gives 29 clusters, nested 9 deep, and xi 0.01 gives 35, nested 12 deep. In both rows xi 0.05 fills the
whole source, so xi 0.03 and 0.01 add nothing.

| id | source sizes | stability, 80% subsamples, median | co-membership with Ward's | m15's 167-, 7-, 8-, 4-route groups in the source | m23's 7-, 8-, 4-route axes in the pool |
|---|---|---|---|---|---|
| j98 | 171, 136, 24, 16, 15, 10, 9, 8, 7, 7 | 0.986 | 0.28 | 0.98, 0.02, 1.00, 0.02 | 0.25, 0.07, 0.03 |
| j99 | 4, 5, 9, 3, 10, 16, 4, 6, 7, 15 | 0.944 | 0.0001 | 0.10, 0.00, 0.50, 0.00 | 0.25, 0.07, 0.03 |

j98's large nested containers re-read m15's 167-, 159-, 139- and 120-route axes (0.75 to 0.98). Its source holds m15's
8-route group exactly at position 8, but the pool keeps only source axes 1 to 6, so that group does not reach the pool.
j99's dense groups are unlike m15's (best match 0.04 to 0.50), and two of them (5 and 4 routes) do not survive
subsampling (0.00). The scout also found where m15's small groups sit in the hierarchy. The 4-route group is present
exactly, but it is the least dense group (mean internal reachability 6.83, against 1.72 for the densest). The 8-route
group sits at 3.32. The 7-route group is in no level (best 0.57, even at xi 0.01).

## Scores (measured, H21b, 593 routes, 174 failing)

Scoring follows `results/h21/j91/commands.sh`: the pair manifest with the `-sNN` suffix stripped, and 2,000 pair
replicates. Brackets are 95% intervals, and p is one-sided. The floor-ratio margin is freeze-rule candidate B, from
`floor.py`. It is descriptive and did not enter any decision.

| id | top-10 (CustomObstacles / Wall / PedestriansOnRoad) | minus B3-behaviour | minus m23 | rank-averaged, minus B3-behaviour / minus m23 | floor ratio; margin over m23 | methods tried |
|---|---|---|---|---|---|---|
| j98 | 0.269 (0.210 / 0.529 / 0.068) | +0.117 [+0.019, +0.282], p 0.008 | −0.125 [−0.302, +0.047], p 0.883 | 0.194: +0.079 [+0.026, +0.166] / −0.094 [−0.230, +0.027] | 1.155; −0.952 [−1.794, −0.175] | 287 + 1 |
| j99 | 0.265 (0.210 / 0.529 / 0.054) | +0.112 [−0.014, +0.271], p 0.041 | −0.130 [−0.314, +0.000], p 0.977 | 0.154: +0.039 [−0.015, +0.106] / −0.134 [−0.279, −0.027] | 1.019; −1.088 [−1.989, −0.367] | 287 + 2 |

The rivals, scored on the same manifest and bootstrap, are m23 at 0.288 rank-averaged (top-10 0.395), B3-behaviour at
0.116 and B3-infraction at 0.252. Both rows have a recall at Jaccard 0.5 of 0.33. j98's decoy hit rate is 0.0. j99's
is 0.2: 2 of its 10 axes have at least half their routes in one decoy type's failing slice. The rank-averaged scores
per unit (CustomObstacles / Wall / PedestriansOnRoad) are 0.182 / 0.347 / 0.054 for j98, 0.160 / 0.254 / 0.049 for
j99 and 0.189 / 0.351 / 0.325 for m23.

## Reading

- **OPTICS does not group failing routes better than m23 on H21b.** At the point estimate, both rows are below m23
  on the rank-averaged score. j99's interval is wholly below zero.
- **j98 repeats the pattern of j71 to j92.** It keeps CustomObstacles and Wall at m23's level and loses
  PedestriansOnRoad. Its pool does not hold m15's 7-, 8- and 4-route groups.
- **The dense cores carry less.** j99 is lower than j98 on every named unit at the rank-averaged level. Its interval against B3-behaviour now
  includes zero, and 2 of its axes sit mostly in decoy types. So on H21b, OPTICS's densest valleys are not where the
  gap types are.
- **The floor ratio agrees in sign.** Both margins are negative, and both intervals are wholly below zero.

## Not run

- **An order by entry reachability (separation).** It would bring back m15's 4- and 8-route groups. They are chosen
  only because the scores showed that they carry PedestriansOnRoad, so this order would fit the score. Even at best it
  would repeat j92, whose top-10 equals m23's while its rank-averaged score is still lower. m15's 7-route group is in no
  level of the hierarchy, so no order of these groups can hold it.
- **Other min_samples, min_cluster_size or xi values.** Nothing in the label-free output points to one of them.

## Limits

- This is dev-only and post-selection. H21b has been read by 289 tries, and SimLingo's outcomes were read before
  scoring.
- The OPTICS citation is not in the citation ledger. Its record and abstract were verified on 2026-12-19; the body was
  not read, so the reachability rule above is taken from sklearn's code
  (`results/h21/cite-audit-neurips-20261219-r26.md`).
- The two rows share one hierarchy. Only the order changed, so they are not two independent tests of OPTICS.
- The pool's round-robin keeps only source axes 1 to 6 in both rows. A source axis at position 7 to 10 cannot affect
  the score.
- The tried count (288, 289) is this worker's own. The orchestrator reconciles it with the parallel j93 to j97.

## Files and cost

- `commands.sh` lists the commands in order (bash).
- `axes/` holds the sources, the pools and the rivals.
- `report-*.json` holds the sprint scores, and `rankavg-*.json` the rank-averaged scores.
- `*-labelfree.txt`, `*-score.txt` and `j99-scout.txt` hold the printed output.
- `j99_scout.py` is the label-free scout run after j98's score.
- `match.py`, `summary.py` and `floor.py` are copied from `results/h21/j76/`.

Each source took 1.4 s of wall-clock time and each score about 2 s (measured, on the laptop CPU).
