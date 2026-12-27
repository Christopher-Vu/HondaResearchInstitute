# D59: does each row still score above random groups of its own shape when a pair's seed copies count once? (report)

**Post hoc, descriptive. Not a significance test.** It reruns D56's (H21b) and D57's (H27) own-shape nulls and then counts each
Fail2Drive pair's seed copies once, with D26's any-copy rule. **H21b is the dev pool that chose m23**, so nothing on H21b is
evidence. H27's locked word stays `no_conclusion`. Each pool's routes are held fixed, the study was designed after every row's
scores and its route-level null had been read, and a tail share describes one pool, not an error rate for any claim. Nothing was
refit, chosen or added. No locked word, tagged row, `VARIANTS.md` or the method count (325) changes. **No H28 file was read**, so this
adds no look at H28's pool. Nothing read `gaps/sealed/` or any UniAD file.

Protocol `docs/research/experiments/d59-collapsed-size-null/protocol.md` (666146c8) was committed alone, before `run.py` (f126d202),
its test (5ec74376) and any D59 number. A fix to how the code words the Q1 headline (130ccb0f, test ce952af2) came after the first
run and before the committed results (ecc0daa7); see "Deviation". Run 2026-12-27 PT, 275.5 seconds. Every number below is
**measured** and stored in `results.json` (protocol sha256 `d3cfb3c8...`, which matches the committed protocol).

## Terms

- A **row** is one stored grouping of a pool's failing routes (m23, m40, j09, B3-behaviour, B3-infraction, and on H27 also
  query-mean and img-mean-allseq), with one run of 7 to 10 groups.
- The **null** of a row is D56's and D57's: each seed's failing routes swap group memberships at random, so every group keeps its
  place, its route count on every seed and every overlap with other groups. A **draw** is one such shuffle; there are 10,000 per
  row and pool, from `default_rng(59)`.
- **Collapsed** means scored with each pair's seed copies counted once (D26's any-copy rule). An **item** is a pair with a role
  (the pair's slice route or its twin route). A group holds an item if it holds any copy of it; a unit fails on an item if any
  copy is a failing slice route of the unit. The shuffle is done on routes first, then both the real and the null groups are
  collapsed. **Route level** is the same code with collapsing off.
- **p** is the share of null draws at or above the real row. The **margin** is the real row minus its null's median. **d** is m23's
  margin minus B3-behaviour's margin. d is a point with no interval.
- **Rank-averaged** is the primary metric (the best match averaged over the first 1 to 10 groups); **top-10** is secondary.

## Answer

**Q1, in the protocol's fixed words (collapsed, rank-averaged).**

- **H21b, primary units: 4 of 5 rows still score above their own-shape null; B3-behaviour does not.** m23 (6 of 10,000 draws at or
  above), m40 (140) and j09 (182) are *in the null's top tail*; B3-infraction is *above every null draw*. B3-behaviour is *inside
  the null* (785 of 10,000), so *the row is not told apart from its own group sizes*: *lost*. In D56 all five were above every draw.
- **H27 two-seed: 5 of 7 rows still score above their own-shape null; m40 and B3-behaviour do not.** j09, B3-infraction and
  img-mean-allseq are *above every null draw*; m23 (108 of 10,000) and query-mean (11) are *in the null's top tail*. m40 (3,760) and
  B3-behaviour (283) are *inside the null*: *lost*. **B3-behaviour's word sits on the boundary:** its share, 0.0283, is 2.0 Monte
  Carlo standard errors (0.0017) above the 0.025 line, so a fresh 10,000-draw stream could give the other word. m23's share,
  0.0108, is 14 standard errors below it.

**Q2: the margins keep the order D56 and D57 found, in all three cells.**

- H21b primary, rank-averaged: d = +0.0424, *m23's margin is the larger* (D56: +0.0533). *The order is kept.*
- H27 two-seed, rank-averaged: d = -0.0038, *about the same margin* (D57: +0.0060). *The order is kept.*
- H27 two-seed, top-10 (secondary metric, named by the question): d = -0.0413, *B3-behaviour's margin is the larger* (D57:
  -0.0362). *The order is kept.*

