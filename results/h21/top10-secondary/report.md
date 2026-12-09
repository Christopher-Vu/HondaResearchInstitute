# Top-10 best match on H21b and H27 (report)

**Post hoc, exploratory, descriptive.** This follows `protocol.md` in this folder, which was committed before any
number here was computed. It changes no locked reading: H27 stays `no_conclusion`, and nothing here selects a
method. Dev data only. Every number below is **measured** by `run.py` and stored in `top10.json`, unless marked
"recorded" (copied from an earlier file, which the run then reproduced).

The question is whether the prereg's secondary metric (top-10 best match: for each unit, the best Jaccard among a
row's first 10 distinct axes) orders the rows the same way as the primary (rank-averaged best match, the mean of
that best Jaccard over the first 1 to 10 axes). Short answer: the point order changes in several places on both
pools, but on H21b the separated comparisons are almost the same. On H27 the top-10 metric separates no pair at all,
including the one row that clears B3-behaviour under the primary metric (B3-infraction).

## Gates

**Refit gate for query-mean and img-mean-allseq on H21b: passed (measured).** `axes.sh`, unchanged, ran on
`results/savio/f2d-h21b/pooled/` with 3 threads (22 s). All nine rows it shares with `results/h21/h21b/axes/` have
identical axes (the same route-id lists in the same order). The files are not byte-equal, because each pooled row
records the paths of its source files, and the paths differ. The rank-averaged ratios are query-mean
2.3180233628977067 and img-mean-allseq 1.8053765990466377, equal to the `n100-full` draw of
`results/h21/pool-size/draws.json` to 1e-9. Both rows are therefore in the H21b tables. The two refit axis files
are kept in this folder.

**Reproduction gate: passed (measured).** `run.py` asserts all of these to 1e-9 before it writes anything:

- H27: the seven rank-averaged scores, the m23 minus B3-behaviour interval and the rank-averaged floor 0.0985 equal
  `results/h27/read.json`. The primary units equal the recorded seven.
- H21b: the five rank-averaged primary scores equal `rescore-final/h21b-check/score-seed0.json` (m23 0.190,
  B3-behaviour 0.133, B3-infraction 0.214), and the rank-averaged floor equals `chance-floor/chance.json`
  (0.0901).
- H21b, named units (CustomObstacles, PedestriansOnRoad, Wall): top-10 m23 0.3946, B3-behaviour 0.1523 and
  B3-infraction 0.2869 equal the recorded `sprint_score` numbers in `results/h21/h21b/report-m23.json`.

## H21b (SimLingo seeds 24 to 26)

593 routes, 174 failing, 100 pairs, 6 primary units (Animals, BadParking, CustomObstacles, FullyBlocked,
PedestriansOnRoad, RightConstruction). Intervals are 95% percentile intervals over 2,000 draws that resample pairs.
The ratio is the score divided by the floor of the same metric.

| Row | Rank-avg score | Ratio | Minus B3-behaviour | Top-10 score | Ratio | Minus B3-behaviour |
|---|---|---|---|---|---|---|
| m23 | 0.190 | 2.11 | +0.057 [-0.004, +0.135] | 0.238 | 2.09 | +0.072 [-0.005, +0.183] |
| m40 | 0.168 | 1.86 | +0.035 [-0.002, +0.102] | 0.224 | 1.97 | +0.059 [-0.015, +0.209] |
| j09 | 0.133 | 1.48 | +0.000 [-0.039, +0.059] | 0.165 | 1.45 | -0.001 [-0.051, +0.093] |
| query-mean | 0.209 | 2.32 | +0.076 [+0.002, +0.151] | 0.278 | 2.45 | +0.113 [+0.019, +0.235] |
| img-mean-allseq | 0.163 | 1.81 | +0.030 [-0.023, +0.119] | 0.239 | 2.10 | +0.073 [-0.004, +0.212] |
| B3-behaviour | 0.133 | 1.48 | rival | 0.166 | 1.46 | rival |
| B3-infraction | 0.214 | 2.38 | +0.081 [+0.036, +0.121] | 0.258 | 2.27 | +0.092 [+0.043, +0.134] |
| Random-group floor | 0.0901 (97.5th pct 0.1111) | 1 | | 0.1138 (97.5th pct 0.1403) | 1 | |

