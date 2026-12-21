# H27 window and top-k: the no-conclusion read depends on both settings (descriptive)

**Post hoc, descriptive.** Protocol: `protocol.md` (31da20f), committed before `run.py` existed or any number below
was computed. Code: `run.py` (577882f; 3d46c14 and 81c4da8 change only a reported cross-check and a descriptive
label, see "Checks"). Outputs: `results.json`, `run.log`. Every number below is **measured** by that run unless it is
marked "recorded". Nothing here changes H27's locked `no_conclusion` (`results/h27/report.md`), and no method or
setting was chosen, changed or tuned.

H27's locked read is m23's ratio to the random-group floor on fresh SimLingo seeds 27 and 28, read at the approach
window W = 50 frames and the axis budget k = 10 (the top-k a row is scored on). This rereads it on a 2 x 3 grid,
W in {20, 50} and k in {5, 10, 15}, under two rules fixed in the protocol: Rule A uses the locked bars (held at 1.7
or above, fell at 1.2 or below); Rule B keeps the fell bar and sets the held bar at 0.8 x m23's in-sample H21b ratio
at the same cell, the way the H27 protocol derived 1.7.

## Answer

- **By the protocol's rule, the read depends on W or k.** Two of the five cells other than W 50 / k 10 change the
  reading under both rules, and they move it in opposite directions:
  - at **W 50 / k 5**, m23's ratio is 1.14, 0.065 under the 1.2 bar, so it reads `fell`;
  - at **W 20 / k 15**, it is 1.73, 0.033 over the 1.7 bar and 0.136 over Rule B's 1.60, so it reads `held`.
- **Rule B alone also reads `held` at W 20 / k 5 and W 20 / k 10** (1.32 against a bar of 1.02; 1.50 against 1.32).
  Only W 50 / k 15 (1.54) reads `no_conclusion` under both rules, like the locked cell (1.27).
- **So no single reading is stable across the grid.** A smaller budget pushes the read to `fell`, and a shorter window
  with a larger budget pushes it to `held`. Both flips are within 0.07 of a bar, and each lies inside the ratio's
  own bootstrap interval (W 50 / k 5: [0.85, 1.22]; W 20 / k 15: [0.99, 1.78]). The protocol counts a flip of any
  size, so the answer is clear in its sense, but it says that the locked setting sits between two readings, not that
  another setting gives a firm one.
- **m23 never separates from B3-behaviour.** Its difference from B3-behaviour has a 95% interval that includes 0 in
  every cell of both pools, as in the locked read.

### How the two settings move m23 (descriptive)

