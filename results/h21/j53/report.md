# j53-j55: dynamic time warping between frame trajectories (exploratory, dev, H21b only)

Laptop worker 20261209-055901-14829, 2026-12-09. **No lead.** No row's rank-averaged difference from m23 has its 95%
interval above zero: j53 −0.025 [−0.127, +0.126], j54 −0.110 [−0.242, −0.005] and j55 −0.099 [−0.236, +0.015] (all
measured). So there is no `protocol.md`. H21b has now been read by 258 tries, so nothing here is a result. H27 was not
read.

## Which family, and why

j51 compared routes as unordered frame clouds. Its distance mostly ranked pairs as the distances between the clouds'
means do (Spearman 0.97). Dynamic time warping (DTW) keeps the order of the frames and lets two routes' timelines
stretch against each other. On 2026-12-09, `grep -i` for dtw, dynamic time and warp in `VARIANTS.md` found nothing.

## Method

The script is `docs/research/experiments/f2d-dev-simlingo/j53_dtw.py`. It imports j51's projection and writes its own
DTW in numpy, with no new dependency. The tests are in `tests/test_j53_dtw.py`. They hold 4 tests on toy
cases with known answers (corrected 2026-12-20, cite audit r29: this said "4 toy cases"; the list has 6 cases):

- Identical sequences give 0.
- A ramp held flat at both ends, shifted by 3 frames, gives 0 inside a 5-frame band. Shifted by 8 frames, it gives a
  positive distance.
- `0, 1, 2` against `0, 2` gives 1/3, which was computed by hand.
- `(0,0), (3,4)` against `(0,0), (0,0)` gives 5/2. Here two paths tie, and the tie goes to the shorter path.
- Computing the matrix in smaller chunks does not change it.

These are the steps:

- **Sequences.** Each failing route is the sequence of its valid frames in `frames.npz` (L8 `driving_queries`, the last
  50 frames at most, 0.25 s apart). The frames go through m15's PCA exactly as in `j51_swd.m15_frame_clouds`.
- **PCA 32, not 16.** m15's own PCA keeps 32 standardised components. With 32, a sequence's mean is the route's m15
  point, so the label-free diagnostic below compares against m15's geometry exactly, and the distance is the only
  change from j51. PCA 16 would change the projection as well.
- **DTW.** The cost of matching two frames is the Euclidean distance between them. The warping path stays inside a
  Sakoe-Chiba band, which is a limit on how far the path may leave the diagonal. Time is rescaled to [0, 1] for each
  sequence, and the band's half-width is 5 frames of the longer sequence (1.25 s, 10% of 50 frames). This was set
  before any score. DTW takes the path with the smallest summed cost and divides that sum by the number of steps in
  the path.
- **Groups and pooling.** The failing routes are grouped by linkage on the DTW matrix at k = 2, 3 and 5, then continued
  to 10 distinct axes (A2). The groups are pooled with whole-route L8 in m23's order, the window source first, as in
  j51.
- **Plumbing check (label-free).** Ward linkage on the distances between the sequences' means gives m15-source's axes
  exactly (printed True).

## Scores (measured, H21b, 593 routes, 174 failing, 100 pairs)

Scoring is as in `results/h21/j51/commands.sh`. `sprint_score.py` gives the top-10 mean best Jaccard on
CustomObstacles, Wall and PedestriansOnRoad, and it also checks the six decoys. The bootstrap draws 2,000 pair
replicates on `results/h21/j18/manifest-pair-fixed.json`, which strips the `-sNN` suffix. `score_views.py` gives the
rank-averaged score. Brackets are 95% intervals, and p is one-sided.

| id | change | top-10 (CustomObstacles / Wall / PedestriansOnRoad) | minus B3-behaviour | minus m23 | minus B3-infraction | rank-averaged, minus B3-behaviour / minus m23 | methods tried |
|---|---|---|---|---|---|---|---|
| j53 | DTW, average linkage | 0.432 (0.210 / 0.529 / 0.556); chance 0.119 | +0.279 [+0.067, +0.503], p 0.002 | +0.037 [−0.003, +0.327], p 0.386 | +0.145 [−0.069, +0.394], p 0.092 | 0.263: +0.148 [+0.040, +0.260] / −0.025 [−0.127, +0.126] | 255 + 1 |
| j54 | j53 with Ward linkage | 0.284 (0.210 / 0.529 / 0.114); chance 0.127 | +0.132 [−0.002, +0.299], p 0.029 | −0.110 [−0.279, +0.010], p 0.941 | −0.002 [−0.150, +0.176], p 0.495 | 0.178: +0.063 [+0.004, +0.131] / −0.110 [−0.242, −0.005] | 255 + 2 |
| j55 | j54 with each sequence centred on its own mean | 0.281 (0.210 / 0.529 / 0.104); chance 0.127 | +0.129 [+0.013, +0.303], p 0.011 | −0.113 [−0.273, +0.031], p 0.862 | −0.006 [−0.141, +0.182], p 0.440 | 0.190: +0.074 [+0.013, +0.164] / −0.099 [−0.236, +0.015] | 255 + 3 |

