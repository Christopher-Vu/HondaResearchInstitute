# j148-j149: Dirichlet-process mixture of frames (exploratory, dev, H21b only)

Three laptop workers in a chain, 2026-12-13. Worker 20261213-054642-17529 wrote the recipe, ran j148's label-free pass
and scored j148. Worker 20261213-110017-26607 wrote j149's rule and ran j149's label-free pass before the usage limit.
Worker 20261213-160240-25482 checked that saved output, committed j149's row, scored j149 and wrote this report.

**No lead.** Neither scored row's rank-averaged difference from m23 has its 95% interval above zero: j148 −0.112
[−0.243, +0.012] and j149 −0.107 [−0.242, +0.017] (both measured). So there is no `heldout-protocol.md`. The family
stopped after 2 of its 5 tries under its stop rule. By this worker's count H21b has now been read by 311 tries
(`origin/main` holds 310, which already counts j148; j149 is 311). So nothing here is a result. H27 was not read.

A mixture whose number of components is inferred lands in the same band as the other frame-model rows. j148 and j149
score 0.176 and 0.182 rank-averaged (measured), against m23's 0.288. They keep m23's level on CustomObstacles and Wall
and lose PedestriansOnRoad, as j71 to j145 did.

## Which family, and why

`grep -i` for Dirichlet, DPMM, variational, BayesianGaussianMixture and GMM in `VARIANTS.md` and `src/` (2026-12-13)
found no Dirichlet-process or variational mixture. It found only Gaussian mixtures with a fixed number of components
K chosen by the Bayesian information criterion (BIC): m49, j18, j19 and j12. "Dirichlet" otherwise appears only as the
topic prior of latent Dirichlet allocation (j108). So this is a new family, not a change of an old one.

A Dirichlet-process mixture is a Gaussian mixture with a prior over its weights that lets the data decide how many
components are in use. The prior breaks a stick of length 1 into pieces: each component takes a Beta(1, γ) share of
what is left. A larger concentration γ favours more pieces. In practice the stick is cut off at T components (the
truncation), and variational Bayes (an approximate posterior fitted by maximising the evidence lower bound, ELBO)
drives unneeded components to near-zero weight. sklearn's `BayesianGaussianMixture` implements this (Blei and Jordan
2006, variational inference for Dirichlet process mixtures, Bayesian Analysis 1(1):121-143; not in
`upstream-99p/docs/CITATION_AUDIT.md`; record and abstract verified 2026-12-19, and sklearn's own reference list names
it; body not read; `results/h21/cite-audit-neurips-20261219-r25.md`).

It differs from the nearest earlier rows as follows:

| family | what is fitted | how many components | what a failing route is | groups |
|---|---|---|---|---|
| m49, j18, j19 | Gaussian mixture on route window means (one point per route) | fixed K by BIC | its component | each component is an axis |
| j108, j109, j123, j124 | k-means codebook on frames | fixed size (j108's rule, or 16) | its codeword counts (hard assignment) | topics, Ward on Hellinger, or aIB |
| j128, j129 | hidden Markov model on frames, all 593 routes | S by BIC over {4, 6, 8} | mean state occupancy plus transitions | Ward on Hellinger |
| j143-j145 | mixture of probabilistic PCA on frames, all 593 routes | K and q by BIC over a grid | mean responsibility | Ward on Hellinger |
| **j148, j149** | **Dirichlet-process mixture of diagonal Gaussians on frames, all 593 routes** | **inferred by the stick prior, under a truncation T chosen label-free** | **mean responsibility** | **Ward on Hellinger** |

j143-j145 is the closest. Its grouping step is the same as here. The differences are the component shape (a
low-rank subspace plus equal noise there, a diagonal covariance here) and how the number of components is set (BIC on
a fixed grid there, a stick-breaking prior here). j143's recipe landed after j148's section was written, so j148's
section does not name it.

## Method

The script is `src/discovery/j148_dpmm.py`. The tests are in `tests/test_j148_dpmm.py` (6 pass, measured). It uses
numpy, scipy, sklearn and joblib threads and adds no dependency. `commands.sh` lists every command in order.

- **Cache keys (checked on the files).** `results/savio/f2d-h21b/pool/frames.npz` holds `frames` (593, 4, 50, 896,
  float16), `layers` [5, 8, 10, 20], `site` `driving_queries`, `n_frames` (21 to 50), `route_id` and `meta`.
  `results/savio/f2d-h21b/pool/cache-w50.npz` holds `driving_queries` (593, 3, 24, 896). Index 1 of its second axis is
  the 50-frame window mean, and m15 reads layer 8 of it.
- **Frames.** Each valid frame, `frames[:, layers.index(8), 50 − n_frames:]`, goes into m15's space (standardised PCA
  32) by j51's `m15_frame_clouds`, as in j123. That gives 29,279 frames for all 593 routes, 8,329 of them from the 174
  failing routes. The script stops unless three gates pass: the two files agree on routes and outcomes; the frame
  space's route points equal m15's points (measured gap 0.000111); Ward on m15's points reproduces `m15-source.json`.
