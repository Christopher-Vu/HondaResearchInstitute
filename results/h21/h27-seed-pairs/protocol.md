# H27 seed pairs: is m23's rise a seed-29 effect or a pool-size effect? (protocol)

**Post hoc, descriptive.** Written 2026-12-12 before `run.py` exists and before any number for the pools 27 + 29 or
28 + 29 exists. Standing backlog item 4 (robustness analysis D15). A rescore and refit of frozen rows on existing
fresh-seed data: no method is chosen, changed or tuned, `VARIANTS.md` does not change, and H27's locked decision stays
`no_conclusion`. Nothing here can change it.

## What was already seen

Both H27 reads: m23's ratio to the random-group floor is 1.27 on seeds 27 + 28 (`results/h27/read.json`) and 2.78 on
seeds 27 + 28 + 29 (`results/h27/read3.json`). The fixed-units rescore (`results/h27/fixed-units/report.md`) gave both
pools on three unit sets, as points only. `results/h21/floor-ratio-ci/` gave the 27 + 28 pool's bootstrap intervals.
Before writing this I read the H27 manifests and routes to find which route belongs to which seed, and checked that
the 27 + 28 rows of `pooled3/` equal `pooled/` (same routes in the same order; `ego_speed` and `step` differ only by
NaN padding past the shorter pool's last step). No score, floor or ratio was computed for any pool.

## Question

m23's ratio rose from 1.27 (two seeds) to 2.78 (three seeds). The rise comes with seed 29, with a third seed per pair
("pool size" here means seeds per pair: about 393 routes against 589), or with both. Scoring every two-seed subset of
the three fresh seeds separates the two: seed 29 appears in two of the three two-seed pools, and none of them is
larger than 27 + 28.

## Pools

All four pools are cut from the three-seed data `results/savio/f2d-h27/res3/` (routes, manifest) and
`results/savio/f2d-h27/pooled3/` (`cache.npz`, `cache-w50.npz`).

| Pool | Seeds | Role |
|---|---|---|
| s27-28 | 27, 28 | the locked read's pool, rebuilt from the three-seed data |
| s27-29 | 27, 29 | new |
| s28-29 | 28, 29 | new |
| s27-28-29 | 27, 28, 29 | the three-seed read's pool |

- **Seed of a route.** The manifest's `seed` field. The base_id suffix `-sNN` and the first two digits of the route
  id give the same seed for all 600 manifest entries (checked); `run.py` asserts it.
- **Cut.** Routes (and cache rows) whose seed is in the pool's seeds, in the pooled order. Each route appears once;
  the cut caches' `route_id` must equal the cut routes, with no repeat.
- **Pair** = the manifest `pair` with any `-sNN` suffix stripped (`score_views.pair_key`, prereg A1). The four pools
  must hold the same 100 pairs, so a bootstrap draw gives every pool the same pair counts; `run.py` asserts it.

## Rows, units, metric, floor (the locked read's)

- **Rows:** m23, m40, B3-infraction, B3-behaviour. Each pool's rows are rebuilt on that pool's own routes by the lines
  of `docs/research/experiments/h27-fresh-seeds/axes.sh` that build them, unchanged (`floor-ratio-ci/run.py`'s
  `REFIT`, reused by import). j09, query-mean and img-mean-allseq are not built.
- **Units (primary):** `units_rule` on the pool's scored routes, admitted minus Wall, as `read.py` does. Each pool
  admits its own units, so pools can score different units.
- **Metric:** a row's rank-averaged best-match score over the units, divided by the best-size random floor
  (`chance.method_free_floor(failing gaps, 2000, seed 0)`), as `read.py` defines both.

## Intervals

`floor-ratio-ci` Part 1, unchanged:
- 2,000 pair-bootstrap draws, `score_views.build_pool(model, 2000, seed 0)`, pair key as above; draw 0 is the full
  pool and gives the point. Axes and units are held fixed inside the bootstrap.
- Floor recomputed in every draw (`floor_ratio_ci.weighted_floor`, inner seed `default_rng((1, b))`).
- Per pool and row: point, bootstrap median, 2.5th to 97.5th percentile over draws 1 to 2,000.
- **Paired differences.** Draw b gives the same pair counts in every pool, so per-draw differences of ratios are
  computed for s27-29 − s27-28, s28-29 − s27-28, s27-28-29 − s27-29, s27-28-29 − s28-29 and s27-29 − s28-29: point,
  median and 2.5th to 97.5th percentile.

## Secondary: fixed units (descriptive)

The fixed-units rescore found that the unit set alone moves m23 by up to 0.69. So every pool is also scored, with the
same intervals, on **U4**, the four units both locked reads share: BadParking, CustomObstacles, FullyBlocked,
PedestriansOnRoad. U4 holds the units still while the seeds change.

## Gates, checked before anything is read

1. **s27-28 reproduces `results/h27/read.json`:** routes 393, failing 126 and the 7 primary units exactly; floor and
   the four rows' ratios within 0.002.
2. **s27-28-29 reproduces `results/h27/read3.json`:** routes 589, failing 188 and the 5 primary units exactly; floor
   and the four ratios within 0.002.
3. **The fixed-units cells it repeats** (s27-28 and s27-28-29 on U4) match `results/h27/fixed-units/results.json`
   within 0.002.

If a gate fails, the run stops and the report gives the failure only. Whether each rebuilt row's axes equal the
committed `results/h27/axes` (s27-28) and `results/h27/axes3` (s27-28-29) is recorded, not gated.

## How it is read (fixed now)

Let M = 2.02, the midpoint of the two known m23 points (1.27 and 2.78). For a row, on primary units:

- **seed 29:** both s27-29 and s28-29 have a point ratio ≥ M, and the paired differences s27-29 − s27-28 and
  s28-29 − s27-28 both have intervals wholly above 0. Seed 29 carries the rise; two seeds are enough when one is 29.
- **pool size:** both s27-29 and s28-29 have a point ratio < M, and the paired differences s27-28-29 − s27-29 and
  s27-28-29 − s28-29 both have intervals wholly above 0. Every two-seed pool is low; the third seed per pair carries
  the rise, whichever seed it is.
- **both:** s27-29 and s28-29 are each above s27-28 (both paired intervals above 0) and each below s27-28-29 (both
  paired intervals above 0). Part with seed 29, part with the third seed.
- **not seed 29 alone:** one of s27-29 and s28-29 has a point ≥ M and the other < M. The two pools with seed 29
  disagree, so seed 29 is not the whole story (seed 27 or 28 matters too, or noise).
- **no clear answer:** anything else.

The rules are applied in the order listed; the first that holds is the reading. m23 is the question. m40,
B3-infraction and B3-behaviour get the same reading as controls: if B3-infraction (fixed rule, no fitting, no search)
reads the same as m23, the pattern is a property of the seeds' outcomes, not of m23. The U4 cells get the same
reading; if the U4 reading for m23 differs from the primary one, the report says the answer depends on the units.

**Clear** means m23's primary reading is seed 29, pool size or both, and its U4 reading is the same. Only then does
`research/findings.md` item 5 get a sentence.

## Limits, known now

- Three two-seed pools, and each two of them share a seed, so they are not independent. One model (SimLingo), one
  route set. Seed 28 drove on A5000s, seeds 27 and 29 on A40s, so seed 28 and GPU type cannot be told apart.
- Seed 29's outcomes and the three-seed read are known; this is post hoc.
- Axes are held fixed inside the bootstrap, so the intervals omit fit noise, and `floor-ratio-ci` found these
  percentile intervals biased low (medians below points). The paired differences share the draws, which should
  cancel part of that bias, but this is not checked.
- Pools admit their own units, so a primary-unit difference mixes seeds and units; U4 is the check.
- Descriptive only: no multiplicity correction and no claim rides on these intervals.

## Outputs

`run.py`, `test_run.py`, `results.json`, `run.log`, `report.md`. Command:

    PYTHONPATH=src /opt/miniconda3/bin/python results/h21/h27-seed-pairs/run.py

## Amendment 2026-12-12, before any new-pool number

The reading rules are checked with **both** first, then seed 29, pool size, not seed 29 alone and no clear answer.
`test_run.py` showed that in the listed order a pattern meeting both's four paired conditions, with points below M,
reads "pool size" and hides the seed-29 part; with points at or above M it reads "seed 29" and hides the pool-size
part. "Both" is the most specific pattern, so it goes first. Nothing else changes. This amendment is committed before
`run.py` has run on any pool.

## Amendment 2026-12-12 (2), after a stopped run, before any interval

**What happened.** The first run of `run.py` passed both gates and printed each pool's point ratios, then stopped at
the pair check: the four pools do not hold the same pairs. No interval, paired difference or reading was computed.
The printed points are not used below; this amendment fixes only how draws are paired, and the rule would be the
same whatever those points were.

**Why the pairs differ.** Pair f2d-59 (slice 2x01059, NormalVehicleTakingPriority on F2D_RightOfWay, and its
neighbourhood twin 2x00059) has no outcome on seed 28 or seed 29: all four routes are startup crashes, counted among
the lost routes in `results/h27/report.md`. Seed 27 scored both. So s28-29 holds 99 pairs, and s27-28, s27-29 and
s27-28-29 hold the same 100. No other pair is missing from any pool. This was read from `res3/manifest.json` and
`res3/routes.jsonl` only; no score was computed for it.

**What changes.**

1. **Per-pool cells** (point, median, interval of each row's ratio and of the floor): each pool is drawn on its own
   pairs, as `build_pool` already does, so s28-29 is drawn on its 99. Nothing changes for the cells or the gates.
2. **Paired differences** A − B are drawn on the pairs both pools hold. Both pools are cut to those pairs (the routes
   of any other pair are dropped) and each cut pool goes through the same `bootstrap` (2,000 draws, seed 0). Two
   cut pools hold the same sorted pair list, so every draw gives them the same pair counts; `run.py` asserts that
   the two cut pools hold the same pairs. Units and axes are those of the full pool's cell: the cut pool does not
   re-admit units and is not refit, so a difference compares the same rows on the same units, without the dropped
   pair. Point = the draw-0 difference of the cut pools; median and 2.5th to 97.5th percentile over draws 1 to
   2,000, as before.
   - The differences among s27-28, s27-29 and s27-28-29 drop nothing, so they use exactly the per-pool draws, as
     the protocol said.
   - The three differences with s28-29 (s28-29 − s27-28, s27-28-29 − s28-29, s27-29 − s28-29) are on 99 pairs: the
     other pool loses f2d-59's two seed-27 routes, so its ratio inside the difference can differ slightly from its
     own cell's point. The report gives both and the size of the gap.
3. **Reading rules:** unchanged, in the first amendment's order. The comparisons with M use each pool's own cell
   point; the paired conditions use the shared-pair intervals.

**Rejected:** drawing every pool on the 100-pair union, with f2d-59 empty in s28-29. It keeps one draw set, but
s28-29's effective number of pairs would then vary from draw to draw, so it would not be a bootstrap of s28-29's own
data. This amendment is committed before `run.py` is rerun.
