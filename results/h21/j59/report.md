# j59-j61: persistent homology of each route's frame cloud (exploratory, dev, H21b only)

Laptop worker 20261209-101616-17680, 2026-12-09. **No lead.** No row's rank-averaged difference from m23 has its 95%
interval above zero: j59 −0.108 [−0.248, −0.001], j60 −0.082 [−0.201, +0.000] and j61 −0.101 [−0.244, −0.002] (all
measured). j59 and j61 rank below m23. So there is no `heldout-protocol.md`. H21b has now been read by 264 tries, so
nothing here is a result. H27 was not read.

## Which family, and why

Persistent homology describes how a cloud of points is connected as a distance scale grows. Its 0-dimensional bars
(H0) record when clumps and branches of the cloud merge. Its 1-dimensional bars (H1) record which loops open and when
they fill in. On 2026-12-09, `grep -i` for topolog, persisten, homolog, ripser and betti in `VARIANTS.md` found
nothing. The nearest earlier rows are j52, which compared how two centred clouds spread along random directions, and
j56-j58, which read the linear rule from one frame to the next.

## Method

The script is `docs/research/experiments/f2d-dev-simlingo/j59_topo.py`. No persistence library is installed (ripser,
gudhi, giotto-tda, persim and dionysus were checked), and installing one needs the network, so the script computes
persistence itself with numpy and scipy:

- **Clouds.** Each failing route is the cloud of its valid frames in `frames.npz` (L8 `driving_queries`, the last
  W = 50 frames at most, 21 to 50), in m15's PCA 32, exactly as j51, j53 and j56.
- **H0.** Kruskal's union-find over the edges sorted by length. The edges that join two components are the H0 deaths.
- **H1.** The standard reduction over Z/2 of the triangle boundary matrix of the Vietoris-Rips complex. Triangles are
  built only up to the enclosing radius, the smallest over points of the largest distance from that point. There the
  complex is a cone, so every loop has closed. The code asserts this.
- **Feature.** Each diagram becomes a persistence landscape: 5 layers sampled at 50 radii from 0 to the largest finite
  death over all failing routes. The H0 and H1 blocks are each centred and scaled to unit total variance. The distance
  is Euclidean, so Ward linkage (m15's and m23's) is exact. Ward at k = 2, 3 and 5, continued to 10 distinct axes, is
  pooled round-robin with whole-route L8, the window source first.

The tests are in `tests/test_j59_topo.py`:

- 12 points on a circle give one long loop, from the neighbour chord 2 sin(π/12) to √3.
- On random clouds the H1 bars agree with brute-force Z/2 Betti numbers at every radius, including past the
  enclosing radius.
- H0 deaths equal single-linkage heights, also when two frames are identical.
- The landscape of one bar is a tent, and missing layers are zero.

## Label-free checks before each score

| id | Spearman with mean distance | with spread difference | best-match Jaccard to m15's axes | m15's 7 / 8 / 4 / 3-route axes matched at |
|---|---|---|---|---|
| j59 | 0.06 | 0.35 | 0.01 to 0.61 | 0.18 / 0.31 / 0.05 / 0.23 |
| j60 | 0.61 | 0.51 | 0.01 to 0.88 | 0.21 / 0.24 / 0.12 / 0.09 |
| j61 | 0.47 | 0.33 | 0.01 to 1.00 | 1.00 / 0.06 / 0.57 / 0.43 |

