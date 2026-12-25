# D49: which units and seeds make H28's caption row tie B3-infraction and trail m23? (protocol)

**Post hoc, descriptive.** Drafted 2026-12-24 15:24 to 15:32 PT by a session that a usage limit stopped; reviewed, its
figures rechecked and committed by the restart at 20:10 PT. Both were after H28's locked read, D45, D46, D47, D48 and code
audit r38 were known, and before any D49 code or number exists. Standing backlog item 4. It is a rescore of stored groups, not a try: no method is
chosen, tuned or ranked, and the `VARIANTS.md` count does not change. **It cannot change H28's locked `not_shown`** (protocol
7c8b2b77, result 6bbb8252), any locked secondary reading, D46's readings, any stored group or any bar. Dev data only; nothing
reads `gaps/sealed/` or any UniAD file. H28's and D46's files are not edited.

## Why

H28's report gives two contrasts beside its locked one, on the primary pool P5: caption minus B3-infraction 0.000 [-0.038,
0.036] and caption minus m23 -0.048 [-0.108, 0.021]. D46 split caption minus B3-behaviour by seed and by unit and found that one
unit, CustomObstacles, carries it on all three fresh pools. Nobody has split the other two. D49 asks: which units and seeds make
the caption row tie B3-infraction and trail m23; is the unit that carries the B3-behaviour lead the one where B3-infraction
catches up; and is PedestriansOnRoad, which carries m23's level on every fresh pool that reads high (D45), what puts m23 ahead?

## Already known (read before this was written)

- `results/h28/read-*.json`, `caption_minus` (printed while this was written): caption minus B3-infraction is -0.0002 [-0.038,
  0.036] on P5, +0.023 [-0.049, 0.083] on P3 and +0.022 [-0.022, 0.070] on P2; caption minus m23 is -0.048 [-0.108, 0.021],
  -0.034 [-0.111, 0.053] and +0.009 [-0.061, 0.093]. So on P2 the caption row is ahead of m23 at the point. The caption row's
  per-unit medians were printed; B3-infraction's and m23's per-unit values are in the same files but were printed in neither
  session.
- D46 (`results/h21/d46-h28-seeds-units/report.md`, `results.json`): every B3-behaviour number used here. D45
  (`results/h21/unit-reliance/report.md`): m23's level without each unit, as a ratio to the random floor, on these pools
  (for example 3.14 to 1.87 without PedestriansOnRoad on P5). D47 and D48: CustomObstacles inside, and H28 by metric.
- Code audit r38 (`results/h21/code-audit-20261224-r38.md`, `score.json`): the two readings of a group on a seed subset, below,
  and B3-behaviour's leave-one-seed-out cells under both.
- **Not known:** any per-unit share of the two contrasts, any leave-one-seed-out or leave-one-unit-out value of them, and
  whether m23's or B3-infraction's groups move between the two readings on a subset.

## Pools, groups and rows

| Name | Routes | B3-behaviour, B3-infraction and m23 groups | Caption groups (round 1) | Units |
|---|---|---|---|---|
| P5 | `results/savio/f2d-h27/res-s27-31all` | `results/savio/f2d-h27/axes-s27-31all` | `results/h28/axes-s27-31.json` | 7, from `read-s27-31.json` |
| P3 | `results/savio/f2d-h27/res3` | `results/h27/axes3` | `results/h28/axes-s27-29.json` | 5, from `read-s27-29.json` |
| P2 | `results/savio/f2d-h27/res-s30-31` | `results/savio/f2d-h27/axes-s30-31` | `results/h28/axes-s30-31.json` | 5, from `read-s30-31.json` |

The groups are `b3_behaviour.json`, `b3_infraction.json` and `m23.json` in each pool's groups folder. Rows: the caption row
(median over its 6 grouping runs in every draw, as locked), B3-behaviour, B3-infraction and m23. Round 1 only: the locked
descriptions. Round 2 is not scored here.

**Contrasts.** Caption minus each rival: B3-behaviour (D46's lead, recomputed), B3-infraction and m23.

**Shared rules, all unchanged from H28's `read.py` and D46's `run.py`, whose functions are imported, not rewritten.** Failing
routes without frames (`results/h28/mapping.json`) are dropped (`d46.load`). A *subset* of a pool is its routes whose manifest
`seed` is in the subset (`d46.subset`). Units stay as on the named pool; nothing is refit or readmitted. A unit with no failing
slice route in a draw scores 0 for every row, as the scorer already does. Intervals: 2,000 draws, seed 0, one draw stream per
pool or subset built by `build_pool` on its routes, resampling Fail2Drive pairs with any `-sNN` suffix stripped (prereg A1,
`score_views.pair_key`), so a drawn pair brings all its seeds' routes; 95% percentile ends. Full-pool and scorer-reading cells
come from the scorer itself (`score_views.pooled_row` and `contrast`).

**Groups on a seed subset (Question 2 only).** Code audit r38 found that the scorer, given a subset, drops each group's routes
outside it and then takes the first 10 *distinct* groups, so a group that becomes empty or a copy of an earlier one is skipped
and later groups move up. D49 uses two readings:

- **Scorer reading (primary):** what the scorer does; the same reading as D46's numbers and as `read.py` fed the subset.
- **Keep reading (beside it):** the named pool's first 10 distinct groups (distinct as the scorer finds them on the named
  pool), each cut to the subset, none skipped even if it becomes empty or a copy (code audit r38's "keep"; a route outside the
  subset simply is not there).

Both are computed for every row in every subset cell. The keep reading is printed beside the scorer reading wherever the
point differs by more than 1e-9 or the interval word differs; elsewhere the report says it is the same. For each subset and
row the report also says whether the two readings give different groups. On a full pool the two readings are identical by
construction, so Questions 1, 3 and 4 have one reading.

