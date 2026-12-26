# D54: does H28's caption lead come from its group sizes? (protocol)

**Post hoc, descriptive.** Written 2026-12-26 PT by laptop worker 20261226-075258-5556, after H28's locked read and D46 to D53
were known, and before any D54 code or number exists. Standing backlog item 4. It is a null for stored groups, not a try: no
method is chosen, tuned or ranked, and the `VARIANTS.md` count does not change. **It cannot change H28's locked `not_shown`**
(protocol 7c8b2b77, result 6bbb8252), any locked secondary reading, any stored group or any bar. Dev data only; nothing reads
`gaps/sealed/` or any UniAD file. H28's and D46 to D53's files are not edited.

**It is not a significance test.** It was designed after H28's caption scores and eight post hoc checks on them had been read,
and it holds the 963 routes fixed instead of resampling pairs, so a tail share below is a description of this one pool, not an
error rate for any claim.

## Why

H28's caption row leads B3-behaviour on the five-seed pool P5 by +0.0208 [-0.0270, 0.0618] (`not_shown`). The caption groups are
ranked by size, and the locked metric rewards large early groups. Nobody has asked how much of the row's score, and of its lead,
the sizes alone would give. D54 keeps every caption run's group sizes, seed by seed, and gives the groups random members. If such
rows score as well as the real one, the lead comes from the sizes; if they score far below behaviour, it does not.

## Already known (read before this was written)

- `results/h28/read-s27-31.json`: on P5, caption 0.16750 and B3-behaviour 0.14670 (rank-averaged); top-10 caption 0.29670 and
  B3-behaviour 0.19064; caption minus B3-behaviour +0.0208 [-0.0270, 0.0618]; the random floor (`floor`) 0.06873, so the caption
  row is 2.44 times random. `order-free-s27-31.json`: the top-10 floor 0.08475.
- `results/h28/check.md`: the same caption groups in a random **order** score 0.182 on P5 (mean over all orders). That null
  keeps the members and moves the order; D54 keeps the order and the sizes and moves the members.
- D52 (`results/h21/d52-h28-seed-count/results.json`): on single seeds the lead runs from -0.0088 to +0.0406 (SD 0.0198); the
  five-seed interval width is 0.0888. D53 (`results/h21/d53-h28-run-count/results.json`): the six runs' own leads span 0.0173
  (SD 0.0059), *small against the interval*.
- The best-of-N null (`results/h21/best-of-n-null/`) relabelled m15's groups at matched sizes on H21b (seeds 24 to 26). The
  chance-floor null 1 (`results/h21/chance-floor/chance.py`, `permutation_null`) shuffles route labels over a whole pool. Neither
  was run on P5 or on the caption row. No D-analysis or null under `results/h21/` scores size-matched random groupings against
  H28's caption row on P5 (searched 2026-12-26).
- **Structure, read from the files with no score computed:** P5 has 963 routes, 315 failing (seed 27: 61, 28: 65, 29: 62,
  30: 63, 31: 64). The six caption runs hold 10, 10, 10, 10, 10 and 9 groups. In every run the groups are disjoint, hold only
  failing routes of P5 and no id outside it, and cover all 315 failing routes except one route left out of run 2. Group sizes
  per run: run 0 55, 46, 41, 39, 36, 26, 25, 23, 14, 10; run 5 80, 52, 42, 39, 33, 31, 21, 10, 7.
- **Not known:** any score of a relabelled caption run or row.

## Pool, runs, rows

**Pool.** P5 exactly as H28's `read.py` loads it, through D52's `load_pool` (`results/h21/d52-h28-seed-count/run.py` lines 49 to
55), which calls D46's `load` (`results/h21/d46-h28-seeds-units/run.py` lines 57 to 62): `results/savio/f2d-h27/res-s27-31all`,
failing routes without frames (`results/h28/mapping.json`) dropped (none are). **Units:** the seven `primary_units` of
`read-s27-31.json`.

**Runs.** The six round-1 grouping runs in `results/h28/axes-s27-31.json` (key `H25_caption_cluster`, `run` 0 to 5, in file
order), the locked set. Round 2 is not used.

**Relabelling rule.** For one null draw, each run is relabelled on its own. In a run, every failing route of P5 carries a label:
the place of its group in the run's stored order, or *none* if no group holds it. For each seed 27 to 31 in turn, the labels of
that seed's failing routes (taken in P5's route order) are put in a uniformly random order and handed back to the same routes.
So every group keeps its place and, on every seed, its number of routes; the *none* count per seed is kept too; every route keeps
its own seed, pair and outcome; passing routes are never in a group, as in the stored runs. Only which routes of a seed sit in
which group changes. A draw's null row is the caption row rebuilt from its six relabelled runs.

**Random generator.** One `numpy.random.default_rng(54)` (PCG64) for the whole run. Order of use: draw 0 to N-1; inside a
draw, run 0 to 5 in file order; inside a run, seed 27 to 31; one `Generator.permutation` call per seed.

**Null draws.** N = 10,000. This suffices because everything reported is a share or a quantile of the null: the Monte Carlo
standard error of a share p is sqrt(p(1-p)/N), at most 0.005, and 0.0016 at p = 0.025, which is small next to the scale's bands
below (0.025 and 0.5); a central 95% quantile range has about 250 draws in each tail. If no draw reaches a value, the report says
"0 of 10,000" and does not turn it into a p-value.

**Rows.**