The floor's best size is 17 routes per group under both metrics.

| A minus B | Rank-avg | Top-10 |
|---|---|---|
| m23 - m40 | +0.022 [-0.037, +0.072] | +0.014 [-0.099, +0.068] |
| m23 - j09 | +0.057 [-0.024, +0.131] | +0.073 [-0.036, +0.181] |
| m23 - query-mean | -0.019 [-0.089, +0.037] | -0.040 [-0.153, +0.022] |
| m23 - img-mean-allseq | +0.027 [-0.086, +0.115] | -0.001 [-0.164, +0.132] |
| m23 - B3-behaviour | +0.057 [-0.004, +0.135] | +0.072 [-0.005, +0.183] |
| m23 - B3-infraction | -0.024 [-0.093, +0.060] | -0.020 [-0.104, +0.097] |
| m40 - j09 | +0.035 [-0.036, +0.119] | +0.059 [-0.049, +0.204] |
| m40 - query-mean | -0.041 [-0.090, +0.035] | -0.054 [-0.145, +0.055] |
| m40 - img-mean-allseq | +0.005 [-0.094, +0.096] | -0.015 [-0.170, +0.155] |
| m40 - B3-behaviour | +0.035 [-0.002, +0.102] | +0.059 [-0.015, +0.209] |
| m40 - B3-infraction | -0.046 [-0.103, +0.043] | -0.034 [-0.116, +0.124] |
| j09 - query-mean | -0.076 [-0.151, +0.013] | -0.114 [-0.240, +0.002] |
| j09 - img-mean-allseq | -0.030 [-0.105, +0.026] | -0.074 [-0.203, +0.034] |
| j09 - B3-behaviour | +0.000 [-0.039, +0.059] | -0.001 [-0.051, +0.093] |
| j09 - B3-infraction | **-0.081 [-0.115, -0.023]** | -0.093 [-0.141, +0.002] |
| query-mean - img-mean-allseq | +0.046 [-0.068, +0.130] | +0.040 [-0.121, +0.181] |
| query-mean - B3-behaviour | **+0.076 [+0.002, +0.151]** | **+0.113 [+0.019, +0.235]** |
| query-mean - B3-infraction | -0.005 [-0.085, +0.080] | +0.020 [-0.081, +0.152] |
| img-mean-allseq - B3-behaviour | +0.030 [-0.023, +0.119] | +0.073 [-0.004, +0.212] |
| img-mean-allseq - B3-infraction | -0.051 [-0.103, +0.039] | -0.019 [-0.099, +0.127] |
| B3-behaviour - B3-infraction | **-0.081 [-0.121, -0.036]** | **-0.092 [-0.134, -0.043]** |

Bold marks an interval that excludes 0, so the prereg's rule separates that pair.

Reading for H21b:

1. **Point order changes.** Rank-averaged: B3-infraction, query-mean, m23, m40, img-mean-allseq, j09,
   B3-behaviour. Top-10: query-mean, B3-infraction, img-mean-allseq, m23, m40, B3-behaviour, j09. Four pairs swap:
   query-mean and B3-infraction, img-mean-allseq and m23, img-mean-allseq and m40, j09 and B3-behaviour. The
   j09 and B3-behaviour swap is a near tie under both metrics (+0.0002 and -0.001).
2. **Partial order changes in one pair.** B3-infraction ranks above j09 under the rank average, but under top-10 the
   interval just reaches 0 (upper end +0.002). The other two separations (query-mean above B3-behaviour,
   B3-infraction above B3-behaviour) hold under both metrics.
3. **The rows that clear B3-behaviour do not change.** Under both metrics they are query-mean and B3-infraction.
   m23, m40 and img-mean-allseq miss under both, with lower ends between -0.002 and -0.023.
