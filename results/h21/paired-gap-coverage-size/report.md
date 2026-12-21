# D41: does D39's paired-gap coverage finding depend on sub-pool size? (result)

**Post hoc, descriptive.** Protocol: `protocol.md` (6629ece9), committed alone before `run.py` existed and before any
gap, interval or coverage below was computed. Code: `run.py` and `tests/test_paired_gap_coverage_size.py`
(52e65e20); `run.py` imports D39's `run.py` and changes only the sub-pool size, the counts and the seeds. Outputs:
`results.json` (gates, the 200 per-sub-pool records for both arms, per-size summaries and readings, D39's middle
point), `shards/` (kept) and `run.log`. Every number below is **measured** by that run unless it is marked "recorded"
(copied from D39's report or `results.json`). This is a rescore of logged routes, not a try: no method is chosen,
tuned or ranked, the `VARIANTS.md` count does not change, H27's locked `no_conclusion` stays, and no stored axis file
changed (every refit wrote to a temporary folder, deleted after use). Dev data only; nothing read `gaps/sealed/` or any
UniAD file.

The target is D39's: the gap between two pools' floor ratios, H21b (593 routes) minus three-seed H27 (589 routes),
for m23, m40 and B3-behaviour (an unsearched baseline, the control). The "truth" is the full-pool gap with the stored
axes (m23 −0.6706, m40 −0.1311, B3-behaviour −0.2961). D39 used 300 sub-pools of 50 of the 100 pairs. This run used
100 sub-pools of 30 pairs and 100 of 70 pairs, the same pairs in both pools, the rows refit on each sub-pool, and
1,000 pair-bootstrap draws per sub-pool. A **miss** is a sub-pool whose interval does not hold the truth: a lower-end
miss (L) has the truth below the interval, an upper-end miss (U) above it. A calibrated 95% interval misses about
2.5% of the time on each side.

## Answer

- **By the rule fixed in advance, outcome 1: the finding does not depend on size, but the reading is not clear.**
  At 70 pairs, the size nearest D34's 100, BCa's upper end on m23's gap **sits too low** on rescaled ends: the truth
  was above it in 14 of 100 sub-pools (0.140, Bonferroni interval [0.060, 0.260], against 0.025). That is case 1, the
  same as D39's 50-pair reading. At 30 pairs it is case 1 too (11 of 100, [0.041, 0.223]), so the call holds **from 30
  to 70 pairs** on rescaled ends.
- **At 70 pairs the call rests on the rescaling.** On raw ends BCa's m23 upper end missed in 7 of 100
  ([0.019, 0.171]), which includes 0.025, so raw ends give case 3 ("the test does not decide between the methods").
  The protocol's tiebreaker asks which ends the 70-pair spread ratio favours. m23's real SD over its mean bootstrap
  SD is 0.518 / 0.488 = 1.06, nearer 1 than the rescaling factor c = 0.548, so it **favours the raw ends**, the ones
  that do not make the call. Stated plainly: the formal outcome is 1, but at 70 pairs the more fitting ends do not
  show BCa's upper end too low.
- **Does D39's reading of D34 stand?** By the fixed rule, yes: at the size nearest 100 pairs, BCa's m23 upper end is
  still called too low on the primary (rescaled) ends, so BCa's "below 0" for D34's 100-pair gap still lacks a
  calibrated upper end, and "three seeds above H21b" stays not supported. The support is weaker than at 50 pairs,
  where D39's raw ends gave the same case (recorded). The test does not show that D34's own 100-pair BCa interval is
  too low (see "What it cannot show").
- **The control does not repeat it at 30 or 70 pairs.** B3-behaviour's basic and BCa upper ends are not shown off at
  either size (BCa 4 of 100 at both), so by D39's rule the m23 result is read as **specific to m23**, not a property of
  the interval methods on this pair of pools. D39's full 300 sub-pools read "a property of the methods" (recorded);
  on its first 100 sub-pools the control also reads "specific to m23" (B3-behaviour BCa 7 of 100).
- **No method is calibrated on m23's gap at any size.** Two-sided, on rescaled ends, the only calibrated refit cell
  in 18 is the percentile interval on m40 at 30 pairs (0.950). At 70 pairs no refit cell is calibrated on rescaled
  ends. On raw ends at 70 pairs the percentile interval on m23 reads 0.950 [0.857, 0.990], calibrated.
  *Note, 2026-12-20 (consistency r7):* the bold claim holds on rescaled ends only. On raw ends m23's percentile
  interval is calibrated at 70 pairs (0.950, as this bullet says) and at 30 pairs (0.890), so "at any size" needs
  "on rescaled ends". No reading changes.

## m23's gap: miss rates by size, method and end (refit arm)

Counts of misses, share and the Bonferroni interval (99.44%, nine cells per size). **Bold**: the end sits too high
(lower) or too low (upper). The 50-pair rows are D39's (B = 2,000), at N = 300 (recorded) and recounted on its first
100 sub-pools so that N matches.

**Rescaled ends** (primary; each end moved toward the sub-pool's gap point by c = √(1 − f)):

| Pairs (c) | N | Percentile L | Percentile U | Basic L | Basic U | BCa L | BCa U |
|---|---:|---|---|---|---|---|---|
| 30 (0.837) | 100 | **23** 0.230 [0.126, 0.365] | 0 0.000 [0.000, 0.057] | **31** 0.310 [0.190, 0.451] | **10** 0.100 [0.035, 0.211] | **27** 0.270 [0.157, 0.408] | **11** 0.110 [0.041, 0.223] |
| 50 (0.707), first 100 | 100 | **16** 0.160 [0.074, 0.284] | 2 0.020 [0.001, 0.096] | **26** 0.260 [0.149, 0.398] | **12** 0.120 [0.047, 0.236] | **24** 0.240 [0.133, 0.376] | **13** 0.130 [0.054, 0.248] |
| 50 (0.707), D39 | 300 | **52** 0.173 | 2 0.007 | **79** 0.263 | **33** 0.110 | **70** 0.233 | **37** 0.123 [0.076, 0.185] |
| 70 (0.548) | 100 | **20** 0.200 [0.103, 0.331] | 7 0.070 [0.019, 0.171] | **24** 0.240 [0.133, 0.376] | **12** 0.120 [0.047, 0.236] | **16** 0.160 [0.074, 0.284] | **14** 0.140 [0.060, 0.260] |

**Raw ends** (secondary):

| Pairs | N | Percentile L | Percentile U | Basic L | Basic U | BCa L | BCa U |
|---|---:|---|---|---|---|---|---|
| 30 | 100 | **11** 0.110 [0.041, 0.223] | 0 0.000 [0.000, 0.057] | **26** 0.260 | 8 0.080 [0.024, 0.184] | **25** 0.250 | **9** 0.090 [0.029, 0.198] |
| 50, first 100 | 100 | 7 0.070 [0.019, 0.171] | 0 0.000 | **19** 0.190 | **10** 0.100 [0.035, 0.211] | **18** 0.180 | **11** 0.110 [0.041, 0.223] |
| 50, D39 | 300 | **21** 0.070 | 0 0.000 (too wide) | **55** 0.183 | **23** 0.077 | **53** 0.177 | **29** 0.097 |
| 70 | 100 | 5 0.050 [0.010, 0.143] | 0 0.000 | 8 0.080 [0.024, 0.184] | 5 0.050 [0.010, 0.143] | **10** 0.100 [0.035, 0.211] | 7 0.070 [0.019, 0.171] |

The case per size (D39's `reading`, refit arm): 30 pairs case 1 on both ends (clear); 50 pairs case 1 on both ends at
N = 300 (recorded) and at N = 100; 70 pairs case 1 on rescaled ends and case 3 on raw ends (not clear). With N = 100,
"too low" needs at least 9 misses and "too wide" cannot be called (0 of 100 gives [0, 0.057]), as the protocol said.

## All nine cells per size, refit arm, rescaled ends

Two-sided coverage with its Bonferroni interval and call; then L and U counts. A calibrated interval reads about
0.95; 2.5; 2.5.

**30 pairs** (173 to 180 H21b routes, 172 to 180 three-seed routes per sub-pool):

| Row | Percentile | Basic | BCa |
|---|---|---|---|
| m23 | 0.770 [0.635, 0.874]; L **23**; U 0 | 0.590 [0.447, 0.723]; L **31**; U **10** | 0.620 [0.477, 0.750]; L **27**; U **11** |
| m40 | 0.950 [0.857, 0.990], calibrated; L 3; U 2 | 0.570 [0.427, 0.705]; L **25**; U **18** | 0.600 [0.457, 0.732]; L **21**; U **19** |
| B3-behaviour | 0.830 [0.704, 0.919]; L **16**; U 1 | 0.720 [0.581, 0.835]; L **24**; U 4 | 0.680 [0.538, 0.801]; L **28**; U 4 |

**70 pairs** (413 to 419 H21b routes, 409 to 418 three-seed routes):

| Row | Percentile | Basic | BCa |
|---|---|---|---|
| m23 | 0.730 [0.592, 0.843]; L **20**; U 7 | 0.640 [0.497, 0.767]; L **24**; U **12** | 0.700 [0.559, 0.818]; L **16**; U **14** |
| m40 | 0.800 [0.669, 0.897]; L 5; U **15** | 0.620 [0.477, 0.750]; L **15**; U **23** | 0.600 [0.457, 0.732]; L **14**; U **26** |
| B3-behaviour | 0.600 [0.457, 0.732]; L **39**; U 1 | 0.330 [0.207, 0.472]; L **64**; U 3 | 0.460 [0.322, 0.602]; L **50**; U 4 |

Every cell not marked calibrated under-covers. On raw ends at 70 pairs the percentile m23 (0.950) and m40 (0.990)
cells and the basic (0.900) and BCa (0.880) m40 cells are calibrated; the rest under-cover. On raw ends at 30 pairs the
percentile cells are calibrated in all three rows (0.890, 0.990, 0.890).

## Why the rescaled and raw ends disagree at 70 pairs (descriptive)

Means over sub-pools. "Real shift" is the sub-pool gap point minus the truth; "bootstrap shift" is the bootstrap
median minus the point; "spread ratio" is the SD of the real gap points over the mean bootstrap SD, which the
rescaling assumes equals c. 50-pair values are D39's first 100 sub-pools.

| Row | Arm | Pairs | Real shift | Bootstrap shift | Spread ratio (c) | Mean BCa z0 |
|---|---|---:|---:|---:|---:|---:|
| m23 | refit | 30 | +0.364 | +0.092 | 0.748 / 0.567 = 1.32 (0.84) | −0.17 |
|  |  | 50 | +0.161 | +0.098 | 0.656 / 0.542 = 1.21 (0.71) | −0.18 |
|  |  | 70 | +0.078 | +0.092 | 0.518 / 0.488 = 1.06 (0.55) | −0.20 |
|  | fixed | 30 | +0.260 | +0.097 | 0.660 / 0.496 = 1.33 (0.84) | −0.23 |
|  |  | 70 | +0.068 | +0.092 | 0.359 / 0.494 = 0.73 (0.55) | −0.21 |
| m40 | refit | 30 | +0.155 | −0.016 | 1.33 | +0.03 |
|  |  | 70 | −0.146 | +0.031 | 1.00 | −0.06 |
| B3-behaviour | refit | 30 | +0.222 | +0.043 | 1.10 | −0.08 |
|  |  | 70 | +0.307 | −0.021 | 0.93 | +0.13 |

- **The rescaling fits no row at any size.** The refit spread ratio is 0.93 to 1.33 against c = 0.84 and 0.55. At
  70 pairs the gap of a sub-pool that shares 70 of the truth's 100 pairs still varies as much as the bootstrap says an
  unlimited-supply pool would (1.06), because refitting the axes on each sub-pool adds spread. Shrinking the ends by
  0.548 then makes every rescaled refit interval too narrow, and every rescaled refit cell under-covers. That is why
  the 70-pair upper-end call holds on rescaled ends and not on raw ones.
- **m23's real shift halves with each step toward the full pool** (+0.36, +0.16, +0.08) while the bootstrap shift
  stays near +0.09. At 70 pairs the two agree, so the 70-pair misses come from spread, not from a shift the bootstrap
  misses.
- **BCa's z0 on m23's gap is negative at every size** (mean −0.17 to −0.20; below 0 in 65 of 100 sub-pools at 30
  pairs and 75 of 100 at 70), the same direction as D34's full-pool −0.40 (recorded). It moves BCa's interval below the
  percentile one, which is why BCa's upper end misses more often than the percentile end at every size.

## Overlap at 70 pairs, and what it cannot show

A 70-pair sub-pool shares 70 of the truth's 100 pairs, so (a) a 70-pair miss is a statement about pools that share
most of their pairs with the truth's pool, not about a 70-pair pool from an unlimited supply; (b) the 70-pair call
holds on rescaled ends only, so it rests on the rescaling, and the measured spread ratio (1.06) says the rescaling
does not fit there; (c) size and overlap move together (f = 0.3, 0.5, 0.7), so the three points do not separate "more
pairs" from "a larger share of a fixed pool", and none of them is D34's setting. **The test cannot say whether D34's
own 100-pair BCa interval is too low.** It says that D39's call survives, on the primary ends, as the sub-pool grows
to 70 pairs, and that at 70 pairs the more fitting raw ends do not repeat it. No trend is read (protocol).

## Fixed-axes arm (descriptive only)

The same draws and floors with each pool's stored full-pool axes. No rule reads it. Rescaled ends, counts of 100:

| Pairs | Row | Percentile | Basic | BCa |
|---|---|---|---|---|
| 30 | m23 | 0.780; L **22**; U 0 | 0.580; L **27**; U **15** | 0.640; L **22**; U **14** |
|  | m40 | 0.880, calibrated; L 2; U **10** | 0.660; L **20**; U **14** | 0.600; L **20**; U **20** |
|  | B3-behaviour | 0.970, calibrated; L 3; U 0 | 0.740; L **10**; U **16** | 0.750; L **9**; U **16** |
| 70 | m23 | 0.930, calibrated; L 5; U 2 | 0.880, calibrated; L 7; U 5 | 0.890, calibrated; L 5; U 6 |
|  | m40 | 0.870; L 6; U 7 | 0.760; L **17**; U 7 | 0.750; L **16**; U **9** |
|  | B3-behaviour | 0.930, calibrated; L 5; U 2 | 0.860; L **11**; U 3 | 0.820; L **11**; U 7 |

Its case is 1 at 30 pairs (clear; BCa m23 U 14 rescaled, 14 raw; control matches m23) and **3 at 70 pairs** (clear;
BCa m23 U 6 rescaled, 3 raw). At 70 pairs, with the axes held at the stored full-pool fit, all three methods are
calibrated on m23's gap on rescaled ends, and on raw ends every one of the 9 cells is calibrated. So at 70 pairs the
upper-end misses in the primary arm come from refitting. The stored axes were fit on the full pool that defines the
truth, which is why D39 made the refit arm primary; this arm is read as "how much comes from refitting", not as a
competing answer.

## Undefined counts

- **Undefined draws:** at 30 pairs, 116 gap draws per row per arm in 28 of 100 sub-pools (at most 21 of 1,000 in one
  sub-pool): H21b contributes 34 (the size test's own H21b count at 30 pairs, recorded: 34) and three-seed 104; a gap
  draw is undefined if either pool's is. At 70 pairs: 0. Each undefined draw is left out of its sub-pool's intervals.
- **Undefined BCa intervals:** 0 of 1,200 (2 sizes × 2 arms × 3 rows × 100).

## Gates and verification

- **Gate 1, refit is the frozen method:** full-pool refits through D39's `refit` equal the stored m23, m40 and
  B3-behaviour axis lists on both pools (6 of 6).
- **Gate 2, truth:** the three full-pool gaps and six pool ratio points equal D39's `results.json` within 1e-9
  (9 values); m23's gap is −0.67.
- **Gate 3, same code path:** this file's sub-pool function at 50 pairs, B = 2,000 and D39's seed prefixes reproduced
  D39's sub-pool 0 record (pairs, route and failing counts, floors, and every gap and per-pool interval value in both
  arms; 273 values) within 1e-9.
- **Gate 4, same sub-pools and streams as the size test:** the pair lists of all 100 sub-pools per size equal the size
  test's (before any shard), and at merge every H21b fixed-axes record (pairs, route and failing counts, floor, and
  every interval value of the three rows) equals the size test's record for the same size and k within 1e-9 (all 200).
- **Tests:** `tests/test_paired_gap_coverage_size.py`, 16 passed (rescaling factors, streams, nine-cell family, job
  order and shard split, the time-stop count, the N = 100 end calls, the size rule's four outcomes and the spread
  tiebreaker, calibrated-cell listing, sub-pool draws); D39's `tests/test_paired_gap_coverage.py` still passes (15).
- **Recount:** an independent script (not `run.py`) recounted every cell of both arms and both sizes from the 200
  records (inside, below, above and undefined counts; Clopper-Pearson intervals at 99.44% from `scipy.stats.beta`),
  rescaled and raw, 72 cells. **0 mismatches.**

## Limits

- **Size and overlap move together;** none of the three sizes is D34's 100-pair setting (above).
- **The truth is a 100-pair value** between these two finite pools, not a population gap.
- **N = 100 and B = 1,000** against D39's 300 and 2,000: wider miss-rate intervals, "too wide" uncallable, more Monte
  Carlo noise in each end.
- **The rescaling is approximate** and fits no row; at 70 pairs the call rests on it.
- **Correlated with the size test** (same H21b sub-pools and streams) and with D39 (the 50-pair point is its data).
- **Units fixed** at each full pool's primary units, as D34 and D39.
- **In-sample.** m23 was selected on H21b; D34's split and D39's result were known before the protocol.

## For review round 44 (not edited here)

The mock paper (`docs/mock-paper/neurips/main.tex`) prints D39 in two places. Neither sentence is made false, but both
say "half pools" / "50-pair sub-pools" only:

- About line 736 (Section 4.2): "a bias-corrected one does not, but post hoc on half pools its lower end sits too high
  and no method is calibrated". A round may add that the call also holds at 30 and 70 pairs on rescaled ends, but at
  70 pairs not on raw ends, which the spread ratio favours (14 and 7 of 100).
- About line 1531 (Appendix E): "whose lower end a post hoc coverage test on 50-pair sub-pools finds too high (37
  misses in 300, against about 8); no method is calibrated on the gap." Same possible addition.

If a round prints D41, r37's rule adds `paired-gap-coverage-size` to the post hoc count (39 to 40) and the Timeline.
This worker did not edit the mock paper.

## Compute

Estimate (protocol): about 10,500 process-seconds, cap 4 CPU-hours. Measured: gate 69 s wall (60 s user); five shard
processes, BLAS pinned to one thread, 30-pair sub-pools 14 to 36 s (mean 22.7), 70-pair sub-pools 55 to 91 s (mean
73.9), 9,661 process-seconds in all (about 2.7 CPU-hours with the gate), about 32 minutes wall time. No shard stopped
for time; all 100 sub-pools per size were read. `nice` was not used (not permitted in the sandbox, as the protocol
says). Disk: `results.json` 2.3 MB, `shards/` 1.4 MB.

Commands:

    PYTHONPATH=src /opt/miniconda3/bin/python results/h21/paired-gap-coverage-size/run.py gate
    for k in 0 1 2 3 4; do PYTHONPATH=src /opt/miniconda3/bin/python results/h21/paired-gap-coverage-size/run.py shard $k 5 2700 & done; wait
    PYTHONPATH=src /opt/miniconda3/bin/python results/h21/paired-gap-coverage-size/run.py merge 5
