# Pair-collapsed rescore: how do the main rows rank when a pair's seed copies count once? (report)

**Post hoc, descriptive.** Protocol `protocol.md` (`ba06cd4`), committed before any number here existed. Code
`run.py` and `test_run.py` (`ae2eb92`; 7 tests pass). Outputs `results.json` and `run.log` (`ac2882b`); a second run
gave a byte-identical `results.json` (sha256 `42b9a6bb…`). Stored axes only: no refit, no method scored, nothing
under `gaps/sealed/`, no UniAD file. Every number is **measured** by `run.py` on H21b (SimLingo seeds 24-26, 593
scored routes, 174 failing) or the three-seed H27 pool (seeds 27-29, 589 routes, 188 failing). H21b is the pool every
row was selected on, so every H21b number is in-sample.

## Answer

- **Locked reading: no clear answer.** In the primary cell (H21b, the reports' three units, rank-averaged, any-copy
  rule) the rule reads **"m23 first"** and **"order kept"** (Kendall tau-b 0.810 between route-level and pair-level
  scores, just over the 0.8 bar). The three robustness cells do not agree. Top-10 on the same units reads "m23
  passed, not shown" (j138 +0.083 [−0.005, +0.304]), "order partly changed" (tau 0.687). The majority rule reads
  "m23 passed, not shown" (B3-infraction +0.016), "order partly changed" (0.624). The prereg primary units read
  "m23 passed, not shown" (B3-infraction +0.013, j139 +0.001), "order kept" (0.807). So no sentence goes to
  `research/findings.md`.
- **Most of that disagreement was there before the collapse.** At route level, top-10 on the reports' units
  already has j138 above m23 (+0.037), and the prereg primary units already have B3-infraction (+0.024) and j139
  (+0.009) above it. Counting pairs once changes the Top reading in only two of the twelve H21b pair-level cells,
  both under the majority rule: B3-infraction passes m23 on rank-averaged (−0.036 to +0.016), and j138 falls back to
  a tie with m23 on top-10. No row is "above m23" on H21b in any cell, at either level.
- **What the collapse does change is which rows separate from m23.** In the primary cell, 11 of 33 rows are below
  m23 at route level. At pair level only 2 are: j189 and B3-behaviour. Nine j-rows (j124, j128, j129, j133, j134,
  j153, j154, j163, j173) go from "below m23" to "not separated", because the intervals widen: the median interval
  against m23 is 0.240 wide at route level and 0.296 at pair level, and its median reach below the point grows from
  0.135 to 0.169. The order at the top barely moves: m23 0.283, j139 0.277, j193 0.273.
- **The `f2d-86` group still carries PedestriansOnRoad when each pair counts once.** The unit shrinks from 9 failing
  routes to 4 slice items (pairs). m15's 4-route group (three copies of `f2d-86` plus one `f2d-88` route) becomes the
  2 items `f2d-86` and `f2d-88`, which is half the unit. So m23's top-10 on the unit rises from 0.444 to 0.500 under
  the any-copy rule. Under the majority rule it falls to 0.333. Every row that holds the group (m15-source, j139,
  j193) moves with m23. The group's weight came from the unit being made of few pairs, not only from the copies.
- **H27 (7 main rows, descriptive).** On the reports' three units, m23 is first in all eight cells and the order is
  kept. On the prereg primary units, m15-source is first at both levels, as D21 found. Under the any-copy rule its
  lead becomes +0.034 [+0.00005, +0.057], "above m23" by a lower end of 0.00005. At route level the lead is +0.027
  [−0.012, +0.056] (D23's interval, reproduced). The majority and role-merged rules do not separate it (+0.023 and
  +0.028, intervals include 0). Read this as a lower end on the edge of 0, not as a new result. H27's primary-cell
  Top reading equals H21b's ("m23 first").

## Reproduction gate: passed (measured)

- The identity key (each route its own item) through the collapse code equals `score_views.pooled_row` for every
  row, unit set, metric and draw on both pools. The difference is exactly 0.
