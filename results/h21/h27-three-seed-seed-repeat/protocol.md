# D33: seed copies on the three-seed H27 pool, beside H21b (protocol)

**Post hoc, descriptive, protocol first.** Written 2026-12-19 by laptop worker 20261219-193900-14839 (task D33,
standing backlog item 4, robustness) and committed before `run.py` exists and before any number governed here is
computed. Stored axes only: nothing is refit, chosen or tuned, no method is scored for the first time, `VARIANTS.md` is
unchanged, and no locked reading changes (H27 stays `no_conclusion`, `results/h27/report.md`; m23 stays frozen). Dev
data only; nothing reads `gaps/sealed/` or any UniAD file.

## Why

`results/h21/seed-repeat-inflation/` (protocol edc3999) asked whether seed copies of one Fail2Drive pair inflate
the scores. It ran on H21b (three seeds) and the two-seed H27 pool, so its H21b-to-H27 comparison mixed seed copies with
a change in the number of seeds (three against two). The three-seed H27 pool (seeds 27 to 29, 589 routes, 100 pairs)
has H21b's shape, so the same questions can now be asked at matched seed count. D26
(`results/h21/pair-collapsed-rescore/`, protocol ba06cd4) scored that pool with seed copies collapsed but computed no
floor, so no ratio. D27 (`results/h21/h27-three-seed-robust/`, protocol 40294856) gave the route-level paired gap
three-seed H27 minus H21b for m23's floor ratio (+0.67 [−0.21, +1.38]) but did not collapse copies. Three parts:

1. Do stored rows put a route's seed copies in the same axis more often than random axes of the same size do, and is
   m23 different from the unfitted logs in that?
2. When seed copies count once, how far do the floor, the scores and the ratios move, and what is left of m23's
   three-seed-minus-H21b ratio gap?
3. At a matched number of failing routes, does a sub-pool with one seed per pair score differently from a sub-pool
   that keeps every seed of fewer pairs? This separates pool size from seed copies.

## What was seen before this protocol (disclosure)

- Read in full: `seed-repeat-inflation/protocol.md`, `report.md` and `run.py` (H21b distinct-pair floor 0.134, scenario
  floor 0.113, m23 ratios and leads, single-seed subset medians); D26's protocol and report (three-seed H27 any-copy
  scores on the prereg primary units, among them m23 0.234 → 0.212, B3-behaviour 0.149 → 0.158, B3-infraction 0.178
  → 0.170, m40 0.168 → 0.156, j09 0.146 → 0.123; no floor); D27's protocol, report and `run.py` (three-seed route
  floor 0.0844, ratios m23 2.78, m40 2.00, B3-infraction 2.11, B3-behaviour 1.77, and the paired gaps against H21b);
  `research/findings.md`.
- Schema checks run while writing this (no score, floor or rate): on both pools every stored axis of the seven rows
  holds only failing routes, every axis keeps at least one scored route, and no route lies outside the pool; each
  (pair key, role, seed label) names exactly one scored route. On H21b one pair has two seed labels in the scored pool
  and 99 have three; on three-seed H27 one pair has one label and 99 have three.
- **Not seen:** any collapsed floor or ratio on three-seed H27, query-mean's or img-mean-allseq's collapsed score
  there, any co-occurrence rate on either pool, any sub-pool score on three-seed H27, and any failing-matched control
  on either pool.

## Pools, rows, units

| Pool | Routes and outcomes | Axes | Prereg primary units |
|---|---|---|---|
| H21b, seeds 24 to 26 | `results/h21/h21b/` (593 scored, 174 failing) | `results/h21/h21b/axes/`; query-mean and img-mean-allseq from `results/h21/top10-secondary/` (as in seed-repeat-inflation) | six, `units_rule` admitted minus Wall |
| H27 three seeds, 27 to 29 | `results/savio/f2d-h27/res3/` (589 scored, 188 failing) | `results/h27/axes3/` | five, as `read3.json` |

