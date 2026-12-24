# D43: does D42's shared random stream move its miss counts or its case-3 call? (result)

**Post hoc, descriptive.** Protocol: `protocol.md` (911af721, 2026-12-23 16:15 PT; its written time corrected in
3fbac959), committed before any code. Code and tests: 8ad78c64, before any count. Every number is **measured** by this
run unless marked "recorded" (copied from D42's stored `results.json`). This is a rescore of logged routes, not a try.
It cannot change any tagged row, the UniAD read, a frozen method or H27's locked `no_conclusion`. Dev data only; nothing
read `gaps/sealed/` or any UniAD file. D42's files were not edited.

A **miss** is one of 200 outer pools whose 95% interval does not hold the true gap. A **lower** miss means the interval
sits too high; an **upper** miss means it sits too low. A calibrated end misses about 5 of 200. The gap is H21b's floor
ratio minus three-seed H27's.

## Answer

- **By the rule fixed in advance, D42's call does not hold.** Part (a) fails: the case number is **1**, not 3. BCa's
  upper end on m23's gap missed **15** of 200 (0.075, Bonferroni interval [0.033, 0.141]) against D42's 12, and 13 is
  the bar. Part (b) passes: all 18 refit counts lie inside D42's intervals.
- **The shared stream is not shown to be the cause.** In the same run, giving the outer-point floor D42's shared stream
  back leaves the case at 1 (BCa m23 upper 16 against 15) and moves no refit count by more than 2 of 200.
- **So the case number at 100 pairs is not stable under a new seed.** D42 sat one miss below the bar. The protocol put
  the chance that a clean rerun crosses it at about 0.4 if the true rate is 0.06, and fixed in advance that a failure of
  (a) alone is not evidence about the stream.
- **What repeats:** no method is calibrated at 100 pairs in any row with refit axes, and every method's lower end on
  m23's gap sits too high (35, 57, 49 against D42's 30, 43, 36).
- **What does not repeat besides the case:** D42 found all three methods calibrated on m23's gap with the stored axes
  held fixed. Here only the percentile method is. Basic and BCa now have a lower end that sits too high (17 and 13) and
  under-cover (0.855 and 0.895). No rule reads that arm.

## Miss counts out of 200, D42 beside D43

"Twin" is D43 with the outer-point floor drawn from the pair-count stream, as D42 did. **Bold**: the end is called off
(13 or more).

**Refit arm (primary; the rule reads this one):**

| Row | Method | Lower D42 | Lower D43 | Twin | Upper D42 | Upper D43 | Twin |
|---|---|---:|---:|---:|---:|---:|---:|
| m23 | percentile | **30** | **35** | **35** | 4 | 6 | 6 |
| m23 | basic | **43** | **57** | **56** | 9 | **13** | **13** |
| m23 | BCa | **36** | **49** | **50** | 12 | **15** | **16** |
| m40 | percentile | 4 | 7 | 7 | **18** | **13** | **13** |
| m40 | basic | **16** | **27** | **27** | **28** | **25** | **24** |
| m40 | BCa | **18** | **23** | **23** | **29** | **26** | **28** |
| B3-behaviour | percentile | **37** | **44** | **44** | 0 | 1 | 1 |
| B3-behaviour | basic | **70** | **79** | **77** | 6 | 3 | 3 |
| B3-behaviour | BCa | **59** | **66** | **66** | 6 | 4 | 4 |

**Fixed-axes arm (descriptive):**

| Row | Method | Lower D42 | Lower D43 | Twin | Upper D42 | Upper D43 | Twin |
|---|---|---:|---:|---:|---:|---:|---:|
| m23 | percentile | 8 | 12 | 12 | 2 | 0 | 0 |
| m23 | basic | 11 | **17** | **16** | 7 | 12 | 12 |
| m23 | BCa | 9 | **13** | **14** | 10 | 8 | 10 |
| m40 | percentile | 7 | 5 | 5 | 10 | 9 | 9 |
| m40 | basic | **23** | **23** | **23** | **15** | 9 | 12 |
| m40 | BCa | **25** | **20** | **19** | **22** | **14** | **15** |
| B3-behaviour | percentile | 6 | 4 | 4 | 0 | 5 | 5 |
| B3-behaviour | basic | 12 | **15** | **17** | 4 | 5 | 5 |
| B3-behaviour | BCa | 11 | **13** | **14** | 4 | 8 | 8 |