- H21b: for all 27 j-rows, the committed rank-averaged and top-10 scores of the row, m23, B3-behaviour and
  B3-infraction under the `named`, `primary` and `all_rule` unit sets, and the row-minus-m23 rank-averaged point and
  interval, equal `results/h21/jNNN/rankavg-<row>-vs-m23.json` exactly. The prereg primary unit list equals those
  files'. m23's top-10 equals `mean_best` in `h21b/report-m23.json` exactly.
- H27: m23, m40, j09, B3-behaviour and B3-infraction rank-averaged and top-10 scores and the unit list equal
  `results/h27/read3.json` exactly. m15-source's scores equal D21's `S_src` exactly, and its lead over m23 equals
  D23's point exactly.
- **Deviation from the protocol's "exactly".** Two committed values were written by other code paths with a
  different summation order. m40's and j09's top-10 differ from `mean_best` in `h21b/report-{m40,j09}.json` (written
  by `sprint_score.py`) by 5.6e-17. D23's interval ends differ by up to 9.0e-17, because D23 takes the mean of
  per-unit differences and this code takes the difference of unit means. `run.py` accepts these at 1e-12 and records
  each gap in `results.json`. These differences are floating-point rounding.
- No committed route-level value exists for these, so they are scored by the same code that passed the gates: on
  H21b, m15-source and route-L8 in every unit set, and m40's and j09's rank-averaged scores and prereg-primary
  scores; on H27, route-L8, and every row on the reports' three units.

## Readings in every cell

"Top" is the pair-level reading under the locked rule; the route-level reading from the same rule is shown beside
it. "Changes" counts rows whose label against m23 changes between route and pair level.

| Pool | Unit set | Metric | Rule | Top, route | Top, pair | tau-b | Order | Changes |
|---|---|---|---|---|---|---:|---|---:|
| H21b | reports' 3 | rank-avg | any (primary) | m23 first | m23 first | 0.810 | kept | 9 |
| H21b | reports' 3 | rank-avg | majority | m23 first | passed, not shown | 0.624 | partly changed | 10 |
| H21b | reports' 3 | rank-avg | merged | m23 first | m23 first | 0.777 | partly changed | 10 |
| H21b | reports' 3 | top-10 | any | passed, not shown | passed, not shown | 0.687 | partly changed | 0 |
| H21b | reports' 3 | top-10 | majority | passed, not shown | m23 first | 0.725 | partly changed | 1 |
| H21b | reports' 3 | top-10 | merged | passed, not shown | passed, not shown | 0.806 | kept | 0 |
| H21b | prereg 6 | rank-avg | any | passed, not shown | passed, not shown | 0.807 | kept | 2 |
| H21b | prereg 6 | rank-avg | majority | passed, not shown | passed, not shown | 0.758 | partly changed | 4 |
| H21b | prereg 6 | rank-avg | merged | passed, not shown | passed, not shown | 0.743 | partly changed | 7 |
| H21b | prereg 6 | top-10 | any | passed, not shown | passed, not shown | 0.835 | kept | 2 |
| H21b | prereg 6 | top-10 | majority | passed, not shown | passed, not shown | 0.780 | partly changed | 3 |
| H21b | prereg 6 | top-10 | merged | passed, not shown | passed, not shown | 0.753 | partly changed | 3 |
| H27 | reports' 3 | rank-avg | any | m23 first | m23 first | 0.810 | kept | 1 |
| H27 | reports' 3 | top-10 | any | m23 first | m23 first | 0.810 | kept | 1 |
| H27 | prereg 5 | rank-avg | any | passed, not shown | **passed** | 0.905 | kept | 1 |
| H27 | prereg 5 | top-10 | any | passed, not shown | passed, not shown | 0.810 | kept | 1 |

The other H27 cells (majority, merged) read "m23 first" on the reports' units and "passed, not shown" on the prereg
units, all with order kept (`results.json`, `pools.h27.readings`). On H21b the rows that pass m23 by point at pair
level are j138, j139, B3-infraction and m15-source; on the prereg units j145, j158 and m40 (majority, top-10), j193
and j194 (merged, rank-averaged) and j183 (merged, top-10) also do. All of them pass by less than 0.06 except j138 on
the reports' units, top-10 (+0.083).

