# j113-j114: similarity network fusion across four layers (exploratory, dev, H21b only)

Laptop worker 20261212-000900-32138 wrote and scored j113 on 2026-12-12 and then hit the usage limit. Laptop worker
20261212-043508-1186 resumed from its saved branch, reran j113's score and ran j114. **No lead.** Neither scored row's
rank-averaged difference from m23 has its 95% interval above zero: j113 −0.099 [−0.233, +0.018] and j114 −0.096
[−0.229, −0.006] (both measured). So there is no `heldout-protocol.md`. The family stopped after 2 of its 5 tries under
its stop rule. H21b has now been read by 297 tries by this worker's count (a parallel worker adds rows from j118, and
the orchestrator reconciles the count), so nothing here is a result. H27 was not read.

## Which family, and why

More than 30 earlier rows changed how one layer's frames are summarised, and all of them lost PedestriansOnRoad in the
same way. This family keeps m15's summary (the 50-frame window mean) and changes how layers are combined. Similarity
network fusion (SNF; Wang et al. 2014, not yet checked against the citation ledger) builds one nearest-neighbour
network per layer. It then lets each network be smoothed through the others, so a link between two routes survives
only when the other layers agree with it.

## Method

The script is `src/discovery/j113_snf.py`; the tests are in `tests/test_j113_snf.py` (5 pass). It uses numpy and scipy
and adds no dependency.

- **Input.** `driving_queries` L5, L8, L10 and L20 in `results/savio/f2d-h21b/pool/cache-w50.npz`. Each layer gets its
  own m15-style space by j91's `m15_points`: the 50-frame window mean, standardised, PCA 32 fitted on all 593 routes,
  scores standardised. L8's space is m15's exact Ward input. Ward on it gives `m15-source.json` exactly (checked on the
  real cache by the script, which stops otherwise).
- **Fusion.** Among the 174 failing routes, each layer gets the scaled Gaussian kernel of SNFtool's `affinityMatrix`,
  its normalised form P (self-similarity kept, diagonal 1/2) and its sparse form S (each route's 20 largest entries).
  Twenty rounds of P_v ← S_v (mean of the other layers' P) S_vᵀ follow. The fused affinity is the layers' mean,
  renormalised, plus I/2. Settings: k 20, mu 0.5, 20 rounds.
- **j113.** Average linkage on the distance 1 − fused, cut on m15's schedule (2, 3, 5, then 6, 7, ... until 10 distinct
  axes), largest first within a cut. The recipe was committed (`ddae1bf`) before any H21b output.
- **j114.** One change: Ward on the fused affinity's diffusion coordinates (j78's `diffusion_coordinates`, 10
  coordinates, t 1) instead of average linkage, with the same cut schedule (`--group diffusion`, committed in `af87eca`
  before j114's output). The reason came from j113's label-free output. The fused affinity is sparse: three quarters of
  its off-diagonal pairs are below 0.0018. So 1 − fused is within 0.002 of 1 for most pairs, and average linkage merges
  on means of nearly constant values. j113's first cut-2 and cut-3 axes survived only 0.58 and 0.69 of 80% subsamples.
  The SNF authors group the fused network spectrally, and diffusion coordinates are the nested-cut form of that.
- **Pool.** Each source is pooled round-robin with whole-route L8, the source first, as m23 is.

Known exposure: the resuming worker had read j91's to j109's post hoc readings that m15's small groups carry
PedestriansOnRoad, and j113's score, before choosing j114. The change was chosen from the sparse affinity and the
subsample stability, but the row is not blind to those readings.

## Label-free checks before each score (measured)

Both rows share one fused affinity. The fusion converged: the relative change per round falls every round, from 0.047
at round 1 to 1.1e-5 at round 20. The four layers agree on overall geometry (distance Spearman 0.87 to 0.95) but share
only 55% to 69% of each route's 20 nearest neighbours. In j114 the diffusion eigenvalues fall slowly from 0.945 to 0.820
over the first 12, with no gap.

| id | source sizes | stability, 80% subsamples, median | co-membership with Ward's (m15's) | m15's 7-, 8-, 20-, 4-, 3-route groups in the source | m23's axes held exactly in the pool |
|---|---|---|---|---|---|
| j113 | 134, 40, 87, 47, 36, 30, 21, 32, 15, 16 | 0.83 | 0.29 | 0.22, 0.25, 0.50, 0.27, 0.09 | 2 of 10 |
| j114 | 154, 20, 146, 8, 113, 23, 10, 92, 21, 12 | 0.77 | 0.72 | 0.30, 1.00, 1.00, 0.17, 0.13 | 6 of 10 |

