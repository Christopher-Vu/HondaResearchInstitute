# Selection inflation on the fresh three-seed H27 pool (protocol)

**Post hoc, exploratory, descriptive.** Written 2026-12-14 by laptop worker 20261214-020431-5121 and committed before
`run.py` exists or any fold number below is computed. Standing backlog item 4, robustness analysis D19.

Nothing here chooses, changes or tunes a method. It rescores stored groupings; nothing is refit. H27's locked reading
stays `no_conclusion` (`results/h27/report.md`). Dev data only; nothing reads `gaps/sealed/` or any UniAD file.

## Question

`results/h21/selection-inflation/` (H21b, seeds 24-26) asked how much picking the best of many groupings inflates
the winner's score inside one model. Its answer was no conclusion: the leave-one-seed-out folds disagree in sign
(+0.041, −0.059, +0.010 on content-distinct candidates), and m23 won 2 of 3 folds. This asks whether the same
reading holds on the fresh three-seed H27 pool. So it tells a reader whether "picking the best shows no consistent
winner's-curse drop" belongs to the method or to one pool.

## Feasibility (checked before this file)

Stored groupings on the H27 three-seed pool exist only in `results/h27/axes3/` (Savio job 42759542, scored by
`read3.json`). A search of every JSON file under `results/` and `docs/` for seed-29 route ids found no other
grouping. The folder holds 11 files. Removing the two baselines leaves 9 candidates. All 9 are content-distinct, and
each holds failing routes of all three seeds. Since 9 ≥ 5, the test goes ahead.

## Data

- **Pool:** `results/savio/f2d-h27/res3/manifest.json` and `routes.jsonl` (589 scored routes, 188 failing; seed
  27: 61, seed 28: 65, seed 29: 62). A route's seed is the `-sNN` suffix of its `base_id`.
- **Candidates (fixed by rule):** every `results/h27/axes3/*.json` whose name does not start with `b3_`. Groupings
  with identical axes count once (H21b's content-distinct dedup: the JSON of the axis lists, hashed). A file is kept
  only if its axes hold failing routes of all three seeds. Expected: img-mean-allseq, j09, m15-source, m23,
  m39-source, m40, query-mean, route-L20, route-L8. `run.py` prints the list before any score.
- **Baselines, scored the same way but never selected:** `axes3/b3_behaviour.json`, `axes3/b3_infraction.json`.

## Metric and units

- **Metric:** H21b's, unchanged. It is the rank-averaged best match of `results/h21/rescore-final/score_views.py`,
  through `score` and `subset` of `results/h21/selection-inflation/inflation.py`, imported and not re-implemented.
- **Restriction:** On a seed subset, routes, unit members and axis members are restricted to that subset. An axis
  left empty is dropped, and then `first_distinct` keeps the first 10. A unit with no failing route in the subset is
  dropped for every candidate alike.
- **Primary units:** the H27 three-seed read's primary set, `units_rule` on the full pool with Wall removed:
  BadParking, CustomObstacles, FullyBlocked, PedestriansOnRoad and RightConstruction (`read3.json`). They are fixed
  for every fold.
- **Sensitivity units:** the reports' units (CustomObstacles, PedestriansOnRoad, Wall), as in H21b. All three have
  failing slice routes on the H27 pool, so the row is defined.

## Procedure (H21b's, with seeds 27, 28, 29)

For each held-out seed h in {27, 28, 29}, with S the other two seeds:
1. Score every candidate on S. The winner w is the top score. Ties go to the first name in sorted order, as
   `inflation.fold` does.
2. Report score(w, S), score(w, h), w's rank on h among the candidates, and the best candidate on h.
3. A candidate's shrinkage is score(c, S) − score(c, h). **Selection inflation** is shrinkage(w) minus the median
   shrinkage over all candidates.
4. Report the same in and out scores for the two baselines.

Report all three folds and their mean. No interval is computed. Three folds over a few failing routes per unit are
descriptive only.

**Rows:**
- **Primary:** content-distinct candidates, primary units.
- **Sensitivity 1:** the reports' units.
- **Sensitivity 2:** H21b on the matched candidate set. This is H21b's procedure (seeds 24-26, H21b's rescore primary
  units) run on the same 9 recipes as stored on H21b: `results/h21/h21b/axes/` for 7 of them, and
  `results/h21/top10-secondary/` for query-mean and img-mean-allseq, which were refit there with
  `axes.sh`, unchanged. H21b's field had 46 candidates and H27's has 9. This row shows whether a 9-candidate field
  alone changes H21b's own reading. It is descriptive and does not enter the agreement call.

## Gates, before any fold is written

- **H27:** the full-pool scores of m23, m40, j09, query-mean, img-mean-allseq, B3-behaviour and B3-infraction on the
  primary units equal `results/h27/read3.json` (`scores.rows.*.rank_averaged`) to 1e-9. On a mismatch the run stops,
  and the report says so.
- **H21b:** m23, m40, j09 and both B3 rows equal `inflation.RECORDED_FULL_POOL` to 5e-5. query-mean and
  img-mean-allseq equal `top10-secondary/top10.json` (`h21b.rows.*.rank_averaged.score`) to 1e-9.
