# D58: which scoring units carry each row's margin over its own size-matched null? (protocol)

**Post hoc, descriptive.** Written 2026-12-26 PT by laptop worker 20261226-230558-31274, after D54 to D57 and code audits r48 to
r50 had been read, and before any D58 code or number exists. Standing backlog item 4. It splits stored nulls by unit; it is not a
try: no method is chosen, tuned or ranked, and the method count (325) and `VARIANTS.md` do not change. **It cannot change any
locked word** (H27 `no_conclusion`, H28 `not_shown`), any tagged row, any locked reading, any stored group or any bar. **H21b is
the dev pool that chose m23**, so a margin there is expected from selection and is not evidence. Nothing reads `gaps/sealed/` or
any UniAD file. No file of D54 to D57, H21b, H27 or H28 is edited.

**It is not a significance test.** Every pool's routes are held fixed, every row's scores and its own null had been read, and a
unit's share below is a point with no interval.

**It is a look at H28's pool.** It draws a new random stream on P5 and computes per-unit null medians and spreads that D54 and D55
did not store. Under review r63's count (23 looks: H28's own three, its recount, D46 to D55, and code audits r37, r38, r40 to
r44, r48 and r49; `results/h21/review-20261226-r63.md`) it would be look 24. The report proposes a ledger row and does not apply
it.

## Question

D54 and D55 (H28's five-seed pool P5), D56 (H21b) and D57 (H27's two-seed pool) found each row above a null that keeps its own
groups' places, per-seed sizes and overlaps and gives them random failing members from the same seed. Each row's **margin** is its
real score minus its null's median. D58 asks which scoring units carry each row's margin, and whether it is the same units on all
three pools. In particular:

- **Q1.** Is m23's margin on H21b and H27 carried by PedestriansOnRoad and the route-L8 units, Wall and CustomObstacles, whose
  best matches in m23 come from the route-L8 axes (`results/h21/method-search-synthesis-20261214/report.md`, "Wall and
  CustomObstacles come from the partner")?
- **Q2.** Is the caption row's H28 margin carried by CustomObstacles, as D46 and D51 found for its lead over B3-behaviour?
- **Q3.** For each row scored on more than one pool, do the same units carry its margin?

## Already known (read before this was written)

- **The margins** (rank-averaged, real minus null median, from each study's committed `results.json`): H28 caption +0.0948,
  B3-behaviour +0.0774, B3-infraction +0.0944 (D54, D55); H21b primary units m23 +0.0960, m40 +0.0766, j09 +0.0369, B3-behaviour
  +0.0427, B3-infraction +0.1192, named units m23 +0.1795 and B3-behaviour +0.0096 (D56); H27 two-seed m23 +0.0316, m40 +0.0390,
  j09 +0.0603, B3-behaviour +0.0256, B3-infraction +0.0888, query-mean +0.0736, img-mean-allseq +0.0662, and on the three-seed
  secondary pool m23 +0.1468 (D57).
- **Each study committed, per row and unit, the real rank-averaged score and its null's mean** (`per_unit`, keys `real`,
  `null_mean`, `real_minus_null_mean`), not the per-unit median, spread or draws. Every `results.json` holds summaries only, so
  there are no stored draws to reuse, and D58 draws again. **I read those per-unit tables and saw their shares** (each unit's
  `real_minus_null_mean` over their sum) while reading the studies, so the guesses below are close to read-offs for the mean split
  defined below. What is new here is the per-unit median and spread, the split's gate, the fixed words and the cross-pool reading.
  What I saw: on H21b's primary units m23's largest shares are PedestriansOnRoad about 0.44 and RightConstruction about 0.31, with
  CustomObstacles about 0.05; on the named units PedestriansOnRoad and Wall about 0.47 and 0.48; on H27 two-seed m23's largest are
  ConstructionPedestrian about 0.46 and BadParking about 0.36, with PedestriansOnRoad slightly negative; on the three-seed pool
  PedestriansOnRoad about 0.80; the caption row's CustomObstacles about 0.36 and PedestriansOnRoad about 0.20 on H28.
- Code audit r50 (`results/h21/code-audit-20261226-r50.md`): on H21b's primary units PedestriansOnRoad gives 0.252 of the 0.319
  sum of m23's per-unit gaps over B3-behaviour. Code audit r49: B3-behaviour's CustomObstacles score on P5 sits above its per-unit
  null's 97.5% quantile. D45 (`results/h21/unit-reliance/report.md`): PedestriansOnRoad carries m23's level on every fresh pool
  that reads high; H27 two-seed is the exception. D46 and D51: CustomObstacles carries the caption row's lead over B3-behaviour on
  H28. These are about levels and leads; none splits a margin over a null by unit.
- **Row nulls are slightly right-skewed:** in the committed nulls the row's mean minus its median is between +0.0005 and +0.003
  (`null.mean` and `null.quantiles.50`), largest on H21b's named units.

## Cells, rows and units: exactly as D54 to D57

| cell | role | pool and loader | rows (one stored run each, unless said) | units |
|---|---|---|---|---|
| H28 | primary | P5, D52's `load_pool` (via D54's `run.py`) | caption (six runs, D54), B3-behaviour, B3-infraction (D55) | the seven `primary_units` of `read-s27-31.json` |
| H21b | primary | D56's `load` | m23, m40, j09, B3-behaviour, B3-infraction (D56) | D56's primary set (six units) |
| H21b named | secondary, read for Q1 only | the same draws | the same rows | D56's named set: CustomObstacles, PedestriansOnRoad, Wall |
| H27 | primary | D57's `load("two_seed")` | m23, m40, j09, B3-behaviour, B3-infraction, query-mean, img-mean-allseq (D57) | `read.json`'s seven `primary_units` |
| H27 three-seed | secondary | D57's `load("three_seed")` | the same seven rows from `results/h27/axes3/` | `read3.json`'s five units |

