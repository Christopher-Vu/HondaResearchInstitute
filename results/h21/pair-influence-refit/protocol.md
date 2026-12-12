# Pair influence with refitting, and seed-copy drops, on H21b and H27 (protocol)

**Post hoc, exploratory, descriptive.** Written 2026-12-12 by laptop worker 20261212-000855-5203 and committed before
`run.py` exists and before any reduced-pool fit or score is computed. Standing backlog item 4 (robustness). It
follows `results/h21/pair-influence/` (protocol bee7d45, report there), which held the stored axes fixed and removed
all three seed copies of a pair at once; this study lifts both limits. No row is added or selected, and `VARIANTS.md`
is unchanged. The rows are the already-frozen m23, m40, B3-behaviour and B3-infraction. H27 is read only through
these rows; its locked reading stays `no_conclusion` (`results/h27/report.md`). Dev data only; nothing reads
`gaps/sealed/` or any UniAD file.

## Questions

(a) When every row is refit from the pool's activations and logs without a pair, does `f2d-86` still carry about 45%
of m23's lead over B3-behaviour on H21b (recorded fixed-axis shares 0.45 rank-averaged, 0.47 top-10), or does
refitting rebuild an equivalent PedestriansOnRoad axis from the remaining routes? The same comparison is made for the
top-10 pairs by fixed-axis influence and for all 100 pairs, on H21b and H27.

(b) On H21b, when one, two or all three seed copies of `f2d-86` are dropped, with fixed and with refit axes, is the
leverage carried by one specific seed's rollout or by the copies together?

## What was seen before this protocol (disclosure)

- Everything listed in `results/h21/pair-influence/protocol.md` and its outputs (`influence.json`, `lopo.csv`,
  `report.md`), including the fixed-axis deltas of every pair. So the fixed-axis top-10 pairs are known in advance.
- Inspection (step 1, no reduced pool): the pipelines below, run once on each full pool with the installed numpy
  2.4.6, scikit-learn 1.9.0 and scipy 1.18.0, gave route sets equal, axis by axis and in order, to the stored
  `m15-source`, `route-L8`, `m39-source`, `route-L20`, `b3_behaviour` and `b3_infraction` files on both pools. Each fit
  took 0.01 to 0.03 s. So all 100 pairs are in scope on both pools. No score was computed.
- H21b manifest entries carry the seed as a `-sNN` suffix on `pair` for seeds 25 and 26 (with a `seed` field), and no
  suffix for seed 24. `f2d-86` has 6 scored routes on H21b: one slice and one twin per seed; all three slices fail and
  all three twins pass.

## Inputs (fixed)

| Pool | Routes | Caches | Stored axes |
|---|---|---|---|
| H21b, SimLingo seeds 24-26 | `results/h21/h21b/manifest.json`, `routes.jsonl` (593 scored, 174 failing) | `results/savio/f2d-h21b/pool/cache.npz`, `cache-w50.npz` | `results/h21/h21b/axes/` |
| H27, SimLingo seeds 27-28 | `results/savio/f2d-h27/res/manifest.json`, `routes.jsonl` (393 scored, 126 failing) | `results/savio/f2d-h27/pooled/cache.npz`, `cache-w50.npz` | `results/h27/axes/` |

**Pair key**: the manifest `pair` with any `-sNN` suffix removed (prereg A1). **Seed of a route** (H21b): the
`-sNN` suffix of the raw `pair`, or 24 when there is none. A **seed copy** of a pair is its scored routes of one
seed: the slice and the twin.