- **k raises every row's ratio on this pool but B3-infraction's from k 10 to 15**, m23's included: at W 50 m23 goes 1.14, 1.27, 1.54 for k 5, 10, 15,
  and B3-behaviour goes 1.03, 1.19, 1.38. The floor rises too (0.086, 0.098, 0.105). At k 15 only m23 and m40 can add
  axes (every other row emits at most 10), which favours them.
  *Correction, 2026-12-20 (review r44, from the mock paper's appendix fact check):* this bullet first said "k raises
  every row's ratio". B3-infraction's ratio falls from 1.8861 at k 10 to 1.8803 at k 15 in both windows
  (`results.json` pools.two.cells.W{20,50}_k{10,15}.rows.B3_infraction.ratio); every other row rises at each step, and
  on the three-seed pool every row rises. No reading changes.
- **W 20 raises m23 on the fresh two-seed pool but lowers it in-sample.** On H27 two-seed, m23 is higher at W 20 than
  at W 50 at every k (+0.18, +0.23, +0.20). On H21b, the in-sample pool, it is lower at W 20 at every k (1.27 against
  1.83, 1.65 against 2.11, 2.00 against 2.28). That is why Rule B, whose bar follows the in-sample level, reads
  `held` in all three W 20 cells and in no W 50 cell.
- **The three-seed pool does not share that W pattern.** There m23 is lower at W 20 at every k (1.44 against 2.25,
  1.98 against 2.78, 2.29 against 3.05), like H21b. No interval was computed for any W or k difference.

### Three-seed pool (descriptive)

On seeds 27 + 28 + 29, m23 reads `held` at the locked cell (2.78, recorded in `read3.json`) and under both rules in
four of the five other cells. At W 20 / k 5 it is 1.44, which reads `no_conclusion` under Rule A and `held` under
Rule B. Applied to this pool, the rule gives "depends only through the bar".

## Checks

- **The reproduction gate passed.** At W 50 / k 10, `run.py`'s cell equals `results/h27/read.json` (two-seed) and
  `read3.json` (three-seed) to within 1e-12 on routes, failing routes, primary units, the floor's best-size mean, and
  every row's rank-averaged score, top-10 score, ratio, difference from B3-behaviour and its interval. The W 50
  rebuild from `frames.npz` equals `cache-w50.npz` on all three pools. m15-source, m39-source and query-mean refit on
  `cache-w50.npz` equal the recorded axes, and the round-robin at cap 10 equals the recorded `m23.json` and
  `m40.json`. H21b's m23 ratio at the locked cell is 2.1073, which rounds to the recorded 2.11.
- **robust-h21b cross-check (reported, not a gate).** H21b's W 20 m15-source, and m23 at W 20 / k 10, W 50 / k 5 and
  W 50 / k 15, group exactly the same routes as robust-h21b's files (`m15-source-w20`, `m23-W20`, `m23-M5`,
  `m23-M15`). The comparison uses axis membership, not whole files, because robust-h21b names its W 20 sources
  differently (3d46c14).
- **The run reproduces.** Two earlier workers' runs, saved at 11:32 and 16:24 PT on 2026-12-13 (the second a full
  14-minute run, logged in `run.log`), wrote the same numbers. This session reran every part of `run.py` (gates, H21b in-sample ratios,
  both pools) against the saved `results.json`; the largest difference was 0.0.
- **One label changed after the numbers were seen (81c4da8).** `answer()` first counted any reading other than
  `no_conclusion` as a flip. That is right for the two-seed pool, whose locked cell reads `no_conclusion` under both
  rules, but wrong for the three-seed pool, whose locked cell reads `held`; there it printed "depends on W or k". It
  now compares each cell with the locked cell's own reading. The two-seed answer is unchanged; only the three-seed
  descriptive label changed, to "depends only through the bar".
- **W 100 was not run.** `frames.npz` stores at most 50 frames per route, so a last-100 window would repeat W 50.

## m23, the decision row

Each ratio cell gives the point (the full pool), then the bootstrap median, then the 2.5th to 97.5th percentile over
2,000 pair-bootstrap draws (axes fixed, floor recomputed in every draw). The last three columns are m23's distance to
each bar. "H21b m23" is the in-sample ratio at the same cell; Rule B's held bar is 0.8 times it.

**Two-seed pool (seeds 27 + 28, the locked read; 393 routes, 126 failing, 7 primary units)**

| Cell | Floor (best size) | m23 ratio, median [95%] | H21b m23 | Rule B held bar | Rule A | Rule B | − 1.7 | − 1.2 | − bar B |
|---|---|---|---:|---:|---|---|---:|---:|---:|
| W 50 / k 10 (locked) | 0.0985 (12) | 1.27, med 1.08 [0.80, 1.41] | 2.11 | 1.69 | `no_conclusion` | `no_conclusion` | −0.429 | +0.071 | −0.415 |
| W 50 / k 5 | 0.0861 (25) | 1.14, med 1.03 [0.85, 1.22] | 1.83 | 1.46 | `fell` | `fell` | −0.565 | −0.065 | −0.327 |
| W 50 / k 15 | 0.1053 (8) | 1.54, med 1.23 [0.84, 1.65] | 2.28 | 1.82 | `no_conclusion` | `no_conclusion` | −0.164 | +0.336 | −0.284 |
| W 20 / k 5 | 0.0861 (25) | 1.32, med 1.20 [1.01, 1.45] | 1.27 | 1.02 | `no_conclusion` | `held` | −0.381 | +0.119 | +0.302 |
| W 20 / k 10 | 0.0985 (12) | 1.50, med 1.26 [0.98, 1.57] | 1.65 | 1.32 | `no_conclusion` | `held` | −0.199 | +0.301 | +0.180 |
| W 20 / k 15 | 0.1053 (8) | 1.73, med 1.39 [0.99, 1.78] | 2.00 | 1.60 | `held` | `held` | +0.033 | +0.533 | +0.136 |

