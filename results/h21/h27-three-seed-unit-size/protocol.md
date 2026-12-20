# D36: m23 against B3-behaviour and B3-infraction, split by unit and by axis size (protocol)

**Post hoc, descriptive.** Written 2026-12-20 by laptop worker 20261220-004008-21929 and committed before `run.py`
exists and before any number in this folder is computed. Standing backlog item 4 (robustness). It rescores stored
axes only: nothing is refit, no method is chosen, tuned or added, `VARIANTS.md` does not change, and H27's locked
`no_conclusion` stays. Nothing reads `gaps/sealed/` or any UniAD file.

## The question

On H21b, the pool m23 was selected on, the j rows' deficit to m23 sits in the PedestriansOnRoad unit, and m23's
top-10 match there is a 4-route axis from m15's own source (`results/h21/small-axis-displacement/report.md`). On the
three-seed H27 pool (fresh SimLingo seeds 27 to 29), PedestriansOnRoad carries m23's rise from H21b, through a
9-route axis (D27). This check asks where m23's lead over the two unfitted baselines comes from, on both pools:

1. For each unit, how much of each row's rank-averaged score it supplies, and which axis (its size and rank)
   supplies it.
2. How the gaps m23 minus B3-behaviour and m23 minus B3-infraction split by unit, with pair-bootstrap intervals.
3. What share of each gap comes from axes of 5 routes or fewer.
4. Whether PedestriansOnRoad and the m15-source small axis carry m23's three-seed H27 score as they do on H21b.

## What was known before this protocol (disclosure)

- **Recorded and read:** D27 (`h27-three-seed-robust/report.md` and `results.json`): the three-seed scores of every
  row, the per-unit scores and best axes of m23, m40, B3-behaviour and B3-infraction on both pools, m23's
  PedestriansOnRoad best axis (#3, 9 routes, all failing PedestriansOnRoad routes of pairs f2d-86 to f2d-89), and
  the pair table with m23 − B3-behaviour +0.085 [−0.041, +0.157] and m23 − B3-infraction +0.057 [−0.030, +0.124]
  (rank-averaged). `top10-secondary/top10.json`, H21b: m23 − B3-behaviour +0.057 [−0.004, +0.135] and m23 −
  B3-infraction −0.024 [−0.093, +0.060]. So the sign of m23 − B3-infraction differs between the pools, which the
  rule below turns into "no reading" for that rival's comparison. D29, D30, D32, `h27-unit-decomp` and
  `small-axis-displacement` (all reports).
- **Label-free metadata read:** `results/h27/axes3/m23.json` holds 10 axes and was built by `pool_axes.py` from
  `m15-source.json` and `route-L8.json` (`docs/research/experiments/h27-fresh-seeds/axes.sh`). The H21b axis sizes
  listed in the small-axis-displacement protocol: m23 (167, 7, 8, 8, 12, 116, 20, 38, 4, 5), with the 4-route axis at
  m23 rank 9 from m15-source rank 7 and the 5-route axis from route-L8 rank 7.
- **Expected from recorded numbers, not computed:** on H21b, m23's PedestriansOnRoad top-10 match is 0.444 (the
  4-route axis) and 0.333 without it (the 7-route m15-source axis, from small-axis-displacement's route-first
  ablation). If the 7-route axis is at m23 rank 2, the rank-averaged PedestriansOnRoad score (0.325) would come
  mostly from the 7-route axis, and the 4-route axis would supply only about 0.09 of it. So the small-axis reading
  may differ between the two metrics on H21b itself. This is why both metrics are reported.
- No per-axis supply, no per-unit gap interval and no small-axis share has been computed by anyone.

## Pools, rows and units

- **Three-seed H27:** `score_views.load_model` on `results/savio/f2d-h27/res3/manifest.json` and `routes.jsonl` (589
  scored routes, 188 failing, 100 pairs), axes in `results/h27/axes3/`. Primary units by the prereg rule
  (`unit_sets(units_rule(model)["admitted"], [])["primary"]`): BadParking, CustomObstacles, FullyBlocked,
  PedestriansOnRoad, RightConstruction.
