# Per-unit decomposition of H27's m23 drop (protocol)

**Post hoc, exploratory, descriptive.** Committed before any number below is computed. It changes no locked
reading: H27 stays `no_conclusion` (`results/h27/report.md`) and nothing here selects a method or makes a claim about
H27 beyond that read. Dev data only; nothing reads `gaps/sealed/` or any UniAD file.

## Question

m23's ratio to the random-group floor is 2.11 on H21b (SimLingo seeds 24 to 26) and 1.27 on H27 (fresh seeds 27
and 28). Which units (Fail2Drive types) carry that drop, and how much of it is explained by pool size (H27 holds
fewer routes than H21b) as against a change in each unit's best-matching axis?

## Inputs (all committed or already local)

| Pool | Routes and outcomes | Axes |
|---|---|---|
| H21b | `results/h21/h21b/manifest.json`, `routes.jsonl` | `results/h21/h21b/axes/{m23,m40,b3_behaviour,b3_infraction}.json` |
| H27 | `results/h27/manifest.json`, `routes.jsonl` | `results/h27/axes/` (same stems) |
| H21b at 67 pairs | the ten `n67-d*` draws of `results/h21/pool-size/draws.json` | refit per draw, see below |

Rows: m23, m40, B3-behaviour, B3-infraction. Resampling is on the manifest pair with any `-sNN` suffix stripped
(prereg A1, `score_views.pair_key`).

## What is computed

All scoring uses the existing functions, not a re-implementation: `score_views.py` (`load_model`, `units_rule`,
`unit_sets`, `build_pool`, `pooled_row`, `first_distinct`, `membership`, `weighted_jaccard`) and `chance.py`
(`real_pool`, `method_free_floor`, `random_floor_scores`), with 2,000 draws and seed 0 as in every recorded floor.

1. **Unit score.** For each row and each unit, the rank-averaged best match (`pooled_row`'s `per_unit`, draw 0)
   and the top-10 best match. Units described: the primary units of either pool, the sprint's named gaps
   (CustomObstacles, Wall, PedestriansOnRoad) and the sprint's decoys (Animals, ConstructionPermutations,
   ImageOnObject, ObscuredStop, PassableObstacles, RightOfWay). Only the primary units enter row totals; the rest are
   described with their failing-slice counts.
2. **Share of the row score.** Unit score divided by the sum of unit scores over the pool's primary units.
3. **Per-unit floor.** `random_floor_scores` on that unit alone at the pool's joint best size (the size
   `method_free_floor` picks on the primary units), same draws and seed. Because the random axes depend only on the
   failing pool size and the seed, the mean over units of these equals the joint floor; this is asserted. Beside it,
   `method_free_floor` on the unit alone (its own best size), descriptive. Unit ratio = unit score / unit floor at
   the joint size.
4. **Best-matching axis.** Per unit, among the row's first 10 distinct axes: the top-10 best Jaccard, the rank (1 to
   10) of the first axis that reaches it, that axis's size, the unit's failing-slice size and their overlap. The
   rank-averaged score factors exactly as top-10 best × timing, where timing = rank-averaged / top-10 (1 when the
   best axis is first, lower when it comes later).
5. **Decomposition of the ratio change** R27 − R21, with R = S / F (score over joint floor), in this fixed order:
   - floor term: S27 / F27 − S27 / F21;
   - score term: (S27 − S21) / F21, split exactly into
     - one term per common unit C (primary on both pools): (u27 − u21) / (|C| · F21);
     - one term per unit primary on only one pool: (u − S_C) / (n · F21), with sign + for H27-only units and − for
       H21b-only units, where S_C is that pool's mean over common units and n its number of primary units.
   The terms sum to R27 − R21; this is asserted to 1e-9. Each common unit's term is further split into a level part
   (T27 − T21) · e21 and a timing part T27 · (e27 − e21), with T the top-10 best and e the timing factor.
6. **Matched pool size.** The pool-size draws stored only row ratios, not per-unit numbers or axes. So the ten
   `n67-d*` draws are **recomputed, not redrawn**: the same pair sets, from `pool-size/run.py`'s own plan (rng seed
   0, sizes 34, 50, 67, ten each, in that order), refit with its own `one_draw` (unchanged `axes.sh` and `read.py`).
   Gate: every recomputed draw must reproduce its stored floor, units and the four rows' ratios to 1e-9; if any
   draw fails, the matched-size numbers are not reported. The 67-pair draws are the match because H27's report uses
   them (397 routes and a median of 115.5 failing, against H27's 393 and 126). On each draw, items 1 to 4 are
   computed for every described unit; per-unit values at matched size are the median over the ten draws (and the
   number of draws in which the unit is admitted).

## Reproduction gate

Before anything is written, `run.py` asserts to 1e-9: the primary units and the four rows' rank-averaged scores on
H21b (`rescore-final/h21b-check/score-seed0.json`) and H27 (`results/h27/read.json`), both joint floors (H21b
`chance-floor/chance.json`, H27 `read.json`), and that each row's mean over primary units of its per-unit scores
equals its row score.

## How it will be read

Descriptive only. For each row:

- **Pool-size share** = (median R at 67 pairs − R21) / (R27 − R21). Per common unit, the same with u in place of R.
- **One unit carries the drop** when a single term of item 5 is at least half of R27 − R21 (same sign) and no
  other single term is as large. **The unit-set change carries it** when the H21b-only and H27-only terms together
  are at least half. Otherwise the drop is **spread**. The floor term is named separately; it is not a unit.
- **Best-axis change vs pool size**, per common unit: if H27's unit score lies inside the range of that unit's
  scores over the ten 67-pair draws, the unit's H27 value is within the matched-size spread; if below it, the
  difference is reported with its level and timing parts.

## What this cannot show

- Ten in-sample draws give a range, not an interval; the 67-pair draws are subsets of the pool m23 was selected on.
- Units are admitted per pool, so the unit-set term is part of the drop by construction of the scoring rule.
- A per-unit floor at the joint size is the floor's share, not a test of that unit; no per-unit p-values are made.
- Nothing here separates selection from the model change; H27's locked read stands.

## Outputs

`run.py`, `decomp.json` (every number), `report.md`. Tests for new code in `tests/test_h27_unit_decomp.py`.
