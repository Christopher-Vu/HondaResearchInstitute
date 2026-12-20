# j51-j52: distances between frame distributions (exploratory, dev, H21b only)

Laptop worker 20261209-035826-7718, 2026-12-09. **No lead.** j51 has a top-10 score of 0.432, above m23's 0.395, but
its rank-averaged difference from m23 is −0.025 [−0.127, +0.126]. j52 has a top-10 score of 0.269 and a rank-averaged
difference of −0.088 [−0.230, +0.006] (both measured). Neither interval is above zero, so there is no `protocol.md`.
H21b has now been read by 255 tries, so nothing here is a result. H27 was not read.

## Which family, and why

Every earlier row summarises a route by a mean (or one window, or HMM occupancy), then groups those points. On
2026-12-09 I searched `VARIANTS.md` with `grep -i` for wasserstein, optimal transport, transport, distribution
distance, MMD, energy distance, two-sample and kernel. The search found nothing, so this family is new, and the
fallback (dynamic time warping) was not needed. Here a failing route is the cloud of its frames, and two routes are as
far apart as their clouds are. The nearest rows differ as follows:

- **m32** adds one standard deviation per dimension to the mean, not the shape of the cloud.
- **j09** reads frames through HMM states fitted to all routes. This family fits no model.

## Method

The script is `docs/research/experiments/f2d-dev-simlingo/j51_swd.py`. Its tests are in `tests/test_j51_swd.py`
(3 tests, all on toy cases with a known answer):

- `{0, 1}` against `{0, 0, 1, 1}` gives 0.
- `{0, 1}` against `{0, 1, 2}` gives a squared distance of exactly 1/2.
- A cloud and its shifted copy give the projected shift.
- Twelve clouds with one mean and two spreads split into the two spreads.

The steps are these:

- **Frames.** m15's PCA is fitted exactly as m15 fits it. The input is `cache-w50.npz` `driving_queries` L8, the
  50-frame window mean. It is standardised over all routes, PCA 32 is fitted on all routes, and the scores are
  standardised. Every valid frame of the same route in `results/savio/f2d-h21b/pool/frames.npz` (21 to 50 frames)
  then goes through the same steps. Plumbing check (label-free): the projected route scores differ from m15's
  features by at most 0.0001, and Ward on them gives m15-source's axes exactly. Each cloud's mean is the route's m15
  point, within 0.002 (float16 storage).
- **Distance.** The sliced 2-Wasserstein distance uses 200 random unit directions (numpy seed 0). On each direction,
  the squared 2-Wasserstein distance between the two projected frame sets is computed exactly, with each frame
  weighted equally. The quantile functions are step functions, so the integral is a finite sum. The distance is the
  root of the mean over the directions.
- **Groups.** Average linkage runs on the 174 failing routes' distance matrix at k = 2, 3 and 5, continued to 10
  distinct axes (A2). Within a k, the largest group comes first.
- **Pooling.** `pool_axes.py` pools in m23's order: the window source first, then whole-route L8.

## Scores (measured, H21b, 593 routes, 174 failing, 100 pairs)

Scoring is the same as in `results/h21/j48/`:

- `sprint_score.py` scores the top-10 mean best Jaccard on CustomObstacles, Wall and PedestriansOnRoad.
- It also checks the six decoys.
- The bootstrap draws 2,000 pair replicates on `results/h21/j18/manifest-pair-fixed.json`, which strips the `-sNN`
  suffix.
- The rank-averaged score comes from `score_views.py`.

Brackets are 95% intervals, and p is one-sided.

| id | change | top-10 (CustomObstacles / Wall / PedestriansOnRoad) | minus B3-behaviour | minus m23 | minus B3-infraction | rank-averaged, minus B3-behaviour / minus m23 | methods tried |
|---|---|---|---|---|---|---|---|
| j51 | sliced Wasserstein between frame clouds, average linkage | 0.432 (0.210 / 0.529 / 0.556); chance 0.122 | +0.279 [+0.067, +0.503], p 0.002 | +0.037 [−0.003, +0.327], p 0.386 | +0.145 [−0.069, +0.394], p 0.092 | 0.263: +0.148 [+0.040, +0.260] / −0.025 [−0.127, +0.126] | 253 + 1 |
| j52 | j51 with each cloud centred on its own mean | 0.269 (0.210 / 0.529 / 0.068); chance 0.120 | +0.117 [−0.008, +0.277], p 0.034 | −0.125 [−0.315, +0.000], p 0.974 | −0.018 [−0.161, +0.157], p 0.558 | 0.200: +0.085 [+0.008, +0.183] / −0.088 [−0.230, +0.006] | 253 + 2 |