## Route level and pair level side by side

Scores are the fixed mean over units. Rank 1 is the highest; rows tied within 1e-12 share a rank. Intervals are
95% percentile intervals over 2,000 pair-bootstrap draws (seed 0). "above" or "below" means the interval of row minus
m23 lies above or below 0; "—" means it includes 0. Rows are sorted by the pair-level score.

### H21b, reports' units, rank-averaged (primary cell; pair = any-copy rule)

| Row | route: score (rank) | route: minus m23 [95%] | route label | pair: score (rank) | pair: minus m23 [95%] | pair label |
|---|---|---|---|---|---|---|
| **m23** | 0.288 (1) | | | 0.283 (1) | | |
| j139 | 0.288 (2) | -0.000 [-0.051, +0.052] | — | 0.277 (2) | -0.006 [-0.062, +0.052] | — |
| j193 | 0.266 (3) | -0.022 [-0.081, +0.063] | — | 0.273 (3) | -0.010 [-0.065, +0.097] | — |
| B3-infraction | 0.252 (4) | -0.036 [-0.208, +0.101] | — | 0.230 (4) | -0.053 [-0.252, +0.104] | — |
| j138 | 0.234 (5) | -0.055 [-0.165, +0.070] | — | 0.229 (5) | -0.054 [-0.204, +0.072] | — |
| j164 | 0.207 (10) | -0.081 [-0.222, +0.021] | — | 0.225 (6) | -0.058 [-0.200, +0.074] | — |
| j174 | 0.212 (9) | -0.076 [-0.224, +0.050] | — | 0.215 (7) | -0.068 [-0.238, +0.078] | — |
| j194 | 0.217 (8) | -0.072 [-0.160, +0.018] | — | 0.210 (8) | -0.072 [-0.163, +0.022] | — |
| m15-source | 0.206 (11) | -0.082 [-0.182, +0.005] | — | 0.202 (9) | -0.081 [-0.186, +0.008] | — |
| route-L8 | 0.218 (7) | -0.070 [-0.218, +0.033] | — | 0.188 (10) | -0.095 [-0.272, +0.028] | — |
| j133 | 0.197 (21) | -0.092 [-0.241, -0.000] | below | 0.187 (11) | -0.096 [-0.266, +0.046] | — |
| j154 | 0.202 (13) | -0.086 [-0.198, -0.000] | below | 0.185 (12) | -0.098 [-0.268, +0.020] | — |
| j144 | 0.222 (6) | -0.067 [-0.165, +0.024] | — | 0.184 (13) | -0.099 [-0.252, +0.022] | — |
| j184 | 0.199 (16) | -0.089 [-0.229, +0.014] | — | 0.184 (14) | -0.099 [-0.264, +0.034] | — |
| j158 | 0.203 (12) | -0.086 [-0.221, +0.003] | — | 0.180 (15) | -0.103 [-0.280, +0.009] | — |
| j153 | 0.201 (14) | -0.088 [-0.229, -0.000] | below | 0.179 (16) | -0.104 [-0.284, +0.005] | — |
| j143 | 0.195 (23) | -0.093 [-0.227, +0.031] | — | 0.175 (17) | -0.107 [-0.278, +0.046] | — |
| j183 | 0.200 (15) | -0.089 [-0.236, +0.003] | — | 0.173 (18) | -0.110 [-0.288, +0.002] | — |
| j09 | 0.187 (25) | -0.101 [-0.249, +0.026] | — | 0.173 (19) | -0.110 [-0.286, +0.044] | — |
| j159 | 0.198 (18) | -0.090 [-0.237, +0.001] | — | 0.172 (20) | -0.111 [-0.289, +0.001] | — |
| j163 | 0.198 (19) | -0.091 [-0.221, -0.002] | below | 0.171 (21) | -0.112 [-0.273, +0.009] | — |
| j173 | 0.197 (21) | -0.092 [-0.241, -0.000] | below | 0.171 (22) | -0.112 [-0.286, +0.028] | — |
| j188 | 0.197 (20) | -0.092 [-0.234, +0.006] | — | 0.170 (23) | -0.113 [-0.287, +0.008] | — |
| m40 | 0.199 (17) | -0.089 [-0.217, +0.022] | — | 0.169 (24) | -0.114 [-0.266, +0.020] | — |
| j129 | 0.180 (28) | -0.109 [-0.241, -0.001] | below | 0.167 (25) | -0.116 [-0.288, +0.016] | — |
| j148 | 0.176 (29) | -0.112 [-0.243, +0.012] | — | 0.167 (26) | -0.116 [-0.281, +0.025] | — |
| j128 | 0.185 (26) | -0.103 [-0.243, -0.004] | below | 0.167 (27) | -0.116 [-0.286, +0.010] | — |
| j149 | 0.182 (27) | -0.107 [-0.242, +0.017] | — | 0.163 (28) | -0.119 [-0.288, +0.017] | — |
| j145 | 0.187 (24) | -0.101 [-0.219, +0.002] | — | 0.158 (29) | -0.125 [-0.295, +0.004] | — |
| j123 | 0.174 (31) | -0.114 [-0.243, +0.007] | — | 0.156 (30) | -0.127 [-0.290, +0.007] | — |
| j134 | 0.175 (30) | -0.114 [-0.241, -0.005] | below | 0.156 (31) | -0.127 [-0.283, +0.007] | — |
| j124 | 0.173 (32) | -0.116 [-0.251, -0.007] | below | 0.151 (32) | -0.131 [-0.295, +0.002] | — |
| j189 | 0.154 (33) | -0.134 [-0.276, -0.025] | below | 0.133 (33) | -0.150 [-0.318, -0.019] | below |
| B3-behaviour | 0.116 (34) | -0.173 [-0.340, -0.033] | below | 0.099 (34) | -0.184 [-0.361, -0.026] | below |