Neither row has a group of 2 or fewer routes at any cut from 2 to 12. The smallest group at cut 12 has 7 routes in j113
and 5 in j114. j113's grouping matches no single layer's Ward (median best match 0.27 to 0.36). j114's is much nearer
m15's, but stays under the 0.9 line that marks a collapse to m15.

## Scores (measured, H21b, 593 routes, 174 failing)

Scoring follows `results/h21/j98/commands.sh`: the pair manifest with the `-sNN` suffix stripped, and 2,000 pair
replicates. Brackets are 95% intervals, and p is one-sided. The floor-ratio margin is freeze-rule candidate B, from
`floor.py`. It is descriptive and did not enter any decision.

| id | top-10 (CustomObstacles / Wall / PedestriansOnRoad) | minus B3-behaviour | minus m23 | rank-averaged, minus B3-behaviour / minus m23 | floor ratio; margin over m23 | methods tried |
|---|---|---|---|---|---|---|
| j113 | 0.284 (0.223 / 0.529 / 0.098) | +0.131 [+0.026, +0.300], p 0.005 | −0.111 [−0.271, +0.042], p 0.824 | 0.190: +0.074 [+0.022, +0.149] / −0.099 [−0.233, +0.018] | 1.313; −0.794 [−1.544, +0.143] | 295 + 1 |
| j114 | 0.308 (0.210 / 0.529 / 0.185) | +0.156 [+0.015, +0.329], p 0.011 | −0.086 [−0.253, +0.025], p 0.908 | 0.192: +0.077 [+0.003, +0.160] / −0.096 [−0.229, −0.006] | 1.595; −0.512 [−1.244, +0.028] | 295 + 2 |

The rivals, scored on the same manifest and bootstrap, are m23 at 0.288 rank-averaged (top-10 0.395, with 0.210 / 0.529
/ 0.444), B3-behaviour at 0.116 and B3-infraction at 0.252. Both rows have a recall at Jaccard 0.5 of 0.33 and a decoy
hit rate of 0.0. The rank-averaged scores per unit (CustomObstacles / Wall / PedestriansOnRoad) are 0.207 / 0.283 /
0.078 for j113, 0.184 / 0.310 / 0.084 for j114 and 0.189 / 0.351 / 0.325 for m23. The resuming worker reran j113's
score; its three reports are byte-identical to the first worker's.

## Reading

- **Fusing four layers does not group failing routes better than m23 on H21b.** Both rows are below m23 on the
  rank-averaged score, and j114's interval is wholly below zero.
- **Both rows lose PedestriansOnRoad, as j71 to j109 did.** j114 raises its top-10 from 0.098 to 0.185, but its
  rank-averaged score on that unit (0.084) stays far below m23's (0.325).
- **The layers carry much the same grouping.** Their distances agree at Spearman 0.87 to 0.95, so fusion has little
  to settle. The grouping step mattered more than the fusion: j114 moved back towards m15 on the same affinity.

## Not run

- **A smaller k.** Each route's sparse kernel keeps its 20 nearest neighbours, so a group much smaller than 20 cannot
  stay apart. Choosing k now would mean choosing it to recover m15's small groups, which the scores already showed
  carry PedestriansOnRoad. So it would fit the score.
- **Other layer sets, mu or t.** Nothing in the label-free output points to one of them.

## Limits

- This is dev-only and post-selection. H21b has been read by 297 tries, and SimLingo's outcomes were read before
  scoring.
- The SNF citation is not yet in the citation ledger.
- The two rows share one fused affinity. Only the grouping step changed, so they are not two independent tests of SNF.
- In the synthetic test, j114's grouping recovers the planted shared group exactly in only 3 of 5 draws (7 and 9 of its
  10 members in the other two), against 5 of 5 for j113's. This is a test fact, not an H21b one.
- The tried count (296, 297) is this worker's own. The orchestrator reconciles it with the parallel j118 to j122.

## Files and cost

- `commands.sh` lists the commands in order (bash).
- `axes/` holds the sources, the pools and the rivals.
- `report-*.json` holds the sprint scores, and `rankavg-*.json` the rank-averaged scores.
- `*-labelfree.txt` and `*-score.txt` hold the printed output.
- `match.py`, `summary.py` and `floor.py` are copied from `results/h21/j76/`.

j113's source took 4.1 s of wall-clock time, j114's 2.4 s, and the rerun of j113's score 2.9 s (measured, on the laptop CPU).