- **Fit.** One `BayesianGaussianMixture` on all frames of all 593 routes (`weight_concentration_prior_type=
  "dirichlet_process"`, diagonal covariance, `n_init` 4, `max_iter` 2000, sklearn's default tolerance and priors
  otherwise). No failure label enters the fit.
- **T and γ, by a label-free rule fixed before any H21b output.** At each T in 30, 60 and 120, fit γ in 0.1, 1 and 10
  and keep the γ with the highest ELBO. sklearn's bound drops the term T log γ, which depends on γ, so it is added back
  before γ values are compared. Bounds at different T are never compared. Accept the first T at which the kept fit
  leaves at least 5 components at or below 1% weight, so the truncation does not bind. Diagonal covariance stays
  unless the median within-component correlation is above 0.3.
- **Grouping.** Each failing route is its mean posterior responsibility over its valid frames (W = all, 21 to 50, as
  j123). Ward on the square roots of those vectors (the Hellinger embedding) gives one tree, cut on m15's schedule
  (cuts 2, 3, 5, then more until 10 distinct axes). The source is pooled round-robin with whole-route L8, source first.
- **j148.** Every fit at mixture seed 0.
- **j149.** One change: every fit is the one with the highest corrected ELBO over a block of 4 mixture seeds (block b
  is seeds 4b to 4b + 3, each with `n_init` 4). Reason, label-free: j148's chosen fit had the lowest bound of the three
  seeds it reported at T 60 and γ 10, and the axes moved with the seed. The rule was committed (`9033983`) before any
  j149 output.

The tests check six things:

- 600 frames from 3 known Gaussians leave exactly 3 components above 1% under truncation 20.
- The truncation rule moves past a binding T (8 Gaussians, T 8 then 20).
- The ELBO correction equals the stick-prior normaliser term, checked against the explicit expectation.
- The source is deterministic with a fixed seed, and its Hellinger rows have unit length.
- Failing routes of three planted types are grouped back, from the failing rows only.
- Restarts keep the fit with the highest bound in each seed block.

## Label-free checks before each score (measured)

| check | j148 (seed 0) | j149 (best of seeds 0 to 3) |
|---|---|---|
| T rule | T 30 binds (27 above 1%); T 60 taken | T 30 binds (29 above 1%); T 60 taken |
| chosen γ, seed | 10, seed 0 | 10, seed 1 |
| corrected ELBO at T 60, γ 10 | −456,883.5 | −450,452.8 |
| components above 1% | 41 | 39 |
| weight held by components at or below 1% | 0.12 | 0.12 |
| within-component correlation, median (max) | 0.23 (0.45) | 0.23 (0.45) |
| Spearman, Hellinger distance with m15 point distance | 0.63 | 0.60 |
| cut 2 / cut 5 group sizes | 124, 50 / 58, 50, 30, 28, 8 | 137, 37 / 54, 40, 37, 35, 8 |
| smallest group, cuts 2 to 12 | 5 | 8 |
| stability, 80% subsamples, median | 0.73 | 0.67 |
| chosen axes at the other seeds or seed blocks | 0.40 to 1.00, 0.17 to 0.91 | 0.37 to 1.00, 0.31 to 1.00 |
| chosen axes at T 120 (report only) | 0.17 to 0.88 | 0.13 to 1.00 |
| co-membership Spearman with m15's / m23's | 0.17 / 0.36 | 0.19 / 0.42 |
| m15's 7-, 8-, 4-route groups in the source | 0.17, 1.00, 0.10 | 0.17, 1.00, 0.10 |
| m15's 8-route group at the other seeds or blocks | 1.00, 0.17 | 1.00, 1.00 |
| m23's 7-, 8-, 4-route m15 axes in the pool | 0.25, 0.09, 0.07 | 0.25, 1.00, 0.10 |

