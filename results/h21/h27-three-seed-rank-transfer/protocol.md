# D35: does a stored row's rank on H21b predict its rank on the three-seed H27 pool? (protocol)

**Post hoc, descriptive.** Written 2026-12-20 by laptop worker 20261220-004005-13886 and committed before `run.py`
exists, before any three-seed axis of a j row is fitted and before any three-seed number below is computed. Standing
backlog item 4 (robustness). It changes no locked reading: H27 stays `no_conclusion` (`results/h27/report.md`). It
chooses, tunes and refits no method: the rows are rank-transfer's 24 logged rows, so `VARIANTS.md` is unchanged. Dev
data only; nothing reads `gaps/sealed/` or any UniAD file.

## Question

`results/h21/rank-transfer/` (two-seed H27: seeds 27 and 28) found Spearman rho 0.21 [−0.25, 0.59] on the
VARIANTS.md score and 0.78 [0.47, 0.92] on the floor ratio, so by its rule "no conclusion". Its intervals resampled
the 24 rows, not the Fail2Drive pairs. A third fresh seed (29) has since driven, and D15 and D29 put m23's three-seed
rise on seed 29. This asks whether H21b rank carries over to the three-seed pool, how much of that depends on seed
29, and whether the two-seed and three-seed rho differ, with intervals that resample pairs.

## What was already seen before this protocol (disclosure)

- `rank-transfer/report.md`, `rank-transfer.json`, `rank-transfer-why/report.md`: every row's H21b and two-seed
  score, both rho values and their row-bootstrap intervals, the per-unit picture (PedestriansOnRoad sets the
  VARIANTS.md order). Read in full.
- `results/h27/read3.json` and D27's report (`h27-three-seed-robust/report.md`): the three-seed scores (rank-averaged
  and top-10 on the five primary units) and floor ratios of the seven stored rows below. The three-seed floor
  (0.0843831) and units were printed while writing this.
- D15 (`h27-seed-pairs`) and D29 (`h27-three-seed-sens`) reports: the four rows' ratios on two-seed subsets.
- Structure, checked while writing this (no outcome read): scored routes and pairs per seed in `res3/` are 27: 199
  routes, 100 pairs; 28: 194, 99; 29: 196, 99. The fit scripts, `pool_axes.py`, `cache_methods.py`, every sibling
  module they load, `rank-transfer/run.py`, `score_views.py` and `chance.py` are byte-identical to rank-transfer's
  code commit 58a00d1 (`git diff 58a00d1 HEAD` on those paths is empty).
- **Not seen:** any three-seed axis or score of the 17 j rows; any three-seed score of any row on the three named
  units; any rank correlation on the three-seed pool or a seed cut; any pair-bootstrap interval of a rho.

## Which rows have stored three-seed axes

Seven of the 24 rows have three-seed axes in `results/h27/axes3/` (Savio job 42759542, the locked three-seed read):
m23, m40, j09, B3-behaviour, B3-infraction, query-mean, img-mean-allseq. **The other 17 (j51, j53, j68, j66, j46, j42,
j38, j44, j50, j18, j19, j48, j32, j62, j58, j31, j36) have no three-seed axes in any committed file**, so they are
fitted here on `results/savio/f2d-h27/pooled3/` (`cache.npz`, `cache-w50.npz`, `frames.npz`) with the identical frozen
code and parameters rank-transfer used: `rank-transfer/run.py`'s `SEARCHED` argv, pool order and `fit_row`, called
unchanged with only its pool folder and output folder pointed at `pooled3` and this folder's `h27x3-axes/`. route-L8
is fitted the same way (`cache_methods.py ... --method m03 --summary route --layer 8`). No new setting is introduced.
Rank-transfer's run-time drop rule carries over: a fit that errors or takes over 300 s drops its row, named, without
replacement, from every rho in this check (the gate below still uses all 24 rows on two seeds).

## Pools and scores

- **H21b:** `results/h21/h21b/` (593 routes), rank-transfer's H21b axes for all 24 rows.
- **Two-seed H27:** `results/h27/` (393 routes), rank-transfer's two-seed axes (`rank-transfer/h27-axes/` for the
  17 j rows, `results/h27/axes/` for the seven).
- **Three-seed H27:** `results/savio/f2d-h27/res3/` (589 routes), three-seed axes (`h27x3-axes/` for the 17,
  `results/h27/axes3/` for the seven).
- **Seed cuts of the three-seed pool, axes fixed** (the three-seed axes, as D29 did; members from dropped seeds leave
  each axis): drop 29 (seeds 27 + 28), seed 27 alone, seed 28 alone, seed 29 alone. A route's seed is
  `seed_of` from `h27-seed-pairs/run.py` (imported). Fixed axes were fit with every seed, so a cut asks whether the
  rank rests on one seed's outcomes given the groups; it is not a held-out test.

Two scores per row per pool, exactly as rank-transfer defines them (`score_views.pooled_row`):
1. **VARIANTS.md score:** top-10 best match, mean over the named units CustomObstacles, PedestriansOnRoad, Wall.
2. **Floor ratio:** rank-averaged best match, mean over the pool's own primary units (`units_rule` admitted minus
   Wall, recomputed on each pool and cut), over the pool's best-size random floor (`chance.method_free_floor`, 2,000
   draws, seed 0). Within one pool and one draw the floor is one constant for all rows, so the floor ratio ranks rows
   exactly as the rank-averaged primary mean does; every rho below uses that mean, and floors are computed only for
   the printed point ratios. A cut that admits no primary unit gets no floor-ratio value, and the report says so.

