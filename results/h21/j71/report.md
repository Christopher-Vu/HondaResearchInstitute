# j71-j73: temporal motifs of failing routes (exploratory, dev, H21b only)

Laptop workers 20261210-002840-32281 (recipe, j71, j72, j73's row) and 20261210-053645-26593 (j73's score, stop,
this report), 2026-12-10. **No lead.** Neither scored row's rank-averaged difference from m23 has its 95% interval
above zero: j71 −0.120 [−0.267, −0.002] and j73 −0.123 [−0.264, −0.002] (both measured, both wholly below zero). So
there is no `heldout-protocol.md`. The family stopped after 2 of its 5 tries under its stop rule. H21b has now been
read by 275 tries, so nothing here is a result. H27 was not read.

## Which family, and why

Every earlier family summarises a route as one point (a window mean) or compares whole trajectories (DTW j53-j55,
path signatures j62-j64, frame clouds j51-j52). None looks for a short stretch of frames that recurs across several
failing routes. `grep -i` in `VARIANTS.md` for motif, shapelet, matrix profile, subsequence and sliding window found
no row. A temporal motif is such a stretch: a short window of activations whose shape is repeated, anywhere in the
run-up, by several failing routes and by few passing ones.

## Method

The script is `docs/research/experiments/f2d-dev-simlingo/j71_motifs.py`; tests are in `tests/test_j71_motifs.py`
(5 pass; a 10-frame shape planted in 6 of 20 failing random-walk routes is the first axis in 10 of 10 draws). Each
route is its sequence of valid L8 `driving_queries` frames (21 to 50 frames, 0.25 s apart), scaled by one
root-mean-square and projected with unwhitened PCA 16 fitted on all frames of all 593 routes. Each route is cut into
windows (stride 2), and each window is z-normalised: every dimension minus its window mean, then the whole window
divided by one root-mean-square. A route's distance to a window is the distance to its nearest window. For a failing
window, d_fail is the 3rd smallest of these over the other failing routes and d_pass the 3rd smallest over passing
routes. The radius is the median d_fail. A window's axis is its route plus every failing route within the radius.
Windows are ranked by d_pass / d_fail (a contrast that reads pass/fail), and the first 10 distinct motifs are the
axes. Each source is pooled round-robin with whole-route L8, the source first, so each try is m23 with one change, its
source. The recipe was committed (`191d40b`) before any H21b output was seen.

- **j71**: 10-frame windows (2.5 s).
- **j72**: j71 plus an exclusion zone in time (a window overlapping a kept motif window on the same route is
  skipped). This borrows the trivial-match exclusion zone of motif search (Patel et al. 2002; the matrix profile,
  Yeh et al. 2016; records verified 2026-12-20, cite audit r27). j72's zone is a whole window either side of the kept
  window and covers only that window's own route; STUMPY's default zone is a quarter window around every match. Not scored: its pool matched j71's at 1.00 for 9 axes and 0.88 for one, so a score would repeat j71's.
  The exclusion zone stayed in the recipe; the count did not move.
- **j73**: j72 with 20-frame windows (5 s).

## Label-free checks before each score (measured)

| id | windows failing / passing | radius (median d_pass) | source sizes | no axis / two or more | stability: stride 1 / 80% subsamples, median | Spearman with route-mean distance, all / covered (Ward 0.59) | with Ward's co-membership | best-match Jaccard to m15's axes | m23's axes matched in the pool at |
|---|---|---|---|---|---|---|---|---|---|
| j71 | 3,461 / 8,799 | 9.78 (9.44) | 37, 32, 6, 8, 42, 14, 11, 4, 9, 10 | 88 / 47 | 0.58 / 0.75 | −0.23 / 0.01 | −0.07 | 0.03 to 0.44 | 0.95, 0.25, 1.00, 0.07, 1.00, 1.00, 0.44, 0.51, 0.03, 0.62 |
| j73 | 2,591 / 6,704 | 16.16 (16.30) | 32, 21, 13, 5, 19, 14, 31, 14, 18, 11 | 85 / 44 | 0.73 / 0.61 | −0.21 / 0.31 | 0.05 | 0.04 to 0.56 | 0.95, 0.25, 1.00, 0.07, 1.00, 1.00, 0.56, 0.40, 0.03, 0.62 |

In both, passing routes sit about as close to a typical failing window as other failing routes do (median d_pass
against the radius). Neither source holds any of m15's 7-, 8-, 4- or 3-route groups (best-match Jaccard 0.00 to
0.02). j73's source matched to j71's at 0.21 to 0.80, so the longer window gave a partly different grouping. j71's
motifs mostly end 30 to 40 frames before the last frame (early in the run-up); j73's end 0 to 30 frames before it.
This session re-ran j71's and j73's label-free output from the committed recipe and got the committed numbers.