Wall is scored only in the H21b named cell. Each study's `run.py` is imported, not copied.

## The null

**Rule.** Each study's own relabelling, imported: D54's `relabel` for the caption's six disjoint runs, D55's class rule
(`relabel`, D54's rule applied to membership classes) for every one-run row. Per seed, in pool order, the labels of that seed's
failing routes are put in a uniformly random order and handed back; every group keeps its place, its route count on every seed
and every overlap. Scoring: D54's `scored_point` (the locked scorer at the point, every route weight 1), which gives per draw the
row and its per-unit scores for both metrics, with the caption row's unit scores from D46's `median_run_unit_scores`, so in
every draw the row is the mean of its unit scores.

**Generator.** One `numpy.random.default_rng(58)` (PCG64) for the whole run, not the studies' 54 to 57. Order of use: cell H28,
then H21b (both unit sets scored on the same relabelled groups, as D56), then H27, then H27 three-seed. Inside a cell: draw 0 to
N-1; inside a draw, rows in the study's order (H28: caption, B3-behaviour, B3-infraction; H21b and H27: the table's order);
inside a row, its runs in file order; inside a run, seeds ascending, one `Generator.permutation` call per seed.

**Draws.** N = 10,000 per row and cell, as in each study.

## Per-unit quantities (fixed now)

For one cell, row and metric, with U units: real_u is the real row's score on unit u, so the real row is their mean. Over the
10,000 draws, unit u's null scores have mean mu_u, median nu_u and SD sigma_u; the row's null has mean mu (equal to the mean of
the mu_u) and median nu. The study's committed margin is M_D = real minus nu_D, its own null median.

- **Unit part** a_u = real_u - mu_u. Their mean, **A** = real - mu, is the margin over the null's mean, exactly.
- **Skew term** S = mu - nu: the row null's mean minus its median, a row-level number no unit owns.
- **Stream term** E = nu - nu_D: the change in the null median from the new random stream.
- **Identity:** M_D = A + S + E, exactly. D58's own margin is M = A + S.
- **Share** s_u = a_u / (U A) = a_u / (sum of a_v). Shares add to 1.
- **The brief's quantity, the median split:** b_u = real_u - nu_u, their mean B, and the **remainder** R = M_D - B.

**Departure from the brief, decided now.** The brief names b_u as the per-unit quantity and asks that the per-unit values average
to each study's margin within 1e-3. Medians do not add: the mean of the per-unit medians is not the median of the row. The row
nulls' own skew is already up to 0.003 (above), and per-unit best-match scores are likely to be more skewed than their mean over
units, so R may exceed 1e-3 for reasons that are not errors (a reasoned guess, not a measurement). So D58 reports b_u, B and R
for every unit and row, not gated; gates the mean split, which adds exactly, at the brief's 1e-3; reads every word from the mean
split; and says for each row whether the median split names the same carriers.

## Gate (before anything is reported)

The run stops, and nothing is reported but the failure, unless:

- **G0, each study's own gate passes**, imported and called unchanged: D54's and D55's on P5, D56's on H21b, D57's on the two-seed
  pool. Each rebuilds every stored group with no shuffle and reproduces its locked read's points and intervals within 0.0001. As
  in D57, if D57's three-seed gate fails, that secondary cell is dropped and reported as dropped, and the rest stands.
- **G1, the real rows (the brief's 1e-4).** Every real per-unit rank-averaged score equals its study's committed `per_unit` `real`
  within 0.0001 (H28 caption D54, H28 rivals D55, H21b D56 both unit sets, H27 D57 both pools), and every real row point, both
  metrics, equals the study's committed real value within 0.0001. In every draw, the row equals the mean of its unit scores within
  1e-12, both metrics.
- **G2, the split against each study's margin (the brief's 1e-3).** For every cell, row and metric, |A + S - M_D| (which is |E|)
  and |mu - mu_D| are at most 0.001. For rank-averaged, where the studies stored per-unit null means, every |mu_u - mu_D,u| is at
  most 0.001 or five Monte Carlo standard errors of the difference of two independent 10,000-draw means, 5 sigma_u sqrt(2/N),
  whichever is larger.

## Words (fixed now)

- **When a split is read.** A row's shares are read in a cell only when A >= 0.01 (D55's band). Below it the parts are given as
  points, *margin too small to split*, and the row is left out of Q3 for that cell.
