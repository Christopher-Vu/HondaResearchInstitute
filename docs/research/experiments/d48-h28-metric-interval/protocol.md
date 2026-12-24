# D48: does H28's caption read depend on the metric, the interval method or the tie order? (protocol)

**Post hoc, descriptive.** Written 2026-12-24 by laptop worker 20261224-100348-1336, after H28's locked read, its check, its
second round, code audit r37 and D46 were known, and before any D48 code or number exists. Standing backlog item 4. It is a
rescore of stored groups, not a try: no method is chosen, tuned or ranked, and the `VARIANTS.md` count does not change. **It
cannot change H28's locked `not_shown`** (protocol 7c8b2b77, result 6bbb8252), any locked secondary reading, any stored group or
any bar. No variant here is a better or a corrected read; the locked word is the only one that counts. Dev data only; nothing
reads `gaps/sealed/` or any UniAD file. H28's files are not edited.

## Why

D17 asked how H27's read depends on the window and the top-k, and D34 asked how it depends on the interval method. Nobody has
asked either of H28. Its read rests on one metric (rank-averaged best match over k = 1..10), one interval (the 95% percentile
pair bootstrap, 2,000 draws, seed 0) and one tie order (equal-size caption groups ranked by name, `to_axes.py`). D48 measures how
much the side of zero of caption minus B3-behaviour moves when each of the three is changed.

## Already known (read before this was written)

- `results/h28/read-*.json`: on P5, P3 and P2, every row's rank-averaged and top-10 point score, each row's per-unit medians, and
  caption minus B3-behaviour, B3-infraction, m23 and query-mean with percentile intervals. Caption minus B3-behaviour is
  +0.021 [-0.027, 0.062] (P5, `not_shown`), +0.051 [-0.061, 0.121] (P3, `not_shown`) and +0.056 [0.013, 0.111] (P2,
  `replicates`); the last two are secondary and have no bearing on the result.
- `results/h28/order-free-*.json` and `report.md` (post hoc): the **top-10** caption minus B3-behaviour is +0.106 [0.033, 0.174]
  on P5, +0.053 [-0.102, 0.141] on P3 and +0.118 [0.047, 0.218] on P2; minus m23 on P5 is +0.027 [-0.078, 0.126]. **So the P5
  answer to the metric question is already known in part:** the rank-averaged interval includes 0 and the top-10 interval is
  above 0. The run recomputes both as a check; the report says they were known.
- `results/h28/check.md` (order checks), round 2 (`round2/read-*.json`), D46 (seeds and units, rank-averaged only).
- Code audit r37 (`results/h21/code-audit-20261224-r37.md`, `score.json`, `streams.txt`): with the reverse name order on ties,
  rank-averaged caption minus B3-behaviour is +0.016 [-0.029, 0.059] on P5, +0.047 [-0.065, 0.117] on P3 and +0.045
  [0.005, 0.097] on P2. Over 20 other bootstrap seeds (100 to 119), P5's lower end ran from -0.030 to -0.022 and no pool's word
  changed. 26 of 36 grouping runs have at least one tie in size; no run has more than 10 groups.
