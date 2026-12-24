# D42: are the gap-interval methods calibrated at the full 100-pair size? (result)

**Post hoc, descriptive.** Protocol: `protocol.md` (201f1bad, 2026-12-20 21:02 PT), committed alone before `run.py`
and before any gap, interval or coverage below was computed. Code: `run.py` and
`tests/test_paired_gap_double_bootstrap.py` (bddad4a2, 21:05 PT); `run.py` imports D39's code. Outputs (b9631eda):
`results.json` (gates, the 200 per-outer-pool records for both arms, summaries and readings), `shards/` (kept),
`run.log` and `gate.log`. Every number below is **measured** by that run unless it is marked "recorded" (copied from
D39's or D41's report or `results.json`). This is a rescore of logged routes, not a try: no method is chosen, tuned or
ranked, the `VARIANTS.md` count does not change, H27's locked `no_conclusion` stays, and no stored axis file changed
(every refit wrote to a temporary folder, deleted after use). Dev data only; nothing read `gaps/sealed/` or any UniAD
file.

The target is D39's and D41's: the gap between two pools' floor ratios, H21b (593 routes) minus three-seed H27
(589 routes), for m23, m40 and B3-behaviour (an unsearched baseline, the control). The truth is the observed full-pool
gap with the stored axes: m23 −0.6706, m40 −0.1311, B3-behaviour −0.2961. D39 and D41 used real sub-pools of 30, 50
and 70 of the 100 pairs, which cannot reach 100. This run is a **double bootstrap**: it treats the 100 observed pairs
as the population, draws 200 outer pools of 100 pairs with replacement (the same pairs in both pools; about 63
distinct pairs each, measured 54 to 73, mean 63.2), refits the rows on each outer pool, builds each interval from 500
inner draws of that outer pool, and counts how often it misses the observed gap. A **miss** is an outer pool whose
interval does not hold the truth: a lower-end miss (L) has the truth below the interval (the interval sits too high),
an upper-end miss (U) above it (the interval sits too low). A calibrated 95% interval misses about 2.5% of the time on
each side, 5 of 200. Ends are raw (no rescaling), as the protocol fixed.

## Answer

- **By the rule fixed in advance, no method is calibrated at 100 pairs, in any row** (refit arm, primary). Every one
  of the 9 cells has at least one end whose Bonferroni miss-rate interval lies wholly above 0.025, and every cell
  under-covers two-sided (0.62 to 0.89 against 0.95).
- **On m23's gap the failing end is the lower end, for all three methods.** The truth fell below the interval in
  30 (percentile), 43 (basic) and 36 (BCa) of 200 outer pools, against about 5. So at 100 pairs, in the bootstrap
  world, each interval sits too high on m23's gap: it does not reach down to the observed gap often enough.
- **BCa's m23 upper end is not called too low: 12 of 200 (0.060, Bonferroni [0.023, 0.122]).** "Too low" needs 13
  (protocol). Percentile 4 (0.020) and basic 9 (0.045) are not called either. D39's case rule therefore gives
  **case 3**: the test does not decide between the methods at 100 pairs. Fixed in advance for case 3: **D39's reading
  of D34 rests on real sub-pools of 30 to 70 pairs and is not repeated at 100 pairs in the bootstrap world; it is not
  reversed either, since case 3 supports no method's reading.** BCa's 12 is one miss short of the call, so the
  outcome sits on the threshold (see "Monte Carlo error").
  *Note 2026-12-23 (code audit r36):* the count depends on the random draw of the outer points' floors. With those
  floors redrawn from 20 independent streams it is at least 13 (called, case 1) in 18 of them. The stored 12 and case 3
  are what the protocol's seeds give; do not read them as evidence against D39's reading.
- **The control matches m23.** B3-behaviour's upper-end calls equal m23's for every method (none shown off: 0, 6, 6
  of 200), and its lower ends also sit too high (37, 70, 59). By D39's rule the m23 result is read as **a property of
  the interval methods on this pair of pools**, not something specific to m23.
- **With the stored axes held fixed (descriptive arm), all three methods are calibrated on m23's gap** (two-sided
  0.950, 0.910, 0.905; no end called). So the refit arm's failure comes from refitting the rows on each outer pool,
  as D41 found at 70 pairs (recorded). No rule reads this arm.

## m23's gap at 100 pairs, by method and end

