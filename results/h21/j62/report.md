# j62-j64: path signatures of each route's frame path (exploratory, dev, H21b only)

Laptop worker 20261209-142750-25572, 2026-12-09. **No lead.** No row's rank-averaged difference from m23 has its 95%
interval above zero: j62 −0.092 [−0.224, +0.012], j63 −0.088 [−0.234, +0.026] and j64 −0.092 [−0.220, −0.004] (all
measured). j64 ranks below m23. So there is no `heldout-protocol.md`. H21b has now been read by 267 tries, so nothing
here is a result. H27 was not read.

## Which family, and why

j59's report names "a version that uses the order of frames" as not run, and `grep -i` for signature, lead-lag and
iisig in `VARIANTS.md` found nothing on 2026-12-09. The path signature lists the iterated integrals of a path. Level 1
is the total increment. Level 2 holds the ordered products of increments; its antisymmetric part is the signed area
swept between each pair of coordinates, so it changes when frames are reordered. Level 3 holds ordered triples.
Persistence (j59-j61) read the frames as a set; DTW (j53-j55) aligned frames; DMD (j56-j58) fitted one linear rule.

## Method

The script is `docs/research/experiments/f2d-dev-simlingo/j62_sig.py`. iisignature, esig and signatory are not
installed, and installing needs the network, so levels 1 to 3 are computed in numpy by Chen's identity: the signature
of a concatenation is the tensor product of the pieces' signatures, and one linear piece with increment h has signature
exp(h) = (h, h²/2, h³/6).

- **Path.** Each failing route's valid frames in `frames.npz` (L8 `driving_queries`, last 50 frames at most), in m15's
  whitened PCA 32 exactly as j51, j56 and j59, cut to the first 6 components. A time channel (0 to 1) and a basepoint
  (the origin before the first frame) are added, so 7 channels.