**Secondary cells (no answer is read from them).** Every other margin cell also keeps its word: H21b primary top-10 (d = +0.0549),
H21b named rank-averaged (+0.1764) and the named top-10 cell, 0.384 against 0.142 when collapsed (+0.2311), all *m23's margin is the
larger*; three-seed H27 rank-averaged (+0.0510) and top-10 (+0.0477), *m23's margin is the larger*. Q1 words that change: on H21b
top-10, m40, j09 and B3-behaviour become *not told apart*; on H21b's named units m40 becomes *not told apart* rank-averaged, and
B3-behaviour, already *inside the null* rank-averaged in D56, becomes *inside the null* on top-10 too (4,773 of 10,000). On three
seeds the rank-averaged answers are all unchanged (6 of 7 above; img-mean-allseq *not told apart*, as in D57), and img-mean-allseq
also becomes *not told apart* on top-10.

## What changed, and why

Counting copies once does two things, and both were guessed in the protocol.

1. **The nulls rise and mostly widen.** Units shrink to 3 to 10 items, so one item moves a unit's score in larger steps. On H21b's
   primary units, rank-averaged, the null medians rise by 0.004 to 0.026 and the SDs grow 0.94 to 2.08 times against this run's
   route-level nulls; on two-seed H27 the medians rise by 0.004 to 0.014 and the SDs grow 1.01 to 1.39 times.
2. **The real rows keep most, but not all, of their margins.** A row that keeps a pair's copies together covers fewer items than
   its null groups do (every row on every pool; H21b m23 188 items over its groups against a null median of 243), and under the
   collapse a smaller group still matches a small unit better. So part of the copy-grouping credit stays in the real row. That is
   a property of shuffling before collapsing, which the question fixed; a null that keeps copies together was not run.

On H27 the two lost rows lose for different reasons. B3-behaviour keeps its margin (+0.0256 to +0.0253) but its null widens 1.39
times. m40 loses most of its margin (+0.0390 to +0.0043). m23 keeps 0.68 of its margin (+0.0316 to +0.0215) and its null widens
only 1.18 times, so it stays in the top tail. So on two-seed H27 the Q1 words now differ between m23 and B3-behaviour while their
margins stay about the same: the difference is in the nulls' spread, not in the margins.

## Gate: passed (measured)

- **Layout:** route counts, failing counts per seed and units equal D56's and D57's `results.json` on all three pools.
- **Collapsing off reproduces D56 and D57:** every row's real rank-averaged and top-10 points and per-unit rank-averaged points
  equal theirs (H21b 85 values, largest difference 4.2e-17; H27 two-seed 63 values, 0; three-seed 59 values, 0; tolerance 1e-9).
- **The collapse is D26's:** for the real groups, at both levels, on every unit set, the arrays equal D26's `score_rule` exactly, and
  the unit item counts are the same. The any-copy points equal D26's committed `results.json` (20 values on H21b, 10 on three-seed
  H27) within 1e-9. No collapsed point of two-seed H27 was committed before, so those are scored by the same code.
- **Null medians within Monte Carlo error:** for all 48 cells, D56's or D57's committed null median sits at a mid-rank share of
  this run's route-level null between 0.479 and 0.510 (band 0.47 to 0.53). The furthest is H21b B3-infraction, primary top-10
  (0.4788, about 3 combined standard errors).
- **Same words at route level:** this run's route-level answer and margin words equal D56's and D57's in every cell. One place word
  differs: H21b B3-behaviour, primary rank-averaged, has 2 of 10,000 draws at or above (D56: 0), so *in the null's top tail*
  instead of *above every null draw*. Code audit r50 found the same (7 of 100,000).

`tests/test_d59_collapsed_size_null.py` reruns the first three gates on every pool, recounts one shuffled draw of every row by hand
from plain sets (items as pair and role, any copy, first 10 distinct non-empty groups, `rank_averaged_best_match` and `jaccard`) at
both levels against `run.py` to 1e-12, and checks the headline and the median share. All 8 tests pass.

