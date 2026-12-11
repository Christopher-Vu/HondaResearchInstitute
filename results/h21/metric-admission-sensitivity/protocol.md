# Metric, unit-weighting and unit-admission sensitivity on H21b and H27 (protocol)

**Post hoc, exploratory, rescores only.** Written 2026-12-11 by laptop worker 20261211-082830-7721 and committed
before `run.py` exists or any score below is computed. Standing backlog item 4. It changes no locked reading: H27
stays `no_conclusion` (`results/h27/report.md`), `VARIANTS.md` is unchanged, nothing is refit, and nothing here
selects a method. Dev data only; nothing reads `gaps/sealed/` or any UniAD file.

## Question

How much do the headline rankings on H21b and H27, and the H21b-to-H27 drop of m23, depend on three choices the
prereg fixed (`docs/prereg-views.md`, "Units, metric and intervals")?

- (a) **unit admission**: which Fail2Drive types count as units;
- (b) **unit aggregation**: how the per-unit scores are averaged into one row score;
- (c) **metric and horizon**: how a row's axes are matched against a unit.

## What was already seen before this protocol (disclosure)

- The point scores, ratios and intervals in `results/h27/report.md`, `results/h21/top10-secondary/report.md` and
  `research/findings.md` (for example H21b m23 0.190, ratio 2.11; H27 m23 0.125, ratio 1.27; B3-infraction 2.38 and
  1.89). They are the prereg cell of the grid below and serve as its reproduction gate.
- The recorded primary unit lists: H21b 6 (Animals, BadParking, CustomObstacles, FullyBlocked, PedestriansOnRoad,
  RightConstruction), H27 7 (Animals, BadParking, ConstructionPedestrian, ConstructionPermutations, CustomObstacles,
  FullyBlocked, PedestriansOnRoad); `results/h21/rank-transfer-why/why.json["units"]["singles"]`, the nine types
  named or admitted on either pool.
- Manifest metadata only (no outcome): both pools hold the same 100 pairs once the `-sNN` suffix is stripped; every
  generalisation (slice) route has exactly one practice gap; 17 Fail2Drive types, each with 10 pairs (Animals,
  BadParking, CustomObstacles) or 5 pairs (the other 14) on both pools. So a failing-pair threshold of 6 or more can
  admit at most Animals, BadParking and CustomObstacles.
- Not seen: any failing-pair count per type, any score under a non-prereg cell, any floor under a new metric.

## Pools and inputs

