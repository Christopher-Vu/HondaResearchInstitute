# j118: vision-coupled canonical variates of L8 (regularised CCA; exploratory, dev, H21b only)

Laptop worker 20261212-043512-13611, 2026-12-12, resumed from the recipe of worker 20261212-000905-20301 (`40a0780`).
**No lead.** j118's rank-averaged difference from m23 is −0.077 [−0.219, +0.017] (measured), so its interval includes
zero and there is no `heldout-protocol.md`. The family stopped after 1 of its 5 tries under its stop rule, because
j32 and j33 had already tried CCA between the same two sites and also sat below m23. H21b has now been read by 296
tries (a parallel worker adds rows from j113, and the orchestrator reconciles the count), so nothing here is a result.
H27 was not read.

## Which family, and why

Finding 1 says captions beat behaviour because they read the visible inserted objects. m15's points (the 50-frame
window mean of `driving_queries` L8) mix what the planner sees with how the car moves. Canonical correlation analysis
(CCA; Hotelling 1936, not yet checked against the citation ledger) finds pairs of directions, one in each of two
spaces, whose scores correlate most across routes. Fitted between `vision_bridge` (the perception input to the language
model) and m15's points, the L8-side variates should be the part of L8 that moves with what the camera shows. Grouping
on them alone drops the L8 directions that no vision direction explains.

j32 (2026-12-01, `results/h21/j28/report.md`) fitted ridge CCA between the same two sites. j118 differs from it in four
ways: it keeps the L8 side only, it uses m15's exact points, it picks the number of pairs with a permutation null
instead of a fixed 8, and it puts the source first in the pool.

## Method

The script is `src/discovery/j118_rcca.py`; the tests are in `tests/test_j118_rcca.py` (3 pass). It uses numpy, scipy
and sklearn only and adds no dependency.

- **Inputs, on all 593 routes, no outcome used.** X is `vision_bridge`'s window mean from
  `results/savio/f2d-h21b/pool/cache-w50.npz`. That site has one vector per route (593 × 3 summaries × 896) and no layer
  axis, so m15's code path takes the window summary directly. It is standardised, reduced to PCA 32, and the scores are
  standardised. Y is m15's points (j91's `m15_points`). Ward on Y gives `m15-source.json` exactly (the script checks this
  on the real cache and stops otherwise).
- **CCA.** Ridge 0.1 of the mean variance, as j32's. Standardised PCA scores already have identity covariance, so the
  ridge only divides every correlation by 1.1. The directions are those of plain CCA.
- **Pair count.** k is the number of pairs whose correlation is above the 95th percentile of the largest correlation
  over 200 row shuffles of X (seed 0), at least 1.
- **Grouping.** Y's scores on the k pairs are standardised. Ward groups the 174 failing routes at m15's cut schedule
  (cuts 2, 3, 5, then 6, 7, ... until 10 distinct axes). The source is pooled round-robin with whole-route L8, the
  source first.

The recipe was committed before any H21b output. The previous worker ran the label-free step and stopped at its usage
limit before committing the output. This worker ran it again; the output matched byte for byte. The row was committed
(`1a79366`) before the score.

## Label-free checks before the score (measured)

- **Correlations.** 0.983, 0.972, 0.956, 0.943 and 0.934 for pairs 1 to 5, 0.477 at pair 20, 0.424 at pair 21 and
  0.003 at pair 32. The permutation threshold is 0.465, so k is 20 of 32. Each of the five 80% subsamples gives k 19.
- **Motion.** Nine kinematic features predict pair 1's L8 score at a 5-fold R² of 0.725. For pairs 2 to 20 it is at most
  0.119. The median is 0.041 over the kept pairs and 0.005 over the dropped pairs. So the strongest vision-coupled
  pair is how the car moves, as it was for j32 (0.72). The idea assumed that the vision-coupled part would hold less
  motion, and it does not.
- **Group sizes.** Cut 2 gives 166 and 8, cut 3 gives 130, 36 and 8, and cut 5 gives 122, 32, 8, 8 and 4. At cut 12 the
  smallest group has 2 routes. No group has fewer than 4 routes at cuts 2 to 11.
- **Source.** 166, 8, 130, 36, 122, 32, 8, 4, 114 and 8 routes. The median stability over 80% subsamples is 0.90. The
  only unstable axis is source axis 7 (8 routes, 0.29).
- **Close to m15.** The co-membership Spearman with Ward's (m15's) is 0.60, and with route-mean distance 0.32 (Ward's
  own 0.59). m15's 167-, 159-, 139-, 120-, 8- and 4-route groups are in the source at 0.81 to 1.00. Its 7-route group
  is there at 0.57, and its 3- and 19-route groups at 0.38 and 0.23.