## H21b (dev pool, not evidence), primary units, rank-averaged

"Count" is the number of null draws, of 10,000, at or above the real row. D56's columns are its committed values.

| | m23 | m40 | j09 | B3-behaviour | B3-infraction |
|---|---:|---:|---:|---:|---:|
| D56 real row | 0.1900 | 0.1680 | 0.1332 | 0.1330 | 0.2142 |
| D56 null median, count | 0.0939, 0 | 0.0914, 0 | 0.0963, 0 | 0.0903, 0 | 0.0950, 0 |
| Collapsed real row | 0.1779 | 0.1590 | 0.1128 | 0.1299 | 0.1905 |
| Collapsed null median | 0.1118 | 0.1174 | 0.0997 | 0.1062 | 0.1118 |
| [2.5%, 97.5%] | [0.0893, 0.1472] | [0.0914, 0.1539] | [0.0899, 0.1121] | [0.0834, 0.1407] | [0.0940, 0.1360] |
| Null SD, this run route level and collapsed | 0.0083, 0.0149 | 0.0078, 0.0161 | 0.0060, 0.0057 | 0.0072, 0.0150 | 0.0072, 0.0105 |
| Null maximum | 0.1949 | 0.2261 | 0.1244 | 0.2179 | 0.1832 |
| Count | 6 (*top tail*) | 140 (*top tail*) | 182 (*top tail*) | 785 (*inside*) | 0 |
| Margin, D56 and collapsed | +0.0960, +0.0661 | +0.0766, +0.0416 | +0.0369, +0.0131 | +0.0427, +0.0237 | +0.1192, +0.0787 |
| Real over null median | 1.59 | 1.35 | 1.13 | 1.22 | 1.70 |
| Q1 | kept | kept | kept | **lost** | kept |

Monte Carlo standard errors of the top-tail shares: m23 0.0002, m40 0.0012, j09 0.0013, so the 0.025 line is at least 5 standard
errors away for each. B3-behaviour's 0.0785 is 20 standard errors above it.

Secondary cells on H21b (collapsed; count of 10,000 at or above, then margin):

| Cell | m23 | m40 | j09 | B3-behaviour | B3-infraction |
|---|---|---|---|---|---|
| Primary, top-10 | 12, +0.0845 | 397 (*inside*), +0.0496 | 665 (*inside*), +0.0189 | 1,047 (*inside*), +0.0296 | 10, +0.0916 |
| Named, rank-averaged | 1, +0.1590 | 533 (*inside*), +0.0440 | 0, +0.0551 | 8,455 (*inside*), -0.0174 | 0, +0.1030 |
| Named, top-10 | 1, +0.2329 | 106, +0.1019 | 0, +0.1461 | 4,773 (*inside*), +0.0018 | 27, +0.1168 |

## H27 two-seed (the main H27 reading), rank-averaged

