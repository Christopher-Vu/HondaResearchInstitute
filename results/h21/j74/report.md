# j74-j75: CP tensor decomposition of failing routes (exploratory, dev, H21b only)

Laptop worker 20261210-074110-28928, 2026-12-10. **No lead.** Neither scored row's rank-averaged difference from m23
has its 95% interval above zero: j74 −0.079 [−0.189, −0.018] (wholly below zero) and j75 −0.121 [−0.263, +0.013]
(both measured). So there is no `heldout-protocol.md`. The family stopped after 2 of its 5 tries under its stop rule.
H21b has now been read by 277 tries, so nothing here is a result. H27 was not read.

## Which family, and why

No earlier family factors the routes x frames x components tensor jointly. NMF (j40) and biclustering (j65) work on
route summaries; DMD (j56) and motifs (j71) work on one route's dynamics. A CP (PARAFAC, canonical polyadic)
decomposition writes the tensor as a sum of rank-one terms. Each term is a route loading times a time profile times a
component profile, so the failing routes that load heavily on one term share one time course along one set of
components. Such a group could be blurred by a window mean.

## Method

The script is `src/discovery/j74_cp.py`; tests are in `tests/test_j74_cp.py` (5 pass; a pattern planted in 8 of 60
noise routes is the first axis, with all 8 carriers and at most 2 others, in 5 of 5 draws). tensorly is not
installed, so CP is a short alternating least squares (ALS) in numpy; no dependency was added. Each route is its valid
L8 `driving_queries` frames, one RMS scale and unwhitened PCA 16 (as j71), linearly resampled to 20 points from its
first to its last valid frame. The 174 failing routes form a 174 x 20 x 16 tensor, centred over routes. CP rank 10
starts from the SVD of each unfolding. Terms are taken by weight; each route loading is turned to its longer tail, and
the axis is the routes beyond robust z 2 (j69's rule). Each source is pooled round-robin with whole-route L8, the source
first, so each try is m23 with one change. The recipe was committed (`bf57ed5`) before any H21b output was seen.

- **j74**: the recipe as committed.
- **j75**: each PCA component scaled to unit RMS in the tensor (`--scale`).

## Label-free checks before each score (measured)

| id | fit | ALS iterations | largest Tucker congruence | source sizes | no axis / two or more | stability: random starts / 80% subsamples, median | with Ward's co-membership | best-match Jaccard to m15's axes |
|---|---|---|---|---|---|---|---|---|
| j74 | 0.503 | 2,000 (cap) | 0.917 | 7, 15, 14, 7, 4, 12, 5, 5, 23 | 122 / 17 | 0.35 / 0.43 | 0.11 | 0.04 to 0.50 |
| j75 | 0.325 | 2,000 (cap) | 0.944 | 2, 6, 2, 9, 6, 8, 20, 8 | 130 / 13 | 0.35 / 0.29 | 0.24 | 0.02 to 0.56 |

In j74 every component profile peaks on PCA component 0 or 1, so the unwhitened component mode carries little beyond
the two largest directions. j75 spreads the profiles over components 2 to 14. Both fits are near-degenerate: two terms
nearly cancel and ALS does not meet its tolerance in 2,000 iterations. The table prints the absolute congruence; the
signed values are −0.917 (j74, terms 2 and 3, weights 1,274.5 and 964.9 against a tensor norm of 528.3) and −0.944 (j75,
terms 5 and 7), and the norm of each pair's sum is 0.25 and 0.17 of the sum of their norms (measured 2026-12-20, cite
audit r27). A signed value near −1 is what cancelling means; near +1 would be two near-copies. Five random starts reach the same fit (0.502 to
0.503 and 0.325) but different axes. j75's source matched to j74's at 0.00 to 0.88 (checked after both scores).

## Scores (measured, H21b, 593 routes, 174 failing)

Scoring is as in `results/h21/j71/commands.sh`: pair manifest with the `-sNN` suffix stripped, 2,000 pair replicates.
Brackets are 95% intervals; p is one-sided. The floor-ratio margin is freeze-rule candidate B, computed by
`floor.py` with `results/h21/freeze-rule/run.py`'s code on H21b only; it is descriptive and did not enter any decision.
`floor.py` reproduces m40's stored floor ratio (1.864) and asserts m23's (2.107).

| id | top-10 (CustomObstacles / Wall / PedestriansOnRoad) | minus B3-behaviour | minus m23 | rank-averaged, minus B3-behaviour / minus m23 | floor ratio; margin over m23 | methods tried |
|---|---|---|---|---|---|---|
| j74 | 0.313 (0.210 / 0.529 / 0.200) | +0.161 [+0.018, +0.326], p 0.013 | −0.081 [−0.222, +0.000], p 0.998 | 0.209: +0.094 [+0.008, +0.193] / −0.079 [−0.189, −0.018] | 2.316; +0.209 [−0.712, +1.267] | 275 + 1 |
| j75 | 0.266 (0.210 / 0.529 / 0.059) | +0.114 [−0.024, +0.284], p 0.059 | −0.129 [−0.315, +0.056], p 0.906 | 0.167: +0.052 [−0.014, +0.148] / −0.121 [−0.263, +0.013] | 1.693; −0.415 [−1.263, +0.704] | 275 + 2 |

The rivals on the same manifest and bootstrap: m23 0.288 rank-averaged (top-10 0.395), B3-behaviour 0.116,
B3-infraction 0.252. Recall at Jaccard 0.5 is 0.33 for both; the decoy hit rate is 0.1 (j74) and 0.3 (j75).

## Reading

- **CP terms do not group failing routes better than m23 on H21b.** j74 is above B3-behaviour on both scores with
  intervals above zero, and below m23 on the rank-averaged score with its interval wholly below zero.
- **The loss is again PedestriansOnRoad** (0.200 and 0.059 against 0.444), the unit that carries most of this score's
  spread (`results/h21/rank-transfer-why/report.md`). Wall and CustomObstacles take m23's values.
- **The floor ratio disagrees in sign for j74** (+0.209 over m23), but its interval spans −0.71 to +1.27, as wide as
  the freeze-rule report found for every logged row. It is no evidence either way.
- **Scaling the components made it worse.** j75 changed the grouping, lowered the fit, made the axes less stable and
  raised the decoy hit rate, which fits the j45-j46 pitfall (quiet directions blown up to noise). This is inferred
  from these numbers, not tested.

## Not run

- A lower rank (for example 5) to remove the near-degenerate pair. The degeneracy is a reason to distrust the
  rank-10 axes, not a sign of an unexplored grouping, and the rank would be picked after reading two scores.
- Non-negative or orthogonality-constrained CP, and right-aligned frames instead of resampling.

## Files and cost

`commands.sh` holds the commands in order (bash). `axes/` holds the sources, pools and rivals; `report-*.json` the
sprint scores; `rankavg-*.json` the rank-averaged scores; `*-labelfree.txt` and `*-score.txt` the printed output.
`match.py` and `summary.py` are copied from `results/h21/j71/`; `floor.py` is new. The j74 label-free run took 3 min
wall-clock and j75's 1 min (measured; load average 6-7 from other workers); each score takes about 3 s.