- **A unit's word,** from s_u: s_u >= 0.5 *carries the margin*; 1.5/U <= s_u < 0.5 *holds a large part*; -1.5/U < s_u < 1.5/U
  *holds a small part or none*; s_u <= -1.5/U *pulls against the margin*. 1.5/U is one and a half even shares: 0.214 for seven
  units, 0.25 for six, 0.30 for five, 0.50 for three (so with three units the large-part band is empty).
- **Carriers:** the units taken in descending share (ties by unit name) until their shares add to at least 0.5. A word or
  carrier set is marked *(edge)* when a share, or the running sum at the last carrier, lies within 0.01 of the bound it was read
  against.
- **Q1, per cell** (H21b primary, H21b named, H27; H27 three-seed secondary), with the named units those of PedestriansOnRoad,
  CustomObstacles and Wall that the cell scores: s(PedestriansOnRoad) >= 0.5, *PedestriansOnRoad carries m23's margin*; else the
  named units' shares add to at least 0.5, *PedestriansOnRoad and the route-L8 units together carry it*; else *the named units do
  not carry it*. On H21b's named cell the named units are all its units, so their shares add to 1 and only the first two words
  can occur; there the reading is which of the three.
- **Q2** (H28): CustomObstacles' unit word in the caption row, *CustomObstacles carries / holds a large part of / holds a small
  part or none of / pulls against the caption row's margin*.
- **Q3, per row** over the primary cells where it is read (H28, H21b primary, H27; at least two needed): *same carriers* if the
  carrier sets are equal; *a shared carrier* if they differ but some unit is in every set; *different carriers* if no unit is.
- **Median split:** for a row and cell where A >= 0.01 and B >= 0.01, *the median split agrees* if its carriers (same rule, from
  b_u) equal the mean split's, else *the median split differs*.

Top-10 gets the same outputs and words, labelled secondary, with no answer read from it.

## Outputs

1. Per cell, row and metric: real, mu, nu, the row null's SD, nu_D, mu_D, M_D, A, S, E, B, R.
2. Per unit: real_u, mu_u, nu_u, sigma_u, mu_D,u (rank-averaged), a_u, s_u and its word, b_u and its share.
3. Carriers by the mean split and by the median split, and the agreement word.
4. The answers to Q1, Q2 and Q3.
5. **Per-unit contrasts (secondary, points, no words)** for the pairs the studies compared: H28 caption minus B3-behaviour and
   minus B3-infraction (D55), m23 minus B3-behaviour on H21b (both unit sets, D56) and on H27 (both pools, D57): the difference of
   unit parts per unit, its mean, and beside it the study's committed d.
6. The gate's largest differences. One table per pool in the report.

## Predictions (guesses, written before any D58 number, informed by the committed per-unit tables)

- G2 passes: 90%. |R| > 0.001 in at least half of the primary rank-averaged row-cells: 65%. The median split agrees in at least
  three quarters of the primary rank-averaged row-cells where it is read: 70%.
- Q1: H21b primary *the named units do not carry it* 65% (PedestriansOnRoad and CustomObstacles together just under half, likely
  marked *(edge)*), else *together carry it*; H21b named *PedestriansOnRoad and the route-L8 units together carry it* 85%, with
  Wall and PedestriansOnRoad the carriers and CustomObstacles *a small part or none*; H27 *the named units do not carry it* 90%,
  with ConstructionPedestrian and BadParking the carriers; H27 three-seed *PedestriansOnRoad carries m23's margin* 90%.
- Q2: *CustomObstacles holds a large part of the caption row's margin* 85%; *carries* 10%.
- Q3: m23 *different carriers* 85%; B3-behaviour *different carriers* 75%; B3-infraction *a shared carrier*, CustomObstacles,
  70%; m40 *different carriers* 70%; j09 *a shared carrier* 50%.

## What this cannot show

- A share is a point: the routes are held fixed and no interval is formed, so a unit named here is not shown to carry the margin
  under route sampling. Monte Carlo noise in a share is about sigma_u / 100 over U A, small next to the 0.01 edge mark for most
  units; shares near a bound are marked.
- A unit part is the row's own level on that unit over random members of its own shape. It is not a lead over any rival; output 5
  gives the per-unit difference for the studies' own comparisons, as points.
- The pools score different units (H28 has PedestrianCrowd; H27 has ConstructionPedestrian and ConstructionPermutations; only
  H21b's named cell has Wall), so "the same units" can only name a unit both pools score.
- The null relabels within seed and breaks seed-copy links, as in D54 to D57; most units are seed copies of a few pairs.
- H21b chose m23, partly on PedestriansOnRoad and Wall; H27 and H28 are fresh pools but every row's scores there had been read.

## Cost and files

Laptop CPU only, about 3 minutes (cap 20), run with `nice -n 10` and `OMP_NUM_THREADS=2`. Code
`results/h21/d58-size-null-per-unit/run.py`, outputs `results.json` and `run.log`, report `report.md`, test
`tests/test_d58_size_null_per_unit.py` (gate G1 on every cell, and one draw: sizes and overlaps kept, the row equal to the mean of
its unit scores, and the split's identity).
