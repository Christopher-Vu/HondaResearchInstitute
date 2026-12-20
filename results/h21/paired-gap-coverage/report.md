# D39: are the interval methods calibrated on a paired gap? (result)

**Post hoc, descriptive.** Protocol: `protocol.md` (8d5ca84d), committed alone before `run.py` existed and before any
gap, interval or coverage below was computed. Code: `run.py` and `tests/test_paired_gap_coverage.py` (67c8b884).
Outputs: `results.json` (gates, the 300 per-sub-pool records for both arms, summaries and both readings) and `run.log`.
Every number below is **measured** by that run unless it is marked "recorded" (copied from an earlier report). This
is a rescore of logged routes, not a try: no method is chosen, tuned or ranked, the `VARIANTS.md` count does not
change, H27's locked `no_conclusion` stays, and no stored axis file changed (every refit wrote to a temporary folder,
deleted after use). Dev data only; nothing read `gaps/sealed/` or any UniAD file.

The target is the gap between two pools' floor ratios: H21b (dev seeds 24 to 26, 593 routes) minus three-seed H27
(fresh seeds 27 to 29, 589 routes), for m23, m40 and B3-behaviour (an unsearched baseline, the control). The "truth"
is the full-pool gap with the stored axes, which equals D34's point gap (m23 −0.6706, m40 −0.1311, B3-behaviour
−0.2961). Each of 300 sub-pools takes the same 50 of the 100 pairs from both pools (all seeds of each pair; 293 to 300
H21b routes and 289 to 300 three-seed routes), refits the rows on that sub-pool exactly as the frozen method does
(stored PCA settings, seed 0), and then runs D34's procedure: 2,000 pair-bootstrap draws with the same pair counts in
both pools, the refit axes held fixed, the floor recomputed per draw, and the percentile, basic and BCa
(bias-corrected and accelerated) 95% intervals of the gap. Each interval is then scored on whether it holds the truth.

## Answer

- **Case 1 of the protocol's fixed rule, and the reading is clear.** BCa's upper end on m23's gap **sits too low**:
  the truth was above it in 37 of 300 sub-pools (0.123, Bonferroni interval [0.076, 0.185], against 0.025). By the
  rule fixed in advance, BCa's "below 0" for D34's gap is not supported by a calibrated upper end, so the test
  supports the percentile and basic reading: **the gap is not shown, and "three seeds above H21b" is not
  supported.** Raw (unrescaled) ends give the same case (BCa 29 of 300, 0.097 [0.055, 0.153]), so the reading does not
  rest on the rescaling.
- **The three m23 upper-end miss rates (rescaled ends):** percentile 0.007 (2 of 300, "not shown off"), basic 0.110
  (33, "too low"), BCa 0.123 (37, "too low"). The percentile upper end is the closest to 0.025. On raw ends:
  percentile 0.000 ("too wide"), basic 0.077, BCa 0.097 (both "too low").
- **Basic's upper end also sits too low,** but that does not hurt basic's D34 reading. A too-low upper end means a
  calibrated one would sit higher, and basic's "includes 0" already rests on an upper end above 0 (+0.04). The
  reading that a too-low upper end undermines is a "below 0", and only BCa gave one.
- **The control repeats it.** B3-behaviour's upper-end calls equal m23's for all three methods (percentile not shown
  off, basic and BCa too low) on rescaled ends, so by the protocol this is read as a property of the interval methods
  on this pair of pools, not as something specific to m23. On raw ends B3-behaviour's basic and BCa upper ends are not
  shown off (15 and 16 misses), so the match is weaker there.
- **No method is calibrated on the gap.** On rescaled ends every one of the 9 cells under-covers, and every lower end
  of m23's gap sits too high, the percentile one included (52 of 300 misses). D34's reading does not rest on a lower
  end, so this does not change the case; it does mean the percentile interval is not a calibrated interval for this
  gap either, only the one whose deciding end was not shown off.