Rows, both pools: m23, m40, j09, query-mean, img-mean-allseq, B3-behaviour, B3-infraction. Units: each pool's prereg
primary units, fixed at route level and not recomputed after a collapse. Metric: rank-averaged best match. No caption
groups exist for H27, so no caption row is scored.

**Keys.** Pair key: the manifest `pair` with any `-sNN` suffix stripped (`score_views.pair_key`, prereg A1); it equals
the stripped `base_id` (asserted). Seed label: the unstripped `base_id`. Scenario: (pair key, role). Two routes are
**seed copies** when they share the scenario and differ in seed label.

**Bootstrap.** `score_views.build_pool({pool: model}, 2000, seed=0)`; draw 0 is the full pool. Both pools hold the
same 100 pair keys and `build_pool` sorts them, so draw b gives each pair the same count on both pools (asserted):
every difference between pools is paired by pair, as in D27. Axes and units are fixed in every draw. Intervals are
2.5th to 97.5th percentiles over draws 1 to 2,000; the bootstrap median is printed beside each.

## Part 1: seed-copy co-occurrence inside the top-10 axes

For each row, its first 10 distinct axes at route level (stored order, routes outside the pool dropped,
`score_views.first_distinct`).

- **Rate (primary).** A route in an axis is **accompanied** when at least one of its seed copies is in the same axis.
  An axis's rate is accompanied routes / routes. A row's rate pools its axes: accompanied routes summed / routes
  summed (route-weighted).
- **Role-merged rate (secondary, descriptive).** The same with the pair key in place of the scenario: a route is
  accompanied when a route of the same pair under another seed label, of either role, is in the axis.
- **Random reference.** Every stored axis holds only failing routes (asserted), so each axis is replaced by a random
  set of the same size drawn without replacement from the pool's failing routes. In each of 2,000 draws every axis of
  the row gets its own random set and the row's pooled rate is computed. Generator `default_rng(0)`, one per pool, row
  and rate. Reported: the random mean, its 2.5th and 97.5th percentiles, **excess** = observed / random mean, and the
  share of draws at or above the observed rate.
- **Context, per pool:** the share of failing routes that have at least one failing seed copy in the pool (the most a
  rate can reach on average if axes took copies whenever they could).

**Readings (locked).**

- **R1-random.** Per pool, the rows whose observed rate is above the 97.5th percentile of their random reference.
  Label: "all rows", "some rows" (the set is named) or "no row". Compared between pools: *agrees* if both labels are
  the same (for "some rows", the same set), *differs* otherwise.
- **R1-m23.** Per pool, m23's excess against the two unfitted logs: "above both", "between" or "below both"
  (B3-behaviour and B3-infraction). Compared between pools: *agrees* or *differs*.
- **Part 1 is clear** when R1-random *agrees*. R1-m23 is descriptive.

## Part 2: collapsed scoring, floor shift and the paired gap

**Cells.** Each item collapses a set of routes (D26's code, `items_of`, `collapse`, `collapsed_axes`, imported
unchanged):

| Cell | Item | Rule | Same as |
|---|---|---|---|
| route | the route | identity | route level |
| scenario-any (primary) | (pair key, role) | any copy | D26 primary; seed-repeat-inflation "scenario" |
| scenario-majority | (pair key, role) | strictly more than half of the item's scored copies | D26 secondary |
| pair-any | pair key | any copy | seed-repeat-inflation "pair" (b) |

The scenario cells merge only seed copies; pair-any also merges a pair's slice and twin. A role-merged majority cell is
not scored: a pair's slice routes are at most half its routes, so no pair could fail a unit under it.

- **Units and axes.** An item fails a unit under the cell's rule applied to the unit's failing slice routes; an axis
  holds an item under the same rule applied to its routes. Axes empty after collapse are dropped (D26; this happens only
  under the majority rule, since no stored axis is empty in the pool), then the first 10 distinct are kept.
