# D27: three earlier H27 checks on the three-seed H27 pool (protocol)

**Post hoc, descriptive.** Written 2026-12-18 by laptop worker 20261218-212745-30218 and committed before `run.py`
exists and before any number in Parts A3, B and C below is computed. It changes no locked reading: H27 stays
`no_conclusion` (`results/h27/report.md`), the three-seed read stays descriptive, and nothing here chooses, tunes or
adds a method (no row in `VARIANTS.md`). Dev data only; nothing reads `gaps/sealed/` or any UniAD file.

## Why

Three checks were run on the two-seed H27 pool (fresh SimLingo seeds 27 and 28): the pair-bootstrap interval of the
floor ratio (`results/h21/floor-ratio-ci/`), the prereg's secondary top-10 metric (`results/h21/top10-secondary/`) and
the per-unit decomposition of m23's ratio change (`results/h21/h27-unit-decomp/`). The three-seed read (seeds 27 to
29, `results/h27/report.md`, "Three-seed read") reversed the direction of m23's two-seed drop. This asks whether
each of those three checks reads the same on the three-seed pool.

## What was already seen before this protocol (disclosure)

- `results/h27/read3.json`: the three-seed points of seven rows (rank-averaged and top-10 scores, rank-averaged
  per-unit scores, ratios), the floor (0.0844, best size 18) and each row's rank-averaged interval against
  B3-behaviour. m23's per-unit rank-averaged scores there include PedestriansOnRoad 0.663.
- `results/h21/h27-seed-pairs/` (report and `results.json`): **the fixed-axes pair-bootstrap ratio interval of the
  four rows on the three-seed pool already exists** (m23 2.78, median 2.39 [1.51, 3.13]; m40 2.00 [1.08, 2.94];
  B3-infraction 2.11 [1.37, 2.51]; B3-behaviour 1.77 [1.00, 2.75]; floor median 0.101). Part A1 below reproduces it
  as a gate; it is not a new number.
- `results/h27/fixed-units/report.md` and the findings summary of it.
- While timing this study, the author ran one full-pool refit of the four rows on
  `results/savio/f2d-h27/pooled3/` (18 s). It reproduced `results/h27/axes3/` for all four. No draw was run.
- **Not seen:** any difference against H21b on the three-seed pool, any top-10 interval, top-10 floor or top-10
  ratio on it, any decomposition term, and m23's best-matching axes per unit on it.

## Pools

| Pool | Routes and outcomes | Axes | Primary units |
|---|---|---|---|
| H27, three seeds (27 to 29) | `results/savio/f2d-h27/res3/` (589 scored routes, 188 failing, 100 pairs) | `results/h27/axes3/` (Savio job 42759542) | `units_rule` admitted minus Wall: the five of `read3.json` |
| H27, two seeds (27, 28), comparison only | `results/h27/` (byte-equal to `results/savio/f2d-h27/res/`) | `results/h27/axes/` | seven |
| H21b, seeds 24 to 26, comparison only | `results/h21/h21b/` | `results/h21/h21b/axes/` | six |

Resampling is on Fail2Drive pairs: the manifest `pair` with any `-sNN` suffix stripped (`score_views.pair_key`,
prereg A1). 2,000 draws, `score_views.build_pool(models, 2000, seed=0)`; draw 0 is the full pool and gives the point.
Axes and units are held fixed inside the bootstrap, as in every recorded interval on these pools.

## Part A: floor-ratio interval (extends floor-ratio-ci)

Rows: m23, m40, B3-infraction, B3-behaviour. Ratio = rank-averaged best match on the primary units divided by the
best-size random floor, exactly as `h27-fresh-seeds/read.py` defines both.

- **A1, each pool's interval.** `floor_ratio_ci.bootstrap` from `results/h21/floor-ratio-ci/run.py`, imported and
  unchanged, on the three-seed paths: floor recomputed in every draw (null 2, weighted by pair counts, inner seed
  `default_rng((1, b))`, best size chosen in the draw), point by `chance.method_free_floor(…, 2000, 0)`. Reported:
  point, bootstrap median, 2.5th to 97.5th percentile over draws 1 to 2,000. **Gate:** the four points equal
  `read3.json`'s ratios, and point, median and interval of every row and of the floor equal
  `h27-seed-pairs/results.json` (`cells.primary.s27-28-29`), all to 1e-9.
