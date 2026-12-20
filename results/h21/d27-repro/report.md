# D28: independent reproduction of D27's printed numbers (report)

**Descriptive.** Protocol: `protocol.md` (31abe4ef), committed before `score.py` existed. Scorer: `score.py`
(ef707954), written from the prose definitions without reading D27's `run.py` or any scorer it imports. Results:
`results.json` and `run.log` (f5a1fb18), committed before D27's `results.json` or `run.py` was opened. Comparison:
`compare.py`, `compare.json` (written after that). Nothing here chooses, tunes or adds a method, and H27 stays
`no_conclusion`. Dev data only; nothing read `gaps/sealed/` or any UniAD file.

## Answer

**D27 reproduces. No printed number mismatches, and the mock paper needs no change.**

- **207 numbers compared: 199 match within the protocol's tolerance and 8 are noise. None is a mismatch** (measured).
  The 71 numbers that have no randomness (every score, top-10 value, score contrast point, share and the two other
  pools' per-unit scores) agree with D27 to 6e-17. The 8 noise verdicts are all Monte Carlo statistics: 5 bootstrap
  interval ends and 3 per-unit floor ratios. Each is within 3√2 σ of D27, σ measured over five independent runs.
- **31 of 33 counts, sizes, ranks, unit lists and labels are equal** (measured): every pool count, every unit list,
  every best size (18, 17, 18, 18, joint 18), every best axis (rank, size, routes held) and both separated-pair sets.
  The two that differ are labels that sit on an edge band: D27's B3-behaviour three-seed floor label (D27 `edge`,
  here `includes` on the main run and `edge` on 3 of 5 runs) and D27's one top-10 edge pair (B3-infraction −
  img-mean-allseq, D27 lower end −0.0009, here −0.0025 to −0.0064 over five runs). Neither label is printed in the mock
  paper, and in both cases the interval end underneath them matches within tolerance.
- **The printed headline holds.** The mock paper prints m23's three-seed minus H21b ratio as +0.67 [−0.21, 1.38]
  (`docs/mock-paper/neurips/main.tex:696`). Here it is **+0.668 [−0.242, +1.429]** on the main run (seed 20261219),
  and the label is `includes` on all five runs. The point differs by 0.002 and the ends by 0.03 and 0.04, against a
  tolerance of 0.02 and 0.2. Over the five runs the ends spread from −0.273 to −0.179 and from +1.394 to +1.429. The
  printed numbers on the same line also hold: m23 three seeds 2.786 (D27 2.778, printed 2.78), m23 H21b 2.117 (2.107,
  printed 2.11), B3-infraction 2.113 and 2.387 (2.107 and 2.376, printed 2.11 and 2.38). All are within 0.02.

So a second computation, written from the prose alone and sharing no code or random stream with D27, gets the same
numbers. The printed gap does not rest on a bug in the shared scorers.

**One caveat for anyone reading the printed ratios.** The second decimal of a ratio carries the floor's Monte Carlo
noise. σ over five runs is about 0.006 for m23's ratio points, 0.01 to 0.07 for its interval ends, and 0.16 to 0.18
for B3-behaviour's upper end. So 2.78 against 2.79, or −0.21 against −0.24, is the same result. This is a property of
any 2,000-permutation floor, not a fault in D27.

## Run

- Main run seed 20261219; noise yardstick seeds 20261219 to 20261223 (five runs, as the protocol plans). 2,000
  bootstrap draws and 2,000 floor permutations per draw.
- **Time: 52 s per seed** on the laptop at 3 threads (`run.log`). The protocol's 15-minute limit was not reached, so
  the yardstick stays at five runs. The first attempt of the scorer (an unvectorised version that was not committed)
  took 961 s for one seed and was stopped. The committed `score.py` computes the same definitions with array
  operations; the protocol's definitions and random-number scheme did not change.
- The committed `score.py` was run again from a clean clone on 2026-12-19 and gave a byte-identical `results.json`
  (`git diff --quiet` on it after the rerun; that rerun took 65 to 84 s per seed, 6 min in all).
- `tests/test_d27_repro.py`: 10 passed. It checks on hand-computed cases the row score with weighted Jaccard, empty with
  empty scoring 0, the floor's blocks, the size grid, the units rule, the distinct-axes rule and the inclusive label
  band.

## Comparison

Verdicts follow `protocol.md`, Tolerance. Score-scale points 0.002, score-scale medians and ends 0.02; ratio-scale
points 0.02, ratio-scale medians and ends 0.2; counts, sizes, ranks, lists and labels exact. *noise* means outside
the tolerance but within 3√2 σ, σ the standard deviation over the five runs. D27 stores no bootstrap median for a
score contrast, so those medians are not compared. Keys are those of `results.json`; `three` is the three-seed H27
pool, `h21b` the dev pool, `gap` three seeds minus H21b, `two` the two-seed pool. Full precision in `compare.json`.

### Part A

