# D57: do the H27 rows score above random groups of their own shape? (report)

**Post hoc, descriptive.** H27 is SimLingo's fresh two-seed pool (seeds 27 and 28, 393 routes), whose locked read is
`no_conclusion` with m23 at 1.27 times the random floor. That read stays `no_conclusion`. This is not a significance test: it was
designed after every H27 row's scores and many post hoc checks on H27 had been read, and it holds the 393 routes fixed, so its tail
shares describe this one pool and are not an error rate for any claim. Nothing was refit, chosen or added. No tagged row,
`VARIANTS.md` or the method count (325) changes, and nothing read `gaps/sealed/` or any UniAD file.

Protocol `docs/research/experiments/d57-h27-size-null/protocol.md` (390d39b3) was committed alone, before `run.py` (835f9e0e), its
test (0304651c) and any D57 number; results and run log are f67121cc. Run 2026-12-26 PT, 52.1 seconds on the laptop. Two earlier
runs of the same code gave a `results.json` identical to it in every field but the run time. Every number below is **measured** and
stored in `results.json` (protocol sha256 `3acf62b8...`, which matches the committed protocol).

## Answer

**Answer 1, in the protocol's fixed words (two-seed pool, rank-averaged): for all seven rows, *the row scores above its own group
sizes*.** Four rows (j09, B3-infraction, query-mean, img-mean-allseq) sit above every one of 10,000 draws of a null of their own
shape. Three sit *in the null's top tail*: m23 (2 draws of 10,000 at or above it), m40 (27) and B3-behaviour (76).

**Answer 2 (two-seed pool, rank-averaged): *about the same margin*.** m23 sits +0.0316 above its own null's median and
B3-behaviour +0.0256 above its own, so d = +0.0060, inside the 0.01 band. m23's whole lead over B3-behaviour, +0.0083, splits into
that d and +0.0024 from m23's null median sitting above behaviour's.

So on the locked pool, m23 and B3-behaviour both group failures better than random routes in groups of their shapes, but only just,
and m23's groups add about as much over their shape as behaviour's do. m23's small fresh lead is mostly not its shape, but there is
little of it to explain.

**Secondary cells (no answer is read from them):**

- **Top-10, two-seed pool:** *B3-behaviour's margin is the larger* (d = -0.0362). m23 is in its null's top tail (7 of 10,000) and
  B3-behaviour is above every draw.
- **Three-seed pool (seeds 27 + 28 + 29), rank-averaged:** *m23's margin is the larger* (d = +0.0810; m23 +0.1468 against
  B3-behaviour +0.0658). Six rows sit above every draw; img-mean-allseq sits *inside the null* (416 of 10,000 at or above).

Every guess in the protocol came out the way it leaned except one: B3-behaviour was guessed *not told apart* (60%), and it scores
above its own group sizes.

## Gate: passed (measured)

**Two-seed pool.** All 90 checked values agree with the committed files exactly (largest difference 0.0; tolerance 1e-4):

- 393 routes and 126 failing (61 on seed 27, 65 on seed 28); every route id starts with its seed; the seven primary units equal
  `results/h27/read.json`'s;
- with no shuffle, every rebuilt group equals its stored group as a set, in stored order, for all seven rows;
- each row's rank-averaged and top-10 points (14 values) and its seven per-unit rank-averaged points (49) equal `read.json`;
- each row's `minus_B3_behaviour` with `build_pool`'s 2,000 pair draws (seed 0, 100 pairs), delta and both ends (18 values),
  equals `read.json`'s;
- B1 random equals `read.json`'s floor (0.09850) and `results/h21/top10-secondary/top10.json`'s top-10 floor (0.12845), and each
  row's ratio to B1 random equals `read.json`'s `ratios` (7 values; m23 1.2706).

**Three-seed pool.** All 76 values agree exactly with `results/h27/read3.json` (589 routes, 188 failing: 61, 65 and 62 on seeds
27, 28 and 29; five units) and with D27's top-10 floor (0.10675, `results/h21/h27-three-seed-robust/results.json`).

Every row's groups were rebuilt from committed files (`results/h27/axes/` and `axes3/`), so no row was dropped. The input files'
sha256 values are in `results.json`. `tests/test_d57_h27_size_null.py` reruns the two-seed gate and checks, for each row, one
shuffled relabelling: every group's route count on every seed is kept, the count of each seed's routes in each set of groups is kept
(so every overlap is kept), only failing routes go into groups, the groups stay distinct, and members move. All 8 tests pass.

## The rule