## Questions

1. **Shares.** On P5, P3 and P2, for each contrast, each unit's share c_u = (caption's score on u in the median run, the mean of
   the two middle runs for 6 runs, minus the rival's score on u) / units, per draw (D46's definition and its
   `median_run_unit_scores`), so the shares add up to the contrast in every draw. Point and interval of each share. Also each
   unit's *catch-up*, the B3-behaviour share minus the B3-infraction share, which is (B3-infraction on u minus B3-behaviour on
   u) / units, with its interval; the catch-ups add up to B3-infraction minus B3-behaviour.
2. **Leave one seed out.** P5 without each of seeds 27 to 31, P3 without each of 27 to 29, and P2 without each of 30 and 31, for
   both new contrasts and, beside them, B3-behaviour's: the contrast, its interval and its change from the pool's own value,
   under both readings as above.
3. **Leave one unit out.** On P5, P3 and P2, each contrast with each unit left out, `read.py`'s own computation on the same
   draws as the full pool.
4. **Side by side.** One table per pool: for each unit, its share and word in all three contrasts, the contrast without it, and
   which carrier role it holds. Then plain words, per pool, for which units move which contrast.

## Gate

The run checks G1 to G3 before it forms, writes or prints any new number, and G4 as the shares are formed:

- **G1, H28's cells.** On each pool, caption minus B3-infraction, caption minus m23 and caption minus B3-behaviour (point and
  both ends), and the four rows' scores, equal `results/h28/read-*.json` within 1e-9 (39 values).
- **G2, D46's B3-behaviour numbers.** On each pool, each unit's B3-behaviour share (point, both ends), caption-on-unit and
  B3-behaviour-on-unit equal D46's `results.json` (`q3_units`) within 1e-9; so do each leave-one-unit-out B3-behaviour lead and
  each round 1 leave-one-seed-out B3-behaviour cell (`q1_leave_one_seed_out`).
- **G3, the keep reading.** On each full pool the keep reading gives the same per-unit scores as the scorer reading for all four
  rows (within 1e-12), and B3-behaviour's round 1 leave-one-seed-out cells under the keep reading equal code audit r38's
  `score.json` (`keep.q1`) within 1e-9.
- **G4, additivity.** For each contrast and pool, the shares add up to the scorer's contrast in every draw within 1e-10, and the
  catch-ups add up to B3-infraction minus B3-behaviour within 1e-10.

**If any check fails, the run stops.** It writes only `gate.json` with the failed check and its largest difference, and the
report states the failure and nothing else: no new number, no partial table. A tolerance is not relaxed and a check is not
rewritten in code to make it pass (D47's slip, `docs/WHAT_BROKE.md`). Fixing a failure means a new protocol commit first.

## How each outcome is described (fixed now)

- **Interval words**, for any contrast or share: *above 0* (lower end above 0), *below 0* (upper end below 0), *includes 0*. A
  ruler, not a test; no correction is made across the many intervals. A share above 0 is *for captions*, below 0 *for the
  rival*, else *neither*. Every interval end within 0.008 of 0 is named as one whose word could change under another random
  stream (D46's Monte Carlo band), except an end that is exactly 0: it is named as exactly 0 and the share of draws at 0 is
  given (code audit r38, W9: a unit none of whose pairs is drawn scores 0 for every row).
- **Carriers (Question 3).** For each contrast and pool: the *carrier for captions* is the unit whose removal lowers the contrast
  most, if any removal lowers it (D46's `carrier`); the *carrier for the rival* is the unit whose removal raises it most, if any
  removal raises it. A change of interval word on removal is named.
- **Seeds (Question 2).** For each contrast and pool, the *largest lift* (the removal that raises the contrast most) and the
  *largest drop* (lowers it most), as D46. A change of interval word on removal is named.
- **Fixed statements, each reported per pool as holds or does not hold:**
  - *T1, B3-infraction catches up where B3-behaviour trails:* the carrier of the B3-behaviour lead (D46: CustomObstacles on all
    three pools) has the largest catch-up of all units. Reported beside it: that unit's share of caption minus B3-infraction
    and its word.
  - *T2, PedestriansOnRoad puts m23 ahead:* PedestriansOnRoad is the carrier for m23 in caption minus m23, and its share of that
    contrast is the lowest of all units. Each half is reported on its own.
  - *T3, the same seeds move all three:* the largest lift and the largest drop of caption minus B3-infraction and of caption
    minus m23 are the same seeds as those of caption minus B3-behaviour. Reported per contrast and under both readings.
- **Question 4's plain words.** A unit *moves* a contrast on a pool if its share is for captions or for the rival, or it is one
  of the two carriers; the report names, per pool and contrast, every unit that moves it and how, and says which units move one
  contrast but not another.

Each statement describes arithmetic on fixed groups. It does not say why a unit or seed scores as it does: the seeds also differ
in GPU type and in lost routes, and every group was fit on the routes it scores. All rows, pools and questions are reported
whatever they show.

## What this cannot show

- Leaving a seed or a unit out is not a valid score of the caption row or its rivals; it shows dependence and nothing else.
- The pools overlap and share the same 100 pairs, so the readings are not independent results.
- Each share's interval is its own percentile range; share intervals do not add up to the contrast's interval.
- B3-infraction and m23 were never H28's locked rival; nothing here is a test of caption against them.
- The test pools and the other models are not covered: their caption groups are not on this laptop.

## Cost and files

Laptop CPU only, run under `nice`, estimated under 5 minutes (cap 40). Code `results/h21/d49-h28-other-rivals/run.py`
(imports H28's `read.py` and D46's `run.py`), output `results.json`, report `report.md`, test `test_run.py` for each new
helper. The report records this file's commit and SHA-256.