The case is 3 in this arm in D42, D43 and the twin. One of its 18 counts lies outside D42's interval: m23 percentile
upper, 0 against an allowed 1 to 9. No BCa interval was undefined in any arm.

## The shared stream, isolated

An arm and its twin share the outer pool, axes, inner draws and jackknife. Only the outer point's floor differs.

- Percentile counts are equal in every cell, as the code implies: that interval does not use the outer point.
- For basic and BCa, at most 4 of 200 outer pools change miss status in any one cell, and the counts differ by at most 2
  (refit) or 3 (fixed). For BCa's m23 upper end in the refit arm, one pool changes (j = 148).
- Each difference mixes the effect of sharing with the noise of drawing one floor again, so it shows how much
  the counts can move, not that sharing moved them.
- **Not measured:** what D42's own 12 would have been with a separate floor stream on D42's own draws. In D43's draws that
  one-floor change moves this count by one, and D42 was one short of the bar, so its own case could have been either.

## What changes in how D42 is read

- D42's fixed text for case 3 said D39's reading of D34 "is not repeated at 100 pairs". Under D43's seed D39's case 1 is
  repeated: BCa's upper end sits too low, so its "below 0" is not supported. One seed gives each answer, so the 100-pair
  test does not settle it. D39's and D41's sub-pool results are untouched.
- D42 read the m23 result as a property of the interval methods, because the control's upper-end calls matched m23's. In
  D43 they do not match (basic and BCa are called on m23, not on B3-behaviour), so the same rule reads "specific to m23".
  That label moves with the same few misses.
- D42's explanation, that refitting adds spread the inner draws do not see, repeats: m23's spread ratio is 1.51 with
  refit axes and 1.00 with fixed axes (D42 recorded: 1.30 and 0.94). The mean real shift is +0.274 against +0.015 in
  the bootstrap (recorded: +0.162 and +0.044).

## Gates and checks

- D42's gates 1 to 5 pass on this clone. D43's per-pool code with D42's seeds reproduces D42's stored outer pool 7 in
  every field within 1e-9.
- All 100,601 streams of the run are pairwise distinct in their first four draws, and D42's old pair is identical.
- D43 read 200 of 200 outer pools (56 to 76 distinct pairs each), and its truth equals D42's exactly.
- A separate count from the stored intervals, not using `run.py`, matches all 54 cells (18 each for refit and fixed in
  D42, D43 and the twin) with 0 mismatches.
- Tests: `tests/test_d42_seed_streams.py` and D42's own test file pass, 30 in all.

## Limits

- One new base seed. D43 shows that the case can flip; it does not measure how often.
- D42's limits carry over: the bootstrap world and not the real sampling process, repeated routes in the refit, 200 outer
  pools, 500 inner draws, in-sample rows.
- The twin does not copy D42's extra overlap at outer pool 0, which can move any count by at most one.

## Deviations

None in the method, the rule or the seeds. The protocol first gave its own written time as 16:20; 3fbac959 corrected it to
16:15 before any code.

## For review round 47 (not edited here)

The mock paper prints neither D42 nor D43, so no printed sentence is made false. It uses the opposite sign, so its "lower
end" is this report's upper end.

- `docs/mock-paper/neurips/main.tex`:745 and :1544 name sub-pools of 30 to 70 pairs and stay true.
- main.tex:1592 ("These tests used none of the readings' 100-pair pools") is about the single-pool tests and stays true.
- If a round prints D42, it should print D43 beside it. "Case 3 at 100 pairs" or "calibrated with fixed axes" alone would
  report one seed's answer.

## Compute

Protocol estimate: 9,900 process-seconds, 40 to 90 minutes. Measured: gate 126 s; five shards under `nice`, 1,875 to
2,044 s each, 9,441 process-seconds. In all about 9,560 process-seconds (2.7 CPU-hours) and 36 minutes of run time.
Kept files: 6.8 MB. Temporary caches went to a 3 GB memory disk, now ejected. Commands are in the protocol, run with
`TMPDIR=/Volumes/d43ram`.