- **Floor.** `chance.method_free_floor` (null 2, best size, 2,000 draws, seed 0) on the cell's **failing items** in
  order of first appearance among the failing routes: under the any-copy rules an item with at least one failing copy;
  under the majority rule an item with strictly more than half of its scored copies failing. In each bootstrap draw
  the floor is recomputed by `floor-ratio-ci`'s `weighted_floor` (generator `(1, b)`), as in seed-repeat-inflation.
- **Ratio** = score / floor, per draw.

**Reported, per pool and cell:** failing items, unit items, the floor (best size, value, bootstrap summary); per row
the score, the ratio (point, median, interval), m23 minus each log in score and ratio units. Per collapsed cell
against route level:

- **floor shift** = collapsed floor − route floor, and the floor factor (collapsed / route), at the point;
- per row, **score shift** and **ratio shift** (collapsed − route; the ratio shift also per draw, with its interval);
- the ratio shift split exactly into a **floor part** S_r (1/F_c − 1/F_r) and a **score part** (S_c − S_r) / F_c,
  where S and F are the point score and floor (r route, c collapsed). The two parts sum to the shift (asserted).

**Paired gap.** Per cell and row: three-seed H27 ratio minus H21b ratio, draw by draw (point, median, interval),
labelled with D27's `label` (imported): *above* or *below* 0 when the interval clears 0 by more than 0.02, *edge* when
an end is within 0.02 of 0 (inclusive), *includes* otherwise. The route cell's m23 gap is D27's +0.67 (gate below).

**Readings (locked), for m23.**

- **R2-carrier**, per pool and collapsed cell: the term with the larger absolute value carries m23's ratio shift
  ("floor" or "score"); *no reading* if |shift| < 0.10 in ratio units. Clear on a pool when the three collapsed cells
  give the same carrier and none is *no reading*.
- **R2-gap**, per collapsed cell: the label of m23's paired gap, compared with the route cell's label (*includes*,
  D27): *agrees* if the same, *differs* if not, *no reading* if either is *edge*. Also printed: the share of the route
  gap kept, g_c / g_route. Clear when the three collapsed cells give the same label and none is *edge*.
- The other rows are printed with the same numbers and no reading.

## Part 3: one seed per pair against whole pairs at a matched failing count

Run on both pools, three-seed H27 being the new one.

- **One seed per pair.** 200 sub-pools: every pair keeps the routes of one seed label, drawn uniformly among the
  labels it has in the scored pool (seed-repeat-inflation's `subset_plans`, imported unchanged, generator
  `default_rng(0)`; its whole-pair controls are discarded). On H21b these are seed-repeat-inflation's 200 draws (gate).
- **Whole pairs, matched failing count (control).** For single-seed draw d with F_d failing routes: pairs are taken in
  a random order (generator `default_rng(1)`, one stream through all 200 draws) and the control is the shortest prefix
  whose failing routes reach F_d, with every seed of every pair in it. If the prefix overshoots F_d, the order is
  redrawn, up to 1,000 times; `run.py` stops if no match is found. So each control holds exactly F_d failing routes
  and keeps all seed copies, from about a third of the pairs.
- **Scoring.** seed-repeat-inflation's `score_subset`, imported unchanged: route level on the sub-pool as the scored
  pool, the stored axes restricted to it, the pool's primary units restricted to its failing slice routes (a unit with
  no failing route scores 0 for every row and the floor), null-2 floor on the sub-pool's failing routes (2,000 draws,
  seed 0), ratio = score / floor.
- **Reported, per pool and arm:** median routes, failing routes and pairs; per row the median ratio with 2.5th and
  97.5th percentiles over the 200 sub-pools; the same for m23 minus each log; the share of sub-pools where m23 is above
  each log.

