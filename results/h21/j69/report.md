# j69-j70: independent component analysis of failing routes (exploratory, dev, H21b only)

Laptop worker 20261210-000142-25342, 2026-12-10. **No lead.** Neither row's rank-averaged difference from m23 has its
95% interval above zero: j69 −0.102 [−0.231, −0.012] and j70 −0.052 [−0.166, +0.042] (both measured). So there is no
`heldout-protocol.md`. The family stopped after 2 of its 5 tries under its stop rule. H21b has now been read by 273
tries, so nothing here is a result. H27 was not read.

## Which family, and why

Every family so far groups failing routes by a distance (Ward, trajectories, topology, signatures, communities) or into
blocks of components (biclustering j65-j66, NMF j40-j41). `grep -i` in `VARIANTS.md` for ICA, independent component,
FastICA, kurtosis, negentropy and non-Gaussian found no row, so this section ran ICA, not the fallback (random-forest
proximity, which m47 already touched). Independent component analysis (ICA) looks for directions in activation space
along which the routes are far from Gaussian. On a direction with a heavy tail (high excess kurtosis), most routes sit
near zero and a few sit far out. A failure mode shared by a minority of routes should show up as one such direction.

## Method

The script is `docs/research/experiments/f2d-dev-simlingo/j69_ica.py`; tests are in `tests/test_j69_ica.py` (3 pass;
a planted 10-point minority pushed along a direction that mixes 8 dimensions is the first axis, whole, in 10 of 10
draws). The input is m15's point for each of the 174 failing routes (window mean of L8 `driving_queries`, standardised,
PCA 32 fitted on all routes, scores standardised). FastICA (Hyvarinen 1999, sklearn 1.9.0, logcosh contrast,
unit-variance whitening, seed 0) is fitted on the failing routes. Each source is turned so its longer tail is positive
(the sign of its skewness). Each route gets a robust z score on it: (source − median) / (1.4826 × median absolute
deviation). A component's axis is the routes with robust z above 2. Components go in order of excess kurtosis, highest
first, until 10 distinct axes of at least 2 routes. Each source is pooled round-robin with whole-route L8, the source
first, so each try is m23 with one change, its source. The citation is verified (Crossref and OpenAlex, 2026-12-20,
`results/h21/cite-audit-neurips-20261220-r27.md`): Hyvarinen 1999, IEEE Trans. Neural Netw. 10(3):626-634, whose
abstract introduces the contrast functions and the fixed-point algorithm. sklearn's FastICA names Hyvarinen and Oja
2000 (Neural Netw. 13(4-5):411-430) as its source.
The recipe was committed (`b82350e`) before any H21b output was seen.

The brief's first suggested try scored the source alone. This section pooled from the first try instead, because m23
is itself pooled and every family since j59 scored its first try pooled.

