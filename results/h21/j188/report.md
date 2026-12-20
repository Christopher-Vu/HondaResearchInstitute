# j188-j189: density-peak clustering with a k-nearest-neighbour density (exploratory, dev, H21b only)

Laptop worker 20261214-194500-a32 (task A32), 2026-12-14. **No lead.** Neither scored row's rank-averaged difference
from m23 has its 95% interval above zero: j188 −0.092 [−0.234, +0.006] and j189 −0.134 [−0.276, −0.025] (both
measured). There is no `heldout-protocol.md`, and H27 was not read. The family stopped after 2 of its 5 tries under its
stop rule. H21b has now been read by 323 tries (`origin/main` `f54aa73` holds 321; j188 and j189 are tries 322 and 323;
another worker uses 327 and up, so the orchestrator may renumber). So nothing here is a result.

The method built what it was meant to build: small separate groups, with no groups of 1 or 2 routes. It still scored
in the same band as the other rows, 0.197 and 0.154 rank-averaged, against m23's 0.288. Both rows keep m23's level on
Wall and CustomObstacles and lose PedestriansOnRoad. m15's 4-route group is one of the method's own groups, but the
method ranks it last of ten.

## Which family, and why

`grep -i` in `VARIANTS.md` and the repo (2026-12-14) for density peak, Rodriguez, Laio, quick shift and mode seeking
found nothing. HDBSCAN (j15, m03), OPTICS (j98-j99), self-tuning diffusion maps (j78-j79) and community detection
(j67-j68) are tried. The brief's two examples were close to tried families. Spectral clustering with a local-scaling
kernel is close to j78, which used the same self-tuning kernel. HDBSCAN on m15's space is close to OPTICS (j98), which
runs on m15's exact points. j98 also showed that m15's 4-route group is the least dense group in OPTICS's hierarchy. So
a method that rewards density alone would not keep it.

Density-peak clustering (Rodriguez and Laio 2014, Science 344:1492-1496) gives each route two numbers. rho is its
density, and delta is its distance to the nearest denser route. Each route points to that denser route, which makes one
tree. The routes with the largest gamma = rho × delta become centres, and every route joins the centre that its chain of
pointers reaches. Attribution corrected 2026-12-14 (`results/h21/cite-audit-methods-20261214-r22.md`): the record and
abstract are verified, and the method is partly verified from secondary sources. The 2014 paper picks centres on a plot
of rho against delta; ranking them by gamma is how its authors ran it in a later comparison. The authors' released
June 2014 code (`cluster_dp.m`, read 2026-12-19) agrees: it computes gamma, but the user draws a rectangle on the
decision graph, and the centres are the routes above its rho and delta thresholds. So ranking by gamma is this report's
rule, not the 2014 method (attribution corrected 2026-12-19, `results/h21/cite-audit-neurips-20261219-r25.md`). Du, Ding and Jia 2016
(DPC-KNN, Knowledge-Based Systems 99:135-145) replaced the paper's cutoff count by a k-nearest-neighbour density, but
their density is, by a secondary source, exp(−mean squared distance to the k nearest neighbours). The rho = 1 / d_3 used
here is this report's own choice, not DPC-KNN's formula.

**The mechanistic reason, written before any H21b output (commit `b38a556`).** Ward splits two groups at a height of
sqrt(2 n_a n_b / (n_a + n_b)) times the distance between their means. So a group of 4 routes must lie about sqrt(n)
times further out than a large group before Ward splits it at the same cut. Take rho = 1 / d_3, where d_3 is the
distance to a route's 3rd nearest failing route. Then gamma = delta / d_3. This is the gap from a route to the nearest
denser route, counted in the route's own neighbour spacings. For a group of 4 routes or more, d_3 is set by the spacing
inside the group, so the group's size does not enter. A lone outlier has d_3 close to its gap, so its gamma is near 1.
In a synthetic check (planted data only, no H21b), this version split a planted 4-route group at cut 2 to 4, and Ward
split it at cut 3 to 12. A Gaussian-kernel density split it late or never, because that density counts neighbours
and so favours big groups. (Attribution corrected 2026-12-14 and 2026-12-19: this was called "the original paper's" density.
It is the default density of the authors' released June 2014 code, `cluster_dp.m`, which sums exp(−(d/d_c)²) with d_c
at the 2% point of the pairwise distances and leaves a cutoff count commented out. Secondary sources say the paper's
own text gives a cutoff count; the paper was not read. `results/h21/cite-audit-neurips-20261219-r25.md`.) `tests/test_j188_dpeaks.py` keeps this check.