- **H21b:** `results/h21/h21b/manifest.json` and `routes.jsonl` (593 scored routes, 174 failing, 100 pairs), axes in
  `results/h21/h21b/axes/`. Primary units: Animals, BadParking, CustomObstacles, FullyBlocked, PedestriansOnRoad,
  RightConstruction.
- **Rows:** m23 (`m23.json`), B3-behaviour (`b3_behaviour.json`), B3-infraction (`b3_infraction.json`), each read as
  the scorer reads it: the first 10 distinct axes after restricting each axis to the pool's scored routes.
- **Draws:** `score_views.build_pool({pool: model}, 2000, 0)`. Draw 0 is the full pool (the point); draws 1 to 2,000
  resample the 100 pairs, keyed by the manifest `pair` with any `-sNN` suffix stripped (prereg A1; H21b's manifest
  carries the seed in that field). Intervals are 95% percentile intervals over the 2,000 draws. Every difference is
  paired (same draws).

## Measurements

**Per-axis supply (new here).** For a row, a unit u and a draw: let J_j be the weighted Jaccard of the row's distinct
axis j (j = 1..n, n ≤ 10) with u's failing slice routes (`score_views.weighted_jaccard`). The running best at rank k
is b_k = max over j ≤ k of J_j, and for k > n it repeats b_n. The **supplier** of rank k is the earliest axis that
reaches b_k. Axis j's **supply** to the unit is (1/10) × the sum of b_k over the ranks k it supplies
(rank-averaged), or b_10 if it supplies rank 10 and 0 otherwise (top-10). The supplies of a unit sum exactly to its
score, and the row score is the mean over primary units, so each axis's supply to the row score is its unit supply
divided by the number of primary units. `run.py` asserts both identities on every draw.

**Axis size** is the number of routes in the axis after restriction to the pool's scored routes, fixed across draws.
**Small** means at most 5 routes (this task's cut). A second cut, at most 10 routes (D27's "small" label), is
reported beside it as a descriptive check and enters no rule; D27's three-seed PedestriansOnRoad axis has 9 routes,
so it lies between the two cuts.

**Origin (m23 only).** Each m23 axis is matched, as a route set, to the first 10 distinct axes of `m15-source.json`
and `route-L8.json` of the same pool (read as `pool_axes.py` reads them): `m15-source`, `route-L8`, or `both`. The
**m15-source small axes** are m23's axes with origin `m15-source` or `both` and at most 5 routes.

1. **Per-unit table (point only).** For each pool, row and primary unit: the unit score (rank-averaged and top-10),
   its contribution to the row score (score / number of primary units) and its share of the row score; the
   **main supplier** (the axis with the largest rank-averaged supply; a tie goes to the earlier rank) with its rank,
   size, origin, Jaccard and the ranks it supplies; the **top-10 axis** (the supplier of rank 10) with its rank, size
   and origin; and every axis's supply.
2. **Gap by unit.** For rival X in {B3-behaviour, B3-infraction}: Δ = m23 − X (row scores), and for each primary unit
   Δ_u = (m23_u − X_u) / number of primary units, so the Δ_u sum to Δ. Point and interval for Δ and each Δ_u; share
   Δ_u / Δ at the point.
3. **Gap by axis size.** Δ_small = (m23's supply from small axes − X's supply from small axes), summed over units and
   divided by the number of primary units; Δ_large = Δ − Δ_small. Point and interval for both; share Δ_small / Δ at
   the point. Also per unit, and each row's own small-axis share of its score. m23's small supply is split further
   by origin (m15-source or both, route-L8). The same for the 10-route cut (descriptive).
4. **m23's own carriers.** m23's supply from the m15-source small axes to its PedestriansOnRoad unit score and to its
   row score, point and interval.
5. **Leave-out (descriptive, enters no rule).** m23 with its m15-source small axes removed: the rest keep their order
   and a missing rank repeats the last value, as the scorer does. Its score and the change in each Δ, point and
   interval. Supply says where the score is credited; the leave-out says how much is lost when the axis is gone and
   the next-best axis fills in. They can differ.

