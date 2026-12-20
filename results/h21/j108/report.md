# j108-j109: topic model over quantised frames (exploratory, dev, H21b only)

Laptop worker 20261211-174715-13731, 2026-12-11. **No lead.** Neither scored row's rank-averaged difference from m23
has its 95% interval above zero: j108 −0.113 [−0.240, +0.002] and j109 −0.111 [−0.244, +0.026] (both measured). So
there is no `heldout-protocol.md`. The family stopped after 2 of its 5 tries under its stop rule. By this worker's
count H21b has now been read by 293 tries. A parallel worker adds rows from j103, and the orchestrator reconciles the
count. So nothing here is a result. H27 was not read.

The label-free output also does not support the idea behind the family. On H21b the frames do not fall into discrete
states. A route holds one codeword for a median of 2 frames. Each route sits in one topic, not in a mix of topics.

## Which family, and why

Every family so far summarises a route as a point, a trajectory or a distance to other routes. This family asks whether
failure is a mix of recurring discrete states instead. Each frame is quantised to one codeword, so a route becomes a bag
of codeword counts, as a document is a bag of words. Latent Dirichlet allocation (LDA; Blei, Ng and Jordan 2003, JMLR
3:993-1022; record and abstract verified 2026-12-19, body not read) then models each bag as a mix of topics. A topic is
a distribution over codewords. The nearest earlier rows, u01 to u14, used a k-means codebook over the tokens inside a
frame as a feature for m03. None quantised frames over time or fitted a topic model.

## Method

The script is `src/discovery/j108_topics.py` and the tests are `tests/test_j108_topics.py` (5 pass). It uses numpy,
scipy and sklearn and adds no dependency.

- **Frames.** Each valid frame (21 to 50 per route) of each of the 174 failing routes comes from `frames.npz`
  (`driving_queries` L8). It is put in m15's space by j51's `m15_frame_clouds`. That is m15's projection, fitted on the
  route window means and applied to the frame, so a route's window mean maps to its m15 point. That gives 8,329 frames.
  Ward on m15's points reproduces `m15-source.json` exactly; the script checks this and stops otherwise.
- **Codebook.** k-means on all 8,329 frames. The size comes from 32, 64 and 128 without labels: the size whose frame
  assignments agree most across k-means seeds 0, 1 and 2 (mean pairwise adjusted Rand index). The codebook used is
  seed 0 at that size. A route's bag is its count of frames per codeword.
- **j108.** One batch LDA per cut on m15's cut schedule (cuts 2, 3, 5, then more until 10 distinct axes), with sklearn's
  default priors (1/k), 200 iterations and seed 0. A route's group at a cut is its dominant topic. This recipe was
  committed (`3ce0a89`) before any H21b output.
- **j109.** One change: Ward on the bags instead of LDA. Each bag becomes the square root of its codeword frequencies,
  where Euclidean distance is the Hellinger distance times √2. Ward uses the same cut schedule. The option was committed
  (`3fdface`) before its output. The reason came from a label-free scout after j108's score (`j109-scout.txt`): with the
  codebook fixed, the LDA seed alone moved j108's groups.
- **Pool.** Each source is pooled round-robin with whole-route L8, the source first, as m23 is.

## Label-free checks before each score (measured)

| check | j108 (LDA) | j109 (Ward on bags) |
|---|---|---|
| codebook seed agreement at 32 / 64 / 128 | 0.598 / 0.684 / 0.736, so 128 | same codebook |
| source sizes | 89, 85, 66, 63, 45, 44, 40, 34, 29, 27 | 151, 23, 112, 39, 75, 19, 18, 26, 13, 60 |
| smallest group at any cut from 2 to 12 | 5 | 4 |
| stability, 80% subsamples, median | 0.47 | 0.88 |
| co-membership Spearman with Ward's (m15's) | 0.09 | 0.11 |
| m15's 7-, 8-, 4-route groups in the source | 0.13, 0.12, 0.10 | 0.12, 0.13, 0.07 |
| m23's 7-, 8-, 4-route axes in the pool | 0.25, 0.09, 0.07 | 0.25, 0.11, 0.05 |

The codeword use is the same in both rows, because they share one codebook:

- **Codewords recur across routes.** A codeword appears in a median of 11 failing routes (range 1 to 33). Only one
  codeword appears in just one route. In a median codeword, 23% of its frames come from its main route.
- **Routes do not hold a codeword for long.** A route stays on one codeword for a median of 2 frames (90th percentile
  5). A route uses a median of 9 distinct codewords.
- **The bags are not a re-reading of the mean.** The Hellinger distance between two routes' bags has a Spearman of 0.47
  with the distance between their m15 points.
- **In j108, each route is one topic, not a mix.** The median largest topic weight is 0.97 to 0.99 at every cut from 2
  to 12.

The scout after j108's score was label-free (measured):

- **The LDA groups depend on the LDA seed.** With the codebook fixed, changing only the LDA seed moved j108's axes to
  0.25 to 0.67. The cut-5 groups at LDA seeds 0, 1 and 2 agree at adjusted Rand 0.22 to 0.26. Changing only the
  codebook seed moved them to 0.21 to 0.64.
- **The frames show no discrete-state scale.** Seed agreement has no interior peak: 0.736, 0.725 and 0.741 at 128,
  256 and 512 codewords. In the test, planted discrete states give above 0.99 at the true count and less above it.

## Scores (measured, H21b, 593 routes, 174 failing)