### H21b, reports' units, top-10 (pair = any-copy rule)

| Row | route: score (rank) | route: minus m23 [95%] | route label | pair: score (rank) | pair: minus m23 [95%] | pair label |
|---|---|---|---|---|---|---|
| j138 | 0.432 (1) | +0.037 [-0.002, +0.318] | — | 0.468 (1) | +0.083 [-0.005, +0.304] | — |
| j139 | 0.395 (2) | +0.000 [+0.000, +0.017] | — | 0.384 (2) | +0.000 [+0.000, +0.042] | — |
| j193 | 0.395 (2) | +0.000 [+0.000, +0.000] | — | 0.384 (2) | +0.000 [+0.000, +0.000] | — |
| j194 | 0.395 (2) | +0.000 [+0.000, +0.000] | — | 0.384 (2) | +0.000 [+0.000, +0.000] | — |
| **m23** | 0.395 (2) | | | 0.384 (2) | | |
| j164 | 0.290 (12) | -0.105 [-0.278, +0.040] | — | 0.316 (6) | -0.068 [-0.243, +0.126] | — |
| j09 | 0.298 (9) | -0.096 [-0.295, +0.090] | — | 0.289 (7) | -0.096 [-0.334, +0.132] | — |
| j145 | 0.298 (10) | -0.096 [-0.230, +0.051] | — | 0.281 (8) | -0.104 [-0.296, +0.062] | — |
| j174 | 0.278 (17) | -0.117 [-0.289, +0.051] | — | 0.279 (9) | -0.105 [-0.304, +0.091] | — |
| j154 | 0.300 (8) | -0.094 [-0.238, +0.021] | — | 0.278 (10) | -0.106 [-0.298, +0.066] | — |
| j129 | 0.276 (18) | -0.118 [-0.281, +0.019] | — | 0.274 (11) | -0.110 [-0.303, +0.073] | — |
| j149 | 0.274 (21) | -0.121 [-0.266, +0.026] | — | 0.269 (12) | -0.115 [-0.300, +0.048] | — |
| j148 | 0.273 (22) | -0.121 [-0.274, +0.026] | — | 0.267 (13) | -0.117 [-0.297, +0.066] | — |
| j128 | 0.290 (13) | -0.105 [-0.268, +0.015] | — | 0.267 (14) | -0.117 [-0.305, +0.034] | — |
| j144 | 0.305 (7) | -0.090 [-0.213, +0.058] | — | 0.265 (15) | -0.120 [-0.277, +0.059] | — |
| j153 | 0.282 (16) | -0.113 [-0.286, +0.003] | — | 0.262 (16) | -0.122 [-0.316, +0.021] | — |
| B3-infraction | 0.287 (14) | -0.108 [-0.335, +0.091] | — | 0.262 (17) | -0.122 [-0.385, +0.100] | — |
| j158 | 0.286 (15) | -0.108 [-0.262, +0.011] | — | 0.262 (17) | -0.122 [-0.308, +0.025] | — |
| j123 | 0.274 (20) | -0.121 [-0.281, +0.028] | — | 0.260 (19) | -0.124 [-0.304, +0.040] | — |
| m40 | 0.310 (6) | -0.084 [-0.253, +0.087] | — | 0.260 (20) | -0.124 [-0.336, +0.081] | — |
| j163 | 0.293 (11) | -0.102 [-0.255, +0.031] | — | 0.260 (21) | -0.124 [-0.298, +0.030] | — |
| j189 | 0.266 (32) | -0.129 [-0.277, +0.043] | — | 0.250 (22) | -0.134 [-0.321, +0.055] | — |
| j184 | 0.271 (25) | -0.124 [-0.296, +0.017] | — | 0.248 (23) | -0.136 [-0.312, +0.037] | — |
| j143 | 0.272 (23) | -0.123 [-0.283, +0.033] | — | 0.247 (24) | -0.137 [-0.313, +0.071] | — |
| j134 | 0.275 (19) | -0.120 [-0.281, +0.012] | — | 0.246 (25) | -0.139 [-0.306, +0.035] | — |
| j124 | 0.272 (24) | -0.123 [-0.286, +0.007] | — | 0.238 (26) | -0.146 [-0.313, +0.022] | — |
| m15-source | 0.243 (33) | -0.152 [-0.316, +0.000] | — | 0.238 (27) | -0.147 [-0.318, +0.024] | — |
| route-L8 | 0.269 (26) | -0.125 [-0.301, +0.025] | — | 0.237 (28) | -0.147 [-0.321, +0.027] | — |
| j183 | 0.269 (26) | -0.125 [-0.312, +0.000] | — | 0.235 (29) | -0.149 [-0.327, +0.000] | — |
| j188 | 0.269 (26) | -0.125 [-0.307, +0.006] | — | 0.235 (30) | -0.150 [-0.324, +0.008] | — |
| j133 | 0.269 (26) | -0.125 [-0.312, +0.000] | — | 0.234 (31) | -0.150 [-0.322, +0.052] | — |
| j159 | 0.269 (26) | -0.125 [-0.312, +0.000] | — | 0.234 (31) | -0.150 [-0.327, +0.000] | — |
| j173 | 0.269 (26) | -0.125 [-0.312, +0.000] | — | 0.234 (31) | -0.150 [-0.327, +0.027] | — |
| B3-behaviour | 0.152 (34) | -0.242 [-0.450, -0.041] | below | 0.142 (34) | -0.242 [-0.479, -0.016] | below |