The brief asked for this kind of family because m15's 4-route group carries m23's PedestriansOnRoad score. So the
family and k = 3 were chosen with a fact that came from the labels, but the rule itself reads no label and no match to
m15 or m23.

## Method

- **Script:** `src/discovery/j188_dpeaks.py`. **Tests:** `tests/test_j188_dpeaks.py` (5 pass, measured). It uses numpy and scipy and adds no dependency.
- **Inputs:** cache keys as j123. `results/savio/f2d-h21b/pool/cache-w50.npz` holds `driving_queries` (593, 3, 24,
  896), where index 1 is the 50-frame window mean, plus `route_id` and `meta`. The points are m15's exact Ward input
  (j91's `m15_points`: L8, standardised, PCA 32 on all routes, scores standardised), so only the grouping changes.
- **Gate:** Ward on the same points must reproduce `m15-source.json`, and it did. Density peaks has no setting at which
  it turns into Ward, so no stronger gate exists. The report says so rather than leave it out.
- **j188 (the rule):** k = 3, centres ranked by gamma, nested partitions on m15's cut schedule (k = 2, 3, 5, then on
  until 10 distinct axes), pooled with whole-route L8 with the source first.
- **j189 (one change; recipe `5fd9fc6`, committed before its output):** the axes are the 10 groups of the k = 10
  partition, in gamma order. The label-free reason: under m15's schedule, 4 of j188's 10 source axes were nested
  copies of one remainder group (165, 145, 137 and 131 routes; pairwise Jaccard 0.79 to 0.96). The round-robin pool
  takes only the source's first 5 axes, so the separate groups the method itself ranked next never reached the pool.

## Label-free output before each score (measured)

| check | j188 | j189 |
|---|---|---|
| d_3 quantiles 0/50/100% (median pairwise distance 8.83) | 0.97 / 4.41 / 13.00 | same tree |
| top-10 gamma | 14.4, 7.06, 4.38, 3.48, 2.46, 2.28, 2.04, 1.98, 1.87, 1.70 | same |
| groups of 1 or 2 routes, cuts 2 to 12 | 0 | 0 |
| source sizes | 165, 9, 145, 20, 137, 12, 8, 8, 131, 6 | 7, 9, 12, 8, 8, 6, 5, 110, 5, 4 |
| stability, 80% subsamples, median | 0.815 | 0.70 |
| co-membership Spearman with m15's (Ward's) | 0.44 | 0.39 |
| m15's 8-, 7-, 4-, 3-route groups in the source | 1.00, 0.05, 0.03, 0.02 | 1.00, 0.57, **1.00 (axis 10)**, 0.03 |
| pool sizes | 165, 9, 8, 20, 12, 116, 12, 38, 8, 5 | 7, 166, 9, 8, 12, 8, 12, 8, 116, 6 |
| m23's 4-route axis in the pool | 0.03 | 0.03 |

In the density-peak tree, m15's 4-route group is one centre's whole group. Its delta is 11.47, the second-largest of
all 174 routes after the root's 13.96. But its d_3 of 6.76 makes it the least dense of the top-10 centres, so its gamma
of 1.70 ranks 10th. Under m15's schedule it never reaches the source. Under centre order it is the source's 10th axis,
which the pool does not reach.

## Scores (measured, H21b, 593 routes, 174 failing)