| Pool | Manifest and outcomes | Axes (read-only, no refit) |
|---|---|---|
| H21b, SimLingo seeds 24-26 (593 scored routes) | `results/h21/h21b/manifest.json`, `results/h21/h21b/routes.jsonl` | `results/h21/h21b/axes/{m23,m40,b3_behaviour,b3_infraction}.json`; `results/h21/top10-secondary/{query-mean,img-mean-allseq}.json` (the refit that passed that folder's gate) |
| H27, SimLingo seeds 27-28 (393 scored routes) | `results/h27/manifest.json`, `results/h27/routes.jsonl` | `results/h27/axes/{m23,m40,b3_behaviour,b3_infraction,query-mean,img-mean-allseq}.json` |

A route is scored when its `routes.jsonl` record carries `success`; it fails when `success` is false
(`score_views.load_model`, unchanged).

## Rows

Exactly six, on both pools: **m23, m40, B3_behaviour, B3_infraction, query-mean, img-mean-allseq**.

- **caption** has no local axes on either pool (it was fit only on the three test pools), so it is absent.
- **img-mean** (the tagged `llm10` row) has no local axes on either pool. **img-mean-allseq** (the whole-sequence
  layer-10 mean, labelled post hoc in the prereg) stands in for it, as in `results/h27/` and
  `results/h21/top10-secondary/`. It is always named img-mean-allseq, never img-mean.
- Rival for "above the fleet": B3_behaviour.

## The grid

Every cell is one choice from each of (a), (b) and (c): 6 x 3 x 8 = **144 cells per pool**. The prereg cell is
**A0 / W0 / J-RA10**.

### (a) Unit admission, on each pool's own scored routes, fixed at the full pool (draw 0) and held across draws

Counts per type: failing slice routes `fs`, slice routes `ns`, failing base twins `ft`, twins `nt`, and failing
slice pairs `fp` (distinct seed-stripped pairs with at least one failing slice route of that type).
The ratio test is the prereg's, in integers: `2 * fs * nt >= 3 * ft * ns`, with `nt > 0`.

| Code | Admitted types |
|---|---|
| **A0 (prereg)** | `fs >= 5` and the ratio test, minus Wall (`score_views.unit_sets(units_rule(...))["primary"]`) |
| A1 | `fp >= 4` and the ratio test, minus Wall |
| A2 | `fp >= 6` and the ratio test, minus Wall |
| A3 | `fp >= 8` and the ratio test, minus Wall |
| A4 | `fp >= 10` and the ratio test, minus Wall |
| A5 | the fixed nine types, no count or ratio test, Wall included: Animals, BadParking, ConstructionPedestrian, ConstructionPermutations, CustomObstacles, FullyBlocked, PedestriansOnRoad, RightConstruction, Wall |

A1-A4 change only the count criterion, from failing routes to failing pairs, so seed copies of one pair no longer
count as separate evidence. A5 is the task's "all 9 Fail2Drive types including decoys", read as the nine types named
or admitted on either pool (`rank-transfer-why` "singles"): on each pool it adds the types the rule did not admit
there, and Wall, the ceiling control. This reading is recorded here as an interpretation, not a fact about the task.
A cell whose admitted set on a pool is empty is **undefined** on that pool; it is listed and left out of every count
below.

### (b) Unit aggregation

A row's score is a weighted mean over the admitted units of the per-unit score, `sum_u w_u s_u / sum_u w_u`
(0 if every weight is 0).

| Code | Weight of unit u in draw d |
|---|---|
| **W0 (prereg)** | 1 (macro: equal weight per unit) |
| W1 | failing slice routes of u, each counted with its draw weight (micro by failing routes) |
| W2 | failing slice pairs of u, each pair counted with the times it was drawn (by failing pairs) |

W1 and W2 are recomputed inside every draw: they are part of the estimator, so the bootstrap re-applies them. Unit
admission is not (as in every recorded interval on these pools).

### (c) Metric and horizon

Per unit, the similarity between the unit's failing slice routes U and an axis A, each route counted with its draw
weight: **J** Jaccard `|A n U| / |A u U|`, or **D** Dice (F1) `2 |A n U| / (|A| + |U|)`; 0 when the denominator is 0.
Axes are the row's first 10 distinct axes (amendment A2), cut to the first K for horizon K. Let `b_k` be the best
similarity among the first k of them; a row with fewer than k axes keeps its last `b`, and a row with none scores 0.

| Horizon | Per-unit score |
|---|---|
| **RA10 (prereg)** | mean of `b_1 .. b_10` |
| RA5 | mean of `b_1 .. b_5` |
| T5 | `b_5` |
| T10 | `b_10` (the prereg secondary) |

Eight metric cells: {J, D} x {RA10, RA5, T5, T10}. J-RA10 is the prereg primary, J-T10 its secondary.

## Intervals

- 2,000 draws resampling Fail2Drive pairs: the manifest `pair` with any `-sNN` suffix stripped (prereg A1); a drawn
  pair brings all its routes, each weighted by the times drawn. Draws are
  `numpy.random.default_rng(0).integers(0, 100, size=(2000, 100))` over the sorted pair list, exactly as
  `score_views.build_pool(..., 2000, seed=0)`; draw 0 is the full pool.
- Both pools hold the same sorted 100 pairs, so draw d resamples the same pairs on both. Cross-pool contrasts use
  that pairing (a pair is one scenario driven on different seeds).
- Per pool and cell: each row minus B3_behaviour, and every one of the 15 row pairs A minus B, as the 95% percentile
  interval over draws 1 to 2,000. A ranks above B when the interval lies above 0 (prereg decision rule).
  No multiplicity correction; there are many cells, so some separations will appear or vanish by chance, which is
  why the decision rule below works on one factor at a time.

## Floor and ratio

- Null 2 of `results/h21/chance-floor/chance.py`, with its random stream unchanged: for each size s in
  `chance.floor_sizes(n)` (n = the pool's failing routes), `default_rng(0)` restarted, then 2,000 draws of
  `rng.permutation(n)` laid out as 10 disjoint random axes of s failing routes. Each cell scores those axes with its
  own metric, horizon, units and full-pool unit weights. The floor is the max over s of the mean (generous: the size
  is chosen after seeing the scores), chosen per cell.
- **Ratio** = row score / floor of the same cell, as a point. No interval on the ratio here (the floor is not
  recomputed inside draws; `results/h21/floor-ratio-ci/` does that for the prereg cell only).

## The H21b-to-H27 m23 drop

Per cell, defined when the cell is defined on both pools:

- **Ratio drop** (point): m23's ratio on H21b minus on H27. Prereg cell recorded: 2.11 - 1.27.
- **Score drop**: m23's score on H21b minus on H27, with a 95% percentile interval over the paired draws.
- **Drop beyond B3-infraction** (floor-free): (m23 - B3_infraction) on H21b minus (m23 - B3_infraction) on H27, with
  a 95% interval over the paired draws. Positive means m23 fell more than the unsearched infraction log.
- Every other row's ratio drop is reported as a point, descriptively.

## Reproduction gate (`run.py` asserts all of this to 1e-9 before it writes any output)

Prereg cell A0 / W0 / J-RA10, and A0 / W0 / J-T10:

- **H21b.** Units equal `rescore-final/h21b-check/score-seed0.json` primary units. m23, m40, B3_behaviour,
  B3_infraction `rank_averaged` and `top10` equal that file. query-mean and img-mean-allseq scores, every row minus
  B3_behaviour (delta and interval) and every pair among the six rows (delta and interval), under both metrics, equal
  `results/h21/top10-secondary/top10.json`. The J-RA10 floor equals `chance-floor/chance.json`
  (`h21b.unit_sets.rescore_primary.null2.best_size_mean`); both floors (best size and mean) equal `top10.json`.
- **H27.** Units equal `results/h27/read.json` `primary_units`. All six rows' `rank_averaged` and `top10` equal
  `read.json`, and so does m23 minus B3_behaviour (delta and interval). Every row minus B3_behaviour and every pair
  among the six rows, under both metrics, equal `top10.json`. The J-RA10 floor equals `read.json` `floor`; both floors
  equal `top10.json`.
- **Cross-check against the shared scorer.** At A0 / W0, the J-RA10 and J-T10 per-draw arrays of every row equal
  `score_views.pooled_row` to 1e-9 on both pools.

If any assertion fails, nothing is written and the report says the gate failed.

`check.py`, written without importing `run.py` (nor `score_views` or `chance`), recomputes from the raw files: unit
admission for every A code, every cell's point scores of all six rows on both pools (with Python sets), every cell's
floor (with the same random stream), and, for the prereg cell and the 14 one-factor cells, every row minus
B3_behaviour interval and both drop intervals. It must agree with `run.py`'s output to 1e-9.

## Locked decision rule

**Headline conclusions at the prereg cell**, per pool p:

- `C1(p)`: the set of rows whose interval against B3_behaviour lies above 0;
- `C2(p)`: the set of separated ordered pairs (A above B) among the six rows;
- `C3`: the signs of m23's ratio drop and of its drop beyond B3-infraction (points).

**One-factor slices.** For factor (a) the 5 cells A1-A5 / W0 / J-RA10; for (b) the 2 cells A0 / W1-W2 / J-RA10; for
(c) the 7 cells A0 / W0 / {J-RA5, J-T5, J-T10, D-RA10, D-RA5, D-T5, D-T10}. Only defined cells count (defined on both
pools for anything involving `C3`).

In a slice cell:

- a **change** is any of: `C1(p)` differs from the prereg's on either pool; `C2(p)` differs on either pool; a sign in
  `C3` differs;
- a **reversal** is any of: a pair separated as A above B in the cell while B above A is separated at the prereg cell
  (same pool); a row separated above B3_behaviour at the prereg cell and separated below it in the cell.

**Per-factor verdict:**

- **robust**: no defined slice cell of that factor has a change;
- **sensitive**: at least one defined slice cell has a reversal, or at least half of the factor's defined slice cells
  have a change;
- **mixed**: otherwise.

**Overall verdict:** "robust" if all three factors are robust; "metric/admission sensitive" if any factor is
sensitive; otherwise "no clear verdict". A factor with no defined slice cell is "untestable" and makes the overall
verdict "no clear verdict" unless another factor is sensitive. Only a "robust" or "metric/admission sensitive"
overall verdict earns a bullet in `research/findings.md`.

**m23 drop, separately:** "drop robust" if m23's ratio drop and its drop beyond B3-infraction keep the prereg cell's
signs in every defined slice cell of all three factors; otherwise "drop sensitive", naming the cells.

The full 144-cell grid is reported descriptively beside this: per pool, the share of defined cells keeping each
`C1`/`C2` element, and the share keeping each `C3` sign. It enters no verdict.

## Outputs

In this folder: `run.py`, `test_run.py` (tests for the admission, weighting, metric and decision arithmetic),
`check.py`, `sensitivity.json` (everything above), `check.json`, `report.md` (answer first, every number marked
measured, limits).
