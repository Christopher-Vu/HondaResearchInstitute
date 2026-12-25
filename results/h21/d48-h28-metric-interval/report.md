# D48: does H28's caption read depend on the metric, the interval method or the tie order? (report)

**Post hoc, descriptive.** Protocol `docs/research/experiments/d48-h28-metric-interval/protocol.md`, commit ff9cc553 (sha256
`b311deb8...cb9099c`, recorded in `results.json`), committed alone at 10:10 PT, before `run.py` existed; the run was committed at
10:13 PT (358e022a). Every number here is in `results.json` and is measured. **H28 stays `not_shown`** (+0.021 [-0.027, 0.062]).
Nothing here chooses, tunes, ranks or refits anything, and no variant below is a read. The locked word on P5 is the only one that
counts; a differing word in any table is arithmetic on a variant.

**Gate passed** on all three pools before any variant was computed. With seed 0 and the locked tie order, the rank-averaged and
top-10 points of all four rows, the rank-averaged per-unit medians, the three caption contrasts and their intervals, and the two
top-10 order-free contrasts equal `results/h28/read-*.json` and `order-free-*.json` (140 values, largest difference 6e-17). `decide`
gives the stored word on each pool. The per-unit means add up to the row score in every draw and metric (largest error 1e-16). With
the reverse tie order, rank-averaged caption minus B3-behaviour equals code audit r37's `r1_ties_reversed` (largest difference
4.3e-7, r37 rounds to 6 decimals), and top-10 does not change (0.0).

**Rechecked after a restart.** The first session stopped at the usage limit after the protocol and run commits. This session merged
them, reran `run.py` (identical `results.json` except the run time), reran the tests (6 passed), and added `check.py`: a recount
with plain set arithmetic that shares no code with `run.py` or the scorer. It matches all 60 point scores (3 pools, 5 rows, 4
metrics; largest difference 6e-17; corrected from 72 and 6 rows by code audit r40). Its own pair bootstrap (seed 4848) puts
every caption-minus-B3-behaviour end within twice the locked end's Monte Carlo range (`check.log`).

Terms. *Lead* = caption row minus B3-behaviour. *Rank-averaged* (locked) = the mean over k = 1..10 of the best Jaccard among a
row's first k distinct groups; *top-k* = that best Jaccard at k alone. *Percentile* (locked) = 95% pair bootstrap, 2,000 draws,
seed 0. *BCa* = bias-corrected and accelerated interval. *3a* = percentile with one pair on one seed as the cluster; *3b* =
two-stage percentile (pairs, then seed copies within each drawn pair). *MC range* = the spread of a locked end over bootstrap
seeds 0 to 5 (Monte Carlo error). P5 = seeds 27 to 31 (primary), P3 = 27 to 29, P2 = 30 + 31.

## Answers

1. **Metric: on P5 the lead includes 0 on three of the four metrics and is above 0 only on top-10.** Rank-averaged +0.021
   [-0.027, 0.062], top-1 +0.014 [-0.015, 0.034], top-5 +0.009 [-0.055, 0.070], top-10 +0.106 [0.033, 0.174]. The top-10
   number was already known from H28's order-free check; top-1 and top-5 are new. The per-unit tables show where the top-10
   lead comes from. In four of P5's six caption runs (all six on P2) the best match for Animals and PedestriansOnRoad sits in
   groups 6 to 10 (Animals 0.066 to 0.068 at top-5, 0.636 at top-10), which the rank-averaged metric weights least. P2's `replicates` is metric-dependent
   in the same way: the lead is +0.002 at top-1 and -0.041 at top-5, then +0.118 at top-10.
