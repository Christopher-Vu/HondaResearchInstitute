# Does m15-source's lead over m23 on H27 survive refitting the groupings on each resample? (protocol)

**Post hoc, descriptive.** Written 2026-12-14 by laptop worker 20261214-221500-d25 (robustness analysis D25,
backlog item 4, H27 side) and committed before `run.py` exists or any number it governs is computed. It reruns three
fixed recipes on resamples of the H27 three-seed pool. No setting is changed, nothing is tuned and nothing is chosen.
H27's locked reading stays `no_conclusion` (`results/h27/report.md`), and this selects no method. Dev data only;
nothing reads `gaps/sealed/` or any UniAD file.

## Question

D23 (`results/h21/h27-m15-vs-m23-ci/`, protocol aade95c) put a pair-bootstrap interval on m15-source's lead over m23
(G = +0.027) and on its three parts, with the stored axes held fixed. Its stated limit is that the groupings were
not refit on each resample, so its interval covers route resampling only. This repeats D23 with the three recipes
(m15-source, route-L8 and m23) refit on every resample. It tells a reader whether D23's labels ("lead not shown",
"delay shown") also hold when the grouping step is part of what is resampled.

## Feasibility (checked before this file; the reason this protocol exists)

The recipes are in the repo and their inputs are local:

- m15-source: `cache_methods.py results/savio/f2d-h27/pooled3/cache-w50.npz --method m03 --site driving_queries
  --layer 8 --summary window --dims 32 --keep 16 --seed 0 --cluster ward --cuts 2 3 5` (settings as stored in
  `results/h27/axes3/m15-source.json`).
- route-L8: the same on `pooled3/cache.npz` with `--summary route` (settings as stored in `route-L8.json`).
- m23: `pool_axes.py --source m15-source.json --source route-L8.json` (round robin, skip Jaccard >= 0.8, stop at 10;
  sources as stored in `m23.json`).

Rerun on the full pool (589 routes), each output equals the stored file exactly: the same axes, in the same order,
with the same route lists and names. The two caches hold the same 589 route ids in the same order. One fit of both
recipes takes about 0.02 s on this laptop (measured on six resamples, timing only; no score was computed).

## Data

- **Pool and units:** as D21 and D23. `results/savio/f2d-h27/res3/manifest.json` and `routes.jsonl` (589 routes, 100
  pairs), loaded by `score_views.load_model`. The five primary units of `read3.json` (BadParking, CustomObstacles,
  FullyBlocked, PedestriansOnRoad, RightConstruction), fixed and not re-admitted per draw.
- **Features:** `pooled3/cache-w50.npz` and `pooled3/cache.npz`, `driving_queries`, layer 8 only, read once.

## Bootstrap (fixed now)

- **Resamples:** `score_views.build_pool({"h27": model}, 2000, seed)` with bootstrap seeds 0 and 1, exactly as D23.
  So the draws are D23's draws: the same pair counts, draw for draw. The pair is the manifest `pair` with any `-sNN`
  suffix stripped, so a pair brings all its routes from all three seeds. Draw 0 is all weights 1 (the point).
- **Number of draws:** 2,000 per bootstrap seed, as D23. At about 0.02 s per refit of both recipes plus scoring, the
  4,000 draws are expected to take minutes on the laptop (estimate, not yet measured end to end).
- **Refit in each draw:** each cache row is repeated as many times as its pair was drawn, in cache order
  (`numpy.repeat`); rows of weight 0 are left out. On these rows the two recipes run exactly as `cache_methods.py`
  runs them, through its own functions (`activations`, `embed`, `standardise`, `axes_from`): standardise the layer
  block over the drawn rows, PCA to 32 dimensions (random_state 0) fitted on the drawn rows, standardise, Ward on the
  drawn failing rows, cuts 2, 3, 5 with amendment A2's continuation, first 10 axes. Copies of one route are
  identical rows; an axis is the set of route ids its rows carry, so a route appears in an axis once. m23 is then
  D21's `replay` of `pool_axes.py`'s round robin on the two refit sources (D21 showed the replay equals
  `pool_axes.py` on the stored axes).
