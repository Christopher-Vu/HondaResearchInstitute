# D53: is H28's caption lead carried by one grouping run? (protocol)

**Post hoc, descriptive.** Written 2026-12-25 PT by laptop worker 20261225-213126-11835, after H28's locked read and D46 to D52
were known, and before any D53 code or number exists. Standing backlog item 4. It is a rescore of stored groups, not a try: no
method is chosen, tuned or ranked, and the `VARIANTS.md` count does not change. **It cannot change H28's locked `not_shown`**
(protocol 7c8b2b77, result 6bbb8252), any locked secondary reading, any stored group or any bar. Dev data only; nothing reads
`gaps/sealed/` or any UniAD file. H28's, D46's, D48's and D52's files are not edited.

## Why

H28's caption row is the median over its six caption grouping runs: in every pair draw, each run's mean over the units is taken,
and the row's score is the median of those six numbers. Its primary number on the five-seed pool P5 (seeds 27 to 31) is caption
minus B3-behaviour, +0.0208 [-0.0270, 0.0618], `not_shown`. Nobody has scored each run's own lead with an interval, or asked how
the median-of-runs lead moves when fewer runs are used. D53 does both, to say how wide the run-to-run spread is against the
interval, and whether the locked lead rests on one run.

## Already known (read before this was written)

- `results/h28/read-s27-31.json`: on P5, caption minus B3-behaviour +0.0208 [-0.0270, 0.0618], minus B3-infraction -0.0002
  [-0.0384, 0.0361], minus m23 -0.0483 [-0.1084, 0.0215]. `order-free-s27-31.json`: top-10 caption minus B3-behaviour +0.106
  [0.033, 0.174].
- D52 (`results/h21/d52-h28-seed-count/report.md`): on single seeds, with P5's groups, caption minus B3-behaviour runs from -0.0088
  to +0.0406 (SD 0.0198, mean width 0.1244); the five-seed width is 0.0888.
- D47 (`results/h21/d47-customobstacles-share/report.md`): on P5 round 1 the two middle runs at the point, by run mean over units,
  are runs 2 and 5; each run's score on CustomObstacles alone is 0.333 to 0.376. Code audit r41: the closest gap between two run
  means at the point is 0.0002. D48: in four of the six runs the best matches for Animals and PedestriansOnRoad sit in groups 6 to
  10. H28's report: runs 4 and 5 put people and animals in one group.
- **Structure, read from the file with no score computed:** runs 0 to 4 hold 10 groups each and run 5 holds 9.
- **Not known:** any run's own contrast against any rival over all seven units, with or without an interval; any score of a
  subset of two to five runs.

## Pool, runs, rows

**Pool.** P5 exactly as H28's `read.py` loads it, through D52's `load_pool` (`results/h21/d52-h28-seed-count/run.py` lines 49 to
55), which calls D46's `load` (`results/h21/d46-h28-seeds-units/run.py` lines 57 to 62): `results/savio/f2d-h27/res-s27-31all`,
failing routes without frames (`results/h28/mapping.json`) dropped. **Units:** the seven `primary_units` of `read-s27-31.json`.

**Runs.** The six round-1 grouping runs in `results/h28/axes-s27-31.json` (key `H25_caption_cluster`, entries with `run` 0 to 5,
in file order), the locked set. A run is named by its `run` field. Round 2 (`results/h28/round2/axes-s27-31.json`) is not
rescored.

**Run subsets.** Every non-empty subset R of the six runs: 6 + 15 + 20 + 15 + 6 + 1 = 63. The caption row's score for R, in every
draw, is the median over the runs in R of each run's mean over the seven units. This is the locked rule at
`results/h21/rescore-final/score_views.py` line 206, `np.median(stacked.mean(axis=1), axis=0)`, applied to the runs of R only.
**Even sizes:** `numpy.median` takes the mean of the two middle values, so size 2 is the mean of the two runs, size 4 the mean of
the second and third, and size 6 the mean of the third and fourth. The median is taken per draw, so the middle runs can differ
between draws. A subset of one run is that run's own score. Groups are used as stored; nothing is refit or dropped.

The per-run arrays come from D48's `unit_scores` (`results/h21/d48-h28-metric-interval/run.py` lines 54 to 68), shape (runs,
units, draws), and a subset's score from D48's `row_score` (lines 71 to 73) on the runs of R.