2. **Interval method: on P5 every metric gives the same side under all four methods** (method-stable, 8 of 8), and no BCa end is
   unstable on any pool, row or metric. The method changes a side in two places. On P3, 3a puts rank-averaged, top-1 and top-5
   above 0. 3a treats a pair's seeds as independent, which prereg A1 rules out for a locked read, and its ends move beyond Monte
   Carlo error in every P3 cell. On P2 with the reverse tie order, BCa [-0.006, 0.086] and 3b [-0.005, 0.108] include 0 where the
   percentile interval [0.005, 0.097] is above 0. **Monte Carlo error is small next to these moves:** the locked P5
   rank-averaged ends move by at most 0.006 (lower) and 0.004 (upper) over seeds 0 to 5, and no percentile cell on any pool changes its word with the
   seed. Code audit r40 reran BCa, 3a and 3b on five more streams: with reversed ties, P3's rank-averaged 3a lower end is +0.0012
   here and -0.0009 to +0.0001 on the other five, so that cell is `not_shown` on three of six streams.
3. **Tie order: it moves only the rank-averaged score**, by -0.005 (P5), -0.004 (P3) and -0.011 (P2) on the caption row. Top-1,
   top-5 and top-10 points do not change on any pool. Only the P3 top-5 ends move (0.002 and 0.004), by less than their Monte
   Carlo range. Every
   side is tie-stable on P5 and P3. On P2 the reverse order changes the side for BCa and 3b only (item 2).
4. **Decision table: on P5 the locked metric gives `not_shown` under every method, tie order and bootstrap seed.** 32 of the 96
   variant cells give another word than the stored one: P5 8 (all top-10, `replicates`), P3 6 (all 3a, `replicates`), P2 18 (top-1
   and top-5 everywhere, plus BCa and 3b on rank-averaged with reversed ties, all `not_shown`). None of these is a reading.

## 1. Metric

Point scores (seed 0, full pool). The caption column is the locked tie order; reversed ties change only rank-averaged.

| Pool | Metric | Caption | Caption, reversed ties | B3-behaviour | B3-infraction | m23 |
|---|---|---:|---:|---:|---:|---:|
| P5 | rank-averaged | 0.167 | 0.162 | 0.147 | 0.168 | 0.216 |
| P5 | top-1 | 0.071 | 0.071 | 0.058 | 0.036 | 0.057 |
| P5 | top-5 | 0.129 | 0.129 | 0.120 | 0.205 | 0.240 |
| P5 | top-10 | 0.297 | 0.297 | 0.191 | 0.205 | 0.269 |
| P3 | rank-averaged | 0.200 | 0.197 | 0.149 | 0.178 | 0.234 |
| P3 | top-1 | 0.096 | 0.096 | 0.066 | 0.043 | 0.064 |
| P3 | top-5 | 0.209 | 0.209 | 0.125 | 0.211 | 0.262 |
| P3 | top-10 | 0.255 | 0.255 | 0.202 | 0.216 | 0.311 |
| P2 | rank-averaged | 0.228 | 0.217 | 0.172 | 0.207 | 0.220 |
| P2 | top-1 | 0.082 | 0.082 | 0.079 | 0.044 | 0.083 |
| P2 | top-5 | 0.162 | 0.162 | 0.202 | 0.239 | 0.262 |
| P2 | top-10 | 0.343 | 0.343 | 0.225 | 0.239 | 0.283 |

Caption minus each rival, locked percentile interval, locked tie order. The rank-averaged rows are H28's stored cells; the top-10
minus B3-behaviour and minus m23 cells are H28's order-free cells.

