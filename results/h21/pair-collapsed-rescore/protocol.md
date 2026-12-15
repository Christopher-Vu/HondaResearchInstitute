# Pair-collapsed rescore: how do the main rows rank when a pair's seed copies count once? (protocol)

**Post hoc, descriptive, protocol first.** Written 2026-12-14 by laptop worker 20261215-000000-d26 (task D26,
robustness) and committed before `run.py` exists and before any number governed here is computed. The method search is
stopped (`4a09287`): no new method is scored, nothing is refit, `VARIANTS.md` is unchanged. Stored axes only. Dev data
only; nothing reads `gaps/sealed/` or any UniAD file. H27 is only rescored with stored axes, never used to choose
anything.

## Question

The scorer counts each failing route separately, so the three seed copies of one Fail2Drive pair are three failing
routes. A group made of copies of one pair can then carry a unit: m15's 4-route PedestriansOnRoad group (three copies
of `f2d-86` plus one `f2d-88` route) sets m23's top-10 score on that unit
(`results/h21/method-search-synthesis-20261214/report.md`, `results/h21/failure-type-null-pairs/report.md`). Question:
how do the main comparison rows rank, and which of them separate from m23, when every unit and every axis counts each
pair once?

## What was seen before this protocol (disclosure)

- The synthesis report, D22's protocol and report, `seed-repeat-inflation/protocol.md` and the head of its report, the
  j193 `commands.sh`, `report-j193.json` and `rankavg-j193-vs-m23.json`, `read3.json`'s keys and scores,
  D21's and D23's `results.json` heads, `h21b/report-{m23,m40,j09}.json` top-10 values, and `research/findings.md`.
- **A pair-level number was already seen.** `seed-repeat-inflation` scored distinct pairs (seed copies and the slice
  and twin routes of a pair merged) on the prereg primary units, rank-averaged only: m23 0.190 to 0.193 on H21b, plus
  floors and ratios for m23, m40, B3-behaviour, B3-infraction, query-mean and img-mean-allseq, on H21b and the
  two-seed H27 pool. It did not score the reports' three units, top-10, j09, m15-source, route-L8, any j-row, the
  three-seed H27 pool, or any interval against m23. Nothing else at pair level had been seen.
- File inventory (no score): j123 to j194 hold stored row axes for 27 rows (list below); j168 and j178 hold none.
  Every copy of m23, B3-behaviour, B3-infraction, m15-source and route-L8 under `results/h21/j1*/axes/` is
  byte-identical to `results/h21/h21b/axes/`.

## Pools

| Pool | Routes | Axes |
|---|---|---|
| H21b, SimLingo seeds 24-26 | `results/h21/h21b/manifest.json`, `routes.jsonl` (593 scored, 174 failing) | `results/h21/h21b/axes/`; j-rows from `results/h21/jNNN/axes/jNNN.json` |
| H27 three-seed, seeds 27-29 | `results/savio/f2d-h27/res3/manifest.json`, `routes.jsonl` (589 scored, 188 failing) | `results/h27/axes3/` |

Loaded with `score_views.load_model`. Pair key: the manifest `pair` with any `-sNN` suffix stripped
(`score_views.pair_key`, prereg A1).

## Rows

- **Main rows, both pools:** m23, m40, j09, m15-source, route-L8, B3-behaviour, B3-infraction.
- **j-rows, H21b only** (every scored row since j123 with stored axes; no H27 axes exist for them): j123, j124,
  j128, j129, j133, j134, j138, j139, j143, j144, j145, j148, j149, j153, j154, j158, j159, j163, j164, j173, j174,
  j183, j184, j188, j189, j193, j194. The `-source` files beside them are ingredients, not rows.

## Units

- **Reports' units (primary):** F2D_CustomObstacles, F2D_Wall, F2D_PedestriansOnRoad, the `named` set every j-row's
  `rankavg-*-vs-m23.json` and the synthesis use. That is where the rows were compared with m23 and where the
  `f2d-86` group sits.
- **Prereg primary units (secondary):** `units_rule` admitted minus Wall, computed on each pool at route level as
  recorded (H21b 6 units, H27 5). The unit list is not recomputed after collapsing.

## Collapse (fixed now)

An **item** is (pair key, role), role being `pilot_slice` or `pilot_neighbourhood`. So the seed copies of one route of
a pair merge into one item, and a pair's slice and twin routes stay apart, as they are at route level (units hold
only slice routes; a twin route in an axis enlarges its union and never matches). This is the smallest change that
counts each seed copy once.

- **Any-copy rule (primary).** An item fails a unit when any of its scored copies is a failing slice route of that
  unit. An item belongs to an axis when any of its scored copies is in the axis.
- **Majority rule (secondary).** An item fails a unit when strictly more than half of its scored copies are failing
  slice routes of that unit; it belongs to an axis when strictly more than half of its scored copies are in the axis.
  (With 3 scored copies, 2 are needed; with 2, both; with 1, that one.)
