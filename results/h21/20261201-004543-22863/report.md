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
| j34 | 2026-12-01 | H21b | `j34_consensus.py` defaults, seed 0. 300 runs. Each run draws one view from {route mean, 6-frame window, 50-frame window} x `driving_queries` L5, L8, L10, L20 (12 views), 80% of all 593 routes without replacement, and half of the 896 units; it standardises and fits PCA 32 on the drawn routes, then clusters the drawn failing routes by Ward or k-means (equal odds, k uniform in 2 to 10). Co-association over the 174 failing routes = runs that put two routes together / runs that drew both. Candidates: every node of the average-linkage tree on 1 - co-association with at least 5 routes. A candidate is kept only if its best-match Jaccard with some cluster of a run is at least 0.5 in more than half the runs that drew 5 or more of its routes; kept candidates are ranked by mean best-match Jaccard over those runs, and one within Jaccard 0.8 of a kept axis is skipped. Standalone, not pooled: the runs already span route and window views. Label-free output before scoring: only 4 candidates pass the recurrence rule (sizes 29, 37, 19, 5; mean recurrence 0.57, 0.56, 0.50, 0.45), so the row emits 4 axes | | | 232 + 1 |