| Pool | Metric | minus B3-behaviour | minus B3-infraction | minus m23 |
|---|---|---|---|---|
| P5 | rank-averaged | +0.021 [-0.027, +0.062] | -0.000 [-0.038, +0.036] | -0.048 [-0.108, +0.021] |
| P5 | top-1 | +0.014 [-0.015, +0.034] | +0.035 [+0.001, +0.060] | +0.014 [-0.015, +0.033] |
| P5 | top-5 | +0.009 [-0.055, +0.070] | -0.076 [-0.131, -0.009] | -0.111 [-0.177, -0.010] |
| P5 | top-10 | +0.106 [+0.033, +0.174] | +0.092 [+0.016, +0.162] | +0.027 [-0.078, +0.126] |
| P3 | rank-averaged | +0.051 [-0.061, +0.121] | +0.023 [-0.049, +0.083] | -0.034 [-0.111, +0.053] |
| P3 | top-1 | +0.030 [-0.010, +0.064] | +0.054 [+0.007, +0.094] | +0.033 [-0.006, +0.066] |
| P3 | top-5 | +0.084 [-0.071, +0.179] | -0.002 [-0.079, +0.075] | -0.054 [-0.148, +0.054] |
| P3 | top-10 | +0.053 [-0.102, +0.141] | +0.039 [-0.121, +0.123] | -0.056 [-0.178, +0.063] |
| P2 | rank-averaged | +0.056 [+0.013, +0.111] | +0.022 [-0.022, +0.070] | +0.009 [-0.061, +0.093] |
| P2 | top-1 | +0.002 [-0.020, +0.023] | +0.037 [+0.012, +0.060] | -0.002 [-0.024, +0.019] |
| P2 | top-5 | -0.041 [-0.106, +0.029] | -0.077 [-0.140, -0.017] | -0.100 [-0.183, +0.024] |
| P2 | top-10 | +0.118 [+0.047, +0.218] | +0.104 [+0.027, +0.204] | +0.060 [-0.057, +0.199] |

Per-unit means behind the caption and B3-behaviour scores (caption / B3-behaviour). For the caption row each value is the unit's
score in the median run, or the mean of the two middle runs, so the column mean equals the row score. B3-infraction, m23 and the
reversed-tie caption are in `results.json` (`per_unit`).

P5

| Unit | rank-averaged | top-1 | top-5 | top-10 |
|---|---:|---:|---:|---:|
| Animals | 0.196 / 0.192 | 0.000 / 0.076 | 0.067 / 0.076 | 0.636 / 0.308 |
| BadParking | 0.124 / 0.136 | 0.000 / 0.051 | 0.105 / 0.146 | 0.195 / 0.146 |
| CustomObstacles | 0.352 / 0.163 | 0.340 / 0.145 | 0.410 / 0.174 | 0.343 / 0.183 |
| FullyBlocked | 0.159 / 0.062 | 0.147 / 0.055 | 0.217 / 0.066 | 0.173 / 0.066 |
| PedestrianCrowd | 0.084 / 0.166 | 0.006 / 0.003 | 0.025 / 0.185 | 0.218 / 0.185 |
| PedestriansOnRoad | 0.202 / 0.186 | 0.000 / 0.059 | 0.016 / 0.059 | 0.448 / 0.312 |
| RightConstruction | 0.056 / 0.121 | 0.006 / 0.014 | 0.064 / 0.133 | 0.064 / 0.133 |

P3

| Unit | rank-averaged | top-1 | top-5 | top-10 |
|---|---:|---:|---:|---:|
| BadParking | 0.116 / 0.148 | 0.000 / 0.047 | 0.069 / 0.148 | 0.215 / 0.182 |
| CustomObstacles | 0.333 / 0.167 | 0.331 / 0.147 | 0.333 / 0.176 | 0.331 / 0.197 |
| FullyBlocked | 0.194 / 0.086 | 0.142 / 0.053 | 0.194 / 0.100 | 0.142 / 0.100 |
| PedestriansOnRoad | 0.288 / 0.211 | 0.000 / 0.065 | 0.360 / 0.065 | 0.500 / 0.357 |
| RightConstruction | 0.070 / 0.136 | 0.008 / 0.018 | 0.087 / 0.136 | 0.089 / 0.176 |

P2

