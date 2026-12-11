# Do the j40-j77 pools lose to m23 because small route-L8 axes are displaced? (protocol)

**Post hoc, exploratory, descriptive.** Written 2026-12-10 by laptop worker 20261210-221513-4789 and committed
before `run.py` exists and before any number in this folder is computed. Standing backlog item 4 (robustness).
Rescores only: no axis is refit and no row is added, so VARIANTS.md's count (279) does not change. H21b only; H27,
`gaps/sealed/` and UniAD data are not read. Nothing here selects a method.

## The hypothesis, stated so it can fail

Reports for j71, j74 and j76 suggest (untested) why the j40-j77 pooled rows score below m23 on H21b: m23 pools
m15's source first and whole-route L8 (`route-L8`) second, so small axes sit inside ranks 1-10; a j row puts a new
source first, which pushes the small route-L8 axes past rank 10 or makes `pool_axes.py` drop them (Jaccard >= 0.8
with an axis already kept).

That sentence mixes two mechanisms, and this protocol separates them:

- **Displacement (the hypothesis).** The axes that give m23 its edge are route-L8 axes of at most 12 routes. Every
  j pool also contains route-L8, so these axes are available to it, but its own source pushes them out of the top 10.
  Prediction: putting route-L8 first, or letting the pool run past 10, recovers most of the j rows' deficit.
- **Source content (the alternative).** The axes that give m23 its edge come from m15's source, which no j pool
  contains. Pool order cannot recover them. Prediction: route-L8 first and the uncapped pool recover little, and
  m15's source alone beats the j sources alone on the deciding unit.

## What was already seen before this protocol (disclosure)

- The recorded scores in the j40-j77 reports (`results/h21/j*/report.md`), including m23 top-10 0.395 (per unit
  CustomObstacles 0.210, Wall 0.529, PedestriansOnRoad 0.444) and rank-averaged 0.288, and j74-j77's rows.
  `results/h21/rank-transfer-why/report.md`: PedestriansOnRoad carries most of the top-10 spread across rows, and
  j51, j53 and j68 sit +0.037 above m23 on top-10. The task brief: m23's PedestriansOnRoad 0.444 comes from a
  4-route axis.
- Label-free metadata read while checking which files exist: axis sizes, in rank order, of `m15-source`
  (167, 7, 159, 8, 139, 20, 4, 3, 120, 19), `route-L8` (166, 8, 154, 12, 116, 38, 5, 3, 101, 15) and `m23`
  (167, 7, 8, 8, 12, 116, 20, 38, 4, 5); the `sources` field and axis count of every pooled file below.
- No Jaccard between any axis and any unit was computed by this worker, and no ablation below has been scored by
  anyone.

## Rows

**Rows in scope** (38): m23 and the 37 j rows of families j40 to j76 that have both a stored source
(`axes/<row>-source.json`) and a stored pooled row (`axes/<row>.json`) on H21b, each with a recorded sprint report
(`report-<row>.json`) and rank-averaged report (`rankavg-<row>-vs-m23.json`) in its family folder:

| family folder | rows |
|---|---|
| `results/h21/j40/` | j40, j41 |
| `results/h21/j42/` | j42, j43, j44 |
| `results/h21/j45/` | j45, j46, j47 |
| `results/h21/j48/` | j48, j49, j50 |
| `results/h21/j51/` | j51, j52 |
| `results/h21/j53/` | j53, j54, j55 |
| `results/h21/j56/` | j56, j57, j58 |
| `results/h21/j59/` | j59, j60, j61 |
| `results/h21/j62/` | j62, j63, j64 |
| `results/h21/j65/` | j65, j66 |
| `results/h21/j67/` | j67, j68 |
| `results/h21/j69/` | j69, j70 |
| `results/h21/j71/` | j71, j73 |
| `results/h21/j74/` | j74, j75 |
| `results/h21/j76/` | j76, j77 |

- m23: `results/h21/h21b/axes/m23.json`, source `results/h21/h21b/axes/m15-source.json`, recorded top-10 in
  `results/h21/h21b/report-m23.json`, recorded rank-averaged in every `rankavg-*-vs-m23.json` above.
- route-L8 is `results/h21/h21b/axes/route-L8.json` for every row. Each family folder's copy is byte-identical to it
  (checked by hash); j74 stores no copy, and its setup copied this file.