**Three-seed pool (seeds 27 + 28 + 29, descriptive; 589 routes, 188 failing, 5 primary units)**

| Cell | Floor (best size) | m23 ratio, median [95%] | H21b m23 | Rule B held bar | Rule A | Rule B | − 1.7 | − 1.2 | − bar B |
|---|---|---|---:|---:|---|---|---:|---:|---:|
| W 50 / k 10 (locked) | 0.0844 (18) | 2.78, med 2.39 [1.51, 3.13] | 2.11 | 1.69 | `held` | `held` | +1.078 | +1.578 | +1.092 |
| W 50 / k 5 | 0.0778 (37) | 2.25, med 2.06 [1.35, 2.65] | 1.83 | 1.46 | `held` | `held` | +0.548 | +1.048 | +0.785 |
| W 50 / k 15 | 0.0881 (12) | 3.05, med 2.54 [1.60, 3.31] | 2.28 | 1.82 | `held` | `held` | +1.352 | +1.852 | +1.231 |
| W 20 / k 5 | 0.0778 (37) | 1.44, med 1.35 [1.07, 1.65] | 1.27 | 1.02 | `no_conclusion` | `held` | −0.260 | +0.240 | +0.423 |
| W 20 / k 10 | 0.0844 (18) | 1.98, med 1.75 [1.19, 2.34] | 1.65 | 1.32 | `held` | `held` | +0.278 | +0.778 | +0.656 |
| W 20 / k 15 | 0.0881 (12) | 2.29, med 1.96 [1.22, 2.67] | 2.00 | 1.60 | `held` | `held` | +0.589 | +1.089 | +0.691 |

## All rows (descriptive)

Ratio to the floor at each cell. Rows that do not read the driving-queries window slot (j09, B3-behaviour,
B3-infraction, img-mean-allseq) keep their recorded axes at both W, so they change only with k.

**Two-seed pool**

| Row | W 50 / k 10 | W 50 / k 5 | W 50 / k 15 | W 20 / k 5 | W 20 / k 10 | W 20 / k 15 |
|---|---:|---:|---:|---:|---:|---:|
| m23 | 1.27 | 1.14 | 1.54 | 1.32 | 1.50 | 1.73 |
| m40 | 1.38 | 1.32 | 1.41 | 1.73 | 1.98 | 2.07 |
| j09 | 1.62 | 1.28 | 1.83 | 1.28 | 1.62 | 1.83 |
| B3-behaviour | 1.19 | 1.03 | 1.38 | 1.03 | 1.19 | 1.38 |
| B3-infraction | 1.89 | 1.75 | 1.88 | 1.75 | 1.89 | 1.88 |
| query-mean | 1.70 | 1.33 | 1.82 | 1.43 | 1.67 | 1.82 |
| img-mean-allseq | 1.66 | 1.42 | 1.71 | 1.42 | 1.66 | 1.71 |
| Floor | 0.098 | 0.086 | 0.105 | 0.086 | 0.098 | 0.105 |

Difference from B3-behaviour in rank-averaged score, point and 95% pair-bootstrap interval:

| Row | W 50 / k 10 | W 50 / k 5 | W 50 / k 15 | W 20 / k 5 | W 20 / k 10 | W 20 / k 15 |
|---|---|---|---|---|---|---|
| m23 | +0.008 [−0.075, +0.039] | +0.009 [−0.048, +0.028] | +0.017 [−0.065, +0.065] | +0.025 [−0.028, +0.050] | +0.031 [−0.048, +0.066] | +0.037 [−0.043, +0.086] |
| m40 | +0.019 [−0.065, +0.076] | +0.025 [−0.037, +0.073] | +0.003 [−0.083, +0.070] | +0.061 [−0.026, +0.107] | +0.078 [−0.031, +0.134] | +0.073 [−0.033, +0.143] |
| j09 | +0.042 [−0.042, +0.079] | +0.022 [−0.034, +0.046] | +0.048 [−0.046, +0.094] | +0.022 [−0.034, +0.046] | +0.042 [−0.042, +0.079] | +0.048 [−0.046, +0.094] |
| B3-infraction | +0.069 [+0.021, +0.105] | +0.063 [+0.013, +0.098] | +0.053 [+0.011, +0.083] | +0.063 [+0.013, +0.098] | +0.069 [+0.021, +0.105] | +0.053 [+0.011, +0.083] |
| query-mean | +0.050 [−0.040, +0.102] | +0.027 [−0.035, +0.056] | +0.046 [−0.052, +0.116] | +0.035 [−0.019, +0.066] | +0.047 [−0.033, +0.093] | +0.046 [−0.045, +0.105] |
| img-mean-allseq | +0.047 [−0.038, +0.103] | +0.034 [−0.025, +0.072] | +0.035 [−0.056, +0.102] | +0.034 [−0.025, +0.072] | +0.047 [−0.038, +0.103] | +0.035 [−0.056, +0.102] |

Only B3-infraction's interval is above 0, and it is above 0 in every cell.

**Three-seed pool**

| Row | W 50 / k 10 | W 50 / k 5 | W 50 / k 15 | W 20 / k 5 | W 20 / k 10 | W 20 / k 15 |
|---|---:|---:|---:|---:|---:|---:|
| m23 | 2.78 | 2.25 | 3.05 | 1.44 | 1.98 | 2.29 |
| m40 | 2.00 | 1.63 | 2.27 | 2.24 | 2.67 | 2.84 |
| j09 | 1.73 | 1.39 | 1.87 | 1.39 | 1.73 | 1.87 |
| B3-behaviour | 1.77 | 1.36 | 1.90 | 1.36 | 1.77 | 1.90 |
| B3-infraction | 2.11 | 1.82 | 2.16 | 1.82 | 2.11 | 2.16 |
| query-mean | 2.75 | 1.89 | 3.03 | 1.49 | 1.73 | 1.86 |
| img-mean-allseq | 1.24 | 1.08 | 1.28 | 1.08 | 1.24 | 1.28 |
| Floor | 0.084 | 0.078 | 0.088 | 0.078 | 0.084 | 0.088 |

On this pool no row's difference from B3-behaviour has an interval wholly above 0 in any cell (`results.json`).

## Limits

- One model (SimLingo) and one fresh two-seed pool. The three-seed read is descriptive.
- Two W values only. W 100 cannot be computed, and nothing shorter than 20 was in robust-h21b's grid.
- At k 15 only m23 and m40 can gain axes, which favours them. j09 and img-mean-allseq do not vary with W.
- The ratio intervals hold axes fixed, so they omit the noise of refitting, and they are biased low: m23's two-seed
  medians sit 0.10 to 0.35 below their points.
- Both flips lie inside the ratio's own interval. The rule reads point values against fixed bars, as the locked read
  did, so it says how close the locked setting sits to a bar, not that another setting gives a firmer answer.
- The six cells are not independent tests, and there is no multiplicity correction.

## Commands

    PYTHONPATH=src /opt/miniconda3/bin/python -m pytest -q results/h21/h27-window-topk/test_run.py
    PYTHONPATH=src /opt/miniconda3/bin/python results/h21/h27-window-topk/run.py