## Intervals: pair bootstrap, paired across pools

2,000 draws, seed 0, from **one** `score_views.build_pool` over all pools together: the pair keys are the union over
pools (manifest `pair` with any `-sNN` suffix stripped, `score_views.pair_key`, prereg A1), which must equal H21b's 100
keys, and draw b gives each pair the same count in every pool. A pair missing from a cut (one each in seeds 28 and 29)
contributes no route there. Draw 0 is the full pools and gives every point. Axes and units are fixed in every draw. In
each draw, rho is Spearman's (scipy, ties averaged) between the rows' H21b scores and their scores on the H27 pool or
cut, both in that draw. A draw in which either side's scores are all equal gives no value; such draws are counted and
left out (from a difference, if either side has none). 95% interval = 2.5th and 97.5th percentiles.

## Gates (run.py stops and writes nothing if one fails)

1. **Rank-transfer's two-seed rho reproduced to 1e-9:** the point rho on both scores from this pipeline equals the
   stored 0.2073170928342564 and 0.7771254804280341. Also, to 1e-9: every row's H21b and two-seed VARIANTS.md score
   and floor ratio, both stored floors, and rank-transfer's row-bootstrap rho intervals recomputed with its own
   `method_bootstrap`.
2. **Frozen fit code reproduces:** the 17 rows plus route-L8 refitted on the two-seed `pooled/` with the same calls
   (into a temporary folder) give the same route-id lists, axis by axis, as `rank-transfer/h27-axes/`.
3. **Three-seed inputs:** route-L8 fitted on `pooled3` equals `results/h27/axes3/route-L8.json`. The three-seed pool's
   routes (589), failing routes (188), primary units and floor best-size mean equal `read3.json`, and the seven stored
   rows' rank-averaged and top-10 scores on those units equal `read3.json` to 1e-9.
4. **Cuts:** the drop-29 cut holds exactly the two-seed pool's 393 route ids with the same outcomes; the three
   single-seed cuts hold 199, 194 and 196 routes; the union of pair keys equals H21b's 100.

## Locked readings (fixed before any number)

For any H27 pool or cut, a score's label is **above** if its rho interval lies wholly above 0, **below** if wholly
below, **includes** otherwise (no edge band, as rank-transfer). The pool's reading, rank-transfer's rule on
pair-bootstrap intervals: **"H21b rank predicts H27 rank"** if both scores are above; **"not shown to predict"** if
both include 0; otherwise **"no conclusion"** (the report says which score is which).

- **R1, three-seed:** the reading on the three-seed pool.
- **R2, seed 29:** the reading on the drop-29 cut, and **"R1 holds without seed 29"** if it equals R1, else **"R1
  changes without seed 29"**. Each seed alone gets its own reading; **"seeds agree"** if the three single-seed
  readings are equal, else **"seeds disagree"**, naming them.
- **R3, two-seed against three-seed:** per score, the paired difference rho(three-seed) − rho(two-seed) over the same
  draws. **"three-seed higher"** if its interval lies wholly above 0, **"lower"** if wholly below, **"not shown to
  differ"** otherwise. The two-seed rho uses the two-seed axes, as rank-transfer did. For like-for-like intervals, the
  two-seed pool also gets its pair-bootstrap interval and reading under the same rule.

**Descriptive, entering no reading:** Kendall tau-b beside each rho; the three-seed rho's row-bootstrap interval
(rank-transfer's `method_bootstrap`, 2,000 draws, seed 0), beside rank-transfer's recorded two-seed ones; the split of
R3's difference into drop-29 minus two-seed (same seeds 27 + 28 outcomes, three-seed against two-seed axes) and
three-seed minus drop-29 (three-seed axes fixed, seed 29's outcomes added), each with its paired interval; every row's
point scores on every pool and cut.

**findings.md:** a line goes into `research/findings.md` only if R1 is clear (the two scores agree: "predicts" or
"not shown to predict"), as rank-transfer's rule required. Otherwise none.

## Limits known now

- The 24 rows are not independent (17 of 20 searched rows pool the same whole-route L8 view). The pair bootstrap
  resamples pairs, not rows, so it carries route-sampling noise but not the row-selection noise of rank-transfer's
  interval; neither is the whole uncertainty.
- The 20 searched rows were chosen on H21b, which narrows their H21b spread and pulls rho toward 0.
- Single-seed cuts have about 60 failing routes and few failing routes per unit, so rows tie often; seeds 28 and 29
  drove on A5000 GPUs and seed 27 on A40s, so seed and GPU type cannot be told apart.
- The 17 j-row fits on three seeds are new axes; the seven stored rows were fitted in the locked read. Both use frozen
  code and settings, but only the seven were part of a pre-registered read.
- H21b scores of the searched rows are in-sample.

## Outputs

`run.py` (fits into `h27x3-axes/`, gates, scores, writes `results.json`), `run.log`,
`tests/test_h27_three_seed_rank_transfer.py` (the new arithmetic: rho per draw, labels, readings, paired difference),
`report.md`, a `docs/JOURNAL.md` entry.