**What it means for D34.** D34 found the m23 gap method-dependent: percentile [−1.38, +0.21] and basic
[−1.55, +0.04] include 0, BCa [−1.68, −0.10] does not (recorded). Of the three deciding ends, BCa's upper end is
the one this test shows to sit too low on real half-size pools of the same two pools, so the split resolves toward
"includes 0". `research/findings.md` item 5 gets a one-sentence post hoc, descriptive line under the D34 sentence.

**Should a review round print it?** Yes. The mock paper (`docs/mock-paper/neurips/main.tex`, about lines 720-722
and 1513-1515) says a bias-corrected interval does not include 0 and that "no coverage test covers gaps" / "has
scored a paired gap". That clause is now out of date. A review round should replace it with this result (BCa's upper
end on the gap missed the truth in 37 of 300 sub-pools against about 8 expected, so the BCa reading is not supported)
and, by r37's rule, add `paired-gap-coverage` to the post hoc count (38 to 39) and the Timeline. This worker did not
edit the mock paper.

## Coverage of the gap, refit arm, rescaled ends (primary)

Each end is moved toward the sub-pool's gap point by c = √0.5 ≈ 0.707, as in both earlier tests. Each cell gives the
two-sided coverage and its Clopper-Pearson interval at the Bonferroni level 1 − 0.05/9 (99.44%) with the call, then
the lower-end misses (truth below the lower end; count, share, interval) and the upper-end misses (truth above the
upper end). n = 300 per cell. A calibrated interval reads about 0.95; 0.025; 0.025. **Bold**: the end sits too high
(lower) or too low (upper). No BCa interval was undefined.

| Row | Percentile | Basic | BCa |
|---|---|---|---|
| m23 | 0.820 [0.751, 0.877]; L **52, 0.173** [0.117, 0.241]; U 2, 0.007 [0.000, 0.033] | 0.627 [0.546, 0.703]; L **79, 0.263** [0.196, 0.339]; U **33, 0.110** [0.066, 0.169] | 0.643 [0.563, 0.718]; L **70, 0.233** [0.169, 0.307]; U **37, 0.123** [0.076, 0.185] |
| m40 | 0.907 [0.851, 0.947]; L 12, 0.040 [0.015, 0.082]; U 16, 0.053 [0.024, 0.100] | 0.650 [0.570, 0.725]; L **54, 0.180** [0.123, 0.249]; U **51, 0.170** [0.115, 0.238] | 0.630 [0.549, 0.706]; L **49, 0.163** [0.109, 0.230]; U **62, 0.207** [0.146, 0.278] |
| B3-behaviour | 0.707 [0.629, 0.777]; L **80, 0.267** [0.199, 0.343]; U 8, 0.027 [0.008, 0.064] | 0.493 [0.412, 0.575]; L **134, 0.447** [0.367, 0.528]; U **18, 0.060** [0.029, 0.108] | 0.567 [0.485, 0.646]; L **108, 0.360** [0.285, 0.441]; U **22, 0.073** [0.038, 0.125] |

All 9 cells under-cover. No end is called "too wide" on rescaled ends.

## Refit arm, raw ends (secondary)

