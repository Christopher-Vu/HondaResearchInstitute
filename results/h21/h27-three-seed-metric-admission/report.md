# D32: metric, unit-weighting and unit-admission sensitivity on the three-seed H27 pool (report)

**Post hoc, descriptive.** Protocol: `protocol.md` (8cc7ebe2), committed before `run.py` existed and before any new
number was computed. Code: `run.py`. Outputs: `results.json` (every number), `run.log`. Every number below is
**measured** by that run unless it is marked "recorded". Stored axes only: nothing was refit, tuned or chosen,
`VARIANTS.md` is unchanged, and H27 stays `no_conclusion`. Dev data only; nothing read `gaps/sealed/` or any UniAD
file.

The pool is H27-3: fresh SimLingo seeds 27 to 29, 589 scored routes, 188 failing, 100 pairs. The grid is
`metric-admission-sensitivity`'s 144 cells (6 unit admissions x 3 unit weightings x 8 metrics), imported unchanged.
The base cell is A0 / W0 / J-RA10. H21b (seeds 24 to 26, the pool m23 was selected on) is the comparison pool, and
both pools share the same 100 pairs, so every cross-pool interval is paired. New here: the random floor is recomputed
inside every one of the 2,000 pair-bootstrap draws for every cell, so ratio intervals exist in all 144 cells.

## Answer

| Reading | Locked label | In one line |
|---|---|---|
| 1. m23 above B3-behaviour at the point | **fails in a slice** | m23 leads in all 72 cells that keep PedestriansOnRoad; it trails in 54 of the 72 single-unit CustomObstacles cells |
| 2. rows that clear B3-behaviour | **base not kept** | no row clears at the base; some row clears in 118 of 144 cells, B3-infraction in 113 |
| 3a. m23 floor ratio across admission | **below held level in some cells** | A2 to A4 (CustomObstacles alone): 1.57, "between" |
| 3b. m23 floor ratio across weighting | **stays at held level** | 2.47 (W1) and 2.60 (W2), against 2.78 at the base |
| 3a. PedestriansOnRoad dominance across admission | **weakened** | share 0.64 at A1 (dominant), 0.36 at A5 (largest, not dominant); absent at A2 to A4 |
| 3b. PedestriansOnRoad dominance across weighting | **weakened** | share 0.49 at W1 (largest), 0.53 at W2 (dominant) |
| 4. m23 ratio gap, three-seed H27 minus H21b | **not robust** | sign changes at A2 to A4 (−0.24, −0.15, −0.15); A1 is an edge case; no slice cell separates from 0 |

In plain words: on the three-seed pool, m23's point lead over B3-behaviour, its floor ratio above 1.7 and its
positive gap over H21b all hold in every cell that scores PedestriansOnRoad. They all go when the unit set is cut to
CustomObstacles alone, which is what admissions A2 to A4 do on this pool. So the base readings depend on which units
are admitted. They depend much less on the metric or on how units are weighted. m23's gap over H21b, whose base
interval includes 0, still includes 0 in every one-factor cell, with one edge case at A1. The base finding that no
row clears B3-behaviour does not carry: some row clears in six slices, all of them admission or weighting slices.

Two cautions:

- **A2, A3 and A4 are one cell, counted three times.** On H27-3 all three admit only CustomObstacles, the one type with
  at least 6 failing pairs (it has 10). So 54 of the grid's "not above" cells are 18 distinct cells (3 weightings x 6
  metrics), each counted three times, and the weighting does not change a one-unit score.
- **The slice failure in reading 1 is a near tie.** At A2 / W0 / J-RA10 the lead is −0.0014, inside the 0.002 edge band,
  so the label "fails in a slice" rests on a tie at the point. Under top-k metrics the A2 lead is clearly negative
  (J-T10 −0.030, D-T10 −0.043), but those cells are not one-factor slices.

## Gates: all passed (measured)

`run.py` asserts each of these to 1e-9 before it writes anything:

- **G1.** All 144 H21b cells (units, floor with best size and every size's mean, every score, ratio, interval against
  B3-behaviour, all 15 pairs and the point order) equal `metric-admission-sensitivity/sensitivity.json`.
- **G2.** H27-3's A0 units equal `read3.json`'s five primary units. At A0 / W0, the six rows' J-RA10 and J-T10 scores
  equal `read3.json`, m23's interval against B3-behaviour equals `read3.json`, and the floors, every row minus
  B3-behaviour and all 15 pairs under J-RA10 and J-T10 equal D27 `B.three_seed`.
- **G3.** At the base, the in-draw floor summary and the ratio summaries of m23, m40, B3-infraction and B3-behaviour
  equal D27 `A.three_seed` on H27-3 and D27 `A.h21b` on H21b. The paired gaps of all four equal D27
  `A.rows[row].three_minus_h21b`. So the in-draw floor reproduces `floor-ratio-ci`'s `weighted_floor` at the base.
- **G4.** The H27-3 A0 / W0 per-draw arrays of all six rows under J-RA10 and J-T10 equal `score_views.pooled_row`.

## Deviation D1: draws with no failing route in the cell

The protocol did not foresee one case. In draw 1,783, none of CustomObstacles' 10 failing pairs is drawn, on either
pool (the pools share their draws). In a cell whose only unit is CustomObstacles, that draw's score and floor are
both 0 (W0), or the unit has no weight (W1, W2), so the ratio is 0/0. `run.py` leaves such draws out of that cell's
ratio summary and gap summary and counts them (`undefined_draws`). It affects only the 72 single-unit CustomObstacles
cells on H27-3 (A2 to A4) and the 48 on H21b (A3, A4), one draw in each. Score intervals against B3-behaviour are
unchanged, because they come from the earlier grid's code. No gate cell is affected (G3 asserts no undefined draw at
the base). Without this, those intervals would be NaN, and the edge-band label would have read NaN as "includes".

## Unit admission on H27-3

| Code | Rule | Units on H27-3 | On two-seed H27 (recorded) |
|---|---|---|---|
| A0 | prereg rule, minus Wall | BadParking, CustomObstacles, FullyBlocked, PedestriansOnRoad, RightConstruction | 7 units |
| A1 | at least 4 failing pairs + ratio test, minus Wall | A0 minus RightConstruction | 7 units |
| A2, A3 | at least 6 or 8 failing pairs | CustomObstacles | CustomObstacles |
| A4 | at least 10 failing pairs | CustomObstacles (10 pairs) | none (undefined) |
| A5 | the fixed nine types, Wall included | 9 units | 9 units |

All 144 cells are defined on H27-3 and on H21b, so 144 cells enter every count below. On two-seed H27, 120 were
defined (A4 had no unit).

## Reading 1: m23 above B3-behaviour at the point

Lead = m23's score minus B3-behaviour's at the full pool. Two-seed leads are recorded from `sensitivity.json`.

| Cell | Lead, three seeds | Lead, two seeds (recorded) |
|---|---:|---:|
| **base** A0 / W0 / J-RA10 | +0.085 | +0.008 |
| A1 / W0 / J-RA10 | +0.107 | +0.008 |
| A2, A3, A4 / W0 / J-RA10 | **−0.001** (near tie) | +0.014 (A4 undefined) |
| A5 / W0 / J-RA10 | +0.073 | +0.029 |
| A0 / W1 / J-RA10 | +0.069 | +0.010 |
| A0 / W2 / J-RA10 | +0.077 | +0.007 |
| A0 / W0 / J-RA5, J-T5, J-T10 | +0.069, +0.137, +0.109 | +0.010, +0.018, −0.036 |
| A0 / W0 / D-RA10, D-RA5, D-T5, D-T10 | +0.072, +0.058, +0.134, +0.096 | +0.011, +0.015, +0.028, −0.054 |