D55's class rule, imported through D56's `run.py` (`results/h21/d56-h21b-size-null/run.py`). In a row's run each failing route
has a *pattern*, the set of group places that hold it, and routes with one pattern form a *class*. For one null draw, the class
labels of each seed's failing routes are shuffled within that seed, and each group is rebuilt as the union of its classes. So every
group keeps its place, its route count on each seed and every overlap; only which failing routes of a seed fill which groups
changes. The generator is `default_rng(57)`, used in the protocol's order (two-seed pool first, then the three-seed pool).

## Each null, two-seed pool

"At or above" counts null draws at or above the value, out of 10,000. B1 random's place uses the same words as the rows.

### Rank-averaged (primary)

| | m23 | m40 | j09 | B3-behaviour | B3-infraction | query-mean | img-mean-allseq |
|---|---:|---:|---:|---:|---:|---:|---:|
| Null median | 0.0936 | 0.0965 | 0.0988 | 0.0912 | 0.0969 | 0.0936 | 0.0972 |
| [2.5%, 97.5%] | [0.0821, 0.1098] | [0.0817, 0.1208] | [0.0871, 0.1140] | [0.0787, 0.1116] | [0.0831, 0.1147] | [0.0810, 0.1142] | [0.0849, 0.1151] |
| Null mean, SD | 0.0942, 0.0071 | 0.0978, 0.0100 | 0.0993, 0.0069 | 0.0923, 0.0085 | 0.0975, 0.0080 | 0.0946, 0.0086 | 0.0978, 0.0078 |
| Null minimum, maximum | 0.0764, 0.1274 | 0.0744, 0.1562 | 0.0801, 0.1288 | 0.0741, 0.1315 | 0.0728, 0.1304 | 0.0735, 0.1395 | 0.0775, 0.1397 |
| Real row | 0.1252 | 0.1355 | 0.1591 | 0.1168 | 0.1858 | 0.1672 | 0.1634 |
| At or above the real row | 2 (*top tail*) | 27 (*top tail*) | 0 | 76 (*top tail*) | 0 | 0 | 0 |
| B1 random (0.0985): at or above it | 2,530 | 4,219 | 5,180 | 2,236 | 4,209 | 2,905 | 4,314 |
| Margin (real minus median) | +0.0316 | +0.0390 | +0.0603 | +0.0256 | +0.0888 | +0.0736 | +0.0662 |
| Real over null median | 1.34 | 1.40 | 1.61 | 1.28 | 1.92 | 1.79 | 1.68 |
| Null median over B1 random | 0.95 | 0.98 | 1.00 | 0.93 | 0.98 | 0.95 | 0.99 |
| Real over B1 random (locked ratio) | 1.27 | 1.38 | 1.62 | 1.19 | 1.89 | 1.70 | 1.66 |

B1 random is *inside* every null. Monte Carlo standard errors of the three top-tail shares are 0.0001 (m23), 0.0005 (m40) and
0.0009 (B3-behaviour), so all three are far from the 0.025 line. Other quantiles (0.5%, 5%, 25%, 75%, 95%, 99.5%): m23 0.0794,
0.0837, 0.0892, 0.0986, 0.1070, 0.1157; B3-behaviour 0.0767, 0.0801, 0.0859, 0.0977, 0.1081, 0.1184; B3-infraction 0.0794,
0.0851, 0.0919, 0.1025, 0.1114, 0.1203; the other rows are in `results.json`.

### Top-10 (secondary)

| | m23 | m40 | j09 | B3-behaviour | B3-infraction | query-mean | img-mean-allseq |
|---|---:|---:|---:|---:|---:|---:|---:|
| Null median | 0.1090 | 0.1132 | 0.1172 | 0.1091 | 0.1069 | 0.1103 | 0.1153 |
| [2.5%, 97.5%] | [0.0890, 0.1396] | [0.0909, 0.1473] | [0.0982, 0.1433] | [0.0897, 0.1372] | [0.0879, 0.1324] | [0.0896, 0.1419] | [0.0957, 0.1424] |
| Null maximum | 0.1765 | 0.1836 | 0.1682 | 0.1787 | 0.1559 | 0.1794 | 0.1707 |
| Real row | 0.1656 | 0.1691 | 0.2607 | 0.2019 | 0.2225 | 0.2404 | 0.2145 |
| At or above the real row | 7 (*top tail*) | 14 (*top tail*) | 0 | 0 | 0 | 0 | 0 |
| B1 random (0.1285): at or above it | 938 | 1,653 | 1,830 | 810 | 461 | 1,127 | 1,483 |
| Margin (real minus median) | +0.0566 | +0.0559 | +0.1435 | +0.0929 | +0.1156 | +0.1301 | +0.0992 |