Scoring follows `results/h21/j98/commands.sh`: the pair manifest with the `-sNN` suffix stripped, and 2,000 pair
replicates. Brackets are 95% intervals, and p is one-sided. The floor-ratio margin is freeze-rule candidate B, from
`floor.py`. It is descriptive and did not enter any decision.

| id | top-10 (CustomObstacles / Wall / PedestriansOnRoad) | top-10 minus B3-behaviour | top-10 minus m23 | rank-averaged (per unit), minus B3-behaviour / minus m23 | floor ratio; margin over m23 | methods tried |
|---|---|---|---|---|---|---|
| j108 | 0.274 (0.213 / 0.529 / 0.080) | +0.122 [+0.006, +0.289], p 0.015 | −0.120 [−0.283, +0.021], p 0.906 | 0.175 (0.187 / 0.276 / 0.062): +0.059 [+0.009, +0.135] / −0.113 [−0.240, +0.002] | 1.281; −0.826 [−1.583, +0.016] | 291 + 1 |
| j109 | 0.269 (0.210 / 0.529 / 0.067) | +0.116 [+0.007, +0.285], p 0.018 | −0.126 [−0.301, +0.027], p 0.873 | 0.177 (0.176 / 0.296 / 0.060): +0.061 [+0.012, +0.148] / −0.111 [−0.244, +0.026] | 1.226; −0.881 [−1.687, +0.014] | 291 + 2 |

The rivals, scored on the same manifest and bootstrap, are m23 at 0.288 rank-averaged (0.189 / 0.351 / 0.325; top-10
0.395), B3-behaviour at 0.116 and B3-infraction at 0.252. Both rows have a recall at Jaccard 0.5 of 0.33 and a decoy
hit rate of 0.0.

## Reading

- **Bags of quantised frames do not group failing routes better than m23 on H21b.** Both rows are above B3-behaviour,
  and their intervals are above zero. Both are below m23 at the point estimate, and both intervals include zero.
- **The grouping step does not explain the gap.** j108's LDA groups were even-sized and unstable. j109's Ward groups
  were uneven and stable. The two scored almost the same (0.175 and 0.177). Both lose PedestriansOnRoad (top-10 0.080
  and 0.067, against m23's 0.444). Neither source holds m15's 7-, 8- or 4-route groups (best match 0.07 to 0.13). Those
  groups give m23 its PedestriansOnRoad score, so the loss comes from the bag representation, not from LDA.
- **On H21b, the failure signal does not look like a mix of discrete states (label-free).** k-means agreement does not
  peak at any codebook size from 32 to 512. Routes move to a new codeword about every 2 frames. LDA puts each route in
  one topic. So the codewords cut a continuous cloud of frames into cells. They do not find states that the model holds
  for a while.
- **The floor ratio agrees in sign.** Both margins are negative, and both intervals reach just above zero.

## Not run

- **LDA restarts kept by their variational bound.** This would target j108's seed dependence. But j109 shows that a
  stable grouping of the same bags scores the same, so a more stable LDA has nothing obvious to gain.
- **Another codebook size.** The seed agreement is flat from 128 to 512, so the label-free output does not point to one.
- **Another frame space, such as j09's RMS scaling and PCA 16.** Nothing in the label-free output points to it, so
  choosing it now would fit two scores.
- **Soft topic axes**, such as the routes whose weight on a topic is above some threshold. Every route's largest weight
  is near 1, so these axes would equal the dominant-topic groups.

## Limits

- This is dev-only and post-selection. By this worker's count, H21b has been read by 293 tries, and SimLingo's outcomes
  were read before scoring.
- The LDA citation is not in the citation ledger. Its record and abstract were verified on 2026-12-19; the body was not
  read. sklearn's batch variational LDA names Hoffman, Blei and Bach 2010 as its source
  (`results/h21/cite-audit-neurips-20261219-r26.md`).
- j109 was chosen after j108's score, from label-free output. This worker had read the post hoc findings that m15's
  small groups carry PedestriansOnRoad, and Ward makes uneven groups. So j109 is not blind to them.
- j108 and j109 share one codebook (128 codewords, seed 0). The codebook seed moves j108's groups (0.21 to 0.64), and
  refits of the codebook were not scored.
- Pair copies across seeds inflate route-level groupings on H21b (`results/h21/seed-repeat-inflation/report.md`).
- The tried count (292, 293) is this worker's own. The orchestrator reconciles it with the parallel j103 to j107.

## Files and cost

- `commands.sh` lists the commands in order (bash).
- `axes/` holds the sources, the pools and the rivals.
- `report-*.json` holds the sprint scores, and `rankavg-*.json` the rank-averaged scores.
- `*-labelfree.txt`, `*-score.txt` and `j109-scout.txt` hold the printed output.
- `j109_scout.py` is the label-free scout run after j108's score.
- `match.py`, `summary.py` and `floor.py` are copied from `results/h21/j76/`.

All times are measured wall-clock on the laptop CPU, while other jobs held the load average between 13 and 17:

| step | wall-clock | CPU |
|---|---|---|
| j108 label-free run | 6 min 0 s | 28 s |
| j108 score | 7 min 50 s | 2 s |
| scout | 9 min 6 s | 33 s |
| j109 label-free run (lower load) | 18.6 s | — |
| j109 score | 2.6 s | — |

After both scores, the current script was rerun on j108's settings. It reproduced `j108-source.json` exactly
(measured).
