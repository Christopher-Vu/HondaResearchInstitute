# D56: do the H21b dev rows score above random groups of their own shape? (protocol)

**Post hoc, descriptive, dev data, not evidence.** Written 2026-12-26 PT by laptop worker 20261226-132245-3449, before any D56
code or number exists. Standing backlog item 4. **H21b is the pool the method search used to choose m23** (and m40 and j09), so a
large margin for m23 here is expected from selection alone and says nothing about any held-out pool. It is a null for stored
groups, not a try: no method is chosen, tuned or ranked, and the method count (325) and `VARIANTS.md` do not change. It cannot
change any tagged row, any locked reading, any stored group or any bar. Nothing reads `gaps/sealed/` or any UniAD file. No H21b
file and no D54 or D55 file is edited.

**It is not a significance test.** It holds the 593 routes fixed instead of resampling pairs, and it was designed after every row's
H21b scores and many post hoc checks on them had been read (the whole 325-try search ran on this pool). A tail share below
describes this one pool and is not an error rate for any claim. No look ledger is kept for H21b, and none is started here.

## Why

D54 and D55 asked, on H28's fresh pool, whether the caption row and its two rivals score above a null that keeps each row's groups,
their order, each group's route count on every seed and every overlap, and gives the groups random failing members from the same
seed. Nobody has asked this with that null on H21b, the dev pool where m23 was chosen. D56 asks, for m23, m40, j09, B3-behaviour
and B3-infraction on H21b: (1) does each row score above a null of its own shape, and (2) is m23's lead over B3-behaviour larger
than the gap between the two rows' null medians, that is, does m23's margin over its own null exceed B3-behaviour's?

## Already known (read before this was written)

- **The committed H21b scorer and its per-row points.** `results/h21/rescore-final/score_views.py` (the locked views scorer) scored
  H21b into `results/h21/rescore-final/h21b-check/score-seed0.json` (2,000 pair draws, seed 0, 100 pairs). Points:

  | row | primary, rank-averaged | primary, top-10 | named, rank-averaged | named, top-10 |
  |---|---:|---:|---:|---:|
  | m23 | 0.18996 | 0.23814 | 0.28840 | 0.39465 |
  | m40 | 0.16803 | 0.22419 | 0.19917 | 0.31019 |
  | j09 | 0.13318 | 0.16476 | 0.18713 | 0.29830 |
  | B3-behaviour | 0.13297 | 0.16568 | 0.11572 | 0.15228 |
  | B3-infraction | 0.21419 | 0.25795 | 0.25228 | 0.28687 |

  m23 minus B3-behaviour: primary rank-averaged +0.0570 [-0.0043, +0.1349]; named rank-averaged +0.1727 [+0.0333, +0.3401].
  **The task's "0.395 vs 0.152" is the named-units top-10 cell** (also `mean_best` in `results/h21/h21b/report-m23.json` and
  `report-B3-behaviour.json`, written by `sprint_score.py`), not the prereg primary cell.
- **Chance-floor null 1** (`results/h21/chance-floor/chance.json`, `h21b`, post hoc): one random bijection of failing routes over
  the whole pool, keeping each row's first 10 distinct groups' sizes and overlaps but not per seed, 2,000 draws, seed 0,
  rank-averaged only. No draw reached any row on the primary units (p = 1/2001 for all five). On the named units no draw reached
  m23, m40, j09 or B3-infraction, and B3-behaviour (0.1157) sat inside its null (mean 0.1087, [0.0958, 0.1328], p 0.18). D56's
  null is that null restricted to keep every count per seed; it adds top-10, medians and the margin comparison.
- **Best-of-N null A** (`results/h21/best-of-n-null/report.md`): size-matched relabellings of m15-source's groups (not m23's own)
  never reached m23's named rank-averaged 0.2884 in 20,000 draws (maximum 0.280).
- **B1 random** (best-size method-free floor, 2,000 draws, seed 0): primary rank-averaged 0.09014 (`chance.json`
  `rescore_primary.null2`, and `results/h21/top10-secondary/top10.json`), primary top-10 0.11383 (`top10.json`), named
  rank-averaged 0.09553 (`chance.json` `reports.null2`). A named top-10 floor is not committed anywhere found.
- D54 (`results/h21/d54-h28-size-null/`, protocol 2e25a8c4) and D55 (`results/h21/d55-h28-rival-size-null/`, protocol 83e6b9a6):
  on H28's P5 every row sat above every draw of its own null; the null medians were 0.069 to 0.073. Code audit r48 asked that a
  fixed answer word be scoped to the row's level, not its lead, and that B1 random's place in a null be given as a share, not as
  "at B1 random".