| | m23 | m40 | j09 | B3-behaviour | B3-infraction | query-mean | img-mean-allseq |
|---|---:|---:|---:|---:|---:|---:|---:|
| D57 real row | 0.1252 | 0.1355 | 0.1591 | 0.1168 | 0.1858 | 0.1672 | 0.1634 |
| D57 null median, count | 0.0936, 2 | 0.0965, 27 | 0.0988, 0 | 0.0912, 76 | 0.0969, 0 | 0.0936, 0 | 0.0972, 0 |
| Collapsed real row | 0.1191 | 0.1149 | 0.1458 | 0.1238 | 0.1822 | 0.1527 | 0.1540 |
| Collapsed null median | 0.0976 | 0.1106 | 0.1034 | 0.0985 | 0.1066 | 0.1026 | 0.1029 |
| [2.5%, 97.5%] | [0.0838, 0.1158] | [0.0892, 0.1431] | [0.0912, 0.1184] | [0.0802, 0.1247] | [0.0895, 0.1275] | [0.0845, 0.1296] | [0.0884, 0.1240] |
| Null SD, this run route level and collapsed | 0.0070, 0.0082 | 0.0099, 0.0137 | 0.0069, 0.0069 | 0.0084, 0.0117 | 0.0079, 0.0096 | 0.0085, 0.0114 | 0.0079, 0.0091 |
| Null maximum | 0.1371 | 0.1925 | 0.1352 | 0.1481 | 0.1551 | 0.1735 | 0.1499 |
| Count | 108 (*top tail*) | 3,760 (*inside*) | 0 | 283 (*inside*) | 0 | 11 (*top tail*) | 0 |
| Margin, D57 and collapsed | +0.0316, +0.0215 | +0.0390, +0.0043 | +0.0603, +0.0424 | +0.0256, +0.0253 | +0.0888, +0.0756 | +0.0736, +0.0502 | +0.0662, +0.0512 |
| Real over null median | 1.22 | 1.04 | 1.41 | 1.26 | 1.71 | 1.49 | 1.50 |
| Q1 | kept | **lost** | kept | **lost** (2.0 SE from the line) | kept | kept | kept |

Top-10 (secondary), collapsed counts and margins: m23 146 (*top tail*), +0.0424; m40 4,284 (*inside*), +0.0034; j09 0, +0.1114;
B3-behaviour 1, +0.0837; B3-infraction 0, +0.1020; query-mean 1, +0.0913; img-mean-allseq 1, +0.0692.

## H27 three-seed (descriptive only), rank-averaged

| | m23 | m40 | j09 | B3-behaviour | B3-infraction | query-mean | img-mean-allseq |
|---|---:|---:|---:|---:|---:|---:|---:|
| D57 real row, count | 0.2344, 0 | 0.1684, 0 | 0.1456, 0 | 0.1495, 0 | 0.1778, 0 | 0.2322, 0 | 0.1044, 416 |
| Collapsed real row | 0.2122 | 0.1559 | 0.1227 | 0.1579 | 0.1703 | 0.2233 | 0.0855 |
| Collapsed null median [2.5%, 97.5%] | 0.0955 [0.0787, 0.1235] | 0.1043 [0.0780, 0.1508] | 0.0950 [0.0838, 0.1093] | 0.0922 [0.0718, 0.1292] | 0.1009 [0.0827, 0.1266] | 0.0963 [0.0768, 0.1242] | 0.0954 [0.0798, 0.1206] |
| Count | 0 | 153 (*top tail*) | 1 (*top tail*) | 0 | 1 (*top tail*) | 0 | 8,649 (*inside*) |
| Margin, D57 and collapsed | +0.1468, +0.1167 | +0.0829, +0.0517 | +0.0560, +0.0277 | +0.0658, +0.0656 | +0.0895, +0.0695 | +0.1454, +0.1270 | +0.0163, -0.0099 |
| Q1 word, against D57 | same | same | same | same | same | same | same (*not told apart*) |

Top-10: every row keeps D57's word except img-mean-allseq (D57 135, *top tail*; collapsed 8,797, *inside*).

## The margins compared (m23 against B3-behaviour)

| Cell | Committed d (word) | Collapsed m23 minus B3-behaviour | = d | + null-median gap | Collapsed word | Order |
|---|---|---:|---:|---:|---|---|
| H21b primary, rank-averaged (Q2) | +0.0533 (m23 larger) | +0.0480 | +0.0424 | +0.0056 | *m23's margin is the larger* | kept |
| H27 two-seed, rank-averaged (Q2) | +0.0060 (about the same) | -0.0048 | -0.0038 | -0.0010 | *about the same margin* | kept |
| H27 two-seed, top-10 (Q2) | -0.0362 (behaviour larger) | -0.0437 | -0.0413 | -0.0025 | *B3-behaviour's margin is the larger* | kept |
| H21b primary, top-10 | +0.0670 | +0.0615 | +0.0549 | +0.0066 | *m23's margin is the larger* | kept |
| H21b named, rank-averaged | +0.1699 | +0.1842 | +0.1764 | +0.0078 | *m23's margin is the larger* | kept |
| H21b named, top-10 | +0.2390 | +0.2422 | +0.2311 | +0.0112 | *m23's margin is the larger* | kept |
| H27 three-seed, rank-averaged | +0.0810 | +0.0543 | +0.0510 | +0.0033 | *m23's margin is the larger* | kept |
| H27 three-seed, top-10 | +0.1017 | +0.0555 | +0.0477 | +0.0078 | *m23's margin is the larger* | kept |

