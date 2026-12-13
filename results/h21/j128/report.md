# j128-j129: hidden Markov model state occupancy, pooled with whole-route L8 (exploratory, dev, H21b only)

Laptop workers 20261212-093450-11036 (first source and tests), 20261212-143734-10861 (finished source and tests,
recipe, j128's row, j128's uncommitted score, j129's code) and 20261212-193602-9658 (j128's rerun and score, j129,
stop, this report), 2026-12-12. **No lead.** Neither scored row's rank-averaged difference from m23 has its 95%
interval above zero: j128 −0.103 [−0.243, −0.004] and j129 −0.109 [−0.241, −0.001] (both measured, both wholly below
zero). So there is no `heldout-protocol.md`. The family stopped after 2 of its 5 tries under its stop rule. By this
worker's count H21b has now been read by 304 tries, so nothing here is a result. H27 was not read.

The hidden Markov model (HMM) reading groups the failing routes stably (subsample stability 0.84 and 0.83), and it
groups them unlike m15 and m23. It still scores like every recent family: CustomObstacles and Wall at m23's level,
PedestriansOnRoad lost.

## Which family, and why

An HMM explains a sequence of frames as a walk through a few hidden regimes. Each regime emits frames from its own
Gaussian, and the walk moves between regimes with fixed probabilities. Fitted once on the frames of all 593 routes,
with no labels, it describes a route by how long it sits in each regime (occupancy) and how it moves between them
(transitions).

- **An HMM family was already tried.** `grep -i "hmm\|markov"` in `VARIANTS.md` finds j09 (this exact HMM over the
  L8 frame sequence, `j09_hmm.py`), j10 (its Fisher score) and m33 to m36 (j09 at other layers or beside the window
  mean). On H21b, j09 was scored only alone, its own 10 axes in its own order (top-10 0.298, 2026-11-19).
- **So j128 is j09's smallest untried change.** It keeps j09's source exactly and pools it source first with
  whole-route L8 by `pool_axes.py`, as m23 pools m15. j128 is m23 with one change, its source. The brief also named
  m15's PCA space as the frame space and occupancy over the last W frames. Each would be a second change, so they were
  left as later one-change tries.
- **How it differs from the nearest temporal families.** j42 to j44 place a window at a change point in the mean and
  summarise the window by its mean. j71 to j73 find short stretches that recur across failing routes and rank them by
  a pass/fail contrast. Neither fits a model of the whole sequence. The HMM fits one shared set of regimes to all
  routes and compares routes by their regime use, not by the shape or the mean of their frames.

## Method

The script is `src/discovery/j128_hmm.py`, which calls `j09_hmm.py` unchanged. The tests are in
`tests/test_j128_hmm.py` (5 pass). It uses numpy, scipy and sklearn (k-means start, PCA). hmmlearn is not installed,
and no dependency was added.

- **Cache keys (checked on the files).** `results/savio/f2d-h21b/pool/frames.npz` holds `frames` (593, 4, 50, 896,
  float16), `layers` [5, 8, 10, 20], `site` `driving_queries`, `n_frames` (21 to 50; 29,279 valid frames),
  `route_id` and `meta` (`success` read; 174 failing). `results/savio/f2d-h21b/pool/cache-w50.npz` holds
  `driving_queries` (593, 3, 24, 896); index 1 of its second axis is the 50-frame window mean, and m15 reads layer 8.
- **Frames.** Each route is its valid frames `frames[:, layers.index(8), 50 − n_frames:]`. One root-mean-square scale
  and an unwhitened PCA to 16 dimensions are fitted on all 29,279 frames (j09's projection, not m15's space).
- **HMM.** One diagonal-Gaussian HMM per S in {4, 6, 8}, fitted on all 593 routes' sequences: k-means start with seed
  0, 30 Baum-Welch steps (the expectation-maximisation fit for HMMs), a variance floor. BIC (the Bayesian information
  criterion) picks S. Forward-backward gives each frame's posterior over states.
- **j128.** A failing route's point is the square root of [its mean posterior occupancy over all valid frames, its
  expected transition counts divided by their sum]. Euclidean distance between such points is the Hellinger distance
  times √2. Ward on the 174 failing points is cut on m15's schedule (cuts 2, 3, 5, then more until 10 distinct axes),
  first 10, then pooled source first with whole-route L8.
- **j129.** One change: the point is read over each route's last 20 frames and the 19 transitions between them. The
  posteriors still come from the whole sequence.
