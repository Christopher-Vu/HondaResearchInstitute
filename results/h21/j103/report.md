# j103-j104: multi-scale Haar wavelet energy of frame trajectories (exploratory, dev, H21b only)

Laptop worker 20261211-174713-22733, 2026-12-11. **No lead.** Neither scored row's rank-averaged difference from m23
has its 95% interval above zero: j103 −0.107 [−0.247, −0.004] and j104 −0.088 [−0.218, +0.017] (both measured). So
there is no `heldout-protocol.md`. The family stopped after 2 of its 5 tries under its stop rule. H21b has now been
read by 293 tries by this count (a parallel worker adds rows from j108, and the orchestrator reconciles the count), so
nothing here is a result. H27 was not read.

On the family's question, whether failure signal lives at one time scale, the answer on H21b is no sign of it. Failing
routes differ from passing ones by at most a quarter of a pooled standard deviation at any scale (measured). Grouping
by the spread of energy across scales did not beat m23.

## Which family, and why

Earlier families summarised a failing route's frames by means, covariances (j83), subspaces (j86), linear dynamics
(DMD, j56), slow features (j76), signatures (j62) and motifs (j71), but none by time scale. A wavelet energy profile
measures how much a route's activations move at each time scale, apart from where they sit. If a failure shows at one
scale, for example fast jitter before a crash or a slow drift, then routes that fail the same way should share a
profile. No earlier row uses wavelets (`grep -i` for wavelet, Haar and multi-scale, 2026-12-11).

## Method

The script is `src/discovery/j103_wavelet.py`; the tests are in `tests/test_j103_wavelet.py` (7 pass). It uses numpy
and scipy and adds no dependency (pywt is not installed).

- **Frames.** Each route is its valid `driving_queries` L8 frames (21 to 50; 26 of 174 failing routes have fewer than
  50). One RMS scale and unwhitened PCA 16 are fitted on every valid frame of all 593 routes, as j16 to j76 did.
