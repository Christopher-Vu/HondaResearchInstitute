# j138-j139: evidence-accumulation consensus clustering as m23's window source (exploratory, dev, H21b only)

Laptop worker 20261212-093500-19961 wrote, ran and scored j138 on 2026-12-12 and then hit the usage limit. Laptop
worker 20261212-143742-27267 resumed from its branch, checked its numbers and ran j139. **No lead.** Neither scored
row's rank-averaged difference from m23 has its 95% interval above zero. j138 is −0.055 [−0.165, +0.070] and j139 is
−0.000 [−0.051, +0.052] (both measured). So there is no `heldout-protocol.md`. The family stopped after 2 of its 5
tries under its stop rule. j139 ties m23: its top-10 score equals m23's on every unit. By this worker's count H21b has
now been read by 302 tries (parallel workers add rows from j128 and j133, and the orchestrator reconciles the count),
so nothing here is a result. H27 was not read.

The family adds one finding. Consensus clustering on m15's own points re-finds m15's grouping (j138). Consensus over
four layers comes back to m23's pool (j139). Neither finds a grouping that scores above m23.

## Which family, and why

Evidence accumulation (Fred and Jain 2005; not in `upstream-99p/docs/CITATION_AUDIT.md`, so unverified) runs many
cheap, varied clusterings of the same routes and lets them vote. The co-association of two routes is the share of the
clusterings that put them in one group. A group that many clusterings agree on has high co-association inside it and
low co-association outside it. One tree is then built on the distance 1 − co-association.

Two earlier rows used a co-association: j28 (k-means over two views, Ward, listed alone) and j34 (12 perturbed views,
kept only groups that recur, listed alone). Neither was pooled with whole-route L8, and both lost the Wall unit. No row
had put a consensus tree where m15's Ward tree sits in m23. So j138 is m23 with one change: m15's Ward tree is
replaced by a consensus tree on m15's own points. The pool then lists the source first and whole-route L8 second, as
m23 does.

## How consensus clustering differs from j113 (similarity network fusion)

Both families fuse many views of the same routes, but they fuse different objects.

- **What is fused.** j113 fuses *affinities*: one Gaussian nearest-neighbour network per layer (L5, L8, L10, L20),
  each smoothed through the others for 20 rounds, so a link survives only where the other layers agree. Consensus
  clustering fuses *partitions*: each k-means run casts a yes-or-no vote per pair, and the co-association is the share
  of yes votes.
- **Settings.** j113 needs a kernel width, a neighbour count (20) and a number of rounds. Consensus clustering needs no
  kernel and no neighbour count. Its settings are the number of runs, the range of k and the share of columns each
  run sees.
- **Small groups.** j113's sparse kernel kept every group at 7 routes or more (cut 12, measured in j113). A consensus
  group can be as small as the smallest k-means cluster. j138 has a 2-route group from cut 5 on, and j139 has one from
  cut 7 on (measured).
- **Result on the same four layers.** j139 uses j113's four views. Its source's co-membership Spearman with j113's
  source is 0.326, and j113's with m15's was 0.29 (both measured). So the two fusions give very different groupings
  from the same views. j139 stays near m15 (0.803, measured) and j113 does not.

## Method

The script is `src/discovery/j138_consensus.py`. The tests are in `tests/test_j138_consensus.py` (6 pass). It uses
numpy, scipy and sklearn and adds no dependency.

- **Input.** m15's exact Ward input: the 50-frame window mean of `driving_queries` L8 in
  `results/savio/f2d-h21b/pool/cache-w50.npz`, standardised, PCA 32 fitted on all 593 routes, scores standardised
  (j91's `m15_points`). The script stops unless Ward on these points reproduces `m15-source.json` exactly. It passed
  for both rows.
- **j138.** 500 base partitions of the 174 failing routes, all drawn from one numpy generator (seed 0). Each draws k
  uniform in 2 to 20, a random 16 of the 32 columns and a k-means seed, and runs k-means once (`n_init` 1). Average
  linkage on 1 − co-association gives one tree. It is cut on m15's schedule (cuts 2, 3, 5, then 6, 7, ... until 10
  distinct axes, largest first). Recipe committed in `1481610` and `1591998` before any H21b output.
- **j139.** One change: the base partitions take turns over four layers, L5, L8, L10 and L20 (`--layers 5 8 10 20`),
  each in its own m15-style space. Partition r runs on layer r mod 4. The generator draws are unchanged, so the L8
  partitions are exactly j138's partitions 0, 4, 8, and so on. Recipe committed in `a0e6630` before any j139 output.
  With the default `--layers 8`, the new code reproduces j138's source and every diagnostic exactly (checked).

