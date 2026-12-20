# j48-j50: archetypal analysis (exploratory, dev, H21b only)

Laptop worker 20261209-001551-29742, 2026-12-09. **No lead.** The three tries score 0.311, 0.282 and 0.316 (measured),
all below m23's 0.395, and no interval of the difference from m23 is above zero. H21b has now been read by 253 tries,
so nothing here is a result. H27 was not read, and there is no `protocol.md`.

## Which family, and why

No row in `VARIANTS.md` describes the failing set by its extreme points. On 2026-12-09, `grep -i` for archetyp,
convex, extrem and corner found nothing. Every grouping so far puts its groups at one of three places:

- **Centres.** Ward, k-means, Gaussian mixtures and HDBSCAN.
- **Shared parts.** NMF (j40, j41), dictionaries (j22) and B7.
- **Shared subspaces.** Sparse subspace clustering (j45 to j47).

Archetypal analysis (Cutler and Breiman 1994, Technometrics 36(4):338-347; record verified at Crossref and OpenAlex on
2026-12-20, cite audit r29) writes each failing route as a convex mix of k archetypes. A convex mix has non-negative weights that sum to
one. Each archetype is itself a convex mix of failing routes, so the archetypes sit on the corners of the failing set.
The nearest rows differ as follows:

- **j40-j41 NMF** also groups routes by their largest weight. But its atoms are fitted to all routes, they are only
  non-negative (not mixes of routes), and the signed scores must be split in two.
- **j45-j47 SSC** also builds from the failing routes themselves. But it uses sparse signed weights and groups routes
  by who rebuilds whom, not by a shared corner.

## Method

The script is `docs/research/experiments/f2d-dev-simlingo/j48_archetypes.py`. Its tests are in
`tests/test_j48_archetypes.py` (4 tests). On a toy triangle, the fit finds the three corners within 0.05, and it
groups points by their nearest corner. No archetype package was installed, so the fit is written out (about 40 lines).

- **Input:** m15's input exactly. That is `results/savio/f2d-h21b/pool/cache-w50.npz`, `driving_queries` L8, the
  50-frame window mean, standardised, then PCA 32 on all routes. j48 and j50 standardise the scores, as m15 does; j49
  leaves them unwhitened. Only the 174 failing routes enter the fit.
