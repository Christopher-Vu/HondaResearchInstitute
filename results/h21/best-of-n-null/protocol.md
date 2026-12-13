# Best-of-N null for the H21b method search (protocol)

**Post hoc, descriptive, dev data only (D16, standing backlog item 4).** Written 2026-12-12 by laptop worker
20261212-193636-12063 and committed before any number below exists. Nothing here touches H27, UniAD, `gaps/sealed/`
or `docs/paper/`. No locked reading elsewhere changes.

## Question

H21b (SimLingo, seeds 24-26, 593 scored routes, 174 failing, 100 Fail2Drive pairs) has been read by about 300 tries.
m23 was picked from the early tries; the later j families all score below it. How high would the best of N
label-free groupings score by chance alone on this pool, for N = 1, 5 (one family's cap), 53 (the leave-one-seed-out
candidate set of `results/h21/selection-inflation/`) and 300 (about every try)? Where do m23, m40, j09,
B3-infraction, B3-behaviour and the best row of each j family sit in that null?

## Metric (fixed)

- **Primary: rank-averaged best match** (`docs/prereg-views.md`; `results/h21/rescore-final/score_views.py`
  `run_unit_scores`): per unit, the best Jaccard among a row's first k distinct axes, averaged over k = 1..10, then
  the mean over units.
- **Units and admission exactly as j123's rank-averaged score** (`results/h21/j123/commands.sh`, `score()`): the
  `named` unit set, CustomObstacles, PedestriansOnRoad and Wall, each unit the failing `pilot_slice` routes of that
  type; manifest `results/h21/h21b/manifest.json`, routes `results/h21/h21b/routes.jsonl`, all 593 scored routes in
  the index.
- **Secondary: top-10 best match** (the k = 10 term) on the same units. Reported beside the primary, never read by
  the rule. The task brief quotes m23 at 0.395 and B3-behaviour at 0.152; those are the **top-10** values on these
  units (`results/h21/j123/j123-score.txt`). Their rank-averaged values are 0.2884 and 0.1157 (recorded,
  `results/h21/chance-floor/report.md` section B). The rule below uses the rank-averaged ones.
- **Lead over B3-behaviour.** B3-behaviour is one fixed grouping, so a row's lead is its score minus a constant, and
  ranking by lead is the same as ranking by score. The lead null is the score null minus B3-behaviour's score
  (0.1157 rank-averaged, 0.1523 top-10), and every placement below is the same for score and lead. Inside a pair
  bootstrap draw B3-behaviour moves, but it cancels from "row minus null quantile", so the lead needs no separate run.

## Null A: random relabelling of m15's cut schedule (size-matched)

One draw is one synthetic try built the way the source-first j rows are built (j42 onward pool their source first
with whole-route L8, as m23 does; j40 and j41 pool route-L8 first, so they differ from this null in order):

1. Take `results/h21/h21b/axes/m15-source.json` (Ward on m15's points, cuts 2, 3, 5 then onward until 10 distinct
   axes; sizes 167, 7, 159, 8, 139, 20, 4, 3, 120, 19).
2. Draw one uniformly random bijection of the 174 failing route ids onto themselves and apply it to every m15 axis.
   This keeps m15's group-size profile and its nesting exactly (every cut of the random tree is a cut of a tree of the
   same shape), and keeps no route identity.
3. Pool it with `results/h21/h21b/axes/route-L8.json` exactly as `docs/research/experiments/f2d-dev-simlingo/pool_axes.py`
   does, source first: round-robin, an axis is skipped if its Jaccard with one already kept is at least 0.8, stop at
   10. Then score as above (`first_distinct` restricted to the index, as `score_views` does).

Draw d uses `numpy.random.default_rng([1, d])`.

## Null B: Ward on random projections of m15's space (harder)

Spatially coherent but label-free groups in the same activation space m23 lives in:

1. m15's points: `driving_queries` layer 8, 50-frame window mean from `results/savio/f2d-h21b/pool/cache-w50.npz`,
   standardised over the 593 routes, PCA 32 fitted on all 593 routes (seed 0), scores standardised; exactly
   `cache_methods.py --method m03 --layer 8` (the code is imported, not copied).
2. Per draw: k drawn uniformly from {2, 4, 8, 16, 32}; a 32 × k matrix R with independent standard normal entries;
   the projected points Z R for all 593 routes. No re-standardising after the projection, so R also reweights
   directions (at k = 32 a square Gaussian R is a strong anisotropic stretch, not a rotation).
3. Ward on the failing routes' projected points, cut on m15's schedule by `cache_methods.axes_from` (cuts 2, 3, 5,
   then onward until 10 distinct axes; first 10 kept).
4. Pool source first with whole-route L8 and score, as in null A.

Draw d uses `numpy.random.default_rng([2, d])` for k and R. The group sizes in null B are whatever Ward gives; they
are not matched to m15's.

## Draws and best-of-N

- **20,000 single draws per null** (the task asks for at least 2,000). Each draw's rank-averaged and top-10 scores on
  the full pool are stored.
- **Best-of-N by resampling**: for each N in {1, 5, 53, 300}, 100,000 resamples of N single draws with replacement
  (`numpy.random.default_rng([3, null, N])`), the maximum of each. Reported: the 50th, 90th and 95th percentiles of
  the maxima, and each row's tail share, the share of maxima at or above the row's score (ties count against the
  row, as in `chance-floor`).