Refit arm (primary), raw ends, N = 200. Count, share, Bonferroni interval (99.44%, nine cells per arm). **Bold**: the
end sits too high (lower) or too low (upper).

| Method | Lower-end misses (L) | Upper-end misses (U) | Two-sided coverage | Cell |
|---|---|---|---|---|
| Percentile | **30** 0.150 [0.088, 0.232] | 4 0.020 [0.003, 0.065] | 0.830 [0.745, 0.896] | not calibrated (L) |
| Basic | **43** 0.215 [0.141, 0.305] | 9 0.045 [0.014, 0.102] | 0.740 [0.646, 0.821] | not calibrated (L) |
| BCa | **36** 0.180 [0.112, 0.266] | 12 0.060 [0.023, 0.122] | 0.760 [0.667, 0.838] | not calibrated (L) |

Fixed arm (descriptive), same draws: percentile L 8, U 2; basic L 11, U 7; BCa L 9, U 10; no end called.

## All nine cells per arm

Two-sided coverage with its Bonferroni interval and call; then L and U counts of 200. A calibrated interval reads
about 0.95; 5; 5.

**Refit arm (primary):**

| Row | Percentile | Basic | BCa |
|---|---|---|---|
| m23 | 0.830 [0.745, 0.896]; L **30**; U 4 | 0.740 [0.646, 0.821]; L **43**; U 9 | 0.760 [0.667, 0.838]; L **36**; U 12 |
| m40 | 0.890 [0.815, 0.943]; L 4; U **18** | 0.780 [0.689, 0.855]; L **16**; U **28** | 0.765 [0.673, 0.842]; L **18**; U **29** |
| B3-behaviour | 0.815 [0.728, 0.884]; L **37**; U 0 | 0.620 [0.520, 0.713]; L **70**; U 6 | 0.675 [0.577, 0.763]; L **59**; U 6 |

Every refit cell under-covers. m40 differs from the other two rows: its percentile interval sits too low (U 18), and
its basic and BCa intervals miss on both ends (too narrow).

**Fixed arm (descriptive):**

| Row | Percentile | Basic | BCa |
|---|---|---|---|
| m23 | 0.950 [0.891, 0.983], calibrated; L 8; U 2 | 0.910 [0.840, 0.957], calibrated; L 11; U 7 | 0.905 [0.834, 0.953], calibrated; L 9; U 10 |
| m40 | 0.915 [0.846, 0.960], calibrated; L 7; U 10 | 0.810 [0.723, 0.880]; L **23**; U **15** | 0.765 [0.673, 0.842]; L **25**; U **22** |
| B3-behaviour | 0.970 [0.919, 0.993], calibrated; L 6; U 0 | 0.920 [0.852, 0.964], calibrated; L 12; U 4 | 0.925 [0.859, 0.967], calibrated; L 11; U 4 |

With the axes fixed, only the percentile method is calibrated in all three rows; basic
and BCa fail on m40 only. Case 3 in this arm too (BCa m23 U 10).

Undefined: 0 gap draws and 0 BCa intervals in either arm (200 outer pools × 500 draws × 3 rows).

## How it fits 30, 50 and 70 pairs (descriptive, no trend fitted)

m23's refit-arm miss rates. 30 and 70 pairs are D41's (N = 100), 50 pairs is D39's (N = 300); all recorded. 100 pairs
is this test (N = 200), raw ends only (no rescaling applies). **Bold**: called at its own Bonferroni level.

| Pairs | Ends | Percentile L | Percentile U | Basic L | Basic U | BCa L | BCa U |
|---|---|---|---|---|---|---|---|
| 30 | rescaled | **0.230** | 0.000 | **0.310** | **0.100** | **0.270** | **0.110** |
| 30 | raw | **0.110** | 0.000 | **0.260** | 0.080 | **0.250** | **0.090** |
| 50 | rescaled | **0.173** | 0.007 | **0.263** | **0.110** | **0.233** | **0.123** |
| 50 | raw | **0.070** | 0.000 | **0.183** | **0.077** | **0.177** | **0.097** |
| 70 | rescaled | **0.200** | 0.070 | **0.240** | **0.120** | **0.160** | **0.140** |
| 70 | raw | 0.050 | 0.000 | 0.080 | 0.050 | **0.100** | 0.070 |
| 100 (bootstrap world) | raw | **0.150** | 0.020 | **0.215** | 0.045 | **0.180** | 0.060 |