| Number | D27 | D28 | Difference | Tolerance | σ (5 runs) | Verdict |
|---|---:|---:|---:|---:|---:|---|
| `floor.three.point` | +0.0844 | +0.0842 | −0.0002 | 0.002 | 0.0002 | match |
| `floor.three.median` | +0.1008 | +0.1013 | +0.0005 | 0.02 | 0.0003 | match |
| `floor.three.lo` | +0.0798 | +0.0790 | −0.0009 | 0.02 | 0.0004 | match |
| `floor.three.hi` | +0.1225 | +0.1210 | −0.0015 | 0.02 | 0.0005 | match |
| `m23.three.point` | +2.7779 | +2.7856 | +0.0076 | 0.02 | 0.0058 | match |
| `m23.three.median` | +2.3905 | +2.3839 | −0.0066 | 0.2 | 0.0101 | match |
| `m23.three.lo` | +1.5126 | +1.5105 | −0.0021 | 0.2 | 0.0681 | match |
| `m23.three.hi` | +3.1298 | +3.1381 | +0.0083 | 0.2 | 0.0286 | match |
| `m40.three.point` | +1.9951 | +2.0006 | +0.0055 | 0.02 | 0.0042 | match |
| `m40.three.median` | +1.7338 | +1.7185 | −0.0153 | 0.2 | 0.0159 | match |
| `m40.three.lo` | +1.0848 | +1.0972 | +0.0124 | 0.2 | 0.0069 | match |
| `m40.three.hi` | +2.9361 | +2.8387 | −0.0974 | 0.2 | 0.0332 | match |
| `B3-infraction.three.point` | +2.1072 | +2.1130 | +0.0058 | 0.02 | 0.0044 | match |
| `B3-infraction.three.median` | +1.8561 | +1.8516 | −0.0045 | 0.2 | 0.0113 | match |
| `B3-infraction.three.lo` | +1.3692 | +1.3462 | −0.0230 | 0.2 | 0.0115 | match |
| `B3-infraction.three.hi` | +2.5143 | +2.4469 | −0.0674 | 0.2 | 0.0457 | match |
| `B3-behaviour.three.point` | +1.7711 | +1.7760 | +0.0049 | 0.02 | 0.0037 | match |
| `B3-behaviour.three.median` | +1.5507 | +1.5463 | −0.0045 | 0.2 | 0.0087 | match |
| `B3-behaviour.three.lo` | +1.0037 | +0.9758 | −0.0279 | 0.2 | 0.0116 | match |
| `B3-behaviour.three.hi` | +2.7511 | +2.4869 | −0.2642 | 0.2 | 0.1771 | **noise** |
| `floor.h21b.point` | +0.0901 | +0.0897 | −0.0004 | 0.002 | 0.0002 | match |
| `floor.h21b.median` | +0.1068 | +0.1072 | +0.0004 | 0.02 | 0.0002 | match |
| `floor.h21b.lo` | +0.0873 | +0.0872 | −0.0002 | 0.02 | 0.0008 | match |
| `floor.h21b.hi` | +0.1268 | +0.1264 | −0.0005 | 0.02 | 0.0006 | match |
| `m23.h21b.point` | +2.1073 | +2.1172 | +0.0099 | 0.02 | 0.0048 | match |
| `m23.h21b.median` | +1.8208 | +1.7899 | −0.0309 | 0.2 | 0.0182 | match |
| `m23.h21b.lo` | +1.0642 | +1.0937 | +0.0295 | 0.2 | 0.0151 | match |
| `m23.h21b.hi` | +2.6264 | +2.5972 | −0.0292 | 0.2 | 0.0244 | match |
| `m40.h21b.point` | +1.8640 | +1.8727 | +0.0087 | 0.02 | 0.0043 | match |
| `m40.h21b.median` | +1.6632 | +1.6411 | −0.0221 | 0.2 | 0.0110 | match |
| `m40.h21b.lo` | +0.9797 | +0.9775 | −0.0022 | 0.2 | 0.0163 | match |
| `m40.h21b.hi` | +2.4819 | +2.4702 | −0.0118 | 0.2 | 0.0419 | match |
| `B3-infraction.h21b.point` | +2.3761 | +2.3872 | +0.0111 | 0.02 | 0.0054 | match |
| `B3-infraction.h21b.median` | +2.0045 | +2.0082 | +0.0037 | 0.2 | 0.0065 | match |
| `B3-infraction.h21b.lo` | +1.5997 | +1.6038 | +0.0041 | 0.2 | 0.0064 | match |
| `B3-infraction.h21b.hi` | +2.4610 | +2.4535 | −0.0075 | 0.2 | 0.0120 | match |
| `B3-behaviour.h21b.point` | +1.4751 | +1.4820 | +0.0069 | 0.02 | 0.0034 | match |
| `B3-behaviour.h21b.median` | +1.2807 | +1.2821 | +0.0014 | 0.2 | 0.0025 | match |
| `B3-behaviour.h21b.lo` | +0.8173 | +0.8103 | −0.0070 | 0.2 | 0.0102 | match |
| `B3-behaviour.h21b.hi` | +1.6975 | +1.7277 | +0.0302 | 0.2 | 0.0154 | match |
| `m23.gap.point` | +0.6706 | +0.6684 | −0.0022 | 0.02 | 0.0062 | match |
| `m23.gap.median` | +0.5367 | +0.5280 | −0.0087 | 0.2 | 0.0208 | match |
| `m23.gap.lo` | −0.2124 | −0.2424 | −0.0300 | 0.2 | 0.0341 | match |
| `m23.gap.hi` | +1.3848 | +1.4293 | +0.0445 | 0.2 | 0.0141 | match |
| `m40.gap.point` | +0.1311 | +0.1279 | −0.0032 | 0.02 | 0.0048 | match |
| `m40.gap.median` | +0.1279 | +0.0994 | −0.0285 | 0.2 | 0.0164 | match |
| `m40.gap.lo` | −0.7018 | −0.6691 | +0.0327 | 0.2 | 0.0088 | match |
| `m40.gap.hi` | +1.0311 | +0.9965 | −0.0345 | 0.2 | 0.0329 | match |
| `B3-infraction.gap.point` | −0.2689 | −0.2742 | −0.0053 | 0.02 | 0.0057 | match |
| `B3-infraction.gap.median` | −0.1531 | −0.1554 | −0.0022 | 0.2 | 0.0109 | match |
| `B3-infraction.gap.lo` | −0.6048 | −0.6243 | −0.0195 | 0.2 | 0.0131 | match |
| `B3-infraction.gap.hi` | +0.3782 | +0.3282 | −0.0499 | 0.2 | 0.0290 | match |
| `B3-behaviour.gap.point` | +0.2961 | +0.2940 | −0.0020 | 0.02 | 0.0041 | match |
| `B3-behaviour.gap.median` | +0.2677 | +0.2598 | −0.0079 | 0.2 | 0.0073 | match |
| `B3-behaviour.gap.lo` | −0.1674 | −0.1792 | −0.0119 | 0.2 | 0.0209 | match |
| `B3-behaviour.gap.hi` | +1.5077 | +1.2515 | −0.2562 | 0.2 | 0.1569 | **noise** |

