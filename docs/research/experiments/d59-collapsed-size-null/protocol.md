# D59: does each row still score above random groups of its own shape when a pair's seed copies count once? (protocol)

**Post hoc, descriptive.** Written 2026-12-27 PT by laptop worker 20261227-041457-28364, before any D59 code or number exists.
Standing backlog item 4. It was designed after D56 (H21b) and D57 (H27) and their code audits (r50, r51) had been read, and after
D26's pair-collapsed scores of the same stored groups. It is a null for stored groups, not a try: no method is chosen, tuned or
ranked, nothing is refit, and the method count (325) and `VARIANTS.md` do not change. **It cannot change any locked word** (H27's
`no_conclusion` stays), any tagged row, any locked reading, any stored group or any bar. **H21b is the dev pool that chose m23**, so
a margin there is expected from selection and is not evidence. **No H28 file is read**: this study adds no look at H28's pool.
Nothing reads `gaps/sealed/` or any UniAD file. No file of D26, D51, D54 to D58, H21b or H27 is edited.

**It is not a significance test.** Each pool's routes are held fixed instead of resampling pairs, every row's scores and its own
route-level null had been read, and a tail share below describes one pool, not an error rate for any claim. No look ledger is kept
for H21b or H27, and none is started here.

## Question

D56 (H21b) and D57 (H27 two-seed) found every row above a null that keeps the row's groups, their places, each group's route count
on every seed and every overlap, and gives the groups random failing members from the same seed. But the seed copies of one
Fail2Drive pair fail together (`results/h21/seed-repeat-inflation/report.md`; D33 on three-seed H27; D51 on H28), so a unit's
failing routes are partly copies of one another. The real groups keep copies together; the within-seed shuffle splits them. So the
route-level null may be too narrow, and a row's margin may partly be credit for grouping one pair's copies.

D59 asks, with each pair's seed copies counted once (D26's any-copy rule, as D51 used it):

- **Q1.** Does each row still score above a null of its own shape?
- **Q2.** Do m23's and B3-behaviour's margins keep the order D56 and D57 found: m23's the larger on H21b; *about the same margin*
  on H27 two-seed rank-averaged; B3-behaviour's the larger on H27 two-seed top-10?

## Already known (read before this was written)

- **D56** (`results/h21/d56-h21b-size-null/`, protocol e9a2ef46, generator 56): on H21b (593 routes, 174 failing; seeds 24, 25,
  26) all five rows above every one of 10,000 draws on the primary units, rank-averaged; null medians 0.0903 to 0.0963; m23
  0.1900 against median 0.0939, B3-behaviour 0.1330 against 0.0903; d = +0.0533, *m23's margin is the larger*. On the named
  units B3-behaviour is *inside the null* rank-averaged (1,664 of 10,000) and *in the null's top tail* on top-10 (214). Every one
  of D56's four margin cells reads *m23's margin is the larger*. Code audit r50 recounted all of it and found every word stable on a
  fresh stream except one secondary place word (j09, primary top-10).
- **D57** (`results/h21/d57-h27-size-null/`, protocol 390d39b3, generator 57): on H27 two-seed (393 routes, 126 failing; seeds 27,
  28) all seven rows score above their own group sizes, rank-averaged; m23 (2 of 10,000), m40 (27) and B3-behaviour (76) only in
  the null's top tail. d = +0.0060, *about the same margin*; top-10 d = -0.0362, *B3-behaviour's margin is the larger*. On three
  seeds (589 routes, 188 failing; secondary) d = +0.0810 rank-averaged and +0.1017 top-10, *m23's margin is the larger*;
  img-mean-allseq *inside the null* (416). Code audit r51 recounted all of it; no answer or margin word changed on fresh streams.
- **D26** (`results/h21/pair-collapsed-rescore/`, protocol ba06cd4): the collapse code and the real rows' collapsed points, at
  draw 0 of `build_pool` (every route weight 1). Any-copy rule, rank-averaged: H21b primary m23 0.1779, m40 0.1590, j09 0.1128,
  B3-behaviour 0.1299, B3-infraction 0.1905 (route level 0.1900, 0.1680, 0.1332, 0.1330, 0.2142); H21b named m23 0.2829,
  B3-behaviour 0.0986; three-seed H27 primary m23 0.2122, B3-behaviour 0.1579, B3-infraction 0.1703. H21b's primary units shrink
  from 8 to 28 failing slice routes to 3 to 10 items; 200 items in all. No collapsed score of the two-seed H27 pool, and no
  collapsed score of query-mean or img-mean-allseq on any pool, is committed.