The same cells without rescaling. The clear rule reads only the case, which is 1 here too. On raw ends the control
differs from m23 in two cells (B3-behaviour's basic and BCa upper ends are not shown off, 15 and 16 misses), so the
control's match holds on rescaled ends only.

| Row | Percentile | Basic | BCa |
|---|---|---|---|
| m23 | 0.930 [0.879, 0.964], calibrated; L **21, 0.070**; U 0, 0.000 (too wide) | 0.740 [0.664, 0.807]; L **55, 0.183**; U **23, 0.077** | 0.727 [0.650, 0.795]; L **53, 0.177**; U **29, 0.097** |
| m40 | 0.990 [0.961, 0.999], over-covers; L 2, 0.007; U 1, 0.003 | 0.797 [0.725, 0.857]; L **35, 0.117**; U **26, 0.087** | 0.760 [0.686, 0.825]; L **33, 0.110**; U **39, 0.130** |
| B3-behaviour | 0.860 [0.796, 0.910]; L **42, 0.140**; U 0, 0.000 (too wide) | 0.650 [0.570, 0.725]; L **90, 0.300**; U 15, 0.050 | 0.677 [0.597, 0.749]; L **81, 0.270**; U 16, 0.053 |

## Why the corrections miss high and the percentile end does not

Means over the 300 sub-pools. "Real shift" is the sub-pool gap point minus the truth; "bootstrap shift" is each
sub-pool's bootstrap median minus its point; the last column is the SD of the real gap points over the mean bootstrap
SD (the rescaling assumes about 0.71).

| Row | Arm | Truth | Real shift | Bootstrap shift | Real SD / bootstrap SD | Mean BCa z0 |
|---|---|---:|---:|---:|---:|---:|
| m23 | refit | −0.671 | +0.183 | +0.102 | 0.618 / 0.537 = 1.15 | −0.18 |
|  | fixed | −0.671 | +0.129 | +0.098 | 0.495 / 0.514 = 0.96 | −0.21 |
| m40 | refit | −0.131 | −0.033 | +0.012 | 0.629 / 0.571 = 1.10 | −0.02 |
|  | fixed | −0.131 | −0.003 | −0.006 | 0.496 / 0.448 = 1.11 | +0.02 |
| B3-behaviour | refit | −0.296 | +0.236 | +0.009 | 0.413 / 0.348 = 1.19 | +0.02 |
|  | fixed | −0.296 | −0.050 | +0.046 | 0.416 / 0.397 = 1.05 | −0.09 |

- **Half-size gaps sit nearer 0 than the full gap.** On a 50-pair sub-pool both pools' m23 ratios fall below their
  full-pool values (refit arm: H21b mean 1.99 against 2.11, three-seed 2.48 against 2.78), and three-seed falls
  further, so the gap moves up by 0.18 on average. The bootstrap reproduces only part of that move (+0.10).
- **The corrections push the gap interval down.** BCa's z0 is negative on m23's gap in 200 of 300 sub-pools (mean −0.18),
  as it was on D34's full-pool gap (−0.40, recorded), and the basic interval reflects the percentile one around the
  point; both move the interval below the percentile one. That is why their upper ends miss the truth 33 to 37 times
  while the percentile upper end misses twice. It is the same direction of move that put D34's BCa interval below 0.
- **The rescaling fits no row.** The spread ratio is 0.96 to 1.19 against the assumed 0.71, so every rescaled interval
  is too narrow and every rescaled cell under-covers. Refitting the axes on each sub-pool widens the real spread of
  m23's gap by about a quarter (0.62 against 0.49), which the bootstrap with axes held fixed does not see.

## Fixed-axes arm (descriptive only)

The same draws and floors scored with each pool's stored full-pool axes, as both earlier tests did. No rule reads it;
it shows how much of the result comes from refitting. Its case is also 1 on both sets of ends, and its control also
matches m23.

| Row | Percentile | Basic | BCa |
|---|---|---|---|
| m23 | 0.877; L **35**; U 2 | 0.747; L **46**; U **30** | 0.770; L **41**; U **28** |
| m40 | 0.900; L 10; U **20** | 0.700; L **51**; U **39** | 0.673; L **49**; U **49** |
| B3-behaviour | 0.893; L **19**; U 13 | 0.807; L **37**; U **21** | 0.797; L **30**; U **31** |

(Rescaled ends, counts of 300. On raw ends m23 reads percentile L 18, U 0; basic L 25, U 18; BCa L 24, U 18; all of
basic's and BCa's m23 ends are still too high or too low.) So BCa's m23 upper end sits too low with or without the
refit (28 and 37 misses); refitting adds misses on both sides.

## Undefined counts

- **Undefined draws:** 5 gap draws per row per arm, in sub-pools 64, 151 and 216 (1 each) and 250 (2). They are the
  three-seed pool's 5 undefined draws (as the three-seed coverage test recorded); H21b's one undefined draw (sub-pool
  216, as the H21b test recorded) falls on the same draw. Each is left out of that sub-pool's gap intervals.
- **Undefined BCa intervals:** 0 of 1,800 (2 arms × 3 rows × 300).

## Gates and verification

- **Gate 1, refit is the frozen method:** refit on each full pool through `run.py`'s in-process lines, the m23, m40 and
  B3-behaviour axis lists equal the stored files' on both pools (6 of 6).
- **Gate 2, truth:** the full-pool gap and both pools' ratio points computed by `run.py` equal D34's `results.json`
  within 1e-9 for all three rows (9 values); m23's gap is −0.67.
- **Gate 3, same code path:** each pool's fixed-axes intervals (point, median, SD, undefined count, percentile, basic
  and BCa ends, z0, acceleration, floor, route and failing counts, pair list) equal `interval-calibration`'s H21b record
  and `h27-interval-calibration`'s three-seed record within 1e-9: for sub-pool 0 before any shard ran, and for all 300
  sub-pools at merge (both passed).