- **The lower end sits too high at every size.** BCa's is called in all seven rows of the table, basic's in all but
  70-pair raw, and at 100 pairs all three methods' are. This is the most stable pattern across the four designs.
- **BCa's upper end** was called too low at 30, 50 and 70 pairs on rescaled ends (and at 30 and 50 on raw ends), and
  is not called at 100 pairs (0.060) or at 70 pairs raw (0.070). The two uncalled rates are about the same size.
- The designs differ: 30 to 70 pairs are real sub-pools that share pairs with the truth's pool; 100 pairs is the
  bootstrap world, whose outer pools hold about 63 distinct pairs. The 100-pair point is stated beside the others, not
  joined to them by a trend (protocol).

## Why the refit arm under-covers (descriptive)

Means over the 200 outer pools. "Real shift" is the outer point minus the truth; "bootstrap shift" is the inner median
minus the outer point; "spread ratio" is the SD of the outer points over the mean inner SD. A calibrated bootstrap
has the two shifts equal and a spread ratio near 1.

| Row | Arm | Real shift | Bootstrap shift | Spread ratio | Mean BCa z0 | u levels (2.5th, 97.5th) |
|---|---|---:|---:|---:|---:|---|
| m23 | refit | +0.162 | +0.044 | 0.504 / 0.387 = 1.30 | −0.12 | 0.000, 0.948 |
| m23 | fixed | +0.086 | +0.047 | 0.371 / 0.395 = 0.94 | −0.14 | 0.018, 0.893 |
| m40 | refit | −0.125 | +0.018 | 1.28 | −0.04 | 0.036, 0.992 |
| m40 | fixed | −0.046 | +0.005 | 1.21 | +0.01 | 0.020, 0.978 |
| B3-behaviour | refit | +0.216 | −0.008 | 1.25 | +0.06 | 0.000, 0.884 |
| B3-behaviour | fixed | −0.041 | +0.015 | 0.95 | −0.03 | 0.024, 0.922 |

- **Refitting adds spread and a shift the inner draws do not see.** Each outer pool's axes are refit, then held fixed
  through its inner draws, as D34 held each pool's stored axes fixed. In the refit arm m23's outer points vary 1.30
  times as much as the inner draws say, and sit +0.16 above the truth on average, while the inner draws move them only
  +0.04. The intervals are too narrow and too high, so the lower end misses. With the axes fixed the spread ratio is
  0.94 and m23 is calibrated. m40's ratio stays above 1 in both arms, which is why its basic and BCa cells fail even
  with fixed axes.
- **m23's real shift at 100 pairs (+0.162) equals D39's at 50 pairs (+0.161, recorded),** where sub-pools had 50
  distinct pairs; D41's 70-pair shift was +0.078 (recorded). An outer pool here has about 63 distinct pairs. This fits
  the shift following the number of distinct pairs the refit sees, not the nominal pool size. It is a reading of four
  numbers, not a test.
  *Note 2026-12-21 (consistency r8):* +0.161 is D41's value on D39's **first 100** sub-pools
  (`paired-gap-coverage-size/results.json` `sizes.0.5.first_100`). D39's own value over its 300 sub-pools is +0.183
  (`paired-gap-coverage/results.json` `summary.refit.shift.m23.real_mean`; D39 report:91), the same N = 300 source
  as this report's 50-pair row in the table above. So "equals" holds only against the first 100. Against D39's 300 the
  shift still falls as distinct pairs rise (+0.364 at 30, +0.183 at 50, +0.162 at about 63, +0.078 at 70).
