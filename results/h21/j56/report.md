# j56-j58: each route's own linear frame dynamics (DMD) (exploratory, dev, H21b only)

Laptop worker 20261209-090155-24721, 2026-12-09. **No lead.** No row's rank-averaged difference from m23 has its 95%
interval above zero: j56 −0.090 [−0.233, +0.001], j57 −0.094 [−0.215, −0.004] and j58 −0.101 [−0.227, −0.004] (all
measured). So there is no `protocol.md`. H21b has now been read by 261 tries, so nothing here is a result. H27 was not
read.

## Which family, and why

j52 (centred frame clouds) and j55 (centred DTW) compared the motion part of each route frame by frame, and both were
near chance. Dynamic mode decomposition (DMD) asks a different question. It does not ask where the frames go. It asks
which linear rule moves one frame to the next. On 2026-12-09, `grep -i` for dmd, koopman and dynamic mode in
`VARIANTS.md` found nothing. The nearest earlier rows are j24 and j25. They fitted one autoregression shared by all
routes and read what it failed to predict. Here each route gets its own rule, and the rule is the feature.

## Method

The script is `docs/research/experiments/f2d-dev-simlingo/j56_dmd.py`. It imports j51's projection and does the fit in
numpy, with no new dependency. The tests are in `tests/test_j56_dmd.py`. They use toy cases with known answers:

- A sequence driven by a known 8 x 8 operator plus a constant offset, embedded in 32 dimensions, gives that operator
  back exactly, with a fit error below 1e-8.
- A rotation by 0.4 radians gives eigenvalue moduli of 1 and angles of ±0.4.
- A rotation that shrinks by 0.8 each step gives moduli of 0.8.
- Moving the whole sequence by a constant leaves the operator unchanged.
- The block weighting used by j57 gives each block a total variance of 1.

These are the steps:

- **Sequences.** Each failing route is the sequence of its valid frames in `frames.npz` (L8 `driving_queries`, the last
  50 frames at most, 0.25 s apart). The frames go through m15's PCA 32 exactly as in j51 and j53.
- **Fit.** DMD with an intercept. The frames before each step and the frames after it are each centred on their
  own mean, so the operator A does not change when the whole route is moved. A carries none of the route's location,
  which is m15's whole input. The snapshot matrix is cut to rank r = 8. A is then lifted back into the shared PCA basis
  (A = U Atilde U^T), so all routes' operators can be compared. (Corrected 2026-12-20, cite audit r28: this section
  first called the fit "exact DMD". The lifted A is the projected-DMD operator, the least-squares map compressed onto
  the 8 leading directions U of the frames before each step. Tu et al.'s exact-DMD operator Y X_r^+ has the same
  nonzero eigenvalues, so j58's moduli are exact DMD's, but it keeps the part of the next frames outside U. On these
  174 routes the two operators differ by a median 20% in Frobenius norm (10th to 90th percentile 16% to 29%), and the
  one-step fit error is 0.514 for A against 0.505 for Y X_r^+ (measured). j56 and j57 use the projected operator.)
- **Why r = 8.** This was fixed before any score, from activations only. The shortest failing route has 21 frames, so
  20 steps. A 32 x 32 operator cannot be fit from that. Rank 8 leaves at least 20 / 8 = 2.5 equations per unknown in
  each row. The first 8 singular directions hold a median 95% of each route's motion energy (10th percentile 93%; rank
  4: 84%; rank 16: 99%). The condition number s1 / s8 is at most 31.
- **Feature.** j56 uses A itself (1,024 numbers) with the Frobenius distance. That distance is Euclidean, so Ward
  linkage (m15's and m23's) is exact. j57 puts m15's point beside A. j58 uses only A's 8 eigenvalue moduli, sorted
  largest first.
- **Groups and pooling.** Ward at k = 2, 3 and 5, then continued to 10 distinct axes (A2). The groups are pooled with
  whole-route L8 in m23's order, the window source first, as in j53.

## Label-free diagnostics before the first score (`axes/j56-source.json`, `diag/j56-diag.json`)

- The Spearman correlation between the operator distances and the distances between route means is 0.70. That is
  below 0.9, so the family does not collapse to m15's points.
- 0% of routes are ill-conditioned (s1 / s8 above 100). The median condition number is 5.2 and the largest is 30.9.
- The median one-step relative fit error is 0.51. So the rank-8 linear rule leaves about a quarter of the next frame's
  centred energy unexplained.
- The median eigenvalue moduli, largest first, are 0.95, 0.93, 0.87, 0.82, 0.74, 0.66, 0.52 and 0.23. On 26% of
  routes the largest modulus is above 1, which means one mode grows over the window.

## Scores (measured, H21b, 593 routes, 174 failing, 100 pairs)

Scoring is as in `results/h21/j53/commands.sh`. `sprint_score.py` gives the top-10 mean best Jaccard on
CustomObstacles, Wall and PedestriansOnRoad, and it also checks the six decoys. The bootstrap draws 2,000 pair
replicates on `results/h21/j18/manifest-pair-fixed.json`, which strips the `-sNN` suffix. `score_views.py` gives the
rank-averaged score. Brackets are 95% intervals, and p is one-sided.