- **Fit:** the fit alternates two convex least-squares steps. Each step is non-negative least squares with a heavily
  weighted sum-to-one row. First all mixing weights are refitted. Then each archetype in turn moves to its
  least-squares point, projected onto the failing set's hull. With the weights fixed, the error is isotropic in one
  archetype, so this step never raises it. (Corrected 2026-12-20, cite audit r29: this said "Cutler and Breiman's
  step". The R archetypes package, which cites Cutler and Breiman, refits all archetypes at once and then projects
  them, which is the first draft's step described below; their own text was not read.) The start is a deterministic
  variant of FurthestSum (Mørup and Hansen 2012, Neurocomputing 80:54-63; record verified 2026-12-20): their released
  code starts from a random route and then drops it, while here the first route is the one furthest from the mean.
  So the fit has no random seed.
- **Audit note (2026-12-20, cite audit r29): the fit stops after one sweep.** In `archetypes`, the error of the
  previous sweep starts at infinity, and the convergence test (previous − rss ≤ tol × previous) is then true at once.
  So every j48-j50 fit is one sweep from the start, and every fit number in this report is a one-sweep number. Run to
  convergence with the same steps (measured, label-free), the whitened fits leave 0.930, 0.868 and 0.736 of the
  variance at k 2, 3 and 5, and the dominant-archetype partitions agree with the scored ones at adjusted Rand 0.56,
  0.38 and 0.25. The scores and the tagged rows stand as run.
- **Groups:** a route joins its dominant archetype, the one with the largest weight. In j50 it joins only if that
  weight is at least 0.5, and mixed routes join no axis. For this, `cache_methods.axes_from_partitions` now skips a
  negative label. No earlier caller produced one, and j45's tests still pass.
- **Schedule:** k = 2, 3 and 5, continued to 10 distinct axes (A2), largest group first within a k.
- **Pooling:** `pool_axes.py` in m23's order, the archetype source first and then whole-route L8. So each try is m23
  with its window grouping replaced.

A first draft refitted all archetypes at once and then projected them. That step can raise the error: it left 118%
of the variance at k 2, worse than the mean alone. It was replaced before any row was written or scored.

## Scores (measured, H21b, 593 routes, 174 failing, 100 pairs)

Scoring is the same as in `results/h21/j45/`:

- `sprint_score.py`, top-10 mean best Jaccard on CustomObstacles, Wall and PedestriansOnRoad.
- The six decoys.
- 2,000 pair-bootstrap replicates on `results/h21/j18/manifest-pair-fixed.json`, where each pair has its `-sNN`
  suffix stripped.
- The rank-averaged score from `results/h21/rescore-final/score_views.py`.

Brackets are 95% intervals, and p is one-sided.

| id | change | top-10 (CustomObstacles / Wall / PedestriansOnRoad) | minus B3-behaviour | minus m23 | minus B3-infraction | rank-averaged, minus B3-behaviour / minus m23 | methods tried |
|---|---|---|---|---|---|---|---|
| j48 | archetypes on m15's whitened input | 0.311 (0.210 / 0.529 / 0.192); chance 0.122 | +0.158 [+0.020, +0.324], p 0.009 | −0.084 [−0.239, +0.026], p 0.882 | +0.024 [−0.121, +0.203], p 0.359 | 0.242: +0.126 [+0.029, +0.234] / −0.047 [−0.165, +0.027] | 250 + 1 |
| j49 | unwhitened input | 0.282 (0.210 / 0.529 / 0.108); chance 0.124 | +0.130 [+0.004, +0.289], p 0.023 | −0.112 [−0.294, +0.008], p 0.946 | −0.004 [−0.147, +0.165], p 0.499 | 0.182: +0.066 [+0.011, +0.137] / −0.106 [−0.239, −0.007] | 250 + 2 |
| j50 | j48, near-corner routes only (largest weight at least 0.5) | 0.316 (0.225 / 0.529 / 0.192); chance 0.120 | +0.163 [+0.028, +0.346], p 0.006 | −0.079 [−0.202, +0.053], p 0.807 | +0.029 [−0.117, +0.230], p 0.304 | 0.227: +0.111 [+0.026, +0.217] / −0.061 [−0.172, +0.015] | 250 + 3 |

These are the rivals on the same manifest and bootstrap (measured). They equal the recorded H21b values.

| rival | top-10 | rank-averaged |
|---|---|---|
| m23 | 0.395 (0.210 / 0.529 / 0.444) | 0.288 |
| B3-behaviour | 0.152 | 0.116 |
| B3-infraction | 0.287 | 0.252 |

Recall at Jaccard 0.5 is 0.33 for all three tries, and decoy hits are 0.

## How each try was chosen

The j48 and j49 rows were committed before their scores (`a3a835f`, `233e905`). The j50 row was written before its
score but committed 11 seconds after it (`7172487`), because a `git add` of an ignored path failed. Its text is
unchanged (`docs/WHAT_BROKE.md`, 2026-12-09).

The label-free check behind j49 and j50 is `diag/corner-diag.json` (measured; activations and pass/fail only):

| input | share of variance left at k 2 / 3 / 5 | median largest weight at k 2 / 3 / 5 | routes with largest weight at least 0.5, k 5 |
|---|---|---|---|
| whitened (j48, j50) | 0.958 / 0.922 / 0.832 | 0.71 / 0.59 / 0.39 | 25% |
| unwhitened (j49) | 0.702 / 0.601 / 0.350 | 0.77 / 0.65 / 0.76 | 81% |

These are one-sweep fits (audit note above). Converged (measured 2026-12-20), the whitened fits leave 0.930 / 0.868 /
0.736 with median largest weight 0.94 / 0.89 / 0.90 and 98% of routes at 0.5 or more at k 5; the unwhitened fits leave
0.654 / 0.461 / 0.338 with median largest weight 0.92 / 0.86 / 0.82. So the reasons below rest on one-sweep numbers:
j49's direction holds (unwhitened still fits better), but j50's premise does not, since converged whitened routes
mostly sit near one corner.

- **j49.** Nine of the 32 components hold 85% of the window variance, but whitening gives all 32 the same variance.
  So the whitened failing set is a round cloud with weak corners, and archetypes leave 83% of its variance at k 5.
  Unwhitened, they leave 35%, and the typical route sits near one corner. This is the same scaling problem j46 found
  for subspace clustering.
- **j50.** It goes back to j48, because j49's better-fitting archetypes scored lower. In j48 at k 5 the typical route's
  largest weight is 0.39, so its groups are mostly mixed routes, and they do not test the family's idea that failure
  types sit at the corners. 0.5 is the smallest weight that is a majority of a route's mix. No other threshold was
  looked at.

## Reading

- **Wall never moves.** It is 0.529 in every row, the whole-route L8 view's value.
- **A better fit gave worse axes.** j49 fits the archetype model best and scores lowest (PedestriansOnRoad 0.108).
- **Near-corner groups changed one gap.** j50's groups match m15's small window groups more closely than j48's do
  (best match 0.50 to 1.00 for m15's 3- to 8-route groups, against 0.31 to 0.60). Only CustomObstacles moved, from
  0.210 to 0.225. PedestriansOnRoad stayed at 0.192, against m23's 0.444. Five of j50's ten source axes are not in
  the pooled ten: the 124-route axis was skipped by `pool_axes.py`, and the 10-, 5-, 4- and 3-route axes (the last
  matches m15's 3-route axis at 1.00) fall past the budget.
- **Why the batch stopped at 3 of the 5 allowed tries.** The family's two label-free levers, input scale and the
  corner rule, are tested. The moves left (another weight threshold, other k, pooling order) would tune one knob by
  its score.

## Unverified

- **Other starts.** FurthestSum is one deterministic start. Archetypal analysis has local optima. Measured 2026-12-20
  (cite audit r29, converged fits, whitened): from the released code's FurthestSum with 10 random first routes, k 5
  reaches j48's start's fit every time, k 3 agrees at adjusted Rand 0.35 to 1.00, and at k 2 three of the ten reach a
  different optimum (0.936 left against 0.930, adjusted Rand −0.08). The scored one-sweep fits were not rerun.
- **Pooling.** Whether j50's dropped small axes would score if pooled first was not run; that would tune the pooling
  order by the score.
- **Other layers.** Only L8 was tried.
- **Citations.** Both records were verified on 2026-12-20 (cite audit r29): Crossref 10.1080/00401706.1994.10485840
  (Technometrics 36(4):338-347) and 10.1016/j.neucom.2011.06.033 (Neurocomputing 80:54-63). Neither body was read.
  Cutler and Breiman's abstract says the fit uses "an alternating minimizing algorithm"; whether they move one
  archetype or all at once was not read.

## Files

- `axes/` holds the axis files. `j4N-source.json` and `j50-source.json` are the archetype sources, and each records
  its fit (`fits`: share of variance left, median largest weight, median routes per archetype).
- `report-<id>.json` are the sprint reports. `rankavg-<id>-vs-<rival>.json` are the rank-averaged reports.
- `match.py` and `summary.py` are copies of `results/h21/j45/`'s.
- `diag/corner_diag.py` and `diag/corner-diag.json` hold the fit check behind j49 and j50.
- `commands.sh` lists every command, in order, and reproduces every report byte for byte (checked 2026-12-09). Run it
  with bash; under zsh the unquoted option strings do not split.
