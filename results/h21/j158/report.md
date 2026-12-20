# j158-j159: symbolic aggregate approximation (SAX) words of frame trajectories (exploratory, dev, H21b only)

Laptop worker 20261213-211855-26526, 2026-12-13. **No lead.** Neither scored row's rank-averaged difference from m23 has
its 95% interval above zero: j158 −0.086 [−0.221, +0.003] and j159 −0.090 [−0.237, +0.001] (both measured). So there
is no `heldout-protocol.md`. The family stopped after 2 of its 5 tries under its stop rule. By this worker's count H21b
has now been read by 314 tries (`origin/main` holds 311; j153 on an unlanded branch is 312). So nothing here is a
result. H27 was not read.

Comparing routes by coarse symbolic words of their recent trajectory gives a grouping unlike m23's, and it scores in
the same band as the other frame rows. j158 and j159 score 0.203 and 0.198 rank-averaged (measured), against m23's
0.288. They keep m23's level on CustomObstacles and Wall and lose PedestriansOnRoad, as j71 to j149 did.

## Which family, and why

`grep -i` in `VARIANTS.md` (2026-12-13) for symbolic, SAX, PAA, string, edit distance, Levenshtein and n-gram found
nothing. It found 18 DTW lines and 8 bag lines. So this is a new family.

SAX (Lin, Keogh, Lonardi and Chiu 2003, DMKD workshop, pp. 2-11; not in `upstream-99p/docs/CITATION_AUDIT.md`; record
and abstract verified 2026-12-19, body not read, `results/h21/cite-audit-neurips-20261219-r25.md`) turns a time series into a short word in two steps:

1. **Piecewise aggregate approximation (PAA)** cuts the series into w equal segments and keeps each segment's mean.
2. **Discretisation** maps each mean to one of a symbols. The cut points (breakpoints) split a standard normal
   distribution into a equally likely parts.

Two words are compared by MINDIST. It is 0 for equal or adjacent symbols, and it never exceeds the Euclidean distance
between the original series. So two routes are close when their trajectories have the same coarse shape. Noise smaller
than a segment or a symbol step costs nothing.

| family | what a route is | how two routes are compared |
|---|---|---|
| DTW, j53-j55 | its full sequence of frames | frame against frame, with time allowed to stretch inside a band |
| codebook bags, j108, j109, j123, j124; SOM j153 (unlanded) | counts of its frames per region of the whole 32-dimensional space | distance between count vectors; frame order is lost |
| Haar wavelet energy, j103-j104 | how much it moves at each time scale | Ward on log energies; where it sits and in which direction are dropped |
| **SAX, j158-j159** | **one word per component, in time order** | **sum over components of MINDIST; no alignment; differences inside one symbol step cost nothing** |

PAA means over segments of 2^j frames are the Haar approximation coefficients at level j, up to the factor √(2^j)
of the orthonormal transform. On a 50-frame route only j158's w = 25 (2-frame segments) gives such segments; w = 5
and 10 do not (wording corrected 2026-12-19, `results/h21/cite-audit-neurips-20261219-r25.md`; it said "w = 2^k segments", which holds only for
series of 2^m frames). j103 kept the detail energy, and SAX keeps the approximation itself, discretised.

## Method

The script is `src/discovery/j158_sax.py`. The tests are in `tests/test_j158_sax.py` (5 pass, measured). It uses numpy
and scipy and adds no dependency. `commands.sh` lists every command in order.

- **Cache keys (checked on the files).** `results/savio/f2d-h21b/pool/frames.npz` holds `frames` (593, 4, 50, 896,
  float16), `layers` [5, 8, 10, 20], `site` `driving_queries`, `n_frames` (21 to 50), `route_id`, `meta` and
  `ego_speed` (unused). `results/savio/f2d-h21b/pool/cache-w50.npz` holds `driving_queries` (593, 3, 24, 896). Index 1
  of its second axis is the 50-frame window mean, and m15 reads layer 8 of it.
- **Frames.** Each valid frame, `frames[:, layers.index(8), 50 − n_frames:]`, goes into m15's space (standardised PCA
  32) by j51's `m15_frame_clouds`, as in j123. That gives 29,279 frames for all 593 routes, 8,329 of them from the 174
  failing routes. W is every valid frame of a route (21 to 50, as j123). All 26 routes with fewer than 50 frames are
  failing routes. The script stops unless three gates pass: the two files agree on routes and outcomes; the frame
  space's route points equal m15's points (measured gap 0.000111); Ward on m15's points reproduces `m15-source.json`.
