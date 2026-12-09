# Top-10 best match, the pre-registered secondary metric, on H21b and H27 (protocol)

**Post hoc, exploratory, descriptive.** Written 2026-12-08 by laptop worker 20261208-180659-31364 and committed
before `run.py` exists or any interval, floor or new row below is computed. It changes no locked reading: H27 stays
`no_conclusion` (`results/h27/report.md`), the UniAD read and the pooled ranking stay as recorded, and nothing here
selects a method. Dev data only; nothing reads `gaps/sealed/` or any UniAD file.

## Why

`docs/prereg-views.md` ("Units, metric and intervals") says: "**Metric:** rank-averaged best match is primary; top-10
best match is secondary." Every interval reported on these two pools so far uses the primary. This asks whether the
secondary metric orders the rows the same way.

## What was already seen before this protocol (disclosure)

- `results/h21/rescore-final/h21b-check/score-seed0.json` and `results/h27/read.json` already store the top-10 **point
  score** of m23, m40, j09, B3-behaviour and B3-infraction (H27 also query-mean and img-mean-allseq), and the author
  read some of them while locating the scorer. No top-10 interval, top-10 floor or top-10 ratio has been computed on
  either pool before this file.
- **The H21b numbers quoted as "primary" in the task are top-10 numbers.** m23 0.395, B3-behaviour 0.152 and
  B3-infraction 0.287 (`results/h21/h21b/report-*.json`, `results/h21/robust-h21b/report.md`) come from
  `sprint_score.py`, whose score is the best Jaccard among the top 10, on the reports' three named units
  (CustomObstacles, PedestriansOnRoad, Wall). `h21b-check/score-seed0.json` shows they equal `score_views.py`'s
  `top10` on the `named` set. The prereg primary on H21b (rank-averaged, rule units minus Wall) is m23 0.190,
  B3-behaviour 0.133, B3-infraction 0.214 (`results/h21/chance-floor/report.md` section B). H27's 0.125 / 0.117 /
  0.186 are rank-averaged on the prereg primary units.

## Pools

| Pool | Routes and manifest | Axes |
|---|---|---|
| H21b, SimLingo seeds 24-26 | `results/h21/h21b/` (593 scored routes, 174 failing, 100 pairs) | `results/h21/h21b/axes/` for m23, m40, j09, B3-behaviour, B3-infraction; query-mean and img-mean-allseq refit (below) |
| H27, fresh seeds 27-28 | `results/h27/` (393 scored routes, 126 failing, 100 pairs; byte-equal to `results/savio/f2d-h27/res/`) | `results/h27/axes/` (fit by Savio job 42759540), all seven rows |

**H21b refit of the two missing rows.** `docs/research/experiments/h27-fresh-seeds/axes.sh`, unchanged, runs on
`results/savio/f2d-h21b/pooled/` into a scratch directory, with at most 3 threads. Gate: the nine rows it shares with
`results/h21/h21b/axes/` must have identical axes, and the rank-averaged ratios of query-mean and img-mean-allseq must
equal the `n100-full` draw of `results/h21/pool-size/draws.json` (2.318 and 1.805) to 1e-9. If the gate fails, those
two rows are left out on H21b and the report says so. The two refit axis files are kept in this folder.

## Rows

m23, m40, j09, query-mean, img-mean-allseq, B3-behaviour, B3-infraction, and the random-group floor.

## Units

Each pool's prereg primary set: `units_rule` admitted minus Wall (`score_views.unit_sets(...)["primary"]`), on that
pool's routes. Expected: 6 on H21b, 7 on H27. The H21b named set (CustomObstacles, PedestriansOnRoad, Wall) is used
only in the reproduction check.

## Metric

From the prereg and `score_views.py`'s docstring, which implements it: for each unit, the best Jaccard between the
unit's failing generalisation routes and any of the row's **first 10 distinct axes** (amendment A2: an exact repeat is
dropped before the 10 are taken). This is the k = 10 term of the rank average. `jaccard(empty, empty) = 0`. A row's
score is the fixed mean over units. It is read from `score_views.pooled_row(...)["top10"]`; nothing is
re-implemented.

## Intervals

- `score_views.build_pool(models, 2000, seed=0)`: 2,000 draws resampling Fail2Drive pairs, the manifest `pair` with any
  `-sNN` suffix stripped (prereg A1); a drawn pair brings all its routes, weighted by the times drawn. Draw 0 is the
  full pool. Axes and units are held fixed, as in every recorded interval on these pools.
- **Difference versus B3-behaviour:** `score_views.contrast` on the top-10 arrays, 95% percentile interval over draws
  1 to 2,000. The rank-averaged contrast is printed beside it from the same draws.
- **Ranking:** for every pair of the seven rows, the paired interval of A minus B under each metric. Per the prereg's
  decision rule, A ranks above B only if that interval lies above 0; the ranking is the partial order these give.
  Intervals are per comparison, with no multiplicity correction.

## Floor and ratio

- Null 2 of `results/h21/chance-floor/chance.py` (`method_free_floor`, 2,000 draws, seed 0, on each pool's failing
  routes): 10 disjoint random axes of s failing routes, mean over units. For top-10, the same function scores the
  random axes with the top-10 term; `chance.py` gains a `metric` argument whose default keeps the rank average, so
  `chance.json`, `read.json` and every recorded floor are unchanged. The best size is chosen under each metric
  separately (the max over s of the mean), so it is generous in both.
- **Ratio** = row score / floor, per metric, as points. No interval on the ratio here
  (`results/h21/floor-ratio-ci/` covers the rank-averaged ratio).
- The floor row in the table gives the best-size mean and its 97.5th percentile.

## Reproduction gate, before any new top-10 number is reported

`run.py` asserts, to 1e-9, before writing anything:

- H27 rank-averaged scores and m23 − B3-behaviour interval equal `results/h27/read.json` (m23 0.125, B3-behaviour 0.117,
  B3-infraction 0.186), and the rank-averaged floor equals 0.0985.
- H21b rank-averaged primary scores equal `h21b-check/score-seed0.json` (m23 0.190, B3-behaviour 0.133, B3-infraction
  0.214), and the rank-averaged floor equals 0.0901.
- H21b `named`-set top-10 equals the recorded `sprint_score` numbers (m23 0.395, B3-behaviour 0.152, B3-infraction
  0.287).

## Reading

The report states, per pool, in plain words:

1. Whether the **point order** of the seven rows changes between the two metrics, naming each pair that swaps.
2. Whether the **partial order** changes: any pair separated under one metric and not the other.
3. Whether the set of rows whose interval against B3-behaviour lies above 0 changes.
4. Whether any row crosses the floor (ratio 1) between the metrics.

None of these readings is a decision. They describe how much the reported rankings depend on the choice of the
primary metric.

## Outputs

`run.py`, `top10.json`, `report.md` in this folder. Tests only for the new `metric` argument of `chance.py`.