- **Transform.** Each of the 16 component trajectories goes through a maximal-overlap (undecimated) Haar wavelet
  transform with 4 levels, at scales of 2, 4, 8 and 16 frames (0.5, 1, 2 and 4 s at 4 Hz). At level j, each frame that
  has 2^j frames up to it gives one detail coefficient. The coefficient is the sum of the last 2^(j−1) frames minus the
  sum of the 2^(j−1) frames before them, divided by √2^j. With this scaling, white noise has the same energy at every
  level. Only coefficients that lie wholly inside the route are kept. A route's energy at a level is its mean squared
  coefficient. That is 2^j times what Percival and Walden (2000) call the wavelet variance: their maximal-overlap
  filters divide by 2^j, not √2^j, so white noise of variance σ² has wavelet variance σ²/2^j there. The factor is the
  same for every route, so it drops out once each log energy is standardised, and the groups do not change (corrected
  2026-12-19; the book's record was verified and its body not read; `results/h21/cite-audit-neurips-20261219-r26.md`).
- **Why undecimated.** A decimated transform was written first and replaced before any H21b output. On 50 frames it
  leaves 3 coefficients at the 16-frame scale, and only 1 for a 21-frame route. In the planted test, that sampling
  noise, not the planted scale, set Ward's first split.
- **Profile and grouping.** A route's profile is the log of its 4 × 16 level energies, each standardised over all 593
  routes. Ward groups the 174 failing routes at m15's cut schedule (cuts 2, 3, 5, then more until 10 axes). The source
  is pooled round-robin with whole-route L8, the source first, so each try is m23 with only its source changed.
- **j103.** The defaults, committed in `28aeace` before any H21b output.
- **j104.** One change (`--shape`, committed in `e968771` before its output): each route's mean log energy over the 4
  levels is subtracted per component before standardising. The profile then keeps how a route's energy spreads across
  scales and drops how much the route moves. The reason came from j103's label-free output and a label-free scout run
  after j103's score (`j104_scout.py`, `j104-scout.txt`). j103's profile was mostly one number: the per-component mean
  over levels carried 0.892 of its variance, and its first principal component carried 0.756.

The planted tests show what the method can find. A sine along a random direction, planted in 8 of 60 white-noise
routes at the middle of one level's band, becomes exactly one of the first 4 axes in 5 of 5 draws at every level when
its amplitude is 4. At amplitude 2, Ward isolates the 8 routes in only 0 to 3 of 5 draws. When half the routes are
made 3 times louder, the plain profile never isolates the carriers (0 of 20 draws), and the shape profile isolates
them in 17 of 20 draws at amplitude 6.

## Label-free checks before each score (measured)

Ward on m15's own points reproduces `m15-source.json` exactly, for both rows; the script stops otherwise. Over all
routes, the detail energy is split 0.042, 0.086, 0.219 and 0.654 across the 2-, 4-, 8- and 16-frame scales, so most
movement is slow in this scaling, where white noise would give 0.25 at each scale. In Percival and Walden's scaling,
which splits the variance by scale, the same energies give about 0.19, 0.19, 0.25 and 0.37 (derived 2026-12-19 from the
rounded shares), so movement still grows with scale but the slowest scale holds about a third. The median over
components of the failing-minus-passing difference in log energy is −0.251, −0.222, −0.062 and +0.040 pooled standard
deviations at those scales. So failing routes move slightly less at fast scales and about the same at slow ones.

| id | source sizes | between-group share at cut 5, per level (2/4/8/16 frames) | stability, 80% subsamples, median | profile distance vs m15 distance (Spearman) | co-membership with Ward's | m15's 7-, 8-, 4-, 3-route groups in the source | m23's 7-, 8-, 4-route axes in the pool |
|---|---|---|---|---|---|---|---|
| j103 | 149, 25, 15, 10, 90, 35, 24, 67, 23, 46 | 0.80 / 0.81 / 0.74 / 0.66 | 0.83 | 0.69 | 0.31 | 0.21, 0.38, 0.17, 0.30 | 0.25, 0.38, 0.03 |
| j104 | 138, 36, 89, 49, 41, 27, 21, 18, 3, 30 | 0.49 / 0.24 / 0.43 / 0.32 | 0.79 | 0.34 | 0.18 | 0.10, 0.13, 0.11, 0.07 | 0.25, 0.07, 0.11 |

- Neither row has a run of near-singletons. j103's Ward groups never fall below 3 routes at any cut from 2 to 12.
  j104 has a 3-route group from cut 6 and a 2-route group at cut 12. Its 3-route axis does not survive subsampling
  (0.11).
- Neither source collapses to m15's grouping. The co-membership Spearman with route-mean distance is 0.45 for j103 and
  0.19 for j104, against Ward's yardstick of 0.59.
- All 26 routes with fewer than 50 frames sit in the largest axis of each source. They also make up 11 of j103's
  35-route axis and 13 of j104's 27-route axis. So route length is part of what the profile sees.
- j104's source matches j103's at only 0.20 to 0.67, so the shape profile gives a different grouping.

## Scores (measured, H21b, 593 routes, 174 failing)

Scoring follows `results/h21/j98/commands.sh`: the pair manifest with the `-sNN` suffix stripped, and 2,000 pair
replicates. Brackets are 95% intervals, and p is one-sided. The floor-ratio margin is freeze-rule candidate B, from
`floor.py`. It is descriptive and did not enter any decision.

| id | top-10 (CustomObstacles / Wall / PedestriansOnRoad) | minus B3-behaviour | minus m23 | rank-averaged (per unit), minus B3-behaviour / minus m23 | floor ratio; margin over m23 | methods tried |
|---|---|---|---|---|---|---|
| j103 | 0.269 (0.210 / 0.529 / 0.068) | +0.117 [−0.018, +0.281], p 0.053 | −0.125 [−0.310, +0.010], p 0.949 | 0.182 (0.173 / 0.312 / 0.061): +0.066 [−0.003, +0.151] / −0.107 [−0.247, −0.004] | 1.811; −0.296 [−1.063, +0.454] | 291 + 1 |
| j104 | 0.295 (0.231 / 0.529 / 0.125) | +0.143 [+0.026, +0.306], p 0.005 | −0.100 [−0.248, +0.047], p 0.848 | 0.201 (0.212 / 0.281 / 0.108): +0.085 [+0.022, +0.163] / −0.088 [−0.218, +0.017] | 1.383; −0.725 [−1.460, +0.081] | 291 + 2 |

The rivals, scored on the same manifest and bootstrap, are m23 at 0.288 rank-averaged (0.189 / 0.351 / 0.325; top-10
0.395), B3-behaviour at 0.116 and B3-infraction at 0.252. Both rows have a recall at Jaccard 0.5 of 0.33 and a decoy
hit rate of 0.0.

## Reading

- **Wavelet energy does not group failing routes better than m23 on H21b.** Both rows are below m23 at the point
  estimate on the rank-averaged score, and j103's interval is wholly below zero.
- **j103 grouped routes by how much they move, not by scale.** One factor carried most of its profile, and the split
  was strong at every level (0.66 to 0.81). It repeats the j71 to j99 pattern: it keeps Wall at m23's top-10 level
  and loses PedestriansOnRoad.
- **The shape profile helps a little but not enough.** j104 beats B3-behaviour with an interval above zero, and it is
  above m23 on CustomObstacles at the rank-averaged level (0.212 against 0.189, descriptive). It is lower on Wall
  (0.281 against 0.351) and far lower on PedestriansOnRoad (0.108 against 0.325). Neither source holds m15's 7-, 8-
  and 4-route groups, which give m23 its PedestriansOnRoad score.
- **The floor ratio agrees in sign.** Both margins are negative at the point estimate, and both intervals include
  zero.

## Not run

- **A profile from one level only.** This is the direct form of "does failure live at one scale?". But it would pick
  one of four scales after two scores. The only label-free pointer is the failing-minus-passing difference, which is at
  most −0.25 standard deviations (2 frames), and in j104 no level dominates the split (0.24 to 0.49). So the choice
  would fit the score.
- **More levels, Daubechies-2, or relative energy without the log.** Nothing in the label-free output points to one
  of them. With 50 frames, a fifth level (32 frames) would leave at most 19 coefficients and none for routes with
  fewer than 32 frames.

## Limits

- This is dev-only and post-selection. H21b has been read by 293 tries by this count, and SimLingo's outcomes were read
  before scoring.
- The wavelet-variance citation is not in the citation ledger. The book's record was verified on 2026-12-19; the book
  was not read, and the 2^j scaling was checked against waveslim's MODWT code.
- The two rows share their frames, transform and Ward grouping, so they are not two independent tests of wavelet
  energy.
- Route length enters the profile. Routes with fewer frames have fewer coefficients at every level, so their energy
  estimates are noisier, and the 26 short failing routes cluster in a few axes.
- The tried count (292, 293) is this worker's own. The orchestrator reconciles it with the parallel j108 to j112.

## Files and cost

- `commands.sh` lists the commands in order (bash).
- `axes/` holds the sources, the pools and the rivals.
- `report-*.json` holds the sprint scores, and `rankavg-*.json` the rank-averaged scores.
- `*-labelfree.txt`, `*-score.txt` and `j104-scout.txt` hold the printed output.
- `j104_scout.py` is the label-free scout run after j103's score.
- `match.py`, `summary.py` and `floor.py` are copied from `results/h21/j98/`.

Each label-free run took 1 to 4 min of wall-clock time but only 3 to 4 s of CPU. The rest was reading `frames.npz`
while other jobs held the load average near 11. Each score took about 5 s (measured, on the laptop CPU).