| Unit | rank-averaged | top-1 | top-5 | top-10 |
|---|---:|---:|---:|---:|
| Animals | 0.287 / 0.329 | 0.029 / 0.096 | 0.061 / 0.429 | 0.636 / 0.429 |
| BadParking | 0.131 / 0.107 | 0.067 / 0.060 | 0.138 / 0.105 | 0.143 / 0.118 |
| CustomObstacles | 0.389 / 0.158 | 0.212 / 0.128 | 0.421 / 0.155 | 0.421 / 0.200 |
| FullyBlocked | 0.142 / 0.076 | 0.100 / 0.061 | 0.151 / 0.074 | 0.151 / 0.128 |
| PedestriansOnRoad | 0.194 / 0.191 | 0.000 / 0.052 | 0.038 / 0.250 | 0.364 / 0.250 |

A caption row's per-unit values need not grow with k, because the median run can differ between metrics (P3 CustomObstacles
0.333 at top-5, 0.331 at top-10). The caption leads at top-1 on CustomObstacles and FullyBlocked on every pool. On P5 the first
group of four of the six runs, both middle ones among them, matches nothing in Animals, BadParking and PedestriansOnRoad
(0.000; code audit r40), where B3-behaviour's first group does (0.051 to 0.076).
Per run on P5 (full pool), the best Animals match is 0.066 to 0.068 at top-5 and 0.636 at top-10 in four runs, and 0.298 at both
in the other two; PedestriansOnRoad is 0.014 to 0.021 and 0.414 to 0.448 in the same four, and 0.302 at both in the other two.

## 2. Interval method (lead only; the other contrasts are in `results.json`)

Locked tie order. "(lo)", "(hi)" mark an end that moves from the locked end by more than that end's MC range (beyond Monte Carlo
error); a smaller move is not read as a difference. The ruler is the percentile method's MC range, as the protocol fixed. With
each variant's own range over six streams added (code audit r40), 10 of 28 BCa, 34 of 40 3a and 12 of 30 3b flags remain.

| Pool | Metric | Percentile (locked) | BCa | 3a pair-and-seed | 3b two-stage | MC range lower / upper | MC SD lower / upper | BCa z0 / a |
|---|---|---|---|---|---|---|---|---|
| P5 | rank-averaged | +0.021 [-0.027, +0.062] | [-0.029, +0.060] | [-0.004, +0.046] (lo/hi) | [-0.032, +0.068] (hi) | 0.0058 / 0.0035 | 0.0022 / 0.0014 | -0.001 / -0.015 |
| P5 | top-1 | +0.014 [-0.015, +0.034] | [-0.009, +0.038] (lo/hi) | [-0.001, +0.026] (lo/hi) | [-0.016, +0.035] | 0.0017 / 0.0010 | 0.0008 / 0.0002 | +0.247 / +0.007 |
| P5 | top-5 | +0.009 [-0.055, +0.070] | [-0.074, +0.061] (lo/hi) | [-0.024, +0.046] (lo/hi) | [-0.063, +0.079] (hi) | 0.0093 / 0.0042 | 0.0032 / 0.0018 | -0.117 / -0.016 |
| P5 | top-10 | +0.106 [+0.033, +0.174] | [+0.027, +0.170] (lo) | [+0.064, +0.147] (lo/hi) | [+0.022, +0.183] (lo/hi) | 0.0064 / 0.0055 | 0.0028 / 0.0023 | -0.025 / -0.023 |
| P3 | rank-averaged | +0.051 [-0.061, +0.121] | [-0.082, +0.117] | [+0.004, +0.102] (lo/hi) | [-0.054, +0.125] | 0.0281 / 0.0057 | 0.0102 / 0.0027 | -0.043 / -0.008 |
| P3 | top-1 | +0.030 [-0.010, +0.064] | [-0.008, +0.066] (hi) | [+0.006, +0.052] (lo/hi) | [-0.011, +0.066] (hi) | 0.0037 / 0.0019 | 0.0016 / 0.0008 | +0.087 / -0.005 |
| P3 | top-5 | +0.084 [-0.071, +0.179] | [-0.065, +0.183] | [+0.015, +0.154] (lo/hi) | [-0.053, +0.184] | 0.0386 / 0.0063 | 0.0156 / 0.0024 | +0.029 / -0.004 |
| P3 | top-10 | +0.053 [-0.102, +0.141] | [-0.142, +0.131] (lo/hi) | [-0.007, +0.118] (lo/hi) | [-0.086, +0.151] (hi) | 0.0220 / 0.0070 | 0.0094 / 0.0028 | -0.061 / -0.029 |
| P2 | rank-averaged | +0.056 [+0.013, +0.111] | [+0.003, +0.101] (lo/hi) | [+0.014, +0.106] (hi) | [+0.003, +0.122] (lo/hi) | 0.0055 / 0.0037 | 0.0020 / 0.0014 | -0.171 / -0.011 |
| P2 | top-1 | +0.002 [-0.020, +0.023] | [-0.018, +0.025] (hi) | [-0.017, +0.023] (lo) | [-0.022, +0.027] (lo/hi) | 0.0023 / 0.0014 | 0.0009 / 0.0005 | +0.092 / -0.002 |
| P2 | top-5 | -0.041 [-0.106, +0.029] | [-0.110, +0.026] | [-0.100, +0.028] (lo) | [-0.120, +0.048] (lo/hi) | 0.0057 / 0.0051 | 0.0022 / 0.0014 | -0.073 / +0.017 |
| P2 | top-10 | +0.118 [+0.047, +0.218] | [+0.026, +0.193] (lo/hi) | [+0.051, +0.202] (hi) | [+0.035, +0.237] (lo/hi) | 0.0068 / 0.0103 | 0.0028 / 0.0044 | -0.169 / -0.040 |