**Rows.** B3-behaviour, B3-infraction and m23 with their P5 groups (`results/savio/f2d-h27/axes-s27-31all/`, stems
`b3_behaviour`, `b3_infraction`, `m23`, one run each). m23's P5 groups are local, so m23 is included. **Contrasts:** caption(R)
minus B3-behaviour (primary, H28's locked contrast), minus B3-infraction and minus m23 (descriptive).

**Metric.** The locked rank-averaged best match over k = 1..10 (primary); top-10, the best match among the first 10 distinct
groups (secondary).

**Interval.** One `build_pool` on P5: 2,000 draws, seed 0, resampling Fail2Drive pairs with any `-sNN` suffix stripped (prereg
A1); 95% percentile ends (`score_views.contrast`, through D52's `contrast`, lines 72 to 74, which adds width and word). These are
H28's own draws. All 63 subsets and all rows share them, so every contrast, and every difference between subsets, is paired.
**Width** = upper end minus lower end.

## Outputs

1. **Per-run table.** For each run 0 to 5: its number of groups; its caption score on both metrics; for each contrast, its point,
   interval, width and word; and its place (1 = highest) among the six run points of the primary contrast.
2. **Run-to-run spread against the interval width,** for each contrast and metric: the range D (largest minus smallest of the six
   single-run points) and the standard deviation s (ddof 0) of those points; the six-run interval width W6; the mean single-run
   width W1; the ratio q = D / W6 with its word; and, as a number only, s divided by the standard deviation of the six-run
   contrast over the 2,000 draws.
3. **Every run subset,** with its size, point, interval, width and word, for each contrast and metric.
4. **Per-size summary** (size 1 to 6), for each contrast and metric: number of subsets, mean point, minimum, maximum, range,
   standard deviation, mean width, width range, and the counts above 0, below 0 and including 0; for sizes 1 to 5 the words
   *inside the spread* and *centred* below.
5. **Leave one run out.** The six size-5 subsets: for each run i, L_i, the point without run i, and its change from the six-run
   point L; and the *carried* word below.
6. **Plain reading against D52:** the run-to-run spread on P5 beside D52's seed-to-seed spread (single seeds) and widths, read
   from D52's committed `results.json` (not recomputed).

## Gate (before anything is reported)

The run stops, and nothing is reported but the failure, unless:

- the six-run subset gives caption minus B3-behaviour equal to H28's committed +0.0208 [-0.0270, 0.0618]
  (`read-s27-31.json`, delta and both ends), each within 0.0001;
- the six-run subset gives caption minus B3-infraction and minus m23 equal to `read-s27-31.json` within 0.0001 (delta and ends);
- the six-run top-10 caption minus B3-behaviour equals `order-free-s27-31.json` within 0.0001;
- D48's `row_score` on all six runs equals `score_views.model_row_scores`' own `score` in every draw, within 1e-12, on both
  metrics.

## How each outcome is described (fixed now)

- **Interval words**, for any contrast: *above 0* (lower end above 0), *below 0* (upper end below 0), *includes 0*. A ruler, not a
  test; no correction is made across the 63 x 3 x 2 intervals.
- **Spread against width.** q = D / W6. q < 0.25: *small against the interval*; 0.25 <= q < 1: *a sizeable part of the interval*;
  q >= 1: *as wide as the interval or wider*.
- **Carried by one run.** Applied to each contrast and metric whose six-run point L is above 0; where L <= 0 only the numbers are
  given. *Carried by one run* if some L_i <= 0; *leans on one run* if every L_i > 0 but some |L_i - L| > L / 2 (for the primary,
  0.0104); *not carried by one run* otherwise. The primary contrast's word is the answer to the question; the other cells are
  description. Arithmetic known before any number: at the point, removing a run from the lower three leaves the original fourth
  value as the median of five, and removing one from the upper three leaves the third, so every L_i is the third or fourth of the
  six sorted run points, and |L_i - L| is half the gap between the two middle runs.
- **Inside the spread.** For each size k = 1 to 5, the six-run point is *inside the spread* if min_k <= L <= max_k, else *above*
  or *below* it. Also reported: how many size-k points lie below L.
- **Centre.** At each size, the mean point is *centred on the six-run point* if it is within 0.01 of L; else *above* or *below* by
  the stated amount.

All runs, subsets, rows and metrics are reported whatever they show.

## Predictions (guesses, written before any number)

The median of six is robust to one run, so the primary is expected to read *not carried by one run* (85%; *leans on one run*
10%; *carried* 5%). The spread is expected to be *a sizeable part of the interval* (55%; *small* 35%; *as wide or wider* 10%).
Every single-run interval of caption minus B3-behaviour is expected to include 0 (70%).

## What this cannot show

- The six runs group one set of descriptions, each with its own fixed order of the descriptions (`agents.py`'s `order`). Their
  spread says nothing about a second set of descriptions (round 2, not rescored here) or another describing model.
- Six runs are few, and the 63 subsets overlap, so the spread at one size is not a sampling distribution of grouping noise, and
  no interval is put on D or q.
- The pair-bootstrap interval holds the groups fixed; it does not cover regrouping. The run-to-run spread is the only view here
  of that variation, and it is a description, not an interval.
- Only SimLingo and P5; the test pools, the other models and the secondary pools are not covered.

## Cost and files

Laptop CPU only, estimated under 2 minutes (cap 30). Code `results/h21/d53-h28-run-count/run.py`, output `results.json`,
report `report.md`, test `tests/test_d53_h28_run_count.py` (the gate, and one single run's point scores by hand on plain sets).
