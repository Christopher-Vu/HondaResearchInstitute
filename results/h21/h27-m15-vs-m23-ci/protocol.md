# Is m15-source's lead over m23 on the three-seed H27 pool more than resampling noise? (protocol)

**Post hoc, descriptive.** Written 2026-12-14 by laptop worker 20261214-194500-d23 (robustness analysis D23,
backlog item 4, H27 side) and committed before `run.py` exists or any number it governs is computed. It rescores
stored axes only: nothing is refit, no method is scored that was not already stored, and nothing is chosen or tuned.
H27's locked reading stays `no_conclusion` (`results/h27/report.md`), and this selects no method. Dev data only;
nothing reads `gaps/sealed/` or any UniAD file.

## Question

D21 (`results/h21/h27-m15-vs-m23/`) found that m15-source scores 0.262 and m23 0.234 on the full three-seed H27
pool, a lead G of +0.027, and split it into dropped axes +0.010, delay +0.034 and route-L8 −0.017. Its stated limit
is that the lead is only 0.007 above the 0.02 bar and has no interval. This puts a pair-bootstrap interval on G and
on each of its three parts. It tells a reader whether "m15-source scores above m23 on H27" survives resampling the
Fail2Drive pairs, and whether "most of it is delay" does.

## Data (as D21, unchanged)

- **Pool:** `results/savio/f2d-h27/res3/manifest.json` and `routes.jsonl` (589 routes, 188 failing, 100 pairs),
  loaded by `score_views.load_model`.
- **Axes:** `results/h27/axes3/m15-source.json`, `route-L8.json` and `m23.json`, as stored. (The H27 axes live
  under `results/h27/axes3/`; `results/savio/f2d-h27/` holds the pools.) No other axis file.
- **Units:** the five primary units of `read3.json`: BadParking, CustomObstacles, FullyBlocked, PedestriansOnRoad,
  RightConstruction. Fixed; not re-admitted per draw.
- **Views:** D21's four views on the full pool (S_src, S_kept, S_slots, S_m23), built by importing D21's `run.py`
  (`replay`, `restrict`, `views`). G = S_src − S_m23; dropped = S_src − S_kept; delay = S_kept − S_slots;
  route-L8 = S_slots − S_m23. Metric: rank-averaged best match (the H27 read's metric), unweighted mean over the
  five units. Top-10 is reported beside it, descriptively, and never read.

## Bootstrap (fixed now)

`score_views.py` conventions, as the H27 reports use them (`score_views.build_pool`):

- 2,000 draws, `numpy.random.default_rng(0)`. Each draw resamples the 100 pairs with replacement; the pair is the
  manifest `pair` with any `-sNN` suffix stripped (`score_views.pair_key`), so a pair brings all its routes from all
  three seeds. A route's weight is the number of times its pair was drawn. Draw 0 is all weights 1 (the point).
- Jaccard is weighted by route weight (`score_views.weighted_jaccard`); empty union gives 0. Axes, unit failing
  slices and axis order are fixed: a route of weight 0 stays in its axis and counts nothing; no axis is dropped or
  deduplicated per draw. A unit whose failing routes all draw weight 0 scores 0 in every view, so it adds 0 to G.
- In each draw the four views are scored on the same weights, so G and the three terms are paired and still sum to
  G exactly.
- Interval: 95% percentile interval over draws 1..2,000, for G and for each term (row level), and per unit
  (descriptive).

## Reading rule (fixed before any number)

1. **Lead.** On bootstrap seed 0: "shown" if G's interval lies wholly above 0; "reversed" if wholly below 0;
   otherwise "not shown".
2. **Terms.** Each of dropped, delay and route-L8 is labelled the same way ("above 0", "below 0", "includes 0").
   "Delay is shown" only if the delay interval lies wholly above 0.
3. **Stability.** The whole computation is repeated with `default_rng(1)`. The answer is **clear** only if rules 1
   and 2 give the same labels on both bootstrap seeds. Seed 0's numbers are the reported ones.
4. **Findings.** Only if the answer is clear, one sentence goes into `research/findings.md` item 2, after D21's
   sentence, stating the lead label with its interval and the delay label. If it is not clear, findings is not
   touched.

Descriptive only, never read: the share of draws with G above the 0.02 bar; the share of draws in which delay is
the largest of the three terms; per-unit intervals; top-10 intervals.

## Gates, before any output is written

- Draw 0 reproduces D21 exactly: every per-unit and row value of S_src, S_kept, S_slots, S_m23, G and the three
  terms, on both metrics, equals `results/h21/h27-m15-vs-m23/results.json` (`full_pool`) to 1e-12.
- Restricting to the full pool is a no-op: D21's restricted m15-source and m23 views equal the stored files' first
  10 distinct axes.
- In every draw the three terms sum to G to 1e-12.
- `check.py` regenerates the pair weights from the same recipe in plain numpy, recounts the point and the first 50
  draws' row G and terms with plain Python loops (no import of `run.py`, `score_views`, `inflation` or D21's code),
  and must match to 1e-12.
- `test_run.py` checks the weighted scorer on toy inputs: weights of 1 equal the unweighted scorer, a weight of 2
  equals duplicating the route, and terms sum to G.

## What was seen before this file (disclosure)

- All of D21's report and its point values (above), including that PedestriansOnRoad carries 55% of G and that
  delay leads on each single seed (G +0.032, +0.028, +0.031).
- From `read3.json`, m23 minus B3-behaviour on H27: +0.085 [−0.041, 0.157]. That interval compares two unrelated
  rows, so its width is not a guide to this paired contrast, whose rows share most axes.
- No interval of G or of any term has been computed or seen.

## Known limits

- One model, one pool of 100 pairs; the five units hold 6 to 27 failing routes, so one pair can move a unit.
- Axes were fit on this full pool and are held fixed, so the interval covers route resampling only, not refitting
  the groupings. It is narrower than a refit interval would be.
- The percentile interval at 2,000 draws carries Monte Carlo error; rule 3 guards the labels against it.
- Whatever the labels, this does not make m15-source the better method: it was never selected on H27, and nothing
  here selects it.
