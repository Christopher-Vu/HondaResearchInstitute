# j143-j145: mixture of probabilistic PCA over frames (exploratory, dev, H21b only)

Four laptop workers in a chain, 2026-12-12 and 2026-12-13: 20261212-193628-22412 wrote the recipe and ran the
label-free grid, 20261213-004121-12013 was stopped before it finished, 20261213-054626-31695 checked the saved output
and scored three tries, and 20261213-110013-5998 checked the order and the numbers and wrote this report.

**No lead.** No scored row's rank-averaged difference from m23 has its 95% interval above zero: j143 −0.093
[−0.227, +0.031], j144 −0.067 [−0.165, +0.024] and j145 −0.101 [−0.219, +0.002] (all measured). So there is no
`heldout-protocol.md`. The family stopped after 3 of its 5 tries under its stop rule. H21b has now been read by 307
tries by this chain's count (305 to 307 here), so nothing here is a result. H27 was not read.

A mixture of probabilistic PCA lands in the same band as the earlier subspace and frame-model rows. The three tries
score 0.195, 0.222 and 0.187 rank-averaged (measured), against m23's 0.288. Like j71 to j129, they keep m23's level
on CustomObstacles and Wall and lose PedestriansOnRoad.

## Which family, and why

`grep -i` for PPCA, probabilistic PCA, factor analysis, MFA and mixture of factor analysers in `VARIANTS.md`,
`docs/`, `src/` and `research/` found no earlier row (2026-12-12). A mixture of probabilistic PCA (Tipping and Bishop
1999, Neural Computation 11:443-482; not in `upstream-99p/docs/CITATION_AUDIT.md`, so unverified) is a density over
frames. It has K Gaussian components. Each component has a mean and a covariance W Wᵀ + σ² I: a q-dimensional linear
subspace (the columns of W) plus the same small noise σ² in every direction. Expectation-maximisation (EM) fits it,
and the update step has a closed form. Each frame then gets a soft responsibility over the K components: the
posterior probability that the component produced it.

It differs from the nearest earlier rows as follows:

| family | what a route is | what is shared across routes | groups |
|---|---|---|---|
| j45-j47, sparse subspace clustering | its window mean, written as a sparse combination of the other failing routes' means | nothing: the failing routes are the dictionary | hard, by spectral cuts of the self-expression graph; no density and no noise term |
| j86-j87, Grassmannian | the span of its own centred frames, one subspace per route | nothing: each route has its own subspace, with no mean | Ward on the distance between subspaces |
| j108, j109, j123, j124, codeword bags | its frequency of frames per k-means codeword | a codebook fitted on frames | each frame gets one codeword by Euclidean distance |
| j128-j129, hidden Markov model | its mean posterior over states, plus transitions | states with diagonal Gaussian emissions | soft posteriors, with time order |
| **j143-j145, mixture of probabilistic PCA** | **its mean responsibility over its valid frames** | **K subspace components, each with a mean and a noise level, fitted on all 593 routes' frames** | **soft responsibilities, no time order** |

So the subspaces here are shared and fitted with no failure label, each has a mean and a noise term, and a route is
the soft share of its frames that each local subspace explains.

## Method

The script is `src/discovery/j143_mppca.py`. The tests are in `tests/test_j143_mppca.py`. It uses numpy and scipy,
with sklearn's `KMeans` for the start, and adds no dependency. The recipe and rules were committed (`51b2465`) before
any H21b output.

- **Frames.** The cache keys are the same as j123's and were checked on the files.
  `results/savio/f2d-h21b/pool/frames.npz` holds `frames` (593, 4, 50, 896, float16), `layers` [5, 8, 10, 20] and
  `n_frames` (21 to 50). Each valid layer-8 frame (29,279 in all) goes into m15's 32-dimensional space through
  j51's `m15_frame_clouds`. The script stops unless three gates pass: the frame and window files agree on routes and
  outcomes, the frame space's route points equal m15's points (measured gap 0.000111), and Ward on m15's points
  reproduces `m15-source.json`.