**Why j139's change.** j138's label-free output showed a near-collapse to m15. Its co-membership Spearman with Ward's
grouping was 0.884, just under the 0.9 line that marks a collapse, and 8 of its 10 source axes matched m15's at 0.89
or more (measured). So 500 votes on one layer added little to what Ward already saw. Its sensitivity output showed
that the share of columns moved only the small groups. Varied base partitions are what the method relies on, and the
four cached window layers give that variety while keeping m15's window and summary. Share 1.0 was not chosen, because
its report-only output moved toward m15 again.

The tests check six things:

- Three planted groups (30, 20, 10 routes) are recovered exactly at cut 3 in 5 of 5 draws, although at most 3% of
  base partitions equal the planted partition.
- Base partitions that are the planted labels with 35% of routes relabelled at random still give the planted groups.
- The co-association is symmetric, has a unit diagonal, lies in [0, 1] and matches a hand-worked case.
- The source is deterministic, holds failing routes only, and does not change when passing routes are scrambled.
- Views take turns with unchanged generator draws, and a one-view stack is j138's input.
- A view of pure noise dilutes the votes but keeps three planted groups.

## Label-free checks before each score (measured)

| check | j138 (L8) | j139 (L5, L8, L10, L20) |
|---|---|---|
| co-association median / share above 0.9 | 0.158 / 0.014 | 0.156 / 0.010 |
| bimodality coefficient (above 5/9 suggests two modes) | 0.699 | 0.704 |
| Spearman, 1 − co-association with m15 point distance | 0.751 | 0.709 |
| cut 2 / cut 3 group sizes | 162, 12 / 162, 9, 3 | 165, 9 / 161, 9, 4 |
| first cut with a group of 2 routes | 5 | 7 |
| source sizes | 162, 12, 9, 3, 155, 5, 2, 136, 19, 119 | 165, 9, 161, 4, 120, 21, 20, 17, 4, 15 |
| stability, 80% subsamples, median | 0.919 | 0.829 |
| stability, consensus seeds 1 and 2, median | 1.0 | 0.966 |
| co-membership Spearman with Ward's (m15's) | 0.884 | 0.803 |
| m15's 7-, 8-, 4-, 3-route groups in the source | 0.50, 0.89, 0.80, 1.00 | 0.57, 0.89, 1.00, 0.75 |
| pooled sizes | 162, 12, 8, 9, 3, 12, 116, 5, 38, 2 | 165, 9, 8, 4, 12, 120, 116, 21, 38, 20 |
| pool axes matched to m23's at 0.89 or more | 6 of 10 | 8 of 10 |

- **j138 splits m15's small groups differently.** m15's 7-route group is its 4-route and 3-route groups merged. In
  j138 the 3 routes are a group alone, and the 4 routes sit in a 5-route group with one more route.
- **j139 differs from j138 in the middle.** Their co-membership Spearman is 0.822. Three of j139's source axes (21,
  17 and 15 routes) match nothing in j138 (0.14, 0.12, 0.11), and j138's 2-route axis is gone (0.12).
- **j139 holds m15's 4-route group exactly** as source axis 4 (cut 3). In j138 it was part of a 5-route group at cut 5.
- **The layers agree.** In j139, each layer's own co-association has Spearman 0.89 to 0.92 with the fused one.
- **The least stable axis.** In j138 it is the 2-route axis (subsample 0.40, one seed 0.11). In j139 it is the second
  4-route axis (subsample 0.33, both seeds 0.25).

## Scores (measured, H21b, 593 routes, 174 failing)

Scoring follows `results/h21/j123/commands.sh`. It uses the pair manifest with the `-sNN` suffix stripped and 2,000
pair replicates. Brackets are 95% intervals, and p is one-sided. The top-10 score is each unit's best Jaccard over a
method's first 10 axes. The rank-averaged score averages that best Jaccard over the first 1, 2, ..., 10 axes, so it
rewards a matching axis that comes early. The floor-ratio margin (freeze-rule candidate B, `floor.py`) is
descriptive and did not enter any decision.

| id | top-10 (CustomObstacles / Wall / PedestriansOnRoad) | top-10 minus B3-behaviour / minus m23 | rank-averaged (per unit) | rank-averaged minus B3-behaviour / minus m23 | floor ratio; margin over m23 | methods tried |
|---|---|---|---|---|---|---|
| j138 | 0.432 (0.210 / 0.529 / 0.556) | +0.279 [+0.067, +0.503], p 0.002 / +0.037 [−0.001, +0.327], p 0.374 | 0.234 (0.188 / 0.308 / 0.206) | +0.118 [+0.031, +0.208] / −0.055 [−0.165, +0.070] | 1.967; −0.140 [−0.835, +0.388] | 300 + 1 |
| j139 | 0.395 (0.210 / 0.529 / 0.444) | +0.242 [+0.040, +0.459], p 0.005 / +0.000 [+0.000, +0.016], p 0.851 | 0.288 (0.186 / 0.352 / 0.327) | +0.173 [+0.035, +0.316] / −0.000 [−0.051, +0.052] | 2.202; +0.095 [−0.286, +0.344] | 300 + 2 |