Everything in 1 to 5 is computed for both metrics. **Rank-averaged is the decision metric**; top-10 is descriptive.
If a top-10 label differs from the rank-averaged one, the report says so.

## Reading rule (fixed before any number)

A named part's **label** among a set of parts with signed shares (each part / their total, at the point):
**majority** if its share is at least 0.5 and larger than every other part's; **largest** if it is larger than every
other part's but under 0.5; **minor** otherwise.

Per pool (rank-averaged):

- **U_score:** the label of PedestriansOnRoad among the unit shares of m23's score.
- **U_gap(X):** the label of PedestriansOnRoad among the Δ_u of Δ = m23 − X.
- **A:** the label of the class "m15-source small" among four classes of m23's PedestriansOnRoad supply: m15-source
  (or both) small, m15-source (or both) larger, route-L8 small, route-L8 larger.
- **S(X):** "small carries" if Δ_small / Δ ≥ 0.5, else "small does not carry".

**Comparison, three-seed H27 against H21b:** each item reads **agrees** if its label is the same on both pools, and
**differs** otherwise. For U_gap(X) and S(X), if Δ has a different sign on the two pools the item reads **no
reading** (shares of totals with different signs do not compare). As disclosed above, the recorded signs make every
B3-infraction item "no reading"; its per-unit and size splits are still reported on both pools.

**The answer to question 4:** "PedestriansOnRoad and the m15-source small axis carry m23's three-seed score as on
H21b" if U_score, U_gap(B3-behaviour) and A all agree. Otherwise the report names each item that differs and its two
labels. S(B3-behaviour) is reported with its own agree/differ and is the answer to question 3.

Intervals are descriptive: no multiplicity correction, and no claim rides on whether one excludes 0.

**`research/findings.md`** gets one source-tagged bullet if U_score, U_gap(B3-behaviour), A and S(B3-behaviour) each
have a reading (agrees or differs); otherwise nothing is added there.

## Gate (before anything is written)

`run.py` stops and writes nothing unless all of these hold:

1. **Three-seed, reproducing D27 to 1e-9:** the primary units; m23's, B3-behaviour's and B3-infraction's
   rank-averaged and top-10 scores (`results/h21/h27-three-seed-robust/results.json`, `B.three_seed.rows`); their
   per-unit rank-averaged and top-10 scores (`C.pools.h27x3`); and the deltas and intervals, both metrics, of m23 −
   B3-behaviour, m23 − B3-infraction and B3-behaviour − B3-infraction (`B.three_seed.pairs`).
2. **H21b, to 1e-9:** the same three rows' per-unit scores (`C.pools.h21b` of the same file) and row scores and the
   same three contrasts with intervals (`results/h21/top10-secondary/top10.json`, `h21b`).
3. **Identities on every draw:** each unit's supplies sum to the scorer's unit score
   (`score_views.model_row_scores`) and the Δ_u and the size split sum to Δ, to 1e-12.
4. **Provenance:** re-pooling each pool's m15-source and route-L8 by `pool_axes.py`'s rule (round robin, drop at
   Jaccard ≥ 0.8, cap 10) gives exactly m23's stored axes in order, and every m23 axis has an origin.
5. **Pairs:** each pool has 100 stripped pair keys and the two lists are equal.

## Limits known now

- Post hoc: every input number above was read first, and H21b is in-sample for m23.
- Axes are fixed in every draw, so fit noise is left out (D29 found fixed and refit axes differ in both directions).
- Supply is an accounting split: it credits the running best to the axis that reaches it first. The leave-out
  (measurement 5) is there because a near-duplicate axis can take over when one is removed.
- PedestriansOnRoad has 11 failing routes on three seeds and 9 on H21b, so one axis moves the unit by large steps.
- The size cut of 5 is given, not derived; the 10-route cut shows whether a reading depends on it.
- Only SimLingo, two pools; the B3-infraction comparison cannot be read across pools because its gap changes sign.

## Files

`protocol.md` (this file, committed first), `run.py`, `results.json`, `run.log`, `report.md`; test in
`tests/test_h27_three_seed_unit_size.py`.
