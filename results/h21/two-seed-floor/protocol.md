# Floor-ratio intervals on H21b's two-seed pools (protocol)

**Post hoc, descriptive.** Written 2026-12-09 before any number below exists. A rescore of logged rows, not a new
try: the `VARIANTS.md` tries count does not change. Nothing here changes H27's locked `no_conclusion`, and nothing
here is to be called significant or a finding.

## Why

Review r6, concern 42 (`results/h21/review-20261209-r6.md`): m23 and m40 were frozen (tag `f2d-freeze-1`,
2026-11-16 23:03 PT) after scoring dev seed 24 only. Seeds 25 and 26 were first cached on 2026-11-19
(`docs/JOURNAL.md`). So the two-seed pool **no24** (seeds 25 + 26) lies outside the finalists' selection, while
**no25** (24 + 26) and **no26** (24 + 25) contain seed 24. `in-sample-reference.json` gives only points: m23 2.00 on
no24, 1.64 on no25, 1.86 on no26. H27 (fresh seeds 27 + 28) gave m23 1.27.

## Questions

1. With intervals, is H27's m23 ratio below what the selection-free pool no24 gives?
2. Is the gap between no24 and the two pools that contain seed 24 larger than resampling noise?

## Pools

All three are subsets of H21b (SimLingo, 100 Fail2Drive pairs, seeds 24-26), each with all 100 pairs under two
seeds, so each matches H27's shape (100 pairs, 2 seeds, 393 routes) far better than the H21b-67 draws of
`floor-ratio-ci`.

| Pool | Seeds | Contains seed 24 | Recorded routes, failing |
|---|---|---|---|
| no24 | 25, 26 | no | 393, 122 |
| no25 | 24, 26 | yes | 395, 118 |
| no26 | 24, 25 | yes | 398, 108 |

**Inputs, built exactly as `in-sample-reference.json`'s pools were** (`results/h21/robust-h21b/commands.sh`,
`subset_and_run`): `results/h21/robust-h21b/pool_inputs.py subset` cuts `results/savio/f2d-h21b/pooled/`
(`cache.npz`, `cache-w50.npz`, `frames.npz`) and `results/h21/h21b/routes.jsonl` with the corrected manifest
`results/h21/robust-h21b/manifest.json` (pair without `-sNN`, prereg A1) to the pool's seeds. Then
`docs/research/experiments/h27-fresh-seeds/axes.sh` (whose lines are `build_axes` of `commands.sh`, unchanged)
builds the axes on the cut.

## Rows, and what is fit where

| Row | How its axes come from the pool | Searched |
|---|---|---|
| m23 | refit: activation clustering (m15-source + route-L8, `pool_axes.py`) | finalist, frozen on seed 24 |
| m40 | refit: activation clustering (m39-source + route-L20) | finalist, frozen on seed 24 |
| j09 | refit: HMM on frame sequences, then clustering | candidate, not a finalist |
| B3-behaviour | rebuilt: Ward clustering of logged speed and infraction features | no (rival) |
| B3-infraction | rebuilt by a fixed rule: one axis per infraction type, no fitting | no (rival) |

Every row is built once per pool on that pool's own routes. Inside the bootstrap, all axes are **held fixed**, as in
`floor-ratio-ci` Part 1 (no refit per draw).

## Metric

A row's rank-averaged best-match score on the pool's primary units divided by the best-size random floor, exactly
as `docs/research/experiments/h27-fresh-seeds/read.py` defines both. Primary units are the pool's own
(`units_rule` admitted, minus Wall), held fixed across draws.

**Reproduction gate.** Before any interval is trusted, `run.py` recomputes each pool's point for all five rows and
compares it with `in-sample-reference.json` (routes, failing count, primary units, floor and ratio). Any ratio off by
more than 1e-6 stops the run, and the report says so instead of giving intervals.

## Intervals

Exactly `results/h21/floor-ratio-ci/run.py` Part 1, reused by import, not rewritten:

- 2,000 pair-bootstrap draws, `score_views.build_pool(model, 2000, seed=0)`; pair = manifest pair without `-sNN`.
  All three pools hold the same 100 pairs, so draw b gives the same pair counts in every pool. Draw 0 is the full
  pool and gives the point.
- Floor recomputed in every draw (`weighted_floor`, null 2 over the failing routes present, best size chosen inside
  the draw, inner seed `default_rng((1, b))`); the point uses `method_free_floor(…, 2000, 0)` unchanged.
- Reported per pool and row: point, bootstrap median, 2.5th to 97.5th percentile over draws 1 to 2,000, failing
  count, unit count.

**H27** is not recomputed and its data is not read. Its m23 point (1.27), fixed-axes bootstrap median (1.08) and
interval [0.80, 1.41] are taken from `results/h21/floor-ratio-ci/report.md`, which used the same Part 1 code.

## Decision rules, fixed now

**Q1, primary.** H27 sits below the selection-free reference if H27's m23 point (1.27) is below no24's m23 2.5th
percentile. Otherwise H27 is inside no24's resampling range.

**Q1, bias-matched check.** `floor-ratio-ci` found every fixed-axes bootstrap median below its point. To compare like
with like, H27's bootstrap median (1.08) is also compared with no24's 2.5th percentile. If the two readings disagree,
the report says the answer depends on the bootstrap's low bias.

**Q2, primary.** Selection matters (the no24 gap is larger than noise) if no24's m23 point is above both no25's and
no26's m23 97.5th percentiles. Otherwise the gap is inside noise.

**Q2, paired check.** Because the three pools share pairs and draws, the per-draw differences no24 − no25 and
no24 − no26 are also computed; the gap is larger than noise on this check if both 95% intervals lie wholly above 0.
If the primary rule and the paired check disagree, the report says so.

**Controls.** Both Q2 rules are applied to every row. A gap is read as selection-specific only if it passes for m23
(or m40) and fails for both B3 rows, which no search touched. If B3 rows pass too, the gap is a property of the
seeds, not of selection.

## Limits, known now

- Fixed axes omit fit noise; `floor-ratio-ci` found this bias low for refit rows. Both pools and H27 share the bias,
  which is why the bias-matched check exists.
- no24 overlaps no25 (seed 26) and no26 (seed 25), so the three intervals are not independent; the paired check uses
  that, the primary rule ignores it.
- No24 is outside the finalists' *selection*, not outside everyone's view: whether anyone read seeds 25-26 outcomes
  before the freeze is unverified (review r6). no24 is selection-free for m23 and m40 only; when j09 was built
  relative to the seeds 25-26 caches is not checked here, so j09 is read as a refit, non-finalist control.
- Two seeds per pool; one H21b model run (SimLingo) and one GPU type (A40), while H27's seed 28 drove on A5000s.
- No multiplicity correction. Descriptive only.

## Outputs

`run.py`, `ratios.json`, `report.md`. Command:

    PYTHONPATH=src /opt/miniconda3/bin/python results/h21/two-seed-floor/run.py