- **No near-singletons.** No group of 1 or 2 routes appears at any cut from 2 to 12 in either row.
- **The prior does not pin the number of frame states.** At seed 0, the number of components above 1% was 27 at T 30,
  41 at T 60 and 34 at T 120. The bound keeps rising with T. So the count of components depends on the truncation, and
  the T rule, not the prior, decides it.
- **Seed 0 was a poor optimum.** In block 0 at T 60 and γ 10 the four seeds gave −456,883.5, −450,452.8, −452,066.2
  and −456,773.2. Seed blocks 1 and 2 reached −454,002.6 and −455,399.9, so block 0's seed 1 is the best of the 12
  seeds tried. j149's source is the same fit as j148's report-only seed-1 run.
- **The best optimum moved the axes only partly.** j148's source axes are matched in j149's at 0.40 to 1.00. It made
  m15's 8-route group hold at every seed block. That group is source axis 7 in both rows. In j149, whole-route L8
  axes 5 and 6 nearly duplicate source axes (Jaccard 0.82 and 0.88, at or above the pool's 0.8 skip line), so the
  round-robin pool reaches source axis 7. In j148 the pool filled at source axis 6.
- **m15's 7- and 4-route groups never appear.** At every seed, seed block and T tried, they are matched at most at
  0.17 and 0.10.

The resume worker did not trust j149's saved output as is. One refit at T 60, γ 10, seed 1 gave the same bound to the
printed digit and the same 10 source axes. `pool_axes.py` and the four `match.py` lines recomputed identically
(measured).

## Scores (measured, H21b, 593 routes, 174 failing)

Scoring follows `results/h21/j123/commands.sh`. It uses the pair manifest with the `-sNN` suffix stripped and 2,000
pair replicates. Brackets are 95% intervals, and p is one-sided. The floor-ratio margin is freeze-rule candidate B,
from `floor.py`. It is descriptive and did not enter any decision.

| id | top-10 (CustomObstacles / Wall / PedestriansOnRoad) | top-10 minus B3-behaviour | top-10 minus m23 | rank-averaged (per unit), minus B3-behaviour / minus m23 | floor ratio; margin over m23 | methods tried |
|---|---|---|---|---|---|---|
| j148 | 0.273 (0.210 / 0.529 / 0.081) | +0.121 [+0.013, +0.291], p 0.015 | −0.121 [−0.286, +0.030], p 0.886 | 0.176 (0.174 / 0.293 / 0.061): +0.060 [+0.014, +0.143] / −0.112 [−0.243, +0.012] | 1.205; −0.902 [−1.621, +0.015] | 304 + 1 (row) |
| j149 | 0.274 (0.179 / 0.529 / 0.114) | +0.122 [+0.016, +0.298], p 0.009 | −0.121 [−0.284, +0.029], p 0.877 | 0.182 (0.179 / 0.292 / 0.074): +0.066 [+0.015, +0.144] / −0.107 [−0.242, +0.017] | 1.277; −0.830 [−1.550, +0.078] | 310 + 1 |

The rivals were scored on the same manifest and bootstrap. m23 is at 0.288 rank-averaged (0.189 / 0.351 / 0.325;
top-10 0.395). B3-behaviour is at 0.116 and B3-infraction at 0.252. Both rows have a failing-only chance of 0.12 to
0.13, a recall at Jaccard 0.5 of 0.33 and a decoy hit rate of 0.0.

## Reading

- **A Dirichlet-process mixture of frames does not group failing routes better than m23 on H21b.** Both rows are below
  m23 at the point estimate, and both intervals include zero. Both rows are above B3-behaviour on the rank-averaged
  score, with intervals above zero.
- **A better optimum did not change the score.** j149's fit has a bound 6,430.7 higher than j148's, and its pool holds
  m15's 8-route group, which j148's pool lacked. The rank-averaged score moved from 0.176 to 0.182, well inside either
  interval.
- **PedestriansOnRoad stays lost.** Its top-10 is 0.081 and 0.114, against m23's 0.444. Bringing m15's 8-route group
  into the pool did not restore it. The post hoc readings of j91 to j109 tie that unit to m15's small groups, and this
  family never forms the 7- and 4-route ones.
- **The frame-mixture rows sit in one band.** The HMM (j128, j129), the mixture of probabilistic PCA (j143 to j145) and
  this family score 0.176 to 0.222 rank-averaged (measured, from their reports). So neither the component shape, nor
  how the number of components is set, nor transitions between frames move these rows to m23's level.
- **The floor ratio agrees in sign.** Both margins are negative, and both intervals reach just above zero.

## Why the family stopped

The stop rule (copied from j123) stops after two tries at or below m23 whose intervals include or are below zero,
with no label-free sign of a different grouping. Both conditions hold:

- j149 was the label-free sign j148 left, and it scored the same.
- The within-component correlation stays under the 0.3 line, so full covariance is not argued.
- The variation that moves the axes most, T 120, is outside the fixed T rule, and bounds at different T do not compare.
- No seed, seed block or T forms m15's 7- or 4-route groups. Choosing a setting by its effect on those groups would be
  tuning on the post hoc reading that they carry PedestriansOnRoad.

## Not run

- **Full covariance.** The rule fixed before any output reserved it for a median within-component correlation above
  0.3. The measured median is 0.23.
- **T 120 as the source.** The bound rises with T, but bounds at different T are not comparable, and the rule took the
  first T that does not bind.
- **The last W frames instead of all.** j129 tried the last 20 frames for the HMM and scored the same as j128, and no
  label-free output here points to it.

## Limits

- This is dev-only and post-selection. By this worker's count, H21b has been read by 311 tries. SimLingo's outcomes
  were read before scoring.
- The Blei and Jordan 2006 citation is not in the citation ledger. Its record and abstract were verified on
  2026-12-19; the body was not read. The ELBO correction T log γ was rederived from sklearn 1.9.0's code: its bound
  keeps the T sticks' posterior Beta normalisers and drops each Beta(1, γ) prior's log γ (`results/h21/cite-audit-neurips-20261219-r25.md`).
- j149 was chosen after j148's score. Its reason is label-free (the bound), and its rule was committed before its
  output, but its author had read j148's score and the post hoc findings on m15's small groups.
- The number of components in use depends on the truncation, so the prior's "inferred" count is weaker than its name
  suggests here.
- Pair copies across seeds inflate route-level groupings on H21b (`results/h21/seed-repeat-inflation/report.md`).
- The tried count is this worker's own. j148's row says 304 + 1 because it was written before j143 to j145 and j133 to
  j134 landed; `origin/main`'s 310 already includes j148. j153 (`origin/lw/20261213-111045-4693`) held no scored row at
  `f155f1e`. The orchestrator reconciles.

## Files and cost

- `commands.sh` lists the commands in order (bash).
- `axes/` holds the sources, the pools and the rivals.
- `report-*.json` holds the sprint scores, and `rankavg-*.json` the rank-averaged scores.
- `*-labelfree.txt` and `*-score.txt` hold the printed output.
- `match.py`, `summary.py` and `floor.py` are copied from `results/h21/j123/`.

Measured wall-clock on the laptop CPU:

| step | wall-clock |
|---|---|
| j148 tests, label-free run and pool (load average near 15) | 8 min 28 s |
| j148 score | 7.2 s |
| j149 label-free stages | not recorded |
| j149 check refit (one fit) | 41 s |
| j149 score | 6.3 s |