- `results/h21/h27-three-seed-bca/` and `results/h21/bca-floor/` (the BCa code and its known overcorrection on m23's floor ratio).
- **Not known:** any top-1 or top-5 score on these pools; any BCa interval or any interval with another resampling unit on an H28
  cell; Monte Carlo spread of the top-k intervals; any tie-order effect on top-1 or top-5; any per-unit table of top-k scores.

## Pools, groups, rows

| Name | Routes | Rival groups | Caption groups (round 1, the locked set) | Units |
|---|---|---|---|---|
| P5 (primary) | `results/savio/f2d-h27/res-s27-31all` | `results/savio/f2d-h27/axes-s27-31all` | `results/h28/axes-s27-31.json` | 7, `read-s27-31.json` |
| P3 | `results/savio/f2d-h27/res3` | `results/h27/axes3` | `results/h28/axes-s27-29.json` | 5, `read-s27-29.json` |
| P2 | `results/savio/f2d-h27/res-s30-31` | `results/savio/f2d-h27/axes-s30-31` | `results/h28/axes-s30-31.json` | 5, `read-s30-31.json` |

Rows: the caption row (median over its 6 grouping runs in every draw, as locked), B3-behaviour, B3-infraction and m23 (stems
`b3_behaviour`, `b3_infraction`, `m23`), the rows H28 scored against captions on every pool. Contrasts: caption minus each of the
three rivals. **Caption minus B3-behaviour is the primary contrast**; the other two are descriptive. Round 2 is not rescored.

**Shared rules, unchanged from H28's `read.py`.** Loading, the drop of failing routes without frames, the units and the scorer are
imported through `results/h21/d46-h28-seeds-units/run.py` (which imports `read.py`), not rewritten. Groups and units stay as on the
full pool in every draw; nothing is refit or readmitted. A unit none of whose failing slice routes is drawn scores 0 for every row
in that draw, as the scorer does.

## Question 1: metric

Four metrics, each scored per unit and averaged over units; for the caption row, the median over runs of the run's mean, in every
draw:

- **rank-averaged** (locked): the mean over k = 1..10 of the best Jaccard among the row's first k distinct groups.
- **top-1, top-5, top-10**: the best Jaccard among the row's first 1, 5 or 10 distinct groups. Computed with the scorer's own
  functions: `first_distinct(..., budget=k)` then `run_unit_scores(...)["top10"]`, which is the best match over the groups kept.
  Top-10 is H28's order-free score.

Per pool and metric: each row's point score, caption minus each rival with its locked-method interval, and **the per-unit
means behind each score**. For a one-run row these are its per-unit scores. For the caption row they are D46's
`median_run_unit_scores` (each unit's score in the median run, or the mean of the two middle runs for 6 runs), whose mean over
units equals the caption score exactly.

## Question 2: interval method

Each at 2,000 draws, 95%, for every pool, metric and contrast:

1. **Percentile, pair bootstrap (locked).** `build_pool(..., 2000, seed=0)`: resample the 100 Fail2Drive pairs (manifest `pair`,
   any `-sNN` stripped, prereg A1), so a drawn pair brings all its seeds' routes; 2.5th and 97.5th percentiles.
2. **BCa**, on the locked draws: `bca` from `results/h21/bca-floor/run.py`, imported unchanged (z0 from the mid-rank share of
   draws below the point; acceleration from a jackknife that removes one pair, with all its seeds, at a time; scipy's
   conventions). The caption jackknife value is the median over runs, as in every draw. z0, acceleration, levels and the flags are
   reported. An end is **unstable** if its level is below 0.005 or above 0.995 (fewer than 10 draws beyond it).
3. **"Pair-clustered" percentile.** The locked bootstrap already treats the pair (all its seeds) as the cluster, so the brief's
   phrase read literally repeats method 1. D48 therefore computes the two neighbouring cluster choices and names both; neither is
   a correction, and neither replaces the locked one.
   - **3a, pair-and-seed clusters.** The cluster is one pair on one seed (its generalisation route and its base twin):
     `build_pool` unchanged, seed 0, on the same routes with the cluster key set to pair and seed. This treats a pair's seeds as
     independent, which prereg A1 rules out for a locked read, so it is expected to be narrower.
   - **3b, two-stage clusters.** Stage 1 is the locked draw (seed 0). Stage 2, within each pair drawn c times, draws its s seed
     copies c times each with replacement: the copies' counts are multinomial(c x s, equal shares), stream
     `numpy.random.default_rng([48, i])` with i = 0, 1, 2 for P5, P3, P2, pairs in sorted order, copies in seed order. A route's
     weight is its copy's count. This adds the spread between a pair's seeds, so it is expected to be wider.
4. **Monte Carlo error of the locked interval.** Method 1 at bootstrap seeds 1, 2, 3, 4 and 5. Per end: the range over seeds 0 to
   5 and the standard deviation over seeds 1 to 5, and whether the rule's word changes with the seed.

All rows of one pool share each method's draws, so every contrast is paired.

## Question 3: tie order

Questions 1 and 2 are repeated with the caption groups in r37's reverse tie order: `flip_ties` from
`results/h21/code-audit-20261224-r37/score_r37.py`, imported unchanged (equal-size groups in reverse name order; sizes still
decide every other place). The rivals are single runs and do not change. Same draws, same jackknife. Top-10 cannot change, since
no run has more than 10 groups; the run checks that it does not.

## Question 4: decision table

For each pool, metric, interval method (1, 2, 3a, 3b) and tie order: which side of zero the caption minus B3-behaviour interval
falls, and the word H28's `decide` (imported from `read.py`) would give that interval with the pool's routes and units, beside the
stored word (P5 `not_shown`, locked; P3 `not_shown` and P2 `replicates`, secondary). "Differs" means the variant's word is not the
stored word. **Caveat printed with the table: the locked word on P5 is the only one that counts; a differing word is arithmetic on a
variant, not a reading.**

## Gate (before any variant is computed)

The run stops, and nothing is reported, unless on all three pools, with seed 0 and the locked tie order:

- the rank-averaged and top-10 point scores of caption, B3-behaviour, B3-infraction and m23 equal `read-*.json` `rows` within 1e-9;
- each row's per-unit medians (rank-averaged) equal `read-*.json` `rows[...]["per_unit"]` within 1e-9;
- caption minus B3-behaviour, B3-infraction and m23 (delta and both ends) equal `read-*.json` `caption_minus` within 1e-9;
- top-10 caption minus B3-behaviour and minus m23 equal `order-free-*.json` within 1e-9;
- `decide` on the reproduced primary interval gives the stored word;
- the per-unit means add up to the row score in every draw, every metric, within 1e-12;
- with the reverse tie order, rank-averaged caption minus B3-behaviour equals r37's `r1_ties_reversed` within 1e-6 (r37 rounds to
  6 decimals), and top-10 is unchanged within 1e-12.

## How each outcome is described (fixed now)

- **Side of zero:** *above 0* (lower end above 0), *below 0* (upper end below 0), *includes 0* (D46's `word`). A ruler, not a test;
  no correction is made across the many intervals.
- **Metric-stable / metric-dependent** (per pool, tie order and method): the four metrics give the same side, or not, naming each.
- **Method-stable / method-dependent** (per pool, metric and tie order): methods 1, 2, 3a and 3b give the same side, or not.
  A BCa side that rests on an unstable end says so (above rests on the lower end, below on the upper, includes on both).
- **Tie-stable / tie-dependent** (per pool, metric and method): both tie orders give the same side, or not.
- **Seed-stable / seed-dependent** (per pool, metric and tie order): seeds 0 to 5 of method 1 give the same word, or not.
- **Beyond Monte Carlo:** a variant's end is said to move beyond Monte Carlo error when it differs from the locked end by more than
  that end's range over seeds 0 to 5 (same pool, metric and tie order). A smaller move is not read as a difference.
- The report proposes one findings line, labelled post hoc and descriptive, whatever the outcome. It is not added to
  `research/findings.md` here: another worker owns that file this round.

All pools, metrics, methods, contrasts and tie orders are reported whatever they show.

## What this cannot show

- No metric, method or tie order here is shown to be calibrated on these pools, and none is preferred. The locked choices were
  fixed before H28's data; picking another one now, after seeing it, would be choosing a read.
- Top-1 and top-5 were not in any plan. Top-1 asks whether a row's first group alone matches a unit, which favours rows whose
  first group is large; it is a description of where the matches sit, not a fairer score.
- BCa overcorrected m23's floor ratio on 50-pair sub-pools (`results/h21/interval-calibration/`, `h27-interval-calibration/`);
  that test did not score a caption contrast, so its calibration here is unknown.
- The pools overlap and share the same 100 pairs, so the three pools are not three results.
- The test pools and the other models are not covered: their caption groups are not on this laptop.

## Cost and files

Laptop CPU only, niced, estimated under 10 minutes (cap 40). Code `results/h21/d48-h28-metric-interval/run.py`, output
`results.json` and `run.log`, report `report.md`; test `tests/test_d48_h28_metric_interval.py` for the new helpers (top-k by
budget, the cluster keys, the two-stage weights, the jackknife weights and the side-of-zero rule).