Scoring is as in `results/h21/j183/commands.sh`: the pair manifest with the `-sNN` suffix stripped, 2,000 pair
replicates, the rank-averaged score by `score_views.py`, and the floor ratio by `floor.py`. The floor ratio is
descriptive only.

| id | top-10 (CustomObstacles / Wall / PedestriansOnRoad) | top-10 minus B3-behaviour / minus m23 | rank-averaged (per unit) | rank-averaged minus B3-behaviour / minus m23 | floor ratio; margin over m23 | try |
|---|---|---|---|---|---|---|
| j188 | 0.269 (0.210 / 0.529 / 0.068) | +0.117 [−0.021, +0.278] / −0.125 [−0.315, +0.004] | 0.197 (0.179 / 0.352 / 0.059) | +0.081 [−0.005, +0.183] / −0.092 [−0.234, +0.006] | 1.303; −0.804 [−1.606, −0.106] | 322 |
| j189 | 0.266 (0.214 / 0.529 / 0.054) | +0.114 [−0.019, +0.291] / −0.129 [−0.284, +0.046] | 0.154 (0.161 / 0.254 / 0.049) | +0.039 [−0.017, +0.108] / −0.134 [−0.276, −0.025] | 1.369; −0.739 [−1.540, +0.088] | 323 |

On the same run the rivals score: m23 0.288 rank-averaged (0.189 / 0.351 / 0.325) and 0.395 top-10; B3-behaviour
0.116; B3-infraction 0.252. Both rows have a recall at Jaccard 0.5 of 0.33 and a decoy hit rate of 0.0.

## Reading

- **Density peaks does not group failing routes better than m23 on H21b.** j188 is below m23 with an interval that
  includes zero. j189's interval lies wholly below zero. Neither row clears B3-behaviour on the rank-averaged score.
- **Small separate groups are not enough by themselves.** j189's source is almost all small groups: 9 of its 10 axes
  hold 4 to 12 routes. Its CustomObstacles and Wall scores fell at the rank-averaged level (0.161 and 0.254, against
  j188's 0.179 and 0.352), and its PedestriansOnRoad score did not rise.
- **The pattern in the brief holds again.** Wall stays at m23's level and PedestriansOnRoad is lost. The one group that
  carries PedestriansOnRoad is isolated (large delta) but sparse (large d_3). Any method that weights density ranks it
  low, as OPTICS did in j99 and as gamma does here.

## Why the family stopped

The stop rule (copied from j183): two tries at or below m23 whose intervals include or are below zero, with no
label-free sign of a different grouping. The only moves the output points to are ranking centres by delta alone, or
giving the source more pool places. Either one would put m15's own 4-route group back in the pool. That is the
situation in j68 and j99: an order that converges on m15's small groups, chosen because the scores already read show
that those groups carry PedestriansOnRoad. So it would fit the score, and it was not run.

## Limits

- This is dev-only and post-selection. H21b has now been read by 323 tries, and SimLingo's outcomes were read before
  scoring.
- The family and k = 3 were chosen knowing that m15's 4-route group matters, which is a fact derived from the labels.
- j189 was chosen after j188's score. Its reason is label-free and its row was committed before its output, but its
  author had read j188's score.
- The citations (Rodriguez and Laio 2014; Du et al. 2016) are not in the citation ledger. Their records are verified
  and their method claims partly verified from secondary sources; neither body was read. rho = 1 / d_3 is not
  DPC-KNN's formula (attribution corrected 2026-12-14, `results/h21/cite-audit-methods-20261214-r22.md`).
- Pair copies across seeds inflate route-level groupings on H21b (`results/h21/seed-repeat-inflation/report.md`).

## Files and cost

`commands.sh` lists the commands in order. `axes/` holds the sources, the pools and the rivals; `report-*.json`
holds the sprint scores and `rankavg-*.json` the rank-averaged scores; `*-labelfree.txt` and `*-score.txt` hold the
printed output. `match.py`, `summary.py` and `floor.py` are copied from `results/h21/j123/`. All times are measured
wall-clock on the laptop CPU: the label-free run took 1.9 s, and scoring took 2.3 s per row.