- **Structure, read from the files with no score computed.** H21b has 593 scored routes, 174 failing (seed 24: 52, 25: 56,
  26: 66). Each of the five rows has one run, holds only failing routes of the pool, covers all 174, and has distinct groups; all
  five overlap, so D55's class rule is needed for every row:

  | row | groups | sizes in stored order | memberships | routes in 2+ groups | classes |
  |---|---:|---|---:|---:|---:|
  | m23 | 10 | 167, 7, 8, 8, 12, 116, 20, 38, 4, 5 | 385 | 174 | 10 |
  | m40 | 10 | 166, 8, 1, 3, 6, 9, 7, 3, 7, 6 | 216 | 36 | 11 |
  | j09 | 10 | 135, 39, 74, 61, 52, 44, 22, 17, 32, 20 | 496 | 135 | 6 |
  | B3-behaviour | 10 | 160, 14, 158, 2, 136, 19, 3, 11, 3, 78 | 584 | 174 | 7 |
  | B3-infraction | 8 | 87, 64, 29, 21, 15, 3, 3, 2 | 224 | 36 | 18 |

  The axes files under `results/h21/h21b/axes/` are not in git (results/ is ignored); they are byte-identical (sha256) to the
  copy in `~/autoresearch-local/data/results/h21/h21b/axes/`, and the gate below checks that they rebuild the committed points.
- **Not known:** any score of a relabelled H21b row under a within-seed null, and any top-10 null on H21b.

## Pool, units, rows

**Pool.** H21b exactly as the committed rescore loads it: `score_views.load_model("h21b", results/h21/h21b/manifest.json,
results/h21/h21b/routes.jsonl, None)`. Each route's **seed** is the `-sNN` suffix of its `base_id`, or 24 when there is none
(`results/h21/selection-inflation/inflation.py`, `seed_of`); the run checks that this equals the manifest's `seed` field wherever
that field is set. Pairs, used only in the gate's interval check, are `score_views.pair_key` (the `-sNN` suffix stripped, prereg
A1), giving 100 pairs.

**Units.** Two sets, both as `score-seed0.json` defines them through `units_rule` and `unit_sets`:
- **primary**, the prereg primary units (rule units minus Wall): Animals, BadParking, CustomObstacles, FullyBlocked,
  PedestriansOnRoad, RightConstruction;
- **named**, the three units the H21b reports and the search used: CustomObstacles, PedestriansOnRoad, Wall.

The all-rule set (primary plus Wall) is not scored.

**Rows.** m23, m40, j09, B3-behaviour, B3-infraction: `score_views.read_axes(results/h21/h21b/axes/<stem>.json)` with stems `m23`,
`m40`, `j09`, `b3_behaviour`, `b3_infraction`; one run each. A row whose stored groups do not rebuild its committed points (gate)
is dropped and reported as dropped; it is not rebuilt from methods.

## The null

**Relabelling rule: D55's class rule, imported, not copied.** `relabel` from `results/h21/d55-h28-rival-size-null/run.py`, which
applies D54's `relabel` (`results/h21/d54-h28-size-null/run.py`) to each run's membership classes. In a row's run every failing
route has a pattern, the sorted set of group places holding it; routes with one pattern form a class. For one draw, for each seed
24, 25, 26 in turn, the class labels of that seed's failing routes, in pool order, are put in a uniformly random order and handed
back to the same routes; each group is rebuilt as the union of its classes. So every group keeps its place, its route count on
every seed and every overlap on every seed; distinct groups stay distinct, so the scorer's first 10 distinct groups are the same
places in every draw; every route keeps its seed, pair and outcome. Only which failing routes of a seed carry which pattern changes.