- **Words.** Each of the first d components is z-normalised with the mean and standard deviation of all valid frames
  of all 593 routes. No failure label enters. Each failing route's series is cut into w segments over its own valid
  frames. A frame split between two segments counts in each by its overlap. So a 21-frame route is stretched to the
  same w segments as a 50-frame one.
- **Distance and grouping.** The distance between two failing routes is the sum over the d components of MINDIST,
  √(n/w) · √(Σ cell²), with n fixed at 50. Average linkage on the 174 failing routes gives one tree, cut on m15's
  schedule (cuts 2, 3, 5, then more until 10 distinct axes). The source is pooled round-robin with whole-route L8,
  source first.
- **j158.** d, w and a come from a label-free rule committed before any H21b output (`f60a14d`). The rule takes three
  steps:
  1. w is the fewest segments in 5, 10 and 25 whose PAA keeps at least half of the within-route variance.
  2. a is the smallest alphabet in 3, 4, 5, 6, 8 and 10 at which the median component has at most half of the failing
     pairs at MINDIST 0.
  3. d is chosen from 4, 8, 16 and 32. The rule takes the d with the fewest groups of 1 or 2 routes over cuts 2 to 12,
     then the highest stability, then the larger d.

  The rule reads no m15 or m23 match. It chose d = 32, w = 5 and a = 3.
- **j159.** One change: w = 10, with d = 32 and a = 3 kept (`--fixed 32 10 3`). The rule was committed (`0299563`)
  before any j159 output. The reason is label-free. Both of the rule's first two steps only just passed their lines.
  Of the two, only w moved the grouping in j158's report-only output.

The tests check five things:

- The breakpoints for a = 4 are the standard normal quartiles. The breakpoints for a = 3 are its terciles.
- PAA of a constant series is constant at lengths 50, 23 and 21.
- MINDIST of a word to itself is 0. On random z-normalised walks it never exceeds the Euclidean distance, at 4 lengths
  and 5 alphabets.
- Failing routes of three planted trajectory shapes are grouped back exactly at cut 3, in 3 of 3 draws.
- The source is deterministic and holds failing routes only. Reordering the passing routes does not change it.

## Label-free checks before each score (measured)

The rule's numbers, from j158's run:

| step | candidates | measured | chosen |
|---|---|---|---|
| w: within-route variance PAA keeps | 5 / 10 / 25 segments | 0.518 / 0.699 / 0.878 | 5 (line 0.5) |
| a: median share of failing pairs at MINDIST 0, per component | 3 / 4 / 5 / 6 / 8 / 10 | 0.484 / 0.244 / 0.132 / 0.086 / 0.038 / 0.021 | 3 (line 0.5) |
| d: groups of 1 or 2 routes, cuts 2 to 12 | 4 / 8 / 16 / 32 | 20 / 3 / 3 / 2 | 32 |
| d: stability, 80% subsamples | 4 / 8 / 16 / 32 | 0.83 / 0.84 / 0.89 / 0.96 | |

| check | j158 (d 32, w 5, a 3) | j159 (d 32, w 10, a 3) |
|---|---|---|
| symbol use over failing routes | 0.31, 0.38, 0.32 | 0.32, 0.35, 0.33 |
| distinct whole words (of 174) | 174 | 174 |
| distinct words per component, median (range) | 70.5 (38 to 90) | 133 (75 to 156) |
| pairs at distance 0 (of 15,051) | 77 | 43 |
| MINDIST over the PAA distance it bounds, median | 0.22 | 0.24 |
| Spearman, SAX distance with m15 point distance | 0.44 | 0.28 |
| cut 2 / cut 5 group sizes | 171, 3 / 114, 38, 12, 7, 3 | 170, 4 / 152, 11, 5, 4, 2 |
| groups of 1 or 2 routes, cuts 2 to 12 | 2 | 22 |
| source sizes | 171, 3, 159, 12, 114, 38, 7, 106, 8, 101 | 170, 4, 165, 5, 152, 11, 2, 138, 14, 2 |
| stability, 80% subsamples, median | 0.96 | 1.00 |
| co-membership Spearman with m15's (Ward's) / m23's | 0.20 / −0.01 | −0.05 / −0.04 |
| m15's 7-, 8-, 4-, 3-route groups in the source | 0.18, 0.21, 0.11, 0.08 | 0.05, 0.06, 0.03, 0.02 |
| pool sizes | 171, 3, 8, 12, 12, 114, 116, 38, 38, 7 | 170, 4, 8, 5, 12, 116, 11, 38, 2, 5 |
| m23's axes in the pool | 0.94, 0.25, 1.00, 0.21, 1.00, 1.00, 0.49, 1.00, 0.11, 0.62 | 0.94, 0.25, 1.00, 0.08, 1.00, 1.00, 0.49, 1.00, 0.03, 1.00 |

