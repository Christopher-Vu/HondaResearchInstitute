# D56: do the H21b dev rows score above random groups of their own shape? (report)

**Post hoc, descriptive, dev data, not evidence.** H21b (SimLingo, seeds 24 to 26 pooled, 593 routes) is the pool the method search
used to choose m23, m40 and j09. So a large margin for m23 here is what selection alone would give, and nothing below says anything
about a held-out pool or about whether m23 groups failures better than behaviour in general. It is not a significance test either:
it was designed after every row's H21b scores and many post hoc checks on them had been read, and it holds the 593 routes fixed.
Its tail shares describe this one pool and are not an error rate for any claim. Nothing was refit, chosen or added. No tagged row,
`VARIANTS.md` or the method count (325) changes, and nothing read `gaps/sealed/` or any UniAD file.

Protocol `docs/research/experiments/d56-h21b-size-null/protocol.md` (e9a2ef46) was committed alone, before `run.py` (add6a387), its
test (49c76995) and any D56 number. Run 2026-12-26 PT, 49.4 seconds on the laptop. A second run of the same code gave a
`results.json` identical in every field but the run time. Every number below is **measured** and stored in `results.json`
(protocol sha256 `fd2da668...`, which matches the committed protocol).

## Answer

**Answer 1, in the protocol's fixed words (primary units, rank-averaged): for all five rows, *the row scores above its own group
sizes*.** m23, m40, j09, B3-behaviour and B3-infraction each sit above every one of 10,000 draws of a null of their own shape.

**Answer 2 (primary units, rank-averaged): *m23's margin is the larger*.** m23's lead over B3-behaviour is +0.0570. Of that,
d = +0.0533 is m23's margin over its own null minus B3-behaviour's margin over its own, and +0.0037 is the gap between the two
null medians. So yes, the lead is much bigger than the gap between the two nulls.

**The task's cell (named units, top-10, 0.395 against 0.152; secondary): *m23's margin is the larger*.** The lead of +0.2424 splits
into d = +0.2390 and a null-median gap of +0.0034.

Every guess in the protocol came out as written (each was given 75 to 95%). This is no surprise, since chance-floor null 1 had
already shown most of it on this pool.

1. **Each null keeps the row's shape.** A null draw keeps the row's groups, their order, each group's route count on each of the
   three seeds and every overlap between groups on every seed. It then gives the groups random failing routes from the same seed.
   The five nulls sit close together on the primary units: medians 0.0903 (B3-behaviour) to 0.0963 (j09). B1 random (0.0901) is
   *inside* every one of them.
2. **The rows sit far above.** On the primary units the real rows are 1.38 (j09) to 2.26 (B3-infraction) times their null medians,
   and no draw of a row's own null reaches it. The closest call is B3-behaviour: its null peaks at 0.1262 against its real 0.1330.
3. **On the reports' three named units, B3-behaviour does not stand out from its own shape.** Rank-averaged, 1,664 of 10,000 draws
   reach its 0.1157, so it is *inside the null* (secondary; the protocol guessed this at 85%). In the top-10 cell, 214 draws reach
   its 0.1523, *in the null's top tail*. That share, 0.0214, is about 2.5 Monte Carlo standard errors (0.0014) below the 0.025
   line, so this word sits close to its boundary. The other four rows are above every draw on the named units too.
4. **The margins (real minus null median), primary rank-averaged:** B3-infraction +0.1192, m23 +0.0960, m40 +0.0766, B3-behaviour
   +0.0427, j09 +0.0369. On this dev pool B3-infraction's margin is the largest, as its raw score already was (0.2142 against
   m23's 0.1900).

## Gate: passed (measured)

With every row passed through the relabelling code with no shuffle, every rebuilt group equals its stored group as a set, in
stored order, for all five rows. All 80 checked values agree with the committed files to within 5.6e-17 (tolerance 1e-4):

- each row's rank-averaged and top-10 points on both unit sets (20 values), and its per-unit rank-averaged points (45 values),
  equal `results/h21/rescore-final/h21b-check/score-seed0.json`;
- each row's named top-10 point equals `mean_best` in the committed H21b reports (5 values): 0.3946 for m23 and 0.1523 for
  B3-behaviour, which are the task's 0.395 and 0.152;
- m23 minus B3-behaviour with `build_pool`'s 2,000 pair draws (seed 0, 100 pairs) equals `score-seed0.json`'s
  `minus_B3_behaviour`, delta and both ends, on both unit sets (6 values);
- B1 random equals the committed floors in `chance.json` and `top10.json` (4 values). The named top-10 floor, 0.1191, was computed
  but not gated, because no committed value for it was found.