### Part B

| Number | D27 | D28 | Difference | Tolerance | σ (5 runs) | Verdict |
|---|---:|---:|---:|---:|---:|---|
| `floor.rank.value` | +0.0844 | +0.0842 | −0.0002 | 0.002 | 0.0002 | match |
| `floor.rank.p975` | +0.1046 | +0.1060 | +0.0015 | 0.002 | 0.0005 | match |
| `m23.rank.score` | +0.2344 | +0.2344 | +0.0000 | 0.002 | 0.0000 | match |
| `m23.rank.ratio` | +2.7779 | +2.7856 | +0.0076 | 0.02 | 0.0058 | match |
| `m40.rank.score` | +0.1684 | +0.1684 | +0.0000 | 0.002 | 0.0000 | match |
| `m40.rank.ratio` | +1.9951 | +2.0006 | +0.0055 | 0.02 | 0.0042 | match |
| `j09.rank.score` | +0.1456 | +0.1456 | +0.0000 | 0.002 | 0.0000 | match |
| `j09.rank.ratio` | +1.7260 | +1.7308 | +0.0047 | 0.02 | 0.0036 | match |
| `query-mean.rank.score` | +0.2322 | +0.2322 | +0.0000 | 0.002 | 0.0000 | match |
| `query-mean.rank.ratio` | +2.7521 | +2.7596 | +0.0076 | 0.02 | 0.0058 | match |
| `img-mean-allseq.rank.score` | +0.1044 | +0.1044 | +0.0000 | 0.002 | 0.0000 | match |
| `img-mean-allseq.rank.ratio` | +1.2371 | +1.2405 | +0.0034 | 0.02 | 0.0026 | match |
| `B3-behaviour.rank.score` | +0.1495 | +0.1495 | +0.0000 | 0.002 | 0.0000 | match |
| `B3-behaviour.rank.ratio` | +1.7711 | +1.7760 | +0.0049 | 0.02 | 0.0037 | match |
| `B3-infraction.rank.score` | +0.1778 | +0.1778 | +0.0000 | 0.002 | 0.0000 | match |
| `B3-infraction.rank.ratio` | +2.1072 | +2.1130 | +0.0058 | 0.02 | 0.0044 | match |
| `m23 - B3-behaviour.rank.point` | +0.0850 | +0.0850 | +0.0000 | 0.002 | 0.0000 | match |
| `m23 - B3-behaviour.rank.lo` | −0.0405 | −0.0319 | +0.0087 | 0.02 | 0.0078 | match |
| `m23 - B3-behaviour.rank.hi` | +0.1567 | +0.1567 | +0.0000 | 0.02 | 0.0025 | match |
| `m40 - B3-behaviour.rank.point` | +0.0189 | +0.0189 | +0.0000 | 0.002 | 0.0000 | match |
| `m40 - B3-behaviour.rank.lo` | −0.0902 | −0.0804 | +0.0098 | 0.02 | 0.0079 | match |
| `m40 - B3-behaviour.rank.hi` | +0.1231 | +0.1167 | −0.0063 | 0.02 | 0.0048 | match |
| `j09 - B3-behaviour.rank.point` | −0.0038 | −0.0038 | +0.0000 | 0.002 | 0.0000 | match |
| `j09 - B3-behaviour.rank.lo` | −0.1281 | −0.1050 | +0.0231 | 0.02 | 0.0135 | **noise** |
| `j09 - B3-behaviour.rank.hi` | +0.0440 | +0.0414 | −0.0026 | 0.02 | 0.0013 | match |
| `query-mean - B3-behaviour.rank.point` | +0.0828 | +0.0828 | +0.0000 | 0.002 | 0.0000 | match |
| `query-mean - B3-behaviour.rank.lo` | −0.0219 | −0.0157 | +0.0062 | 0.02 | 0.0119 | match |
| `query-mean - B3-behaviour.rank.hi` | +0.1478 | +0.1457 | −0.0021 | 0.02 | 0.0018 | match |
| `img-mean-allseq - B3-behaviour.rank.point` | −0.0451 | −0.0451 | +0.0000 | 0.002 | 0.0000 | match |
| `img-mean-allseq - B3-behaviour.rank.lo` | −0.1556 | −0.1407 | +0.0149 | 0.02 | 0.0097 | match |
| `img-mean-allseq - B3-behaviour.rank.hi` | +0.0100 | +0.0118 | +0.0018 | 0.02 | 0.0013 | match |
| `B3-infraction - B3-behaviour.rank.point` | +0.0284 | +0.0284 | +0.0000 | 0.002 | 0.0000 | match |
| `B3-infraction - B3-behaviour.rank.lo` | −0.0345 | −0.0296 | +0.0049 | 0.02 | 0.0050 | match |
| `B3-infraction - B3-behaviour.rank.hi` | +0.0765 | +0.0751 | −0.0014 | 0.02 | 0.0011 | match |
| `m23 - j09.rank.point` | +0.0888 | +0.0888 | +0.0000 | 0.002 | 0.0000 | match |
| `m23 - j09.rank.lo` | +0.0222 | +0.0245 | +0.0023 | 0.02 | 0.0034 | match |
| `m23 - j09.rank.hi` | +0.1510 | +0.1487 | −0.0023 | 0.02 | 0.0016 | match |
| `m23 - img-mean-allseq.rank.point` | +0.1300 | +0.1300 | −0.0000 | 0.002 | 0.0000 | match |
| `m23 - img-mean-allseq.rank.lo` | +0.0374 | +0.0397 | +0.0023 | 0.02 | 0.0054 | match |
| `m23 - img-mean-allseq.rank.hi` | +0.1884 | +0.1898 | +0.0014 | 0.02 | 0.0016 | match |
| `query-mean - j09.rank.point` | +0.0866 | +0.0866 | +0.0000 | 0.002 | 0.0000 | match |
| `query-mean - j09.rank.lo` | +0.0334 | +0.0321 | −0.0014 | 0.02 | 0.0015 | match |
| `query-mean - j09.rank.hi` | +0.1383 | +0.1375 | −0.0009 | 0.02 | 0.0015 | match |
| `query-mean - img-mean-allseq.rank.point` | +0.1278 | +0.1278 | −0.0000 | 0.002 | 0.0000 | match |
| `query-mean - img-mean-allseq.rank.lo` | +0.0518 | +0.0455 | −0.0063 | 0.02 | 0.0022 | match |
| `query-mean - img-mean-allseq.rank.hi` | +0.2025 | +0.1949 | −0.0076 | 0.02 | 0.0029 | match |
| `m40 - img-mean-allseq.rank.point` | +0.0640 | +0.0640 | +0.0000 | 0.002 | 0.0000 | match |
| `m40 - img-mean-allseq.rank.lo` | −0.0066 | −0.0067 | −0.0002 | 0.02 | 0.0016 | match |
| `m40 - img-mean-allseq.rank.hi` | +0.1721 | +0.1675 | −0.0046 | 0.02 | 0.0017 | match |
| `B3-infraction - img-mean-allseq.rank.point` | +0.0734 | +0.0734 | −0.0000 | 0.002 | 0.0000 | match |
| `B3-infraction - img-mean-allseq.rank.lo` | +0.0261 | +0.0265 | +0.0004 | 0.02 | 0.0007 | match |
| `B3-infraction - img-mean-allseq.rank.hi` | +0.1327 | +0.1309 | −0.0018 | 0.02 | 0.0030 | match |
| `floor.top10.value` | +0.1067 | +0.1068 | +0.0001 | 0.002 | 0.0003 | match |
| `floor.top10.p975` | +0.1337 | +0.1356 | +0.0019 | 0.002 | 0.0008 | match |
| `m23.top10.score` | +0.3111 | +0.3111 | +0.0000 | 0.002 | 0.0000 | match |
| `m23.top10.ratio` | +2.9143 | +2.9116 | −0.0027 | 0.02 | 0.0077 | match |
| `m40.top10.score` | +0.2578 | +0.2578 | +0.0000 | 0.002 | 0.0000 | match |
| `m40.top10.ratio` | +2.4152 | +2.4129 | −0.0022 | 0.02 | 0.0064 | match |
| `j09.top10.score` | +0.2031 | +0.2031 | +0.0000 | 0.002 | 0.0000 | match |
| `j09.top10.ratio` | +1.9029 | +1.9011 | −0.0018 | 0.02 | 0.0050 | match |
| `query-mean.top10.score` | +0.3360 | +0.3360 | +0.0000 | 0.002 | 0.0000 | match |
| `query-mean.top10.ratio` | +3.1474 | +3.1444 | −0.0029 | 0.02 | 0.0083 | match |
| `img-mean-allseq.top10.score` | +0.1307 | +0.1307 | +0.0000 | 0.002 | 0.0000 | match |
| `img-mean-allseq.top10.ratio` | +1.2248 | +1.2236 | −0.0011 | 0.02 | 0.0032 | match |
| `B3-behaviour.top10.score` | +0.2024 | +0.2024 | +0.0000 | 0.002 | 0.0000 | match |
| `B3-behaviour.top10.ratio` | +1.8961 | +1.8944 | −0.0018 | 0.02 | 0.0050 | match |
| `B3-infraction.top10.score` | +0.2163 | +0.2163 | +0.0000 | 0.002 | 0.0000 | match |
| `B3-infraction.top10.ratio` | +2.0266 | +2.0247 | −0.0019 | 0.02 | 0.0053 | match |
| `m23 - B3-behaviour.top10.point` | +0.1087 | +0.1087 | +0.0000 | 0.002 | 0.0000 | match |
| `m23 - B3-behaviour.top10.lo` | −0.0617 | −0.0504 | +0.0114 | 0.02 | 0.0079 | match |
| `m23 - B3-behaviour.top10.hi` | +0.2256 | +0.2285 | +0.0029 | 0.02 | 0.0043 | match |
| `m40 - B3-behaviour.top10.point` | +0.0554 | +0.0554 | +0.0000 | 0.002 | 0.0000 | match |
| `m40 - B3-behaviour.top10.lo` | −0.0770 | −0.0810 | −0.0040 | 0.02 | 0.0089 | match |
| `m40 - B3-behaviour.top10.hi` | +0.2140 | +0.2173 | +0.0033 | 0.02 | 0.0068 | match |
| `j09 - B3-behaviour.top10.point` | +0.0007 | +0.0007 | +0.0000 | 0.002 | 0.0000 | match |
| `j09 - B3-behaviour.top10.lo` | −0.1650 | −0.1405 | +0.0245 | 0.02 | 0.0147 | **noise** |
| `j09 - B3-behaviour.top10.hi` | +0.0793 | +0.0773 | −0.0020 | 0.02 | 0.0012 | match |
| `query-mean - B3-behaviour.top10.point` | +0.1336 | +0.1336 | +0.0000 | 0.002 | 0.0000 | match |
| `query-mean - B3-behaviour.top10.lo` | −0.0120 | −0.0111 | +0.0009 | 0.02 | 0.0106 | match |
| `query-mean - B3-behaviour.top10.hi` | +0.2456 | +0.2451 | −0.0005 | 0.02 | 0.0046 | match |
| `img-mean-allseq - B3-behaviour.top10.point` | −0.0717 | −0.0717 | +0.0000 | 0.002 | 0.0000 | match |
| `img-mean-allseq - B3-behaviour.top10.lo` | −0.2197 | −0.1997 | +0.0201 | 0.02 | 0.0113 | **noise** |
| `img-mean-allseq - B3-behaviour.top10.hi` | +0.0235 | +0.0240 | +0.0005 | 0.02 | 0.0012 | match |
| `B3-infraction - B3-behaviour.top10.point` | +0.0139 | +0.0139 | +0.0000 | 0.002 | 0.0000 | match |
| `B3-infraction - B3-behaviour.top10.lo` | −0.0319 | −0.0308 | +0.0011 | 0.02 | 0.0016 | match |
| `B3-infraction - B3-behaviour.top10.hi` | +0.0667 | +0.0672 | +0.0005 | 0.02 | 0.0026 | match |
| `m23 - j09.top10.point` | +0.1080 | +0.1080 | +0.0000 | 0.002 | 0.0000 | match |
| `m23 - j09.top10.lo` | +0.0162 | +0.0217 | +0.0055 | 0.02 | 0.0023 | match |
| `m23 - j09.top10.hi` | +0.2174 | +0.2140 | −0.0035 | 0.02 | 0.0044 | match |
| `m23 - img-mean-allseq.top10.point` | +0.1803 | +0.1803 | +0.0000 | 0.002 | 0.0000 | match |
| `m23 - img-mean-allseq.top10.lo` | +0.0425 | +0.0376 | −0.0049 | 0.02 | 0.0061 | match |
| `m23 - img-mean-allseq.top10.hi` | +0.2818 | +0.2799 | −0.0019 | 0.02 | 0.0039 | match |
| `query-mean - j09.top10.point` | +0.1328 | +0.1328 | +0.0000 | 0.002 | 0.0000 | match |
| `query-mean - j09.top10.lo` | +0.0491 | +0.0511 | +0.0020 | 0.02 | 0.0008 | match |
| `query-mean - j09.top10.hi` | +0.2315 | +0.2335 | +0.0020 | 0.02 | 0.0024 | match |
| `query-mean - img-mean-allseq.top10.point` | +0.2052 | +0.2052 | +0.0000 | 0.002 | 0.0000 | match |
| `query-mean - img-mean-allseq.top10.lo` | +0.0707 | +0.0627 | −0.0080 | 0.02 | 0.0053 | match |
| `query-mean - img-mean-allseq.top10.hi` | +0.3079 | +0.3040 | −0.0040 | 0.02 | 0.0042 | match |
| `m40 - img-mean-allseq.top10.point` | +0.1271 | +0.1271 | +0.0000 | 0.002 | 0.0000 | match |
| `m40 - img-mean-allseq.top10.lo` | +0.0106 | +0.0121 | +0.0016 | 0.02 | 0.0013 | match |
| `m40 - img-mean-allseq.top10.hi` | +0.2781 | +0.2727 | −0.0054 | 0.02 | 0.0045 | match |
| `B3-infraction - img-mean-allseq.top10.point` | +0.0856 | +0.0856 | +0.0000 | 0.002 | 0.0000 | match |
| `B3-infraction - img-mean-allseq.top10.lo` | −0.0009 | −0.0025 | −0.0016 | 0.02 | 0.0018 | match |
| `B3-infraction - img-mean-allseq.top10.hi` | +0.2387 | +0.2234 | −0.0153 | 0.02 | 0.0114 | match |