- **The words tell routes apart.** Every failing route has its own word in both rows. The symbols are used about
  equally often, so the Gaussian breakpoints suit the pool-normalised data.
- **The discretisation is coarse.** MINDIST keeps about a quarter of the PAA distance (median 0.22 and 0.24), as
  expected for 3 symbols.
- **Average linkage peels small groups off one large group.** It does so less sharply than j53 did. At cut 5, j158
  has 114, 38, 12, 7, 3, against j53's 161, 5, 3 and more. j159 peels harder.
- **The 26 short, stretched routes do not drive the small groups.** All 26 stay in j158's large group at every cut,
  and none is in a group under 38 routes.
- **The grouping is stable and unlike m23's.** Stability is 0.96 and 1.00, and co-membership with m23's is about 0.

## Scores (measured, H21b, 593 routes, 174 failing)

Scoring follows `results/h21/j123/commands.sh`. It uses the pair manifest with the `-sNN` suffix stripped and 2,000
pair replicates. Brackets are 95% intervals, and p is one-sided. The floor-ratio margin is freeze-rule candidate B,
from `floor.py`. It is descriptive and did not enter any decision.

| id | top-10 (CustomObstacles / Wall / PedestriansOnRoad) | top-10 minus B3-behaviour | top-10 minus m23 | rank-averaged (per unit), minus B3-behaviour / minus m23 | floor ratio; margin over m23 | methods tried |
|---|---|---|---|---|---|---|
| j158 | 0.286 (0.210 / 0.529 / 0.119) | +0.134 [−0.000, +0.298], p 0.025 | −0.108 [−0.285, +0.013], p 0.921 | 0.203 (0.185 / 0.350 / 0.073): +0.087 [+0.003, +0.189] / −0.086 [−0.221, +0.003] | 1.684; −0.424 [−1.311, +0.549] | 311 + 2 |
| j159 | 0.269 (0.210 / 0.529 / 0.068) | +0.117 [−0.025, +0.276], p 0.062 | −0.125 [−0.318, +0.000], p 1.000 | 0.198 (0.187 / 0.351 / 0.058): +0.083 [−0.005, +0.182] / −0.090 [−0.237, +0.001] | 1.400; −0.708 [−1.589, +0.354] | 311 + 3 |

The rivals were scored on the same manifest and bootstrap. m23 is at 0.288 rank-averaged (0.189 / 0.351 / 0.325;
top-10 0.395). B3-behaviour is at 0.116 and B3-infraction at 0.252. Both rows have a recall at Jaccard 0.5 of 0.33.
j158's decoy hit rate is 0.1, and j159's is 0.0.

## Reading

- **SAX words do not group failing routes better than m23 on H21b.** Both rows are below m23 at the point estimate,
  and both intervals include zero. j158 is above B3-behaviour on the rank-averaged score, with an interval above zero.
  j159's interval reaches just below zero.
- **A different grouping, the same score band.** The SAX groupings share almost nothing with m23's (co-membership
  Spearman about 0), yet they keep CustomObstacles and Wall at m23's level. Those top-10 values, 0.210 and 0.529, are
  the ones the whole-route L8 view gives (VARIANTS.md, j53 section), and every pooled row shares its axes. This worker
  did not check which pooled axis gives them. PedestriansOnRoad drops to 0.119 and 0.068 top-10, against m23's 0.444.