No row is above the 0.9 collapse line. Each route has a median of 9 H1 bars, and 1% of routes have none. The longest
loop lives a median 1.15. That is short next to the median largest H0 death (7.98) and the median cloud spread (7.56,
root mean square distance from the cloud's mean). So most loops are near the scale of frame-to-frame noise.

## Scores (measured, H21b, 593 routes, 174 failing)

Scoring is as in `results/h21/j56/commands.sh`, on the same pair manifest with the `-sNN` suffix stripped and 2,000
pair replicates. Brackets are 95% intervals, and p is one-sided.

| id | change | top-10 (CustomObstacles / Wall / PedestriansOnRoad) | minus B3-behaviour | minus m23 | minus B3-infraction | rank-averaged, minus B3-behaviour / minus m23 | methods tried |
|---|---|---|---|---|---|---|---|
| j59 | H0 + H1 landscapes, Ward | 0.269 (0.210 / 0.529 / 0.068); chance 0.125 | +0.117 [−0.017, +0.278], p 0.052 | −0.125 [−0.314, +0.004], p 0.939 | −0.018 [−0.171, +0.159], p 0.556 | 0.180: +0.065 [+0.006, +0.132] / −0.108 [−0.248, −0.001] | 261 + 1 |
| j60 | j59 beside m15's point, equal block weight | 0.290 (0.210 / 0.529 / 0.132); chance 0.124 | +0.138 [+0.008, +0.306], p 0.015 | −0.104 [−0.272, +0.015], p 0.901 | +0.003 [−0.142, +0.187], p 0.448 | 0.206: +0.091 [+0.013, +0.183] / −0.082 [−0.201, +0.000] | 261 + 2 |
| j61 | j60 without the H0 block (loops beside the point) | 0.269 (0.210 / 0.529 / 0.068); chance 0.121 | +0.117 [−0.021, +0.278], p 0.057 | −0.125 [−0.315, +0.010], p 0.933 | −0.018 [−0.175, +0.161], p 0.543 | 0.187: +0.071 [−0.000, +0.156] / −0.101 [−0.244, −0.002] | 261 + 3 |

The rivals are measured on the same manifest and bootstrap: m23 0.395 top-10 and 0.288 rank-averaged, B3-behaviour
0.152 and 0.116, B3-infraction 0.287 and 0.252. Recall at Jaccard 0.5 is 0.33 and the decoy hit rate is 0 in all
three rows.

## How each try was chosen

Each row was committed before its score: j59 in `ef564df`, j60 in `9063af0` and j61 in `5b666e8`.

- **j59** is the recipe as briefed.
- **j60** adds m15's point, because j59 was at chance on PedestriansOnRoad, as every location-blind row before it.
  j57 had asked the same of the DMD operator, but there the operator already ranked pairs 0.70 as the mean distance
  does. Here topology ranks them 0.06, so the two blocks bring different information.
- **Label-free check after j60's score** (`diag/j59-diag.json`; not scored, not a try). In j59 the H0 and H1 blocks
  carry equal weight and read different things (their pair distances rank 0.08 alike). H0 ranks pairs 0.52 as the
  spread difference does, and spread is what j52 read, at chance. H1 does not read spread (−0.05).
- **j61** therefore drops the H0 block and asks whether loops alone add to m15's location.

## Reading

- **The topology of a route's frame cloud does not carry failure type on this input.** Alone it is at chance on
  PedestriansOnRoad (0.068). Beside m15's point it pulls m23's window groups off the pedestrian axis (0.132 and
  0.068 against m23's 0.444), and the rank-averaged score falls below m23 or level with it at best.
- **Wall and CustomObstacles never move** (0.529 and 0.210 in every row). They come from the whole-route L8 view that
  every row pools.
- **The loops are small.** The longest loop is short next to the cloud's size, so the H1 landscape mostly reads noise
  in where consecutive frames land.
- **Why the batch stopped at 3 of the 5 allowed tries.** The family's questions are tested: branches and loops
  together (j59), with location added (j60), and loops with location (j61). The moves left are a time-delay
  embedding to make frame order count, clouds scaled to unit spread, loops alone without the point, and other
  landscape sizes. Each would choose a knob by its score, after three rows that were all far below m23 on
  PedestriansOnRoad.

## Unverified

- **Other settings.** Only L8, m15's whitened PCA 32, W = 50, 5 landscape layers and 50 radii were run.
- **Order of frames.** Rips persistence treats a route's frames as a set. A path-aware version (time-delay
  embedding, or time as a coordinate) was not run.
- **Stability.** How much a route's diagram changes when its frames are resampled was not checked.
- **Which axis gives m23 its 0.444.** j61's source contains m15's 7-route axis exactly, as its tenth group, so pooling
  leaves it out. Whether that is m23's pedestrian axis was not checked.
- **Citations.** Edelsbrunner, Letscher and Zomorodian 2002 (Discrete Comput. Geom. 28(4):511-533, the reduction)
  and Bubenik 2015 (JMLR 16(3):77-102, landscapes): records verified on 2026-12-20 (cite audit r28,
  `results/h21/cite-audit-neurips-20261220-r28.md`). The abstracts support the attributions ("fast algorithms for
  computing persistence"; "a new topological summary ... the persistence landscape"). The bodies were not read, so
  the tent formula of a landscape and Z/2 coefficients in the 2002 algorithm are from memory. The enclosing radius
  matches Ripser's code (the smallest over points of the largest distance).

## Files

- `axes/` holds the axis files. `j59-source.json`, `j60-source.json` and `j61-source.json` record the settings and
  the label-free diagnostics. In j60 and j61, `spearman_with_topology_distance` compares the joined distance with the
  topology block's own distance (both blocks in j60, H1 only in j61).
- `report-<id>.json` are the sprint reports, and `rankavg-<id>-vs-<rival>.json` are the rank-averaged reports.
- `diag.py` and `diag/j59-diag.json` hold the label-free block check quoted in j61's row.
- `match.py` and `summary.py` are copies of `results/h21/j56/`'s.
- `commands.sh` lists every command in order. Run it with bash, not zsh, because it relies on word splitting.
