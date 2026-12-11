# Do the j40-j77 pools lose to m23 because small route-L8 axes are displaced? (report)

**Answer: no (NOT SUPPORTED on both scores).** The j rows' shared deficit to m23 is not shown to differ from zero, and
it does not come from route-L8 at all. Almost all of it is the PedestriansOnRoad unit. m23's 0.444 there comes from a
4-route axis of m15's own source. No route-L8 axis reaches more than 0.068 on that unit, so no order of route-L8's
axes can bring it back. The cause is not identified: the protocol's "source content" statement needs an interval
that does not hold.

Post hoc, exploratory, descriptive (standing backlog item 4). The protocol was committed before any code
(`protocol.md`, d8603e2, cherry-picked here as 3403569); `run.py`, tests and results in 0c50bde; the independent
recount in c95712d. This is a rescore of stored axes only. No axis was refit and no row was added, so VARIANTS.md's
count does not change. Only the H21b pool was read: not H27, `gaps/sealed/` or UniAD data. SimLingo outcomes on H21b
were read many times before this check, so every number here is in-sample.

**Scope.** The locked scope is m23 plus the 37 rows of families j40-j77 (35 "source-first" rows, called R, plus j40
and j41). The j78-j79 and j83-j85 rows landed after the protocol was committed. VARIANTS.md now counts 283 tries,
not the 279 that the protocol cites. The scope stays j40-j77 as locked.

## Gate (measured)

All four parts passed before anything was written (`run.log`):

1. Re-pooling each row's source and route-L8 in its stored order gives exactly the stored axes for all 38 rows.
   Only j40 and j41 are stored with route-L8 first.
2. `pool_axes.py`, run as a subprocess for each row's reversed order, writes the same axes as `run.py`.
3. `stored` reproduces every recorded top-10 and rank-averaged number (`report-<row>.json`,
   `rankavg-<row>-vs-m23.json`), including the j rows' rank-averaged minus-m23 intervals. The largest difference is
   1.1e-16 (limit 1e-9).
4. All 600 manifest pairs, with the `-sNN` suffix stripped, equal `results/h21/j18/manifest-pair-fixed.json`. Every
   route-L8 copy is byte-identical to `results/h21/h21b/axes/route-L8.json`; j74 has no copy, as the protocol says.

`check.py` recounts, in plain Python, every point score (38 rows x 5 ablations x 2 metrics, mean and per unit) from
the axis files. It also recounts G, D, F, U1, C, the carrier loss, the source contrast and both readings. All match
(`check.log`).

## The reading (measured; 95% pair-bootstrap intervals, 2,000 draws)

| quantity over R (35 rows) | top-10 | rank-averaged |
|---|---|---|
| deficit G (m23 minus row) | +0.086 [-0.037, 0.219] | +0.084 [-0.005, 0.203] |
| recovery D, route-L8 first | -0.003 [-0.009, 0.010]; F = -0.03 | +0.013 [-0.003, 0.029]; F = 0.15 |
| recovery D, uncapped (top-20) | +0.029 [0.006, 0.091]; F = 0.34 | not used |
| deciding unit U1 | PedestriansOnRoad (deficit 0.263; CustomObstacles -0.004, Wall 0.000) | PedestriansOnRoad (0.204) |
| carrier set C | empty | empty |
| carrier loss | not counted (C empty) | not counted |
| source contrast on U1 | +0.176 [-0.198, 0.485] | +0.192 [-0.083, 0.520] |
| conditions 1-4 | none hold | none hold |
| reading | **NOT SUPPORTED** | **NOT SUPPORTED** |
| cause | not identified | not identified |

Both readings are NOT SUPPORTED for the same reason: G's interval reaches below 0, so the 35 rows do not share a
deficit that the pair bootstrap can tell from zero. The second NOT SUPPORTED route (largest recovered fraction under
0.25) does not apply on top-10, where F for the uncapped pool is 0.34. The two readings agree, so the protocol allows
one bullet in `research/findings.md`, and it was added.

**Cause.** The protocol names "source content" only if three things hold. C is empty (it holds). Every axis that
reaches m23's best PedestriansOnRoad match comes from the source (it holds: one axis, m15-source rank 7, 4 routes).
The source contrast's interval lies wholly above 0 (it fails: [-0.198, 0.485]). So the report says the cause is not
identified.