- **Excluded:** j72 has no stored pooled row or score (its pool equalled j71's, `results/h21/j71/report.md`). No other
  row of j40-j77 exists.
- **Stored order.** 35 j rows pool source first, then route-L8 (as m23 does). **j40 and j41 pool route-L8 first**,
  then source. So the decision set **R** is the 35 source-first j rows (j42-j71, j73-j77); j40 and j41 are reported
  separately as a natural check (a route-L8-first pool built by an earlier worker).
- **Reference row:** route-L8 alone (its first 10 distinct axes).

## Pool, units and scores (reused, not refit)

- **Pool** H21b: `score_views.load_model` on `results/h21/h21b/manifest.json` and `routes.jsonl` (593 scored routes,
  174 failing), pairs resampled with the `-sNN` suffix stripped (prereg A1), `score_views.build_pool` with seed 0
  and 2,000 draws; draw 0 is the point estimate. The gate checks that every route's stripped pair equals its pair in
  `results/h21/j18/manifest-pair-fixed.json`, the manifest the sprint reports used.
- **Units:** the three named units F2D_CustomObstacles, F2D_Wall, F2D_PedestriansOnRoad, each the set of failing
  slice routes of that type (`Model.failing_slice`).
- **Reading a source:** `sprint_score.read_method` (first 10 distinct axes), exactly as `pool_axes.py` reads it.
- **Pooling:** `pool_axes.py`'s rule: round-robin over the sources in the given order (each source's first axis,
  then each one's second, ...); an axis whose Jaccard with any axis already kept is >= 0.8 is dropped; stop at the
  cap. `run.py` re-implements it with provenance and a cap argument; the gate ties it to the stored files and to
  `pool_axes.py` itself.
- **Scores** per row and axis list, per unit, from `score_views.weighted_jaccard` on the pool's draw weights:
  - **top-K best match**: the best Jaccard between the unit and any of the first K distinct axes;
  - **rank-averaged**: the mean over k = 1..K of the running best (missing ranks repeat the last value).
  K = 10 except the uncapped ablation (K = 20). A row's score is the mean over the three units.
- **Intervals:** 95% percentile intervals over the 2,000 draws. Every difference is paired (same draws).

## Ablations (per row in scope, m23 included)

| name | axis list | K |
|---|---|---|
| `stored` | the stored pooled file, first 10 distinct axes | 10 |
| `source_alone` | the row's source alone (m23: m15-source) | 10 |
| `source_first` | pool(source, route-L8), cap 10 (= `stored` for m23 and R) | 10 |
| `route_first` | pool(route-L8, source), cap 10 (= `stored` for j40, j41) | 10 |
| `uncapped` | the stored order with no cap (every kept axis, at most 20) | 20 |

The "reversed pool" of the brief is `route_first` for m23 and R, and `source_first` for j40 and j41. For `uncapped`,
the first 10 axes equal `stored`, so its top-20 best match can only rise; its rank-averaged score is over k = 1..20
and is reported, but it is not compared with any K = 10 score.

## Measurements

**(a) Best-matching axis per unit.** For each row, each unit and each of `stored` and `uncapped`: the best Jaccard,
and every axis reaching it (ties within 1e-12), each with its size (route ids as stored), its rank in the list, its
origin (`source`, `route-L8`, or `both` when the same route set is in both sources' first 10) and its rank inside
its origin. Point estimate only.

**(b) Fate of route-L8's axes.** For each row, each of route-L8's 10 axes gets one fate in the row's uncapped pool:
`kept` (rank <= 10), `pushed` (kept at rank 11-20), or `dropped` (Jaccard >= 0.8 with an earlier kept axis; the
blocking axis's origin and rank are recorded, and whether the drop came before the pool held 10 axes). Counts are
reported for all 10 and for the **small** ones (at most 12 routes). Same for m23.

**(c) Ablation scores.** For each row and ablation: top-K and rank-averaged, with intervals; minus m23 `stored`;
minus the row's own `stored`. Per-unit top-K beside them.

**Summary quantities over R** (35 rows, each weighted 1; per draw, so they carry intervals), on top-10:

- **Deficit** G = mean over R of (m23 `stored` − row `stored`).
- **Recovery** D_rf = mean over R of (row `route_first` − row `stored`), and D_uc = mean over R of (row `uncapped`
  top-20 − row `stored` top-10). Recovered fractions F_rf = D_rf / G and F_uc = D_uc / G at the point.
- **Deciding unit** U1: the named unit with the largest mean over R of (m23 − row) per-unit `stored` top-10, at the
  point. If two tie, both are reported and U1 is the first in the order CustomObstacles, PedestriansOnRoad, Wall.
- **Carrier set** C: the axes in m23's `stored` top 10 that reach m23's best Jaccard for U1 (ties within 1e-12),
  whose origin is `route-L8` or `both`, and that have at most 12 routes.
- **Carrier loss**: the number of R rows whose `stored` top 10 holds no axis of C (counted only if C is non-empty;
  each such row's carrier fate is recorded as in (b)).
- **Source contrast** on U1: mean over R of (m15-source alone − row `source_alone`) per-unit top-10 on U1.

The same quantities on rank-averaged use `route_first` only (D_rf, F_rf); `uncapped` is not used there.

## Reading rule (fixed before any number)

On **top-10** (the score where the gap was seen):

- **SUPPORTED** if all four hold:
  1. G's interval lies wholly above 0 (the R rows share a deficit);
  2. C is non-empty (m23's best match for U1 comes, at least in a tie, from a route-L8 axis of at most 12 routes);
  3. at least 24 of the 35 R rows (two thirds) lose the carrier from their top 10;
  4. max(F_rf, F_uc) >= 0.5 at the point, and the matching D's interval lies wholly above 0.
- **NOT SUPPORTED** if G's interval does not lie wholly above 0 (no shared deficit to explain), or
  max(F_rf, F_uc) < 0.25 at the point (restoring route-L8's axes recovers under a quarter of the deficit).
- **MIXED** otherwise; the report names which conditions held.

**Source content** is stated (as the reason for the deficit) only if the reading is not SUPPORTED and all of these
hold: C is empty; every axis reaching m23's best Jaccard for U1 has origin `source`; and the source contrast's
interval lies wholly above 0. Otherwise the report says the cause is not identified.

On **rank-averaged**, the same rule with F_uc and D_uc removed (condition 4 uses F_rf and D_rf only). It is a
secondary reading. If it differs from the top-10 reading, the report says so.

j40 and j41 enter no condition. They are read descriptively: if they also sit below m23, a route-L8-first pool
built independently did not avoid the deficit.

**`research/findings.md`** gets one source-tagged bullet only if the top-10 reading is SUPPORTED or NOT SUPPORTED
and the rank-averaged reading is the same. Otherwise nothing is added there.

## Gate (before anything is written)

`run.py` stops and writes nothing unless all hold:

1. Re-pooling each row's source and route-L8 in its stored order (cap 10) gives exactly the stored pooled axes,
   as route sets in order, for all 38 rows.
2. `pool_axes.py`, run as a subprocess into a temporary folder for each row's reversed order, writes exactly the
   axes `run.py`'s pooling gives for that order.
3. For all 38 rows, `stored` reproduces the recorded top-10 (mean and each unit's value, `report-<row>.json`; m23
   `results/h21/h21b/report-m23.json`) and the recorded rank-averaged and top-10 named-unit scores
   (`rankavg-<row>-vs-m23.json`) within 1e-9. For the 37 j rows, the recorded rank-averaged minus-m23 difference and
   its interval also match within 1e-9 (same seed, same draws). m23's numbers match in every file.
4. Every route's stripped pair equals its `manifest-pair-fixed.json` pair; every route-L8 copy is byte-identical.

`check.py` then recounts the headline numbers without importing `run.py`: every point score from the axis files in
plain Python, and G, D, F, U1, C, carrier loss and the readings from the output JSON.

## Limits known now

- Post hoc: the hypothesis was formed after reading these rows' scores, and every row is in-sample on H21b, which
  279 tries have now read.
- The 37 j rows are not independent: all share route-L8, and rows within a family are near-copies. The pair
  bootstrap resamples routes, not rows, so the intervals over R say nothing about which rows were built.
- PedestriansOnRoad has 9 failing routes on H21b, so one axis gaining or losing a few routes moves a unit by large
  steps; a 4-route axis is a coarse carrier.
- `uncapped` gives a row 20 axes, so part of any top-20 gain is just more axes, not undone displacement. m23's own
  `uncapped` gain is reported beside it as a yardstick, but it does not enter the rule.
- Only SimLingo on H21b; nothing here says how any ablation would score on H27.