- **Pool.** 166, 8, 8, 130, 36, 12, 116, 38, 8 and 5 routes: source axes 1, 2, 3, 4 and 7 and whole-route L8 axes 2,
  4, 5, 6 and 7. m15's exact 4-route group is source axis 8 and falls outside the 10. m23's axes are in the pool at
  0.91, 0.25, 1.00, 1.00, 1.00, 1.00, 0.56, 1.00, 0.11 and 1.00. So m23's 7- and 4-route axes are missing and its
  20-route axis is only partly there.

## Scores (measured, H21b, 593 routes, 174 failing)

Scoring follows `results/h21/j98/commands.sh`: the pair manifest with the `-sNN` suffix stripped, and 2,000 pair
replicates. Brackets are 95% intervals, and p is one-sided. The floor-ratio margin is freeze-rule candidate B, from
`floor.py`. It is descriptive and did not enter any decision.

| id | top-10 (CustomObstacles / Wall / PedestriansOnRoad) | minus B3-behaviour | minus m23 | rank-averaged, minus B3-behaviour / minus m23 | floor ratio; margin over m23 | methods tried |
|---|---|---|---|---|---|---|
| j118 | 0.308 (0.210 / 0.529 / 0.184) | +0.156 [+0.006, +0.305], p 0.021 | −0.087 [−0.271, +0.034], p 0.823 | 0.212: +0.096 [+0.019, +0.184] / −0.077 [−0.219, +0.017] | 1.909; −0.198 [−0.975, +0.382] | 295 + 1 |

The rivals, scored on the same manifest and bootstrap, are m23 at 0.288 rank-averaged (top-10 0.395), B3-behaviour at
0.116 and B3-infraction at 0.252. The recall at Jaccard 0.5 is 0.33, the decoy hit rate 0.0 and the failing-only
chance level 0.122. The rank-averaged scores per unit (CustomObstacles / Wall / PedestriansOnRoad) are
0.191 / 0.312 / 0.132 for j118 and 0.189 / 0.351 / 0.325 for m23.

## Reading

- **The vision-coupled part of L8 does not group failing routes better than m23 on H21b.** At the point estimate j118
  is below m23, and its interval includes zero.
- **It is m15's grouping with less in it.** Twenty of 32 directions pass the null, and Ward on them gives back most
  of m15's groups. The pool loses m23's 7- and 4-route axes, and PedestriansOnRoad is where j118 falls short (top-10
  0.184 against m23's 0.444). Earlier reports read m15's small groups as the ones that carry PedestriansOnRoad (j91,
  j98). That reading was not checked again here.
- **The image site and the planner share motion first.** The strongest pair (correlation 0.983) is ego-motion. So
  `vision_bridge` already carries how the car moves, and CCA cannot use it to remove motion from L8.
- **Above behaviour, as j32 was.** j118's rank-averaged margin over B3-behaviour is +0.096 [+0.019, +0.184]. j32's was
  +0.090 [+0.009, +0.194].

## Not run

- **A pool order that keeps source axis 8 (m15's exact 4-route group).** It would move j118 toward m23. The reason to
  want it comes from the score, so it would fit the score and test nothing new about CCA.
- **Dropping pair 1 (the motion pair).** j33 took behaviour out of both sites before CCA, and its score fell from j32's
  0.310 to 0.282. Nothing in j118's label-free output says that dropping one more motion direction would give a
  different grouping.
- **Another ridge, null quantile or number of shuffles.** On whitened inputs the ridge changes no direction. Nothing
  points to another quantile.

## Limits

- This is dev-only and post-selection. H21b has been read by 296 tries, and SimLingo's outcomes were read before
  scoring.
- The Hotelling 1936 citation is not yet in the citation ledger.
- The pool's round-robin keeps only source axes 1 to 4 and 7, so source axes 8 to 10 cannot affect the score.
- The stability check refits the CCA and k but keeps the PCA fitted on all 593 routes.
- The tried count (296) is this worker's own. The orchestrator reconciles it with the parallel j113 to j117.

## Files and cost

- `commands.sh` lists the commands in order (bash).
- `axes/` holds the source, the pool and the rivals (`j32-source.json` copied from `results/h21/j28/axes/`).
- `report-j118.json` holds the sprint scores, and `rankavg-j118-*.json` the rank-averaged scores.
- `j118-labelfree.txt` and `j118-score.txt` hold the printed output.
- `match.py`, `summary.py` and `floor.py` are copied from `results/h21/j76/`.

The source took 6.1 s of wall-clock time and the score 2.6 s (measured, on the laptop CPU).