B1 random is *inside* every top-10 null too (shares 0.046 to 0.183).

## The margins compared (m23 against B3-behaviour)

| Cell | m23 minus B3-behaviour | = d | + null-median gap | Word |
|---|---:|---:|---:|---|
| Two-seed, rank-averaged (answer 2) | +0.0083 | +0.0060 | +0.0024 | *about the same margin* |
| Two-seed, top-10 (secondary) | -0.0363 | -0.0362 | -0.0001 | *B3-behaviour's margin is the larger* |
| Three-seed, rank-averaged (secondary) | +0.0850 | +0.0810 | +0.0040 | *m23's margin is the larger* |
| Three-seed, top-10 (secondary) | +0.1087 | +0.1017 | +0.0070 | *m23's margin is the larger* |

d is a point with no interval. The locked pair-bootstrap interval for the two-seed rank-averaged lead is [-0.0748, +0.0385], 0.113
wide, so no d here is shown to exceed route-sampling noise. As the protocol worked out in advance, the two-seed lead (+0.0083) is
itself under the 0.01 band, so *about the same margin* was the word unless the two null medians differed by more than 0.0017 in
behaviour's favour or 0.0183 in m23's; they differ by +0.0024.

## Each null, three-seed pool (secondary, rank-averaged)

| | m23 | m40 | j09 | B3-behaviour | B3-infraction | query-mean | img-mean-allseq |
|---|---:|---:|---:|---:|---:|---:|---:|
| Null median [2.5%, 97.5%] | 0.0876 [0.0771, 0.1059] | 0.0855 [0.0750, 0.1091] | 0.0896 [0.0792, 0.1038] | 0.0836 [0.0740, 0.1042] | 0.0884 [0.0753, 0.1059] | 0.0869 [0.0760, 0.1064] | 0.0881 [0.0784, 0.1069] |
| Null maximum | 0.1397 | 0.1487 | 0.1171 | 0.1245 | 0.1300 | 0.1333 | 0.1307 |
| Real row | 0.2344 | 0.1684 | 0.1456 | 0.1495 | 0.1778 | 0.2322 | 0.1044 |
| At or above the real row | 0 | 0 | 0 | 0 | 0 | 0 | 416 (*inside*) |
| Margin | +0.1468 | +0.0829 | +0.0560 | +0.0658 | +0.0895 | +0.1454 | +0.0163 |
| Real over null median | 2.68 | 1.97 | 1.63 | 1.79 | 2.01 | 2.67 | 1.18 |

