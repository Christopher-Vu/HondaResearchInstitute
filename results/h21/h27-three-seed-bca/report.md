# D34: bias-corrected intervals for the floor ratios on the three-seed H27 pool (result)

**Post hoc, descriptive.** Protocol: `protocol.md` (46f6842f), committed before `run.py` existed and before any new
number below was computed. Code: `run.py` and `tests/test_h27_three_seed_bca.py` (d340e828). Outputs: `results.json`
(every number, with z0, acceleration, BCa levels and flags per cell) and `run.log`. Every number below is **measured**
by that run unless it is marked "recorded" (copied from an earlier report, which a gate then reproduced). This is a
rescore of logged rows with stored axes, not a try: no method was chosen, tuned or refit, the `VARIANTS.md` count does
not change, and H27's locked `no_conclusion` stays. Dev data only; nothing read `gaps/sealed/` or any UniAD file.

The three-seed pool is fresh SimLingo seeds 27 to 29 (589 routes, 188 failing, 100 pairs, 5 primary units). H21b is
dev seeds 24 to 26 (593 routes, 174 failing, 100 pairs, 6 units), the pool m23 was selected on. "BCa" is the
bias-corrected and accelerated bootstrap interval, "basic" the reverse-percentile interval
(`results/h21/bca-floor/report.md` explains both). All intervals are 95%, over 2,000 pair-bootstrap draws (seed 0,
resampling unit the pair with the `-sNN` suffix stripped), with axes and units fixed and the floor recomputed in every
draw.

## Answer

- **R1: m23's three-seed floor ratio is above 1 under all three methods** (method-stable). Point 2.78; percentile
  [1.51, 3.13], basic [2.43, 4.04], BCa [2.40, 3.57]. The BCa lower end is not flagged unstable (its level is 0.52).
  m40, j09, query-mean and B3-infraction are also above 1 under all three. Two rows are method-dependent:
  img-mean-allseq (percentile includes 1, basic and BCa above) and B3-behaviour (percentile at the edge, basic
  includes 1, BCa above).
- **R2: three-seed m23 lies inside H21b's BCa range** (and inside its basic range; above its percentile range), as
  the protocol said in advance from recorded numbers. 2.78 is 0.49 under H21b's BCa upper end, 3.27, and that upper
  end is flagged unstable, so the "inside" reading rests in part on an unstable end. The reverse is not symmetric:
  H21b's m23 point, 2.11, is **below** the three-seed BCa range [2.40, 3.57] by 0.30 and below the basic range
  [2.43, 4.04] by 0.32, and inside the percentile range [1.51, 3.13].
- **R3: the paired H21b-minus-three-seed m23 gap is method-dependent.** Point −0.67. Percentile [−1.38, +0.21] and
  basic [−1.55, +0.04] include 0; BCa [−1.68, −0.10] is below 0. The BCa label rests on its upper end (level 0.90, not
  unstable). So with BCa, three-seed m23 sits above H21b; with the other two methods the gap is not shown. The basic
  upper end clears the 0.02 edge band by 0.024.
- **R4: 21 cells, no undefined BCa interval, 1 unstable lower end and 15 unstable upper ends.** Every one of the 14
  single-pool BCa upper ends is unstable, as in bca-floor, plus the B3-infraction gap's. The one unstable lower end is
  the j09 gap's (level 0.0003); its "below" label rests on the upper end, so the flag does not touch it.
- **By the protocol's rule a findings line is warranted**, because R3 for m23 is method-dependent. It is added to
  `research/findings.md` item 5.

## How far to trust the corrections

- **Nothing has tested a correction on the paired gap.** The two coverage tests (`interval-calibration`,
  `h27-interval-calibration`) scored single-pool floor ratios on 50-pair sub-pools; neither scored a difference
  between two pools. So the one m23 reading that a correction changes, R3, has no calibration evidence either way.
- **The gap's correction runs the other way from the single-pool ones.** On a single pool most draws sit below the
  point (three-seed z0 0.53 to 1.18, H21b 0.53 to 1.59), so BCa moves the interval up. The three-seed ratios lean
  lower than H21b's (m23 median 0.39 below its point against 0.29), so the gap's draws lean toward 0 (m23 gap z0
  −0.40: about 35% of draws below the point) and BCa moves the gap's interval down, away from 0.
- **On single pools the corrections have overcorrected.** On H21b both overcorrected m23; on three-seed H27, BCa
  missed m23's lower end in 18 of 300 sub-pools (called "overcorrects", at the threshold) and basic in 15 (not
  called), and both overcorrected m40 and B3-behaviour (`h27-interval-calibration/report.md`, recorded). The R1 rows
  that a correction lifts above 1 (img-mean-allseq, B3-behaviour) are therefore weaker evidence than a percentile
  lower end above 1 would be.