- **Scoring in each draw:** D21's views (`restrict` to the pool, then `views`: S_src, S_kept, S_slots, S_m23) built
  from that draw's refit axes, scored on that draw's route weights with `score_views.run_unit_scores` (weighted
  Jaccard, empty union gives 0), exactly as D23 scores its fixed views. G = S_src − S_m23; dropped = S_src − S_kept;
  delay = S_kept − S_slots; route-L8 = S_slots − S_m23. They sum to G in every draw. Metric: rank-averaged best
  match, unweighted mean over the five units. Top-10 is reported beside it, descriptively, and never read. A unit
  whose failing routes all draw weight 0 scores 0 in every view.
- **Interval:** 95% percentile interval over draws 1..2,000, for G and each term (row level) and per unit
  (descriptive).

## Reading rule (fixed before any number; D23's rule)

1. **Lead.** On bootstrap seed 0: "shown" if G's interval lies wholly above 0; "reversed" if wholly below 0;
   otherwise "not shown".
2. **Terms.** Each of dropped, delay and route-L8 is labelled the same way ("above 0", "below 0", "includes 0").
   "Delay is shown" only if the delay interval lies wholly above 0.
3. **Stability.** The whole computation is repeated on bootstrap seed 1. The answer is **clear** only if rules 1 and
   2 give the same labels on both seeds. Seed 0's numbers are the reported ones.
4. **Against D23.** The report puts each refit interval beside D23's fixed-axes interval on the same draws and says,
   per row, whether the label is the same. This is a statement of fact, not a further test.
5. **Findings.** Only if the answer is clear, one sentence goes into `research/findings.md` item 2, after D23's
   sentence, stating the refit lead label with its interval and the refit delay label. If it is not clear, findings
   is not touched.

Descriptive only, never read: the share of draws with G above 0 and above the 0.02 bar; the share of draws in which
delay is the largest term; per-unit intervals; top-10 intervals; the ratio of the refit interval's width to D23's;
the per-draw difference between refit G and D23's fixed-axes G on the same draw; how often the refit m15-source
and m23 equal the stored ones restricted to the drawn routes.

## Gates, before any output is written

- Draw 0 refit gives the stored `m15-source.json`, `route-L8.json` and `m23.json` axes exactly (route lists, in
  order).
- Draw 0 reproduces D21 exactly: every per-unit and row value of S_src, S_kept, S_slots, S_m23, G and the three
  terms, on both metrics, equals `results/h21/h27-m15-vs-m23/results.json` (`full_pool`) to 1e-12.
- The cache's failing flags equal the pool's, and the cache route ids equal the pool's ids as a set.
- In every draw the three terms sum to G to 1e-12.
- `check.py` regenerates the pair weights in plain numpy, refits both recipes for the first 50 draws of seed 0 with
  its own code (sklearn PCA and scipy Ward called directly; no import of `run.py`, `cache_methods.py`,
  `pool_axes.py`, `score_views`, `inflation` or D21's code), replays the round robin and scores with plain Python
  loops, and must match `run.py`'s row G and terms to 1e-12.
- `test_run.py` checks on toy inputs: the refit with all weights 1 equals `cache_methods.py`'s own output; a route
  drawn twice appears once in its axis and never splits from its copy; and the terms sum to G.

## What was seen before this file (disclosure)

- All of D21's and D23's reports. In particular D23's fixed-axes intervals on seed 0: G +0.027 [−0.012, +0.056]
  ("not shown"), dropped +0.010 [−0.003, +0.036], delay +0.034 [+0.014, +0.059] ("shown"), route-L8 −0.017
  [−0.056, −0.004]; and its expectation that a refit interval would be wider (not measured).
- That the three recipes rerun on the full pool reproduce the stored axes, and the time of six refits. No refit
  score, interval or axis comparison on any resample has been computed or seen.

## Known limits

- One model, one pool of 100 pairs; the units hold 6 to 27 failing routes, so one pair can move a unit.
- A pair drawn twice puts identical rows into the standardisation, the PCA and the Ward tree. That is the usual
  nonparametric bootstrap, but Ward merges the copies first, so a drawn-twice pair acts as a tight small cluster.
  The refit interval is the interval of this procedure, not of fitting on fresh pairs.
- The units and the scoring rule are held fixed; only the groupings are refit.
- Whatever the labels, this does not make m15-source the better method: it was never selected on H27, and nothing
  here selects it.