The rivals were scored on the same manifest and bootstrap. m23 has 0.395 top-10 (0.210 / 0.529 / 0.444) and 0.288
rank-averaged (0.189 / 0.351 / 0.325). B3-behaviour has 0.116 and B3-infraction 0.252 rank-averaged. Against
B3-infraction, the top-10 difference is +0.145 [−0.069, +0.393] (p 0.092) for j138 and +0.108 [−0.090, +0.340]
(p 0.160) for j139. Recall at Jaccard 0.5 is 0.67 for j138 and 0.33 for j139. The decoy hit rate is 0.0 for both. All
of these are measured.

## Reading

- **Consensus clustering does not group failing routes better than m23 on H21b.** j138 is below m23 at the point
  estimate. j139 equals it to three decimals, and its interval is centred on zero. Both rows are above B3-behaviour,
  with intervals above zero.
- **j139 ties m23 because its pool is nearly m23's pool.** 8 of its 10 pooled axes match m23's at 0.89 or more, and
  its top-10 score is the same on each unit. The four-layer vote moved the grouping back to m23's small groups, not
  away from them.
- **j138's top-10 is higher, but its rank-averaged score is lower** (post hoc, descriptive, measured). Its
  PedestriansOnRoad top-10 is 0.556, against m23's 0.444, and it all comes from the 5-route axis, which sits 8th in
  the pool. Before that axis, j138's best Jaccard on the unit is 0.056. m23 reaches 0.333 with its 2nd axis (the
  7-route one) and j139 reaches 0.444 with its 4th, so their rank-averaged PedestriansOnRoad scores are 0.325 and
  0.327 against j138's 0.206.
- **The floor ratio agrees.** Both margins have intervals that reach both sides of zero.

## Stop and what was not run

The stop rule was fixed in `1591998`: stop when two tries sit at or below m23, with intervals that include zero or lie
below it, and no label-free output shows a different grouping. Both conditions hold after j139. Its pool re-finds
m23's, and the report-only checks at other run counts and column shares stay near m15. Across all five, the median match
of m15's axes is 0.80 to 0.91 and m15's 4-route group is matched at 0.80 to 1.00 (measured). One could argue that j139's three new mid-sized source axes show a different grouping.
Only one of them (21 routes) reaches the pool, and it matches m23's 20-route axis at 0.72.

- **Share 1.0 or other run counts.** Their report-only outputs only move toward m15.
- **Other cached sites (`all_tokens`, `vision_bridge`).** In `cache-w50.npz` their window slot is the 6-frame
  window, not the 50-frame one, so adding them would change two things at once.

## Limits

- This is dev-only and post-selection. By this worker's count, H21b has been read by 302 tries. SimLingo's outcomes
  were read before scoring.
- The Fred and Jain 2005 citation is not in the citation ledger, so it is unverified.
- Both workers had read the post hoc finding that m23's PedestriansOnRoad score comes from a 4-route axis of m15's
  source (`research/findings.md`). The resuming worker had also read j138's score and saw m15's 4-route group in
  j138's report-only output before choosing j139. Both recipes were committed before their H21b output, but neither
  row is blind to that reading.
- Both rows use consensus seed 0. The small groups move with the seed (see the stability rows above).
- Seed copies of one pair inflate route-level groupings on H21b (`results/h21/seed-repeat-inflation/report.md`).
- The tried count (301, 302) is this worker's own. The orchestrator reconciles it with the parallel j128+ and j133+.

## Files and cost

- `commands.sh` lists the commands in order (run it under bash).
- `axes/` holds the sources, the pools and the rivals.
- `report-*.json` holds the sprint scores, and `rankavg-*.json` the rank-averaged scores.
- `*-labelfree.txt` and `*-score.txt` hold the printed output.
- `match.py`, `summary.py` and `floor.py` are copied from `results/h21/j123/`.

All times are measured wall-clock on the laptop CPU:

| step | wall-clock |
|---|---|
| j138 tests and label-free run | 11 s |
| j138 score | 4.3 s |
| j138 label-free rerun (byte-identical) | 9.6 s |
| j139 label-free run with comparisons | 14 s |
| j139 score | 3.6 s |

This worker trusted none of the earlier worker's output as it stood. It recomputed j138's summary and floor ratio from
the committed reports, and they matched the VARIANTS row. It also reran j138's source, and the source and diagnostics
were byte-identical.