- **Fit.** k-means (seed 0, `n_init` 4) gives the starting responsibilities. EM runs until the mean log-likelihood
  per frame rises by less than 1e-6, or for 500 steps. The fit sees all 593 routes' frames, so no failure label
  enters it.
- **Grouping.** Each of the 174 failing routes is its mean responsibility over its valid frames. Ward on the square
  roots of those vectors (the Hellinger embedding, as j109) gives one tree. The tree is cut on m15's schedule (cuts
  2, 3, 5, then more until 10 distinct axes). The source is pooled round-robin with whole-route L8, source first.
- **j143.** K and q are the pair of least Bayesian information criterion (BIC) on the frames, over K in {2, 3, 4, 6,
  8, 12, 16, 24, 32} and q in {1, 2, 3, 4, 6, 8}.
- **j144.** One change: BIC counts each route as one observation (the frames' log-likelihood scaled by 593 / 29,279,
  and the penalty log 593). Reason: the frame BIC chose the grid's corner, and at K 32 some components fit single
  routes. Adjacent frames of a route are not independent, so the frame BIC counts each route's evidence about 49
  times over.
- **j145.** One change from j144: K 6, q 10, the least route BIC after the q range was extended to 10 and 12 at K 6,
  8 and 12. A scout chose it, and its rule was committed (`fc05a2b`) before it ran.

## Label-free checks before each score (measured)

| check | j143 (K 32, q 8, frame BIC) | j144 (K 8, q 8, route BIC) | j145 (K 6, q 10, route BIC) |
|---|---|---|---|
| choice on the grid | corner; BIC still falling along both edges | K inside; q on the edge | inside the extended q range at K 6 |
| EM steps to converge | 149 | 96 | 29 |
| share of each component's variance in its subspace | 73% to 100% | 69% to 94% | 74% to 95% |
| median largest frame responsibility | 1.00 | 1.00 | 1.00 |
| failing routes' median largest share | 0.49 | 0.61 | 0.70 |
| Spearman, Hellinger distance with m15 point distance | 0.55 | 0.45 | 0.40 |
| cut 2 / cut 5 group sizes | 147, 27 / 75, 28, 27, 26, 18 | 154, 20 / 63, 38, 33, 20, 20 | 130, 44 / 44, 40, 37, 27, 26 |
| smallest group, cuts 2 to 12 | 6 | 7 | 7 |
| stability, 80% subsamples, median | 0.56 | 0.52 | 0.47 |
| stability, fit seeds 1 and 2, median | 0.66 | 0.50 | 0.69 |
| co-membership Spearman with m15's / m23's | 0.15 / 0.27 | 0.26 / 0.20 | 0.30 / 0.32 |
| m15's 7-, 8-, 4-route groups in the source | 0.12, 0.12, 0.07 | 0.29, 0.40, 0.14 | 0.30, 0.42, 0.15 |
| m15's 20-route group in the source | 0.74 | 0.31 | 0.45 |

- **The soft part is barely used.** Frame responsibilities are nearly hard in all three fits: the median largest is
  1.00, and the 90th-percentile entropy is 0.00 to 0.07 nats. So, frame by frame, the mixture acts much like a
  codebook whose cells are long along a subspace. The softness enters only when a route's frames are averaged.
- **The frame BIC overfits single routes.** At j143's K 32, one component holds 109 frames from 10 routes, 40% of
  them from one route. Another holds 151 frames from 4 routes (`j143-components.txt`).
- **The groupings are less stable than the hidden Markov rows.** Subsample stability is 0.47 to 0.56, against 0.84
  and 0.83 for j128 and j129.
- **No near-singletons.** No group of 1 or 2 routes appears at any cut from 2 to 12 in any row.
- **Each try groups differently.** j144's source matches j143's at 0.31 to 0.79, and j145's matches j144's at 0.40
  to 0.79 (best-match Jaccard).