### H27 three-seed, reports' units, rank-averaged (pair = any-copy rule)

| Row | route: score (rank) | route: minus m23 [95%] | route label | pair: score (rank) | pair: minus m23 [95%] | pair label |
|---|---|---|---|---|---|---|
| **m23** | 0.393 (1) | | | 0.340 (1) | | |
| m15-source | 0.344 (2) | -0.049 [-0.101, +0.007] | — | 0.322 (2) | -0.018 [-0.068, +0.026] | — |
| B3-infraction | 0.272 (3) | -0.121 [-0.238, +0.008] | — | 0.245 (3) | -0.095 [-0.219, +0.049] | — |
| m40 | 0.214 (6) | -0.179 [-0.282, +0.002] | — | 0.190 (4) | -0.150 [-0.251, +0.035] | — |
| route-L8 | 0.233 (4) | -0.160 [-0.230, -0.007] | below | 0.189 (5) | -0.151 [-0.235, +0.002] | — |
| j09 | 0.216 (5) | -0.177 [-0.273, -0.067] | below | 0.172 (6) | -0.168 [-0.259, -0.048] | below |
| B3-behaviour | 0.160 (7) | -0.233 [-0.333, -0.110] | below | 0.137 (7) | -0.202 [-0.309, -0.061] | below |

