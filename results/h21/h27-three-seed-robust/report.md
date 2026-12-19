# D27: three earlier H27 checks on the three-seed H27 pool (report)

**Post hoc, descriptive.** Protocol: `protocol.md` (40294856), committed before `run.py` existed and before any
number below was computed. Code: `run.py`. Outputs: `results.json` (every number), `run.log`. Every number below is
**measured** by that run unless it is marked "recorded" (copied from an earlier report, which the run then
reproduced where a gate says so). Nothing here changes H27's locked `no_conclusion`; no method was chosen, tuned or
added, and `VARIANTS.md` is unchanged. Dev data only; nothing read `gaps/sealed/` or any UniAD file.

The three-seed pool is fresh SimLingo seeds 27 to 29: 589 scored routes, 188 failing, 100 pairs, and 5 primary
units (BadParking, CustomObstacles, FullyBlocked, PedestriansOnRoad, RightConstruction). The two-seed pool is seeds 27
and 28 (393 routes, 126 failing, 7 units). H21b is dev seeds 24 to 26 (593 routes, 174 failing, 6 units), the pool m23
was selected on.

## Answer

| Check | Reading on two seeds (recorded) | Reading on three seeds | Protocol label |
|---|---|---|---|
| A, m23 ratio interval against the floor | includes 1: [0.80, 1.41] | above 1: [1.51, 3.13] | differs |
| A, m23 minus H21b | below 0: −0.70 [−1.70, −0.16] (H21b-67, refit) | includes 0: +0.67 [−0.21, +1.38] (full H21b, paired) | differs |
| B, rows clearing B3-behaviour, rank-averaged | B3-infraction | none | differs |
| B, rows clearing B3-behaviour, top-10 | none | none | agrees |
| B, partial order depends on the metric | yes (2 pairs) | yes (1 pair) | agrees |
| C, which unit carries m23's change from H21b | PedestriansOnRoad, 70% of a drop | PedestriansOnRoad, 112% of a rise | agrees (sign flipped) |

- **On three seeds, m23 is not outside H21b's noise.** The two-seed check read m23's drop as outside H21b's
  matched-size noise. On three seeds m23 sits above its H21b level, and the paired interval includes 0. m23's ratio
  interval also clears the floor on three seeds, where on two seeds it did not.
- **B3-infraction no longer clears B3-behaviour.** On two seeds it was the one row that did, under the
  rank-averaged metric only. On three seeds no row clears B3-behaviour under either metric. So the two-seed
  separation and its dependence on the metric do not carry over.
- **PedestriansOnRoad is the unit that moves m23, in both directions.** On three seeds m23's best axis for the unit is
  a 9-route group made entirely of failing PedestriansOnRoad routes from pairs f2d-86 to f2d-89. It is small, as on
  H21b, but no single pair holds half of it, unlike H21b's 4-route group (3 routes from f2d-86). Between the two H27
  reads, the PedestriansOnRoad term alone is 101% of m23's rise from 1.27 to 2.78.

