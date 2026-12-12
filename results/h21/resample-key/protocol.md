# Resampling unit: route, pair or scenario (protocol)

**Post hoc, exploratory, descriptive.** Written 2026-12-11 before any code or number in this folder exists. Only the
manifests' schema and their `pair`, `base_id`, `role` and `scenario` fields were read for it, plus the field names of
the stored files the gate compares with. It rescores stored axes: nothing is refit, nothing is tuned, `VARIANTS.md`
does not change, and H27 is read only through axes that are already scored. H27's locked reading stays
`no_conclusion`. Dev data only.

## Question

Every interval on H21b and H27 so far resamples Fail2Drive pairs (prereg A1, `docs/prereg-fail2drive.md` §7: "a
paired bootstrap of 2,000 replicates that resamples Fail2Drive pairs, each carrying all its seeds"). A pair holds the
slice route and its twin under every seed. Do the headline statements keep their direction and their interval
verdicts when the unit drawn is the single route (finer) or the scenario (coarser)?

## Inputs

| Pool | Routes and manifest | Axes |
|---|---|---|
| H21b (seeds 24-26) | `results/h21/h21b/manifest.json`, `routes.jsonl` | `results/h21/h21b/axes/{m23,m40,j09,b3_behaviour,b3_infraction}.json` |
| H27 (seeds 27-28) | `results/h27/manifest.json`, `routes.jsonl` | `results/h27/axes/{m23,m40,j09,b3_behaviour,b3_infraction}.json` |

- **Rows:** m23, m40, j09, B3-behaviour, B3-infraction, on both pools. Axes held fixed.
- **Scored routes:** `score_views.load_model` (a route counts once its record carries `success`).
- **Units:** held fixed at each full pool's primary units (`units_rule` admitted, minus Wall), as in
  `top10-secondary` and `floor-ratio-ci`. A unit whose failing slice routes are all absent from a draw scores 0 in it
  for every row and for the floor.
- **Metric:** rank-averaged best match, fixed mean over units (`score_views.pooled_row`, which weights routes inside
  the Jaccard by their draw count).
- **Floor:** best-size null-2 floor. Draw 0 uses `chance.method_free_floor(…, 2000, 0)`. Bootstrap draw b uses
  `floor-ratio-ci/run.py`'s `weighted_floor` with `numpy.random.default_rng((1, b))`: random axes over the failing
  routes present in the draw, Jaccard weighted by the same route weights. Ratio = score / floor, per draw.

## The three keys

Each key maps a scored route to a cluster. A draw picks clusters with replacement; every route takes the count of
its cluster as its weight.

| Key | Derivation | H21b clusters | H27 clusters |
|---|---|---:|---:|
| route | the route `id` | one per scored route | one per scored route |
| pair | `pair` with any `-sNN` suffix stripped (`score_views.pair_key`); H21b's `pair` field carries the seed, so the strip is required | 100 | 100 |
| scenario | the `scenario` field of the pair's slice route (`role == "pilot_slice"`) | 25 | 25 |

- The scenario key is nested over pairs. In both manifests every pair's slice routes carry exactly one non-null
  `scenario` (the CARLA scenario class of the generalisation route, e.g. `DynamicObjectCrossing`). The twin's own
  `scenario` field is not used: it differs from the slice's and is null on 31 pairs. `run.py` asserts that each pair
  maps to one scenario. The 25 scenarios hold 1 to 10 pairs, and the two pools share the same 25 scenarios with the
  same pairs (asserted).
- The scenario key here is coarser than the pair. It is not the "distinct scenarios" key of
  `results/h21/seed-repeat-inflation/` (pair plus role, finer than the pair), which collapsed items in the scoring and
  did not change the resampling unit.

## Draws

- For each key and pool: clusters sorted as strings, n of them; `rng = numpy.random.default_rng(0)`;
  `picks = rng.integers(0, n, size=(2000, n))`; counts by `bincount`; a row of ones is put first as draw 0 (the full
  pool). For the pair key this is `score_views.build_pool(…, 2000, seed=0)` exactly, so the pair key reproduces every
  recorded interval.
- **Joint draws across pools.** Under the pair and scenario keys, H21b and H27 share the same sorted clusters, so seed
  0 gives them the same counts: the drop H21b minus H27 is taken draw by draw on joint draws, as in
  `seed-repeat-inflation`. Under the route key the two pools hold different routes, so their draws are independent,
  and the drop is still taken draw b minus draw b.
- 2,000 draws per key and pool. Percentile 95% interval over draws 1 to 2,000; the point is draw 0.

## Statements

The **decision set** is fixed here (15 statements). Score contrasts are in score units. A ratio contrast between two
rows in one draw is the score contrast divided by that draw's floor, so its sign and its interval verdict equal the
score contrast's; it is reported but not read separately.

| # | Statement | Pool | Null |
|---|---|---|---|
| D1 | m23 − B3-behaviour (score) | H21b | 0 |
| D2 | m23 − B3-infraction (score) | H21b | 0 |
| D3 | m23 − B3-behaviour (score) | H27 | 0 |
| D4 | m23 − B3-infraction (score) | H27 | 0 |
| D5 | m23 floor-ratio drop, H21b − H27 | both | 0 |
| D6-D10 | floor ratio of m23, m40, j09, B3-behaviour, B3-infraction | H21b | 1 |
| D11-D15 | floor ratio of the same five rows | H27 | 1 |

**Descriptive, outside the decision set:** m40 and j09 against both B3 rows, and B3-infraction − B3-behaviour, on
both pools; the floor-ratio drop of m40, j09 and both B3 rows; the score drop of every row; the floor's own interval;
bootstrap median minus point for every ratio (the known low bias of these percentile intervals,
`floor-ratio-ci/report.md`).

## Reproduction gate (pair key; `run.py` asserts all of it to 1e-9 before writing anything)

1. **Points:** the five rows' rank-averaged scores, the floor (`best_size_mean`) and the primary units equal
   `results/h21/top10-secondary/top10.json` on both pools; on H27 they also equal `results/h27/read.json`. Each row's
   point ratio equals `top10.json`'s `ratio`.
2. **Points are key-free:** draw 0 is the full pool under every key, so every point is asserted equal across keys.
3. **Pair-key intervals, beyond the points:** every row's `minus_B3_behaviour` (delta and interval) equals
   `top10.json`; the ratio summaries (point, median, interval) of m23, m40, B3-behaviour, B3-infraction and of the
   floor equal `results/h21/floor-ratio-ci/ratios.json`; m23 − B3-infraction (score and ratio contrast) and the
   floor-ratio drops of m23, m40 and both B3 rows equal `results/h21/seed-repeat-inflation/seed-repeat.json`
   (`pools.*.scoring.route.m23_minus`, `drop_h21b_minus_h27.route`), all on both pools.

If any check fails, nothing is written and the report says so.

## Locked decision rule

For each decision statement and each key k:

- **Interval class.** Against null v (0 or 1): "above" if the lower end > v, "below" if the upper end < v, else
  "includes".
- **Direction.** The point is the same under every key (gate 2), so the direction of a point cannot change. A
  statement **changes direction under k** if its bootstrap median under k lies strictly on the other side of v from
  the point.
- **Verdict change.** A statement **changes verdict under k** if its class under k differs from its class under the
  pair key (the recorded reference).
- **Marginal.** A change is marginal when, under the key on either side of the change, the interval end that decides
  the class lies within δ of v, with δ = 0.025 × the width of the pair-key interval for that statement. This absorbs
  Monte Carlo noise in a 2.5th or 97.5th percentile of 2,000 draws.

Overall reading, over the 15 decision statements and the two alternative keys (route, scenario):

- **"robust to the resampling unit"** if no statement changes verdict or direction under either key;
- **"key-sensitive"** if at least one non-marginal verdict change or one direction change occurs. The report lists
  each one, with the key and whether the interval got weaker (it now includes v) or stronger (it now excludes v);
- **"no clear verdict"** if every change is marginal.

The reading is also given per key (route alone, scenario alone). Only "robust" or "key-sensitive" counts as a clear
verdict for `research/findings.md`.

## Independent check

`check.py` does not import `run.py`. It rebuilds the clusters from the manifests, the draw counts from the same
generator protocol, the scores with plain sets and its own weighted Jaccard, and its own null-2 floor, and it must
agree with `run.py`'s output to 1e-9 on: every point; every decision statement's interval ends, median and class
under all three keys. If it cannot reach 1e-9 on a quantity, the report says which and by how much.

## Limits, known now

- 25 scenario clusters of 1 to 10 pairs is few. Percentile cluster bootstraps with few unequal clusters tend to
  under-cover, so a scenario-key interval that still excludes v is weaker evidence than its width suggests.
- Units are held fixed. Under the scenario key a unit lives in one to three scenarios, so it is absent from many
  draws; the interval then mixes "the unit is absent" with "the rows match it worse".
- The ratio intervals are biased low (the floor rises when a draw holds fewer distinct failing routes). Coarser
  clusters may move that bias. The report gives median minus point per key; no correction is applied.
- Axes are held fixed, so the intervals omit fit noise (as in `floor-ratio-ci`).
- H21b is in-sample for m23 and m40. No multiplicity correction; no claim rests on a single interval.

## Outputs

`run.py`, `test_run.py`, `check.py`, `resample-key.json` (every statement under every key), `statements.csv` (one line
per statement and key), `run.log`, `report.md`.

    PYTHONPATH=src /opt/miniconda3/bin/python results/h21/resample-key/run.py
    PYTHONPATH=src /opt/miniconda3/bin/python results/h21/resample-key/check.py
