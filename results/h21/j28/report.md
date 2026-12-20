# j28-j33: reading scene content without labels (exploratory, dev, H21b only)

Laptop worker 20261201-004541-6239, 2026-12-01. Method search family A, reopened at Jerry's direction (2026-12-01).
**Exploratory.** H21b has been read by 232 tries before this batch, so any lead here is a candidate only. It needs a
fresh blind pool before it is a result. Every number is measured on this laptop unless marked otherwise.

## What was already tried in this family

The log has 232 tries. The ones that touch "scene content" or the three suggested mechanisms are these. Pooling of
views is round-robin axis pooling (m09, m10, m20, m23, m28, m40-m44, r03, r11) or feature concatenation (m22, m27,
m35, r07). No row builds one grouping from a co-association matrix over many clusterings. Image-side views were
read as plain m03 clusters: `vision_bridge` and `all_tokens` L0-L3 windows (m05, m18, r07, r09), and unpooled
image tokens, ViT tokens and DINOv2 on the saved frames (u01-u14, img-mean); none separated the gaps better than
the planner's window view. Removing behaviour was tried as an OLS residual of `driving_queries` on the four `kin`
columns (j06), as behaviour strata (j07), and as activations plus kinematics (m06, r02). Window position was
removed by iterative nullspace projection before a probe (j26, j27). Neighbour contrasts were tried with the 10
nearest passing routes in window space (j05, m38, m46), with a passing-only mixture (j12), with a local tangent
plane (j13), with unit length (j11), and with neighbours matched on the early route (j14). The caption row
(`caption`, views prereg) exists for the test pools, but on H21 captions exist only for seed 24's 52 failing routes
(`results/savio/h24-h25/h25-groups.json`), so no caption view covers H21b's 174 failing routes.

## Changes from the suggested ideas

- **Idea 1, late fusion by co-association, is new.** It is kept as j28.
- **Idea 2 is j06 on another site plus j26's position removal.** Both parts were tried. It is replaced by j30, a
  behaviour-matched contrast. j30 matches each failing route to passing routes that drove the same way, at the same
  point of the route, and subtracts what those routes' cameras showed. This is local and nonparametric, where j06
  was one global linear fit. Its match is in behaviour space, where j05 and j14 matched in activation space.
- **Idea 3 is j14 with one neighbour.** j14 (10 nearest passing routes in early-route space, difference at the
  window) failed because early neighbours were the window neighbours. It is replaced by j32, a canonical
  correlation readout. j32 keeps only the directions that the image tokens and the planner's queries share. These
  are the scene content the planner actually encodes, without image nuisance such as light, and without
  planner-only state such as its own speed.

## Pool, views and scoring

- **Pool:** H21b, 593 routes, 174 failing, `results/savio/f2d-h21b/pool/{cache.npz,cache-w50.npz}`. The method
  reads cache arrays, the pass/fail flag and the failure step only. It never reads `routes.jsonl`, the manifest,
  or a gap field.