**Decomposition (locked).** For Q in {m23's ratio, m23's ratio lead over B3-behaviour}: full = the full-pool
route-level point, control = the median over controls, single = the median over single-seed sub-pools (for the lead,
the median of the per-sub-pool lead). Total change T = full − single = **size part** (full − control) + **copy part**
(control − single). Copy share = copy part / T.

- **R3**, per pool and Q: *no reading* if |T| < 0.10 in ratio units; otherwise copy share ≥ 0.50 "seed copies carry
  most of it", 0.25 to 0.50 "seed copies carry part of it", below 0.25 (negative included) "pool size carries it".
- Clear for a Q when both pools give the same label and neither is *no reading*.

## Reproduction gates (before anything is written)

`run.py` asserts all of these, to 1e-9 unless stated, and writes nothing if one fails:

1. **Identity path.** The route cell's per-draw scores equal `score_views.pooled_row` for every row on both pools
   (difference 0).
2. **H21b route level.** The seven rows' scores, the floor and the units equal `results/h21/top10-secondary/top10.json`
   (`h21b`); m23's, m40's and both logs' ratio summaries and the floor summary equal
   `results/h21/floor-ratio-ci/ratios.json` (`h21b`).
3. **Three-seed route level (D27).** The seven rows' scores, the floor and the units equal `results/h27/read3.json`;
   the four rows' ratio summaries and the floor summary equal D27's `results.json` `A.three_seed`, and each of the four
   rows' paired gap against H21b equals `A.rows.<row>.three_minus_h21b`.
4. **seed-repeat-inflation, H21b.** For its six rows: pair-any equals `seed-repeat.json` `pools.h21b.scoring.pair` and
   scenario-any equals `...scoring.scenario` (failing items, unit items, floor best size and value, floor bootstrap
   summary, every row's score and ratio summary, m23 minus both logs).
5. **seed-repeat-inflation single seeds.** On H21b, the 200 single-seed sub-pools' floors and the six rows' ratios
   equal `seed-repeat.json` `single_seed_check.single_seed.draws`.
6. **D26.** On both pools, scenario-any and scenario-majority scores of m23, m40, j09 and both logs, their unit item
   counts, and each row's minus-m23 point and interval equal D26's `results.json`
   (`pools.<pool>.cells.primary.rank_averaged.<any|majority>`), to 1e-12 (D26 compared exactly).

## Findings line

One source-tagged bullet goes to `research/findings.md` only if at least one of Part 1, R2-carrier (either pool),
R2-gap or R3 (either Q) is clear, and it states only the clear readings. Otherwise nothing is added.

## Limits stated in advance

- Post hoc: every outcome on both pools was known, and D26's collapsed three-seed scores were seen (disclosure).
- H21b is the pool m23 was selected on, so its numbers are in-sample.
- Stored axes were fit on all seeds; collapsing or restricting them is a rescore, not what a method fit on one seed per
  pair would give.
- Unit sets differ (H21b six, three-seed H27 five), and three-seed H27's seeds 28 and 29 drove on A5000 GPUs; the
  paired gap compares pools that differ in both.
- The fixed-axes percentile intervals were biased low on both pools (D27, floor-ratio-ci), and the bias grows after a
  collapse. They are descriptive, without multiplicity correction, and no reading rests on them except R2-gap's label,
  which is a description of spread.
- The failing-matched control matches failing routes, not total routes or pairs; both are printed.

## Outputs

`run.py`, `results.json`, `run.log`, `report.md` in this folder; `tests/test_h27_three_seed_seed_repeat.py` (the
co-occurrence rate, the random reference, the majority failing set, the exact split, the matched control and the
reading rules, on hand-made data).

    export OMP_NUM_THREADS=3 MKL_NUM_THREADS=3 OPENBLAS_NUM_THREADS=3 VECLIB_MAXIMUM_THREADS=3 PYTHONPATH=src
    /opt/miniconda3/bin/python results/h21/h27-three-seed-seed-repeat/run.py > results/h21/h27-three-seed-seed-repeat/run.log