**Units**: each pool's full-pool prereg primary set (`units_rule` admitted minus Wall), held fixed under every
removal (the previous study's decision mode F). H21b: Animals, BadParking, CustomObstacles, FullyBlocked,
PedestriansOnRoad, RightConstruction. H27: Animals, BadParking, ConstructionPedestrian, ConstructionPermutations,
CustomObstacles, FullyBlocked, PedestriansOnRoad. Re-evaluated admission is not run (see Limits).

## Two modes for a reduced pool

A removal S is a set of routes taken out: all routes of some pairs, or some seed copies of `f2d-86`. The scored pool
is the full pool's scored routes not in S. Both modes score with the unchanged `score_views` path that the previous
study used (axes restricted to the pool, `first_distinct`, `run_unit_scores` with unit weights, plain mean over the
units; `jaccard(empty, empty) = 0`).

- **Fixed.** Each row's stored axes, restricted to the pool. This is the previous study's mode F.
- **Refit (decision mode).** Every row is rebuilt from the cache rows of the routes in the pool, in the cache's
  stored row order, by the exact recipe that produced it:
  - `m15-source`: `cache-w50.npz`, `driving_queries`, layer 8, window summary; standardise over the pool's routes;
    PCA to 32 dimensions (`random_state` 0) fitted on the pool's routes; standardise; Ward clustering of the pool's
    failing routes; axes by amendment A2's cut schedule (`cache_methods.axes_from`), first 10.
  - `route-L8`: the same on `cache.npz`, route summary, layer 8, 32 dimensions.
  - `m39-source`: as `m15-source` with 64 dimensions.
  - `route-L20`: as `route-L8` at layer 20.
  - m23 = `pool_axes` of (`m15-source`, `route-L8`); m40 = `pool_axes` of (`m39-source`, `route-L20`): round-robin in
    that source order, an axis skipped when its Jaccard with a kept axis is at least 0.8, stop at 10.
  - B3-behaviour: `b3_behaviour.py`'s features on `cache.npz` (infraction kinds are those seen in the pool),
    standardised over the pool's routes, Ward on the failing routes, A2 schedule, first 10.
  - B3-infraction: `b3_infractions.py`'s grouping of the pool's failing routes, ranked by size then name.

  Functions are imported from `cache_methods.py` and `b3_behaviour.py`; the two `main()`-only recipes (pooling and
  B3-infraction) are restated in `run.py` and the gate checks them against the stored files.

**Refit-m pairing (descriptive).** m23 and m40 refit, B3 rows fixed. No extra fit: it pairs refit m23 with fixed
B3-behaviour, to show which side of a contrast moved.

## Quantities

Per pool and mode, as the previous study: each row's rank-averaged (RA) and top-10 (T10) score; each row's per-unit
RA and T10; contrasts m23 minus m40, B3-behaviour and B3-infraction; the reference contrast B3-infraction minus
B3-behaviour. Quantity names follow the previous `lopo.csv` (`score:ROW:METRIC`, `unit:ROW:METRIC:UNIT`,
`contrast:A-B:METRIC`). **Verdict quantities**: V1 = m23 minus B3-behaviour, RA; V2 = the same, T10.

## Removals and influence

- **Leave one pair out**, every pair p of the 100, both modes: `delta_p = Q(full) - Q(full \ p)`; positive means p
  holds Q up. Q(full) is the same in both modes (gate 3).
- **Top-k**, k = 1, 2, 3, per mode: pairs ordered by that mode's delta, largest first, deltas equal to 12 decimals
  tie, ties to the smaller N in `f2d-N`; the first k removed together and scored once (refit once on the joint
  reduced pool). Share `share_k = (Q(full) - Q_-k) / Q(full)` when Q(full) > 0. Band (the previous study's rule):
  single-pair if share_1 >= 0.5; few-pair if share_1 < 0.5 and max(share_2, share_3) >= 0.5; distributed otherwise;
  "no lead" if Q(full) <= 0. In refit mode the fixed-axis top-3 set is also removed jointly and refit (descriptive).
- **Seed copies of `f2d-86` (H21b)**: the 7 non-empty subsets of seeds {24, 25, 26}, both modes. The all-three subset
  is the pair removal. For a subset T, `L(T) = Q(full) - Q(full \ copies T)`.
- **Refit noise yardstick.** A pair with no failing route moves no fixed score (delta exactly 0), but a refit
  without it can still regroup. Per pool and verdict quantity: the largest |refit delta| among pairs with no failing
  route, and their count.

## Decision rule (locked before any number)

**(a) Refit leverage.** For a pair p and a quantity with fixed delta `d_F > 0`, the retention
`r = d_R / d_F` (refit delta over fixed delta; equal to the refit share over the fixed share when Q(full) > 0):

- **persists**: r >= 0.75;
- **attenuated**: 0.25 <= r < 0.75;
- **rebuilt**: r < 0.25 (refitting recovers at least three quarters of what the fixed-axis removal took away; a
  negative r means the refit removal raises the quantity).

If `d_F <= 0` the label is "no fixed leverage". A label is tagged **within refit noise** when `|d_R|` is at most the
pool's noise yardstick for that quantity.

**Verdict (a)**: p = `f2d-86` on H21b, V1 and V2. Same label on both: that label. Otherwise "mixed", naming which metric
gave which. Only this verdict answers (a). The same labels for each of the 10 pairs with the largest fixed delta on
V1 and on V2, on both pools, and `f2d-86` on H27, are descriptive.

**Mechanism (descriptive, fixed in advance).** For `f2d-86` on H21b, the refit-minus-fixed change in V1 and V2 split
by unit (each unit's change in m23 minus B3-behaviour, divided by the number of units), naming the largest unit. m23's
refit axis that best matches PedestriansOnRoad without `f2d-86`: its size, its pairs, and its T10. An **equivalent
PedestriansOnRoad axis is rebuilt** when refit m23's PedestriansOnRoad T10 without `f2d-86` is at least m23's full-pool
value (0.444, recorded).

**(b) Seed-copy attribution**, H21b, `f2d-86`, per mode and per verdict quantity, when L3 = L({24, 25, 26}) > 0; let
`s_x = L({x}) / L3` for each seed x, and n = the number of seeds with `s_x >= 0.5`:

- **one rollout** (n = 1): one seed's copy alone takes at least half of what all three take; the seed is named;
- **any single copy** (n >= 2): dropping any one of several copies takes at least half; the leverage is fragile
  rather than tied to one rollout;
- **copies together** (n = 0): no single copy takes half; the leverage needs several copies gone.

L3 <= 0 is "no leverage". Per mode, the verdict is the shared label of V1 and V2, else "mixed". The two-seed subsets
and the sum of the single-seed shares (additive near 1, below 1 when copies act jointly) are descriptive.

**Scope and findings.** No interval, no multiplicity correction, no floor ratio. A source-tagged bullet goes into
`research/findings.md` only if verdict (a) on H21b is not "mixed"; it also states (b)'s refit-mode verdict, marked
"mixed" if so.

## Reproduction gate (run.py writes nothing if one fails; numbers to 1e-9)

1. **Layout.** Per pool: 100 pair keys of the form `f2d-N`; 593 and 174 (H21b), 393 and 126 (H27) scored and failing
   routes; the cache route ids equal the scored ids as sets, and the cache's `meta.success` equals `routes.jsonl`
   `success` per route. H21b seeds: each route's seed from the `pair` suffix equals the manifest `seed` field where
   present and the id prefix (`25.....`, `26.....`, else 24); `f2d-86` has one slice and one twin per seed.
2. **Axes.** On the full pool, every refit source, m23, m40 and both B3 rows equal the stored files axis by axis
   (route sets, in order), on both pools.
3. **Scores.** The full-pool refit and fixed scores equal each other and the recorded `top10.json`,
   `decomp.json` (per unit) and, on H27, `read.json`, for the four rows; m23 minus B3-behaviour equals `top10.json`.
4. **Fixed mode reproduces the previous study.** Every fixed-mode leave-one-pair-out value for a quantity that
   `results/h21/pair-influence/lopo.csv` also holds (mode F) equals it.

`check.py`, written without importing `run.py`, `score_views`, `cache_methods`, `b3_behaviour` or `pool_axes`,
rebuilds the four rows from the caches with numpy, scikit-learn and scipy directly, scores with plain Python sets,
and recomputes every leave-one-out value in both modes, every joint removal, every seed-copy subset, share, band,
retention, label and verdict. It must agree with `run.py`'s outputs to 1e-9.

## Outputs

`run.py`, `test_run.py` (top-k ties, bands, retention labels, seed-copy labels, the pooling and B3-infraction
restatements, and that a seed-copy removal removes the slice and twin of one seed), `refit.json` (gate, verdicts,
summaries), `lopo.csv` (pool, mode, quantity, pair, full, without, delta), `seeds.csv` (mode, quantity, seeds removed,
full, without, drop), `run.log`, `check.py`, `check.log`, `report.md`.

## Limits known in advance

- H21b is the pool m23 was selected on (291 tries had read it by j99), so every H21b number is in-sample.
- Refitting regroups even when a removed pair has no failing route, so a refit delta mixes the pair's own leverage
  with clustering instability; the noise yardstick names the second but cannot separate them for one pair.
- Unit admission is held fixed. The previous study found the H21b band unchanged under re-evaluated admission, but on
  H27 removing `f2d-86` drops PedestriansOnRoad under that mode.
- Top-k sets are ranked, not searched; shares 2 and 3 are lower bounds on the worst 2 or 3 pairs.
- One clustering seed and one PCA `random_state` (0), as the frozen recipe. Refit variation across PCA seeds is not
  measured.
- The seed-copy analysis covers `f2d-86` on H21b only. H27 has two copies per pair and is not part of (b).
