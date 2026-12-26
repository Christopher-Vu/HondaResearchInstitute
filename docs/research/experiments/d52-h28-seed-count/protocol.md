# D52: how does H28's caption lead move as the number of seeds grows? (protocol)

**Post hoc, descriptive.** Written 2026-12-25 16:31 PT by laptop worker 20261225-162851-18294, after H28's locked read and
D46 to D51 were known, and before any D52 code or number exists. Standing backlog item 4. It is a rescore of stored groups,
not a try: no method is chosen, tuned or ranked, and the `VARIANTS.md` count does not change. **It cannot change H28's locked
`not_shown`** (protocol 7c8b2b77, result 6bbb8252), any locked secondary reading, any stored group or any bar. Dev data only;
nothing reads `gaps/sealed/` or any UniAD file. H28's and D46's files are not edited.

## Why

H28's primary number is caption minus B3-behaviour on the five-seed pool P5 (seeds 27 to 31): +0.0208 [-0.0270, 0.0618],
`not_shown`. D46 scored the subsets of P5 with one seed left out (size 4) and the single seeds (size 1). Nobody has scored the
sizes in between, or the other two rivals at any size below 5. D52 scores every non-empty subset of the five seeds (31 subsets)
to describe how the point and the interval width move with the number of seeds, and whether the five-seed point sits inside
the spread of the smaller subsets.

## Already known (read before this was written)

- `results/h28/read-s27-31.json`: on P5, caption minus B3-behaviour +0.0208 [-0.0270, 0.0618], minus B3-infraction -0.0002
  [-0.0384, 0.0361], minus m23 -0.0483 [-0.1084, 0.0215]. `order-free-s27-31.json`: top-10 caption minus B3-behaviour +0.106
  [0.033, 0.174].
- `results/h21/d46-h28-seeds-units/results.json` (23845874): with P5's groups and units, caption minus B3-behaviour without
  each seed (size 4) runs from +0.004 (without 28) to +0.026 (without 27), every interval including 0; each seed alone (size 1)
  runs from -0.009 (seed 27) to +0.041 (seed 28), every interval including 0. Every P5 unit has at least one failing slice
  route on every single seed (D46's table).
- D48 (metric and interval method), D49 (B3-infraction and m23 by unit), D50 (pairs), D51 (pairs counted once): none scores
  a subset of two or three seeds.
- **A structural fact checked before this was written, with no score computed:** restricting P5's stored groups to a subset's
  routes leaves some groups empty. B3-behaviour and B3-infraction have an emptied group among their first 10 on most subsets
  of sizes 1 to 4, and the caption row on a few single seeds. This is why the empty-group rule below is named and has a
  second column.
- **Not known:** any score on a subset of two or three seeds; any B3-infraction or m23 contrast on any subset below five seeds;
  any width-against-size figure.

## Pool, subsets, rows

**Pool.** P5 exactly as H28's `read.py` loads it, through D46's `load` (`results/h21/d46-h28-seeds-units/run.py` lines 57 to
62): `results/savio/f2d-h27/res-s27-31all`, failing routes without frames (`results/h28/mapping.json`) dropped. **Units:** the
seven `primary_units` of `read-s27-31.json`, held fixed on every subset; nothing is readmitted.

**Subset.** For each non-empty subset S of {27, 28, 29, 30, 31} (5 + 10 + 10 + 5 + 1 = 31), keep only the routes whose manifest
`seed` is in S: D46's `subset` (lines 65 to 66). Each unit's failing slice is restricted to those routes by the model
(`score_views.Model.failing_slice`). Groups are P5's stored groups, restricted to the subset's routes inside the scorer
(`results/h21/rescore-final/score_views.py` line 203, in `model_row_scores`, lines 194 to 209), which is the path D46's `lead`
(lines 74 to 80) takes through `h27.score_unit_set`. Nothing is refit.

**Empty groups, two rules.** The brief describes the rule as "empty groups dropped, first 10 distinct kept, as D46 does". D46's
code does not drop an emptied group: after restriction, `first_distinct` (`score_views.py` lines 58 to 65) keeps the first
emptied group in its place as one of the 10 distinct groups (Jaccard 0 with every unit) and skips later ones as duplicates.

- **Primary, the scorer's rule (D46's code, unchanged).** It is the only rule that can reproduce D46's committed values, which
  the gate requires.
- **Secondary, empty groups dropped.** Emptied groups are removed before `first_distinct`, so later groups move up a place; then
  the first 10 distinct are kept. Same scorer otherwise. Reported beside the primary for every subset, with the largest
  difference between the two.