- **Closed-form check**: with replacement, P(best-of-N >= x) = 1 - (1 - p)^N, p the share of single draws >= x, and
  the q-quantile of the maximum is the single-draw `inverted_cdf` quantile at q^(1/N). The run records both and the
  report quotes the resampled figures.
- **Monte Carlo interval** for each best-of-N quantile: 1,000 resamples of the 20,000 single draws
  (`numpy.random.default_rng([4, null])`), the closed-form quantile in each, 2.5th to 97.5th percentile. Known now:
  the 95th percentile of best-of-300 sits at the single-draw level 0.95^(1/300) = 0.99983, the top 3 or 4 of 20,000
  draws, so its interval will be wide; the 99th percentile is not reported because 20,000 draws cannot resolve it.

## Pair bootstrap (descriptive)

`score_views.build_pool(models, 2000, seed=0)`: 2,000 draws of the 100 pairs (manifest `pair` with `-sNN` stripped,
prereg A1), all seeds of a drawn pair together, routes weighted by times drawn; the same draws as every scorer's
intervals. Axes and units fixed. In each draw b, all 20,000 null draws of each null and every placed row are rescored
with b's weights, and the closed-form best-of-N quantiles are recomputed (resampling inside 2,000 bootstrap draws is
too slow, and the closed form is exact for resampling with replacement). Reported for m23 at each N: the 95% interval
of m23_b minus the best-of-N median_b and minus the 95th percentile_b, and the share of b with m23_b above each.

## Gates (run.py stops before writing any null output unless all pass)

- G1: the identity bijection in null A gives `results/h21/h21b/axes/m23.json`'s axes exactly, in order.
- G2: Ward on m15's unprojected points gives `m15-source.json`'s axes exactly, in order.
- G3: the vectorised scorer equals `score_views.pooled_row` for m23, m40, j09, B3-behaviour and B3-infraction on all
  2,001 draws to 1e-9, both metrics. The points must also equal the recorded rank-averaged values 0.2884, 0.1992,
  0.1871, 0.1157 and 0.2523 to 5e-5.
- G4: each placed j row's rescored rank-averaged and top-10 points equal its printed `VARIANTS.md` figures to 5e-4.
  A row that misses is placed with its rescored value and flagged in the report.

## Rows placed

m23, m40, j09 (`results/h21/h21b/axes/`), B3-infraction and B3-behaviour, and the best row of each j family that
prints a rank-averaged figure in `docs/research/experiments/f2d-dev-simlingo/VARIANTS.md`: the 26 sections headed
"Exploratory, H21b pool, laptop jNN+" from j40 to j123. Family best = highest printed rank-averaged (ties to the
lower id); its axes are read from `results/h21/jNN/axes/`. The earlier j sections (j16-j39) print top-10 only and are
not placed.

## Locked reading rule (headline: m23, rank-averaged, N = 300)

Let q50 and q95 be the best-of-300 median and 95th percentile under a null, and [lo, hi] their Monte Carlo intervals.

- **"unusual for a best-of-300"**: m23 is above hi(q95) under **both** nulls.
- **"ordinary for a best-of-300"**: m23 is below lo(q50) under **at least one** null.
- **"inconclusive"**: anything else, including a score inside a threshold's Monte Carlo interval.

Null B is harder by design, so this rule lets the harder null bind in both directions. The same rule is applied,
labelled descriptive, to the other rows and to N = 1, 5 and 53. The pair bootstrap does not enter the rule. If the
reading is "unusual" and the interval of m23_b minus q95_b includes 0, or "ordinary" and the interval of m23_b minus
q50_b includes 0, the report adds "not stable under pair resampling".

A sentence goes into `research/findings.md` (Lessons) only if the headline reading is "unusual" or "ordinary".

## Known limits and the direction of their bias

- **Tries are not independent.** Real tries share inputs (m15's space, layer 8, whole-route L8 in almost every
  pooled row) and many change one thing from the try before. For draws with the same single-try distribution, the
  maximum of N positively dependent draws is typically smaller than the maximum of N independent ones. Best-of-N from
  independent draws is therefore an **upper bound** on the chance maximum for correlated tries. That biases the
  reading **towards "ordinary" and against "unusual"**: an "unusual" reading would be conservative, while an
  "ordinary" reading could partly reflect the independence assumption.
- **Real tries are not draws from either null.** They are designed groupings in many spaces; the nulls ask only what
  label-free groupings of this shape reach by chance.
- **The pool built the nulls.** Null A copies m15's size profile and null B uses m15's PCA space, both fitted on this
  pool, where m23 was selected. Null B in particular contains m15-like groupings, which makes it harder for m23.
- **One pool, one model** (SimLingo H21b), in-sample for every row placed. Seed copies of a pair fail together
  (`results/h21/seed-repeat-inflation/report.md`); the pair bootstrap keeps them together.
- **Tail resolution.** Best-of-300 upper quantiles rest on the top few of 20,000 draws.

## Outputs and command

`run.py`, `test_run.py`, `null.json` (quantiles, intervals, placements, gates, seeds), `draws.npz` (each single draw's
two scores on the full pool, and null B's k), `run.log`, `report.md`.

    export OMP_NUM_THREADS=3 MKL_NUM_THREADS=3 OPENBLAS_NUM_THREADS=3 VECLIB_MAXIMUM_THREADS=3
    PYTHONPATH=src /opt/miniconda3/bin/python results/h21/best-of-n-null/run.py