- **j69**: 32 components.
- **j70**: 16 components (FastICA first whitens onto the failing routes' 16 largest-variance directions).

## Label-free checks before each score (measured)

| id | excess kurtosis, top 10 (lowest of all) | source sizes | routes in no axis / in two or more | seed stability, median (lowest axis) | Spearman with route-mean distance, all / covered pairs (Ward 0.59) | with Ward's co-membership | best-match Jaccard to m15's axes | m23's axes matched in the pool at |
|---|---|---|---|---|---|---|---|---|
| j69 | 54.9, 46.3, 46.0, 40.8, 35.0, 32.2, 28.9, 28.7, 24.3, 20.4 (2.5) | 11, 15, 11, 16, 15, 14, 10, 13, 11, 15 | 78 / 25 | 0.89 (0.08) | 0.34 / 0.18 | 0.09 | 0.08 to 0.38 | 0.95, 0.29, 1.00, 0.07, 1.00, 1.00, 0.12, 0.23, 0.27, 0.62 |
| j70 | 42.9, 41.9, 33.3, 20.4, 18.2, 16.1, 12.3, 10.4, 9.8, 9.6 (1.7) | 12, 12, 10, 13, 13, 12, 17, 15, 11, 14 | 84 / 29 | 1.00 (0.87) | 0.62 / 0.28 | 0.43 | 0.09 to 0.70 | 0.95, 0.31, 1.00, 0.07, 1.00, 1.00, 0.12, 0.24, 0.40, 0.62 |

FastICA converged in both. Seed stability is the best-match Jaccard of each seed 0 axis to the axes from FastICA seeds
1-9. The co-membership distance between two routes is the number of a source's axes that hold exactly one of them; no
row is above the 0.9 collapse line. The axes sit a little further out than the failing set as a whole: the median norm
of axis members is 6.34 (j69) and 7.73 (j70) against 5.58 for all failing routes. `tails.py` showed how each axis is
made: at 32 components every component is heavy-tailed, and each kept axis is 3 to 5 far routes (robust z above 6)
plus 6 to 12 nearer ones. Both sources hold all of m15's small outlying groups (7, 4 and 3 routes; j70 also its 8),
but split across several axes, so m23's 7-, 8- and 4-route axes are not matched whole in either pool.

## Scores (measured, H21b, 593 routes, 174 failing)

Scoring is as in `results/h21/j67/commands.sh`. It uses the pair manifest with the `-sNN` suffix stripped and 2,000
pair replicates. Brackets are 95% intervals, and p is one-sided. Rank-averaged is the best match within the first k
axes, averaged over k = 1 to 10; top-10 is the k = 10 term.

| id | top-10 (CustomObstacles / Wall / PedestriansOnRoad) | minus B3-behaviour | minus m23 | minus B3-infraction | rank-averaged, minus B3-behaviour / minus m23 | methods tried |
|---|---|---|---|---|---|---|
| j69 | 0.358 (0.210 / 0.529 / 0.333); chance 0.127 | +0.205 [+0.037, +0.375], p 0.004 | −0.037 [−0.200, +0.063], p 0.724 | +0.071 [−0.096, +0.247], p 0.224 | 0.186: +0.071 [+0.004, +0.151] / −0.102 [−0.231, −0.012] | 271 + 1 |
| j70 | 0.400 (0.210 / 0.529 / 0.462); chance 0.124 | +0.248 [+0.056, +0.462], p 0.001 | +0.006 [−0.136, +0.143], p 0.424 | +0.113 [−0.077, +0.332], p 0.130 | 0.237: +0.121 [+0.024, +0.230] / −0.052 [−0.166, +0.042] | 271 + 2 |

The rivals on the same manifest and bootstrap: m23 0.288 rank-averaged (top-10 0.395: 0.210 / 0.529 / 0.444),
B3-behaviour 0.116, B3-infraction 0.252. Recall at Jaccard 0.5 is 0.33 for both; the decoy hit rate is 0 for both.

## How each try was chosen

j69's row was committed in `44942bf` and j70's in `fe19ba7`, each before its score.

- **j69** is the recipe as fixed before any output.
- **j70** changes one thing, the number of components. Its reason is j69's label-free output: with as many components
  as PCA dimensions, every direction was heavy-tailed and each axis rested on 3 to 5 far routes, so ICA seemed to give
  each handful of far routes its own low-variance direction. With 16 components those directions are dropped before
  the rotation. `tails.py` was run at 16 and 8 components (label-free) before j70's row.

## Reading

- **ICA does not group failing routes better than m23 on H21b.** j69's grouping is the least like m15's of any recent
  family (co-membership Spearman 0.09 with Ward's), and it is the one that lost, with its rank-averaged interval wholly
  below zero.
- **j70 ties m23 at top-10 but not on the ranking.** Its top-10 is 0.400 against 0.395, and its PedestriansOnRoad is
  0.462 against 0.444. Its rank-averaged score is 0.237 against 0.288, almost the same as j68's 0.238. A likely reason
  (inferred, not measured per k) is the same as for j68: the pool puts a 12-route source axis first, while m23's first
  axis holds 167 routes and matches the large failure types at once.
- **Fewer components moved the grouping back toward m15.** j70 is more stable over seeds (1.00 against 0.89) and
  closer to m15 (Spearman 0.62 against 0.34; m15's 20-route axis matched at 0.70). The part of j70 that scores well
  looks like m15's outlying routes again, now cut along heavy-tailed directions. This is the third family in a row
  (j66, j68, j70) to converge on those routes.
- **Why stop at two.** Both tries sit below m23 on the rank-averaged score, with intervals including or below zero.
  The different grouping lost, and the better one converged toward m15. The moves left (8 components, ICA fitted on
  all routes, two-sided tails, another threshold) would each pick a knob after reading these scores.

## Not run

- 8 components (`tails.py` output exists, label-free only; not scored).
- ICA fitted on all 593 routes and applied to the failing ones.
- Two-sided tails (each component's two tails as two axes).
- Negentropy order in place of kurtosis; another robust z threshold.

## Files

`commands.sh` holds the exact commands in order. `axes/` holds the sources, pools and rivals. `report-j69.json` and
`report-j70.json` are the sprint scores. `rankavg-*.json` are the rank-averaged scores. `match.py` and `summary.py`
are copied from `results/h21/j67/`. `tails.py` is the label-free check of how each axis is made. The coverage of m15's
small groups by the union of a source's axes was computed with a short inline snippet (route ids only), not saved.