Every row's groups rebuilt from the committed `results/h21/h21b/axes/` files, so no row was dropped. The input files' sha256
values are in `results.json` and were unchanged when this report was written.

`tests/test_d56_h21b_size_null.py` reruns the gate and checks the seed rule (route and failing counts per seed). For each row it
also checks one shuffled relabelling: every group's route count on every seed is kept, the count of each seed's routes in each set
of groups is kept (so every overlap is kept), only failing routes go into groups, the groups stay distinct, and members move. All 7
tests pass.

## The rule

D55's class rule, imported from `results/h21/d55-h28-rival-size-null/run.py`. In a row's run, each failing route has a *pattern*,
the set of group places that hold it, and routes with one pattern form a *class*. D55 passes the classes to D54's `relabel`,
which shuffles class labels within each seed and rebuilds each group as the union of its classes. All five rows have overlapping
groups (for example, m23's 10 groups hold 385 memberships over the 174 failing routes, and every failing route is in at least
two). The class counts are m23 10, m40 11, j09 6, B3-behaviour 7 and B3-infraction 18. The generator is `default_rng(56)`, used
in the protocol's order.

## Each null

Rank-averaged is the primary metric and top-10 the secondary. "At or above" counts null draws at or above the value, out of
10,000. B1 random's place uses the same words as the rows.

### Primary units, rank-averaged (primary)

| | m23 | m40 | j09 | B3-behaviour | B3-infraction |
|---|---:|---:|---:|---:|---:|
| Null median [2.5%, 97.5%] | 0.0939 [0.0826, 0.1142] | 0.0914 [0.0806, 0.1105] | 0.0963 [0.0861, 0.1099] | 0.0903 [0.0806, 0.1078] | 0.0950 [0.0829, 0.1111] |
| Null mean, SD | 0.0951, 0.0083 | 0.0924, 0.0078 | 0.0967, 0.0060 | 0.0912, 0.0070 | 0.0955, 0.0073 |
| Null minimum, maximum | 0.0783, 0.1389 | 0.0757, 0.1387 | 0.0788, 0.1228 | 0.0750, 0.1262 | 0.0717, 0.1326 |
| Real row | 0.1900 | 0.1680 | 0.1332 | 0.1330 | 0.2142 |
| At or above the real row | 0 | 0 | 0 | 0 | 0 |
| B1 random (0.0901): at or above it | 6,872 (*inside*) | 5,647 (*inside*) | 8,702 (*inside*) | 5,050 (*inside*) | 7,622 (*inside*) |
| Margin (real minus median) | +0.0960 | +0.0766 | +0.0369 | +0.0427 | +0.1192 |
| Real over median | 2.02 | 1.84 | 1.38 | 1.47 | 2.26 |

Other quantiles (0.5%, 5%, 25%, 75%, 95%, 99.5%). m23: 0.0810, 0.0839, 0.0890, 0.1001, 0.1105, 0.1227. m40: 0.0782, 0.0818,
0.0867, 0.0970, 0.1066, 0.1201. j09: 0.0833, 0.0876, 0.0925, 0.1005, 0.1073, 0.1147. B3-behaviour: 0.0787, 0.0817, 0.0861, 0.0952,
0.1044, 0.1151. B3-infraction: 0.0799, 0.0845, 0.0904, 0.1001, 0.1083, 0.1172. The other three cells' quantiles are in
`results.json`.

### Primary units, top-10 (secondary)

| | m23 | m40 | j09 | B3-behaviour | B3-infraction |
|---|---:|---:|---:|---:|---:|
| Null median [2.5%, 97.5%] | 0.1063 [0.0888, 0.1337] | 0.1032 [0.0843, 0.1338] | 0.1096 [0.0942, 0.1311] | 0.1008 [0.0858, 0.1255] | 0.1024 [0.0862, 0.1267] |
| Null mean, SD | 0.1076, 0.0117 | 0.1048, 0.0128 | 0.1104, 0.0095 | 0.1021, 0.0101 | 0.1035, 0.0103 |
| Null minimum, maximum | 0.0811, 0.1722 | 0.0774, 0.1720 | 0.0834, 0.1565 | 0.0793, 0.1524 | 0.0731, 0.1562 |
| Real row | 0.2381 | 0.2242 | 0.1648 | 0.1657 | 0.2580 |
| At or above the real row | 0 | 0 | 0 | 0 | 0 |
| B1 random (0.1138): at or above it | 2,708 (*inside*) | 2,229 (*inside*) | 3,303 (*inside*) | 1,283 (*inside*) | 1,538 (*inside*) |
| Margin (real minus median) | +0.1318 | +0.1209 | +0.0552 | +0.0649 | +0.1556 |
| Real over median | 2.24 | 2.17 | 1.50 | 1.64 | 2.52 |