**Rows.** The caption row (round 1, the locked set, `results/h28/axes-s27-31.json`; its score is the median over its 6 grouping
runs of the run's mean over units, in every draw, as locked), B3-behaviour, B3-infraction and m23 (`results/savio/f2d-h27/axes-s27-31all/`
stems `b3_behaviour`, `b3_infraction`, `m23`; m23's P5 groups are local, so m23 is included). Round 2 is not rescored.
**Contrasts:** caption minus B3-behaviour (primary, H28's locked contrast), caption minus B3-infraction and caption minus m23
(descriptive).

**Metric.** The locked rank-averaged best match over k = 1..10 (primary); top-10, the best match among the first 10 distinct
groups (secondary). Both are `model_row_scores`' own outputs.

**Interval.** On each subset: `build_pool` on that subset's routes, 2,000 draws, seed 0, resampling Fail2Drive pairs with any
`-sNN` suffix stripped (prereg A1), so a drawn pair brings all its seeds' routes in the subset; 95% percentile ends
(`score_views.contrast`). All rows of one subset share the draws, so each contrast is paired. **Width** = upper end minus lower
end. The number of pairs present in each subset is reported (a pair whose routes were all lost on the subset's seeds is absent).

## Outputs

1. **Table of all 31 subsets:** seeds, size, routes, failing routes, pairs, each row's point score, and each contrast's point,
   interval, width and word, for both metrics and both empty-group rules; the number of rows and runs with an emptied group in
   their first 10.
2. **Per-size summary** (size 1 to 5), for each contrast, metric and rule: mean point, minimum, maximum, standard deviation of the
   points, mean width, and the count of subsets whose interval is above 0, below 0 or includes 0.
3. **Width against size.** Ordinary least squares of log(mean width at size n) on log(n), n = 1 to 5 (five points, primary); the
   same fit on all 31 subsets, one point each (check). The slope b is reported beside -0.5, which is 1/sqrt(seeds); also the
   ratio of the size-5 width to the mean size-1 width, beside 1/sqrt(5) = 0.447.
4. **Plain reading against D46:** sizes 1 and 4 for caption minus B3-behaviour are D46's numbers (the gate checks this); D52 adds
   sizes 2 and 3, the other two rivals and top-10.

## Gate (before anything is reported)

The run stops, and nothing is reported, unless, under the primary rule and the rank-averaged metric:

- the five-seed subset gives caption minus B3-behaviour equal to H28's committed value (`read-s27-31.json`, +0.0208) and its
  interval ends, each within 0.0001;
- the five-seed subset gives caption minus B3-infraction and minus m23 equal to `read-s27-31.json` within 0.0001 (delta and ends);
- the five-seed top-10 caption minus B3-behaviour equals `order-free-s27-31.json` within 0.0001;
- each of the five leave-one-seed-out subsets (size 4) and each of the five single seeds (size 1) gives caption minus
  B3-behaviour equal to D46's committed `results.json` (round 1, P5 groups: delta and both ends) within 0.0001.

## How each outcome is described (fixed now)

- **Interval words**, for any contrast: *above 0* (lower end above 0), *below 0* (upper end below 0), *includes 0*. A ruler, not a
  test; no correction is made across the 31 x 3 x 2 intervals.
- **Inside the spread.** For each size n = 1 to 4, the five-seed point is *inside the spread* if min_n <= point <= max_n, else
  *above* or *below* it. Also reported: how many size-n points lie below the five-seed point.
- **Centre.** At each size, the mean point is *centred on the five-seed point* if it is within 0.01 of it; else it is *above* or
  *below* by the stated amount.
- **Width.** On the primary fit's slope b: b < -0.65 *shrinks faster than 1/sqrt(seeds)*; -0.65 <= b <= -0.35 *about
  1/sqrt(seeds)*; -0.35 < b <= -0.10 *shrinks slower than 1/sqrt(seeds)*; b > -0.10 *about flat*. The same words are given for
  the check fit; if the two words differ, both are reported and neither is preferred.
- **Rule dependence.** If any subset's interval word under the secondary empty-group rule differs from the primary's, each such
  subset is named.

All subsets, rows, metrics and rules are reported whatever they show.

## Predictions (guesses, written before any number)

The bootstrap resamples the same 100 pairs at every size, and a pair's seed copies are correlated, so the width is expected to
shrink more slowly than 1/sqrt(seeds) (*shrinks slower*, 60%; *about 1/sqrt*, 35%; other, 5%). The five-seed point is expected
to sit inside the spread at every size (80%).

## What this cannot show

- The groups were fit on all five seeds, including the routes each subset scores, so a small subset is scored with groups it
  helped fit and that also saw routes it does not hold. A subset score is not the score a pool of that size would get with its
  own groups (D46's ladder showed the difference can be large on seeds 30 + 31).
- The 31 subsets overlap and share the same pairs, so they are not independent; the per-size spread is not a sampling
  distribution, and the fits have no valid interval.
- Within a size the subsets differ in GPU type and lost routes (seed 30 lost 8, seed 31 lost 18), so width and seed count are
  not separated from them.
- Only SimLingo; the test pools and the other models are not covered.

## Cost and files

Laptop CPU only, estimated under 5 minutes (cap 30). Code `results/h21/d52-h28-seed-count/run.py`, output `results.json`,
report `report.md`, test `tests/test_d52_h28_seed_count.py` (the gate and one subset by hand).
