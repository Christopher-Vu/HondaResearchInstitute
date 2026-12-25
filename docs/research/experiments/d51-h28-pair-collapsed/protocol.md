# D51: does H28's caption row move against its rivals when a pair's seed copies count once? (protocol)

**Post hoc, descriptive. It cannot change H28's locked `not_shown`.** Written 2026-12-25 by laptop worker
20261225-113606-28430 (standing backlog item 4) and committed alone, before `run.py` exists and before any
pair-collapsed score of any H28 row is computed. It rescores stored groups only: nothing is refit, no row is added,
chosen or tuned, and `VARIANTS.md` does not change. It cannot change H28's locked `not_shown` (protocol 7c8b2b77,
result 6bbb8252), any locked secondary reading, any stored group or any bar. Dev data only; nothing reads
`gaps/sealed/` or any UniAD file. No file of H28, D26, D46, D48 or D50 is edited.

## Question

H28's locked read is caption minus B3-behaviour on the five-seed pool P5, +0.0208 [-0.0270, 0.0618], `not_shown`.
The scorer counts each failing route once, so a Fail2Drive pair that fails on all five seeds counts five times in a
unit, and a group that holds one copy of it can match only one fifth of it. The pair-collapsed rescore (D26,
`results/h21/pair-collapsed-rescore/`) asked this for the search rows on H21b and the three-seed H27 pool. D51 asks
it for H28: when a pair's seed copies count once, does the caption row's position against B3-behaviour (the locked
rival), B3-infraction and m23 change?

m23's P5 groups are local (`results/savio/f2d-h27/axes-s27-31all/m23.json`, the file H28's `read.py` scored), so
m23 is included.

## Already known (read before this was written)

- `results/h28/read-s27-31.json`: every row's route-level point score on P5, the seven primary units, and caption
  minus B3-behaviour +0.020800 [-0.027037, 0.061781], B3-infraction -0.000169 [-0.038432, 0.036076], m23 -0.048287
  [-0.108415, 0.021495]. `results/h28/report.md`, `check.md`.
- D46 (CustomObstacles carries the lead), D47, D48 (the lead is `not_shown` under four interval methods; top-10 puts it
  above 0, +0.106 [0.033, 0.174]), D49 (the caption row ties B3-infraction through CustomObstacles and trails m23
  through PedestriansOnRoad).
- **D50** (`results/h21/d50-h28-pair-influence/report.md`): FullyBlocked has 17 failing slice routes on P5 from 4
  pairs (`f2d-30` 2, `f2d-31`, `f2d-32`, `f2d-33` 5 each); CustomObstacles has 44 from 10 pairs. B3-behaviour's 10
  stored groups have 288, 27, 26, 1, 240, 46, 2, 1, 1 and 137 routes, and groups 4, 8 and 9 are single routes of
  `f2d-30`, `f2d-57` and `f2d-28`. Removing `f2d-31`, `f2d-32` and `f2d-33` turns the lead to -0.034, mostly because
  B3-behaviour's one-route `f2d-30` group then matches half of what is left of FullyBlocked. So collapsing is expected
  to move FullyBlocked, where one-route groups and few pairs meet; the direction is not computed here.
- D26's protocol, code, report and numbers on H21b and H27 (m23 first in its primary cell; no clear answer across
  cells).
- **Not seen:** any pair-collapsed score, item count or interval of any row on P5.

## Pool, rows, units (H28's, unchanged)

| Item | Value |
|---|---|
| Pool | P5, seeds 27 to 31: `results/savio/f2d-h27/res-s27-31all/` (963 scored routes, 315 failing, 100 pairs), loaded exactly as H28's `read.py` loads it, through D46's `load` (failing routes without frames dropped; none are) |
| Units | the seven primary units of `read-s27-31.json`, fixed: F2D_Animals, BadParking, CustomObstacles, FullyBlocked, PedestrianCrowd, PedestriansOnRoad, RightConstruction. The unit list is not recomputed after collapsing (D26's rule) |
| Rows | H28's eight read rows: the caption row (round 1, locked groups, `results/h28/axes-s27-31.json`, 6 grouping runs), m23, m40, j09, B3-behaviour, B3-infraction, query-mean, img-mean-allseq (`results/savio/f2d-h27/axes-s27-31all/`) |
| Contrasts | caption minus **B3-behaviour** (primary, H28's number), caption minus B3-infraction, caption minus m23 |
| Row score | per draw, the median over a row's runs of the run's mean over units (`score_views.model_row_scores`); one run for every row but the caption |
| Pair key | manifest `pair` with any `-sNN` stripped (prereg A1, `score_views.pair_key`) |

Loading and units come from H28's `read.py` through D46's and D48's `run.py`; the collapse code is D26's `run.py`
(`items_of`, `collapse`, `item_weights`, `collapsed_axes`, `score_rule`), imported, not rewritten.

## Collapse (D26's rule, unchanged)

Taken from `results/h21/pair-collapsed-rescore/protocol.md` lines 57 to 74 ("Collapse (fixed now)", committed in
ba06cd40). An **item** is (pair key, role), role being `pilot_slice` or `pilot_neighbourhood`, so the seed copies of
one route merge and a pair's slice and twin routes stay apart. On P5 an item has at most 5 scored copies, one per seed.

- **Any-copy rule: primary.** An item fails a unit when any of its scored copies is a failing slice route of that
  unit; an item belongs to a group when any of its scored copies is in the group.
- **Majority rule: secondary.** Strictly more than half of the item's scored copies (5 copies: 3; 4: 3; 3: 2; 2: 2;
  1: 1), for both the unit and the group.
- **Role-merged rule: secondary, descriptive.** Item = pair key alone, any-copy rule.

Each stored group is mapped to items in stored order, empty groups are dropped, and the first 10 distinct collapsed
groups are kept (prereg A2), per run, as D26 does. The **route level** is the same code with the identity key (each
route its own item).

## Metric and intervals

- **Primary metric:** the locked rank-averaged best match over k = 1..10. **Secondary:** top-10 best match.
  `jaccard(empty, empty) = 0`.
- **Draws:** `score_views.build_pool({"h28": model}, 2000, seed=0)`, the weights H28's read used. Each item carries
  its pair's draw weight (all copies of one pair share it; D26's `item_weights` asserts this). Groups and units are
  held fixed across draws. Route and pair level use the same draws, so their difference is paired.
