# Why does the per-unit median margin over m23 reverse rank between H21b and H27? (report)

**Post hoc, exploratory, descriptive.** Protocol: `protocol.md` (b2a9e41), committed before `run.py` existed and
before any number here was computed. Code: `run.py` and `tests/test_median_reversal.py` (24f0148). Outputs:
`reversal.json`, `run.log`; independent recount `check.py` (bc30d61). Every number below is **measured** by that run unless marked otherwise.
This chooses no method, changes no locked reading (H27 stays `no_conclusion`; the freeze-rule reading stands), and
is a rescore of stored per-unit scores, so VARIANTS.md's count does not change.

## Answer

- **By the protocol's rule, three explanations are supported and they are not separable on these rows:** (a) the
  unit set changes between pools, (b) the margin depends on m23's own per-unit profile, and (c) few units, so one
  unit can decide the median. (d) selection on H21b with a group split is not supported. So no line goes into
  `research/findings.md`.
- **"Supported" here means weakened, not fixed.** Every supported test still has a negative point rho; only its
  interval now reaches 0. No test turns D into a score that transfers rank. D's reversal (−0.69 [−0.89, −0.35])
  stands as measured, so a per-unit median margin must not be used to pick methods.
- **What the numbers suggest (descriptive, not tested by the rule).** The median of six or seven per-unit margins
  compares different units on each pool. On H21b the median sits on BadParking, FullyBlocked, CustomObstacles or
  Animals; on H27 it sits on ConstructionPermutations for 14 of 24 rows, a unit that is not primary on H21b. For 19
  of the 23 judged rows the median units on the two pools share no unit. The mean over the same units transfers
  rank (0.78), so the problem is taking the median of margins, not the units themselves. It is not specific to
  m23: with each of the 24 rows as reference, 19 give a negative rho (−0.71 to +0.43, m23 −0.69, the second
  lowest).

## Gate (passed, measured)

`run.py` rebuilt D(m23, primary units) for all 24 rows on both pools from `../rank-transfer-why/why.json`. Each
equals `../freeze-rule/freeze.json`'s D point margin, and the Spearman (−0.6891) and its interval equal the stored
values; the largest difference is 0.0 (limit 1e-9). A second run wrote a byte-identical `reversal.json`.
`check.py` recounted every point rho below, every median unit and the supported set without numpy, scipy or
`run.py`'s code; all match to 1e-9.

## Tests (measured)

Spearman between the 24 rows' H21b and H27 values, 95% interval from 2,000 row draws (seed 0). No draw was
undefined. "Removed" means the interval's upper end is at or above 0.

| Test | Variant | Spearman | Removed |
|---|---|---|---|
| Base (freeze-rule D) | median margin over m23, primary units | −0.69 [−0.89, −0.35] | no |
| (a) Unit set | the 5 common units on both pools | −0.43 [−0.75, +0.01] | yes |
| (b) Reference | B3-behaviour instead of m23 | −0.23 [−0.62, +0.20] | yes |
| (d) Selection | 20 searched rows only | −0.74 [−0.91, −0.43] | no |

(c) Leave one unit out (dropped from every pool where it is primary):

| Unit dropped | Spearman | Removed |
|---|---|---|
| BadParking | −0.19 [−0.60, +0.30] | yes |
| Animals | −0.34 [−0.73, +0.17] | yes |
| PedestriansOnRoad | −0.36 [−0.68, +0.09] | yes |
| RightConstruction (H21b only) | −0.41 [−0.74, +0.05] | yes |
| ConstructionPermutations (H27 only) | −0.62 [−0.84, −0.26] | no |
| ConstructionPedestrian (H27 only) | −0.69 [−0.87, −0.36] | no |
| CustomObstacles | −0.70 [−0.88, −0.41] | no |
| FullyBlocked | −0.72 [−0.87, −0.42] | no |

Four of eight single removals reach 0. Dropping a unit from a 6-unit pool also changes the median from the mean of
two values to one value, so these removals change two things at once.

## Descriptive (not part of the reading)

- **Median units of D(m23, primary).** H27: ConstructionPermutations for 14 rows, CustomObstacles 6, BadParking 2,
  Animals 1, PedestriansOnRoad 1. H21b (two middle units of six): BadParking with FullyBlocked 7, BadParking with
  CustomObstacles 5, Animals with FullyBlocked 4, and five other pairs for the remaining 8 rows. Per-row list in `reversal.json`.
- **m23's profile.** m23's PedestriansOnRoad score falls from 0.325 to 0.061; its other common units move by at
  most 0.013. On H27 m23 is lowest on PedestriansOnRoad (0.061) and ConstructionPermutations (0.071), so most rows
  have positive margins on those two. B3-behaviour minus m23 per unit is at most 0.04 in size on every primary unit except
  PedestriansOnRoad (−0.259) on H21b and ConstructionPedestrian (−0.064) on H27.
- **Rho by reference.** D's Spearman with each of the 24 rows as reference runs from −0.71 (j66) to +0.43 (j38);
  19 of 24 are negative. The reference-free median of a row's own per-unit scores gives +0.33 (point only).
- **Group shift.** Mean H27 − H21b change in D: +0.015 for the 20 searched rows, +0.023 for the 4 added rows.

## Limits

- 24 rows, not independent: 17 of the 20 searched rows pool their axes with the same whole-route L8 view, so
  near-copies count as separate rows and intervals are too narrow.
- Rows were selected on H21b; every H21b value of a searched row is in-sample.
- Test (c) has eight tries, so its "supported" is lenient; (d) has only 20 rows.
- "Removed" only asks whether the interval reaches 0, so a test can pass while its point rho stays well below 0,
  as all three supported tests do.
- D's reversal and all H27 scores were known before the protocol. Only SimLingo; the pools differ in seeds per pair
  (3 against 2) and in primary units.

## Commands

```bash
export PATH=/opt/miniconda3/bin:$PATH
PYTHONPATH=src python -m pytest -q tests/test_median_reversal.py
PYTHONPATH=src python scripts/check_sealed_imports.py
PYTHONPATH=src python results/h21/median-reversal/run.py | tee results/h21/median-reversal/run.log
python results/h21/median-reversal/check.py
```