- **Views:** see `j28_scene.py`. Each is standardised over all routes, then PCA 32 is fit on all routes. Label-free
  check before any row (ridge on B3-behaviour's nine kinematic features, 5 folds): kinematics explain 0.23 of the
  `vision_bridge` window's PCA-16 variance (0.55 of its first component), 0.36 of the L8 query window's, and 0.51
  of the whole-route L8 view's.
- **Scoring:** `sprint_score.py` under A2/A1 as the j rows: gaps CustomObstacles, Wall, PedestriansOnRoad; the six
  decoys; 2,000 replicates, bootstrap seed 0; manifest `results/h21/j18/manifest-pair-fixed.json` (pair without
  `-sNN`, 100 Fail2Drive pairs). Rivals B3-behaviour (primary) and m23 (`results/h21/h21b/axes/m23.json`);
  B3-infraction reported. This gives the top-10 mean best Jaccard, the failing-only chance, and row minus
  B3-behaviour and row minus m23 with 95% intervals.
- **Rank-averaged best Jaccard:** `sprint_score.py` computes only the top-10 term. The rank average (running best
  over the first k distinct axes, averaged over k = 1 to 10) comes from `results/h21/rescore-final/score_views.py`
  on the named gaps, with the same manifest and 2,000 pair draws, once with `--rival B3_behaviour` and once with
  `--rival m23`.
- **Lead:** a row whose top-10 score is above m23's 0.395. An idea whose first row is not a lead gets at most one
  more row. That row's recipe is written after the first score, with a reason from the first row's own outputs and
  no key read.
- **Count:** each scored row is one try, written "232 + n" in the order the rows are scored.

Audit note on j29's reason (2026-12-20, cite audit r31, `results/h21/cite-audit-neurips-20261220-r31.md`; measured label-free): the "within co-association" values 0.61, 0.66, 0.81 and 0.98 are means over each group's square block, diagonal included. Off the diagonal, the measure j29's cohesion ranking uses, they are 0.55, 0.63, 0.77 and 0.98. The reason still holds: those groups stay far tighter than their about 0.12 to the rest.

## Recipes, written before each score

| id | date | pool | settings | score (CustomObstacles / Wall / PedestriansOnRoad) | top-10 minus B3-behaviour / minus m23 [95%] | rank-averaged, minus B3-behaviour / minus m23 [95%] | methods tried |
|---|---|---|---|---|---|---|---|
| j28 | 2026-12-01 | H21b | `j28_scene.py coassoc`, views `route-dq8` (whole-route L8, m23's FullyBlocked/Wall view) and `win-vb` (50-frame `vision_bridge` window, the image-side view). Per view, 100 k-means runs on the 174 failing routes' PCA 32 scores, k uniform in 2..20, `n_init` 1, seeds from `default_rng(0)`. Co-association = share of the 200 partitions that put two routes together. Ward on the matching Euclidean map (squared distance = 2 (1 - co-association)), cuts 2/3/5, A2 continuation, cut order and largest first. Not pooled: the fusion is the pooling | 0.212 (0.243 / 0.268 / 0.125); failing-only chance 0.124; recall at 0.5 0.00; decoy hits 0 | +0.060 [+0.010, +0.197], p 0.009 / −0.182 [−0.357, +0.053], p 0.925 | 0.163: +0.047 [+0.020, +0.121] / −0.126 [−0.264, +0.033] | 232 + 1 |
| j29 | 2026-12-01 | H21b | `j28_scene.py coassoc --rank cohesion`: j28's 200 partitions and co-association map unchanged (same views, runs and seed). Candidates: every node of the Ward tree on that map holding at least 5 and fewer than all 174 failing routes. Rank by cohesion = mean co-association inside the node (off-diagonal) minus mean co-association to the other failing routes, highest first, larger node on ties; a node with Jaccard 0.8 or more against one already kept is skipped (`pool_axes.py`'s rule); top 10. Not pooled. Reason, from j28's own outputs with no key read (`diag/j29-reason.json`): whole-route L8's compact groups of 8, 12, 5 and 3 routes are tight in j28's consensus (within co-association 0.61, 0.66, 0.81, 0.98 against about 0.12 to the rest) but j28's cut-order ranking lists only large balanced groups (first split 136 / 38), so its best match to those groups is 0.08 to 0.32. A cohesion ranking reads the same tree and lists the groups both views agree on first. Last row for idea 1 whatever it scores | 0.149 (0.214 / 0.167 / 0.067); failing-only chance 0.084; recall at 0.5 0.00; decoy hit rate 0.2 | −0.003 [−0.090, +0.190], p 0.363 / −0.245 [−0.443, +0.031], p 0.958 | 0.095: −0.020 [−0.078, +0.090] / −0.193 [−0.351, −0.004] | 232 + 2 |
| j30 | 2026-12-01 | H21b | `j28_scene.py matched`, k 10. Behaviour space = B3-behaviour's nine kinematic features (window mean, min, max and final speed, mean acceleration, largest deceleration, route mean speed, stopped share, log step count) plus log window-end step, standardised over all routes. Each failing route's `win-vb` PCA 32 score minus the mean score of its 10 nearest passing routes in behaviour space. Residuals not rescaled. Ward 2/3/5, A2 continuation. Pooled by `pool_axes.py` with whole-route L8 (m03, `route-L8`), whole-route first | 0.288 (0.228 / 0.529 / 0.106); failing-only chance 0.124; recall at 0.5 0.33; decoy hits 0 | +0.136 [+0.018, +0.310], p 0.006 / −0.107 [−0.274, +0.032], p 0.815 | 0.207: +0.091 [+0.026, +0.174] / −0.082 [−0.210, +0.012] | 232 + 3 |
| j31 | 2026-12-01 | H21b | `j28_scene.py matched --against failing`, k 10: j30 with one change. The 10 behaviour matches of each failing route are drawn from the other 173 failing routes, not from the passing routes. Same behaviour space, same `win-vb` PCA 32 view, residual not rescaled, Ward 2/3/5 with A2 continuation, pooled with whole-route L8 first. Reason, from j30's own outputs with no key read (`diag/j31-reason.json`): failing routes have no passing route that drove like them. Their mean behaviour distance to their 10 passing matches is 2.12, against 0.90 between passing routes, so j30's residual carries the behaviour gap instead of removing it. Kinematics predict j30's failing residuals better than the raw image view (cross-fitted R² 0.57 against 0.38), and its cut-5 groups explain more behaviour variance (0.38 against 0.20). Failing-to-failing matches are closer (1.60). Last row for idea 2 whatever it scores | 0.306 (0.269 / 0.529 / 0.120); failing-only chance 0.127; recall at 0.5 0.33; decoy hits 0 | +0.154 [+0.037, +0.321], p 0.002 / −0.088 [−0.261, +0.065], p 0.765 | 0.217: +0.102 [+0.038, +0.186] / −0.071 [−0.220, +0.040] | 232 + 4 |
| j32 | 2026-12-01 | H21b | `j28_scene.py cca`, D 8, ridge 0.1. CCA between `win-vb` and `win-dq8` PCA 32 scores, fit on all 593 routes: each view's covariance plus 0.1 × its mean variance on the diagonal, whitened, and the SVD of the whitened cross-covariance. Per route, the mean of the two views' standardised canonical variates over the top 8 pairs. Ward 2/3/5, A2 continuation. Pooled with whole-route L8 first | 0.310 (0.244 / 0.529 / 0.156); failing-only chance 0.127; recall at 0.5 0.33; decoy hits 0 | +0.158 [+0.028, +0.318], p 0.006 / −0.085 [−0.241, +0.061], p 0.799 | 0.206: +0.090 [+0.009, +0.194] / −0.083 [−0.225, +0.021] | 232 + 5 |
| j33 | 2026-12-01 | H21b | `j28_scene.py cca --partial`, D 8, ridge 0.1: j32 with one change, partial CCA. Before the CCA, each view's PCA 32 scores lose their ridge prediction (alpha 1, fit on all 593 routes, no labels) from the behaviour block (B3's nine kinematic features plus log window-end step). Then the same CCA, the same mean of standardised canonical variates over the top 8 pairs, Ward 2/3/5 with A2 continuation, pooled with whole-route L8 first. Reason, from j32's own outputs with no key read (`diag/j33-reason.json`): j32's strongest canonical pair (correlation 0.95) is mostly ego-motion. Behaviour predicts it at cross-fitted R² 0.72, against 0.05 to 0.19 for pairs 2 to 8, so the shared readout spends its first direction on how the car moved. Last row for idea 3 and last try of this batch, whatever it scores | 0.282 (0.243 / 0.529 / 0.075); failing-only chance 0.125; recall at 0.5 0.33; decoy hits 0 | +0.130 [+0.013, +0.300], p 0.013 / −0.112 [−0.293, +0.048], p 0.780 | 0.202: +0.086 [+0.019, +0.176] / −0.086 [−0.230, +0.031] | 232 + 6 |