- **Gates.** The script stops unless both files agree on routes, outcomes and site, and Ward on m15's points
  reproduces `m15-source.json` exactly. Both gates passed for both rows.

The tests check five things:

- Failing routes drawn from 3 known HMMs (20, 12 and 8 routes) are each an axis, in 5 of 5 draws. Two of the plants
  share occupancy and window mean and differ only in transitions.
- The batched forward log-likelihood equals a brute-force sum over every state path, for 5 sequences of mixed length.
- The Baum-Welch log-likelihood never decreases over 25 steps.
- The source is deterministic in its axes and holds failing routes only.
- The last-W reading equals the whole reading when W is longer than every route, and otherwise averages the
  whole-sequence posteriors over the last W frames.

## Label-free checks before each score (measured)

Both rows share the HMM. BIC picks S 8, the largest candidate, and the log-likelihood per frame still rises with S
(−25.46, −24.22, −23.18, −21.90, −21.29 at S 4, 6, 8, 10, 12). The 8 states each hold 7% to 19% of the frames. Their
expected dwell is 3.0, 3.8, 27.0, 3.7, 3.7, 21.6, 9.9 and 37.0 frames, so three states are held long and four for
under 4 frames. j128's source equals the stored H21b j09 axes at Jaccard 1.00 for all 10 axes, and its BIC values
equal j09's stored ones, so the fit reproduces across machines.

| check | j128 (all valid frames) | j129 (last 20 frames) |
|---|---|---|
| failing routes whose dominant state changes from the whole reading | 0 | 0.27 |
| Spearman, Hellinger distance with m15 point distance | 0.41 | 0.23 |
| cut 2 / cut 5 group sizes | 135, 39 / 52, 44, 39, 22, 17 | 114, 60 / 60, 38, 28, 26, 22 |
| smallest group, cuts 2 to 12 | 5 | 5 |
| source sizes | 135, 39, 74, 61, 52, 44, 22, 17, 32, 20 | 114, 60, 76, 38, 28, 26, 22, 23, 5, 37 |
| stability, 80% subsamples, median | 0.84 | 0.83 |
| co-membership Spearman with m15's / m23's / B3-behaviour's | 0.13 / 0.07 / 0.11 | 0.06 / 0.22 / 0.06 |
| m15's 7-, 8-, 4-route groups in the source | 0.17, 0.21, 0.20 | 0.16, 0.21, 0.18 |
| same, best at any S from 4 to 12 (report only) | 0.25, 0.26, 0.31 | 0.17, 0.22, 0.19 |
| m23's 7-, 8-, 4-route m15 axes in the pool | 0.25, 0.21, 0.08 | 0.25, 0.21, 0.05 |
| source matched to j128's source | 1.00 | 0.23 to 0.92 |

- **No near-singletons.** No group of 1 or 2 routes appears at any cut from 2 to 12 in either row.
- **Stable groupings.** Both rows are steadier under resampling than the recent families (j123 0.51, j124 0.70).
- **j129 groups differently.** Reading the last 20 frames changes the dominant state of 27% of failing routes and
  moves the source away from j128's (best match as low as 0.23).
- **m15's small groups never appear.** At no S and under neither reading does the Ward tree form a group near m15's
  7-, 8- or 4-route groups.
- **Why 20 frames.** It is the largest window that every route has (21 to 50 valid frames; 85% of failing routes have
  50, measured). Three states are held for 22 to 37 frames, so a 50-frame average mostly records which long state held
  the route earlier on.

## Scores (measured, H21b, 593 routes, 174 failing)

Scoring follows `results/h21/j123/commands.sh`. It uses the pair manifest with the `-sNN` suffix stripped and 2,000
pair replicates. Brackets are 95% intervals, and p is one-sided. The floor-ratio margin is freeze-rule candidate B,
from `floor.py`. It is descriptive and did not enter any decision.