- **Real caption row:** the six stored runs.
- **Null row:** one per draw, as above.
- **B3-behaviour:** its P5 groups (`results/savio/f2d-h27/axes-s27-31all/b3_behaviour.json`, one run).
- **B1 random:** `PRD.md` section 9.3's chance floor. H28 reports one random row, the best-size floor of
  `results/h21/chance-floor/chance.py` (`method_free_floor`: ten disjoint random groups of one size s, mean over 2,000 draws,
  seed 0, the best s), recomputed here on P5's failing pool for both metrics and checked against H28's stored `floor` values. It
  is generous, since s is chosen after the scores. (PRD's B1 sizes its groups from the primary method's sizes; the null row's
  mean is that shape, sized from the caption row and kept per seed.)

**Metric.** The locked scorer, `score_views.model_row_scores`, at the point (the full pool, every route weight 1, the first row
of `build_pool`'s weights): rank-averaged best match over k = 1..10, the row's score the median over runs of each run's mean over
the seven units (primary); top-10, the best match among the first 10 distinct groups (secondary, no bearing on the answer).

## Outputs

1. **The null's distribution,** per metric: mean, SD, minimum, maximum and the 0.5, 2.5, 5, 25, 50, 75, 95, 97.5 and 99.5%
   quantiles of the 10,000 null rows.
2. **Where each row sits,** per metric: for the real caption row, B3-behaviour and B1 random, the share of null draws at or
   above it and the share strictly above it, and its word (scale below).
3. **The share of null draws that beat B3-behaviour** (strictly above its point), per metric, and its word.
4. **The lead split at the null median,** rank-averaged: the lead (real minus B3-behaviour) = (real minus the null median) +
   (the null median minus B3-behaviour). The first part is what the groups' members add over random members at the same sizes,
   the second what the sizes alone give against behaviour. Point numbers only.
5. **Times random:** the null median divided by B1 random, beside the real row's 2.44.
6. **Per run (secondary):** each stored run's own score against the null of that run alone (the same relabelled runs, scored one
   at a time): its share of draws at or above it, and that null's 2.5, 50 and 97.5% quantiles.
7. **Per unit (secondary):** each unit's real score and the null's mean on it, both through D46's `median_run_unit_scores`, so
   the mean of the seven unit scores equals the row score in every draw.
8. **Plain reading against D52 and D53:** the null's SD beside D52's single-seed SD of the lead (0.0198) and D53's run-to-run SD
   (0.0059), and the null's 95% range beside the locked interval's width (0.0888), read from their committed `results.json`.

## Gate (before anything is reported)

The run stops, and nothing is reported but the failure, unless, with the six runs passed through the relabelling code with
**no shuffle**:

- the caption row's rank-averaged point equals H28's committed 0.16750 (`read-s27-31.json`, `rows.caption.rank_averaged`), and
  its top-10 point equals `rows.caption.top10`, each within 0.0001;
- with `build_pool` on P5 (2,000 pair draws, seed 0, pairs with `-sNN` stripped), caption minus B3-behaviour equals the committed
  +0.0208 [-0.0270, 0.0618] (delta and both ends) within 0.0001;
- B3-behaviour's two points equal `read-s27-31.json` within 0.0001, and B1 random equals `read-s27-31.json`'s `floor` and
  `order-free-s27-31.json`'s `top10.floor` within 0.0001.

## How each outcome is described (fixed now)

- **Place of a row in the null,** from p, the share of null draws at or above it: p = 0, *above every null draw*;
  0 < p < 0.025, *in the null's top tail*; 0.025 <= p <= 0.975, *inside the null*; p > 0.975, *below the null*.
- **Share beating behaviour,** s: s < 0.025, *sizes alone almost never beat behaviour*; 0.025 <= s < 0.5, *sizes alone beat
  behaviour in a minority of draws*; s >= 0.5, *sizes alone beat behaviour in most draws*.
- **The answer** (rank-averaged only), from the real row's p and s:
  - p < 0.025 and s < 0.5: *the lead does not come from the sizes*;
  - p < 0.025 and s >= 0.5: *sizes alone beat behaviour, and the members add more*;
  - p >= 0.025 and s >= 0.5: *the lead comes from the sizes*;
  - p >= 0.025 and s < 0.5: *the caption row is not told apart from its size-matched null, which mostly scores below behaviour*.

All metrics, rows, runs and units are reported whatever they show.

## Predictions (guesses, written before any number)

Random groups of 7 to 80 failing routes should match a unit of a few dozen routes poorly, so the null median is expected near B1
random (0.06 to 0.10, 80%) and far below B3-behaviour. The real row is expected *above every null draw* (90%), s is expected
below 0.025 (90%), and the answer is expected to be *the lead does not come from the sizes* (90%).

## What this cannot show

- It says whether the sizes alone could give the score, not why the captions' members are good; D47 and D49 address that.
- It is one pool of one model, with the groups' order and sizes fixed. It covers neither a second set of descriptions nor the
  test pools.
- The null holds the routes fixed; it does not cover route sampling, which the locked interval does. A row can sit above every
  null draw and still have a lead over behaviour whose interval includes 0, as H28's does.
- Relabelling within seed breaks any link between a pair's copies on different seeds that the real groups keep, so the null may
  be narrower than a null that kept it.

## Cost and files

Laptop CPU only, estimated under 5 minutes (cap 30), run with `nice` and `OMP_NUM_THREADS=2`. Code
`results/h21/d54-h28-size-null/run.py`, output `results.json`, report `report.md`, test `tests/test_d54_h28_size_null.py` (the
gate, and that one relabelling keeps every group's size on every seed).