### Part C

| Number | D27 | D28 | Difference | Tolerance | σ (5 runs) | Verdict |
|---|---:|---:|---:|---:|---:|---|
| `PedestriansOnRoad.score` | +0.6627 | +0.6627 | +0.0000 | 0.002 | 0.0000 | match |
| `PedestriansOnRoad.top10` | +0.8182 | +0.8182 | +0.0000 | 0.002 | 0.0000 | match |
| `PedestriansOnRoad.share` | +0.5654 | +0.5654 | +0.0000 | 0.002 | 0.0000 | match |
| `PedestriansOnRoad.floor` | +0.0827 | +0.0836 | +0.0009 | 0.002 | 0.0005 | match |
| `PedestriansOnRoad.ratio` | +8.0094 | +7.9246 | −0.0848 | 0.02 | 0.0433 | **noise** |
| `PedestriansOnRoad.h21b` | +0.3251 | +0.3251 | +0.0000 | 0.002 | 0.0000 | match |
| `PedestriansOnRoad.two` | +0.0612 | +0.0612 | −0.0000 | 0.002 | 0.0000 | match |
| `CustomObstacles.score` | +0.1651 | +0.1651 | +0.0000 | 0.002 | 0.0000 | match |
| `CustomObstacles.top10` | +0.1667 | +0.1667 | +0.0000 | 0.002 | 0.0000 | match |
| `CustomObstacles.share` | +0.1409 | +0.1409 | +0.0000 | 0.002 | 0.0000 | match |
| `CustomObstacles.floor` | +0.1054 | +0.1057 | +0.0002 | 0.002 | 0.0004 | match |
| `CustomObstacles.ratio` | +1.5656 | +1.5624 | −0.0032 | 0.02 | 0.0063 | match |
| `CustomObstacles.h21b` | +0.1889 | +0.1889 | +0.0000 | 0.002 | 0.0000 | match |
| `CustomObstacles.two` | +0.1766 | +0.1766 | +0.0000 | 0.002 | 0.0000 | match |
| `RightConstruction.score` | +0.1344 | +0.1344 | +0.0000 | 0.002 | 0.0000 | match |
| `RightConstruction.top10` | +0.2941 | +0.2941 | +0.0000 | 0.002 | 0.0000 | match |
| `RightConstruction.share` | +0.1147 | +0.1147 | +0.0000 | 0.002 | 0.0000 | match |
| `RightConstruction.floor` | +0.0660 | +0.0663 | +0.0003 | 0.002 | 0.0004 | match |
| `RightConstruction.ratio` | +2.0360 | +2.0263 | −0.0096 | 0.02 | 0.0133 | match |
| `RightConstruction.h21b` | +0.2477 | +0.2477 | +0.0000 | 0.002 | 0.0000 | match |
| `RightConstruction.two` | +0.1588 | +0.1588 | +0.0000 | 0.002 | 0.0000 | match |
| `FullyBlocked.score` | +0.1200 | +0.1200 | +0.0000 | 0.002 | 0.0000 | match |
| `FullyBlocked.top10` | +0.1765 | +0.1765 | +0.0000 | 0.002 | 0.0000 | match |
| `FullyBlocked.share` | +0.1024 | +0.1024 | +0.0000 | 0.002 | 0.0000 | match |
| `FullyBlocked.floor` | +0.0808 | +0.0793 | −0.0015 | 0.002 | 0.0005 | match |
| `FullyBlocked.ratio` | +1.4852 | +1.5124 | +0.0272 | 0.02 | 0.0103 | **noise** |
| `FullyBlocked.h21b` | +0.1163 | +0.1163 | −0.0000 | 0.002 | 0.0000 | match |
| `FullyBlocked.two` | +0.1288 | +0.1288 | +0.0000 | 0.002 | 0.0000 | match |
| `BadParking.score` | +0.0899 | +0.0899 | +0.0000 | 0.002 | 0.0000 | match |
| `BadParking.top10` | +0.1000 | +0.1000 | +0.0000 | 0.002 | 0.0000 | match |
| `BadParking.share` | +0.0767 | +0.0767 | +0.0000 | 0.002 | 0.0000 | match |
| `BadParking.floor` | +0.0869 | +0.0858 | −0.0011 | 0.002 | 0.0006 | match |
| `BadParking.ratio` | +1.0339 | +1.0474 | +0.0135 | 0.02 | 0.0070 | match |
| `BadParking.h21b` | +0.1740 | +0.1740 | +0.0000 | 0.002 | 0.0000 | match |
| `BadParking.two` | +0.1745 | +0.1745 | +0.0000 | 0.002 | 0.0000 | match |
| `Animals.score` | +0.0703 | +0.0703 | +0.0000 | 0.002 | 0.0000 | match |
| `Animals.top10` | +0.0803 | +0.0803 | +0.0000 | 0.002 | 0.0000 | match |
| `Animals.floor` | +0.0844 | +0.0833 | −0.0011 | 0.002 | 0.0004 | match |
| `Animals.ratio` | +0.8330 | +0.8436 | +0.0107 | 0.02 | 0.0045 | match |
| `Animals.h21b` | +0.0877 | +0.0877 | −0.0000 | 0.002 | 0.0000 | match |
| `Animals.two` | +0.0816 | +0.0816 | +0.0000 | 0.002 | 0.0000 | match |
| `Wall.score` | +0.3508 | +0.3508 | +0.0000 | 0.002 | 0.0000 | match |
| `Wall.top10` | +0.5294 | +0.5294 | +0.0000 | 0.002 | 0.0000 | match |
| `Wall.floor` | +0.0936 | +0.0923 | −0.0012 | 0.002 | 0.0005 | match |
| `Wall.ratio` | +3.7496 | +3.7997 | +0.0501 | 0.02 | 0.0206 | **noise** |
| `Wall.h21b` | +0.3512 | +0.3512 | +0.0000 | 0.002 | 0.0000 | match |
| `Wall.two` | +0.2876 | +0.2876 | +0.0000 | 0.002 | 0.0000 | match |