4. **No row crosses the floor.** All seven rows are above ratio 1 under both metrics (lowest: j09 1.45 on top-10).

## H27 (SimLingo seeds 27 and 28)

393 routes, 126 failing, 100 pairs, 7 primary units (Animals, BadParking, ConstructionPedestrian,
ConstructionPermutations, CustomObstacles, FullyBlocked, PedestriansOnRoad).

| Row | Rank-avg score | Ratio | Minus B3-behaviour | Top-10 score | Ratio | Minus B3-behaviour |
|---|---|---|---|---|---|---|
| m23 | 0.125 | 1.27 | +0.008 [-0.075, +0.039] | 0.166 | 1.29 | -0.036 [-0.144, +0.038] |
| m40 | 0.135 | 1.38 | +0.019 [-0.065, +0.076] | 0.169 | 1.32 | -0.033 [-0.139, +0.060] |
| j09 | 0.159 | 1.62 | +0.042 [-0.042, +0.079] | 0.261 | 2.03 | +0.059 [-0.056, +0.137] |
| query-mean | 0.167 | 1.70 | +0.050 [-0.040, +0.102] | 0.240 | 1.87 | +0.038 [-0.081, +0.147] |
| img-mean-allseq | 0.163 | 1.66 | +0.047 [-0.038, +0.103] | 0.215 | 1.67 | +0.013 [-0.096, +0.102] |
| B3-behaviour | 0.117 | 1.19 | rival | 0.202 | 1.57 | rival |
| B3-infraction | 0.186 | 1.89 | +0.069 [+0.021, +0.105] | 0.223 | 1.73 | +0.021 [-0.023, +0.051] |
| Random-group floor | 0.0985 (97.5th pct 0.1220) | 1 | | 0.1285 (97.5th pct 0.1606) | 1 | |

The floor's best size is 12 routes per group under both metrics.

| A minus B | Rank-avg | Top-10 |
|---|---|---|
| m23 - m40 | -0.010 [-0.070, +0.039] | -0.003 [-0.096, +0.073] |
| m23 - j09 | -0.034 [-0.074, +0.002] | -0.095 [-0.199, +0.007] |
| m23 - query-mean | -0.042 [-0.097, +0.023] | -0.075 [-0.184, +0.026] |
| m23 - img-mean-allseq | -0.038 [-0.101, +0.014] | -0.049 [-0.158, +0.033] |
| m23 - B3-behaviour | +0.008 [-0.075, +0.039] | -0.036 [-0.144, +0.038] |
| m23 - B3-infraction | **-0.061 [-0.120, -0.019]** | -0.057 [-0.164, +0.024] |
| m40 - j09 | -0.024 [-0.080, +0.038] | -0.092 [-0.189, +0.013] |
| m40 - query-mean | -0.032 [-0.097, +0.026] | -0.071 [-0.184, +0.011] |
| m40 - img-mean-allseq | -0.028 [-0.104, +0.034] | -0.045 [-0.158, +0.047] |
| m40 - B3-behaviour | +0.019 [-0.065, +0.076] | -0.033 [-0.139, +0.060] |
| m40 - B3-infraction | -0.050 [-0.121, +0.010] | -0.053 [-0.159, +0.042] |
| j09 - query-mean | -0.008 [-0.059, +0.048] | +0.020 [-0.085, +0.111] |
| j09 - img-mean-allseq | -0.004 [-0.058, +0.042] | +0.046 [-0.053, +0.122] |
| j09 - B3-behaviour | +0.042 [-0.042, +0.079] | +0.059 [-0.056, +0.137] |
| j09 - B3-infraction | -0.027 [-0.084, +0.017] | +0.038 [-0.069, +0.124] |
| query-mean - img-mean-allseq | +0.004 [-0.072, +0.064] | +0.026 [-0.090, +0.140] |
| query-mean - B3-behaviour | +0.050 [-0.040, +0.102] | +0.038 [-0.081, +0.147] |
| query-mean - B3-infraction | -0.019 [-0.093, +0.040] | +0.018 [-0.097, +0.133] |
| img-mean-allseq - B3-behaviour | +0.047 [-0.038, +0.103] | +0.013 [-0.096, +0.102] |
| img-mean-allseq - B3-infraction | -0.022 [-0.083, +0.028] | -0.008 [-0.110, +0.083] |
| B3-behaviour - B3-infraction | **-0.069 [-0.105, -0.021]** | -0.021 [-0.051, +0.023] |

