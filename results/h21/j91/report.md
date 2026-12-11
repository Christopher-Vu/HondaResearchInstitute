# j91-j92: affinity propagation exemplar clustering of failing routes (exploratory, dev, H21b only)

Laptop worker 20261211-025855-2236, 2026-12-11. **No lead.** Neither scored row's rank-averaged difference from m23
has its 95% interval above zero: j91 −0.081 [−0.235, +0.044] and j92 −0.042 [−0.148, +0.026] (both measured). So
there is no `heldout-protocol.md`. The family stopped after 2 of its 5 tries under its stop rule. H21b has now been
read by 285 tries (a parallel worker adds rows from j86, and the orchestrator reconciles the count), so nothing here
is a result. H27 was not read.

## Which family, and why

Every family from j40 to j85 changed how a route is represented and kept Ward's tree. Affinity propagation (Frey and
Dueck 2007; not yet checked against the citation ledger) has no tree. Messages pass between every pair of failing
routes until a set of exemplars is stable; each exemplar is a real failing route, and every other route joins its most
similar exemplar. One number, the preference, sets how many exemplars there are. Groups made at different preferences
are separate flat partitions, so they need not nest as Ward's cuts do. To test the grouping alone, the input is m15's
exact Ward input, so each try is m15 with Ward swapped out, pooled as m23 is.

## Method

The script is `src/discovery/j91_affinity.py`; the tests are in `tests/test_j91_affinity.py` (6 pass). It uses sklearn's
`AffinityPropagation` and adds no dependency.

- **Input.** m15's points, made by m15's own code path (`cache_methods`, method m03): the 50-frame window mean of
  `driving_queries` L8, standardised, PCA 32, scores standardised. Ward on these points gives `m15-source.json`
  exactly (checked).
- **Grouping.** Similarity S = minus the squared distance, among the 174 failing routes. Damping 0.9, at most 1,000
  iterations. Groups go coarse to fine and largest first within a level. A group already listed, or one that holds
  every failing route, adds no axis. The first 10 are kept. The source is pooled round-robin with whole-route L8, the
  source first.
- **One deviation from the brief.** A level counts as converged when its exemplars hold for 100 iterations, not 30. In
  the planted test, damping 0.9 with 30 stopped early with a lower net similarity (Frey and Dueck's objective). It
  merged a 5-route group into a cloud about 9.4 units away in 10, 7 and 3 of 10 draws at quantiles 0.01, 0.30 and
  0.50. With 100 or 200, it reached the higher net similarity and kept the group separate in 10 of 10. On H21b, j91's
  source is the same at 30, 100 and 200 (`j91-convergence-check.txt`), so this choice did not change j91.
- **j91.** The preference takes the quantiles 0.01, 0.05, 0.15, 0.30, 0.50, 0.70 and 0.85 of the off-diagonal S. The
  recipe was committed (`0392134`) before any H21b output.
- **j92.** One change: 11 levels at 2.0, 1.9, ..., 1.0 times the smallest off-diagonal S come before j91's quantiles.
  The reason came from j91's label-free output. The recipe was meant to run coarse to fine, but even the 0.01 quantile
  gave 14 exemplars, so all 10 axes came from one flat level. A label-free scout after j91's score (`j92_scout.py`)
  found that 1.0 to 1.7 times min S gives 8 down to 2 exemplars, and 1.8 times or less gives 1.

## Label-free checks before each score (measured)

| id | exemplars per level | source sizes | stability, 80% subsamples, median | co-membership with Ward's | m15's 7-, 8-, 4-, 3-route groups in the source | m23's 7-, 8-, 4-route axes in the pool |
|---|---|---|---|---|---|---|
| j91 | 14, 17, 22, 27, 33, 37, 43 | 63, 33, 19, 11, 10, 8, 8, 4, 4, 3 | 0.70 | 0.23 | 0.57, 1.00, 1.00, 0.00 | 0.25, 0.07, 0.03 |
| j92 | 1, 1, 1, 2, 2, 4, 5, 6, 6, 7, 8, then j91's | 118, 56, 109, 53, 8, 4, 107, 52, 3, 95 | 0.85 | 0.16 | 0.57, 1.00, 1.00, 1.00 | 0.57, 1.00, 1.00 |

Every level converged in both rows. In j91 the whole source is one flat partition. Its exact copies of m15's 8- and
4-route groups sit at positions 7 and 8, so they do not reach the pool. In j92, affinity propagation keeps the tight 8-,
4- and 3-route groups as separate exemplars from the 4-group level on. Only the large groups regroup from level to
level. Neither source collapses to m15's grouping (Ward's own yardstick is 0.59; collapse would be above 0.9). j92's
pool matches 8 of m23's 10 axes at 0.95 or more. So it mostly re-reads m23, with m15's 7- and 20-route axes replaced by
affinity propagation's 118- and 56-route coarse groups.