### Counts, sizes, ranks, unit lists and labels

| Fact | D27 | D28 | Equal |
|---|---|---|---|
| `A.floor.three.size` | 18 | 18 | yes |
| `A.floor.h21b.size` | 17 | 17 | yes |
| `B.floor.rank.size` | 18 | 18 | yes |
| `B.floor.top10.size` | 18 | 18 | yes |
| `C.joint_size` | 18 | 18 | yes |
| `A.m23.three.label` | above | above | yes |
| `A.m23.gap.label` | includes | includes | yes |
| `A.m40.three.label` | above | above | yes |
| `A.m40.gap.label` | includes | includes | yes |
| `A.B3-infraction.three.label` | above | above | yes |
| `A.B3-infraction.gap.label` | includes | includes | yes |
| `A.B3-behaviour.three.label` | edge | includes | **no** |
| `A.B3-behaviour.gap.label` | includes | includes | yes |
| `B.rank.separated` | B3_infraction - img-mean-allseq, m23 - img-mean-allseq, m23 - j09, query-mean - img-mean-allseq, query-mean - j09 | B3_infraction - img-mean-allseq, m23 - img-mean-allseq, m23 - j09, query-mean - img-mean-allseq, query-mean - j09 | yes |
| `B.rank.edge` | none | none | yes |
| `B.top10.separated` | m23 - img-mean-allseq, m23 - j09, m40 - img-mean-allseq, query-mean - img-mean-allseq, query-mean - j09 | m23 - img-mean-allseq, m23 - j09, m40 - img-mean-allseq, query-mean - img-mean-allseq, query-mean - j09 | yes |
| `B.top10.edge` | img-mean-allseq - B3_infraction | none | **no** |
| `C.BadParking.best` | rank 5, size 32, held 4, unit_failing 12 | rank 5, size 32, held 4, unit_failing 12 | yes |
| `C.CustomObstacles.best` | rank 2, size 155, held 26, unit_failing 27 | rank 2, size 155, held 26, unit_failing 27 | yes |
| `C.FullyBlocked.best` | rank 6, size 10, held 3, unit_failing 10 | rank 6, size 10, held 3, unit_failing 10 | yes |
| `C.PedestriansOnRoad.best` | rank 3, size 9, held 9, unit_failing 11 | rank 3, size 9, held 9, unit_failing 11 | yes |
| `C.RightConstruction.best` | rank 9, size 16, held 5, unit_failing 6 | rank 9, size 16, held 5, unit_failing 6 | yes |
| `C.Animals.best` | rank 7, size 137, held 11, unit_failing 11 | rank 7, size 137, held 11, unit_failing 11 | yes |
| `C.Wall.best` | rank 10, size 11, held 9, unit_failing 15 | rank 10, size 11, held 9, unit_failing 15 | yes |
| `pool.three.routes` | 589 | 589 | yes |
| `pool.three.failing` | 188 | 188 | yes |
| `pool.three.primary` | BadParking, CustomObstacles, FullyBlocked, PedestriansOnRoad, RightConstruction | BadParking, CustomObstacles, FullyBlocked, PedestriansOnRoad, RightConstruction | yes |
| `pool.h21b.routes` | 593 | 593 | yes |
| `pool.h21b.failing` | 174 | 174 | yes |
| `pool.h21b.primary` | Animals, BadParking, CustomObstacles, FullyBlocked, PedestriansOnRoad, RightConstruction | Animals, BadParking, CustomObstacles, FullyBlocked, PedestriansOnRoad, RightConstruction | yes |
| `pool.two.routes` | 393 | 393 | yes |
| `pool.two.failing` | 126 | 126 | yes |
| `pool.two.primary` | Animals, BadParking, ConstructionPedestrian, ConstructionPermutations, CustomObstacles, FullyBlocked, PedestriansOnRoad | Animals, BadParking, ConstructionPedestrian, ConstructionPermutations, CustomObstacles, FullyBlocked, PedestriansOnRoad | yes |