So the two-seed readings that pointed to a fall for m23 (outside H21b's noise, PedestriansOnRoad lost) reverse on
three seeds, and the rise also comes from PedestriansOnRoad. This fits the seed-pairs report: the change comes with
seed 29.

## Gates: all passed (measured)

`run.py` asserts each of these to 1e-9 before it writes anything:

- **A.** The three-seed points equal `results/h27/read3.json`. Point, median and interval of every row and of the
  floor equal `h27-seed-pairs/results.json` (`cells.primary.s27-28-29`). The fixed-axes three-seed intervals below
  are therefore that report's numbers, reproduced, not new ones. H21b's bootstrap equals `floor-ratio-ci/ratios.json`.
  Both pools have the same 100 pair keys, so the draws are paired.
- **B.** The units, the seven rows' rank-averaged and top-10 points, m23's rank-averaged interval against
  B3-behaviour and the rank-averaged floor all equal `read3.json`.
- **C.** `h27-unit-decomp`'s own gate passes on H21b and on two seeds. The three-seed units, scores, per-unit scores
  and floor equal `read3.json`. The H21b and two-seed pools and the H21b-to-two-seed decomposition equal
  `h27-unit-decomp/decomp.json` in every number.

## Part A: floor-ratio interval

Each cell gives the point (the full pool), then the bootstrap median, then the 2.5th to 97.5th percentile over 2,000
pair-bootstrap draws. Axes and units are fixed, and the floor is recomputed in every draw.

| Row | Three seeds | Two seeds (recorded) | Two seeds, refit per draw (recorded, D1) | H21b |
|---|---|---|---|---|
| m23 | 2.78, med 2.39 [1.51, 3.13] | 1.27, med 1.08 [0.80, 1.41] | 1.27, med 1.48 [0.90, 2.21] | 2.11, med 1.82 [1.06, 2.63] |
| m40 | 2.00, med 1.73 [1.08, 2.94] | 1.38, med 1.17 [0.72, 1.67] | 1.38, med 1.40 [0.82, 2.16] | 1.86, med 1.66 [0.98, 2.48] |
| B3-infraction | 2.11, med 1.86 [1.37, 2.51] | 1.89, med 1.61 [1.28, 2.05] | 1.89, med 1.59 [1.26, 2.04] | 2.38, med 2.00 [1.60, 2.46] |
| B3-behaviour | 1.77, med 1.55 [1.00, 2.75] | 1.19, med 1.06 [0.79, 1.68] | 1.19, med 1.20 [0.84, 1.72] | 1.48, med 1.28 [0.82, 1.70] |
| Floor | 0.084, med 0.101 [0.080, 0.123] | 0.098, med 0.123 [0.105, 0.143] | same as fixed | 0.090, med 0.107 [0.087, 0.127] |

The two-seed report printed m23's D1 upper end as 2.22. The stored value is 2.2150, so it rounds to 2.21.

**Against H21b.** Three seeds minus H21b, paired by pair (draw b gives each pair the same count in both pools),
compared with the two-seed check's H27 minus H21b cut to 67 pairs and refit (recorded):

| Row | Three seeds − H21b | Label | Two seeds − H21b-67 (recorded) | Label | Reading |
|---|---|---|---|---|---|
| m23 | +0.67, med +0.54 [−0.21, +1.38] | includes | −0.70 [−1.70, −0.16] | below | differs |
| m40 | +0.13, med +0.13 [−0.70, +1.03] | includes | −0.53 [−1.61, +0.03] | includes | agrees |
| B3-infraction | −0.27, med −0.15 [−0.60, +0.38] | includes | −0.32 [−1.16, +0.04] | includes | agrees |
| B3-behaviour | +0.30, med +0.27 [−0.17, +1.51] | includes | −0.38 [−1.10, +0.21] | includes | agrees |

**Against the floor:**

| Row | Three seeds | Two seeds | Reading |
|---|---|---|---|
| m23 | above | includes | differs |
| m40 | above | includes | differs |
| B3-infraction | above | above | agrees |
| B3-behaviour | edge (lower end 1.004) | includes | no reading |

- **The intervals lean low again.** Every three-seed bootstrap median is below its point: m23 by 0.39, m40 by 0.26,
  B3-infraction by 0.25 and B3-behaviour by 0.22. The cause is the same as on two seeds: a resampled pool holds fewer
  distinct failing routes, so its floor rises (median 0.101 against 0.084). So the "above floor" labels are
  conservative.
- **Only m23 changes its H21b label.** m23, m40 and B3-behaviour all change the sign of their difference from H21b,
  and B3-infraction stays below it. But only m23's two-seed interval excluded 0, so only m23's label changes.
- **The comparators differ in how they are built.** The two-seed comparator was 2,000 refit draws of 67 H21b pairs.
  The three-seed comparator is H21b's own bootstrap at full size, with fixed axes on both sides. Both labels answer
  the same question: is H27 outside H21b's noise at matched size?

## Part B: top-10, the prereg's secondary metric

Seven rows, the five primary units of the three-seed pool. The intervals are 95% pair-bootstrap intervals over
2,000 draws. Each ratio is the score divided by the floor of the same metric. The floor's best size is 18 under both
metrics: rank-averaged 0.0844 (97.5th percentile 0.1046), top-10 0.1067 (0.1337).

| Row | Rank-avg score | Ratio | Minus B3-behaviour | Top-10 score | Ratio | Minus B3-behaviour |
|---|---|---|---|---|---|---|
| m23 | 0.234 | 2.78 | +0.085 [−0.041, +0.157] | 0.311 | 2.91 | +0.109 [−0.062, +0.226] |
| m40 | 0.168 | 2.00 | +0.019 [−0.090, +0.123] | 0.258 | 2.42 | +0.055 [−0.077, +0.214] |
| j09 | 0.146 | 1.73 | −0.004 [−0.128, +0.044] | 0.203 | 1.90 | +0.001 [−0.165, +0.079] |
| query-mean | 0.232 | 2.75 | +0.083 [−0.022, +0.148] | 0.336 | 3.15 | +0.134 [−0.012, +0.246] |
| img-mean-allseq | 0.104 | 1.24 | −0.045 [−0.156, +0.010] | 0.131 | 1.22 | −0.072 [−0.220, +0.024] |
| B3-behaviour | 0.149 | 1.77 | rival | 0.202 | 1.90 | rival |
| B3-infraction | 0.178 | 2.11 | +0.028 [−0.034, +0.077] | 0.216 | 2.03 | +0.014 [−0.032, +0.067] |

Two-seed numbers for the same table: `results/h21/top10-secondary/report.md`, H27 table (recorded). For the four
Part A rows, the two-seed top-10 ratios were m23 1.29, m40 1.32, B3-infraction 1.73 and B3-behaviour 1.57. On three
seeds they are 2.91, 2.42, 2.03 and 1.90.

**Pairs that the prereg rule separates** (interval clear of 0 by more than 0.002). Every other pair of the 21 includes
0 under both metrics; all 21 are in `results.json`.

| A minus B | Rank-avg | Top-10 |
|---|---|---|
| m23 − j09 | **+0.089 [+0.022, +0.151]** | **+0.108 [+0.016, +0.217]** |
| m23 − img-mean-allseq | **+0.130 [+0.037, +0.188]** | **+0.180 [+0.043, +0.282]** |
| query-mean − j09 | **+0.087 [+0.033, +0.138]** | **+0.133 [+0.049, +0.231]** |
| query-mean − img-mean-allseq | **+0.128 [+0.052, +0.202]** | **+0.205 [+0.071, +0.308]** |
| m40 − img-mean-allseq | +0.064 [−0.007, +0.172] | **+0.127 [+0.011, +0.278]** |
| B3-infraction − img-mean-allseq | **+0.073 [+0.026, +0.133]** | +0.086 [−0.001, +0.239] (edge) |
| B3-infraction − B3-behaviour | +0.028 [−0.034, +0.077] | +0.014 [−0.032, +0.067] |

The last row is the separation recorded on two seeds (rank-averaged +0.069 [+0.021, +0.105]). It is not separated on
three seeds.

**Readings against two seeds:**

1. **B1, point order: differs.** On three seeds three pairs swap between the metrics: m23 and query-mean, m40 and
   B3-infraction, j09 and B3-behaviour. On two seeds six pairs swapped. Rank-averaged order: m23, query-mean,
   B3-infraction, m40, B3-behaviour, j09, img-mean-allseq. Top-10 order: query-mean, m23, m40, B3-infraction, j09,
   B3-behaviour, img-mean-allseq. m23 and query-mean are 0.002 apart under the rank average, which is a near tie.
2. **B2, partial order: agrees (metric-sensitive), but in a different pair.** On three seeds only m40 above
   img-mean-allseq changes, and it is separated under top-10 only. B3-infraction above img-mean-allseq is an edge
   pair (top-10 lower end −0.001). On two seeds the changed pairs were B3-infraction above m23 and above B3-behaviour,
   both under the rank average only. Neither of those is separated on three seeds under either metric.
3. **B3, rows clearing B3-behaviour.** Rank-averaged: differs. Two seeds had B3-infraction; three seeds have none.
   Top-10: agrees, with no row on either pool.
4. **B4, floor crossings: agrees.** No row crosses ratio 1 between the metrics. All seven are above 1 under both;
   the lowest is img-mean-allseq at 1.22 on top-10.

## Part C: per-unit decomposition of m23

**m23 per unit on three seeds.** Score is the rank-averaged best match. Share is the unit's part of the row total.
Floor is the unit's random floor at the joint best size (18), and ratio is score divided by floor. "Best" gives the
rank of the best axis among m23's first 10 distinct axes, its size, and the failing routes of the unit that it holds.

| Unit | Score | Top-10 | Share | Floor | Ratio | Best | H21b (recorded) | Two seeds (recorded) |
|---|---:|---:|---:|---:|---:|---|---:|---:|
| PedestriansOnRoad | 0.663 | 0.818 | 0.57 | 0.083 | 8.01 | #3, 9 routes, 9 of 11 | 0.325 | 0.061 |
| CustomObstacles | 0.165 | 0.167 | 0.14 | 0.105 | 1.57 | #2, 155, 26 of 27 | 0.189 | 0.177 |
| RightConstruction | 0.134 | 0.294 | 0.11 | 0.066 | 2.04 | #9, 16, 5 of 6 | 0.248 | (0.159, not primary) |
| FullyBlocked | 0.120 | 0.176 | 0.10 | 0.081 | 1.49 | #6, 10, 3 of 10 | 0.116 | 0.129 |
| BadParking | 0.090 | 0.100 | 0.08 | 0.087 | 1.03 | #5, 32, 4 of 12 | 0.174 | 0.174 |
| Animals (not primary) | 0.070 | 0.080 | | 0.084 | 0.83 | #7, 137, 11 of 11 | 0.088 | 0.082 |
| Wall (named, never primary) | 0.351 | 0.529 | | 0.094 | 3.75 | #10, 11, 9 of 15 | 0.351 | 0.288 |

The PedestriansOnRoad axis holds f2d-86 three times and f2d-87, f2d-88 and f2d-89 twice each. Every one of its 9
routes is a failing PedestriansOnRoad route.

**Decomposition of the ratio change from H21b.** The terms are in ratio units and sum to the change (asserted). The
percentage is each term's share of the change; a negative share means the term worked against it.

| Term | m23, two seeds (recorded) | m23, three seeds | m40, three seeds | B3-behaviour, three seeds | B3-infraction, three seeds |
|---|---|---|---|---|---|
| H21b → pool | 2.107 → 1.271 | 2.107 → 2.778 | 1.864 → 1.995 | 1.475 → 1.771 | 2.376 → 2.107 |
| Change | −0.837 | **+0.671** | +0.131 | +0.296 | −0.269 |
| Floor | −0.118 (14%) | +0.178 (26%) | +0.128 (97%) | +0.113 (38%) | +0.135 (−50%) |
| PedestriansOnRoad | **−0.586 (70%)** | **+0.749 (112%)** | +0.158 (120%) | **+0.323 (109%)** | +0.076 (−28%) |
| RightConstruction | leaves, −0.128 (15%) | −0.251 (−37%) | −0.449 (−342%) | −0.177 (−60%) | −0.121 (45%) |
| BadParking | +0.001 (0%) | −0.187 (−28%) | +0.188 (143%) | −0.066 (−22%) | −0.060 (22%) |
| CustomObstacles | −0.027 (3%) | −0.053 (−8%) | −0.018 (−14%) | −0.026 (−9%) | −0.015 (6%) |
| FullyBlocked | +0.028 (−3%) | +0.008 (1%) | −0.067 (−51%) | +0.021 (7%) | −0.020 (7%) |
| Animals | −0.013 (2%) | leaves, +0.227 (34%) | leaves, **+0.193 (147%)** | leaves, +0.108 (37%) | leaves, **−0.264 (98%)** |
| Construction units join | +0.007 net (−1%) | none | none | none | none |
| Carrier label | one unit: PedestriansOnRoad | one unit: PedestriansOnRoad | one unit (Animals); unit set also carries it | one unit: PedestriansOnRoad | one unit (Animals); unit set also carries it |
| Against two seeds | | agrees | differs | differs | differs |

On three seeds, the only change in the unit set from H21b is that Animals leaves. It leaves because its slice routes fail 11 of
30 and its twin routes 8 of 30. That is a rate ratio of 1.375, and the admission rule needs at least 1.5
(`score_views.admits`; counts in `read3.json`). Animals was below m23's average on H21b, so its leaving raises m23's score.

- **m23: agrees on the carrier, and the sign is flipped.** PedestriansOnRoad carried 70% of the two-seed drop. It
  carries 112% of the three-seed rise. Its unit score goes 0.325 → 0.663, made of +0.273 level (a better top-10
  match) and +0.064 timing (that match comes earlier, at rank 3 instead of 9). The other common units pull the other
  way: RightConstruction −37% and BadParking −28%.
- **For m40, the controls' labels are unstable.** m40's change is only +0.131, which is above the protocol's 0.10
  cut, so it gets a label. But its terms run from −342% to +147%, so the label "Animals" is not a stable description.
  B3-infraction's Animals term is 98% of its change, and it is Animals leaving that lowers that row.
- **B3-behaviour now moves with PedestriansOnRoad too** (109%). On two seeds its drop sat in RightConstruction
  leaving the unit set.

**From two seeds to three (C3, descriptive).**

| Term | m23 | m40 | B3-behaviour | B3-infraction |
|---|---|---|---|---|
| Two → three seeds | 1.271 → 2.778, +1.507 | 1.375 → 1.995, +0.620 | 1.186 → 1.771, +0.585 | 1.886 → 2.107, +0.221 |
| Floor | +0.398 (26%) | +0.286 (46%) | +0.254 (43%) | +0.302 (137%) |
| PedestriansOnRoad | **+1.527 (101%)** | −0.070 (−11%) | **+0.312 (53%)** | +0.030 (14%) |
| Unit-set change, net | −10% | 24% | 23% | 14% |
| Carrier label | one unit: PedestriansOnRoad | spread | one unit: PedestriansOnRoad | spread |

m23's PedestriansOnRoad score goes from 0.061 to 0.663 (+0.757 level, −0.155 timing). On two seeds its best match was
its first axis of 98 routes; on three seeds it is a 9-route axis.

**C-axis, m23's best axis for PedestriansOnRoad:**

| Pool | Rank | Routes | Failing unit routes held | Most from one pair | Labels |
|---|---:|---:|---|---|---|
| H21b | 9 | 4 | 4 of 9 | f2d-86, 3 of 4 | small, one-pair |
| Two seeds | 1 | 98 | 6 of 6 | f2d-86, 2 of 6 | large, not one-pair |
| Three seeds | 3 | 9 | 9 of 11 | f2d-86, 3 of 9 | small, not one-pair |

Against H21b, the size label agrees and the one-pair label differs. Against two seeds, the size label differs and the
one-pair label agrees. So the three-seed match is a small axis made only of PedestriansOnRoad failures, spread over
the four neighbouring pairs f2d-86 to f2d-89 rather than resting on f2d-86's seed copies.

## Deviations from the protocol

- **One code fix before the reported run.** The first test run showed that the edge test missed ends exactly 0.02
  from the bar, because of float rounding (|1.02 − 1| is just above 0.02 in floating point). The protocol says the
  band is inclusive, so `label` now compares with a 1e-12 allowance. A first full run had started before the fix.
  It was stopped and rerun from the start, and only the rerun's output is kept.
- Nothing else deviates. The refit-per-draw column was left out in the protocol itself, not afterwards.

## Limits

- **Post hoc.** Seed 29's outcomes, both H27 reads and seed-pairs' fixed-axes intervals were known first.
- **The axes are fixed in every interval,** so fit noise is left out. On two seeds, refitting inside each draw (D1)
  moved m23's median from 1.08 to 1.48. The refit was not run here: about 10 CPU-hours on a shared laptop.
- **The Part A comparators are built differently** (see Part A). The three-seed pool and H21b are paired by pair. They
  share pairs but not seeds, GPUs (seeds 28 and 29 drove on A5000s, seed 27 on A40s) or unit sets (5 against 6).
- **H21b is in-sample for m23.** Its intervals and the decomposition's reference are on the pool m23 was selected on.
- **The decomposition order and the unit-set terms follow fixed choices.** The order is floor first, then the unit
  terms. The unit-set terms follow from the admission rule. For rows that change only a little (m40), single terms
  are larger than the change, so the shares do not describe them well.
- **These are descriptive intervals.** No multiplicity correction is applied, and no claim rides on them.

## Commands

```bash
export OMP_NUM_THREADS=3 MKL_NUM_THREADS=3 OPENBLAS_NUM_THREADS=3 VECLIB_MAXIMUM_THREADS=3 PYTHONPATH=src
/opt/miniconda3/bin/python results/h21/h27-three-seed-robust/run.py > results/h21/h27-three-seed-robust/run.log 2>&1   # 6 min
/opt/miniconda3/bin/python -m pytest -q tests/test_h27_three_seed_robust.py tests/test_floor_ratio_ci.py tests/test_h27_unit_decomp.py tests/test_chance_floor.py
/opt/miniconda3/bin/python scripts/check_sealed_imports.py
```
