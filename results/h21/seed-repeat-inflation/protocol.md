# Seed-repeat inflation: pair concentration and distinct-pair scoring on H21b and H27 (protocol)

**Post hoc, exploratory, descriptive.** Written 2026-12-11 by laptop worker 20261211-025947-6090 and committed before
`run.py` exists or any distinct-pair score, concentration count or subset score below is computed. These are rescores
of rows that are already scored, with their stored axes: nothing is refit, nothing is tuned on H27, and the
`VARIANTS.md` count stays 283. H27's locked reading stays `no_conclusion` (`results/h27/report.md`). Dev data only;
nothing reads `gaps/sealed/` or any UniAD file. This is standing backlog item 4 (robustness).

## Why

`results/h21/h27-unit-decomp/report.md` found that on H21b, m23's best-matching axis for PedestriansOnRoad (rank 9,
4 routes) holds 4 of the unit's 9 failing routes, and 3 of those 4 come from one Fail2Drive pair, `f2d-86`, which
failed under all three traffic seeds (24, 25, 26). Repeated seeds of one pair are likely close in activation space.
So the route-level Jaccard may reward an axis for gathering copies of one scenario across seeds, not for grouping
distinct failure scenarios. H21b has three seeds per pair and H27 two, so such an effect would also be larger on
H21b, which could explain part of m23's drop from H21b (ratio 2.107) to H27 (1.271).

## What was seen before this protocol (disclosure)

- The recorded route-level numbers in `top10-secondary/report.md`, `h27-unit-decomp/report.md`,
  `floor-ratio-ci/report.md`, `per-seed-floor/report.md` and `results/h27/report.md`.
- While inspecting schemas (step 1): both pools hold the same 100 pair keys (`f2d-0` to `f2d-99`); a pair is one
  generalisation (slice) route and its base twin (neighbourhood route) per seed, so up to 6 routes on H21b and 4 on
  H27. On H21b the seed-24 routes carry `base_id` `f2d-N` and seeds 25 and 26 carry `f2d-N-s25` and `f2d-N-s26`; on
  H27 every `base_id` carries its seed. Every stored axis of the six rows on both pools holds only failing routes, and
  about a quarter to a third of the routes in the first 10 distinct axes are failing twin routes (counted while
  inspecting; for example m23 on H21b, 112 of 385). No distinct-pair score, floor, concentration share or subset score
  had been computed.

## Pools and rows

| Pool | Routes | Axes |
|---|---|---|
| H21b, SimLingo seeds 24-26 | `results/h21/h21b/` (593 scored routes, 174 failing) | `results/h21/h21b/axes/` for m23, m40, B3-behaviour, B3-infraction; `results/h21/top10-secondary/` for query-mean and img-mean-allseq (refit gate passed there) |
| H27, fresh seeds 27-28 | `results/h27/` (393 scored routes, 126 failing; byte-equal to `results/savio/f2d-h27/res/`) | `results/h27/axes/` |

Rows: `m23`, `m40`, `query-mean`, `img-mean-allseq`, `B3_behaviour`, `B3_infraction`, plus the random-group floor. j09
is not covered. Units: each pool's prereg primary set (`units_rule` admitted minus Wall), fixed as recorded: 6 on H21b,
7 on H27.

**Pair key.** `base_id` with any `-sNN` suffix stripped. It equals `score_views.pair_key` (the manifest `pair` with
the suffix stripped, prereg A1) on both pools; `run.py` asserts that. The **seed label** of a route is its unstripped
`base_id`, so no seed number is hard-coded.

## Reproduction gate (before anything is written)

`run.py` asserts each of these to 1e-9 and writes nothing if one fails:

1. Route level, both pools: the six rows' rank-averaged scores equal `results/h21/top10-secondary/top10.json`
   (H21b and H27) and, for H27, `results/h27/read.json`; the rank-averaged best-size floors equal the same files
   (H21b 0.09014448270208222, H27 0.09849996098899552), as does each pool's primary unit list.
