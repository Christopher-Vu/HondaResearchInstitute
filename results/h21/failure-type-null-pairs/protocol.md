# Failure-type null by pair: does D20's reading hold when seed copies move together? (protocol)

**Post hoc, exploratory, descriptive.** Written 2026-12-14 by laptop worker 20261214-194500-d22 (task D22, backlog
item 4, robustness) and committed before `run.py` exists and before any number governed here is computed. It is a
follow-up to `results/h21/failure-type-null/` (D20; protocol 9ca4332, report 3fe1914). It rescores stored H21b axes
only: nothing is refit, no row is added, `VARIANTS.md` is unchanged, and no H27 file is read. Dev data only; nothing
reads `gaps/sealed/` or any UniAD file.

## Question

D20 asked how much of each H21b row's score above chance survives when the chance model keeps every failing route's
crash type. It read m23 "mixed" (R 0.79 [−0.79, 0.90]) and B3-infraction "type-explained". D20 stated two limits:

- (a) it permuted single routes, so the three seed copies of one Fail2Drive pair were split up. Seed copies of a pair
  usually fail together and land in the same unit and often in the same axis, so a per-route null breaks a
  dependence that the real data has. That likely makes the chance range too narrow, and it can also move the null
  mean.
- (b) R = E_S / E_U is a ratio, and its percentile interval is unstable where E_U is near 0 (m40's lower end was
  −24.0).

This protocol answers (a) with a per-pair null and (b) with a fixed reading that does not divide by E_U. The rows,
units, metric, weights and reading bar (0.5) stay as in D20, so the two can be set side by side.

## What was seen before this protocol (disclosure)

- Everything D20 lists, plus D20's `protocol.md`, `report.md`, `run.py`, `test_run.py` and the head of `run.log`
  (the locked readings and the N_U checks). D20's full `results.json` was not opened.
- The manifest structure (no outcome): 600 entries, 100 stripped pairs of 6 entries each (3 slice routes and 3
  neighbourhood routes, one per seed 24-26).
- A structural tally, run after the "Pair strata" section below was written and listed in its own section at the
  end. It reads `success` and `infractions` of failing routes only; no axis and no score.

## Inputs (fixed, as in D20)

- Pool: `results/h21/h21b/manifest.json`, `routes.jsonl` through `score_views.load_model` (593 scored, 174 failing).
- Rows: m23, m40, j09, B3_behaviour, B3_infraction from `results/h21/h21b/axes/`, read by `chance.row_axes`.
- Unit sets: **primary** = `units_rule` admitted minus Wall (6 units); **reports** = the reports' 3 units, secondary.
- Metric: rank-averaged best match (RA) primary, top-10 (T10) secondary, from `score_views.run_unit_scores`.
- Weights: `score_views.build_pool({"h21b": model}, draws=2000, seed=0)`: row 0 all ones (point estimate), rows
  1-2000 pair-bootstrap draws on the stripped pair key (prereg A1). These are exactly D20's weights.
- 1,000 permutations per null, drawn once from `numpy.random.default_rng(0)` and shared by every row and unit set.

## Pair strata (fixed before any output)

A **pair** is the manifest `pair` field with the `-sNN` suffix stripped (prereg A1). A pair's **block** is the list
of its failing scored routes (0 to 6 routes; slice and neighbourhood copies alike, since D20 permuted both). Pairs
with an empty block do not take part.

A pair's crash type comes from the union of the infraction keys (count above 0) over its block:

- **Priority type (primary)**: D20's priority rule applied to that union: pedestrian if any copy in the block has
  `collisions_pedestrian`; else vehicle if any has `collisions_vehicle`; else layout if any has
  `collisions_layout`; else other. So a pair whose copies crashed differently takes the highest-priority crash
  among them, the same order D20 used inside one route.
- **Exact type (secondary)**: the union key set itself.

A permutation that moves whole blocks and is still a one-to-one map of failing routes can only swap blocks of equal
size. So every pair stratum also carries the block size:

- **Pair-stratified null (S)**: pairs are exchanged only within (crash type, block size).
- **Pair-unstratified null (U)**: pairs are exchanged only within block size. U and S then differ only in crash type,
  as in D20.

One permutation draws, per stratum, a random permutation σ of its pairs, and for each pair Q a random one-to-one map
from Q's block positions to σ(Q)'s block positions: `relabel[Q's block] = rng.permutation(σ(Q)'s block)`. So the
copies of one pair stay together and move to one other pair; which copy lands on which is random, as copies were
exchangeable in D20. Passing routes keep their positions (no stored H21b axis holds a passing route; `run.py`
asserts this, so this changes nothing). A permuted row is `axes[:, relabel]`, as in D20. A pair alone in its stratum
never moves.