| id | top-10 (CustomObstacles / Wall / PedestriansOnRoad) | top-10 minus B3-behaviour | top-10 minus m23 | rank-averaged (per unit), minus B3-behaviour / minus m23 | floor ratio; margin over m23 | methods tried |
|---|---|---|---|---|---|---|
| j128 | 0.290 (0.210 / 0.529 / 0.130) | +0.137 [+0.006, +0.298], p 0.019 | −0.105 [−0.287, +0.019], p 0.908 | 0.185 (0.184 / 0.279 / 0.093): +0.070 [+0.013, +0.138] / −0.103 [−0.243, −0.004] | 1.407; −0.700 [−1.416, +0.108] | 302 + 1 |
| j129 | 0.276 (0.210 / 0.529 / 0.090) | +0.124 [+0.005, +0.288], p 0.018 | −0.118 [−0.290, +0.022], p 0.911 | 0.180 (0.184 / 0.277 / 0.078): +0.064 [+0.015, +0.136] / −0.109 [−0.241, −0.001] | 1.291; −0.816 [−1.535, +0.033] | 302 + 2 |

The rivals were scored on the same manifest and bootstrap. m23 is at 0.288 rank-averaged (0.189 / 0.351 / 0.325;
top-10 0.395, with PedestriansOnRoad 0.444). B3-behaviour is at 0.116 (top-10 0.152) and B3-infraction at 0.252
(top-10 0.287). Both rows have a recall at Jaccard 0.5 of 0.33 and a decoy hit rate of 0.0.

## Reading

- **HMM occupancy does not group failing routes better than m23 on H21b.** Both rows are below m23, and both
  intervals are wholly below zero. Both rows are above B3-behaviour.
- **The pattern of j71 to j124 repeats.** CustomObstacles and Wall stay at m23's top-10 level (0.210 and 0.529), and
  PedestriansOnRoad is lost (0.130 and 0.090, against m23's 0.444).
- **A different, stable grouping did not change the score.** j129's grouping differs from j128's and is as stable,
  yet it scores within 0.005 of j128 rank-averaged.
- **Pooling j09 the m23 way did not rescue it.** j09 alone scored 0.298 top-10 on H21b in an earlier run (2026-11-19,
  stored, not rescored here). Pooled with whole-route L8, j128 scores 0.290 top-10.
- **The floor ratio agrees in sign.** Both margins are negative, and both intervals reach above zero.

## Not run

- **m15's frame space instead of j09's PCA 16.** The section named it as a possible later try. No label-free output
  points to it: the regimes, the stability and the absence of m15's small groups hold at every S tried.
- **A pool order that brings a small source axis into the pool.** It would be chosen only because the post hoc
  readings of j91 to j124 say m15's small groups carry PedestriansOnRoad, so it would fit the score.
- **Larger S.** BIC still falls at S 8, but the report-only output at S 10 and 12 shows the same large groups and no
  small group near m15's (at most 0.31).

## Limits

- This is dev-only and post-selection. By this worker's count H21b has been read by 304 tries. SimLingo's outcomes
  were read before scoring.
- j129 was written after j128's score had been read. Its window came from the shortest route, not from that score,
  and the change was named before j128 was scored. It is still not blind to j128's score.
- S sits at the edge of its BIC range (8 of {4, 6, 8}). Seed 0 only; the k-means start is the only random step.
- Pair copies across seeds inflate route-level groupings on H21b (`results/h21/seed-repeat-inflation/report.md`).
- The tried count (303, 304) is this worker's own: `origin/main` counts 300, and j138 and j139 on
  `origin/lw/20261212-143742-27267` take 301 and 302. `origin/lw/20261212-093500-19961` holds an earlier save of the
  same j138. No other `origin/lw/20261212-*` branch counts past 300. The orchestrator reconciles on landing.

## Files and cost

- `commands.sh` lists the commands in order (bash), with which worker ran which.
- `axes/` holds the sources, the pools and the rivals.
- `report-*.json` holds the sprint scores, and `rankavg-*.json` the rank-averaged scores.
- `*-labelfree.txt` and `*-score.txt` hold the printed output.
- `match.py`, `summary.py` and `floor.py` are copied from `results/h21/j76/`.

All times are measured wall-clock on the laptop CPU, under a load average near 36 from other jobs:

| step | wall-clock |
|---|---|
| tests (5) | 51 s |
| j128 label-free rerun | 96 s |
| j128 score | 3.9 s |
| j129 label-free run | 130 s |
| j129 score | 5.8 s |

The previous worker's uncommitted j128 output was not trusted as is. This worker reran it. The source and pooled axes
are identical to the committed ones, and the score files are byte-identical to the saved ones (measured). The rerun
first failed: the j129 code had added a function `failing_points` that a local variable of the same name hid, so the
script raised a `TypeError`. The local was renamed (`d9b9ddd`).