## Scores (measured, H21b, 593 routes, 174 failing)

Scoring is as in `results/h21/j69/commands.sh`: pair manifest with the `-sNN` suffix stripped, 2,000 pair
replicates. Brackets are 95% intervals; p is one-sided. Rank-averaged is the best match within the first k axes,
averaged over k = 1 to 10; top-10 is the k = 10 term.

| id | top-10 (CustomObstacles / Wall / PedestriansOnRoad) | minus B3-behaviour | minus m23 | minus B3-infraction | rank-averaged, minus B3-behaviour / minus m23 | methods tried |
|---|---|---|---|---|---|---|
| j71 | 0.270 (0.210 / 0.529 / 0.070); chance 0.126 | +0.117 [−0.021, +0.278], p 0.057 | −0.125 [−0.314, +0.004], p 0.959 | −0.017 [−0.176, +0.159], p 0.555 | 0.169: +0.053 [−0.004, +0.128] / −0.120 [−0.267, −0.002] | 273 + 1 |
| j73 | 0.265 (0.210 / 0.529 / 0.054); chance 0.126 | +0.112 [−0.022, +0.275], p 0.062 | −0.130 [−0.316, +0.001], p 0.971 | −0.022 [−0.178, +0.156], p 0.567 | 0.165: +0.050 [−0.005, +0.128] / −0.123 [−0.264, −0.002] | 273 + 2 |

The rivals on the same manifest and bootstrap: m23 0.288 rank-averaged (top-10 0.395: 0.210 / 0.529 / 0.444),
B3-behaviour 0.116, B3-infraction 0.252. Recall at Jaccard 0.5 is 0.33 for both; the decoy hit rate is 0.1 for both.
j71's rescore in this session reproduced its committed numbers exactly.

## How each try was chosen

j71's row was committed in `fa033e7` and j72's and j73's in `9cbc0dc`, each before its score.

- **j71** is the recipe as fixed before any output.
- **j72** came from j71's label-free output: motifs 1, 2 and 7 were overlapping windows of one route.
- **j73** came from j71's score and j72's label-free output. The exclusion zone did not change the pool, j71 lost
  PedestriansOnRoad, its largest motifs sat in the first 2.5 s of the record, and at 10 frames passing routes sat as
  close as failing ones. m11 had found 20 frames the best short window.

## Reading

- **Temporal motifs do not group failing routes better than m23 on H21b.** Both scored tries sit below m23 on the
  rank-averaged score with intervals wholly below zero, and both are about level with B3-behaviour on it (intervals
  just reach below zero).
- **The loss is PedestriansOnRoad.** Wall and CustomObstacles take m23's values in both; PedestriansOnRoad falls to
  0.070 and 0.054 against 0.444. results/h21/rank-transfer-why/report.md measured that this one unit (9 failing
  routes on H21b) carries almost all of the score's spread across rows. A likely reason for the loss (inferred, not
  measured per axis) is that m23 matches PedestriansOnRoad through m15's small outlying groups, and no motif source
  holds any of them.
- **The window length changed the grouping but not the score.** j73's source is partly different from j71's, yet
  top-10 and rank-averaged scores differ by 0.005 and 0.004. A motif match is not much tighter among failing routes
  than between failing and passing ones at either length.
- **Why stop at two.** Both tries sit at or below m23 with intervals below zero. The label-free output shows no
  grouping the two have not already covered: both are unlike m15's, and the second, partly different grouping
  scored the same as the first. The candidates left would each pick a knob after reading these scores.

## Not run

- Pure recurrence order (`--score recurrence`, d_fail only, no passing contrast).
- A tighter radius (`--radius-quantile` below 0.5).
- Motif axes alone, without pooling with whole-route L8.

## Files and cost

`commands.sh` holds the exact commands in order (bash; zsh does not split `$GAPS`, so source it under bash).
`axes/` holds the sources, pools and rivals. `report-j71.json` and `report-j73.json` are the sprint scores;
`rankavg-*.json` the rank-averaged scores; `j71-labelfree.txt`, `j73-labelfree.txt` and `*-score.txt` the printed
output. `match.py` and `summary.py` are copied from `results/h21/j69/`; `pairs.py` is new. `nice -n 10` was refused by
the sandbox. j73's source run took about 17 minutes of wall-clock time on the laptop while the load average was 27
from parallel workers (measured once, CPU time not recorded); each score takes about 2 s.