2. Route level, both pools: m23 minus B3-behaviour (point and 95% interval, 2,000 draws, seed 0) equals `top10.json`.
3. The collapse code with the identity key (each route its own item) reproduces gate 1's scores and floors and gate
   2's interval. This proves that the distinct-pair numbers differ from the route-level ones only through the key.

## (a) Pair concentration diagnostics (route-level axes, no rescoring)

For each pool, row and primary unit, the unit's **best-matching axis** is the axis with the highest Jaccard among
the row's first 10 distinct axes (ties: the earlier axis), the same definition as `h27-unit-decomp`'s `best_axis`.
For that axis, for its overlap with the unit's failing slice routes, and for each of the row's first 10 distinct
axes:

- **routes**, **distinct pairs**, and **pair fraction** = distinct pairs / routes;
- **max pair share** = the largest number of routes from one pair / routes;
- **seed multiplicity** = for each pair present, the number of distinct seed labels; reported as the mean over pairs
  and the number of pairs present under two or more seeds.

Per row, over its first 10 distinct axes: the pooled pair fraction (sum of distinct pairs / sum of routes) and the
route-weighted mean max pair share. **Random reference:** for each axis size, 2,000 random subsets of the same size
drawn without replacement from the pool's failing routes (seed 0), giving the expected pair fraction and max pair share
of an axis that ignores scenario. Each unit's failing slice set is also described (routes, distinct pairs).

## (b) Distinct-pair scoring

**Collapse.** Every item becomes its pair key:

- a unit's collapsed failing set is the set of pairs with at least one failing slice route of that unit, under any
  seed;
- an axis's collapsed set is the set of pairs with at least one of its routes (routes outside the scored pool are
  dropped first, as at route level);
- the row's axes are collapsed in their stored order, then exact repeats are dropped and the first 10 distinct
  collapsed axes are kept (`score_views.first_distinct`, which also implements prereg A2).

**Score.** `score_views.run_unit_scores` on the pair membership matrices: the rank-averaged best match per unit, then
the fixed mean over the pool's primary units. `jaccard(empty, empty) = 0`.

**Floor.** `chance.method_free_floor` (null 2: 10 disjoint random axes of s items, best size, 2,000 draws, seed 0)
on the **failing pairs**: pairs with at least one failing route of either role under any seed, with each unit's
collapsed failing set as its columns. **Ratio** = row score / floor.

**Intervals.** `score_views.build_pool(models, 2000, seed=0)`; each pair's weight in a draw is the number of times it
was drawn (read from the route weights of that pair). Both pools hold the same 100 pair keys, so the same seed gives
the same pair draws on both: the bootstrap is joint across pools. Axes and units are held fixed. Reported, as 95%
percentile intervals over draws 1 to 2,000 with draw 0 as the point:

- each row's ratio, with the floor recomputed in every draw by `floor-ratio-ci/run.py`'s `weighted_floor` (floor
  draws 2,000, generator `(1, b)` for draw b), as in `floor-ratio-ci`;
- m23 minus B3-behaviour and m23 minus B3-infraction, in score units (`score_views.contrast`) and in ratio units;
- each row's H21b-minus-H27 ratio drop, draw for draw.

**Sensitivity variant (b′), distinct scenarios.** The pair key merges a pair's slice and twin routes, and failing twin
routes are a large share of every axis (disclosure above). So an axis made only of twins of pair X would count as
matching a unit in which X's slice failed. (b′) repeats (b) exactly with the key (pair key, role): slice and twin of
one pair stay apart, and only repeated seeds are merged. Same score, floor and intervals.

## (c) Single-seed-per-pair subsets on H21b

- **Draws.** 200 subsets, generator seed 0. In each, every pair keeps the routes of one seed label, drawn uniformly
  among the seed labels it has in the scored pool (about 200 routes).
