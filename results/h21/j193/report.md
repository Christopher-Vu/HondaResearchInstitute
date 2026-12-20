# j193-j194: m23's own axes in a label-free order (exploratory, dev, H21b only)

Laptop worker 20261214-194500-a33 (task A33), 2026-12-14. **No lead.** Neither row's rank-averaged difference from
m23 has its 95% interval above zero: j193 −0.022 [−0.081, +0.063] and j194 −0.072 [−0.160, +0.018] (both measured).
There is no `heldout-protocol.md`, and H27 was not read. The family stopped after 2 of its 5 tries under its stop rule.
j193 and j194 are tries 324 and 325 (main holds 323). They were first scored as 327 and 328; they were renumbered
because the density-peak worker landed j188-j189 as tries 322-323. The rescores are byte-identical apart from the try
label (checked with `diff`). So nothing here is a result.

Both rows keep m23's ten axes and change only their order. A label-free order can move one unit's match earlier, but on
H21b it moves another unit's match later, and both orders scored below m23's own round robin.

## Which family, and why

D21 (`results/h21/h27-m15-vs-m23/report.md`) found that on the three-seed H27 pool most of m15-source's lead over m23
comes from axis order: m23 holds the useful axis, but its round robin puts it later. The rank-averaged score (the mean
over k = 1 to 10 of a unit's best Jaccard among the first k axes) rewards an early match. m23's order comes from
`pool_axes.py`, which alternates the two sources. It says nothing about which axis is a distinct group, and it puts a
167-of-174-route axis first.

So this family keeps a grouping fixed and orders it by a label-free score. `grep -i` in `VARIANTS.md` for silhouette,
compactness, cluster-wise stability, clusterboot, Hennig, axis order, reorder and re-rank found no try that reorders a
fixed axis set. The only reorderings scored before were post hoc rescores (`small-axis-displacement`, D21), not tries.
Another worker has density-based and spectral clustering. This family builds no grouping.

The reason uses scores already read on H21b and H27 (D21; the 4-route PedestriansOnRoad axis at m23's position 9). So
the H21b test is not blind to it, and only a frozen H27 score would have counted.

## Method

The script is `src/discovery/j193_order.py`. The tests are in `tests/test_j193_order.py` (4 pass, measured).
`commands.sh` lists every command in order. It uses numpy and scipy and adds no dependency.

- **Inputs (cache keys checked, as j123).** `results/savio/f2d-h21b/pool/cache-w50.npz` `driving_queries` (593, 3, 24,
  896): index 1 is the 50-frame window mean, layer 8, m15-source's input. `results/savio/f2d-h21b/pool/cache.npz`
  `driving_queries`: index 0 is the whole-route mean, layer 8, route-L8's input (its stored settings say so). Each goes
  through cache_methods' m03 recipe (standardise, PCA 32 on all routes, standardise).
- **Gates (the script stops otherwise; all passed).** Both caches agree on routes and outcomes. Ward on each source's
  failing-route points reproduces its stored axis file in order. `pool_axes.py`'s round robin, replayed on the two
  stored sources, reproduces the stored `m23.json`; this labels each m23 axis with its source. Every m23 axis is a node
  of its source's Ward tree.
- **j193: relative lifetime.** For each axis, h_birth is the height of the Ward merge that forms it, and h_death the
  height at which it joins a larger cluster. The score is 1 − h_birth / h_death. It is near 1 for a group that is
  tight compared with the distance at which it joins anything else. Order: score descending, ties by m23's position.
  The rule has no parameter. It was committed (`a864902`) before any H21b output of this family.
- **j194: one change, cluster-wise stability** (Hennig 2007, Computational Statistics and Data Analysis 52:258-271;
  record verified and the method matched to the author's own `clusterboot` documentation, body not read, so partly
  verified; attribution corrected 2026-12-14). The source's whole recipe is refitted on 20 random 80% subsamples of all
  593 routes. The 80% is this report's choice: `clusterboot` resamples by the bootstrap by default, and its "subset"
  scheme keeps floor(n / 2) points by default (`subtuning`; noted 2026-12-19,
  `results/h21/cite-audit-neurips-20261219-r25.md`). The score is the mean of the axis's best Jaccard with a refitted axis, both restricted to the kept failing
  routes. The row was committed (`5cc7fe2`) before any j194 output. Its reason is below.

## Label-free output before each score (measured)

| m23 position | source, rank | size | lifetime (j193) | stability (j194) |
|---:|---|---:|---:|---:|
| 1 | m15-source #1 | 167 | 0.005 | 0.966 |
| 2 | m15-source #2 | 7 | 0.025 | 0.712 |
| 3 | route-L8 #2 | 8 | 0.090 | 0.732 |
| 4 | m15-source #4 | 8 | 0.705 | 0.975 |
| 5 | route-L8 #4 | 12 | 0.190 | 0.537 |
| 6 | route-L8 #5 | 116 | 0.052 | 0.839 |
| 7 | m15-source #6 | 20 | 0.234 | 0.771 |
| 8 | route-L8 #6 | 38 | 0.205 | 0.849 |
| 9 | m15-source #7 | 4 | 0.726 | 0.951 |
| 10 | route-L8 #7 | 5 | 0.670 | 0.902 |

- **j193's order (m23 positions)** is 9, 4, 10, 7, 8, 5, 3, 6, 2, 1, with sizes 4, 8, 5, 20, 38, 12, 8, 116, 7, 167.
  The Spearman of lifetime with size is −0.58. The cut-2 groups (167 and 7 routes) are born at 31.27 and 30.64 and
  die at the root's 31.43. So lifetime reads tightness, not the gap above a group, and it put the tree's top split last.
- **j194's order** is 4, 1, 9, 10, 8, 6, 7, 3, 2, 5, with sizes 8, 167, 4, 5, 38, 116, 20, 8, 7, 12. The Spearman of
  stability with size is 0.01, and with lifetime 0.39. The least stable axis is the 12-route route-L8 #4 (0.54), so
  it goes last.

## Scores (measured, H21b, 593 routes, 174 failing)

Scoring follows `results/h21/j183/commands.sh`. It uses the pair manifest with the `-sNN` suffix stripped and 2,000
pair replicates. Brackets are 95% intervals. The top-10 best match is m23's exactly in both rows, because the set of
axes is the same.

| id | rank-averaged (CustomObstacles / Wall / PedestriansOnRoad) | minus m23 | minus B3-behaviour | floor ratio; margin over m23 (descriptive) | try |
|---|---|---|---|---|---|
| m23 | 0.288 (0.189 / 0.351 / 0.325) | | +0.173 [+0.033, +0.340] | 2.107 | |
| j193 | 0.266 (0.090 / 0.265 / 0.444) | −0.022 [−0.081, +0.063] | +0.151 [−0.011, +0.334] | 1.911; −0.196 [−0.815, +0.174] | 324 |
| j194 | 0.217 (0.172 / 0.120 / 0.358) | −0.072 [−0.160, +0.018] | +0.101 [−0.003, +0.245] | 2.052; −0.056 [−0.651, +0.279] | 325 |

Top-10 for both rows (and m23) is 0.395 (0.210 / 0.529 / 0.444); top-10 minus B3-behaviour is +0.242 [+0.038,
+0.451]. B3-behaviour is at 0.116 rank-averaged and B3-infraction at 0.252.

## Where each unit's match went (descriptive, read after both scores)

`diag/unit_positions.py` lists each unit's Jaccard with every m23 axis (`diag/unit_positions.txt`). It selects nothing.

| unit (failing routes) | axis that carries the unit | m23 | j193 | j194 |
|---|---|---:|---:|---:|
| PedestriansOnRoad (9) | m15-source #7, 4 routes, J 0.444 | 9 | 1 | 3 |
| Wall (14) | route-L8 #4, 12 routes, J 0.529 | 5 | 6 | 10 |
| CustomObstacles (28) | the 167- and 116-route axes, J 0.168 and 0.210 | 1 and 6 | 10 and 8 | 2 and 6 |

- **CustomObstacles has no specific axis.** Its best matches are the two broadest axes. Any order that puts distinct
  groups first moves them later, and j193 lost 0.099 on that unit. m23 scores 0.168 from k = 1 only because its first
  axis holds 167 of the 174 failing routes.
- **Wall's axis is the least reproducible.** The 12-route route-L8 axis carries Wall at 0.529, and j194 moved it last
  (stability 0.54). That cost 0.231 on the unit.
- **PedestriansOnRoad gains in both.** Its 4-route axis is tight (lifetime 0.73) and stable (0.95). Moving it from
  ninth to first gives +0.119 on the unit.

## Reading

- **Ordering a fixed set by a label-free distinctness score does not beat m23 on H21b.** Both rows sit below m23 at
  the point estimate, with intervals that include zero. The order of the same ten axes moves the rank-averaged score
  between 0.217 and 0.288 across the three orders tried, so the order effect that D21 measured on H27 is real on
  H21b too. But no label-free score tried here knows which axis a unit needs.
- **The two notions of a distinct group disagree.** Tightness in the tree (j193) and reproducibility (j194) correlate
  at 0.39. Each moves one unit's match earlier and another's later.
- **The metric partly rewards broad axes.** On a unit without a specific axis (CustomObstacles), a near-everything
  axis placed first scores the unit's failure share. m23 gets that by its round robin, not by design.

## Why the family stopped

The stop rule (copied from j183) stops after two tries at or below m23 whose intervals include zero, with no
label-free sign of a different order worth testing.

- A third score would need to put the 4-route, the 12-route and a broad axis all early. Tightness, stability and size
  each disagree on at least one of them.
- Choosing an order by its per-unit effect, now that the units' axes are known, would be tuning on H21b.

## Not run

- **An order of the 20 candidate axes before the budget and the duplicate rule.** That changes the set too, which is
  a second change. D21's "dropped axes" term (+0.010 on H27) suggests it, but no label-free output here does.
- **Silhouette against the complement.** For the 167-route axis, the complement is the 7-route outlier group, so the
  giant axis would score as well-separated. No label-free output showed it would differ from j194's order in a new way.
- **H27.** No lead, so nothing was frozen and nothing was scored there.

## Limits

- This is dev-only and post-selection. H21b has been read by more than 320 tries, and SimLingo's outcomes were read
  before scoring.
- The family's reason came from H21b and H27 scores already read. j194's reason came from j193's per-unit scores, so
  its H21b test is not blind to them.
- Hennig 2007 is partly verified: the record, and the method by the author's `clusterboot` documentation; the body
  was not read. That documentation's default subset is half the data, not 80%, and its Jaccard guides (below 0.6,
  "should not be trusted") refer to the bootstrap, so they fit j194's 80% subsets, and its 0.537 Wall axis, only
  loosely. Relative lifetime is not HDBSCAN's cluster stability nor a topological persistence; it orders axes by
  lifetime on a log-height scale (attribution corrected 2026-12-14, `results/h21/cite-audit-methods-20261214-r22.md`).
- Pair copies across seeds inflate route-level groupings on H21b (`results/h21/seed-repeat-inflation/report.md`). The
  tight 4-route PedestriansOnRoad axis is three seed copies of pair f2d-86 and one route of f2d-88 (measured from the
  manifest). The lifetime score favours such copies, because they are born at a low height.

## Files and cost

- `commands.sh` lists the commands in order (bash).
- `axes/` holds the two ordered rows (`j193.json`, `j194.json`) and copies of the sources and rivals.
- `report-*.json` holds the sprint scores, and `rankavg-*.json` the rank-averaged scores.
- `*-labelfree.txt` and `*-score.txt` hold the printed output. `diag/` holds the post-score unit positions.
- `match.py`, `summary.py` and `floor.py` are copied from `results/h21/j123/`.

All times are measured wall-clock on the laptop CPU:

| step | wall-clock |
|---|---|
| j193 label-free run (gates, lifetimes) | 1.0 s |
| j193 score | 2.7 s |
| j194 label-free run (gates, 40 refits) | 1.5 s |
| j194 score | 2.0 s |
