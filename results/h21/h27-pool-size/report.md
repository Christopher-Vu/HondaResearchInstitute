# Does the pool-size rise replicate on fresh seeds, and is H27's low m23 low at every size? (result)

**Post hoc, exploratory.** Protocol: `protocol.md`, committed (efb2b82) before `run.py` existed and before any
sub-pool number existed. Outputs: `draws.json` (305 draws), `summary.json`, `run.log`. Every number below is
**measured** by that run unless marked otherwise. A rescore and refit of existing frozen rows: `VARIANTS.md` is
unchanged, H27 is read only, and H27's locked decision stays `no_conclusion`. Nothing here is significant.

## Answer

- **(a) The rise is not seen at two seeds per pair, fresh or dev.** On H27, m23's median ratio is 1.26 at 34 pairs
  and 1.27 at 100 (rise +0.02, `not_size_dependent`), so H27 reads `does_not_replicate`. Only one of the three
  two-seed H21b pools replicates (no24, m23 +0.72 with the infraction log −0.25); no25 does not (+0.19) and no26
  reads no conclusion (+0.48). By the locked rule, H27's failure to replicate is not specific to fresh seeds.
- **The original finding weakens on more draws.** On the three-seed pool, the 20-draw plan moves m23's 34-pair
  median from 1.51 (the first 10 draws, which reproduce `../pool-size/` exactly) to 1.76, so its rise falls from 0.60
  to 0.35, which reads `no_conclusion`. query-mean still rises there (+0.62) and on H27 (+0.59).
- **(b) H27's m23 is below all three two-seed pools at every size (`all_sizes`).** The gap grows with size: −0.015 at
  34 pairs, −0.20 at 50, −0.31 at 67, −0.37 at 100. At 34 pairs it is nominal, and at 34 and 100 pairs the infraction
  log, which no search touched, is also lower on H27. So the lower m23 is m23-specific only at 50 and 67 pairs.

## (a) Rise from 34 to 100 pairs

Rise = the 100-pair ratio minus the 34-pair median over 20 draws. Reading bars, unchanged from `../pool-size/`:
above 0.5 `size_dependent`, below 0.3 `not_size_dependent`, else no conclusion.

| Pool | m23 | m40 | query-mean | img-mean-allseq | B3-behaviour | B3-infraction | Refit verdict |
|---|---:|---:|---:|---:|---:|---:|---|
| h27 (27+28) | +0.02 | +0.02 | **+0.59** | +0.16 | −0.27 | −0.04 | does not replicate |
| no24 (25+26) | **+0.72** | **+0.61** | **+1.05** | −0.14 | −0.03 | −0.25 | replicates |
| no25 (24+26) | +0.19 | +0.33 | +0.15 | −0.02 | −0.37 | +0.05 | does not replicate |
| no26 (24+25) | +0.48 | **+0.58** | **+0.68** | **+0.62** | −0.15 | −0.19 | no conclusion |
| h21b3 (24-26) | +0.35 | +0.16 | **+0.62** | −0.34 | −0.12 | +0.22 | no conclusion |

Bold: above 0.5. h21b3's verdict is a check on the original reading and does not enter the answer.

## (b) m23 at matched size and two seeds per pair

Cells: median over the size's draws with units, range in brackets; 100 pairs is the single full pool.

| Pairs | h27 | no24 | no25 | no26 | H27 − lowest | Reading |
|---:|---|---|---|---|---:|---|
| 34 | 1.26 [0.85, 1.73] | 1.27 [0.91, 2.00] | 1.44 [0.94, 2.43] | 1.39 [0.90, 2.06] | −0.015 | lower |
| 50 | 1.29 [0.94, 2.02] | 1.55 [1.00, 2.18] | 1.54 [1.16, 2.06] | 1.49 [1.03, 2.43] | −0.20 | lower |
| 67 | 1.39 [1.06, 2.72] | 1.75 [1.17, 2.58] | 1.70 [1.10, 2.18] | 1.71 [1.23, 2.36] | −0.31 | lower |
| 100 | 1.27 | 2.00 | 1.64 | 1.86 | −0.37 | lower |

- **Paired check:** on the same pair set, H27's m23 is below the mean of the three two-seed pools in 8 of 12
  usable draws at 34 pairs (8 dropped for lack of units), 14 of 20 at 50 and 16 of 20 at 67. No size is flagged
  `fragile`.
- **Controls, same rule:** B3-infraction is also lower on H27 at 34 (−0.02) and 100 (−0.12), not at 50 (+0.10) or
  67 (+0.02). m40 is lower at 67 (−0.14) and 100 (−0.27), not at 34 (+0.04) or 50 (+0.06).

## Draws and units

| Pool | Draws without units at 34 / 50 / 67 | Median units at 34 / 50 / 67 / 100 | Median failing at 34 / 100 |
|---|---|---|---|
| h27 | 7 / 0 / 0 | 1 / 3 / 4 / 7 | 42 / 126 |
| no24 | 4 / 0 / 0 | 1 / 3 / 4 / 6 | 41 / 122 |
| no25 | 6 / 0 / 0 | 1 / 3 / 4 / 7 | 39 / 118 |
| no26 | 4 / 0 / 0 | 1 / 3 / 3 / 6 | 35 / 108 |
| h21b3 | 0 / 0 / 0 | 2.5 / 4 / 5 / 6 | 57 / 174 |

No cell is untested (at most 7 of 20 draws left out). Every per-pool, per-size median, minimum and maximum of all six
rows is in `summary.json`.

## Checks

- **Gates pass.** H27's full pool reproduces `results/h27/read.json`, and each two-seed full pool reproduces
  `../two-seed-floor/ratios.json`: routes, failing and units exactly, floor and ratios within 1e-6. The three-seed
  pool's 31 draws equal `../pool-size/draws.json` with a largest difference of 0.0.
- **`check.py` passes.** It shares no code with `run.py`. It regenerates the plan, recuts all 305 draws from the raw
  routes (routes, failing, units), rechecks the gates, and recomputes every cell, reading and verdict. It also refits
  10 draws that no gate covers (two per pool, drawn with seed 0) from its own cut: all equal within 1e-9.
- **Resumed run.** The first run was stopped by a usage limit, then crashed at its final sort: draws were saved
  under their work-directory name (`h27-n34-d5`) but looked up by plan name (`n34-d5`). The same bug made the resume
  rerun saved draws, so the 341 saved records hold 305 distinct draws; the 36 repeats are identical. The fix
  (f4df962, with a test) keys draws by plan name; the stripped and deduplicated draws were then reused.

## Limits

- Sub-pools of one pool overlap heavily, so their spread understates fresh pools'. Medians over 20 draws, no
  intervals.
- Each 100-pair point is one pool, and every rise rests on it. The reading bars are fixed, so a rise near 0.5 (no26,
  +0.48) flips on small changes.
- At 34 pairs the median draw scores one unit, and 4 to 7 of 20 two-seed draws have none, so the 34-pair cells are
  noisy. h21b3's 34-pair median moved by 0.25 between the first and second ten draws.
- Units are admitted per draw, so pools score different units at the same pair set.
- H27's seed 28 drove on A5000s, the H21b seeds on A40s. no25 and no26 hold seed 24, which m23 and m40 were frozen
  on; no24 does not. SimLingo outcomes were read before scoring for every pool here.