The identity lead = d + gap holds in every cell (checked to 1e-12). d is a point with no interval. On two-seed H27 the collapsed
B3-behaviour row (0.1238) is now above m23 (0.1191) at the point, so the lead's sign flips, while d stays inside the 0.01 band (0.0062
from its edge, about 34 Monte Carlo standard errors). The locked pair-bootstrap interval of the route-level lead, [-0.0748, +0.0385],
is 0.113 wide, so no d here is shown to exceed route-sampling noise.

## Per unit (secondary, collapsed, rank-averaged)

Real score minus the null's mean on each unit, D56's or D57's route-level value in brackets.

| Unit | m23 | B3-behaviour |
|---|---|---|
| **H21b** Animals | -0.035 (+0.001) | +0.043 (+0.001) |
| BadParking | +0.014 (+0.087) | +0.051 (+0.094) |
| CustomObstacles | -0.023 (+0.026) | -0.007 (+0.016) |
| FullyBlocked | -0.003 (+0.033) | -0.042 (-0.003) |
| PedestriansOnRoad | +0.284 (+0.248) | -0.024 (-0.005) |
| RightConstruction | +0.150 (+0.174) | +0.112 (+0.148) |
| **H27 two-seed** Animals | -0.018 (-0.008) | -0.010 (+0.005) |
| BadParking | +0.049 (+0.079) | +0.083 (+0.075) |
| ConstructionPedestrian | +0.081 (+0.100) | +0.020 (+0.037) |
| ConstructionPermutations | -0.011 (-0.009) | -0.019 (-0.006) |
| CustomObstacles | -0.010 (+0.022) | -0.025 (+0.013) |
| FullyBlocked | +0.063 (+0.047) | +0.105 (+0.035) |
| PedestriansOnRoad | -0.007 (-0.014) | +0.016 (+0.013) |