Audit note (2026-12-20, `results/h21/cite-audit-neurips-20261220-r30.md`; rows unchanged): j31's reason has one
direction reversed. `diag/j31_reason.py` fits ridge regressions **from** j30's residuals (and from the raw image
view) **to** each of the ten behaviour columns and averages the cross-fitted R² (0.567 against 0.376, rerun today).
So the residuals predict behaviour better than the raw view does; the row's "kinematics predict j30's failing
residuals" reads it the other way. The other numbers in j31's and j33's reasons reproduce (2.12, 0.902, 1.598;
canonical correlations 0.951 to 0.681; R² 0.723 for pair 1 and 0.049 to 0.188 for pairs 2 to 8, which is behaviour
predicting each pair, as j33's row says). No work is cited in these rows. The method names were checked as records:
CCA is Hotelling (1936, Biometrika 28(3-4):321-377), and adding a multiple of the identity to each covariance is
the "canonical ridge" of Vinod's title (1976, J. Econometrics 4(2):147-166; body not read). j33's "partial CCA" removes a ridge (alpha 1)
prediction from the behaviour block, which differs from the ordinary least-squares residual by 3.0% in Frobenius norm
on the image view (measured).

Rivals on the same manifest and bootstrap (measured; they equal the recorded H21b values to six decimals): top-10
B3-behaviour 0.152, m23 0.395, B3-infraction 0.287; rank-averaged B3-behaviour 0.116, m23 0.288, B3-infraction
0.252. Each row's p is one-sided against the rival. B3-infraction deltas are in `report-<id>.json` (`vs`).