### Named units (CustomObstacles, PedestriansOnRoad, Wall), rank-averaged (secondary)

| | m23 | m40 | j09 | B3-behaviour | B3-infraction |
|---|---:|---:|---:|---:|---:|
| Null median [2.5%, 97.5%] | 0.1089 [0.0987, 0.1376] | 0.1065 [0.0967, 0.1342] | 0.1133 [0.0996, 0.1332] | 0.1061 [0.0959, 0.1319] | 0.1098 [0.0928, 0.1341] |
| Null mean, SD | 0.1119, 0.0105 | 0.1090, 0.0099 | 0.1141, 0.0087 | 0.1082, 0.0091 | 0.1109, 0.0106 |
| Null minimum, maximum | 0.0924, 0.1780 | 0.0911, 0.1789 | 0.0926, 0.1601 | 0.0905, 0.1724 | 0.0830, 0.1681 |
| Real row | 0.2884 | 0.1992 | 0.1871 | 0.1157 | 0.2523 |
| At or above the real row | 0 | 0 | 0 | 1,664 (*inside*) | 0 |
| B1 random (0.0955): at or above it | 9,973 (*below*) | 9,877 (*below*) | 9,968 (*below*) | 9,805 (*below*) | 9,454 (*inside*) |
| Margin (real minus median) | +0.1795 | +0.0927 | +0.0738 | +0.0096 | +0.1424 |
| Real over median | 2.65 | 1.87 | 1.65 | 1.09 | 2.30 |

On these units B1 random sits below four of the five nulls: 98.1 to 99.7% of their draws are at or above it. This report does not
explain why.

### Named units, top-10 (secondary; the task's cell)

| | m23 | m40 | j09 | B3-behaviour | B3-infraction |
|---|---:|---:|---:|---:|---:|
| Null median [2.5%, 97.5%] | 0.1191 [0.1017, 0.1587] | 0.1128 [0.0979, 0.1576] | 0.1236 [0.1042, 0.1543] | 0.1157 [0.0994, 0.1502] | 0.1159 [0.0948, 0.1495] |
| Null mean, SD | 0.1220, 0.0150 | 0.1178, 0.0158 | 0.1252, 0.0131 | 0.1177, 0.0127 | 0.1175, 0.0139 |
| Null minimum, maximum | 0.0928, 0.2031 | 0.0911, 0.2150 | 0.0940, 0.1973 | 0.0918, 0.1936 | 0.0848, 0.1980 |
| Real row | 0.3946 | 0.3102 | 0.2983 | 0.1523 | 0.2869 |
| At or above the real row | 0 | 0 | 0 | 214 (*top tail*) | 0 |
| B1 random (0.1191, not gated): at or above it | 4,981 (*inside*) | 3,741 (*inside*) | 6,516 (*inside*) | 3,784 (*inside*) | 4,003 (*inside*) |
| Margin (real minus median) | +0.2756 | +0.1974 | +0.1747 | +0.0365 | +0.1709 |
| Real over median | 3.31 | 2.75 | 2.41 | 1.32 | 2.47 |

## The margins compared, m23 against B3-behaviour