- **Code:** `run.py`'s fold, parameterised by seeds, must equal `inflation.fold` on H21b's matched set. A test checks
  this.

## Decision rule (copied from H21b)

H21b's rule, verbatim:
- Inflation near 0 in every fold: within one model, picking the best does not inflate it much.
- Inflation clearly above 0 in every fold: selection alone inflates the winner on this pool.
- Mixed signs: no conclusion.

H21b never had to put numbers on "near" and "clearly", because its signs were mixed. They are fixed here, before
any number, and checked in this order:
1. **Near 0:** every fold has |inflation| ≤ 0.02.
2. **Clearly above 0:** every fold has inflation > +0.02.
3. **Otherwise no conclusion.** This covers mixed signs and every other pattern.

Why 0.02: a per-seed unit holds about 2 to 9 failing routes. Moving one route in or out of the best axis shifts that
unit's best match by roughly 0.1. Averaged over 5 units, that is about 0.02. This is a judgment, not a measurement,
and the raw fold values are reported so a reader can apply another bar. On H21b's own numbers (+0.041, −0.059,
+0.010), this rule also reads "no conclusion".

## What counts as "H27 agrees with H21b" (decided now)

This is judged on the primary row only.
- **Agrees:** H27 shows no consistent winner's-curse drop. That means at least one fold has inflation ≤ 0, or every
  fold has |inflation| ≤ 0.02. This holds whether the rule reads "near 0" or "no conclusion" with mixed signs. In
  both cases picking the best fails to show a consistent drop on a second pool, so the H21b reading is not special
  to H21b.
- **Disagrees:** the rule reads "clearly above 0" (every fold > +0.02). Selection inflates the winner on fresh seeds,
  and H21b's reading was a property of that pool.
- **Unclear:** every fold is positive, but at least one is ≤ +0.02 and at least one is > +0.02. The signs agree on
  inflation, but the bar is not met in every fold.

Also reported, outside the call: whether m23 wins at least 2 of 3 folds, as on H21b, and whether the sensitivity rows
read the same as the primary row.

## What was already seen before this file (disclosure)

- **Full-pool scores were known.** `read3.json` gives the full three-seed scores of 7 of the 9 candidates: m23 0.234,
  query-mean 0.232, m40 0.168, j09 0.146, img-mean-allseq 0.104. It also gives both baselines (B3-infraction 0.178,
  B3-behaviour 0.150). The other four candidates (m15-source, m39-source, route-L20, route-L8) were built but never
  scored on H27 as far as this author found.
- **Two-seed refits were known.** `results/h21/h27-seed-pairs/` scored m23, m40 and the B3 rows on each two-seed pool
  with the rows refit per pool. There m23 is low on 27 + 28 (ratio 1.27) and high on 27 + 29 and 28 + 29. Those are
  refits, not the stored three-seed axes restricted to two seeds, but they hint at the held-out-29 fold.
- **These fold scores are new.** No leave-one-seed-out score of `axes3` restricted to a seed subset appears in
  `results/h27/` or `results/h21/h27-*`. `h27-interval-calibration` held `axes3` fixed on resampled pair sub-pools,
  not on seed folds.

## Were the candidates built with all of H27 visible? (checked)

- **True for the fit.** Every candidate's grouping was fit on the full three-seed pool, which was unsupervised but
  read outcomes. m03 rows standardise and project all 589 routes, then cluster the failing ones. j09 fits a hidden
  Markov model on every route's frames and groups the failing ones. m23 and m40 pool two such sources. So each
  held-out seed's routes and its pass or fail labels are inside every candidate's fit, as on H21b.
- **False for design and selection.** No recipe was designed, chosen or tuned on H27.
  - The recipes date from 2026-11-14 to 11-16: `cache_methods.py` m03 path, `j09_hmm.py`, `pool_axes.py` and the B3
    scripts.
  - `axes.sh` was committed on 2026-12-07 (6a8fc5b, d9e1764) under the H27 protocol (a101bb5), before any H27 route
    drove.
  - Later commits to `cache_methods.py` (f1f48e9, 7172487) refactor the cut loop and add j45 and j50. They do not
    change the m03 Ward path, and `axes3` is read as stored either way.
- **How this differs from H21b.** On H21b, m23 and m40 were chosen on that pool and many candidates were built with
  all three seeds visible. On H27 the only H27-dependent step is the fit itself. H27 is therefore the cleaner pool for
  this test, but the folds are still not fully held out.

## Known limits, stated before running

- **Small field.** There are 9 candidates against H21b's 46. A smaller field gives a weaker winner's curse, and the
  median sits closer to the winner. Sensitivity 2 shows how much the field size alone moves H21b.
- **Every fit saw the held-out seed.** Inflation here is therefore a lower bound, as on H21b.
- **Small pool.** One model, three seeds and 5 units, with a few failing routes per unit per seed. Single folds
  swing.
- **Seed 28 drove on A5000s** and seeds 27 and 29 on A40s. The held-out-28 fold also changes GPU type.

## Outputs

`run.py`, `test_run.py`, `results.json`, `run.log`, `report.md`, and `check.py`. `check.py` recounts the headline
numbers without importing `run.py` or `inflation.py`.