- Label: **fails in a slice**, in the three CustomObstacles-only slices. The lead is −0.0014 there, a near tie.
- Grid: lead ≤ 0 in 54 of 144 cells. All 54 are A2 to A4 under J-RA10, J-T5, J-T10, D-RA10, D-T5 or D-T10. Under
  RA5 the A2 to A4 lead is positive (+0.011 J, +0.016 D). In the 72 cells of A0, A1 and A5 the smallest lead is
  +0.044.
- Near ties (|lead| ≤ 0.002): 18 cells, all A2 to A4 under J-RA10 or D-RA10.
- On two seeds the lead was ≤ 0 in 24 of 120 defined cells (recorded): every J-T10 and D-T10 cell.

## Reading 2: rows that clear B3-behaviour

A row clears when its pair-bootstrap interval against B3-behaviour has a lower end above 0.

| Row | Three seeds: cells (share), label | H21b (measured, gated) | Two seeds (recorded, of 120) |
|---|---|---|---|
| any row | 118 / 144 (81.9%) | 135 / 144 (93.8%) | 90 (75.0%) |
| B3-infraction | 113 (78.5%), majority | 135 (93.8%) | 90 (75.0%) |
| m23 | 19 (13.2%), minority | 11 (7.6%) | 0 |
| query-mean | 11 (7.6%), minority | 10 (6.9%) | 0 |
| m40 | 0, never | 0 | 0 |
| img-mean-allseq | 0, never | 1 (0.7%) | 3 (2.5%) |

Added 2026-12-20 (review r38, r37 open item): some cells repeat one scoring, since admissions A2 to A4 can admit the
same units and a one-unit set scores the same under every weighting. Counted once per distinct scoring
(`results/h21/grid-shares-merged/count.py`, `counts.json`), B3-infraction clears in 49 of 80 distinct cells here
(61.3%), 95 of 104 on H21b (91.3%) and 42 of 56 on two seeds (75.0%). The per-cell shares above are unchanged.

- Slice label: **base not kept**. No row clears at the base (as D27 found). Rows clear in six slices: B3-infraction at
  A2 to A4 (+0.184 [+0.064, +0.322]); B3-infraction and m23 at A5; B3-infraction and query-mean at W1; query-mean at
  W2. No row clears in the seven metric slices.