**Random generator.** One `numpy.random.default_rng(56)` (PCG64) for the whole run. Order of use: draw 0 to N-1; inside a draw, rows
in the order m23, m40, j09, B3-behaviour, B3-infraction; inside a row, its one run; inside the run, seeds 24, 25, 26, one
`Generator.permutation` call per seed (inside D54's `relabel`). Both unit sets are scored on the same relabelled groups.

**Null draws.** N = 10,000 per row. Everything reported is a share, a quantile or a median of the null: the Monte Carlo standard
error of a share p is sqrt(p(1-p)/N), at most 0.005 and 0.0016 at p = 0.025; a central 95% range has about 250 draws in each tail.
If no draw reaches a value, the report says "0 of 10,000" and does not turn it into a p-value.

**Metric.** The locked scorer, `score_views.model_row_scores`, at the point (every route weight 1, D54's `point`):
rank-averaged best match over k = 1..10, the row's score the median over runs (one run here) of the mean over units
(**primary metric**); top-10, the best match among the first 10 distinct groups (**secondary**).

**B1 random** (context only): D54's `b1_random` on the H21b failing pool for each unit set and metric, placed in each null.

## Outputs

For each row, each unit set and each metric:

1. **The null:** mean, SD, minimum, maximum and the 0.5, 2.5, 5, 25, 50, 75, 95, 97.5 and 99.5% quantiles of its 10,000 rows.
2. **Places:** the share of null draws at or above the real row, the share strictly above it, the count, and its word; the same
   for B1 random.
3. **Margin:** real row minus its null's median, and the ratio real row over null median.

For m23 against B3-behaviour, each unit set and metric:

4. **d = (m23's margin) minus (B3-behaviour's margin)**, point only, no interval, with its word; beside it the identity
   m23 minus B3-behaviour = d + (m23's null median minus B3-behaviour's null median), both parts as points.

Secondary:

5. **Per unit, rank-averaged:** each row's real score on each unit and its null's mean there, both unit sets.

All rows, unit sets, metrics and units are reported whatever they show.

## Gate (before anything is reported)

The run stops, and nothing is reported but the failure, unless, with every row passed through the relabelling code with **no
shuffle** (D55's `relabel` with no generator):

- every rebuilt group equals its stored group as a set, in stored order, for all five rows;
- each row's rank-averaged and top-10 points equal `score-seed0.json` (`unit_sets.primary.rows` and `unit_sets.named.rows`), and
  its per-unit rank-averaged points equal that file's `per_unit`, each within 0.0001;
- each row's named top-10 point equals the `mean_best` of the committed H21b reports (m23, m40, j09 and B3-behaviour from their
  own `report-<row>.json` method row; B3-infraction from `report-m23.json`'s `B3_infraction` row), within 0.0001;
- with `build_pool` on H21b (2,000 pair draws, seed 0), m23 minus B3-behaviour equals `score-seed0.json`'s
  `minus_B3_behaviour` (delta and both ends), primary and named, within 0.0001;
- B1 random equals the three committed floors listed above within 0.0001 (the named top-10 floor is computed and reported, not
  gated, since no committed value was found).

## How each outcome is described (fixed now; D55's words)

- **Place of a row in its own null,** from p, the share of null draws at or above it: p = 0, *above every null draw*;
  0 < p < 0.025, *in the null's top tail*; 0.025 <= p <= 0.975, *inside the null*; p > 0.975, *below the null*.
- **Answer 1, per row** (primary units, rank-averaged): p < 0.025, *the row scores above its own group sizes*; p >= 0.025, *the
  row is not told apart from its own group sizes*. This word is about the row's level against its null. It says nothing about
  any lead's interval (code audit r48).
- **Answer 2, the margins compared** (primary units, rank-averaged), from d: |d| < 0.01, *about the same margin*; d >= 0.01,
  *m23's margin is the larger*; d <= -0.01, *B3-behaviour's margin is the larger*. The band 0.01 is D55's, kept unchanged; here it
  is a smaller share of the lead than on H28. It is a ruler for a point, not a test.
- **The task's own cell** (named units, top-10, 0.395 against 0.152) gets the same two kinds of words and is printed beside the
  answers, labelled secondary. The other two cells (primary top-10, named rank-averaged) get the same words, secondary.

## Predictions (guesses, written before any number)

From chance-floor null 1, which this null narrows:
- Primary rank-averaged, *above every null draw*: m23 95%, m40 95%, B3-infraction 95%, j09 80%, B3-behaviour 75% (otherwise *in the
  null's top tail*). So answer 1 is *the row scores above its own group sizes* for all five (B3-behaviour 90%, the others 95% or
  more).
- Named rank-averaged: B3-behaviour *inside the null* (85%); the other four *above every null draw* (90% each).
- Null medians: every row's primary rank-averaged null median between 0.08 and 0.11 (80%), and the gap between m23's and
  B3-behaviour's null medians under 0.01 in size (80%).
- Answer 2 (primary rank-averaged): *m23's margin is the larger* (90%), with d about +0.05. In the task's cell (named top-10): *m23's
  margin is the larger* (90%), with the null-median gap under 0.05 in size (75%).

## What this cannot show

- H21b chose m23: a large margin is what selection on this pool would give, so nothing here bears on held-out pools or on
  whether m23 is better than behaviour in general.
- The null holds the 593 routes fixed, so it does not cover route sampling, which the pair-bootstrap intervals do; d has no
  interval, and a d past the band is not shown to exceed that noise.
- Each margin is a row against its own shape, not against a common yardstick; m23's and B3-behaviour's nulls keep different
  shapes.
- Keeping the overlaps is a choice; a null with each group drawn on its own is not run.
- Relabelling within seed breaks any link between a pair's seed copies that the real groups keep (H21b's units are mostly seed
  copies; `results/h21/seed-repeat-inflation/report.md`), so these nulls may be narrower than one that kept it.
- SimLingo only, one pool.

## Cost and files

Laptop CPU only, estimated under 3 minutes (cap 15), run with `nice -n 10` and `OMP_NUM_THREADS=2`. Code
`results/h21/d56-h21b-size-null/run.py`, outputs `results.json` and `run.log`, report `report.md`, test
`tests/test_d56_h21b_size_null.py` (the gate, and that one shuffled relabelling keeps every group's size and every overlap on every
seed for each row).