B1 random (0.0844) is *inside* every null. On top-10 every row but img-mean-allseq (135 of 10,000, *in the null's top tail*) is
above every draw; the full top-10 cell is in `results.json`.

## Per unit (secondary, rank-averaged)

Each unit's real score minus its null's mean on that unit. Each row has one run.

**Two-seed pool**

| Unit | m23 | m40 | j09 | B3-behaviour | B3-infraction | query-mean | img-mean-allseq |
|---|---:|---:|---:|---:|---:|---:|---:|
| Animals | -0.008 | -0.025 | +0.069 | +0.005 | +0.130 | +0.033 | +0.311 |
| BadParking | +0.079 | +0.079 | +0.012 | +0.075 | +0.025 | +0.030 | -0.002 |
| ConstructionPedestrian | +0.100 | +0.063 | +0.064 | +0.037 | +0.058 | +0.051 | +0.079 |
| ConstructionPermutations | -0.009 | -0.026 | +0.032 | -0.006 | +0.008 | -0.009 | -0.009 |
| CustomObstacles | +0.022 | +0.007 | +0.059 | +0.013 | +0.223 | +0.016 | +0.077 |
| FullyBlocked | +0.047 | +0.014 | +0.038 | +0.035 | +0.015 | -0.018 | +0.003 |
| PedestriansOnRoad | -0.014 | +0.151 | +0.144 | +0.013 | +0.160 | +0.404 | +0.001 |

**Three-seed pool**

| Unit | m23 | m40 | j09 | B3-behaviour | B3-infraction | query-mean | img-mean-allseq |
|---|---:|---:|---:|---:|---:|---:|---:|
| BadParking | +0.007 | +0.204 | +0.033 | +0.069 | +0.028 | +0.130 | -0.005 |
| CustomObstacles | +0.015 | +0.015 | +0.014 | +0.021 | +0.207 | +0.037 | +0.064 |
| FullyBlocked | +0.046 | +0.018 | +0.027 | +0.015 | +0.003 | -0.013 | -0.001 |
| PedestriansOnRoad | +0.584 | +0.134 | +0.152 | +0.136 | +0.171 | +0.376 | +0.000 |
| RightConstruction | +0.077 | +0.036 | +0.052 | +0.082 | +0.035 | +0.191 | +0.018 |

On the two-seed pool m23's margin sits on BadParking (+0.079), ConstructionPedestrian (+0.100) and FullyBlocked (+0.047), and
on PedestriansOnRoad m23 scores below its null's mean (-0.014; 0.061 against 0.075). On the three-seed pool PedestriansOnRoad
gives m23 +0.584, more than three times any other row's margin there except query-mean's (+0.376). That fits what D36, D37 and D45 found from other
angles: m23's level on fresh SimLingo seeds rises and falls with whether it builds a PedestriansOnRoad group, and on two-seed H27 it
does not.

## Plain reading

On the locked two-seed pool, every row groups failures better than random routes in groups of the same shape. The seven null
medians lie within 0.008 of each other (0.0912 to 0.0988), close to B1 random (0.93 to 1.00 times it), so no row's shape gives it
a head start of note. But m23 and B3-behaviour clear their nulls by little: m23 is 1.34 times its null's median, behaviour 1.28,
and their margins differ by 0.006. Shape-matched nulls therefore do not change what the locked read says: on fresh seeds 27 and
28, m23's groups do about as much as behaviour's. On the three-seed pool the picture is the H21b one (D56: m23 +0.096 against
behaviour +0.043), with m23's margin more than twice behaviour's, almost all of it on PedestriansOnRoad.

## What this cannot show

- The null holds the 393 routes fixed, so it does not cover route sampling, which the locked pair-bootstrap intervals do. d has no
  interval, and a d past the band is not shown to exceed that noise.
- Each margin is a row against its own shape, not a common yardstick. The nulls keep different shapes.
- Keeping the overlaps is a choice. A null that draws each group on its own was not run.
- Relabelling within seed breaks any link that the real groups keep between a pair's copies on different seeds (99 of the 100
  pairs have routes on both seeds), so these nulls may be narrower than one that kept that link.
- A row above its null groups failures better than random groups of its shape on this pool. That says nothing about selection
  inflation, about why m23 reads low on this pool, about UniAD, or about whether any row beats behaviour.
- "0 of 10,000" is a count, not a p-value. The resolution is 1 in 10,000.
- SimLingo only. The three-seed pool shares two of its three seeds with the locked pool, so the two cells are not independent.

## Proposed line (not applied)

For `research/findings.md`, in "Lessons and constraints" after the "Best-of-N null" bullet (after D56's line, if that lands):

> - Size-matched relabelling null on H27 (D57, post hoc, descriptive, protocol 390d39b3, measured,
>   `results/h21/d57-h27-size-null/report.md`; not a significance test; H27's locked `no_conclusion` stands): with each row's
>   groups, per-seed sizes and overlaps kept and failing members relabelled within seed (10,000 draws per row, routes fixed), all
>   seven rows of the locked two-seed read score above their own shape, but m23 (0.125 against a null median of 0.094, 2 of 10,000
>   draws at or above) and B3-behaviour (0.117 against 0.091, 76 of 10,000) only in the null's top tail, and their margins are
>   about the same (+0.032 and +0.026; d +0.006, a point with no interval); on the three-seed pool m23's margin is the larger
>   (+0.147 against +0.066), almost all on PedestriansOnRoad.

## Commands

```bash
git fetch ~/autoresearch-local/land lw/20261226-180823-5239:refs/remotes/land/d56 main:refs/remotes/land/main
git merge --ff-only land/main          # brings D56 (round 252) onto this branch; no local commits were ahead
OMP_NUM_THREADS=2 PYTHONPATH=src nice -n 10 /opt/miniconda3/bin/python -m pytest -q tests/test_d57_h27_size_null.py
OMP_NUM_THREADS=2 PYTHONPATH=src nice -n 10 /opt/miniconda3/bin/python results/h21/d57-h27-size-null/run.py > results/h21/d57-h27-size-null/run.log 2>&1
python scripts/check_sealed_imports.py
```

Inside the sandbox `nice` printed "setpriority: Operation not permitted" and ran the tests at normal priority. The three runs of
`run.py` went outside the sandbox so `nice -n 10` took effect. `run.log` and `results.json` are from the third run; the first two
gave `results.json` contents identical to the third except `seconds` (54.6 for the first).