- **A2, H27 (three seeds) minus H21b.** The two-seed report compared H27 with H21b cut to 67 pairs, because H27 then
  held 393 routes against H21b's 593. The three-seed pool is H21b's size by construction (100 pairs, 3 seeds, 589
  routes against 593), so the matched comparator is the full H21b pool and no subsampling is needed. H21b's draws
  come from the same `bootstrap` call on H21b's paths; **gate:** its summary equals
  `floor-ratio-ci/ratios.json` `h21b` to 1e-9. Both pools hold the same 100 pair keys, and `build_pool` sorts them, so
  draw b gives each pair the same count in both pools; `run.py` asserts the sorted pair lists are identical. The
  difference is therefore paired by pair: per draw b = 1 to 2,000, three-seed ratio minus H21b ratio. Point: point
  minus point. Interval: 2.5th and 97.5th percentile. Median reported beside it.
- **Not run: refit inside every draw** (the two-seed report's deviation D1). It costs about 2,000 × 18 s, roughly 10
  CPU-hours, on a laptop already at load 20 at the time of writing, and the global rule keeps heavy compute off it.
  So every three-seed interval here omits fit noise, like the two-seed protocol column. The two-seed D1 column is
  quoted beside it as recorded, for context only.

**Labels.** An interval gets one label against its bar (1 for a ratio, 0 for a difference), with an edge band of
0.02 in ratio units:

- *above*: lower end > bar + 0.02; *below*: upper end < bar − 0.02;
- *edge*: either end within 0.02 of the bar (inclusive);
- *includes*: otherwise (it crosses the bar by more than 0.02 on both sides).

The band keeps a label from resting on the Monte Carlo noise of a percentile end over 2,000 draws; 0.02 in ratio
units is about 0.002 in score units at these floors (0.08 to 0.10), the band Part B uses.

**Readings, per row, each against the recorded two-seed label of the same kind:**

| Reading | Three-seed interval | Two-seed counterpart (recorded) |
|---|---|---|
| A-floor | A1 ratio interval vs 1 | `floor-ratio-ci/ratios.json` `h27` (fixed axes) |
| A-H21b | A2 difference vs 0 | `ratios.json` `h27_minus_h21b_67` (protocol column) |

- **agrees**: same label on both pools;
- **differs**: different labels, neither *edge*;
- **no reading**: either label is *edge*, or a gate failed.

The two-seed A-H21b comparator (H21b-67, refit) differs from the three-seed one (full H21b, fixed axes, paired); the
label asks the same question ("is H27 outside H21b's noise at matched size?"), and the report states this beside
every A-H21b reading. Bias: the report gives median minus point for every interval; the two-seed intervals were
biased low (medians 0.13 to 0.37 below the points), and if the three-seed ones are too, the report says so.

## Part B: top-10 secondary metric (extends top10-secondary)

Rows: the seven of `top10-secondary` (m23, m40, j09, query-mean, img-mean-allseq, B3-behaviour, B3-infraction), all
from `results/h27/axes3/`. Part A's four rows are among them; the other three are included because the two-seed
readings were made over all seven. Metric, intervals, floors and readings come from `top10-secondary/run.py`,
imported and unchanged (`row_arrays`, `floors`, `describe`): top-10 best match from `score_views.pooled_row`,
contrasts by `score_views.contrast`, the floor by `chance.method_free_floor(…, metric=…)` with its best size per
metric, ratios as points.

**Gate**, to 1e-9: the primary units, the seven rank-averaged scores, the seven top-10 scores, m23's rank-averaged
interval against B3-behaviour and the rank-averaged floor equal `read3.json`.

**Edge band** for score-scale intervals: an end within 0.002 of 0 (inclusive). An interval is *separated* above or
below 0 only outside the band; an interval with an end inside it is *edge*.

**Readings**, each computed on three seeds and compared with the two-seed H27 reading recomputed by the same rule from
`top10-secondary/top10.json` (recorded):

- **B1, point order.** The pairs whose sign differs between the metrics. *agrees* if the same set of pairs swaps as on
  two seeds; *differs* otherwise. Points carry no edge.
- **B2, partial order.** The changed pairs are those separated under one metric and not the other, neither interval
  *edge*. Label *metric-sensitive* if any pair changes; *metric-stable* if none changes and no pair has an *edge*
  interval under either metric; otherwise *no reading*. Two-seed label expected from the record: metric-sensitive
  (m23 vs B3-infraction, B3-behaviour vs B3-infraction). *agrees* / *differs* on the label; *no reading* if either
  label is no reading.
- **B3, rows clearing B3-behaviour**, per metric: the set of rows whose interval against B3-behaviour is separated
  above 0. *agrees* if the set equals the two-seed set under the same metric (recorded: rank-averaged
  {B3-infraction}, top-10 {}); *differs* if not; *no reading* if any row's interval against B3-behaviour is *edge*
  under that metric.
- **B4, floor crossings.** Rows above ratio 1 under one metric and not the other. *agrees* if the set equals the
  two-seed set (recorded: none); *differs* otherwise; *no reading* if any row's ratio is within 0.02 of 1.

## Part C: per-unit decomposition of m23 (extends h27-unit-decomp)

Functions from `results/h21/h27-unit-decomp/run.py`, imported and unchanged: `describe_pool`, `decompose`,
`level_timing`, `carriers`, `gate`. Rows m23, m40, B3-behaviour, B3-infraction (the reading is m23's; the other
three are printed as the two-seed table did). Described units: the sprint's named gaps and decoys
(`results/h21/h21b/report-m23.json`) and the primary units of any of the three pools.

- **C1, three-seed per-unit table.** Per row and unit: rank-averaged and top-10 best match, timing (their ratio), the
  unit's floor at the pool's joint best size, unit ratio, share of the row total, and the best axis (rank, size,
  failing-slice overlap, overlap pairs).
- **C2, H21b to three seeds.** `decompose` with H21b in the reference slot, the same fixed order as the two-seed
  report: floor term, one term per common unit, one term per unit primary on one pool only; terms sum to the change
  (asserted). Common units also split into level and timing (`level_timing`). Printed side by side with the two-seed
  decomposition (H21b to two seeds), recomputed here and **gated** against `h27-unit-decomp/decomp.json`
  (`pools` and `decomposition`, every number, 1e-9).
- **C3, two seeds to three seeds.** The same `decompose` with two-seed H27 in the reference slot: which units carry
  m23's change between the two H27 reads. Descriptive; it has no two-seed counterpart.
- **No matched-size part.** The two-seed report needed H21b cut to 67 pairs; the three-seed pool is H21b's size, so
  the matched pool is H21b itself.

**Gate**, to 1e-9: `gate` unchanged for H21b and two-seed H27; for three seeds, the primary units, the four rows'
rank-averaged scores, their per-unit scores on the primary units and the joint floor equal `read3.json`.

**Readings:**

- **C-carrier**, by the unchanged `carriers` rule (one unit carries the change if a single term is at least half of
  it, same sign, and no other term is as large; the unit-set change carries it if the one-pool terms together are at
  least half; otherwise *spread*). The rule uses shares of the total, so it applies to a rise as to a drop.
  C2 against the two-seed m23 label (recorded: one unit, PedestriansOnRoad): *agrees* if C2 names the same label and
  unit, *differs* if not, *no reading* if |change| < 0.10 in ratio units (shares are unstable when the change is
  small; the two-seed report saw a share of 211 for a near-zero change). The report states the sign of each change
  beside the label, since the same carrier of a drop and of a rise is not the same finding.
- **C-axis**, m23's best axis for PedestriansOnRoad on each pool: *small* if it holds at most 10 routes, *large*
  otherwise; *one-pair* if at least half of its failing PedestriansOnRoad routes share one pair key. Compared with
  H21b (recorded: rank 9, 4 routes, 3 of 4 from f2d-86: small, one-pair) and two seeds (rank 1, 98 routes): *agrees*
  / *differs* on both labels. Descriptive; the pair is named.
- C3 gets a C-carrier label with no comparison.

## What this cannot show

- Post hoc: seed 29's outcomes, both H27 reads and seed-pairs' fixed-axes interval were known first.
- Axes are fixed in every interval, so fit noise is left out; the two-seed fixed-axes intervals were biased low.
- A2 pairs H27 and H21b by pair, not by route or seed, and holds axes fixed on both sides; two-seed's comparator was
  refit H21b-67 draws. The labels are comparable in question, not in construction.
- Unit sets differ (H21b 6, two seeds 7, three seeds 5); the decomposition's unit-set terms follow from the admission
  rule.
- Seeds 28 and 29 drove on A5000 GPUs and seed 27 on A40s; H21b is the pool m23 was selected on.
- Descriptive intervals, no multiplicity correction, no claim rides on them.

## Code

- `run.py` in this folder, one command; it imports the three earlier `run.py` files and the scorers and copies none of
  them. New code is only the label and agree/differ rules above and the pair-list assertion; they are tested in
  `tests/test_h27_three_seed_robust.py`.
- No existing file changes.

## Outputs

`run.py`, `results.json`, `run.log`, `report.md`.

    PYTHONPATH=src /opt/miniconda3/bin/python results/h21/h27-three-seed-robust/run.py