## What the measurements show (descriptive)

- **route-L8 cannot carry PedestriansOnRoad.** Its best Jaccard with that unit is 0.068 (the 38-route axis). Its four
  small axes (8, 12, 5 and 3 routes) score 0 on it. route-L8 alone scores 0.269 on top-10, which is -0.125
  [-0.301, 0.025] against m23.
- **The small route-L8 axes are mostly not displaced.** Over the 35 R rows' uncapped pools (140 small-axis slots),
  84 are kept in the top 10, 56 are pushed to ranks 11-20 and none are dropped. The 8-route and 12-route axes are
  kept in every row. The 12-route axis is m23's Wall match (0.529), and Wall's deficit is exactly 0.
- **The displacement that does happen runs the other way.** In 15 of the 17 R rows whose PedestriansOnRoad match
  rises in the uncapped pool, the new best axis is from the row's own source, at pool rank 11-17. route-L8's axes
  pushed it past rank 10. In the other 2 rows (j73 and j75), it is a route-L8 axis at rank 11 that reaches only 0.068.
  Over R, the mean PedestriansOnRoad match is 0.181 stored, 0.268 uncapped and 0.268 for the source alone; m23 has 0.444.
- **m23 has the same weakness.** With route-L8 first, m15's 4-route axis moves from pool rank 9 to rank 11. m23's
  top-10 then falls by 0.037 [-0.145, 0.000], because PedestriansOnRoad drops from 0.444 to 0.333. m23's own
  uncapped gain is 0.000 [0.000, 0.065] (the yardstick).
- **Why route-L8 first changes so little.** `pool_axes.py` takes axes from the two sources in turn. So a capped pool
  holds about the first five axes of each source in either order. The order decides only which source's axis sits
  at the cap boundary and which one survives a near-duplicate drop. Top-10 changed in just 4 of the 35 R rows.
- **Per row.** On top-10, 31 of the 35 R rows sit below m23 at the point. Four sit above: j51, j53 and j68 at +0.037,
  and j70 at +0.006. No row's top-10 interval against m23 lies wholly below 0. On rank-averaged, 11 rows' intervals
  do (j49, j54, j57, j58, j59, j61, j64, j69, j71, j73, j74).

## j40 and j41 (descriptive; in no condition)

Both were built independently with route-L8 first, and both sit below m23. On top-10 each scores 0.269, which is
-0.125 against m23 ([-0.308, 0.008] for j40, [-0.304, 0.013] for j41). On rank-averaged the gaps are -0.087
[-0.227, 0.011] and -0.092 [-0.236, 0.016]. Their stored PedestriansOnRoad match is route-L8's 0.068. Reversing them
to source first does not help (top-10 0.267 and 0.265). Uncapped, j41 reaches 0.417 on PedestriansOnRoad through its
own source's axis past rank 10, the same pattern as the R rows. So a route-L8-first pool built by another worker did
not avoid the deficit.

## Limits

- Post hoc: the hypothesis was formed after these rows' scores were read. Every row is in-sample on H21b, which 283
  tries have now read.
- The 37 j rows are not independent: they all share route-L8, and rows in one family are near-copies. The bootstrap
  resamples routes, not rows, so the intervals over R say nothing about which rows were built.
- PedestriansOnRoad has 9 failing routes, so a few routes move it by large steps. A 4-route axis is a coarse carrier.
- `uncapped` gives a row 20 axes, so part of any top-20 gain comes from having more axes, not from undoing
  displacement.
- The "displacement runs the other way" observation is descriptive and was not part of the pre-set rule. It is not a
  tested claim.
- SimLingo on H21b only. Nothing here says how any ablation would score on H27.

## Files and commands

`protocol.md` (locked, unchanged), `run.py`, `test_run.py`, `displacement.json` (every row: best-match axes,
route-L8 fates, five ablations with intervals; the summary and the readings), `run.log`, `check.py`, `check.log`.

```bash
export PATH=/opt/miniconda3/bin:$PATH PYTHONPATH=src
python results/h21/small-axis-displacement/run.py > results/h21/small-axis-displacement/run.log      # 16 s
python results/h21/small-axis-displacement/check.py > results/h21/small-axis-displacement/check.log
python -m pytest -q results/h21/small-axis-displacement/test_run.py                                  # 7 passed
```