- **The level check** (u = the share of an outer pool's inner gap draws at or below the truth): for m23 refit, the
  percentile lower end would need level 0.000 (below every inner draw) to miss only 2.5% of the time, and the upper
  end could sit at 0.948 instead of 0.975. No fixed level moves the lower end far enough.
- **BCa's z0 on m23's gap is negative on average** (−0.12 refit; below 0 in 124 of 200 outer pools), the same sign as
  D34's full-pool −0.40 and D41's −0.17 to −0.20 (recorded). It moves BCa's interval down, which is why BCa's upper
  end misses more often than the percentile one (12 against 4).

## Monte Carlo error

- **The headline call is one miss from the threshold.** BCa's m23 upper end missed 12 times; 13 would call it too low
  and give case 1. Its 95% interval, [0.031, 0.102], is wide enough that a rerun with new seeds could land on either
  side. The protocol's power figures say a true rate of 0.05 is called with probability 0.20 and 0.075 with 0.74 at
  J = 200. So "not called" here is weak evidence that the end is calibrated; it is not evidence that it is.
  *Note 2026-12-23 (code audit r36, `results/h21/code-audit-20261221-r36.md`, measured):* new outer pools are not
  needed for that. Outer pool 182's BCa upper end is 0.0009 above the truth. Redrawing only the outer points' floors
  gives at least 13 misses in 18 of 20 independent streams, and at least 13 with the floors averaged over the 20.
- **The lower-end calls are not near the threshold:** 30, 43 and 36 misses against 13 needed.
- **Inner draws:** B = 500 puts each 2.5% end on about the 12.5th draw, about 0.007 SD of tail level against 0.0035
  at D34's 2,000 (protocol). This adds noise to every end; its direction is not fixed.

## Gates and verification

- **Gate 1, refit is the frozen method:** D39's `refit` and this file's repeated-rows refit with every pair drawn
  once give m23, m40 and B3-behaviour axis lists equal to the stored files on both pools (12 of 12).
- **Gate 2, truth:** the three full-pool gaps and six pool ratio points equal D39's `results.json` within 1e-9
  (9 values); m23's gap is −0.6706.
- **Gate 3, same code path:** this file's per-pool function on D39's sub-pool 0 at B = 2,000 with D39's seed prefixes
  reproduced its 108 point-free fields within 1e-9 (89 s).
- **Gate 4, outer point convention:** with every pair drawn once, the outer point gap minus the truth is +0.0073
  (m23), +0.0062 (m40) and +0.0050 (B3-behaviour) in both arms, under the 0.05 bound.
- **Gate 5:** all 200 outer pools are 100 sorted slots in 0..99, the same array for both pools; mean 63.2 distinct
  pairs.
- **Tests:** `tests/test_paired_gap_double_bootstrap.py`, 12 passed (outer streams, weights and jackknife with
  repeated pairs, the two toy cases with known answers, the J = 200 end calls, the fixed rule). D39's
  `tests/test_paired_gap_coverage.py` still passes (15).
- **Merge:** `results.json` holds 200 records with outer pool indices exactly 0 to 199 (`outer_read` 200); no shard
  stopped for time (each finished 40 of 40).
- **Recount:** an independent script (not `run.py`) recounted L, U, inside and undefined for all 18 cells (2 arms,
  3 methods, 3 rows) from the 200 stored intervals and the truth. **0 mismatches.**

## Limits

*Note 2026-12-21 (consistency r8):* outer pool j's inner pair counts (`default_rng((20261220, j))`) and its
outer-point floor (`default_rng((20261220, j, 0))`) are one numpy stream, and for j = 0 so are the outer slots
(`default_rng(20261220)`). This is the trailing-zero rule code audit r35 found in D41 (`docs/WHAT_BROKE.md`,
2026-12-20 and 2026-12-21). The protocol names these seeds, so the run follows it; the effect on the counts has not
been measured.
*Update 2026-12-23 (code audit r36):* confirmed for all 200 outer pools. On 46 of them, floors from independent
streams move m23's outer point by −0.0012 on average (standard error 0.0015), so no bias from the overlap is detected.
The noise of a single floor draw does decide BCa's m23 call (see "Monte Carlo error").

- **The bootstrap world, not the real sampling process.** The test treats the 100 observed pairs as the population.
  It cannot see variation those pairs do not contain: other scenarios, seeds and routes. It does not show coverage of
  the real, unknown population gap, and it does not say whether D34's own 100-pair BCa interval is too low.
- **Repeated routes in the refit.** A pair drawn twice enters the refit twice with identical rows, which a real pool
  would not hold. The refit arm's extra spread and shift may partly come from this. The fixed arm has no such
  artifact.
- **Fewer distinct pairs:** about 63 per outer pool (measured 54 to 73) and about 47 per inner draw (measured mean
  47.0, 35 to 61, code audit r36; the protocol's "about 40" and this line's first version were wrong).
- **J = 200 and B = 500:** "too wide" cannot be called; the BCa upper-end call sits one miss from its threshold.
- **The outer point uses the weighted floor** while the truth uses D34's point floor; gate 4 bounds the difference
  at under 0.01.
  *Note 2026-12-23 (code audit r36):* gate 4 is one floor draw on one pool, so it is a check and not a bound. Over 46
  outer pools one redraw of the floors moves m23's outer gap by 0.0115 on average and by up to 0.046.
- **Units fixed** at each full pool's primary units, as D34, D39 and D41.
- **In-sample.** m23 was selected on H21b; D34's split and D39's and D41's results were known before the protocol.

## For review round 46 (not edited here)

*Note 2026-12-21 (consistency r8):* this section was written on a base before review r45 (3a5f83e8, 21:06 PT)
landed. r45 printed D41, so the post hoc count is already 40 and "D41 is not yet printed" below is out of date;
printing D42 would make 41. r45 also rewrote both quoted sentences. They now read: main.tex:745 "post hoc and
descriptively, on 30- to 70-pair sub-pools its lower end sits too high, at 70 only if rescaled for overlap"; and
main.tex:1544 "whose lower end post hoc, descriptive coverage tests find too high on 30- and 50-pair sub-pools (37
misses in 300 at 50, against about 8) and at 70 pairs only on ends rescaled for overlap (14 of 100; unrescaled, 7).
Rescaled, no method is calibrated on the gap; unrescaled, only the percentile one is." The sentence about this
report's "about line 1588" is now main.tex:1592. One more point: "calibrated" in that printed sentence is D39's and
D41's two-sided rule (the coverage interval holds 0.95). This report's rule (protocol, "The fixed rule") also
requires both ends to be "not shown off". On that rule the unrescaled percentile interval would not be calibrated at
30 or 50 pairs, because its lower end (the paper's upper end) is called too high there (11 of 100, 21 of 300).

The mock paper (`docs/mock-paper/neurips/main.tex`) prints D39, not D41 or D42. It uses the sign three seeds minus
H21b, so its "lower end" is this report's upper end. No printed sentence is made false, because each names its
sub-pool size. A round may still qualify these:

- About line 744 (Section 4.2): "a bias-corrected one does not, but post hoc on half pools its lower end sits too
  high and no method is calibrated". At 100 pairs, in a double bootstrap, that end is not called (12 of 200, case 3);
  "no method is calibrated" holds there too (every refit cell under-covers). The paper's interval is the percentile
  one with groups fixed; in this test's fixed arm the percentile interval on m23's gap reads 0.950, calibrated
  (descriptive; no rule reads that arm).
- About line 1542 (Appendix E): "whose lower end a post hoc coverage test on 50-pair sub-pools finds too high (37
  misses in 300, against about 8); no method is calibrated on the gap." Same possible addition.