| id | change | top-10 (CustomObstacles / Wall / PedestriansOnRoad) | minus B3-behaviour | minus m23 | minus B3-infraction | rank-averaged, minus B3-behaviour / minus m23 | methods tried |
|---|---|---|---|---|---|---|---|
| j56 | DMD operator A, Ward | 0.269 (0.210 / 0.529 / 0.068); chance 0.120 | +0.117 [−0.016, +0.279], p 0.048 | −0.125 [−0.314, +0.004], p 0.931 | −0.018 [−0.171, +0.161], p 0.545 | 0.198: +0.082 [−0.001, +0.181] / −0.090 [−0.233, +0.001] | 258 + 1 |
| j57 | j56 with m15's point beside A, equal block weight | 0.278 (0.210 / 0.529 / 0.093); chance 0.126 | +0.125 [−0.006, +0.288], p 0.038 | −0.117 [−0.288, +0.000], p 0.979 | −0.009 [−0.164, +0.168], p 0.500 | 0.194: +0.078 [+0.005, +0.165] / −0.094 [−0.215, −0.004] | 258 + 2 |
| j58 | j56 with A's sorted eigenvalue moduli in place of A | 0.308 (0.210 / 0.529 / 0.185); chance 0.124 | +0.156 [+0.023, +0.318], p 0.011 | −0.086 [−0.243, +0.031], p 0.901 | +0.021 [−0.129, +0.203], p 0.394 | 0.188: +0.072 [+0.015, +0.151] / −0.101 [−0.227, −0.004] | 258 + 3 |

The rivals are measured on the same manifest and bootstrap: m23 0.395 top-10 and 0.288 rank-averaged, B3-behaviour
0.152 and 0.116, B3-infraction 0.287 and 0.252.

Recall at Jaccard 0.5 is 0.33 for all three rows. The decoy hit rate is 0.1 for j56 and 0 for j57 and j58.

## How each try was chosen

Each row was committed before its score: j56 in `acd29ad`, j57 in `c25788d` and j58 in `f56fb76`. j57's stated reason
for its collapse diagnostic was wrong when first written. It was corrected in `fcd656e`, before j57's score.

- **j56** is the recipe as briefed.
- **j57** is the briefed fallback, because j56 was near chance on PedestriansOnRoad (0.068 against failing-only chance
  0.120). It places m15's point beside A. Each block is centred and scaled to a total variance of 1, so the weight is
  fixed by a rule and was not chosen by a score. Before its score, its joined distance ranked pairs 0.95 as the mean
  distance does, which is above the 0.9 collapse line. Neither block swamps the other: the point block carries 48% of
  the variance of the joined squared distances. The two blocks agree: their squared pair distances correlate 0.52. The
  row recorded this before the score, and said that a score near m23's would then be m15's doing.
- **Label-free check after j57's score** (`diag/j56-diag.json`). This was not scored and was not a try. A is blind to
  location, yet it ranks pairs 0.70 as the mean distance does. The cause is A's directions, not its rule. The
  projector onto each route's 8 motion directions alone ranks pairs 0.51 as the mean distance does. The sorted moduli
  carry no basis, and they rank pairs 0.27 as the mean distance does and 0.25 as A does.
- **j58** therefore asks the family's own question alone: which rule, meaning how fast each mode grows or decays,
  with no directions.

## Reading

- **A route's own linear frame-to-frame rule does not carry failure type on this input.** The full operator is at
  chance on PedestriansOnRoad (0.068). Added to m15's point, it pulls m23's window groups away from the pedestrian
  axis (0.093 against m23's 0.444), and the rank-averaged score falls below m23.
- **The spectrum alone does better than the earlier motion-only rows, but it is far below m23.** j58 reaches 0.185 on
  PedestriansOnRoad. j52 had 0.068, j55 0.104, j16 0.078 and j25 0.077. m23 has 0.444. This is one try on a pool read
  by 261 tries, so it is not evidence that the spectrum carries failure type.
- **Much of the motion is not linear at rank 8.** The median one-step error of 0.51 means that a single linear rule
  per route explains about three quarters of the next frame's centred energy. So a route's "rule" is a coarse summary.
- **Why the batch stopped at 3 of the 5 allowed tries.** The family's two label-free questions are tested: what the
  feature carries (the operator with its directions, j56, or the spectrum alone, j58) and whether location is added
  (j57). The moves left are another rank, eigenvalue angles beside the moduli, and the moduli beside m15's point. Each
  would choose a knob or a feature by its score.

## Unverified

- **Other settings.** Only L8 with m15's whitened PCA 32 and rank 8 was run. Other layers, an unwhitened input (the
  j46 and j49 lever), other ranks, and a fit with smoothing or a penalty were not run.
- **DMD on short, noisy windows.** The operator is fit from 20 to 49 steps per route. The fit error says the
  rule is coarse, but how stable each route's operator is under resampling of its frames was not checked.
- **Eigenvalues above 1.** On 26% of routes one mode grows over the window. Whether that is real growth near the end
  of the route or a fitting artefact was not checked.
- **Citation.** Tu et al. 2014 (J. Comput. Dyn. 1(2):391-421, doi 10.3934/jcd.2014.1.391): record verified at
  Crossref and OpenAlex on 2026-12-20 (cite audit r28, `results/h21/cite-audit-neurips-20261220-r28.md`). The
  exact-versus-projected distinction above was checked against PyDMD's code (exact modes Y V S^-1 W, projected modes
  U W, the same eigenvalues), not against the paper's body, which was not read.

## Files

- `axes/` holds the axis files. `j56-source.json`, `j57-source.json` and `j58-source.json` record the settings and
  the label-free diagnostics.
- `report-<id>.json` are the sprint reports, and `rankavg-<id>-vs-<rival>.json` are the rank-averaged reports.
- `diag.py` and `diag/j56-diag.json` hold the label-free checks quoted in the rows.
- `match.py` and `summary.py` are copies of `results/h21/j53/`'s.
- `commands.sh` lists every command in order. Run it with bash, not zsh, because it relies on word splitting.