## Scores (measured, H21b, 593 routes, 174 failing)

Scoring follows `results/h21/j123/commands.sh`. It uses the pair manifest with the `-sNN` suffix stripped (100
pairs) and 2,000 pair replicates. Brackets are 95% intervals, and p is one-sided. The floor-ratio margin is
freeze-rule candidate B, from `floor.py`. It is descriptive and did not enter any decision.

| id | top-10 (CustomObstacles / Wall / PedestriansOnRoad) | top-10 minus B3-behaviour | top-10 minus m23 | rank-averaged (per unit), minus B3-behaviour / minus m23 | floor ratio; margin over m23 | methods tried |
|---|---|---|---|---|---|---|
| j143 | 0.272 (0.210 / 0.529 / 0.077) | +0.120 [+0.014, +0.286], p 0.015 | −0.123 [−0.301, +0.037], p 0.866 | 0.195 (0.181 / 0.341 / 0.064): +0.080 [+0.014, +0.170] / −0.093 [−0.227, +0.031] | 1.195; −0.912 [−1.687, −0.006] | 304 + 1 |
| j144 | 0.305 (0.269 / 0.529 / 0.115) | +0.152 [+0.045, +0.336], p 0.001 | −0.090 [−0.217, +0.062], p 0.741 | 0.222 (0.242 / 0.315 / 0.108): +0.106 [+0.038, +0.218] / −0.067 [−0.165, +0.024] | 1.661; −0.447 [−1.002, +0.206] | 304 + 2 |
| j145 | 0.298 (0.275 / 0.529 / 0.091) | +0.146 [+0.025, +0.329], p 0.006 | −0.096 [−0.237, +0.053], p 0.805 | 0.187 (0.221 / 0.269 / 0.072): +0.072 [+0.018, +0.146] / −0.101 [−0.219, +0.002] | 1.456; −0.651 [−1.363, +0.162] | 304 + 3 |

The rivals were scored on the same manifest and bootstrap. m23 is at 0.288 rank-averaged (0.189 / 0.351 / 0.325;
top-10 0.395). B3-behaviour is at 0.116 and B3-infraction at 0.252. All three rows have a recall at Jaccard 0.5 of
0.33 and a decoy hit rate of 0.0.

## Reading

- **A mixture of probabilistic PCA does not group failing routes better than m23 on H21b.** All three rows are below
  m23 at the point estimate, and all three are above B3-behaviour on the rank-averaged score.
- **It scores like the rows it was meant to differ from.** Sparse subspace clustering scored 0.195 to 0.203, the
  Grassmannian rows 0.182 and 0.187, the codeword bags 0.173 to 0.177, and the hidden Markov rows 0.180 and 0.185
  rank-averaged (all measured, from their reports and rows). This family scores 0.187 to 0.222.
- **PedestriansOnRoad is lost again.** Its per-unit score is 0.064 to 0.108, against m23's 0.325. j144 found more of
  m15's 7- and 8-route groups (0.29 and 0.40) than j143 did (0.12 and 0.12). It also scored highest of the three, but
  still lost PedestriansOnRoad.
- **The floor ratio agrees in sign.** All three margins are negative. j143's interval is wholly below zero.

## Why the family stopped

The stop rule, copied from j123 and committed before any score, is two tries at or below m23 with intervals including
or below zero, and no label-free sign of a different grouping.

- After j144, both tries met the first part. j144's route BIC put q on the grid's edge, so a scout whose rule was
  committed first (`fc05a2b`) fitted q 10 and 12. K 6, q 10 beat j144's route BIC (66,238 against 66,926), and its
  source matched j144's at a median of 0.60, below the 0.7 bar. That was a label-free sign of a different grouping,
  so j145 ran.
- After j145, a second scout (rule committed in `b9b70ca`) fitted the cells j145 left out, K 2, 3 and 4 at q 10. None
  beat j145's route BIC (71,355, 67,213 and 67,091 against 66,238; `j145-k-scout.txt`). So no label-free sign was
  left, and the family stopped at 3 tries.