- About line 1588 (Appendix E): "These tests used none of the readings' 100-pair pools and held each row's groups
  fixed." It is about the single-pool tests and stays true. If a round prints D42 nearby, it should say D42 uses
  resampled 100-pair pools in the bootstrap world, so that this sentence is not read as covering it.

If a round prints D42, r37's rule adds `paired-gap-double-bootstrap` to the post hoc count and the Timeline (D41 is
not yet printed either). This worker did not edit the mock paper.

## Compute

Estimate (protocol): about 10,400 process-seconds, 2.9 CPU-hours; cap 4. Measured: gate 99 s wall (95 s user+sys);
five shard processes, BLAS pinned to one thread, 30 to 108 s per outer pool, 1,951 to 2,099 s wall per shard, 9,626
process-seconds (user+sys) for the shards. In all about 9,720 process-seconds, **2.7 CPU-hours**, about 37 minutes
wall time. No shard stopped for time. `nice` was not used (not permitted in the sandbox, as the protocol says).
Disk: `results.json` 2.1 MB, `shards/` 1.4 MB.

Commands:

    PYTHONPATH=src /opt/miniconda3/bin/python results/h21/paired-gap-double-bootstrap/run.py gate
    for i in 0 1 2 3 4; do PYTHONPATH=src /opt/miniconda3/bin/python results/h21/paired-gap-double-bootstrap/run.py shard $i 5 2700 & done; wait
    PYTHONPATH=src /opt/miniconda3/bin/python results/h21/paired-gap-double-bootstrap/run.py merge 5
