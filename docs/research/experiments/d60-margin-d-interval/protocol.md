# D60: how wide is d's pair-bootstrap interval? (protocol)

**Post hoc, descriptive.** Written 2026-12-27 PT by laptop worker 20261227-094213-5634, before any D60 code or number exists.
Standing backlog item 4. It was designed after D56 (H21b), D57 (H27), D59 (seed copies counted once) and code audits r50 and r51
had been read; code audit r53 (of D59) had not landed. It is an interval for a number that D56, D57 and D59 already report, not
a try: no method is chosen, tuned or ranked, nothing is refit, and the method count (325) and `VARIANTS.md` do not change. **It
cannot change any locked word** (H27's `no_conclusion` stays), any tagged row, any locked reading, any stored group or any bar.
**H21b is the dev pool that chose m23**, so nothing on H21b is evidence. **No H28 file is read.** Nothing reads `gaps/sealed/` or
any UniAD file. No file of D26, D54 to D59, H21b, H27 or the locked scorer is edited.

**It is not a significance test.** Every row's scores, its own-shape null and d had been read before this was designed. An interval
below describes pair resampling on one pool with the groups fixed. It is not an error rate for any claim, and no look ledger is
kept for H21b or H27.

**One overlap to name.** Review r65 (concern 445) noted that H27's three-seed pool (seeds 27, 28, 29) holds the same 589 routes as
the seed-27-to-29 part of H28's pool. This study scores that pool as D57 and D59 did, from H27's own files. Whether scoring it
counts as a look at H28 is that concern's open question; this study does not settle it.

## Question

D56, D57 and D59 split m23's lead over B3-behaviour into two parts:

    m23 minus B3-behaviour = d + (m23's null median minus B3-behaviour's null median)

where a row's **margin** is its real score minus the median of its own-shape null, and **d** is m23's margin minus B3-behaviour's
margin. Every report says "d is a point with no interval" (D57 `report.md:115`; D59 `report.md:27`, `:168`, `:229`; code audit r51
`:29`, `:140`). D60 asks: **when the Fail2Drive pairs are resampled, how wide is d's interval, and does it include 0, in each
cell?** It asks the same for m23 against B3-infraction, as a second contrast.

## Terms

- A **row** is one stored grouping of a pool's failing routes. Here: m23, B3-behaviour, B3-infraction, each one stored run.
- The **own-shape null** of a row (D56's and D57's): within each seed, the failing routes swap group memberships at random (D55's
  class `relabel`), so every group keeps its place, its route count on every seed and every overlap. One such shuffle is an
  **inner draw**.
- An **outer draw** is one pair-bootstrap resample: the pool's 100 Fail2Drive pairs drawn with replacement, each route then
  counted as many times as its pair was drawn.
- **Collapsed** means scored with each pair's seed copies counted once (D26's any-copy rule, as D59 used it). **Route level** is the
  same code with collapsing off.
- The **lead** is m23's real score minus the rival's real score.

## Already known (read before this was written)

Committed points, from D56, D57 and D59 (10,000 inner draws each; generators 56, 57, 59). Margins are real minus null median.

| Pool, level, metric | m23 margin | B3-behaviour margin | d | B3-infraction margin | m23 minus B3-infraction margin |
|---|---:|---:|---:|---:|---:|
| H21b primary, route, rank-averaged | +0.0960 | +0.0427 | +0.0533 | +0.1192 | -0.0232 |
| H21b primary, route, top-10 | +0.1318 | +0.0649 | +0.0670 | +0.1556 | -0.0237 |
| H21b primary, collapsed, rank-averaged | +0.0661 | +0.0237 | +0.0424 | +0.0787 | -0.0126 |
| H21b primary, collapsed, top-10 | +0.0845 | +0.0296 | +0.0549 | +0.0916 | -0.0071 |
| H27 two-seed, route, rank-averaged | +0.0316 | +0.0256 | +0.0060 | +0.0888 | -0.0572 |
| H27 two-seed, route, top-10 | +0.0566 | +0.0929 | -0.0362 | +0.1156 | -0.0590 |
| H27 two-seed, collapsed, rank-averaged | +0.0215 | +0.0253 | -0.0038 | +0.0756 | -0.0541 |
| H27 two-seed, collapsed, top-10 | +0.0424 | +0.0837 | -0.0413 | +0.1020 | -0.0596 |
| H27 three-seed, route, rank-averaged | +0.1468 | +0.0658 | +0.0810 | +0.0895 | +0.0573 |
| H27 three-seed, route, top-10 | +0.2104 | +0.1087 | +0.1017 | +0.1207 | +0.0896 |
| H27 three-seed, collapsed, rank-averaged | +0.1167 | +0.0656 | +0.0510 | +0.0695 | +0.0472 |
| H27 three-seed, collapsed, top-10 | +0.1558 | +0.1081 | +0.0477 | +0.1045 | +0.0513 |

