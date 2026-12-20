# Family B on H21b, j34 to j39: stability and supervision by outcome

Laptop worker 20261201-004543-22863, 2026-12-01. Method search reopened at Jerry's direction (2026-12-01).
**Exploratory.** H21b has been read by 232 tries before this batch, so a lead here is a candidate only. It needs a
fresh blind pool before it is a result. Nothing here enters the UniAD read.

## What family B already tried

Stability has so far been a check run after a method was fixed, never the thing that chose axes. Lead robustness
(m40, m23, m41, m12, m49) refit leads on 80% resamples of pairs and found m12 and m49 fragile, but no method
pooled many perturbed clusterings into one answer. j15 ranked HDBSCAN clusters by HDBSCAN's own persistence (one
clustering, 0.063). Axes have been ranked by size and cut order (m03 onward), cohesion inside a size band (j03),
atypicality (j18), failure share (j19) and HDBSCAN persistence (j15), never by held-out evidence. Supervision by
outcome was tried as: m04 (one in-sample logistic pass/fail probe picks PCA components; failing routes clustered
there, 0.120 on the sprint pool; r04 pooled it), m19 and r01 (probe AUROC picks layers, and the probe reads window
position), m01 (enrichment of dictionary latents in failing routes), m47 and m48 (random-forest leaf similarity,
0.154), v2 and m49 (mixtures on failing routes), j02 and j04 (contrast with or whitening by passing routes), and
j26 and j27 (cross-fitted MLP probe after removing window position, clustering on attributions, 0.280 and 0.269
pooled). j27's reading: the pass/fail signal survives position removal but is shared across failure types.

## Checked against the log

- **Idea 1, consensus clustering:** not tried. Run as j34.
- **Idea 2, orthogonal pass/fail discriminant subspace:** already tried in substance. m04 clusters failing routes in
  a pass/fail probe's subspace, and j26 added cross-fitting and position removal. More orthogonal directions on top
  is a small change. **Replaced** by a different mechanism: a mixture of pass/fail experts (j36). Each failing group
  gets its own pass/fail boundary, and each failing route moves to the expert that separates it best on held-out
  folds. This targets j27's finding directly: one shared boundary cannot split failure types, several local ones
  might.
- **Idea 3, group-then-verify:** not tried. Verifying a cluster with a classifier on the same features that formed
  it is circular, because Ward clusters are separable in their own space. So the verifier reads the other summary
  family (a group formed on route means is verified on approach windows, and the reverse). Run as j38.

## Rules fixed before any score

- One scored row per try, at most 6 tries (233 to 238 in the global count). At most two tries per idea.
- **Lead:** a top-10 point score above m23's 0.395. An idea with no lead after its first try gets one variant at
  most, with the reason taken from that try's own label-free outputs, written here before its score.
- Scoring is as the j rows: `sprint_score.py`, manifest `results/h21/j18/manifest-pair-fixed.json` (pair without
  `-sNN`, 100 pairs), gaps CustomObstacles, Wall, PedestriansOnRoad, the six decoys, 2,000 replicates, seed 0, rivals
  B3-behaviour (primary) and m23, B3-infraction reported. The rank-averaged best match (mean over k = 1 to 10 of the
  best Jaccard in the top k) comes from `f2d-unpooled/view_score.py` on the same manifest, with paired intervals
  against B3-behaviour and m23.
- Rivals, measured here before any try: m23 0.395 top-10 / 0.288 rank-averaged; B3-behaviour 0.152 / 0.116;
  B3-infraction 0.287 / 0.252 (`rivals-rabm.json`).

## Rows

Columns follow VARIANTS.md. Score is top-10 mean best Jaccard (CustomObstacles / Wall / PedestriansOnRoad), then
rank-averaged and the failing-only chance. Deltas are row minus rival, 95% interval, one-sided p.