## Order and numbers checked (this worker)

- **Each row was committed before its score.** In git order: j143 row `d988453`, then score `e542f3b`; j144 row
  `3e792bc`, then score `df77c73`; j145 row `272ebe9`, then score `c863cdc`. Each row commit touches only
  `VARIANTS.md`, label-free output and `commands.sh`. Each score commit adds the score files and fills in the score
  column. `106c56e` later corrected one j143 top-10 interval in `VARIANTS.md` to the value `summary.py` prints.
- **The stated scores match the score files.** `summary.py` and `floor.py` were rerun on the saved reports. Every
  top-10, per-gap, rank-averaged, per-unit, interval, p-value and floor-ratio number in the three `VARIANTS.md` rows
  equals the printed value. The reports' `methods_tried` are 305, 306 and 307.
- **The code change after j143's score.** `0d78c89` added the route BIC and the saved-grid reuse after j143 was scored
  and before j144's row. j143's defaults were unchanged by it.

## Not run

- **K above 32 with the frame BIC.** It keeps counting adjacent frames as independent, which the corner suggests is
  wrong.
- **q above 12, and K 2 to 4 at q 12.** No scout pointed there.
- **Responsibilities over the last frames only (as j129 did for the hidden Markov model).** Nothing in the label-free
  output pointed to it.
- **A mixture of factor analysers** (a different noise level per direction). It would add parameters, and the
  isotropic noise did not hit its floor in any fit.

## Limits

- This is dev-only and post-selection. H21b has been read by 307 tries by this chain's count, and SimLingo's outcomes
  were read before scoring.
- The citation (Tipping and Bishop 1999) is not in the citation ledger. Citation audit round 19
  (`results/h21/cite-audit-neurips-20261213-r19.md`) checked the M-step against the 1998 technical report NCRG/97/003
  (eqs. 14, 15, 22-24) and found it matches; the printed journal version was not checked (updated 2026-12-14).
- j144 and j145 were written after the earlier scores had been read. Their rules were fixed from label-free output,
  and the scouts' rules were committed before the scouts ran.
- The route BIC is a heuristic. It treats a route's frames as fully dependent, the opposite extreme from the frame
  BIC.
- All three fits use seed 0. The fit seed moves the axes (median 0.50 to 0.69).
- The full 54-fit grid and the five subsample refits were run once, by the first worker. Later workers reran the
  chosen fit, two grid cells, both seed refits and the pool, and got the same numbers to the printed digit.
- Pair copies across seeds inflate route-level groupings on H21b (`results/h21/seed-repeat-inflation/report.md`).
- **Tried count.** `origin/main` counts 304. Checked on 2026-12-13: `origin/lw/20261213-054642-17529` holds a scored
  j148 row that also writes 304 + 1, and `origin/lw/20261213-004116-14359` and `origin/lw/20261213-054630-10450` hold
  j133 to j134 work with no scored row. So j143 to j145 are 305 to 307 if this lands before j148, and 306 to 308 if
  j148 lands first. The orchestrator reconciles the count.

## Files and cost

- `commands.sh` lists the commands in order (bash), with the scouts' rules.
- `axes/` holds the sources, the pools and the rivals.
- `report-*.json` holds the sprint scores, and `rankavg-*.json` the rank-averaged scores.
- `*-labelfree.txt`, `*-score.txt`, `j143-components.txt`, `j144-q-scout.txt` and `j145-k-scout.txt` hold the
  printed output.
- `components.py` prints the per-component table. `match.py`, `summary.py` and `floor.py` come from
  `results/h21/j76/`.

All times are measured wall-clock on the laptop CPU:

| step | wall-clock |
|---|---|
| j143 chosen fit (rerun) | 22 s |
| j144 source and checks, grid reused | 100 s |
| j145 source and checks, grid reused | 42 s |
| j143 / j144 / j145 score | 7.6 s / 9.1 s / 6.6 s |