Committed lead intervals, all from `score_views.build_pool(..., 2000, 0)`, the locked pair bootstrap (2,000 outer draws, seed 0):

| Pool, level, metric | m23 minus B3-behaviour [95%] | m23 minus B3-infraction [95%] | Source |
|---|---|---|---|
| H21b primary, route, rank-averaged | +0.0570 [-0.0043, +0.1349] | -0.0242 [-0.0930, +0.0600] | `rescore-final/h21b-check/score-seed0.json`; `top10-secondary/top10.json`; D26 |
| H21b primary, route, top-10 | +0.0725 [-0.0049, +0.1831] | -0.0198 [-0.1039, +0.0967] | `top10.json`; D26 |
| H21b primary, collapsed, rank-averaged | +0.0480 [-0.0422, +0.1431] | -0.0126 [-0.0890, +0.0856] | D26 |
| H21b primary, collapsed, top-10 | +0.0615 [-0.0537, +0.1836] | -0.0031 [-0.1090, +0.1306] | D26 |
| H27 two-seed, route, rank-averaged | +0.0083 [-0.0748, +0.0385] (locked) | -0.0606 [-0.1200, -0.0191] | `results/h27/read.json`; `top10.json` |
| H27 two-seed, route, top-10 | -0.0363 [-0.1440, +0.0378] | -0.0569 [-0.1637, +0.0238] | `top10.json` |
| H27 two-seed, collapsed | none committed | none committed | |
| H27 three-seed, route, rank-averaged | +0.0850 [-0.0405, +0.1567] | +0.0566 [-0.0304, +0.1238] | `results/h27/read3.json`; D26 |
| H27 three-seed, route, top-10 | +0.1087 [-0.0617, +0.2256] | +0.0948 [-0.0707, +0.2035] | D26 |
| H27 three-seed, collapsed, rank-averaged | +0.0543 [-0.0611, +0.1474] | +0.0418 [-0.0488, +0.1207] | D26 |
| H27 three-seed, collapsed, top-10 | +0.0555 [-0.1025, +0.2153] | +0.0555 [-0.1024, +0.2042] | D26 |

D26 (`results/h21/pair-collapsed-rescore/results.json`) stores row minus m23; the table negates it. The committed null medians of
m23 and each rival lie within 0.009 of each other in every cell, so at the point d is most of the lead. Not known: how much the null medians move
when the pairs are resampled, and so how wide d's interval is.

## Cells, rows, contrasts

| Pool | Role | Loaded by | Units |
|---|---|---|---|
| H21b | dev pool that chose m23, not evidence | D59's `load("h21b")` (D56's `load`) | primary only (six prereg units); the named set is not run |
| H27 two-seed | the main H27 reading | D59's `load("two_seed")` (D57's `load`) | the seven primary units of `read.json` |
| H27 three-seed | descriptive only, no answer is read | D59's `load("three_seed")` (D57's `load`, `results/savio/f2d-h27/res3/`) | the five primary units of `read3.json` |

Each pool is scored on both metrics (rank-averaged, primary; top-10, secondary; `docs/prereg-views.md`) at both levels (route,
collapsed): 12 cells. Rows: m23, B3-behaviour, B3-infraction, one stored run each, as D56 and D57 load them. Contrasts:
**m23 against B3-behaviour** (the question) and **m23 against B3-infraction** (second contrast).

**Headline cells:** m23 against B3-behaviour, route level, rank-averaged, on H21b (dev, not evidence) and on H27 two-seed (the main
H27 reading). Every other cell and the B3-infraction contrast are secondary.

## The resampling