- **Upper ends are not numbers.** All 14 single-pool BCa upper ends have levels from 0.9990 to 1.0000, so they rest on
  fewer than 10 of the 2,000 draws. Read them as "far above the point".
- **Three-seed m23 has the largest acceleration here** (a = −0.081; every other cell lies between −0.010 and 0.063,
  and bca-floor's 50 cells between −0.012 and 0.065). It moves the BCa lower end down slightly: with a = 0 the lower
  level would be 0.55 instead of 0.52 (arithmetic on the stored z0, not a rerun).

## R1: three-seed floor ratio, per row

Floor: point 0.0844, median 0.101, [0.080, 0.123] (equal to D27, recorded). Labels are against 1 with an edge band of
0.02 (D27's `label`).

| Row | Point | Percentile (median) | Basic | BCa | Labels (pct / basic / BCa) | Reading |
|---|---:|---|---|---|---|---|
| m23 | 2.78 | [1.51, 3.13] (2.39) | [2.43, 4.04] | [2.40, 3.57] | above / above / above | method-stable |
| m40 | 2.00 | [1.08, 2.94] (1.73) | [1.05, 2.91] | [1.40, 4.27] | above / above / above | method-stable |
| j09 | 1.73 | [1.10, 1.92] (1.49) | [1.54, 2.35] | [1.54, 2.25] | above / above / above | method-stable |
| query-mean | 2.75 | [1.69, 3.08] (2.35) | [2.42, 3.82] | [2.48, 4.08] | above / above / above | method-stable |
| img-mean-allseq | 1.24 | [0.89, 1.42] (1.13) | [1.05, 1.58] | [1.09, 1.68] | includes / above / above | method-dependent |
| B3-behaviour | 1.77 | [1.00, 2.75] (1.55) | [0.79, 2.54] | [1.39, 3.73] | edge / includes / above | method-dependent |
| B3-infraction | 2.11 | [1.37, 2.51] (1.86) | [1.70, 2.85] | [1.82, 3.37] | above / above / above | method-stable |

No BCa label in this table rests on an unstable end. The three-seed percentile intervals of j09, query-mean and
img-mean-allseq are new; the other four equal D27 Part A (recorded, gate 2).

**H21b, for comparison** (no label is locked for H21b). m23, m40, j09, B3-behaviour and B3-infraction equal
bca-floor's H21b rows in every number (gate 3). query-mean and img-mean-allseq are new.

| Row | Point | Percentile (median) | Basic | BCa |
|---|---:|---|---|---|
| m23 | 2.11 | [1.06, 2.63] (1.82) | [1.59, 3.15] | [1.68, 3.27] |
| m40 | 1.86 | [0.98, 2.48] (1.66) | [1.25, 2.75] | [1.37, 3.30] |
| j09 | 1.48 | [1.10, 1.65] (1.36) | [1.30, 1.86] | [1.32, 1.90] |
| query-mean | 2.32 | [1.18, 2.87] (1.94) | [1.77, 3.45] | [1.85, 3.49] |
| img-mean-allseq | 1.81 | [1.09, 2.38] (1.61) | [1.23, 2.52] | [1.35, 3.12] |
| B3-behaviour | 1.48 | [0.82, 1.70] (1.28) | [1.25, 2.13] | [1.27, 2.07] |
| B3-infraction | 2.38 | [1.60, 2.46] (2.00) | [2.29, 3.15] | [2.28, 2.93] |

## R2: three-seed m23 against H21b's ranges

| Point | Against | Percentile | Basic | BCa |
|---|---|---|---|---|
| Three-seed m23, 2.78 | H21b's m23 ranges | above (0.15 over 2.63) | inside (1.19 and 0.37 from the ends) | inside (1.10 and 0.49 from the ends; upper end unstable) |
| H21b m23, 2.11 (reverse, descriptive) | three-seed m23 ranges | inside (0.59 and 1.02 from the ends) | below (0.32 under 2.43) | below (0.30 under 2.40; lower end stable) |

The primary reading (three-seed point in H21b's BCa range) was fixed in advance by recorded numbers, and the run
reproduces it. The reverse row is new.

## R3: the paired gap, H21b minus three seeds

Draw b gives each pair the same count in both pools (gate 6), so draw b of the gap is H21b's draw b minus the
three-seed draw b. Labels are against 0 with an edge band of 0.02.

| Row | Point | Percentile (median) | Basic | BCa | Labels (pct / basic / BCa) | Reading |
|---|---:|---|---|---|---|---|
| m23 | −0.67 | [−1.38, +0.21] (−0.54) | [−1.55, +0.04] | [−1.68, −0.10] | includes / includes / below | method-dependent |
| m40 | −0.13 | [−1.03, +0.70] (−0.13) | [−0.96, +0.77] | [−1.03, +0.69] | includes / includes / includes | method-stable |
| j09 | −0.25 | [−0.47, +0.19] (−0.14) | [−0.69, −0.03] | [−0.72, −0.05] | includes / below / below | method-dependent |
| query-mean | −0.43 | [−1.05, +0.26] (−0.40) | [−1.13, +0.18] | [−1.14, +0.16] | includes / includes / includes | method-stable |
| img-mean-allseq | +0.57 | [−0.04, +1.24] (+0.48) | [−0.10, +1.18] | [+0.08, +1.47] | includes / includes / above | method-dependent |
| B3-behaviour | −0.30 | [−1.51, +0.17] (−0.27) | [−0.76, +0.92] | [−1.70, +0.13] | includes / includes / includes | method-stable |
| B3-infraction | +0.27 | [−0.38, +0.60] (+0.15) | [−0.07, +0.92] | [−0.04, +0.89] | includes / includes / includes | method-stable |

The percentile column of m23, m40, B3-behaviour and B3-infraction is D27's "three seeds − H21b" with the sign flipped
(recorded, gate 5); m23 there is +0.67 [−0.21, +1.38]. Only the B3-infraction BCa label rests on an unstable end (its
upper end, level 0.9991), and it reads "includes" either way. The m23 gap's BCa lower end has level 0.0051, just
above the 0.005 instability bar; its label rests on the upper end, not this one.

## R4: flags

| Group | z0 range | Acceleration range | Lower levels | Upper levels | Unstable lower / upper |
|---|---|---|---|---|---|
| Three-seed, 7 cells | 0.53 to 1.18 | −0.081 to 0.028 | 0.197 to 0.656 | 0.99926 to 0.99999 | 0 / 7 |
| H21b, 7 cells | 0.53 to 1.59 | −0.002 to 0.063 | 0.190 to 0.890 | 0.99896 to 1.00000 | 0 / 7 |
| Gap, 7 cells | −0.70 to 0.54 | −0.010 to 0.035 | 0.0003 to 0.197 | 0.705 to 0.99906 | 1 / 1 |

No BCa interval is undefined, and no draw is undefined in either pool (score and floor both 0 never occurs).

## Gates (all passed before any new number was written)

`run.py` checks each to 1e-9 and stops on the first failure; `results.json` records all nine as passed.

1. **Three-seed points.** The floor point and the seven ratio points equal D27 `results.json`.
2. **Three-seed draws.** Point, median and percentile interval of the floor and of m23, m40, B3-behaviour and
   B3-infraction equal D27 Part A, so these are D27's draws.
3. **H21b, bca-floor.** The floor summary and every number of bca-floor's five H21b cells (percentile, basic, BCa,
   z0, acceleration, levels, flags) are reproduced, which also checks the jackknife.
4. **H21b's other two rows.** query-mean and img-mean-allseq points equal `pool-size/draws.json` n100-full.
5. **Paired gap.** For D27's four Part A rows, the gap's percentile summary equals D27's three-seed-minus-H21b
   summary with the sign flipped.
6. **Pairing.** Both pools hold the same 100 sorted pair keys.
7. **Code.** `tests/test_h27_three_seed_bca.py` pins the paired-gap BCa construction to `scipy.stats.bootstrap`
   (`paired=True`, `method="BCa"`) at relative tolerance 1e-12, and tests the sign flip and the reading rules
   (6 tests pass; bca-floor's 4 tests, which pin `bca` and `basic` to scipy, also pass).

## Deviations from the protocol

None in method. For the record:

1. **Workers.** The protocol, `run.py`, the test, `results.json` and `run.log` were written and run by laptop worker
   20261220-004001-27615, which stopped on a usage limit before the report. Worker 20261220-053701-15913 merged those
   commits unchanged, reran `run.py` to a scratch file (every number in `results.json` reproduced exactly, all gates
   passed) and wrote this report, the findings line and the journal entry.
2. **Compute.** Two worker threads, BLAS pinned to 1 thread, on the laptop. The rerun took 249 s of wall time, and
   its `results.json` is byte-identical to the committed one.

## Limits

The protocol's limits, unchanged:

- The corrections are not shown to be calibrated on either pool (see above), and nothing tests them on the gap.
- Fixed axes omit fit noise. The analysis is post hoc: seed 29 and every three-seed read were known first.
- H21b is the pool m23 was selected on. Seeds 28 and 29 drove on A5000 GPUs and seed 27 on A40s. The unit sets
  differ (three-seed 5, H21b 6).
- No multiplicity correction: 7 rows on 2 pools plus 7 gaps are read together, and no claim rides on any one cell.