Reading for H27:

1. **Point order changes a lot.** Rank-averaged: B3-infraction, query-mean, img-mean-allseq, j09, m40, m23,
   B3-behaviour. Top-10: j09, query-mean, B3-infraction, img-mean-allseq, B3-behaviour, m40, m23. Six pairs swap:
   m23 and B3-behaviour, m40 and B3-behaviour, j09 with query-mean, img-mean-allseq and B3-infraction, and
   query-mean and B3-infraction. Under top-10, B3-behaviour (0.202) scores above m23 and m40.
2. **Partial order changes in two pairs.** Under the rank average, B3-infraction ranks above m23 and above
   B3-behaviour. Under top-10, no pair of the seven rows is separated.
3. **The rows that clear B3-behaviour change.** Under the rank average, B3-infraction clears it. Under top-10, no
   row does; B3-infraction's interval is -0.023 to +0.051.
4. **No row crosses the floor.** All seven rows are above ratio 1 under both metrics (lowest: B3-behaviour 1.19 on
   the rank average, m23 1.29 on top-10).

## What this means

On H21b, the comparisons that the prereg rule separates are nearly the same under both metrics: one marginal pair
(B3-infraction above j09) is lost, and none is gained. On H27, the top-10 metric separates nothing, so the one
separation recorded there (B3-infraction above B3-behaviour and above m23) depends on the choice of the primary
metric. The top-10 intervals are wider than the rank-averaged ones on both pools. A likely reason, not tested here,
is that the top-10 score is one term where the rank average is a mean of ten. On H27, B3-behaviour gains the most
from the change of metric (1.19 to 1.57 of the floor), which means its best matches come late among its ten axes.
None of this is a decision.

## Deviations from the protocol

- The reproduction gate checks more than the protocol lists: on H27 all seven rank-averaged scores (the protocol
  names three) and the primary unit list, and on H21b the unit list. The refit gate also checks that the two files
  kept here match the refit output, and that the unit list equals the `n100-full` draw's. All passed.
- "Identical axes" is checked as identical route-id lists per axis, in order (`score_views.read_axes`), not as
  byte-equal files. The files differ only in the recorded source paths of the pooled rows.
- The floor references are taken at full precision: H27 from `results/h27/read.json` (0.09849996098899552), H21b
  from `chance-floor/chance.json` (0.09014448270208222). The named-set check compares against the `mean_best`
  fields of `results/h21/h21b/report-m23.json`.
- `run.py` takes the refit output folder as `--refit`, since the protocol's gate reads it and the scratch folder is
  not committed.

## Commands

```bash
export OMP_NUM_THREADS=3 MKL_NUM_THREADS=3 OPENBLAS_NUM_THREADS=3 VECLIB_MAXIMUM_THREADS=3 PYTHONPATH=src
bash docs/research/experiments/h27-fresh-seeds/axes.sh results/savio/f2d-h21b/pooled SCRATCH/h21b-axes
cp SCRATCH/h21b-axes/query-mean.json SCRATCH/h21b-axes/img-mean-allseq.json results/h21/top10-secondary/
/opt/miniconda3/bin/python results/h21/top10-secondary/run.py --refit SCRATCH/h21b-axes
```

`chance.py` gained a `metric` argument (`row_score`, `random_floor_scores`, `method_free_floor`) whose default is
the rank average, so every recorded floor is unchanged. Its tests are in `tests/test_chance_floor.py`.