**Outer draws: the locked pair bootstrap's own draws.** `score_views.build_pool({pool: model}, 2000, 0)`: column 0 is the identity
(every route weight 1); columns 1 to 2,000 count how often each pair (`pair_key`, the `-sNN` suffix stripped, prereg A1) was drawn
when the pool's 100 pairs are drawn with replacement, and each route takes its pair's count as its weight. At the collapsed level each
item takes its pair's count through D26's `item_weights` (an item's copies share one pair). Every row, both contrasts and both levels
use the same outer draws. This is why the outer draws use seed 0, not 60: the route-level leads then reproduce the locked and
committed lead intervals exactly (a gate below), and d's interval is compared with the lead's interval on the same draws, so no second
source of resampling noise enters the comparison. **B = 2,000** outer draws, fixed by that choice.

**Inner draws: D56's and D57's relabelling, imported, generator 60.** One `numpy.random.default_rng(60)` (PCG64) for the whole run.
Order of use: pools H21b, H27 two-seed, H27 three-seed; inside a pool, rows m23, B3-behaviour, B3-infraction; inside a row, inner
draw 0 to N-1, each one call of D55's `relabel` on the row's stored run (one `Generator.permutation` per seed, ascending, inside
D54's `relabel`). Both levels are scored on the same relabelled groups. **N = 10,000** inner draws per row and pool.

**The same N relabellings are scored under every outer draw** (common inner draws). The relabelling acts on the pool's own routes,
and the relabelled groups are weighted by the outer draw exactly as the real groups are. So inside each outer draw the null is the
row's own-shape null on the resampled pool, as far as a weighted pool can express it: a pair drawn twice carries the same labels
twice. Common inner draws make the Monte Carlo error of the null medians move d's interval mostly as a whole, rather than widen it;
the split-half check below measures this.

**Inside outer draw b**, for each row, level and metric (the locked scorer's `run_unit_scores` and the mean over units):

- real_b = the row's real score;
- med_b = the median over the N inner draws of the relabelled row's score (`numpy.median`);
- margin_b = real_b - med_b; for a rival, d_b = margin_b(m23) - margin_b(rival);
- lead_b = real_b(m23) - real_b(rival); gap_b = med_b(m23) - med_b(rival). So d_b = lead_b - gap_b in every draw (checked to 1e-12).

**The interval** (`score_views.contrast`, the locked rule): the point at b = 0; the 2.5th and 97.5th percentiles of b = 1 to 2,000
(numpy's linear interpolation). The same is reported for the lead, the gap and each row's margin.

## Counts and Monte Carlo error

**Timing first.** A small run on this laptop (100 inner draws per row and pool, both levels, all 2,001 outer draws in one scoring
call; no score printed) took 17.3 ms per inner draw summed over the three pools and three rows. N = 10,000 is about 3 minutes of
scoring plus the medians (0.4 s per 10,000 by 2,001 array), so the run is estimated at under 15 minutes with `nice -n 10` and
`OMP_NUM_THREADS=2`. Cap: 3 hours. N = 10,000 matches D56, D57 and D59, so the identity cell's null is as large as theirs.

**Monte Carlo error of each null median.** At each outer draw, the order-statistic standard error of the median of N draws:
(x(N/2 + 0.98 sqrt N) - x(N/2 - 0.98 sqrt N)) / 3.92, ranks 4,902 and 5,098 of the sorted 10,000 (the distribution-free 95% interval
for a median, divided by 3.92). From the committed null SDs (0.007 to 0.013) this is expected near 0.0001 to 0.0002. **Criterion:**
in every cell and contrast, for both rows, the largest of these over the 2,001 outer draws is smaller than a tenth of d's interval
width. The run reports the median and the largest per row and cell. If a cell fails, its words are printed with "Monte Carlo error
too large" and not read. N is not changed after any number is seen.

**Split-half check (descriptive).** d's interval is recomputed from inner draws 0 to 4,999 alone and from 5,000 to 9,999 alone, both
ends reported. Half the difference of the two halves' ends is a rough size of the inner-draw error of each end at N = 10,000.

**Monte Carlo error of the interval ends from B.** The same order-statistic rule on the 2,000 outer draws (ranks 36 and 64 for the
2.5th percentile, 1,937 and 1,965 for the 97.5th) gives each end's standard error. It is the locked read's own error and is reported,
not controlled.

## Gate (before anything is reported)

A pool is reported only if all of these hold. If H21b or H27 two-seed fails, the run stops and nothing is reported but the failure;
if only H27 three-seed fails, its cells are not reported, the failure is, and the other two stand. A failed row is not repaired,
replaced or rebuilt from methods.

1. **Layout.** Routes, failing routes per seed and units equal D59's committed `results.json` (D59's `check_layout`), and the outer
   draws have 100 pairs and an all-ones column 0.
2. **Real scores at the identity.** At b = 0 (that is, with B = 1 at the identity resample), every row's real rank-averaged and top-10
   score equals D56's or D57's committed point (route level) and D59's committed collapsed point, within 1e-9.
3. **Lead intervals.** Every committed lead interval in the table above (point and both ends) is reproduced by this run's lead within
   1e-9: same draws, same scorer.
4. **Null medians, so d, at the identity.** For every pool, level, metric and row, the committed null median (D56 or D57 at route
   level, D59 collapsed) sits at a mid-rank share of this run's identity null, (strictly below + half of equal) / N, inside
   0.5 +/- 4 x 0.5 x sqrt(1/N + 1/10,000) = [0.4717, 0.5283]. Real scores match to 1e-9, so this is d at the identity reproducing
   D56's, D57's and D59's d within the inner-draw Monte Carlo error. 36 checks at 4 standard errors: a false failure has odds near 1
   in 500. The report also prints each identity d minus the committed d and its standard error.

## How each outcome is described (fixed now)

- **d's interval** (each cell, each contrast): lower end > 0, *above 0*; upper end < 0, *below 0*; otherwise *interval includes 0*.
  If the end nearer 0 lies within 2 of its own outer-draw standard errors of 0, the word gets *(on the edge)*.
- **Width against the lead's**, from r = (d's width) / (the lead's width) on the same draws: r >= 1.1, *wider than the lead's
  interval*; r <= 0.9, *narrower than the lead's interval*; otherwise *about as wide as the lead's interval*. In the three route-level
  rank-averaged cells of m23 against B3-behaviour the lead's interval is the locked one (gate 3).
- **Agreement with the lead:** the lead's interval gets the same three words; the report says whether d's word and the lead's word
  are the same in each cell.
- **The answer** (the two headline cells): "d's interval includes 0" or "d's interval is above (below) 0", with the width word. The
  other ten cells and the B3-infraction contrast get the same words, labelled secondary. Three-seed words are descriptive only.
- No word here is a test, a significance statement or evidence that either row is better.

## Predictions (guesses, written before any number)

The null medians of m23 and its rivals sit within 0.009 of each other and should move together under resampling, since both follow
the same units' sizes. So d's interval should be close to the lead's interval moved by the small gap.

- Headline, H21b route rank-averaged: d's interval *includes 0* 75% (else *above 0*); H27 two-seed route rank-averaged: *includes 0*
  97%.
- Width word in the two headline cells: *about as wide as the lead's interval* 65%, *wider* 20%, *narrower* 15% (each cell).
- d's word equals the lead's word in all 12 cells of m23 against B3-behaviour: 75%.
- Secondary, m23 against B3-behaviour, *includes 0*: H21b route top-10 75%; H21b collapsed, both metrics, 90% each; H27 two-seed
  top-10 and both collapsed cells, 95% each; H27 three-seed, all four cells, 88% each. All 12 cells *include 0*: 45%.
- Second contrast, m23 against B3-infraction: H27 two-seed route rank-averaged *below 0* 65% (its lead is below 0); every H21b and
  three-seed cell *includes 0* 85% each.
- The Monte Carlo criterion passes in every cell: 95%. The gate passes on the first run: 85%.

## What this cannot show

- H21b chose m23; nothing on H21b bears on held-out pools.
- The interval covers pair resampling with each row's stored groups fixed, not refitting the groupings on resampled pools.
- The null inside each outer draw relabels the pool's own routes, so a pair drawn twice keeps one set of labels on both copies. A
  null that relabels the copies of a resampled pool apart is not run; it could be wider.
- The inner relabellings are common to all outer draws; their error moves the interval mostly as a whole (split-half check).
- The percentile interval's coverage for d is not tested here; earlier coverage tests (`results/h21/interval-calibration/`,
  `paired-gap-coverage/`) scored other quantities.
- Each margin is a row against its own shape, not a common yardstick; d is a difference of two such margins.
- SimLingo only. The three-seed H27 pool shares two seeds with the two-seed pool, and its routes with H28's seeds 27 to 29.

## Cost and files

Laptop CPU only, estimated under 15 minutes (cap 3 hours), `nice -n 10`, `OMP_NUM_THREADS=2`. Code
`results/h21/d60-margin-d-interval/run.py` (imports D59's `run.py` and through it D57's, D56's, D55's, D54's and D26's; nothing
copied), outputs `results.json` and `run.log`, report `report.md` with one table per pool, test
`tests/test_d60_margin_d_interval.py` (the gate's fixed parts at the identity, and one outer draw of every row recounted by hand from
plain sets and pair counts at both levels). The report proposes, and does not apply, one line for `research/findings.md`.