| Unit set, metric | m23 minus B3-behaviour | m23's margin | B3-behaviour's margin | d | Gap between null medians | Word for d |
|---|---:|---:|---:|---:|---:|---|
| Primary, rank-averaged (primary) | +0.0570 | +0.0960 | +0.0427 | +0.0533 | +0.0037 | *m23's margin is the larger* |
| Primary, top-10 | +0.0725 | +0.1318 | +0.0649 | +0.0670 | +0.0055 | *m23's margin is the larger* |
| Named, rank-averaged | +0.1727 | +0.1795 | +0.0096 | +0.1699 | +0.0028 | *m23's margin is the larger* |
| Named, top-10 (the task's cell) | +0.2424 | +0.2756 | +0.0365 | +0.2390 | +0.0034 | *m23's margin is the larger* |

m23 minus B3-behaviour = d + the gap between null medians in every row (checked to 1e-12). All are points with no interval. The
band for the words is D55's 0.01, unchanged. Here every d is at least five times that band. The locked pair-bootstrap interval
for the primary lead is [-0.0043, +0.1349], 0.139 wide, and d has no interval of its own.

## Per unit (secondary, rank-averaged)

Each unit's real score minus its null's mean on that unit. Each row has one run.

| Unit | m23 | m40 | j09 | B3-behaviour | B3-infraction |
|---|---:|---:|---:|---:|---:|
| Animals | +0.001 | -0.001 | +0.055 | +0.001 | +0.243 |
| BadParking | +0.087 | +0.115 | +0.055 | +0.094 | +0.049 |
| CustomObstacles | +0.026 | +0.009 | +0.022 | +0.016 | +0.201 |
| FullyBlocked | +0.033 | +0.042 | +0.023 | -0.003 | +0.003 |
| PedestriansOnRoad | +0.248 | +0.062 | +0.047 | -0.005 | +0.140 |
| RightConstruction | +0.174 | +0.227 | +0.017 | +0.148 | +0.075 |
| Wall (named only) | +0.256 | +0.200 | +0.151 | +0.011 | +0.083 |

m23's margin over B3-behaviour sits mostly on PedestriansOnRoad (+0.248 against -0.005) and Wall (+0.256 against +0.011). On
those two units behaviour's members do no better than random members of the same shape. On BadParking and RightConstruction the
two rows' margins are close. On CustomObstacles, the unit that carries the caption lead on H28's fresh pools (D46), m23's members
add only +0.026 over random. PedestriansOnRoad on H21b is 9 failing routes from 4 pairs
(`results/h21/seed-repeat-inflation/report.md`), so its margin may come partly from grouping one pair's seed copies together.
This null cannot tell (see below).

## Plain reading

On the pool where m23 was chosen, every row, the two unfitted logs included, groups failures far better than random routes in
groups of the same shape. The five null medians sit within 0.006 of each other on the primary cell (within 0.011 in every cell),
so no row's shape gives it a real head start, and the
lead of m23 over behaviour is almost all margin over its null: +0.053 of +0.057 on the primary cell, and +0.239 of +0.242 in the
task's 0.395 against 0.152 cell. On the three named units, behaviour's groups are hardly better than random members of their
shape, while m23's are 2.65 times its null. That is what a method chosen on these three units, on this pool, would be expected to
show. D54 and D55 found the same pattern of shape-matched nulls close together on H28's fresh pool, at a lower level
(0.069 to 0.073). None of this is evidence for m23 on any pool it was not chosen on.

## What this cannot show

- H21b chose m23 (and m40 and j09). A large margin is what selection on this pool gives, so nothing here bears on held-out pools.
- The null holds the 593 routes fixed, so it does not cover route sampling, which the pair-bootstrap intervals do. d has no
  interval, and a d past the band is not shown to exceed that noise.
- Each margin is a row against its own shape, not a common yardstick. The nulls keep different shapes.
- Keeping the overlaps is a choice. A null that draws each group on its own was not run.
- Relabelling within seed breaks any link that the real groups keep between a pair's copies on different seeds. H21b's units are
  mostly seed copies, so these nulls may be narrower than one that kept that link, and the PedestriansOnRoad margins may partly be
  copy grouping.
- 0 of 10,000 is a count, not a p-value. The resolution is 1 in 10,000.
- SimLingo only, one pool. No look ledger is kept for H21b, and none was started.

## Proposed line (not applied)

For `research/findings.md`, after the "Best-of-N null" bullet:

> - Size-matched relabelling null on H21b (D56, post hoc, descriptive, dev data, not evidence: H21b chose m23; protocol
>   e9a2ef46, measured, `results/h21/d56-h21b-size-null/report.md`): with each row's groups, per-seed sizes and overlaps kept and
>   failing members relabelled within seed (10,000 draws per row, routes fixed), m23, m40, j09 and both logs sit above every
>   draw on the primary units (m23 0.190 against 0.094 [0.083, 0.114]), the five null medians lie within 0.006 of each other, and
>   B3-behaviour sits inside its null on the reports' three units (0.116 against 0.106, 17% of draws at or above), so m23's dev
>   lead over B3-behaviour is almost all margin (+0.053 of +0.057 primary; +0.239 of +0.242 in the 0.395 against 0.152 named
>   top-10 cell; points, no interval).

## Commands

```bash
git fetch origin lw/20261226-132245-3449 && git merge --no-ff 49c76995   # ff-only refused: this branch had one newer commit
OMP_NUM_THREADS=2 PYTHONPATH=src nice -n 10 /opt/miniconda3/bin/python results/h21/d56-h21b-size-null/run.py   # produced results.json, run.log
PYTHONPATH=src /opt/miniconda3/bin/python -m pytest -q tests/test_d56_h21b_size_null.py
python scripts/check_sealed_imports.py
```

The sandbox refused `nice`'s priority change ("setpriority: Operation not permitted"), so both runs went at normal priority with
two threads. `run.log` holds the first run's printed lines. The second run, made to check reproducibility, wrote a `results.json`
equal to the first in every field except `seconds` (34.7 against 49.4), and the first run's files were put back.