## Estimates

Per weight row w, per null: N(w) = mean over the 1,000 permutations of the permuted row's score under w.
`E_U = obs − N_U`, `E_S = obs − N_S` (both pair-level), `R = E_S / E_U`, and the linear contrast
**`D = E_S − 0.5 · E_U`**. Intervals are the 2.5th and 97.5th percentiles over the 2,000 bootstrap rows.

D20's per-route nulls are recomputed with D20's own code and seed in the same run, so both appear side by side under
the same weights.

## Locked rule (primary cell only: primary units, priority pair strata, RA)

The rule for (b) reads the 0.5 bar through D, which is defined and stable in every bootstrap draw. When E_U > 0,
R > 0.5 is the same as D > 0, so this is D20's question without the division.

Per row:

- **"no reading"**: E_U ≤ 0 in more than 2.5% of bootstrap draws (D20's rule, unchanged).
- **"beyond type"**: D's interval lies above 0.
- **"type-explained"**: D's interval lies below 0.
- **"mixed"**: otherwise.

R is shown with a test-inversion interval in place of D20's ratio percentiles: the set of r on the grid −1.000,
−0.995, ..., 2.000 for which the 95% percentile interval of `E_S − r · E_U` contains 0. An end that reaches the grid
edge is shown as "≤ −1" or "≥ 2", and a set that is not one stretch is flagged. By construction 0.5 lies outside
this interval exactly when the row reads "beyond type" or "type-explained".

Headline: m23's reading. Lead of m23 over B3-behaviour: **"lead survives conditioning"** if the interval of the
conditioned lead `E_S,m23 − E_S,B3-behaviour` (pair-level) lies above 0; **"lead not shown"** otherwise. The raw lead
is D20's (same scores, same weights); if its interval includes 0, the report says so first.

The same D-rule is also applied to D20's per-route quantities, descriptively, so that a change in reading can be put
down to the pair null or to the new rule.

Everything else is descriptive: reports' units, exact strata, T10, the other leads (D20's list), and the spread of
each null at unit weight (standard deviation and 2.5th-97.5th percentiles of the 1,000 permuted scores), which is the
direct check of limit (a). One sentence goes to `research/findings.md` only if m23's locked reading is
"type-explained" or "beyond type".

## Checks (fixed)

- Observed scores equal D20's `results.json` to 1e-12 for every row, unit set and metric.
- The recomputed per-route N_U and N_S at the point estimate equal D20's `results.json` to 1e-12 (same code, seed and
  weights).
- Every pair permutation keeps each block whole and inside its stratum (asserted in `run.py`, tested in
  `test_run.py`).
- A rerun gives a byte-identical `results.json`.

## Limits stated in advance

- Size matching is a condition D20 did not have. Blocks of a size that no other pair in the stratum shares never
  move, so the pair nulls sit closer to the observed score than an unconstrained shuffle would. This hits S harder
  than U, since S's strata are finer. The tally below says how many failing routes are fixed this way.
- Union typing puts a pair with one pedestrian copy and two vehicle copies in the pedestrian stratum. D20's
  per-route strata did not do that, so the two S nulls condition on slightly different things.
- H21b outcomes were read by every earlier try; this is dev data and cannot select a method.

## Structural tally (run after the pair-strata rule above was written; no axis, no score)

- 59 pairs have at least one failing route; their blocks hold all 174 failing routes. Block sizes: 1 route 8 pairs,
  2 routes 14, 3 routes 24, 4 routes 4, 5 routes 4, 6 routes 5.
- 17 of the 59 pairs (65 failing routes) have copies in different per-route priority strata; the union rule decides
  them.
- U: 6 strata (one per block size), none with a single pair, so no failing route is fixed.
- S, priority: 14 strata, 3 of them a single pair, fixing 8 failing routes (pedestrian-4, other-1, other-3).
  Strata (type, size: pairs): layout 2: 2, layout 3: 9, other 1: 1, other 3: 1, pedestrian 1: 2, pedestrian 2: 7,
  pedestrian 3: 4, pedestrian 4: 1, vehicle 1: 5, vehicle 2: 5, vehicle 3: 10, vehicle 4: 3, vehicle 5: 4,
  vehicle 6: 5.
- S, exact: 32 strata, 21 of them a single pair, fixing 68 of 174 failing routes. The exact pair null is therefore
  much stricter than the priority one and is read only descriptively.