## Why the noise and label differences arise (D27's code, read after the results were committed)

D27's `run.py` imports its arithmetic unchanged from three earlier folders. The structure matches this scorer's
definitions: the same pair key, the same first 10 distinct axes, the same weighted Jaccard, the same null-2 blocks
and size grid, best size chosen per draw. That is why every deterministic number agrees to 6e-17. The two scripts
share no random stream, and every difference below comes from that.

- **The bootstrap draws differ.** D27 draws pair counts with `rng.integers` and `bincount` from `default_rng(0)`
  (`results/h21/rescore-final/score_views.py:180-186`, called from `results/h21/floor-ratio-ci/run.py:109` for
  Part A and `results/h21/top10-secondary/run.py:47` with `SEED = 0` at `:30` for Part B). This scorer draws them with
  `multinomial` from `default_rng(20261219)` (`score.py:325-326`). Both are 100 draws with replacement over the same
  100 sorted pair keys, so they have the same distribution but different realisations.
- **The floors use different permutations.** D27's full-pool floor is `method_free_floor(..., 2000, 0)`
  (`floor-ratio-ci/run.py:113`, `results/h21/chance-floor/chance.py:75-95`). Its floor inside draw b uses
  `default_rng((1, b))` and `argsort` of uniform numbers (`floor-ratio-ci/run.py:82`, `:114`). Here it is
  `default_rng([seed, pool, b])` and `permuted` (`score.py:242-244`). Same construction, different permutations.

