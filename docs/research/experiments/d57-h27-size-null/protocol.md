# D57: do the H27 rows score above random groups of their own shape? (protocol)

**Post hoc, descriptive.** Written 2026-12-26 PT by laptop worker 20261226-182504-25776, before any D57 code or number exists.
Standing backlog item 4. It was designed after H27's locked read (`no_conclusion`, m23's ratio 1.27; protocol
`docs/research/experiments/h27-fresh-seeds/protocol.md`, read job 42759540) and many post hoc checks on H27 (D15 to D45 among
them) had been read. It is a null for stored groups, not a try: no method is chosen, tuned or ranked, and the method count (325)
and `VARIANTS.md` do not change. **It cannot change H27's locked `no_conclusion`**, any tagged row, any locked reading, any stored
group or any bar. Nothing reads `gaps/sealed/` or any UniAD file. No H27, D54, D55 or D56 file is edited.

**It is not a significance test.** It holds the 393 routes fixed instead of resampling pairs, and it was designed after every row's
H27 scores had been read. A tail share below describes this one pool and is not an error rate for any claim. No look ledger is kept
for H27 (code audit r47's ledger counts H28 looks), and none is started here.

**Selection.** Seeds 27 and 28 were not seen by the method search, so, unlike D56 on H21b, a large margin for m23 here is not
expected from selection alone. The rows were refit on this pool, as every H27 row is; the refit is part of each method.

## Why

D54 and D55 (H28) and D56 (H21b) found every row they scored above every one of 10,000 draws of a null that keeps the row's groups,
their order, each group's route count on every seed and every overlap, and gives the groups random failing members from the same
seed (one exception: B3-behaviour on H21b's three named units sat inside its null). Nobody has asked this on H27's locked two-seed
pool, where m23 is 1.27 times B1 random and only +0.008 above B3-behaviour, the lowest m23 ratio of any two-seed SimLingo pool read
so far (1.27 to 2.79; `research/findings.md`, item 8).
D57 asks, for the seven rows the locked read scored: (1) does each row score above a null of its own shape, and (2) is m23's margin
over its own null larger than B3-behaviour's margin over its own?

## Already known (read before this was written)

- **The locked read** (`results/h27/read.json`, from `read.py` with `score_views.score_unit_set`, 2,000 pair draws, seed 0, 100
  pairs). 393 scored routes, 126 failing (seed 27: 61, seed 28: 65). Seven primary units: Animals, BadParking,
  ConstructionPedestrian, ConstructionPermutations, CustomObstacles, FullyBlocked, PedestriansOnRoad (6 to 18 failing routes each).
  B1 random (best-size floor, `method_free_floor`, 2,000 draws, seed 0) 0.09850 rank-averaged.

  | row | rank-averaged | top-10 | ratio to B1 | minus B3-behaviour, rank-averaged [95%] |
  |---|---:|---:|---:|---|
  | m23 | 0.12516 | 0.16562 | 1.2706 | +0.0083 [-0.0748, 0.0385] |
  | m40 | 0.13548 | 0.16911 | 1.3755 | +0.0186 [-0.0654, 0.0763] |
  | j09 | 0.15910 | 0.26068 | 1.6152 | +0.0423 [-0.0419, 0.0790] |
  | B3-behaviour | 0.11683 | 0.20193 | 1.1861 | |
  | B3-infraction | 0.18578 | 0.22251 | 1.8861 | +0.0689 [0.0211, 0.1047] |
  | query-mean | 0.16720 | 0.24041 | 1.6975 | +0.0504 [-0.0400, 0.1018] |
  | img-mean-allseq | 0.16343 | 0.21453 | 1.6592 | +0.0466 [-0.0384, 0.1035] |

- **Top-10 floor.** `results/h21/top10-secondary/top10.json` (`h27.floor.top10`): B1 random 0.12845. On top-10, m23 sits below
  B3-behaviour at the point (-0.0363 [-0.1440, 0.0378], same file).
- **Three-seed read** (`results/h27/read3.json`, descriptive, seeds 27 + 28 + 29): 589 routes, 188 failing, five primary units
  (BadParking, CustomObstacles, FullyBlocked, PedestriansOnRoad, RightConstruction), B1 random 0.08438; m23 0.23441 (ratio 2.78),
  B3-behaviour 0.14945, m23 minus B3-behaviour +0.0850 [-0.0405, 0.1567]. Its top-10 B1 random, 0.10675, is in D27's committed
  `results/h21/h27-three-seed-robust/results.json` (`B.three_seed.floor.top10`).
- **No committed analysis relabels H27's two-seed rows** (searched 2026-12-26): chance-floor null 1 covers the SimLingo test pool,
  H21b and UniAD; `h27b-check-20261224/check.py` shuffles m23's routes on seeds 30 + 31; D33
  (`h27-three-seed-seed-repeat`) is a null for how often seed copies share a group, not for the score; the best-of-N null is on
  H21b.
- **D54 to D56.** H28 nulls had medians 0.069 to 0.073; H21b's primary-unit nulls 0.0903 to 0.0963, with B1 random (0.0901) inside
  every one; on H21b m23's margin was +0.0960 against B3-behaviour's +0.0427 (d = +0.0533, *m23's margin is the larger*).
- **Structure, read from the committed files with no score computed.** Every row has one run in `results/h27/axes/<stem>.json`
  (in git), holds only failing routes of the pool, covers all 126, and has 10 distinct groups (B3-infraction 7). All seven overlap,
  so D55's class rule is needed for every row:

  | row | sizes in stored order | memberships | routes in 2+ groups | classes |
  |---|---|---:|---:|---:|
  | m23 | 98, 101, 28, 25, 19, 16, 9, 9, 7, 6 | 318 | 126 | 8 |
  | m40 | 122, 4, 4, 14, 10, 11, 103, 3, 7, 2 | 280 | 124 | 11 |
  | j09 | 98, 28, 58, 40, 26, 20, 12, 21, 19, 7 | 329 | 98 | 7 |
  | B3-behaviour | 113, 13, 12, 1, 94, 19, 9, 3, 77, 17 | 358 | 126 | 6 |
  | B3-infraction | 64, 44, 20, 20, 12, 2, 1 | 163 | 26 | 14 |
  | query-mean | 112, 14, 108, 4, 89, 19, 11, 3, 11, 8 | 379 | 126 | 6 |
  | img-mean-allseq | 108, 18, 99, 9, 58, 27, 14, 45, 13, 16 | 407 | 124 | 7 |

  The three-seed rows in `results/h27/axes3/` are the same in kind: one run each, only failing routes, all 188 covered, 10
  distinct groups (B3-infraction 8), 6 to 15 classes.
- **Not known:** any score of a relabelled H27 row.

## Pool, units, rows

**Pool (primary).** H27's two-seed pool exactly as `read.py` loads it: `score_views.load_model("h27", results/h27/manifest.json,
results/h27/routes.jsonl, None)`. These committed files are byte-identical (sha256) to
`~/autoresearch-local/data/results/savio/f2d-h27/res/`, which the read job used. Each route's **seed** is the manifest's `seed`
field (27 or 28 on all 400 entries); the run checks that each scored route's id starts with its seed. Pairs are
`score_views.pair_key` (the `-sNN` suffix stripped, prereg A1; this manifest's `pair` field carries none), giving 100 pairs.

**Units.** `read.json`'s seven `primary_units`, which the run rebuilds with `units_rule` and `unit_sets` and checks.

**Rows.** All seven rows of the locked read, with `read.py`'s stems: m23 (`m23`), m40 (`m40`), j09 (`j09`), B3-behaviour
(`b3_behaviour`), B3-infraction (`b3_infraction`), query-mean (`query-mean`), img-mean-allseq (`img-mean-allseq`), each
`score_views.read_axes(results/h27/axes/<stem>.json)`, one run. Every row's groups are committed, so none is rebuilt from methods.
The task names m23, B3-behaviour and B3-infraction; the other four are reported the same way.

**Secondary cell (descriptive only).** The three-seed pool of the "Three-seed read": `load_model("h27",
~/autoresearch-local/data/results/savio/f2d-h27/res3/manifest.json, .../routes.jsonl, None)` (not in git; its sha256 is recorded),
`read3.json`'s five primary units, rows from `results/h27/axes3/`. It gets the same outputs and words, labelled secondary. No answer
is read from it.

## The null

**Relabelling rule: D55's class rule, imported through D56's `run.py`** (`results/h21/d56-h21b-size-null/run.py`, which imports
`relabel` from `results/h21/d55-h28-rival-size-null/run.py`, which applies D54's `relabel`); nothing is copied. In a row's run every
failing route has a pattern, the sorted set of group places holding it; routes with one pattern form a class. For one draw, for each
seed in ascending order, the class labels of that seed's failing routes, in pool order, are put in a uniformly random order and
handed back to the same routes; each group is rebuilt as the union of its classes. So every group keeps its place, its route count
on every seed and every overlap on every seed; distinct groups stay distinct, so the scorer's first 10 distinct groups are the same
places in every draw; every route keeps its seed, pair and outcome.

**Random generator.** One `numpy.random.default_rng(57)` (PCG64) for the whole run. Order of use: first the primary pool, draw 0 to
N-1; inside a draw, rows in the order m23, m40, j09, B3-behaviour, B3-infraction, query-mean, img-mean-allseq; inside a row, its one
run; inside the run, seeds 27, 28, one `Generator.permutation` call per seed (inside D54's `relabel`). Then the secondary pool in
the same order, with seeds 27, 28, 29. So the primary cell does not depend on the secondary one.

**Null draws.** N = 10,000 per row and pool. Everything reported is a share, a quantile or a median of the null: the Monte Carlo
standard error of a share p is sqrt(p(1-p)/N), at most 0.005 and 0.0016 at p = 0.025; a central 95% range has about 250 draws in
each tail. If no draw reaches a value, the report says "0 of 10,000" and does not turn it into a p-value.

**Metric** (`docs/prereg-views.md`). The locked scorer, `score_views.model_row_scores`, at the point (every route weight 1, D54's
`point`): rank-averaged best match over k = 1..10, mean over units (**primary**); top-10, the best match among the first 10
distinct groups (**secondary**).

**B1 random** (context only): D54's `b1_random` on each pool's failing routes and units, placed in each null.

## Outputs

For each row, pool and metric:

1. **The null:** mean, SD, minimum, maximum and the 0.5, 2.5, 5, 25, 50, 75, 95, 97.5 and 99.5% quantiles of its 10,000 rows.
2. **Places:** the share of null draws at or above the real row, the share strictly above it, the count, and its word; the same for
   B1 random.
3. **Margin:** real row minus its null's median; real row over null median; null median over B1 random (beside the locked ratio,
   real row over B1 random).

For m23 against B3-behaviour, each pool and metric:

4. **d = (m23's margin) minus (B3-behaviour's margin)**, point only, no interval, with its word; beside it the identity m23 minus
   B3-behaviour = d + (m23's null median minus B3-behaviour's null median), both parts as points.

Secondary:

5. **Per unit, rank-averaged:** each row's real score on each unit and its null's mean there.

All rows, pools, metrics and units are reported whatever they show.

## Gate (before anything is reported)

**Primary pool.** The run stops, and nothing is reported but the failure, unless, with every row passed through the relabelling
code with **no shuffle** (D55's `relabel` with no generator):

- the pool has 393 routes and 126 failing (61 on seed 27, 65 on seed 28), every route's id starts with its seed, and the rebuilt
  primary units equal `read.json`'s;
- every rebuilt group equals its stored group as a set, in stored order, for all seven rows;
- each row's rank-averaged and top-10 points and its seven per-unit rank-averaged points equal `read.json`
  (`scores.rows.<row>`, `per_unit` keys `h27:<unit>`), each within 0.0001;
- with `build_pool` on the pool (2,000 pair draws, seed 0, 100 pairs), each row's `minus_B3_behaviour` (delta and both ends) equals
  `read.json`'s within 0.0001;
- B1 random equals `read.json`'s `floor.best_size_mean` and `top10.json`'s `h27.floor.top10.best_size_mean` within 0.0001, and each
  row's ratio (rank-averaged over B1 random) equals `read.json`'s `ratios` within 0.0001 (m23 1.2706).

**Secondary pool.** The same checks against `read3.json` (589 routes, 188 failing: 61, 65, 62 on seeds 27, 28, 29; five units;
points, per-unit points, `minus_B3_behaviour`, floor and ratios) and D27's top-10 floor. If any fails, the secondary cell is not
reported, the failure is, and the primary cell stands.

A failed row is not repaired, replaced or rebuilt from methods.

## How each outcome is described (fixed now; D55's and D56's words)

- **Place of a row in its own null,** from p, the share of null draws at or above it: p = 0, *above every null draw*;
  0 < p < 0.025, *in the null's top tail*; 0.025 <= p <= 0.975, *inside the null*; p > 0.975, *below the null*.
- **Answer 1, per row** (primary pool, rank-averaged): p < 0.025, *the row scores above its own group sizes*; p >= 0.025, *the row
  is not told apart from its own group sizes*. This word is about the row's level against its null. It says nothing about any
  lead's interval (code audit r48).
- **Answer 2, the margins compared** (primary pool, rank-averaged), from d: |d| < 0.01, *about the same margin*; d >= 0.01, *m23's
  margin is the larger*; d <= -0.01, *B3-behaviour's margin is the larger*. The band 0.01 is D55's and D56's, unchanged. It is a
  ruler for a point, not a test. Because m23's whole lead here is +0.0083, under the band, the identity in output 4 means: *m23's
  margin is the larger* needs B3-behaviour's null median to sit at least 0.0017 above m23's; *B3-behaviour's margin is the larger*
  needs m23's null median to sit at least 0.0183 above B3-behaviour's; anything between gives *about the same margin*.
- The top-10 metric and the secondary pool get the same words, labelled secondary.

## Predictions (guesses, written before any number)

From D56's H21b nulls (medians near B1 random, SD about 0.007 to 0.008 with 174 failing routes) I expect H27's nulls, with 126
failing routes over seven small units, to sit near its B1 random (0.0985) and to be a little wider.

- Every primary rank-averaged null median between 0.09 and 0.11: 80%. The gap between m23's and B3-behaviour's null medians under
  0.01 in size: 85%.
- Answer 1, *the row scores above its own group sizes*: B3-infraction 95% (above every draw, 85%); j09, query-mean and
  img-mean-allseq 85% each; m40 65%; m23 55%; B3-behaviour 40%.
- Answer 2: *about the same margin* 65%, *m23's margin is the larger* 20%, *B3-behaviour's margin is the larger* 15%.
- Top-10 (secondary), m23 against B3-behaviour: *B3-behaviour's margin is the larger* 55%.
- Secondary pool: m23 *above every null draw* 85%, B3-behaviour 60%; *m23's margin is the larger* 85%.

## What this cannot show

- The null holds the 393 routes fixed, so it does not cover route sampling, which the locked pair-bootstrap intervals do (m23
  minus B3-behaviour spans 0.113); d has no interval, and a d past the band is not shown to exceed that noise.
- Each margin is a row against its own shape, not against a common yardstick; the rows' nulls keep different shapes.
- Keeping the overlaps is a choice; a null with each group drawn on its own is not run.
- Relabelling within seed breaks any link between a pair's seed copies that the real groups keep (99 of H27's 100 pairs have
  routes on both seeds), so these nulls may be narrower than one that kept it.
- A row above its null groups failures better than random groups of its shape on this pool. That is not selection inflation, its
  absence, or a reason for H27's low m23 level, and it does not bear on UniAD or on whether any row beats behaviour.
- SimLingo only; one locked pool and one secondary pool, which shares two of its three seeds with the first.

## Cost and files

Laptop CPU only, estimated under 5 minutes (cap 15), run with `nice -n 10` and `OMP_NUM_THREADS=2`. Code
`results/h21/d57-h27-size-null/run.py`, outputs `results.json` and `run.log`, report `report.md`, test
`tests/test_d57_h27_size_null.py` (the primary gate, and that one shuffled relabelling keeps every group's size and every overlap
on every seed for each row).