The rivals are measured on the same manifest and bootstrap: m23 0.395 top-10 and 0.288 rank-averaged, B3-behaviour
0.152 and 0.116, B3-infraction 0.287 and 0.252.

Recall at Jaccard 0.5 is 0.67 for j53 and 0.33 for j54 and j55. The decoy hit rate is 0 for j53 and j54 and 0.1 for
j55.

## How each try was chosen

Each row was committed before its score: j53 in `ce260fe`, j54 in `27d3390`, and j55 in `5b2a8b1`. The quoted axis
matches in j54's row were corrected in `8da16bb`, also before its score.

- **j53** is the recipe as briefed. Its label-free diagnostic is the Spearman correlation between the DTW distances and
  the distances between the route means. It is 0.70, below the 0.9 that would have meant DTW collapses to m15's points
  as j51 did. So the briefed fallback (remove the mean) was not triggered. Before scoring, though, the row already
  recorded that 9 of the 10 pooled axes are j51's.
- **Label-free check after j53's score** (`diag/j53-diag.json`, from `diag.py`). This was not scored and was not a try.
  - The DTW distance ranks pairs neither as the mean distance does (0.70) nor as j51's sliced distance does (0.73).
  - The frames' deviations from their route mean are smooth in time (median lag-1 autocorrelation 0.74), so the order
    that DTW reads is structure, not noise.
  - Average linkage only peels off groups of 2 to 5 routes with nearly equal frame scatter (scatter ranks such as 0.02,
    0.02, 0.03 and 0.97, 0.98, 1.00). The linkage, not the distance, decided j53's axes.
- **j54** swaps in Ward, which is m15's and m23's own linkage. j54 is then m23 with only its window distance changed,
  from the distance between m15's points to DTW.
- **j55** centres each sequence. j54 lost PedestriansOnRoad, and j53's DTW is about half mean gap (median 8.83) and half
  motion around the route's own mean (median RMS 7.56). Centring keeps only the motion part. Its Spearman correlation
  with the mean distance is −0.38.

## Reading

- **Frame order does not carry failure type on this input.** Swapping m15's mean distance for DTW under the same
  linkage (j54) drops PedestriansOnRoad from 0.444 to 0.114. Reading only the motion part (j55) gives 0.104, near
  failing-only chance. This is the ordered counterpart of j52's finding on unordered clouds (0.068).
- **j53's top-10 point score of 0.432 is j51's, and it comes from average linkage, not from DTW.** Its pooled axes are
  j51's in 9 of 10, and j51's were in turn average linkage on the mean distance in 9 of 10 (j51's control).
- **Why the batch stopped at 3 of the 5 allowed tries.** Both parts of the DTW distance have been tested: mean plus
  motion (j53, j54) and motion alone (j55). The moves left are band width, temporal smoothing, unwhitened input, and a
  weight between mean and motion. Each would tune a knob by its score.

## Unverified

- **Other settings.** Only L8 with m15's whitened PCA 32 and a 5-frame band was run. Other layers, an unwhitened input
  (the j46 and j49 lever), other bands, and smoothing were not run.
- **Ward on a non-Euclidean matrix.** Ward was run on the DTW matrix through the Lance-Williams update, as if the matrix
  were Euclidean. DTW is not a metric in general. Measured 2026-12-20 (cite audit r29): on j53's own 174-route matrix
  the triangle inequality holds in all 5,177,544 ordered triples, and so does j55's; but neither matrix is Euclidean:
  classical scaling of the squared distances puts 3.8% (j53) and 5.4% (j55) of the eigenvalues' absolute mass on
  negative eigenvalues. Whether this distorts the groups was not checked.
- **Citation (cite audit r29, 2026-12-20).** The band is named for Sakoe and Chiba 1978, IEEE Trans. Acoust. Speech
  Signal Process. 26(1):43-49 (Crossref and OpenAlex record verified; the abstract names symmetric and asymmetric
  time-normalised distances and a slope constraint, not the band, and the body was not read). For unequal lengths
  this script's band on rescaled time is its own form: tslearn's `sakoe_chiba_mask`, which cites the same paper,
  anchors the band at the start and widens it by the length difference. Dividing by the path's step count is also this
  script's choice; the abstract does not say how Sakoe and Chiba normalise.
- **Replicate structure.** Checked 2026-12-20 (cite audit r29, `results/h21/j18/manifest-pair-fixed.json`): j53's five
  small groups (2, 3, 5, 3 and 2 routes) hold 1, 1, 3, 2 and 1 distinct routes, so three are one route driven on two
  or three seeds and every one repeats a route across seeds (the 5-route group is f2d-86's slice route on three seeds
  plus two other PedestriansOnRoad routes). j51's small groups read the same way.

## Files

- `axes/` holds the axis files. `j53-source.json`, `j54-source.json` and `j55-source.json` record the settings and the
  label-free diagnostics.
- `report-<id>.json` are the sprint reports, and `rankavg-<id>-vs-<rival>.json` are the rank-averaged reports.
- `diag.py` and `diag/j53-diag.json` hold the label-free check after j53.
- `match.py` and `summary.py` are copies of `results/h21/j51/`'s.
- `commands.sh` lists every command in order. Run it with bash, not zsh, because it relies on word splitting.