- **Role-merged rule (secondary, descriptive).** Item = pair key alone, any-copy rule: `seed-repeat-inflation`'s
  distinct-pair key. A twin route in an axis then counts as its pair.

Each stored axis is mapped to items in stored order (routes outside the scored pool dropped first), empty axes are
dropped, and `score_views.first_distinct` keeps the first 10 distinct collapsed axes (prereg A2), as at route level.

## Scores and intervals

- Metric: `score_views.run_unit_scores` on item membership matrices: rank-averaged best match (RA, primary) and
  top-10 best match (T10), fixed mean over the unit set. `jaccard(empty, empty) = 0`.
- Weights: `score_views.build_pool({pool: model}, 2000, seed=0)` per pool, as in the committed `rankavg-*.json`
  files. Each item carries its pair's draw weight (all copies of one pair share it; `run.py` asserts this). Axes and
  units are held fixed across draws.
- For every row, unit set, metric and rule: the point score, the rank among the pool's rows (1 = highest; ties share
  the lower rank number), and row minus m23 with its 95% percentile interval over draws 1-2,000. Label:
  **"above m23"** if the interval's lower end is above 0, **"below m23"** if its upper end is below 0, else
  **"not separated"**. The same at route level, from the same code with the identity key.
- Descriptive: per-unit scores for m23, m15-source and the rows ranked first at either level; the PedestriansOnRoad
  item counts.

## Reproduction gate (before anything is written)

`run.py` writes nothing unless all of these hold:

1. The identity key (each route its own item) through the collapse code equals `score_views.pooled_row` for every row,
   unit set, metric and draw, exactly (difference 0).
2. H21b, route level, exactly equal to committed values: every j-row's and m23's, B3-behaviour's and
   B3-infraction's RA and T10 under `named`, `primary` and `all_rule` in each `results/h21/jNNN/rankavg-<row>-vs-m23.json`,
   and the `minus_m23` RA delta and interval there; m23, m40 and j09 named T10 equal `mean_best` in
   `results/h21/h21b/report-{m23,m40,j09}.json`; the prereg primary unit list equals those files'.
3. H27 three-seed, route level, exactly equal: m23, m40, j09, B3-behaviour and B3-infraction RA and T10 and the unit
   list in `results/h27/read3.json`; m15-source's RA and T10 (`S_src`) in `results/h21/h27-m15-vs-m23/results.json`;
   D23's m15-source minus m23 RA point and interval at bootstrap seed 0 in `results/h21/h27-m15-vs-m23-ci/results.json`.
4. Rows with no committed route-level value on a pool (H21b: m15-source, route-L8, and m40's and j09's RA; H27:
   route-L8, and every row on the reports' units) are listed as such; they are scored by the same code that passed
   1-3.

## Locked reading (fixed before any number)

**Primary cell:** H21b, reports' units, RA, any-copy rule. In every cell the same three readings are made:

- **Top.** "m23 first" if no row's pair-level point minus m23 is above 1e-12 (a row equal to m23, such as a
  reordering with the same top-10, is a tie, not a pass); "m23 passed, not shown" if some row's point is above but
  none is "above m23"; "m23 passed" if some row is "above m23".
- **Order.** Kendall's tau-b (`scipy.stats.kendalltau`) between route-level and pair-level scores over the pool's rows.
  tau ≥ 0.8 "order kept"; 0.5 ≤ tau < 0.8 "order partly changed"; tau < 0.5 "order changed".
- **Separations.** The rows whose label against m23 changes between route and pair level, listed.

**Clear answer** if the primary cell's Top reading and Order band are the same in the three H21b robustness cells:
(reports' units, T10, any-copy), (reports' units, RA, majority), (prereg primary units, RA, any-copy). Otherwise "no
clear answer", and the report names the cell that disagrees. The H27 cells (7 rows) are read with the same rules,
descriptively, and do not enter "clear"; if H27's primary-cell Top reading differs from H21b's, the report says so
first. The role-merged rule and every other cell are descriptive.

One sentence goes to `research/findings.md` only if the answer is clear.

## Checks

- Gates 1-4 above.
- `test_run.py`: collapse rules on a synthetic pool (any-copy, majority, role-merged), the identity key, weight
  sharing within a pair, and the Top/Order rules on hand-made inputs.
- A second run gives a byte-identical `results.json`.

## Limits stated in advance

- H21b is the pool every row was selected on, so every H21b number is in-sample; H27 holds only 7 rows.
- The axes were fit on routes; collapsing them is a rescore, not what a method fit on items would give.
- Collapsing shrinks the units (PedestriansOnRoad's 9 failing routes come from 4 pairs on H21b), so one item weighs
  more and per-unit scores move in larger steps.
- Under the any-copy rule an axis that holds one copy of a pair gets the whole pair, so an axis can match a unit
  through a copy it does not hold. The majority rule is the check on that.
- Kendall's tau over 34 rows, many of them near-copies of m23, is dominated by the j-rows; the per-row labels carry
  the m23-specific part.