How each of the eight *noise* numbers and the two labels follows from that:

| Number | D27 | D28 | Cause |
|---|---:|---:|---|
| B3-behaviour three-seed ratio, upper end | 2.751 | 2.487 | Bootstrap tail. The 97.5th percentile of B3-behaviour's ratio is unstable: 2.48 to 2.87 over the five runs (σ 0.18). D27's 2.751 is inside that range. Draws from `score_views.py:183` against `score.py:326`. |
| B3-behaviour three seeds − H21b, upper end | +1.508 | +1.252 | The same tail, carried into the paired difference (1.24 to 1.56 over five runs; D27 inside). |
| j09 − B3-behaviour, rank-averaged, lower end | −0.128 | −0.105 | Bootstrap tail (−0.133 to −0.101 over five runs; D27 inside). |
| j09 − B3-behaviour, top-10, lower end | −0.165 | −0.141 | Bootstrap tail (−0.170 to −0.135; D27 inside). |
| img-mean-allseq − B3-behaviour, top-10, lower end | −0.220 | −0.200 | Bootstrap tail (−0.224 to −0.197; D27 inside). 0.0001 over the tolerance. |
| PedestriansOnRoad unit ratio | 8.009 | 7.925 | The unit floors differ by 0.0009 (0.0827 against 0.0836), inside the 0.002 score tolerance. Dividing a score of 0.663 by them multiplies that gap by about 8, the ratio itself. D27's floor is `random_floor_scores(..., 2000, 0)` (`results/h21/h27-unit-decomp/run.py:84`). |
| Wall unit ratio | 3.750 | 3.800 | The same: floors 0.0936 against 0.0923, a 0.0013 gap, times a ratio of 3.8. |
| FullyBlocked unit ratio | 1.485 | 1.512 | The same: floors 0.0808 against 0.0793, a 0.0015 gap. |
| Label, B3-behaviour three-seed ratio against 1 | edge | includes | The lower end is 1.004 in D27 and 0.976 here. The edge band is 0.02 (`run.py:47-52`, inclusive at `:50`), so the label flips at 0.98. Over five runs the end was 0.975 to 0.998 and the label `edge` 3 times. The end itself is a *match* (difference −0.028, tolerance 0.2). |
| Label, top-10 edge pair B3-infraction − img-mean-allseq | edge | not separated, not edge | D27's lower end is −0.0009, 0.002 of 0 or less, so `run.py:126-128` marks it edge. Here it is −0.0025 (−0.0064 to −0.0025 over five runs), so the pair is just not separated. The end matches (difference −0.0016, tolerance 0.02), and both readings agree that the pair is not separated. |