## Reading

**Null.** No row is a lead: all six are below m23 on both metrics. Every interval against m23 includes 0 except
j29's rank average, which is below it. No row is separated from B3-infraction. Five of the six are above
B3-behaviour (top-10 intervals above 0), as every pooled j row has been. This batch brings the H21b count to 238
tries.

- **Idea 1, co-association fusion (j28, j29): dead end, stopped.** Fusing whole-route L8 with the image window into
  one consensus tree lost what round-robin pooling keeps. Wall fell from 0.529 to 0.268, because the route view's
  12-route Wall group is not in a balanced consensus tree's top 10. Ranking the consensus tree's nodes by cohesion
  (j29) went the other way and listed only 5- to 7-route groups (0.149, about B3-behaviour).
- **Idea 2 replacement, behaviour-matched image contrast (j30, j31): no lead, stopped.** Matching on passing routes
  failed for a measured reason: no passing route drove like a failing one. Matching on other failing routes (j31,
  0.306) gave CustomObstacles 0.269. That is the highest CustomObstacles of any pooled j row (j20 0.243 and
  whole-route L8 0.210 before it), and it comes from j31's own axes, since whole-route L8's best is 0.210. It is one
  number on a pool read 238 times, and PedestriansOnRoad stayed at 0.120 against m23's 0.444.
- **Idea 3 replacement, CCA shared readout (j32, j33): no lead, stopped.** The image and planner windows share a
  strong 8-dimensional subspace (canonical correlations 0.95 to 0.68). Its first direction is ego-motion, but
  removing behaviour first (j33) lowered the score from 0.310 to 0.282.
- **What the batch says about "failure types are scene types".** On H21b, the image-side window (`vision_bridge`,
  mean-pooled over tokens and over 50 frames) does not carry the PedestriansOnRoad grouping that the planner's L8
  window gives m23 (0.444). The best scene-content row here reaches 0.156 on PedestriansOnRoad (j32). The pooled
  cache holds no per-frame or per-token image features, so a spatial readout (where in the image the novel object
  sits) cannot be built from local data. Captions exist for seed 24's failing routes only. **Unverified:** whether
  per-token image features or full captions on all three seeds would do better. That needs the Savio shards, not
  this cache.
- **Exploratory only.** H21b has been read by 238 tries now. Nothing here is a result. Any follow-up, for example
  j31's CustomObstacles group, needs a fresh blind pool first.

## Files

- Method: `docs/research/experiments/f2d-dev-simlingo/j28_scene.py`. Tests: `tests/test_j28_scene.py` (6).
- Axes `axes/`; sprint reports `report-<id>.json`; rank-averaged reports `rankavg-<id>-vs-<rival>.json`; label-free
  reasons for j29, j31 and j33 in `diag/`; every command in `commands.sh`; `summary.py` prints a row.
