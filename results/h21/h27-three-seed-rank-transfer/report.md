# D35: does a stored row's rank on H21b predict its rank on the three-seed H27 pool? (report)

**Post hoc, descriptive.** Protocol: `protocol.md` (4631d44b), committed before `run.py` existed and before any
three-seed number below was computed. Code: `run.py` and `tests/test_h27_three_seed_rank_transfer.py` (f9c1c61a).
Outputs: `results.json` (every number), `run.log`, `h27x3-axes/` (efd3504f). Every number below is **measured** by
that run unless marked "recorded". Nothing here changes H27's locked `no_conclusion`; no method was chosen, tuned or
refit beyond the frozen fits the protocol names, and `VARIANTS.md` is unchanged. Dev data only; nothing read
`gaps/sealed/` or any UniAD file.

The rows are rank-transfer's 24: its 20 best H21b rows in `VARIANTS.md` plus B3-behaviour, B3-infraction, query-mean
and img-mean-allseq. H21b is dev seeds 24 to 26 (593 routes). The two-seed H27 pool is fresh seeds 27 and 28 (393
routes); the three-seed pool adds seed 29 (589 routes, 188 failing). Both scores are rank-transfer's: the
**VARIANTS.md score** (top-10 best match on CustomObstacles, PedestriansOnRoad and Wall) and the **floor ratio**
(rank-averaged best match on the pool's own primary units over the random floor). Intervals come from a **pair
bootstrap**: 2,000 draws (seed 0) that resample the 100 Fail2Drive pairs, the same draw in every pool, so H21b and H27
scores move together. Rank-transfer's own intervals resampled the 24 rows instead.

## Answer

| H27 pool | VARIANTS.md score, rho | Floor ratio, rho | Reading |
|---|---|---|---|
| Two seeds (27 + 28), two-seed axes | 0.21 [−0.33, 0.52] | 0.78 [−0.08, 0.75] | not shown to predict |
| **Three seeds (R1)** | **0.40 [0.06, 0.65]** | **0.60 [−0.0004, 0.76]** | **no conclusion** |
| Drop seed 29 (27 + 28), three-seed axes | 0.43 [0.06, 0.64] | 0.58 [0.03, 0.75] | predicts |
| Seed 27 alone | 0.28 [−0.02, 0.60] | −0.36 [−0.53, 0.44] | not shown to predict |
| Seed 28 alone | 0.56 [−0.01, 0.66] | 0.30 [−0.31, 0.61] | not shown to predict |
| Seed 29 alone | 0.26 [0.001, 0.61] | 0.45 [−0.12, 0.74] | no conclusion |

Spearman's rho between the 24 rows' H21b scores and their scores on each H27 pool; point from the full pools, 95%
percentile interval from the pair bootstrap. No draw was undefined in any cell.

- **R1, three seeds: no conclusion.** The two scores disagree again, but the other way round from rank-transfer. The
  VARIANTS.md score now clears 0 (0.40 [0.06, 0.65]); the floor ratio's interval reaches −0.0004, so it just includes
  0 (0.60). By the protocol, no line goes into `research/findings.md`.
- **R2, seed 29: "R1 changes without seed 29".** With seed 29's outcomes removed and the three-seed axes kept, both
  scores clear 0 and the cut reads "predicts". This is not a seed-29-free test: the axes were fit with seed 29, and
  the same outcomes with the two-seed axes read "not shown to predict" (first row). Each seed alone gives a different
  reading (**seeds disagree**): seeds 27 and 28 "not shown to predict", seed 29 "no conclusion".
- **R3, two seeds against three: not shown to differ, on either score.** Paired over the same draws, three-seed minus
  two-seed rho is +0.19 [−0.20, +0.68] on the VARIANTS.md score and −0.18 [−0.38, +0.44] on the floor ratio.
- **The two-seed floor-ratio transfer is not shown under pair resampling.** Rank-transfer recorded 0.78 [0.47, 0.92]
  with rows resampled (recorded, reproduced here). Resampling pairs instead gives [−0.08, 0.75], which includes 0, so
  rank-transfer's one clear score does not survive route-sampling noise. Its point lies above that interval; see
  "Limits".

In plain words: across these 24 rows, an H21b rank is at best weak evidence of an H27 rank. Which score transfers
depends on the seeds and on which resampling makes the interval, and no H27 pool or cut gives the same clear answer
on both scores with all seeds in it.

## Which rows have three-seed axes

Seven rows have stored three-seed axes from the locked three-seed read (`results/h27/axes3/`, Savio job 42759542):
m23, m40, j09, B3-behaviour, B3-infraction, query-mean and img-mean-allseq. The other 17 (all j rows) had none in any
committed file, so `run.py` fit them on `results/savio/f2d-h27/pooled3/` into `h27x3-axes/` by calling
rank-transfer's `fit_row` and route-L8 command unchanged, pointed only at the new pool and output folder. No new
setting was introduced. Fits took 1.0 to 8.9 s, j36 27.1 s (limit 300 s), so **no row was dropped**.

## Gates: all passed (measured)

`run.py` stops before writing anything if one fails.

1. **Rank-transfer reproduced to 1e-9:** both stored two-seed rho values (0.2073170928342564, 0.7771254804280341),
   every row's H21b and two-seed score on both scores, both floors (H21b 0.090144, two-seed 0.098500) and
   rank-transfer's row-bootstrap intervals, recomputed with its own `method_bootstrap`.
2. **Frozen fit code reproduces:** the 17 j rows and route-L8, refit on the two-seed `pooled/` into a temporary
   folder, give the same route lists, axis by axis, as `rank-transfer/h27-axes/` and `results/h27/axes/route-L8.json`.
3. **Three-seed inputs:** route-L8 fit on `pooled3` equals `results/h27/axes3/route-L8.json`. The three-seed pool's
   589 routes, 188 failing routes, five primary units and floor (0.084383) equal `results/h27/read3.json`, and so do
   the seven stored rows' rank-averaged and top-10 scores on those units.
4. **Cuts:** the drop-29 cut holds exactly the two-seed pool's 393 route ids with the same outcomes; seeds 27, 28 and
   29 alone hold 199, 194 and 196 routes; the union of pair keys over all pools is H21b's 100.

Reproduced in a second session: `run.py` rerun into a scratch file matched the committed `results.json` in every
value except fit times. That rerun reuses `h27x3-axes/`, so the 17 j rows and route-L8 were also refit on `pooled3`
into a scratch folder with `fit_pool`; all 18 equal the committed axes.

## Scores

VARIANTS.md score / floor ratio per row. Two seeds uses the two-seed axes (rank-transfer's numbers, reproduced); the
other four columns use the three-seed axes.

| Row | H21b | Two seeds | Three seeds | Drop 29 | Seed 27 | Seed 28 | Seed 29 |
|---|---|---|---|---|---|---|---|
| j51 | 0.432 / 1.76 | 0.269 / 1.25 | 0.296 / 1.56 | 0.299 / 1.18 | 0.282 / 0.94 | 0.340 / 1.06 | 0.288 / 1.23 |
| j53 | 0.432 / 1.76 | 0.269 / 1.21 | 0.296 / 1.54 | 0.299 / 1.16 | 0.282 / 0.94 | 0.340 / 1.03 | 0.288 / 1.23 |
| j68 | 0.432 / 2.51 | 0.435 / 2.00 | 0.441 / 2.69 | 0.437 / 1.90 | 0.468 / 0.94 | 0.417 / 1.38 | 0.463 / 2.93 |
| m23 | 0.395 / 2.11 | 0.238 / 1.27 | 0.505 / 2.78 | 0.517 / 1.93 | 0.480 / 0.95 | 0.558 / 0.92 | 0.485 / 2.87 |
| j66 | 0.358 / 2.09 | 0.324 / 1.44 | 0.298 / 1.86 | 0.320 / 1.33 | 0.354 / 0.85 | 0.297 / 1.05 | 0.269 / 1.21 |
| j46 | 0.347 / 1.24 | 0.233 / 1.18 | 0.297 / 1.59 | 0.301 / 1.21 | 0.296 / 0.97 | 0.340 / 0.94 | 0.288 / 1.23 |
| j42 | 0.330 / 1.94 | 0.440 / 1.52 | 0.460 / 2.22 | 0.474 / 1.63 | 0.378 / 0.96 | 0.574 / 1.09 | 0.441 / 1.78 |
| j38 | 0.327 / 1.54 | 0.224 / 1.52 | 0.457 / 3.07 | 0.455 / 1.99 | 0.411 / 0.99 | 0.500 / 1.13 | 0.469 / 2.51 |
| j44 | 0.316 / 2.02 | 0.437 / 1.50 | 0.444 / 2.04 | 0.462 / 1.65 | 0.369 / 1.05 | 0.558 / 1.04 | 0.423 / 1.72 |
| j50 | 0.316 / 1.66 | 0.280 / 1.23 | 0.245 / 1.39 | 0.240 / 1.06 | 0.272 / 0.99 | 0.243 / 1.03 | 0.253 / 0.98 |
| j18 | 0.315 / 1.62 | 0.244 / 1.21 | 0.306 / 1.45 | 0.314 / 1.33 | 0.346 / 0.99 | 0.291 / 1.25 | 0.306 / 1.31 |
| j19 | 0.315 / 1.44 | 0.244 / 1.16 | 0.306 / 1.66 | 0.314 / 1.17 | 0.346 / 0.97 | 0.291 / 1.07 | 0.306 / 1.09 |
| j48 | 0.311 / 1.64 | 0.274 / 1.20 | 0.237 / 1.33 | 0.238 / 1.02 | 0.279 / 0.97 | 0.244 / 1.07 | 0.240 / 0.91 |
| m40 | 0.310 / 1.86 | 0.299 / 1.38 | 0.283 / 2.00 | 0.302 / 1.29 | 0.304 / 0.90 | 0.299 / 1.13 | 0.321 / 1.43 |
| j32 | 0.310 / 1.45 | 0.233 / 1.10 | 0.265 / 1.30 | 0.260 / 1.05 | 0.283 / 0.94 | 0.244 / 1.04 | 0.275 / 0.96 |
| j62 | 0.309 / 1.70 | 0.251 / 1.15 | 0.266 / 1.32 | 0.254 / 1.18 | 0.275 / 0.98 | 0.243 / 1.08 | 0.287 / 1.17 |
| j58 | 0.308 / 1.26 | 0.251 / 1.15 | 0.299 / 1.29 | 0.307 / 1.12 | 0.346 / 1.13 | 0.289 / 1.19 | 0.319 / 1.26 |
| j31 | 0.306 / 1.42 | 0.233 / 1.08 | 0.270 / 1.24 | 0.259 / 1.08 | 0.290 / 1.11 | 0.266 / 0.95 | 0.298 / 1.25 |
| j09 | 0.298 / 1.48 | 0.415 / 1.62 | 0.344 / 1.73 | 0.375 / 1.65 | 0.333 / 1.08 | 0.419 / 1.33 | 0.329 / 1.39 |
| j36 | 0.295 / 1.43 | 0.277 / 1.19 | 0.291 / 1.41 | 0.287 / 1.13 | 0.312 / 1.17 | 0.267 / 1.11 | 0.304 / 1.38 |
| B3-behaviour | 0.152 / 1.48 | 0.224 / 1.19 | 0.226 / 1.77 | 0.224 / 1.35 | 0.295 / 0.90 | 0.205 / 0.96 | 0.236 / 1.59 |
| B3-infraction | 0.287 / 2.38 | 0.312 / 1.89 | 0.312 / 2.11 | 0.312 / 1.88 | 0.389 / 1.88 | 0.274 / 1.65 | 0.310 / 2.06 |
| query-mean | 0.281 / 2.32 | 0.315 / 1.70 | 0.390 / 2.75 | 0.383 / 1.62 | 0.327 / 0.94 | 0.439 / 1.39 | 0.410 / 2.46 |
| img-mean-allseq | 0.156 / 1.81 | 0.186 / 1.66 | 0.169 / 1.24 | 0.161 / 1.82 | 0.176 / 1.12 | 0.158 / 1.13 | 0.195 / 1.18 |

Primary units differ by pool, as the protocol requires (each recomputed by `units_rule`): H21b 6, two seeds and drop
29 7, three seeds 5. Each single seed admits only two, and a different two: seed 27 ConstructionPermutations and
CustomObstacles, seed 28 BadParking and CustomObstacles, seed 29 CustomObstacles and PedestriansOnRoad. So the
single-seed floor-ratio readings differ in units as well as in seed.

Descriptive points (read from the table; none enters a reading):
- m23 goes from fourth of 24 on H21b's VARIANTS.md score (0.395) to 18th on two seeds (0.238) and first on three
  seeds (0.505). This is the same seed-29 rise that D15 and D27 found, seen as a rank.
- On three seeds, j38 has the highest floor ratio of all 24 rows (3.07; H21b 1.54). Its candidate groups are not the
  m03 groups its description names (citation audit r30), and it is one fresh fit with no interval, so this is not
  evidence for j38.
- The three tied H21b leaders on the VARIANTS.md score (j51, j53, j68, all 0.432) split on three seeds as on two:
  j68 holds (0.441), j51 and j53 fall (0.296).

## Descriptive statistics (enter no reading)

| | VARIANTS.md score | Floor ratio |
|---|---|---|
| Kendall tau-b, three seeds, pair bootstrap | 0.25 [0.04, 0.49] | 0.43 [−0.004, 0.58] |
| Kendall tau-b, two seeds, pair bootstrap | 0.12 [−0.24, 0.39] | 0.60 [−0.06, 0.57] |
| Spearman, three seeds, row bootstrap | 0.40 [−0.02, 0.71] | 0.60 [0.20, 0.84] |
| Spearman, two seeds, row bootstrap (recorded) | 0.21 [−0.25, 0.59] | 0.78 [0.47, 0.92] |
| Drop 29 minus two seeds (same outcomes, axes differ) | +0.22 [−0.20, +0.65] | −0.19 [−0.27, +0.29] |
| Three seeds minus drop 29 (same axes, seed 29 added) | −0.03 [−0.09, +0.12] | +0.01 [−0.27, +0.28] |

- Under the row bootstrap, the three-seed pattern is the same as rank-transfer's two-seed one: floor ratio clear,
  VARIANTS.md score not. Under the pair bootstrap it is the reverse. So which of the two scores "transfers" depends
  on what is resampled; neither resampling clears both.
- The split of R3's difference puts nothing on seed 29's outcomes: adding them on fixed axes moves rho by −0.03 and
  +0.01. The VARIANTS.md score's +0.19 rise sits on the axis change (+0.22), but that interval also includes 0.

## Limits

- **The percentile intervals are not centred on the point.** On two seeds the floor-ratio point (0.78) lies above its
  own interval's upper end (0.75). Of the 11 positive Spearman points, 9 sit in the upper half of their interval,
  and seed 27's negative floor-ratio point (−0.36) sits near the lower end of its own. A likely reason,
  not tested: each draw adds resampling noise to both the H21b and the H27 scores, and noise on both sides pulls a
  rank correlation toward 0, so the draws understate rho. If so, "includes 0" readings here lean conservative.
- The 24 rows are not independent: 17 of the 20 searched rows pool the same whole-route L8 view. The pair bootstrap
  carries route-sampling noise but not rank-transfer's row-selection noise; neither is the whole uncertainty.
- The 20 searched rows were chosen on H21b, which narrows their H21b spread and pulls rho toward 0. Their H21b scores
  are in-sample.
- The 17 j-row three-seed axes are new fits; only the seven stored rows were fit in a pre-registered read. j36's
  kept fits do not converge (citation audit r30); its fit here reproduced exactly on two seeds (gate 2), so it is
  deterministic, but a different round cap would change its groups.
- Seed cuts keep axes fit with every seed, so they ask whether the rank rests on one seed's outcomes given the groups;
  they are not held-out tests. Each single seed has 61 to 65 failing routes and two primary units, so rows tie often.
- Seeds 28 and 29 drove on A5000 GPUs and seed 27 on A40s, so seed and GPU type cannot be told apart. Only SimLingo
  is tested.

## Commands

```bash
git merge --no-edit origin/lw/20261220-004005-13886
PYTHONPATH=src /opt/miniconda3/bin/python -m pytest -q tests/test_h27_three_seed_rank_transfer.py tests/test_rank_transfer.py
PYTHONPATH=src /opt/miniconda3/bin/python results/h21/h27-three-seed-rank-transfer/run.py            # first run, efd3504f
PYTHONPATH=src /opt/miniconda3/bin/python results/h21/h27-three-seed-rank-transfer/run.py --output $TMPDIR/d35-rerun.json
# then: fit_pool(POOL3, <scratch dir>) from run.py, compared with h27x3-axes/ by score_views.read_axes
/opt/miniconda3/bin/python scripts/check_sealed_imports.py
```