The rivals are measured on the same manifest and bootstrap:

| rival | top-10 | rank-averaged |
|---|---|---|
| m23 | 0.395 | 0.288 |
| B3-behaviour | 0.152 | 0.116 |
| B3-infraction | 0.287 | 0.252 |

Recall at Jaccard 0.5 is 0.67 for j51 and 0.33 for j52. Neither row hits a decoy.

## How each try was chosen

Each row was committed before its score: j51 in `7a07458` and j52 in `f923da8`.

- **j51** is the recipe as briefed. Its label-free output before scoring already showed two things. First, its
  distances rank pairs as the distances between the clouds' means do (Spearman 0.97). Second, average linkage peels a
  few routes off one large group at each cut (source sizes 172, 2, 169, 3, 163, 5, 1, 160, 3, 4).
- **Control after j51's score.** This was not scored and was not a try (`diag/meandist*.json`). Average linkage on the
  distance between the clouds' means gives 9 of j51's 10 pooled axes exactly. The tenth shares 4 of its 5 routes. So
  j51 is in effect m15's points under average linkage, and its top-10 gain does not come from the distributions.
- **j52** removes the mean, so the distance reads only the cloud's shape and spread, which is the part this family
  adds. After centring, the Spearman correlation with the mean distance falls to 0.53, and the first split is 149 / 25.

## Reading

- **What a mean cannot see does not find pedestrians here.** j52's PedestriansOnRoad is 0.068, near failing-only
  chance. CustomObstacles and Wall stay at the whole-route L8 view's 0.210 and 0.529 in both rows.
- **j51's top-10 margin over m23 comes from average linkage, not from transport.** That linkage has an earlier record
  in this log. On the sprint pool, average linkage helped at L8 w6 (m12, 0.301 to 0.370 under A2). On the sprint pool
  at w20, it hurt (m17, 0.061). Average linkage on m15's points was not scored, because that would be one more try
  aimed at j51's top-10 number.
- **The two scoring rules disagree on j51.** It is above m23 on the top-10 point score and below m23 on the
  rank-averaged score. This section's lead rule is the rank-averaged score.
- **Why the batch stopped at 2 of the 5 allowed tries.** The family's own question is whether the cloud beyond its
  mean carries failure type, and j52 answers it for this input. The moves left are these:
  - Ward on the sliced distance. On distances that track the mean distance at 0.97, this moves back toward m23's Ward
    on m15.
  - A weighted mix of mean and shape. Its weight could only be chosen by its score.

## Unverified

- **Other inputs.** Only L8 with m15's whitened PCA 32 was run. The unwhitened scale (the j46 and j49 lever), other
  layers and other numbers of directions were not run.
- **Exact transport.** The sliced distance on 200 directions was not compared with the exact multivariate
  2-Wasserstein distance.
- **Citation (cite audit r29, 2026-12-20).** No work is cited. The distance matches POT's
  `sliced_wasserstein_distance` at p = 2 (unit Gaussian directions; square root of the mean squared one-dimensional
  distance), which cites Bonneel, Rabin, Peyré and Pfister 2015, J. Math. Imaging Vis. 51(1):22-45 (Crossref record
  verified, body not read). The plumbing gap was rechecked: the largest difference between a cloud's mean and its m15
  point is 0.0017 (measured).
- **Average linkage on m15's points.** It was not scored. Its axes are j51's in all but one pooled axis, so its score
  is expected to be close to j51's, but this was not measured.

## Files

- `axes/` holds the axis files. `j51-source.json` and `j52-source.json` record the settings and the label-free
  diagnostics (median distance, Spearman correlation with the mean distance).
- `report-<id>.json` are the sprint reports, and `rankavg-<id>-vs-<rival>.json` are the rank-averaged reports.
- `diag/meandist-source.json` and `diag/meandist.json` hold the label-free control.
- `match.py` and `summary.py` are copies of `results/h21/j45/`'s.
- `commands.sh` lists every command in order. Run it with bash.