- **Control, repeats kept at matched size.** 200 subsets of 33 pairs drawn without replacement with all their routes
  (about 197 routes), same generator stream after the single-seed draws. This separates "no repeats" from "fewer
  routes".
- **Scoring.** Route level, unchanged scorer, on the subset as the scored pool: stored H21b axes restricted to the
  subset, then the first 10 distinct axes (as `score_views` does). Units stay H21b's six primary units, each
  restricted to the subset's failing slice routes; a unit with no failing route in a subset scores 0 for every row and
  for the floor (the empty-set convention). Floor: `method_free_floor` on the subset's failing routes, 2,000 draws,
  seed 0. Ratio = score / floor.
- **Reported.** Per row, the median and 2.5th to 97.5th percentiles of the ratio over the 200 draws; the same for the
  ratio leads m23 minus B3-behaviour and m23 minus B3-infraction; the share of draws where m23's ratio is above each
  B3 row's.

## Reading rule (locked before any number)

All quantities are floor ratios (score / floor of the same scoring), so route-level and distinct-pair numbers are
comparable. Route-level values are the recorded ones the gate reproduces.

- **Lead over B3-behaviour, H21b.** L = R(m23) − R(B3-behaviour). Route level L_route = 2.1073 − 1.4751 = 0.632
  (recorded). Seed-repeat share of the lead s_lead = 1 − L_pair / L_route.
- **Drop to H27.** D = R_H21b(m23) − R_H27(m23). Route level D_route = 2.107 − 1.271 = 0.837 (recorded).
  s_drop = 1 − D_pair / D_route.
- **Bands**, for each share separately: s ≥ 0.50 "seed repeats carry most of it"; 0.25 ≤ s < 0.50 "seed repeats carry
  part of it"; s < 0.25 (including negative, when distinct-pair scoring widens the gap) "seed repeats do not carry it".
- **B3-infraction.** m23 is behind at route level (2.107 − 2.376 = −0.269). Read the m23-specific change
  E = L_route − L_pair in ratio units against the same absolute steps: E ≥ 0.316 (half of 0.632) "m23 loses much
  ground", 0.158 ≤ E < 0.316 "some ground", E < 0.158 "little or none". Descriptive only.
- **(c)'s share.** s_c = 1 − median single-seed lead over B3-behaviour / median control lead over B3-behaviour, same
  bands. If the control's median lead is 0 or below, (c) is "not readable".
- **Clear finding.** For the lead: (b) and (b′) fall in the same band, and (c) does not contradict it (if that band is
  "most", s_c ≥ 0.25; if it is "do not carry", s_c < 0.50; if it is "part", (c) is readable). For the drop: (b) and (b′)
  fall in the same band. Anything else is "no clear finding" for that quantity, and the report says which part
  disagreed. Intervals are descriptive and do not enter the rule; they have no multiplicity correction.
- Only a clear finding is added to `research/findings.md`, as one source-tagged bullet.

## Outputs

`run.py` (+ `test_run.py`: the collapse and the floor on synthetic data), `seed-repeat.json`, `check.py` (recounts the
headline numbers without importing `run.py`), `report.md` (answer first, measured numbers marked measured, limits).

## Limits known in advance

- H21b is the pool m23 was selected on, so every H21b number is in-sample.
- The axes were fit on all routes; collapsing them is a rescore, not what a method fit on one seed per pair would give.
- (c) restricts axes fit on three seeds to one; it is not a refit, and its pools are a third of H21b's size, where
  `pool-size/report.md` and `per-seed-floor/report.md` found refit rows' ratios lower.
- Collapsing to pairs reduces the failing pool (about 100 pairs at most), so the distinct-pair floor and ratios are
  noisier than the route-level ones.
- The H27 unit set differs from H21b's (7 against 6 units), and seed 28 drove on A5000s; collapsing does not change
  either.
