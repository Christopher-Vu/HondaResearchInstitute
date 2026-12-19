# D28: independent reproduction of D27's printed numbers (protocol)

**Descriptive.** Written 2026-12-19 by laptop worker 20261219-025803-23856, committed before `score.py` exists and
before any number below is recomputed. It chooses, tunes or adds no method and changes no locked reading (H27 stays
`no_conclusion`). Dev data only; nothing reads `gaps/sealed/` or any UniAD file.

## Why

D27 (`results/h21/h27-three-seed-robust/`, protocol 40294856, results 0d35cd8d) is printed in the mock paper's
Section 4.2: m23's three-seed H27 ratio minus its H21b ratio, +0.67 [−0.21, 1.38]
(`docs/mock-paper/neurips/main.tex:696`). Every D27 number came from one script that imports the shared scorers. A
second computation written from the prose definitions alone checks that the printed numbers do not depend on a bug in
that code path.

## Independence

Read before this protocol: `research/findings.md`, `docs/prereg-views.md`, `results/h27/report.md`, D27's
`protocol.md` and `report.md`, the prose of `docs/research/experiments/f2d-unpooled/protocol.md` (the metric),
`results/h21/chance-floor/report.md` (null 2) and `results/h21/floor-ratio-ci/protocol.md` (the floor inside a
draw), and `results/h21/repro/score_repro.py` as a structural reference. **Not read** until this folder's numbers are
committed: `view_score.py`, `sprint_score.py`, `score_views.py`, `chance.py`, D27's `run.py`, the `run.py` files it
imports, `h27-fresh-seeds/read.py`, and the tests of all of these. `score.py` imports none of them.

## Data (paths checked 2026-12-19)

| Pool | Routes and outcomes | Axes | D27 counts |
|---|---|---|---|
| H27, three seeds (27 to 29) | `results/savio/f2d-h27/res3/` | `results/h27/axes3/` | 589 scored, 188 failing, 100 pairs, 5 primary units |
| H21b, seeds 24 to 26 | `results/h21/h21b/` | `results/h21/h21b/axes/` | 593 scored, 174 failing, 100 pairs, 6 primary units |
| H27, two seeds (27, 28), Part C column only | `results/h27/` | `results/h27/axes/` | 393 scored, 126 failing, 7 primary units |

A route is scored if it is in `routes.jsonl`; it fails if `success` is false. The pair key is the manifest `pair`
with any `-sNN` suffix removed (H21b's `pair` carries the seed; prereg A1).

## Definitions, from the prose

- **Unit slice:** the failing scored `pilot_slice` routes whose `practice_gaps` hold `F2D_<unit>`.
- **Units rule** (`f2d-unpooled/protocol.md`, Units): a type is admitted if its slice routes fail at least 1.5 times
  as often as its twin routes (`pilot_neighbourhood` routes whose `neighbourhood_of` holds the type), over scored
  routes, with at least 5 failing slice routes. Primary units: admitted minus Wall. Gate: the lists and counts
  above.
- **Axes:** a row's first 10 distinct axes, in file order (an axis equal as a route set to an earlier one is
  skipped).
- **Jaccard** is weighted: a route counts with its pair's draw count (1 on the full pool). Empty with empty is 0.
- **Rank-averaged best match** for a unit: the mean over k = 1 to 10 of the best Jaccard among the first k axes.
  **Top-10:** the best Jaccard among all 10. A row with fewer than 10 distinct axes (B3-infraction has 8) uses all of
  them for every k above its count (interpretation: "top-k" cannot hold more axes than exist). Row score: the mean
  over primary units.
- **Floor (null 2):** 10 disjoint random axes of s failing routes, cut in blocks of s from one random permutation of
  the failing routes; s in {1, 2, 3, 5, 8, 12, 16, 24, 32, 48, 64, 96, 128} plus floor(n / 10), keeping sizes with
  10s ≤ n, n the number of failing routes. Each size is scored on the same 2,000 permutations; the floor is the
  largest mean over sizes (best size). The best size is chosen per metric.
- **Floor inside a draw:** the same construction on the failing routes with draw count > 0 (n counts them once),
  Jaccard weighted by the draw counts, 2,000 permutations per draw shared by all sizes, best size chosen in the draw.
- **Ratio:** rank-averaged row score on the primary units over the rank-averaged floor, both on the same pool or draw.
- **Bootstrap:** 2,000 draws; each draws 100 counts from a multinomial over the sorted 100 pair keys (equivalent to
  drawing pairs with replacement). Draw 0 is the full pool and gives the point. Median and 2.5th / 97.5th
  percentiles (numpy linear interpolation) over draws 1 to 2,000. Axes and units are held at the full pool's.
- **Paired difference (Part A):** H27 and H21b hold the same 100 pair keys (asserted), so draw b applies one count
  vector to both pools. Difference per draw: three-seed ratio minus H21b ratio. Point: point minus point.
- **Labels,** as D27's protocol defines them, band 0.02 in ratio units: *above* if the lower end exceeds the bar by
  more than 0.02, *below* mirrored, *edge* if an end is within 0.02 of the bar, *includes* otherwise. Score-scale
  pair contrasts are *separated* if the interval clears 0 by more than 0.002.
- **Per-unit (Part C):** unit floor is the unit's mean null-2 score at the joint best size of the rank-averaged
  floor; unit ratio is score over unit floor; share is the unit score over the sum of the primary units' scores. The
  best axis is the first axis, in rank order, reaching the unit's top-10 Jaccard; its size counts all its routes.
- **Floor 97.5th percentile (Part B):** read here as the 97.5th percentile of the per-permutation score at the best
  size (interpretation; D27 does not define it in prose).