- **Finer segments did not help.** j159's 5-frame segments made a word closer to the raw trajectory. It peeled more
  near-singletons and scored the same (0.198 against 0.203).
- **The frame rows sit in one band.** DTW under Ward (j54, j55), the codebook bags (j108, j109, j123, j124), the
  wavelet rows (j103, j104), the frame mixtures (j128 to j149) and this family score 0.17 to 0.22 rank-averaged
  (measured, from their reports and rows). j153's self-organising map scores 0.201 on its unlanded branch (measured
  there). Only j53 (average-linkage DTW, 0.263) came closer, and its pool equalled j51's in 9 of 10 axes.
- **The floor ratio agrees in sign.** Both margins are negative, and both intervals reach above zero.

## Why the family stopped

The stop rule (copied from j123) stops after two tries at or below m23 whose intervals include or are below zero, with
no label-free sign of a different grouping.

- **j159 was the label-free sign that j158 left, and it scored the same.**
- **a also sat on its line, but changing it would not change the pool.** At w = 5, a = 4 changes only source axis 9
  (matched at 0.07), which is outside the pool.
- **One variation remains that groups differently: d = 8.** At d = 8, cut 2 splits the routes 138 and 36, against
  171 and 3 at d = 32. The rule's d step passed it over by one near-singleton (3 against 2). This worker does not count
  it as a new sign, for three reasons. It is the third edge of the same fixed rule. Both earlier tries already moved
  along this rule. No output after j158 pointed to it. The orchestrator may judge otherwise.

## Not run

- **d = 8 or 16.** See above.
- **Per-route z-normalisation (classic SAX).** It would compare shape only, with no level and no scale. j55 asked
  that question with DTW on centred trajectories and scored 0.190. Nothing in the label-free output points to it.
- **End-aligned segments instead of stretching short routes.** The 26 stretched routes all stay in the large group,
  so the label-free output gives no reason.
- **Another linkage.** MINDIST is not a metric. With a = 3, symbols 1 and 3 are apart while each is at 0 from symbol
  2. So Ward, which assumes Euclidean distances, has no footing here.

## Limits

- This is dev-only and post-selection. By this worker's count, H21b has been read by 314 tries. SimLingo's outcomes
  were read before scoring.
- The SAX citation (Lin, Keogh, Lonardi and Chiu 2003) is not in the citation ledger. Its record and abstract were
  verified on 2026-12-19, and the Gaussian breakpoints match the authors' code snippet on Keogh's SAX page; the body
  was not read. Splitting a frame between two segments is this script's way of handling lengths that w does not
  divide. That page credits a generalised SAX code for that case to Li Wei; the code was not read, so whether it does
  the same is unverified (`results/h21/cite-audit-neurips-20261219-r25.md`).
- The rule's w and a choices sit on their lines (0.518 against 0.5, 0.484 against 0.5), so they are fragile.
- j159 was chosen after j158's score. Its reason is label-free, and its rule was committed before its output. But its
  author had read j158's score and the post hoc findings on m15's small groups.
- The report-only output printed m15-match numbers only for the chosen setting, not for the neighbouring settings.
  The rule never read them.
- Short routes are stretched to the same w segments, so a segment covers a shorter time on them. All 26 are failing
  routes.
- Pair copies across seeds inflate route-level groupings on H21b (`results/h21/seed-repeat-inflation/report.md`).
- The tried count is this worker's own. `origin/main` (`f482bef`) holds 311, and j153 on
  `origin/lw/20261213-160247-19876` (`f2a2ace`) is scored but not landed. That was the only `origin/lw/*` branch
  ahead of main with a new row (fetched 2026-12-13). The orchestrator reconciles.

## Files and cost

- `commands.sh` lists the commands in order (bash).
- `axes/` holds the sources, the pools and the rivals.
- `report-*.json` holds the sprint scores, and `rankavg-*.json` the rank-averaged scores.
- `*-labelfree.txt` and `*-score.txt` hold the printed output.
- `match.py`, `summary.py` and `floor.py` are copied from `results/h21/j123/`.

All times are measured wall-clock on the laptop CPU:

| step | wall-clock |
|---|---|
| j158 label-free run, rule included | 4.8 s |
| j158 score | 3.8 s |
| j159 label-free run | 3.0 s |
| j159 score | 2.5 s |