- For each rule, metric and contrast: the point and the 95% percentile interval over draws 1 to 2,000
  (`score_views.contrast`), at route level and at pair level, and the change (pair-level contrast minus route-level
  contrast) with its own interval over the same draws.

## Gate (run.py writes nothing if it fails)

1. **H28's number.** The route-level caption minus B3-behaviour (rank-averaged) must equal `read-s27-31.json`
   `caption_minus.B3_behaviour.delta` (+0.020800) to **0.0001**. Else the run stops and the report says so.
2. Through the same code at route level: every row's rank-averaged and top-10 score equals `read-s27-31.json`
   `rows[...]` to 1e-9, and the three contrasts' points and interval ends equal `caption_minus[...]` to 1e-9.
3. The identity key through D26's collapse code equals D48's `unit_scores` (H28's scorer) for every row, run,
   unit, metric and draw, exactly.
4. Layout: 100 pair keys, 963 scored routes, 315 failing; no stored group without a scored route.

## Description scale (fixed now, before any number)

For each contrast, with the route-level and the pair-level cell of one rule and metric:

- **Side word** at each level: "above 0" if the interval's lower end is above 0, "below 0" if its upper end is below
  0, else "includes 0".
- **Description of the contrast:**
  - **"position kept"**: the same side word at both levels and the same sign of the point;
  - **"sign flips"**: the same side word, but the point changes sign (zero counts as its own sign);
  - **"side changes"**: the side word changes.
- **Size of the move**, descriptive: the change in the point divided by h, half the width of the route-level
  interval of that contrast (for B3-behaviour, 0.0444 at route level, rank-averaged).
- **Headline for the cell:** "position kept" if all three contrasts are "position kept"; "side changes" if any one
  is "side changes"; else "sign flips". **The answer is the headline of the primary cell** (any-copy, rank-averaged).
  The other five cells (majority and role-merged on rank-averaged; all three rules on top-10) get the same scale. If
  any of them has a different headline from the primary cell, the report names it right after the answer.
- **Order:** Kendall's tau-b (`scipy.stats.kendalltau`) between the eight rows' route-level and pair-level scores
  in each cell, banded as D26: tau >= 0.8 "order kept", 0.5 <= tau < 0.8 "order partly changed", tau < 0.5 "order
  changed". The caption row's rank among the eight (1 = highest; ties within 1e-12 share the lower rank number) at
  each level. Descriptive: tau over the four rows of the question alone.
- **Per unit:** each row's per-unit score at both levels (the caption's is D46's median-run split, whose mean over
  units equals the row score), each unit's term in each contrast at both levels (per-unit difference divided by 7),
  and the failing slice routes and items per unit. FullyBlocked and CustomObstacles are named in the plain reading,
  because D50 and D46 point there.

## Plain reading against D50 (what the report must say)

Whether the any-copy rule gives B3-behaviour's one-route `f2d-30` group a whole FullyBlocked item, how FullyBlocked's
term in caption minus B3-behaviour moves, and whether the change in the lead comes from FullyBlocked, CustomObstacles
or elsewhere. Every claim there is read from `results.json`.

## Test

`tests/test_d51_h28_pair_collapsed.py`: the gate passes (the route-level lead is +0.0208 to 1e-4), and one collapsed
unit, FullyBlocked under the any-copy rule, is recomputed by hand from plain sets: its failing items, and
B3-behaviour's and each caption run's rank-averaged score on it from `score_views.rank_averaged_best_match`, against
`run.py`'s point values, to 1e-12.

## Limits known in advance

- Post hoc: H28's read, D46 to D50 and D26 were known first, and D50 points at FullyBlocked.
- The groups were made from routes; collapsing them is a rescore, not what a method fit on pairs would give.
- Collapsing shrinks every unit to its pairs (FullyBlocked to 4 items at most), so one item moves a per-unit
  Jaccard in large steps.
- Under the any-copy rule a group that holds one copy of a pair gets the whole pair; the majority rule is the check
  on that, and it can empty a group.
- Kendall's tau over eight rows moves in steps of 1/28 pairs; the per-contrast descriptions carry the question.
- One model, one pool, one description round. Nothing is corrected for multiplicity.

## Cost and files

Laptop CPU, about a minute (estimate). Code `results/h21/d51-h28-pair-collapsed/run.py`, outputs `results.json`,
`run.log`, report `report.md`; test `tests/test_d51_h28_pair_collapsed.py`.

    PYTHONPATH=src /opt/miniconda3/bin/python results/h21/d51-h28-pair-collapsed/run.py > results/h21/d51-h28-pair-collapsed/run.log

The report proposes, and does not apply, one line for `research/findings.md` and one for Appendix E of
`docs/mock-paper/neurips/`.
