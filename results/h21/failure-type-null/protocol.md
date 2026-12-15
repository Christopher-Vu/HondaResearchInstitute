# Failure-type null: how much of each H21b row's score is the kind of crash? (protocol)

**Post hoc, exploratory, descriptive.** Written 2026-12-14 by laptop worker 20261214-180000-d20 (task D20, backlog
item 4, robustness) and committed before `run.py` exists and before any number governed here is computed. It rescores
stored H21b axes only: nothing is refit, no row is added, `VARIANTS.md` is unchanged, and no H27 file is read. Dev data
only; nothing reads `gaps/sealed/` or any UniAD file.

## Question

On H21b's prereg primary units the unsearched infraction log (B3-infraction, 0.2142 rank-averaged) scores above m23
(0.1900), and B3-infraction groups failing routes only by what went wrong (`results/h21/chance-floor/report.md`,
section B). A reviewer will ask whether the table measures who finds a Fail2Drive gap or who separates kinds of crash:
if a gap's failing routes are mostly one crash type, any row that sorts routes by crash type scores well without
seeing the inserted object.

So: **how much of each row's score above chance survives when the chance model keeps every failing route's crash
type?** And does m23's lead over B3-behaviour survive the same conditioning?

The existing label-permutation null (null 1 in `results/h21/chance-floor/`) permutes route identities among all
failing routes. This one permutes them only within crash-type strata. A row whose axes are unions of crash types keeps
its score under it; a row that finds structure inside a crash type loses some.

## What was seen before this protocol (disclosure)

- The full-pool scores and null-1 means in `results/h21/chance-floor/chance.json` and `report.md`, the H21b reports
  under `results/h21/h21b/`, `research/findings.md`, `results/h21/review-20261213-r25.md`, and the reports listed in
  `results/h21/` (heads only).
- To define the strata, the `infractions` field of the 174 failing H21b routes was tallied (no score, no axis read):
  collisions_vehicle 87, collisions_layout 64, collisions_pedestrian 29, outside_route_lanes 21, scenario_timeouts 15,
  route_dev 3, route_timeout 3, vehicle_blocked 2 (counts of routes carrying each key); 18 distinct key sets, 8 of
  them held by one route. Status: 166 Completed, 3 deviated, 3 timed out, 2 blocked.
- One timing call of `score_views.run_unit_scores` on random matrices (2.4 ms for 2,001 weight rows).

## Inputs (fixed)

- Pool: `results/h21/h21b/manifest.json`, `routes.jsonl` through `score_views.load_model` (593 scored, 174 failing).
- Rows: m23, m40, j09, B3_behaviour, B3_infraction from `results/h21/h21b/axes/{m23,m40,j09,b3_behaviour,
  b3_infraction}.json`, read as `chance.py` reads them (`row_axes`: first 10 distinct axes on the scorer's index).
- Unit sets as in `chance.py` (`h21b_unit_sets`): **primary** = `units_rule` admitted minus Wall (6 units: Animals,
  BadParking, CustomObstacles, FullyBlocked, PedestriansOnRoad, RightConstruction); **reports** = the reports' 3 units
  (CustomObstacles, PedestriansOnRoad, Wall), secondary.
- Metric: rank-averaged best match (RA), primary; top-10 (T10) secondary. The scorer is imported from
  `results/h21/rescore-final/score_views.py`, not re-implemented.

## Strata (fixed)

A failing route's keys are its `infractions` entries with a count above 0.

- **Priority strata (primary).** pedestrian if `collisions_pedestrian` is a key; else vehicle if
  `collisions_vehicle`; else layout if `collisions_layout`; else other (no collision: timeouts, blocked, off-lane,
  route deviation). From the tally above these hold 29, 84, 49 and 12 routes; `run.py` asserts this.
- **Exact strata (secondary).** The full key set. A route alone in its stratum is never moved, so this null is
  stricter than the priority one.

Passing routes are permuted among passing routes, as null 1 does. No stored H21b axis holds a passing route
(`chance-floor/report.md`), so this changes nothing.

## Nulls and estimates

For each strata type, 1,000 permutations are drawn once with `numpy.random.default_rng(0)` and applied to every row
(common random numbers). Each permutation is a bijection on route positions that maps failing routes within their
stratum (stratified null, S) or within all failing routes (unstratified null, U), and passing routes among passing
routes. A permuted row is `axes[:, relabel]`.

- Weights: `score_views.build_pool({"h21b": model}, draws=2000, seed=0)`, which resamples the 100 stripped pair keys
  (prereg A1); row 0 is all ones (the point estimate), rows 1-2000 are bootstrap draws.
- For each weight row w: `obs(w)`, `N_U(w)` and `N_S(w)` = the mean over the 1,000 permutations of the permuted row's
  score under w.
- `E_U = obs − N_U` (excess over chance), `E_S = obs − N_S` (excess over crash-type-preserving chance),
  `R = E_S / E_U` (share of the excess that survives).
- Lead of row A over row B: raw `obs_A − obs_B`; conditioned `E_S,A − E_S,B`.
- Interval: 2.5th and 97.5th percentiles over the 2,000 bootstrap rows. For R, if `E_U(w) ≤ 0` in more than 2.5% of
  bootstrap rows, R's interval is "undefined".
- Check: with unit weights, N_U is compared with chance.json's null-1 mean (2,000 draws, its own stream); a gap above
  0.005 is reported as a failed check. Observed scores must equal chance.json's to 1e-9 (asserted).

## Locked rule (primary cell only: primary units, priority strata, RA)

Per row:

- **"type-explained"**: R's interval upper end is below 0.5 (more than half of the excess over chance is reproduced
  by keeping crash type).
- **"beyond type"**: R's interval lower end is above 0.5.
- **"mixed"**: otherwise.
- **"no reading"**: R's interval is undefined.

Headline: m23's reading. Lead reading for m23 over B3-behaviour: **"lead survives conditioning"** if the conditioned
lead's interval lies above 0; **"lead not shown"** otherwise. If the raw lead's interval already includes 0, the
report says so first, since conditioning cannot rescue a lead that was not shown.

Sanity expectation (not a reading): B3-infraction should read "type-explained" or close to it, since it groups by
crash counts. If it reads "beyond type", the priority strata miss what B3-infraction uses, and the report says so and
leans on the exact strata.

Everything else (reports' units, exact strata, T10, leads over B3-infraction, per-unit crash-type composition, axis
purity = share of an axis's failing routes in its largest priority stratum) is descriptive. One sentence goes to
`research/findings.md` only if m23's reading is "type-explained" or "beyond type".

## Limits stated in advance

- Permutation is per route. Seed copies of one pair usually share a crash type, so the stratified null keeps some of
  that structure and the unstratified null breaks it; per-route permutation also makes the null narrower than a
  per-pair one would be. The pair bootstrap covers pair resampling of the pool, not this.
- Crash type is read from the simulator's infraction log, which a fleet also logs, so "type-explained" does not mean
  "trivial for a fleet"; it means the row adds little over B3-infraction's information.
- H21b outcomes were read by every earlier try; this is dev data and cannot select a method.