## Seeds and draw count

Main run: seed 20261219. Bootstrap counts from `numpy.random.default_rng(seed)`, 2,000 draws. Permutations for the
floor of pool p in draw b from `default_rng([seed, p, b])` (b = 0 is the full-pool floor), 2,000 per draw.

Noise yardstick: the whole computation is repeated with seeds 20261219 to 20261223 (five runs). σ is the standard
deviation of each number over the five runs. The main run's numbers are the reported ones.

Cost: about 4 × 10⁹ cheap array operations per run (the floor inside every draw dominates); estimated a few CPU-minutes
per run at 3 threads, under 30 minutes for all five. If a run takes more than 15 minutes, the yardstick drops to three
runs and the report says so.

## What is reproduced

Every number in the tables of D27's `report.md` listed here, compared with D27's `results.json` at full precision
(read only after this folder's results are committed) and with the printed rounding.

**Part A, floor ratio** (point, bootstrap median, 2.5 to 97.5 percentile): m23 three seeds 2.78, med 2.39
[1.51, 3.13]; m23 H21b 2.11, med 1.82 [1.06, 2.63]; **m23 three seeds minus H21b +0.67, med +0.54 [−0.21, +1.38],
label includes** (the printed number); m23 three-seed label against 1: above. Same three cells for m40 (2.00, 1.73
[1.08, 2.94]; 1.86, 1.66 [0.98, 2.48]; +0.13, +0.13 [−0.70, +1.03]), B3-infraction (2.11, 1.86 [1.37, 2.51]; 2.38,
2.00 [1.60, 2.46]; −0.27, −0.15 [−0.60, +0.38]) and B3-behaviour (1.77, 1.55 [1.00, 2.75]; 1.48, 1.28 [0.82, 1.70];
+0.30, +0.27 [−0.17, +1.51]). Floors: three seeds 0.084, med 0.101 [0.080, 0.123]; H21b 0.090, med 0.107
[0.087, 0.127].

**Part B, top-10 table**, rows m23, m40, j09, query-mean, img-mean-allseq, B3-behaviour, B3-infraction: rank-averaged
score, its ratio and its interval minus B3-behaviour; top-10 score, its ratio and its interval minus B3-behaviour
(the 42 cells of D27's table). Floors: best size 18 under both metrics; rank-averaged 0.0844 (97.5th percentile
0.1046), top-10 0.1067 (0.1337). The seven pair contrasts of D27's pair table under both metrics, and the set of
separated pairs among all 21 per metric (D27: rank-averaged {m23 − j09, m23 − img-mean-allseq, query-mean − j09,
query-mean − img-mean-allseq, B3-infraction − img-mean-allseq}; top-10 the same four plus m40 − img-mean-allseq, with
B3-infraction − img-mean-allseq edge).

**Part C, m23 per unit** on three seeds, units PedestriansOnRoad, CustomObstacles, RightConstruction, FullyBlocked,
BadParking, Animals, Wall: score, top-10, share (primary units only), unit floor, unit ratio, best axis (rank, size,
unit routes held of the unit's failing routes); joint best size 18. The H21b and two-seed per-unit scores in the same
table (recorded there; recomputed here on those pools' own axes).

## Tolerance

| Kind of number | Point | Bootstrap median and interval ends |
|---|---|---|
| Score scale: scores, score contrasts, floors, unit floors, shares | 0.002 | 0.02 |
| Ratio scale: ratios and ratio differences | 0.02 | 0.2 |
| Counts, sizes, ranks, unit lists, labels | exact | exact |

Why these:

- **Points on the full pool are deterministic.** With axes and units fixed, a full-pool score has no randomness, so it
  must agree to D27's rounding; 0.002 covers three-decimal rounding of both sides. Floors are means over 2,000 random
  permutations, whose standard error is expected near 0.0003, so 0.002 also holds them.
- **Bootstrap statistics carry Monte Carlo noise** that no reproduction can remove: D27's percentile ends are one
  realisation of 2,000 draws, and so are these. The earlier independent rescore measured about 0.01 of seed-to-seed
  spread on score-scale interval ends (`results/h21/repro/report.md`); 0.02 is about twice that.
- **Ratio-scale numbers are score-scale numbers divided by a floor of 0.08 to 0.10,** so their noise is about ten
  times larger. The tolerances are scaled by ten, the conversion D27's own protocol uses ("0.02 in ratio units is
  about 0.002 in score units at these floors").

**Verdict per number:** *match* if within tolerance; *noise* if outside it but |difference| ≤ 3√2 σ (two independent
realisations, three standard deviations), σ from the five-run yardstick; *mismatch* otherwise. A number with σ = 0
(a deterministic point) can only match or mismatch. Every *noise* and *mismatch* verdict is explained in the report
by file and line of D27's `run.py`, read only after these numbers are committed. A *mismatch* in a number the mock
paper prints goes under "Heads-up for the mock paper" with the paper's file:line and corrected text; this folder does
not edit `docs/mock-paper/`.

## What this cannot show

- It checks D27's arithmetic and its reading of the definitions, not the definitions: a choice both scripts make the
  same way (pair key, fixed axes, the floor's size grid) is not tested.
- Where the prose is ambiguous (the interpretations marked above), a mismatch may be a reading difference rather than
  an error; the report says which.
- The axes files are inputs, not refit here.

## Outputs

`score.py`, `tests/test_d27_repro.py` (in `tests/`, which `pytest.ini` collects), `results.json`, `run.log`, `report.md`.

    PYTHONPATH=src /opt/miniconda3/bin/python results/h21/d27-repro/score.py