### H27 three-seed, prereg primary units, rank-averaged (pair = any-copy rule)

| Row | route: score (rank) | route: minus m23 [95%] | route label | pair: score (rank) | pair: minus m23 [95%] | pair label |
|---|---|---|---|---|---|---|
| m15-source | 0.262 (1) | +0.027 [-0.012, +0.056] | — | 0.246 (1) | +0.034 [+0.000, +0.057] | above |
| **m23** | 0.234 (2) | | | 0.212 (2) | | |
| B3-infraction | 0.178 (3) | -0.057 [-0.124, +0.030] | — | 0.170 (3) | -0.042 [-0.121, +0.049] | — |
| B3-behaviour | 0.149 (5) | -0.085 [-0.157, +0.041] | — | 0.158 (4) | -0.054 [-0.147, +0.061] | — |
| m40 | 0.168 (4) | -0.066 [-0.138, +0.046] | — | 0.156 (5) | -0.056 [-0.129, +0.071] | — |
| j09 | 0.146 (6) | -0.089 [-0.151, -0.022] | below | 0.123 (6) | -0.089 [-0.145, -0.017] | below |
| route-L8 | 0.116 (7) | -0.119 [-0.169, -0.024] | below | 0.100 (7) | -0.112 [-0.162, -0.015] | below |

The other cells (prereg primary units on H21b, top-10 on H27, and the majority and merged rules everywhere) are in
`results.json` under `pools.<pool>.cells.<unit set>.<metric>.<rule>.rows`, with per-unit scores.

## What changes in the units

| Pool, unit | failing routes | items, any-copy | items, majority |
|---|---:|---:|---:|
| H21b CustomObstacles | 28 | 10 | 10 |
| H21b Wall | 14 | 5 | 5 |
| H21b PedestriansOnRoad | 9 | 4 | 3 |
| H27 CustomObstacles | 27 | 10 | 9 |
| H27 Wall | 15 | 5 | 5 |
| H27 PedestriansOnRoad | 11 | 5 | 5 |

PedestriansOnRoad, per-unit score of m23 (route → any-copy → majority): H21b rank-averaged 0.325 → 0.384 → 0.243,
top-10 0.444 → 0.500 → 0.333; H27 rank-averaged 0.663 → 0.648 → 0.651, top-10 0.818 → 0.800 → 0.800. On H21b,
m15-source, j139 and j193 have the same top-10 as m23 on this unit in every rule (j194 too under the any-copy rule,
the only rule printed for it here). On H21b, j138's top-10 there rises from 0.556 to
0.750, which is its whole top-10 lead over m23.

## Limits

- The robustness cells disagree mostly because the unit set and the metric already disagree at route level (the
  "Top, route" column). The rule asked that the readings agree across cells, so the answer is "no clear answer" even
  though the collapse itself moves the top only in the majority cells.
- Kendall's tau over 34 rows is dominated by the 27 j-rows, many of them near-copies of m23. The primary cell's tau
  of 0.810 is 0.010 above the bar, so "order kept" is not a firm label.
- The any-copy rule gives an axis a whole pair when it holds one copy, so an axis can match a unit through a copy it
  does not hold. The majority rule checks this, and it moves m23's PedestriansOnRoad score down by about a third.
- Collapsing shrinks the units to 3-10 items, so one pair moves a per-unit Jaccard in large steps and every interval
  widens. Losing separations is partly that.
- The axes were fit on routes; collapsing them is a rescore, not what a method fit on pairs would give. H27 holds only
  the 7 main rows, and its outcomes were read by D19-D25.