- Where each row clears: m23 clears only under A5 (19 of A5's 24 cells), which adds Wall and the other decoy types.
  query-mean clears only under W1 or W2, at A0 or A1. B3-infraction fails to clear in all 8 A0 / W0 cells and all 8
  A1 / W0 cells, and in 15 weighted A0 or A1 cells.
- Edge cases (an interval end within 0.002 of 0): 17 cells. Two of them are slices: m23 at A5 / W0 / J-RA10 (lower
  end +0.0017) and B3-infraction at A0 / W1 / J-RA10 (lower end +0.0002). So two of the six slice clearings are
  edge clearings. The label is the same without them, because the other four clearings are clear of the band.

## Reading 3: m23's ratio and PedestriansOnRoad's dominance

Ratio = m23's score over the cell's own random floor. The interval is the 2.5th to 97.5th percentile of the per-draw
ratio, with the floor recomputed in every draw. Share = PedestriansOnRoad's part of m23's weighted score at the full
pool. "Lead part" = PedestriansOnRoad's contribution to m23's lead over B3-behaviour. "Ratio without" = m23's point
ratio with PedestriansOnRoad left out of the cell's units (its own floor).

| Cell | m23 ratio, point, median [interval] | Level | Share | Label | Lead part / lead | Ratio without |
|---|---|---|---:|---|---|---:|
| **base** | 2.78, 2.39 [1.51, 3.13] | held | 0.57 | dominant | 0.090 / 0.085 | 1.50 |
| A1 | 2.92, 2.50 [1.49, 3.39] | held | 0.64 | dominant | 0.113 / 0.107 | 1.37 |
| A2, A3, A4 | 1.57, 1.30 [0.76, 1.89] (1 draw undefined) | between | | absent | | |
| A5 | 2.40, 2.05 [1.54, 2.46] | held | 0.36 | largest | 0.050 / 0.073 | 1.71 |
| W1 | 2.47, 2.09 [1.38, 2.87] | held | 0.49 | largest | 0.075 / 0.069 | 1.48 |
| W2 | 2.60, 2.16 [1.41, 3.00] | held | 0.53 | dominant | 0.084 / 0.077 | 1.48 |
| J-RA5 | 2.55, 2.30 [1.47, 2.97] | held | 0.58 | dominant | 0.088 / 0.069 | 1.33 |
| J-T5 | 2.99, 2.57 [1.53, 3.37] | held | 0.62 | dominant | 0.151 / 0.137 | 1.40 |
| J-T10 | 2.91, 2.41 [1.47, 3.25] | held | 0.53 | dominant | 0.092 / 0.109 | 1.72 |
| D-RA10 | 2.11, 1.83 [1.37, 2.24] | held | 0.45 | largest | 0.082 / 0.072 | 1.43 |
| D-RA5 | 1.95, 1.78 [1.37, 2.14] | held | 0.47 | largest | 0.090 / 0.058 | 1.30 |
| D-T5 | 2.22, 1.93 [1.39, 2.37] | held | 0.51 | dominant | 0.155 / 0.134 | 1.36 |
| D-T10 | 2.22, 1.85 [1.27, 2.35] | held | 0.42 | largest | 0.075 / 0.096 | 1.59 |

- **Ratio, factor (a): below held level in some cells.** Only A2 to A4, at 1.57 ("between"). Its interval includes 1.
  A1 and A5 stay held.
- **Ratio, factor (b): stays at held level.** W1 2.47 and W2 2.60.
- **PedestriansOnRoad, factor (a): weakened.** Dominant at A1 (0.64); largest but not dominant at A5 (0.36), where
  nine units share the score. Absent at A2 to A4, which counts neither way.
- **PedestriansOnRoad, factor (b): weakened.** W1 gives 0.49, just under the 0.5 bar; W2 gives 0.53.
- Every interval of a cell that keeps PedestriansOnRoad has a lower end of 1.27 or more. Across the grid, m23's point
  ratio runs from 1.27 to 3.14: 90 cells held, 54 between, none fell. The "between" cells are A2 to A4 (all metrics
  except the two RA5 cells per weighting, which stay held). Against 1 with the 0.02 edge band: 72 cells above, 63
  include 1, and 9 are edge.
- PedestriansOnRoad's label across the 72 cells that admit it: dominant 26, largest 42, minor 4. The 4 minor cells are
  all W1: A0 / D-RA5, A1 / D-RA5, A5 / D-RA5 and A5 / D-T10 (shares 0.23 to 0.37).
- In 9 of the 12 cells of this table that admit PedestriansOnRoad (base included), its lead part is larger than m23's
  whole lead; the exceptions are A5, J-T10 and D-T10. Without the unit, m23's point ratio is 1.30 to 1.72 in those
  cells and 1.18 to 1.93 across the grid.

## Reading 4: the ratio gap, three-seed H27 minus H21b

Gap = m23's ratio on H27-3 minus its ratio on H21b, point and paired per-draw interval. The label is D27's rule
against 0 with a 0.02 edge band. Other rows are shown descriptively.

| Cell | m23 gap, point, median [interval] | Label | m40 | B3-infraction | B3-behaviour |
|---|---|---|---|---|---|
| **base** | +0.67, +0.54 [−0.21, +1.38] | includes | +0.13 | −0.27 | +0.30 |
| A1 | +0.99, +0.77 [−0.02, +1.76] | **edge** | +0.56 | −0.22 | +0.46 |
| A2 | **−0.24**, −0.18 [−1.79, +0.46] | includes | −0.30 | +0.85 | −0.19 |
| A3, A4 | **−0.15**, −0.13 [−0.44, +0.12] | includes | −0.01 | +0.09 | −0.04 |
| A5 | +0.35, +0.28 [−0.25, +0.88] | includes | −0.06 | −0.20 | +0.13 |
| W1 | +0.55, +0.39 [−0.34, +1.11] | includes | +0.20 | −0.11 | +0.23 |
| W2 | +0.65, +0.47 [−0.29, +1.26] | includes | +0.22 | −0.12 | +0.25 |
| J-RA5 | +0.46, +0.38 [−0.32, +1.23] | includes | +0.07 | −0.26 | −0.10 |
| J-T5 | +0.77, +0.65 [−0.24, +1.65] | includes | +0.15 | −0.36 | −0.02 |
| J-T10 | +0.82, +0.63 [−0.11, +1.56] | includes | +0.45 | −0.24 | +0.44 |
| D-RA10 | +0.23, +0.23 [−0.19, +0.75] | includes | +0.10 | −0.20 | +0.24 |
| D-RA5 | +0.07, +0.11 [−0.27, +0.64] | includes | +0.05 | −0.20 | −0.06 |
| D-T5 | +0.25, +0.29 [−0.21, +0.85] | includes | +0.11 | −0.26 | +0.00 |
| D-T10 | +0.39, +0.33 [−0.10, +0.90] | includes | +0.35 | −0.17 | +0.34 |

- Label: **not robust**. Sign changes: A2, A3, A4. No slice separates (above or below). One edge cell: A1, whose
  lower end is −0.017.
- At A2 the two pools score different unit sets (H21b admits BadParking and CustomObstacles; H27-3 admits
  CustomObstacles only). At A3 and A4 both pools score CustomObstacles alone.
- Grid, descriptive: m23's gap is above 0 in 96 of 144 cells: all 72 of A0, A1 and A5, 12 of 24 at A3 and at A4,
  none at A2. By label: 142 include 0, 1 is above (A1 / W0 / J-T5, +1.23 [+0.06, +2.03]) and 1 is edge (A1 / W0 /
  J-RA10). For the other rows: m40 includes 0 in all 144 cells; B3-infraction is above in 2 and edge in 1;
  B3-behaviour is above in 1 and edge in 2. All other cells include 0.

## The earlier grid's rule on H27-3 alone (descriptive, enters no reading)

`metric-admission-sensitivity`'s `compare`, `factor_verdict` and `overall_verdict`, applied to H27-3 against its own
base: (a) **sensitive**, (b) **sensitive**, (c) **mixed**, overall **metric/admission sensitive**. On two-seed H27 with
H21b the recorded verdicts were sensitive, sensitive, sensitive. No slice has a reversal. Under the metric factor,
J-T10 and D-T10 change the set of separated pairs, and the five other metric slices change nothing. At the base no
row is separated from B3-behaviour (C1 is empty). Three pairs are separated: B3-infraction, m23 and query-mean are
each above img-mean-allseq.

## What this cannot show

- Post hoc: seed 29's outcomes, both H27 reads, D27 and the earlier grid were all known before the protocol.
- Axes are fixed in every interval, so fit noise is left out. D27's medians sat 0.22 to 0.39 below their points, and
  here m23's median ratio sits below its point in all 144 cells.
- Admission is fixed at the full pool, as in every recorded interval.
- A2 to A4 are one cell on H27-3, so counts over the grid weight CustomObstacles alone three times.
- The H27 bars (1.7, 1.2) were set for the base cell. On other cells they are only a descriptive yardstick.
- There are many cells and no multiplicity correction. Two of the six slice clearings in reading 2, and the A1 edge
  in reading 4, sit within the edge band.
- Seeds 28 and 29 drove on A5000s and seed 27 on A40s. H21b is the pool m23 was selected on.

## Consistency note, 2026-12-20 (consistency round 5)

The A5 PedestriansOnRoad share read 0.37 in the Answer, the reading-3 table and its bullet; the stored value is
0.3646 (`results.json`, `readings.3.slices.A5/W0/J-RA10.pedestrians.share`), so it is 0.36. The W1 range "0.23 to
0.37" is a different set of cells (stored 0.2331 to 0.3731) and stays. No label changes.