- **Seed-repeat inflation** (protocol edc3999, distinct-pair key, not D26's): merging copies raised H21b's best-size random floor
  from 0.090 to 0.134; every row groups a pair's copies more than random groups of its sizes do (m23 0.36 pairs per route
  against 0.52).
- **D51** used D26's `items_of`, `collapse`, `item_weights`, `collapsed_axes` and `score_rule` unchanged, any-copy rule primary.
- **Not known:** any score of a relabelled row under any collapse rule.

## Pools, units, rows (exactly as D56 and D57 used them)

| Pool | Role | Loaded by | Units | Rows (one stored run each) |
|---|---|---|---|---|
| H21b | dev pool, not evidence | D56's `load` (`results/h21/h21b/`, seed from the `base_id` suffix, else 24) | primary (six prereg units) and named (CustomObstacles, PedestriansOnRoad, Wall) | m23, m40, j09, B3-behaviour, B3-infraction (`results/h21/h21b/axes/`) |
| H27 two-seed | the main H27 reading | D57's `load("two_seed")` (`results/h27/manifest.json`, `routes.jsonl`; byte-identical to `results/savio/f2d-h27/res/`) | the seven primary units of `read.json` | m23, m40, j09, B3-behaviour, B3-infraction, query-mean, img-mean-allseq (`results/h27/axes/`) |
| H27 three-seed | descriptive only; no answer is read from it | D57's `load("three_seed")` (`results/savio/f2d-h27/res3/`) | the five primary units of `read3.json` | the same seven (`results/h27/axes3/`) |

Pairs are `score_views.pair_key` (the `-sNN` suffix stripped, prereg A1; H21b's manifest `pair` field carries the seed).

## Collapse (D26's any-copy rule, imported unchanged)

From `results/h21/pair-collapsed-rescore/run.py`. An **item** is (pair key, role), role `pilot_slice` or `pilot_neighbourhood`, so
the seed copies of one route merge and a pair's slice and twin routes stay apart. An item fails a unit when any of its scored copies
is a failing slice route of that unit; an item is in a group when any of its scored copies is in the group. Each group is mapped to
items in stored place order, empty groups are dropped, and the first 10 distinct collapsed groups are kept (prereg A2). Each item
weighs 1 (the point). The unit list is not recomputed after collapsing. The majority and role-merged rules are not run.

**Collapsing switched off** is the same code with D26's `route` rule (the identity key: each route its own item), which D26's gate
showed equals the locked scorer draw for draw.

For speed the run builds D26's per-pool pieces (`items_of`, `item_weights`, the collapsed unit matrix) once and, per group set,
calls D26's `collapsed_axes`, `score_views.membership` and `score_views.run_unit_scores`, the same calls in the same order as D26's
`score_rule`. The gate checks that this gives `score_rule`'s output exactly.

## The null

**Relabelling: D56's and D57's own-shape rule, imported** (D55's class `relabel`, through D56's `run.py`), applied to the route-level
groups **before collapsing**. For one draw, for each seed in ascending order, the class labels of that seed's failing routes (a class
is the routes that share one set of group places) are put in a uniformly random order and handed back to the same routes; each group
is rebuilt as the union of its classes. So every group keeps its place, its route count on every seed and every overlap on every
seed, and every route keeps its seed, pair and outcome. The relabelled groups are then scored twice: at route level (collapsing
off) and under the any-copy collapse.