## Scores (measured, H21b, 593 routes, 174 failing)

Scoring follows `results/h21/j78/commands.sh`: the pair manifest with the `-sNN` suffix stripped and 2,000 pair
replicates. Brackets are 95% intervals, and p is one-sided. The floor-ratio margin is freeze-rule candidate B, from
`floor.py`. It is descriptive and did not enter any decision.

| id | top-10 (CustomObstacles / Wall / PedestriansOnRoad) | minus B3-behaviour | minus m23 | rank-averaged, minus B3-behaviour / minus m23 | floor ratio; margin over m23 | methods tried |
|---|---|---|---|---|---|---|
| j91 | 0.279 (0.230 / 0.529 / 0.077) | +0.126 [+0.001, +0.287], p 0.022 | −0.116 [−0.296, +0.037], p 0.807 | 0.207: +0.092 [+0.022, +0.170] / −0.081 [−0.235, +0.044] | 1.348; −0.759 [−1.555, +0.234] | 283 + 1 |
| j92 | 0.395 (0.210 / 0.529 / 0.444) | +0.242 [+0.043, +0.451], p 0.004 | +0.000 [−0.012, +0.014], p 0.638 | 0.246: +0.131 [+0.036, +0.232] / −0.042 [−0.148, +0.026] | 1.692; −0.415 [−0.881, +0.080] | 283 + 2 |

The rivals on the same manifest and bootstrap: m23 0.288 rank-averaged (top-10 0.395), B3-behaviour 0.116 and
B3-infraction 0.252. Recall at Jaccard 0.5 is 0.33 for both rows, and the decoy hit rate is 0.0 for both.

## Reading

- **Exemplar clustering does not group failing routes better than m23 on H21b.** Both rows are above B3-behaviour
  with intervals above zero. Both are below m23 on the rank-averaged score at the point estimate.
- **j92's top-10 is m23's exactly** (0.395 on all three units). Its rank-averaged deficit is all on
  PedestriansOnRoad (0.176 against 0.325). CustomObstacles (0.202 against 0.189) and Wall (0.361 against 0.351) are
  slightly higher.
- **Why, post hoc and descriptive** (point estimate, `position.py`, `position.txt`). PedestriansOnRoad's failing slice
  has 9 routes. m23's top-10 for it, 0.444, comes from m15's 4-route group, at pool position 9; all four routes are in
  the slice. Its rank-averaged score, 0.325, comes mostly from m15's 7-route group at position 2 (Jaccard 0.333). j92
  holds the 4-route group, at position 8, but not the 7-route group, so its running best stays at 0.066 or less until
  position 8. j91 and j78 hold neither and reach 0.077 and 0.119. So on H21b, this unit's score rests on two of m15's
  small groups, of 4 and 7 routes. That fits the j76 reading, which until now had not been checked axis by axis.
- **The floor ratio agrees in sign.** Both margins are negative at the point estimate, and both intervals include zero.

## Not run

An order rule that puts tight groups first, or a preference grid that also keeps m15's 7-route group, would each be
chosen because the scores showed which groups carry PedestriansOnRoad. So each would fit the score. Other damping
values or quantile grids would pick a setting that the label-free output does not single out.

## Files and cost

- `commands.sh` lists the commands in order (bash).
- `axes/` holds the sources, the pools, the rivals and the two convergence-check sources.
- `report-*.json` holds the sprint scores, and `rankavg-*.json` the rank-averaged scores.
- `*-labelfree.txt`, `*-score.txt`, `j92-scout.txt` and `position.txt` hold the printed output.
- `j92_scout.py` is the label-free scout. `position.py` is the post hoc check of each pool position.
- `match.py`, `summary.py` and `floor.py` are copied from `results/h21/j76/`.

The j91 label-free run took 2.4 s of wall-clock time, and its score 2.2 s (measured, on the laptop CPU).