On H21b, m23's collapsed margin sits on PedestriansOnRoad and RightConstruction; its PedestriansOnRoad part grows when copies count
once (+0.248 to +0.284), as D26 found for the `f2d-86` group (half the unit's four items). CustomObstacles goes below its null for
both rows on both pools. On two-seed H27, B3-behaviour's collapsed real score rises on FullyBlocked (four items), which is why its
row rises from 0.1168 to 0.1238. Every other row's real collapsed score is below or equal to its route-level score. The other rows'
per-unit values are in `results.json` (`per_unit_any`).

## Predictions against what came out

Of the 20 guesses that leaned one way, 16 came out as leaned. Wrong: B3-behaviour *kept* on H21b (65%), m40 and B3-behaviour *kept*
on two-seed H27 (60% each), and "every row's collapsed null SD is larger" on H21b primary (70%; j09's is 0.94 times its route-level
SD). Right: the other nine Q1 rows, "every row kept" on H27 (25%, so leaning against), both Q2 cells with a lean (85%, 65%), both
secondary margin cells (90%, 80%), higher collapsed null medians on H21b (75%) and fewer items in every real row than its null's
median (85%). The two 50% guesses: every H21b row kept (no) and the H27 rank-averaged order kept (yes).

## Deviation

The protocol's Q1 headline rule says *every row still scores above its own-shape null* "when every row is *kept*". That assumed every
row was above in D56 and D57, which holds on the two pools that answer Q1, but not on three-seed H27, where img-mean-allseq was
already *not told apart*. The first run printed "every row still scores above" for three seeds. The code now counts rows whose
collapsed answer is *the row scores above its own group sizes* (130ccb0f), which gives the same headline on H21b and two-seed H27 and
the correct one on three seeds (6 of 7). The rerun's `results.json` equals the first run's in every other field except the run time
(1,066.4 seconds inside the sandbox, where `nice` was refused; 275.5 seconds outside it with `nice -n 10`).

## Plain reading

Counting a pair's seed copies once makes every row's null rise, and most nulls widen, because the units shrink to a few pairs each.
The rows lose part of their margins: on H21b's primary units, 0.35 (j09) to 0.69 (m23) of D56's margin remains. Most rows still sit
above their own-shape null. B3-behaviour does not, on either main pool (on H27 only by 2 standard errors), and m40 does not on
two-seed H27. The margin order that D56 and D57 found does not move: on the dev pool m23's margin is the larger, and on fresh seeds
27 and 28 m23's and behaviour's margins are about the same (d = -0.004, a point) on the primary metric, with behaviour's the larger
on top-10. So counting copies once, in this way, does not change those orders. This does not touch H27's locked
`no_conclusion`, which is about m23's ratio to the random floor, and on H21b it says nothing about held-out pools.

## What this cannot show

- H21b chose m23; nothing on H21b bears on held-out pools.
- Routes are held fixed, so route sampling is not covered. d has no interval, and a d past the band is not shown to exceed that noise.
- The shuffle is on routes before collapsing, as the question fixed. A real group that keeps a pair's copies together covers fewer
  items than its null groups and still gets credit for that. A null that shuffles items after collapsing, or that keeps a pair's
  copies together while shuffling, was not run; either could be narrower or wider.
- The any-copy rule gives a group a whole item for one copy. The majority and role-merged rules were not run.
- Units are 3 to 10 items, so one item moves a unit's score in large steps.
- Each margin is a row against its own shape, not a common yardstick.
- "0 of 10,000" is a count, not a p-value. Two Q1 words sit near the 0.025 line (B3-behaviour on two-seed H27, 2.0 standard errors;
  j09 on H21b, 5.1); the other Q1 words on the two main pools are at least 9 standard errors away.
- SimLingo only. The three-seed H27 pool shares two seeds with the two-seed pool.

## Proposed line (not applied)

For `research/findings.md`, in "Lessons and constraints" after the D56 bullet (and D57's, if it lands):

> - Size-matched relabelling null with seed copies counted once (D59, post hoc, descriptive, protocol 666146c8, measured,
>   `results/h21/d59-collapsed-size-null/report.md`; not a significance test; H21b chose m23 and is not evidence; H27's locked
>   `no_conclusion` stands): with D56's and D57's nulls (each row's groups, places, per-seed route counts and overlaps kept, failing
>   members shuffled within seed, 10,000 draws, routes fixed) and each pair's seed copies then counted once (D26's any-copy rule), the
>   nulls rise and mostly widen; B3-behaviour is no longer above its own-shape null on H21b (785 of 10,000 draws at or above) or on
>   two-seed H27 (283, 2.0 standard errors from the 0.025 line), nor m40 on two-seed H27 (3,760), while m23 stays in its null's top
>   tail on both (6 and 108); the margin order is unchanged (H21b d +0.042, m23's the larger; two-seed H27 d -0.004 rank-averaged,
>   about the same, and -0.041 top-10, behaviour's the larger; points, no interval).

## Commands

```bash
git log --oneline -3                                   # start: 3d46d007 on lw/20261227-041457-28364
/opt/miniconda3/bin/python scripts/check_sealed_imports.py                    # before each commit
PYTHONPATH=src OMP_NUM_THREADS=2 /opt/miniconda3/bin/python -m pytest -q tests/test_d59_collapsed_size_null.py   # 8 passed
OMP_NUM_THREADS=2 PYTHONPATH=src nice -n 10 /opt/miniconda3/bin/python results/h21/d59-collapsed-size-null/run.py \
    > results/h21/d59-collapsed-size-null/run.log 2>&1   # first run in the sandbox (nice refused); rerun outside it
```