**On the protocol's tolerance for unit ratios.** The protocol scaled the score tolerance by ten to get the ratio
tolerance, on the reasoning that floors are 0.08 to 0.10 and ratios near 2 to 3. A unit ratio as high as 8 needs a
wider band: its noise grows with the ratio. This is a limit of the protocol, written before the numbers were seen;
the three unit-ratio verdicts stay *noise*, as the protocol's rule gives them.

## Heads-up for the mock paper

None. No printed D27 number mismatches. The values printed at `docs/mock-paper/neurips/main.tex:695-697` (m23 2.78
against 2.11, gap +0.67 [−0.21, 1.38], infraction log 2.11 against 2.38) all fall within tolerance of this
reproduction, and the label `includes` holds on all five runs. Neither label that differs (above) is printed in the
paper. `docs/mock-paper/` was not edited.

## Deviations from the protocol

- The protocol listed the Part B contrast medians as numbers to reproduce. D27's `results.json` stores no median for
  a score contrast, so they are reported here (`results.json`) but not compared.
- The protocol said nothing about how to grade a label whose interval end matches within tolerance. The two such
  labels are reported as differences with their cause, not as mismatches. A strict reading of "labels: exact" would
  call them mismatches; neither is printed in the paper.
- `compare.py` and `compare.json` were not in the protocol's list of outputs. They were added so that the comparison
  table can be regenerated.

## Limits

- This checks D27's arithmetic and its reading of the definitions, not the definitions. Choices both scripts make the
  same way (the pair key, fixed axes in every draw, null 2's size grid, the best size chosen after seeing the scores)
  are not tested.
- The axes files are inputs, not refit here. The independence of the scorer rests on the earlier worker's record in
  `protocol.md` (Independence) and on the commit order, which `git log` shows.
- Five runs give a rough σ; a 3√2 σ band from five runs is itself uncertain by about a third.

## Commands

```bash
export OMP_NUM_THREADS=3 MKL_NUM_THREADS=3 OPENBLAS_NUM_THREADS=3 VECLIB_MAXIMUM_THREADS=3 PYTHONPATH=src
/opt/miniconda3/bin/python results/h21/d27-repro/score.py > results/h21/d27-repro/run.log 2>&1   # about 5 min
/opt/miniconda3/bin/python results/h21/d27-repro/compare.py    # after results.json is committed
/opt/miniconda3/bin/python -m pytest -q tests/test_d27_repro.py
/opt/miniconda3/bin/python scripts/check_sealed_imports.py
```