| id | date | pool | settings | score (CustomObstacles / Wall / PedestriansOnRoad) | delta vs B3-behaviour / m23 [95% interval], p | methods tried |
|---|---|---|---|---|---|---|
| j34 | 2026-12-01 | H21b | `j34_consensus.py` defaults, seed 0. 300 runs. Each run draws one view from {route mean, 6-frame window, 50-frame window} x `driving_queries` L5, L8, L10, L20 (12 views), 80% of all 593 routes without replacement, and half of the 896 units; it standardises and fits PCA 32 on the drawn routes, then clusters the drawn failing routes by Ward or k-means (equal odds, k uniform in 2 to 10). Co-association over the 174 failing routes = runs that put two routes together / runs that drew both. Candidates: every node of the average-linkage tree on 1 - co-association with at least 5 routes. A candidate is kept only if its best-match Jaccard with some cluster of a run is at least 0.5 in more than half the runs that drew 5 or more of its routes; kept candidates are ranked by mean best-match Jaccard over those runs, and one within Jaccard 0.8 of a kept axis is skipped. Standalone, not pooled: the runs already span route and window views. Label-free output before scoring: only 4 candidates pass the recurrence rule (sizes 29, 37, 19, 5; mean recurrence 0.57, 0.56, 0.50, 0.45), so the row emits 4 axes | 0.157 (0.140 / 0.275 / 0.056); rank-averaged 0.147; failing-only chance 0.095; recall at 0.5 0.00; decoy hits 0 | top-10: +0.005 [−0.053, +0.094], p 0.337 / −0.238 [−0.457, −0.017], p 0.989; rank-averaged: +0.031 [−0.024, +0.119], p 0.120 / −0.141 [−0.310, +0.020], p 0.941 | 232 + 1 |
| j36 | 2026-12-01 | H21b | `j36_experts.py` defaults. Input exactly j26's: `frames.npz` `driving_queries` L8, mean over each route's valid window frames, standardised, PCA 32 on all routes, then the 13 directions that predict window position within either outcome removed (`j26.position_directions`), 19 dimensions, standardised. Mixture of pass/fail experts, hard-assignment EM: for K experts, 11 starts (Ward's K clusters of the failing routes and 10 random labellings, seed 0). Each round, in each of 5 contiguous folds over the failing rows, expert k is a balanced L2 logistic regression (C 1) of all passing routes against the training-fold failing routes assigned to k; a held-out failing route's score under k is its decision value minus the passing routes' mean, divided by their SD; every failing route moves to its best expert. Rounds stop when nothing moves (cap 30). The start with the highest mean held-out best score is kept (label-free). Axes K = 2, 3, 5, largest first within K, distinct (A2), top 10; pooled by `pool_axes.py` with whole-route L8 first, as j26. Design decision on a toy before any score (`tests/test_j36_experts.py`): from Ward's start alone, a nuisance split leaves every expert with the same boundary and nothing moves (adjusted Rand 0.003); random restarts fix it. Label-free output before scoring: no fit converged (all hit the 30-round cap, so assignments oscillate); groups are large and even (K 2: 94 / 80; K 3: 77 / 52 / 45; K 5: 65 / 48 / 26 / 18 / 17); the pooled top 10 has sizes 166, 94, 8, 80, 77, 12, 52, 116, 45, 38 | 0.295 (0.258 / 0.529 / 0.099); rank-averaged 0.219; failing-only chance 0.122; recall at 0.5 0.33; decoy hits 0 | top-10: +0.143 [+0.016, +0.303], p 0.013 / −0.099 [−0.283, +0.033], p 0.788; rank-averaged: +0.103 [+0.029, +0.190], p 0.001 / −0.069 [−0.212, +0.026], p 0.819 | 232 + 2 |
| j38 | 2026-12-01 | H21b | `j38_verify.py` defaults. Candidates: m03 clusterings (standardise, PCA 32 on all routes, Ward on the failing routes) of 8 views, the route mean (`cache.npz` slot 0) and the 50-frame window mean (`cache-w50.npz` slot 1) at `driving_queries` L5, L8, L10, L20; every cluster at cuts 2 to 10 with at least 5 routes; 123 distinct candidates. Verification on the other summary only: a group formed on a route view is tested on the four window views, a window group on the four route views (each view standardised, PCA 16 on all routes, the 64 columns standardised over the failing routes). A balanced L2 logistic regression (C 0.1) tells the group from the other failing routes; out-of-fold AUROC over 5 repeats of stratified 5-fold (seeds 0 to 4), averaged. Rank by AUROC minus its Hanley-McNeil standard error (a small group needs more evidence); skip a candidate within Jaccard 0.8 of one kept; top 10; standalone, not pooled (the candidates already include whole-route L8's groups). Label-free output before scoring (`j38-diagnostic.json`): candidate AUROC 10th / 50th / 90th percentile 0.822 / 0.921 / 0.989, 34% above 0.95; Spearman with size −0.28; the window verifier block is predicted from the route block at mean cross-fitted R² 0.47, so the two views are related but not copies. Top 10: sizes 5, 19, 13, 15, 15, 38, 53, 15, 6, 6 (formed on window, route, window, route, route, route, route, window, route, route), AUROC 0.993 to 1.000 | 0.327 (0.387 / 0.429 / 0.167); rank-averaged 0.154; failing-only chance 0.116; recall at 0.5 0.00; decoy hits 0 | top-10: +0.175 [−0.005, +0.385], p 0.032 / −0.067 [−0.279, +0.146], p 0.686; rank-averaged: +0.038 [−0.028, +0.143], p 0.141 / −0.134 [−0.269, +0.005], p 0.969 | 232 + 3 |
| j39 | 2026-12-01 | H21b | j38 with one change, `--verifier early`: every candidate (the same 123) is verified on the early-route summary (`cache.npz` slot 2, the route's first frames) at L5, L8, L10, L20, built as j38's verifier (PCA 16 each, 64 columns standardised over the failing routes); classifier, folds, evidence rank, 0.8 skip and top 10 as j38; standalone. Reason, from j38's own outputs with no key read: j38's top 10 all verify at AUROC 0.993 or more and 34% of candidates exceed 0.95, so at the top the rank is set by the size term and noise, not by evidence. The route mean contains the window's frames and predicts the window block at R² 0.47, so part of that agreement is shared frames. The early summary shares no frames with the 50-frame window. Label-free output before scoring (`j39-diagnostic.json`): candidate AUROC 10th / 50th / 90th percentile 0.707 / 0.850 / 0.975, 20% above 0.95; top 10 sizes 13, 5, 38, 15, 19, 53, 9, 25, 15, 15, AUROC 0.977 to 0.998. Last try in this batch whatever it scores | 0.161 (0.387 / 0.000 / 0.097); rank-averaged 0.129; failing-only chance 0.118; recall at 0.5 0.00; decoy hits 0 | top-10: +0.009 [−0.075, +0.136], p 0.420 / −0.233 [−0.476, +0.029], p 0.958; rank-averaged: +0.013 [−0.066, +0.108], p 0.411 / −0.160 [−0.357, +0.022], p 0.959 | 232 + 4 |

All numbers in the table are measured on H21b (593 routes, 174 failing, 100 pairs), exploratory, dev. B3-infraction
(reported rival) contrasts, top-10: j34 −0.130 [−0.223, −0.004]; j36 +0.008 [−0.139, +0.184]; j38 +0.041 [−0.143,
+0.263]; j39 −0.126 [−0.237, +0.023].

## Reading

- **No lead.** No try reaches m23's 0.395, and every interval against m23 includes zero or lies below it. j38 (0.327)
  and j36 (0.295) sit between B3-infraction (0.287) and m23; j34 (0.157) and j39 (0.161) are level with
  B3-behaviour (0.152). On the rank-averaged metric every try is further behind m23 (−0.07 to −0.16).
- **Consensus (j34) selects against the groups that score.** Only 4 groups recur in most runs. A label-free check
  after the score (`j34-diagnostic.json`) shows why: the axes that carry m23's score recur weakly under the same
  perturbations. Whole-route L8's 12-route axis (m23's Wall axis, per the earlier attribution diagnostic) has mean
  best-match Jaccard 0.22 and recurs at 0.5 in only 6% of runs. m23's window axes of 7 and 8 routes recur at 0.25 and 0.38, and its 4-route axis
  is below j34's minimum group size of 5, so j34 could never emit it. Any
  threshold loose enough to keep them also keeps noise, so idea 1 stopped after one try (no j35); tuning the
  threshold toward m23's axes would be fitting to them.
- **Several pass/fail boundaries (j36) do not split the gaps either.** With a separate boundary per failing group,
  PedestriansOnRoad stays at 0.099, next to j26's 0.079 and j27's 0.068. CustomObstacles rises to 0.258 (m23 0.210)
  and Wall is the pooled whole-route axis (0.529). The kept fits never converged: at every K the kept start hit the
  30-round cap in a two-state cycle (audit r30, measured: 5 of 11 starts converged at K 2, 1 of 11 at K 3, 0 of 11
  at K 5, and none of those was kept). Idea 2 stopped after one try (no j37). Three outcome-supervised designs (j26, j27, j36) now agree that
  supervision by pass/fail does not find the pedestrian group on this pool.
- **Cross-view verification (j38) finds the best CustomObstacles axis of any activation method so far (0.387**,
  against m23's 0.210, j20's 0.243, and B3-infraction's 0.394), but loses Wall (0.429 against 0.529) and
  PedestriansOnRoad (0.167 against 0.444). Its rank-averaged score is low (0.154) because the matching axes sit late
  in its ranking: verification AUROC is saturated at the top (0.991 to 1.000 in `axes/j38.json`; the row and j39's
  reason say 0.993, audit r30), so the order there is set by size and noise. j39 verified on the early-route summary instead; it keeps CustomObstacles (0.387) and loses Wall entirely
  (0.000).
- **What this says about stability.** Groups that are stable under resampling and view changes are not the gap
  groups here. The one gap axis whose source is known, whole-route L8's 12-route Wall axis, is among the least
  stable. Which m23 axis carries PedestriansOnRoad was not checked here. That fits
  the earlier robustness record (m12 and m49 fragile, m23's slots 9 and 10 unstable). On this pool, stability is not
  a usable ranking signal.

## What is unverified

- Every number is from a pool already read by 232 tries. A lead would need a fresh blind pool; there is none here.
- j38's CustomObstacles 0.387 is one axis on one read pool. Which candidate supplies it, and whether it holds under
  pair resampling or another seed, was not checked. It is a pointer only.
- j36's non-convergence: whether a converging variant (damped moves, or a fixed number of restarts per round) would
  score differently was not run. Audit r30 (2026-12-20, label-free, measured): the kept fits alternate between two
  states, so the cap's parity decides which is returned; a 31-round cap gives kept partitions that agree with the
  scored ones at adjusted Rand 0.37 / 0.81 / 0.24 (K 2 / 3 / 5). See `docs/WHAT_BROKE.md`.
- j34 used one consensus seed. Audit r30 (label-free, measured): seed 1 keeps 5 axes (29, 48, 37, 19, 62) and seed 2
  keeps 2 (34, 37); seed 0's 29-, 37- and 19-route axes recur exactly under seed 1, and its 5-route axis under
  neither seed.
- Audit r30 (measured): j38's and j39's candidates are not m03's groups. `j38_verify.py` runs Ward on unstandardised
  PCA scores, while m03 standardises them, so only 1 of whole-route L8's 9 axes of 5 or more routes is a candidate
  (the 12-route axis's best match is 0.857). The row's reason for listing j38 standalone ("the candidates already
  include whole-route L8's groups") does not hold. Scores stand as run; see `docs/WHAT_BROKE.md`.
- Rank-averaged contrasts come from `view_score.py`, whose bootstrap stream differs from `sprint_score.py`'s; the
  top-10 points agree between the two (m23 0.395, B3-behaviour 0.152 in both).

## Files

Scripts: `docs/research/experiments/f2d-dev-simlingo/j34_consensus.py`, `j36_experts.py`, `j38_verify.py` (j39 is
`--verifier early`), tests `tests/test_j34_consensus.py`, `test_j36_experts.py`, `test_j38_verify.py`. Here:
`axes/`, `report-<id>.json` (sprint scorer), `rabm-<id>.json` (rank-averaged), `rivals-rabm.json`, the three
label-free diagnostics, and `commands.sh` (exact commands, in order).