**Random generator.** One `numpy.random.default_rng(59)` (PCG64) for the whole run. Order of use: H21b, then H27 two-seed, then H27
three-seed; inside a pool, draw 0 to N-1; inside a draw, rows in D56's or D57's order; inside a row, its one run; inside the run, one
`Generator.permutation` call per seed, ascending (inside D54's `relabel`). Both levels and, on H21b, both unit sets are scored on the
same relabelled groups; nothing else draws from the generator.

**Null draws.** N = 10,000 per row and pool. Everything reported is a share, a quantile or a median of the null. The Monte Carlo
standard error of a share p is sqrt(p(1-p)/N): at most 0.005, and 0.0016 at p = 0.025. "0 of 10,000" stays a count, not a p-value.

**Metric** (`docs/prereg-views.md`): rank-averaged best match over k = 1..10, mean over units (**primary**); top-10, the best match
among the first 10 distinct groups (**secondary**). One run per row, so the row score is that run's mean over units.

## Outputs

For each pool, unit set, metric and row, at both levels (route level, which reruns D56 or D57 on generator 59, and collapsed):

1. **The null:** mean, SD, minimum, maximum and the 0.5, 2.5, 5, 25, 50, 75, 95, 97.5 and 99.5% quantiles (D54's `distribution`).
2. **Place of the real row:** share of null draws at or above it, share strictly above, the count, and its word.
3. **Margin:** real minus null median; real over null median; margin over null SD.

For m23 against B3-behaviour, each pool, unit set and metric, both levels:

4. **d = m23's margin minus B3-behaviour's margin** (D56's `compared`), a point with no interval, its word, and the identity
   m23 minus B3-behaviour = d + (m23's null median minus B3-behaviour's null median).

Descriptive:

5. **Per unit, collapsed, rank-averaged:** each row's real score on each unit and its null's mean there (D55's `per_unit`).
6. **Size in items:** failing items per unit; for each row, the collapsed real groups' item counts and their sum, and the null's
   median sum of items over the kept groups.

All rows, pools, unit sets, metrics and units are reported whatever they show.

## Gate (before anything is reported)

A pool's cell is reported only if all of these hold; if H21b or H27 two-seed fails, the run stops and nothing is reported but the
failure; if only H27 three-seed fails, its cell is not reported, the failure is, and the other two stand.

1. **Layout.** Routes, failing routes and failing routes per seed equal D56's and D57's `results.json`, and the units equal theirs.
2. **Collapsing off reproduces D56 and D57.** Every row's real rank-averaged and top-10 points at route level equal D56's
   `gate.rows` and D57's `pools.<pool>.gate.rows`, and its per-unit rank-averaged points equal their `gate.real_units`, each within
   1e-9.
3. **The collapse is D26's.** For the real groups, at both levels and on every unit set, the restructured calls give arrays equal
   to D26's `score_rule` exactly, and the collapsed unit item counts equal `score_rule`'s. Where D26 committed a collapsed point
   (H21b, both unit sets, the five rows; three-seed H27, primary units, the five rows other than query-mean and img-mean-allseq;
   both metrics), the any-copy point equals D26's `results.json` within 1e-9.
4. **Null medians within Monte Carlo error.** For every pool, unit set, metric and row, the route-level null of this run must put
   D56's or D57's committed null median near its own middle: with b and e the counts of this run's draws strictly below and equal to
   the committed median, (b + e/2) / N must lie in [0.47, 0.53]. The two streams' median ranks each have standard error 0.005, so
   0.03 is about 4.2 combined standard errors; over the 48 checks a false failure has odds near 1 in 1,000.

A failed row is not repaired, replaced or rebuilt from methods.

## How each outcome is described (fixed now)

- **Place of a row in its own null** (D55's words), from p, the share of draws at or above it: p = 0, *above every null draw*;
  0 < p < 0.025, *in the null's top tail*; 0.025 <= p <= 0.975, *inside the null*; p > 0.975, *below the null*.
- **Q1, per row** (collapsed; H21b primary units, rank-averaged; H27 two-seed, rank-averaged): p < 0.025, *the row scores above its
  own group sizes*; p >= 0.025, *the row is not told apart from its own group sizes* (D56's and D57's words; the null keeps places
  and overlaps as well as sizes, so a line outside the report says what was kept). Beside it, against D56's or D57's committed
  answer: the same answer, *kept*; *the row scores above* there and *not told apart* here, *lost*; the reverse, *gained*.
- **Q1, per pool:** *every row still scores above its own-shape null* when every row is *kept*; otherwise *k of n rows still score
  above their own-shape null*, naming the others.
- **Margin word** (D55's band, unchanged), from the collapsed d: |d| < 0.01, *about the same margin*; d >= 0.01, *m23's margin is
  the larger*; d <= -0.01, *B3-behaviour's margin is the larger*. It is a ruler for a point, not a test.
- **Q2, order word**, against D56's or D57's committed margin word in the same cell: the same word, *the order is kept*; a different
  word, *the order changes* (naming both words). Three cells answer Q2: H21b primary rank-averaged (D56: *m23's margin is the
  larger*), H27 two-seed rank-averaged (D57: *about the same margin*) and H27 two-seed top-10 (D57: *B3-behaviour's margin is the
  larger*; secondary metric, named by the question). Every other cell (H21b primary top-10, H21b named both metrics, including the
  0.395 against 0.152 named top-10 cell; H27 three-seed both metrics) gets the same words, labelled secondary.
- If this run's route-level word differs from D56's or D57's committed word in any cell (the gate allows Monte Carlo error), the
  report names the cell; the committed word stays the reference.

## Predictions (guesses, written before any number)

Two forces pull opposite ways. Collapsing shrinks units to a few items, so the null widens and its median rises (the random floor
rose from 0.090 to 0.134 on H21b under the distinct-pair key). But relabelling before collapsing splits a pair's copies across
groups, so a null group covers more items than a real group of the same route count, which lowers its Jaccard against small units;
real rows that keep copies together still get that credit. I expect the second force to keep most rows above their nulls, with the
rows that were closest at route level most at risk.

- Q1, *kept* on H21b (primary, rank-averaged): m23 90%, B3-infraction 90%, m40 85%, j09 70%, B3-behaviour 65%. Every row kept: 50%.
- Q1, *kept* on H27 two-seed (rank-averaged): B3-infraction 90%, j09 80%, query-mean 80%, img-mean-allseq 75%, m23 60%, m40 60%,
  B3-behaviour 60%. Every row kept: 25%.
- Q2: H21b primary rank-averaged, *the order is kept* 85%. H27 two-seed rank-averaged, *the order is kept* (*about the same
  margin*) 50%, B3-behaviour's the larger 35%, m23's the larger 15%. H27 two-seed top-10, *the order is kept* 65%.
- Secondary: H21b named top-10, *m23's margin is the larger* 90%; H27 three-seed rank-averaged, *m23's margin is the larger* 80%.
- Spread: on H21b primary rank-averaged, every row's collapsed null has a larger SD than its route-level null, 70%; a higher median,
  75%. Every row's collapsed real group set holds fewer items in sum than its null's median, 85%.

## What this cannot show

- H21b chose m23 (and m40 and j09); nothing on H21b bears on held-out pools.
- Each pool's routes are held fixed, so route sampling is not covered; d has no interval, and a d past the band is not shown to
  exceed that noise (H27's locked lead interval is 0.113 wide).
- The null relabels routes before collapsing, as the question fixes. So a real group that keeps a pair's copies together covers
  fewer items than its null groups, and still gets credit for that under the collapse. A null that relabels items after collapsing,
  or keeps a pair's copies together while shuffling, is not run; either could be narrower or wider.
- The any-copy rule gives a group a whole item for one copy; the majority and role-merged rules are not run.
- Units shrink to 3 to 10 items, so one item moves a per-unit Jaccard in large steps.
- Each margin is a row against its own shape, not a common yardstick.
- SimLingo only. The three-seed H27 pool shares two seeds with the two-seed pool, so the two cells are not independent.

## Cost and files

Laptop CPU only, estimated 3 to 8 minutes (cap 20), run with `nice -n 10` and `OMP_NUM_THREADS=2`. Code
`results/h21/d59-collapsed-size-null/run.py` (imports D56's and D57's `run.py` and D26's `run.py`; nothing copied), outputs
`results.json` and `run.log`, report `report.md`, test `tests/test_d59_collapsed_size_null.py` (the gate's fixed parts on every
pool, and one relabelled draw recounted by hand from plain sets at both levels). The report proposes, and does not apply, one line
for `research/findings.md`.