- **BCa.** Every level lies between 0.006 and 0.994, so no end rests on fewer than 10 draws (no "unstable" flag on any of the 72
  cells). z0 runs from -0.18 to +0.25. On P2 rank-averaged and top-10 (z0 -0.17 to -0.18) it pulls both ends down.
- **3a** is narrower than the locked interval in every cell, and both of its ends move beyond Monte Carlo error in 16 of the 24
  lead cells. P5 has 497 pair-and-seed clusters against 100 pairs, P3 298 and P2 199.
- **3b** is wider than the locked interval in 18 of the 24 lead cells (not P3 rank-averaged, top-5 and top-10, where the locked
  lower end is the noisiest); its upper end moves beyond Monte Carlo error in 19 of 24.
- **Monte Carlo.** The largest MC range of any locked end on any pool, contrast and metric is 0.041 (P3 lead, top-5 lower end,
  reversed ties). P3's lead lower ends on rank-averaged, top-5 and top-10 are the noisiest (0.022 to 0.041). Every cell keeps one
  word over seeds 0 to 5.

## 3. Tie order

Reversed equal-size caption groups (r37's `flip_ties`). Only the cells that differ from section 2 are listed. Top-1 and top-10
cells are identical on every pool. Top-5 is identical on P5 and P2, and on P3 its point is unchanged while its percentile, 3a and 3b
ends move by at most 0.004 and its BCa lower end by 0.012 (code audit r40).

| Pool | Metric | Percentile (locked) | BCa | 3a pair-and-seed | 3b two-stage | MC range lower / upper |
|---|---|---|---|---|---|---|
| P5 | rank-averaged | +0.016 [-0.029, +0.059] | [-0.043, +0.053] (lo/hi) | [-0.008, +0.042] (lo/hi) | [-0.033, +0.065] (lo/hi) | 0.0048 / 0.0032 |
| P3 | rank-averaged | +0.047 [-0.065, +0.117] | [-0.088, +0.112] | [+0.001, +0.097] (lo/hi) | [-0.056, +0.121] (hi) | 0.0295 / 0.0046 |
| P3 | top-5 | +0.084 [-0.069, +0.183] | [-0.076, +0.180] | [+0.016, +0.154] (lo/hi) | [-0.052, +0.189] | 0.0409 / 0.0071 |
| P2 | rank-averaged | +0.045 [+0.005, +0.097] | [-0.006, +0.086] (lo/hi) | [+0.006, +0.093] (hi) | [-0.005, +0.108] (lo/hi) | 0.0043 / 0.0032 |

The P5, P3 and P2 rank-averaged percentile cells are r37's (gate). Every side is tie-stable except P2 rank-averaged under BCa and
3b, which go from above 0 to includes 0. On P2 the reverse order moves the caption's Animals score from 0.287 to 0.230.

## 4. Decision table (lead)

Side of zero, then the word H28's `decide` gives that interval with the pool's routes and units. Bold = differs from the stored
word (P5 `not_shown` locked; P3 `not_shown` and P2 `replicates` secondary). **Caveat: the locked word on P5 is the only one that
counts. A differing word is arithmetic on a variant, not a reading, and no interval here is corrected for the many that were
computed (288 method intervals, plus 360 at the other bootstrap seeds).**

| Pool (stored word) | Ties | Metric | Percentile | BCa | 3a | 3b |
|---|---|---|---|---|---|---|
| P5 (not_shown) | locked | rank-averaged | includes, not_shown | includes, not_shown | includes, not_shown | includes, not_shown |
| P5 (not_shown) | locked | top-1 | includes, not_shown | includes, not_shown | includes, not_shown | includes, not_shown |
| P5 (not_shown) | locked | top-5 | includes, not_shown | includes, not_shown | includes, not_shown | includes, not_shown |
| P5 (not_shown) | locked | top-10 | above, **replicates** | above, **replicates** | above, **replicates** | above, **replicates** |
| P5 (not_shown) | reversed | rank-averaged | includes, not_shown | includes, not_shown | includes, not_shown | includes, not_shown |
| P5 (not_shown) | reversed | top-1 | includes, not_shown | includes, not_shown | includes, not_shown | includes, not_shown |
| P5 (not_shown) | reversed | top-5 | includes, not_shown | includes, not_shown | includes, not_shown | includes, not_shown |
| P5 (not_shown) | reversed | top-10 | above, **replicates** | above, **replicates** | above, **replicates** | above, **replicates** |
| P3 (not_shown) | locked | rank-averaged | includes, not_shown | includes, not_shown | above, **replicates** | includes, not_shown |
| P3 (not_shown) | locked | top-1 | includes, not_shown | includes, not_shown | above, **replicates** | includes, not_shown |
| P3 (not_shown) | locked | top-5 | includes, not_shown | includes, not_shown | above, **replicates** | includes, not_shown |
| P3 (not_shown) | locked | top-10 | includes, not_shown | includes, not_shown | includes, not_shown | includes, not_shown |
| P3 (not_shown) | reversed | rank-averaged | includes, not_shown | includes, not_shown | above, **replicates** | includes, not_shown |
| P3 (not_shown) | reversed | top-1 | includes, not_shown | includes, not_shown | above, **replicates** | includes, not_shown |
| P3 (not_shown) | reversed | top-5 | includes, not_shown | includes, not_shown | above, **replicates** | includes, not_shown |
| P3 (not_shown) | reversed | top-10 | includes, not_shown | includes, not_shown | includes, not_shown | includes, not_shown |
| P2 (replicates) | locked | rank-averaged | above, replicates | above, replicates | above, replicates | above, replicates |
| P2 (replicates) | locked | top-1 | includes, **not_shown** | includes, **not_shown** | includes, **not_shown** | includes, **not_shown** |
| P2 (replicates) | locked | top-5 | includes, **not_shown** | includes, **not_shown** | includes, **not_shown** | includes, **not_shown** |
| P2 (replicates) | locked | top-10 | above, replicates | above, replicates | above, replicates | above, replicates |
| P2 (replicates) | reversed | rank-averaged | above, replicates | includes, **not_shown** | above, replicates | includes, **not_shown** |
| P2 (replicates) | reversed | top-1 | includes, **not_shown** | includes, **not_shown** | includes, **not_shown** | includes, **not_shown** |
| P2 (replicates) | reversed | top-5 | includes, **not_shown** | includes, **not_shown** | includes, **not_shown** | includes, **not_shown** |
| P2 (replicates) | reversed | top-10 | above, replicates | above, replicates | above, replicates | above, replicates |

Protocol descriptions (lead): P5 is metric-dependent (top-10 alone above 0) and method-, tie- and seed-stable. P3 is
metric-dependent under 3a only (top-10 includes 0, the others above), method-dependent through 3a on three metrics, and tie- and
seed-stable. P2 is metric-dependent everywhere (top-1 and top-5 include 0), method-dependent on reversed-tie rank-averaged, and
tie-dependent on rank-averaged under BCa and 3b. It is seed-stable.

**Secondary contrasts (descriptive).** Caption minus B3-infraction and minus m23 are in `results.json` under every method and tie
order. On the locked metric no side differs from H28's percentile cells except caption minus m23 on P5 under 3a, which is below 0
([-0.082, -0.013]; reversed ties [-0.085, -0.017]). Under other metrics: top-5 puts the caption below B3-infraction on P5 and P2
and below m23 on P5, under every method. Top-1 puts it above B3-infraction on all three pools, except 3b on P5 (lower end
-0.0002; within Monte Carlo error, code audit r40).

## Deviations and slips

- Added beyond the protocol: `check.py` (independent recount), and the per-unit note on where the top-10 lead sits. Neither
  changes a reading.
- The protocol estimated under 10 minutes; the run takes about 3 seconds. In the rerun `nice` was refused by the laptop sandbox
  (`setpriority: Operation not permitted`). The run used about 3 CPU seconds, so it does not matter.
- The first attempt stopped at the usage limit after both commits and before this report. Nothing in the protocol or the run was
  changed after the restart.

## What this cannot show

- No metric, method or tie order is shown to be calibrated on these pools, and none is preferred. The locked choices were fixed
  before H28's data; picking another one now would be choosing a read after seeing it.
- Top-1 and top-5 were in no plan. Top-1 favours rows whose first group is large; it describes where matches sit, not a fairer
  score.
- BCa's calibration on a caption contrast is unknown (it overcorrected m23's floor ratio on 50-pair sub-pools).
- The pools overlap and share the same 100 pairs, so the three pools are not three results.
- The test pools and the other models are not covered: their caption groups are not on this laptop.