- **Feature.** Levels 1 to 3 (7 + 49 + 343 numbers), each level a block centred and scaled to unit total variance
  (j56's `equal_blocks`). `--log` takes the tensor logarithm first. `--with-point` puts m15's point beside the
  signature at equal weight, as j57 and j60.
- **Grouping.** Euclidean distance, Ward at k = 2, 3, 5, continued to 10 distinct axes, pooled round-robin with
  whole-route L8, the window source first.

The tests are in `tests/test_j62_sig.py` (9 pass): the level-2 antisymmetric part equals the shoelace signed area; a
unit square has area 1; the signature of a concatenation equals the tensor product; splitting a segment changes
nothing; level 3 matches a fine Riemann sum; the log-signature of one segment is its increment, and of two segments
has level 2 equal to half their bracket; the lead-lag area is half the quadratic variation.

## Label-free checks before each score (measured)

| id | Spearman with mean distance | with shuffled-order feature | best-match Jaccard to m15's axes | m15's 7 / 8 / 4 / 3-route axes matched at |
|---|---|---|---|---|
| j62 | 0.06 | 0.57 | 0.04 to 0.71 | 0.20 / 0.16 / 0.11 / 0.09 |
| j63 | 0.03 | 0.60 | 0.04 to 0.93 | 0.09 / 0.07 / 0.05 / 0.04 |
| j64 | 0.71 | 0.77 | 0.04 to 1.00 | 0.50 / 1.00 / 0.12 / 0.55 |

No row is above the 0.9 collapse line. In j62 the area part carries 80% of level 2's variance. A check after j63's
score (`diag/j62-j63-diag.json`, not scored, not a try) found that the signature distance does not read size: Spearman
−0.03 (j62) and −0.05 (j63) with the difference in quadratic variation, −0.01 and −0.03 with path length, 0.27 and 0.23
with spread. It does read order: time-reversing every route gives Spearman 0.71 and 0.80 with the original. The
frames are smooth in time (median lag-1 autocorrelation 0.80 over the 6 kept components).

## Scores (measured, H21b, 593 routes, 174 failing)

Scoring is as in `results/h21/j59/commands.sh`: same pair manifest with the `-sNN` suffix stripped, 2,000 pair
replicates. Brackets are 95% intervals, and p is one-sided.

| id | change | top-10 (CustomObstacles / Wall / PedestriansOnRoad) | minus B3-behaviour | minus m23 | minus B3-infraction | rank-averaged, minus B3-behaviour / minus m23 | methods tried |
|---|---|---|---|---|---|---|---|
| j62 | signature, levels 1-3 | 0.309 (0.274 / 0.529 / 0.122); chance 0.122 | +0.156 [+0.029, +0.308], p 0.003 | −0.086 [−0.264, +0.048], p 0.788 | +0.022 [−0.119, +0.193], p 0.369 | 0.196: +0.081 [+0.021, +0.166] / −0.092 [−0.224, +0.012] | 264 + 1 |
| j63 | log-signature | 0.270 (0.210 / 0.529 / 0.071); chance 0.124 | +0.118 [−0.011, +0.285], p 0.036 | −0.124 [−0.313, +0.033], p 0.850 | −0.017 [−0.165, +0.174], p 0.488 | 0.200: +0.084 [+0.004, +0.189] / −0.088 [−0.234, +0.026] | 264 + 2 |
| j64 | log-signature beside m15's point | 0.294 (0.210 / 0.529 / 0.143); chance 0.123 | +0.142 [+0.010, +0.308], p 0.013 | −0.101 [−0.270, +0.017], p 0.914 | +0.007 [−0.142, +0.186], p 0.436 | 0.197: +0.081 [+0.010, +0.166] / −0.092 [−0.220, −0.004] | 264 + 3 |

The rivals on the same manifest and bootstrap: m23 0.288 rank-averaged, B3-behaviour 0.116, B3-infraction 0.252.
Recall at Jaccard 0.5 is 0.33 and the decoy hit rate 0.1 in all three rows.

## How each try was chosen

Each row was committed before its score: j62 in `a81208f`, j63 in `4e222b8`, j64 in `104d52d`.

- **j62** is the recipe as briefed (d = 6, levels 1 to 3, time channel and basepoint, fixed before any output).
- **j63** removes what the shuffle identity re-counts: the symmetric part of level 2 is fixed by level 1, so equal
  level weights partly re-weight the endpoint. The log-signature keeps only what each level adds.
- **j64** adds m15's point, because j62 and j63 were blind to location and near chance on PedestriansOnRoad, as every
  location-blind row before them. Lead-lag was set aside: it adds quadratic variation, a roughness size that the
  signature does not read now and that j52's spread reading (at chance) suggests is not where failure type is.

## Reading

- **The order of frames, as the signature reads it, does not carry failure type on this input.** Alone it is near
  chance on PedestriansOnRoad (0.122 and 0.071). Beside m15's point it pulls m23's window groups off the pedestrian
  axis (0.143 against m23's 0.444), as DMD (j57) and topology (j60) did.
- **Wall never moves** (0.529, from the whole-route view). CustomObstacles rose once, to 0.274 in j62. That is one
  gap in one row after reading scores, so it is not a finding.
- **Why the batch stopped at 3 of 5.** Under the stop rule, j63 and j64 both sit at or below m23, and j64's grouping
  moves back towards m15's (best match 1.00 and 0.93) instead of finding a new one. The moves left (lead-lag, other d,
  other level weights) would each pick a knob after reading scores.

## Unverified

- **Other settings.** Only d = 6, levels 1 to 3, a 0-to-1 time channel, a basepoint and equal level weights were run.
- **Lead-lag.** Implemented and tested but not run as a try.
- **Which axis gives m23 its 0.444.** j64's source contains m15's 8-route axis exactly, as its eighth group, so pooling
  leaves it out. Whether that is m23's pedestrian axis was not checked.
- **Citations.** Lyons 1998 (Rev. Mat. Iberoam. 14(2):215-310) and Chevyrev and Kormilitzin 2016
  (arXiv:1603.03788): records verified on 2026-12-20 (cite audit r28,
  `results/h21/cite-audit-neurips-20261220-r28.md`). The primer's arXiv HTML (v2) was read: Chen's identity
  (Theorem 1.3), the Lévy area as half the difference of the two mixed level-2 terms (eq. 12), the log-signature as
  the tensor logarithm, and the lead-lag area as half the quadratic variation all match this method's description.

## Files

- `axes/` holds the axis files. `j62-source.json`, `j63-source.json` and `j64-source.json` record settings and the
  label-free diagnostics.
- `report-<id>.json` are the sprint reports, and `rankavg-<id>-vs-<rival>.json` the rank-averaged reports.
- `diag.py` and `diag/j62-j63-diag.json` hold the label-free check quoted in j64's row.
- `match.py` and `summary.py` are copies of `results/h21/j59/`'s.
- `commands.sh` lists every command in order. Run it with bash, not zsh, because it relies on word splitting.