- **Tests:** `tests/test_paired_gap_coverage.py`, 15 passed: the gap cells equal D34's `gap` then bca-floor's `cell`,
  an undefined draw in one pool is counted in the gap, the nine-cell Bonferroni level, the end calls, the case rule
  and the clear rule.
- **Recount:** an independent script (not `run.py`) recounted every cell of both arms from the 300 records (inside,
  below, above and undefined counts; Clopper-Pearson intervals at 99.44% from `scipy.stats.beta`), rescaled and raw,
  36 cells. **0 mismatches.**

## Limits

- **One sub-pool size,** 50 of 100 pairs. D34's intervals are on 100 pairs; the test says how the methods behave on
  half-size pools of these two pools, not directly how D34's own intervals behave.
- **One pair of pools, one model.** The Clopper-Pearson interval covers the Monte Carlo error of 300 sub-pools, not
  the chance that either pool is unusual. The truth is the gap between these two finite pools, not a population gap.
- **Correlated with the earlier tests:** the same pair sets and random streams.
- **Units fixed** at each full pool's primary units, as in D34.
- **The rescaling is approximate,** and fits no row here (spread ratio 0.96 to 1.19 against 0.71). The case does not
  rest on it.
- **In-sample.** m23 was selected on H21b, and D34's split was known before this protocol; the protocol fixed the
  reading before any number existed.
- **The percentile interval is not calibrated either.** Its lower end sits too high on m23's gap. The test supports
  "includes 0" because the end that decides that reading was not shown off, not because the percentile interval is
  right.

## Compute

Gate and sub-pool 0: 66 s. Six shard processes, BLAS pinned to one thread, 62 to 110 s per sub-pool each; two
sessions of the 3,000 s budget per shard (33 to 35 sub-pools, then the rest), about 75 minutes wall time in all.
Disk: one cut cache pair (about 145 MB) per shard at a time in `$TMPDIR`; `results.json` is 3.1 MB.

(Note 2026-12-20, consistency r6: `run.log` records 59 to 129 s per sub-pool, mean 84 s over all 300, not 62 to 110
s, and 63 s for gate 3's sub-pool 0, the value `results.json` stores as `gate.subpool0_seconds`; the log does not
time the whole gate, so "66 s" is not checked. No result depends on these times. Under "Why the corrections miss
high", the refit three-seed m23 mean over the 300 sub-pools is 2.4748 (`records[*].arms.refit.three_seed.m23.point`),
so 2.47, not 2.48; the shift +0.183 is unchanged. Review r42 (bf22bafb) printed this result at `main.tex`:736 and
:1531 and raised the post hoc count to 39.)

Commands:

    PYTHONPATH=src /opt/miniconda3/bin/python results/h21/paired-gap-coverage/run.py gate
    for k in 0 1 2 3 4 5; do PYTHONPATH=src /opt/miniconda3/bin/python results/h21/paired-gap-coverage/run.py shard $k 6 3000 & done; wait   # run twice
    PYTHONPATH=src /opt/miniconda3/bin/python results/h21/paired-gap-coverage/run.py merge 6