## Proposed line for `research/findings.md` (item 1; not edited here)

> Post hoc (D48, protocol ff9cc553, measured, `results/h21/d48-h28-metric-interval/report.md`): H28's five-seed `not_shown`
> holds under all four interval methods (percentile, BCa, pair-and-seed and two-stage clusters), both tie orders and six
> bootstrap seeds on the locked rank-averaged metric, and at top-1 (+0.014 [-0.015, 0.034]) and top-5 (+0.009 [-0.055, 0.070]);
> only top-10 puts it above 0 (+0.106 [0.033, 0.174], known from H28), where the caption's best matches for Animals and
> PedestriansOnRoad sit in groups 6 to 10 in four of six runs. P2's `replicates` is +0.002 at top-1 and -0.041 at top-5 and includes 0 under BCa and
> two-stage clusters with reversed ties; P3's `not_shown` turns only under pair-and-seed clusters, which prereg A1 rules out.

It would raise the count of post hoc checks by one (45 in `docs/mock-paper/neurips/main.tex` on this branch; D46's pending line
would also add one).

## Reproduce

```bash
OMP_NUM_THREADS=2 PYTHONPATH=src /opt/miniconda3/bin/python results/h21/d48-h28-metric-interval/run.py    # results.json, run.log
PYTHONPATH=src /opt/miniconda3/bin/python results/h21/d48-h28-metric-interval/check.py                   # check.log
PYTHONPATH=src /opt/miniconda3/bin/python -m pytest -q tests/test_d48_h28_metric_interval.py
```
