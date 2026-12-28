# D61: does D60's interval for d cover a known true d? (report)

**Post hoc, descriptive. Not a significance test.** D61 tests D60's interval procedure; it is not a try. No method is chosen, tuned
or ranked, m23 stays frozen, and the method count (325) and `VARIANTS.md` do not change. **H21b is the dev pool that chose m23**, so
nothing on H21b is evidence. **H27's locked word stays `no_conclusion`**, and H28's `not_shown` stays. No tagged row, stored group,
bar or locked reading changes. No H28 data file was read (H28's `read.py` and D46's to D55's `run.py` are imported as code through
D60, as code audit r54 found for D60). The three-seed H27 pool was not run. Nothing read `gaps/sealed/` or any UniAD file.

Protocol `docs/research/experiments/d61-d-interval-coverage/protocol.md` (ad6b83a5, 20:40:55 PT on 2026-12-27) was committed alone,
before `run.py` (e7a7111c) and its test (12e8ea6e, both 20:42:52 PT). The run finished with exit 0 after 4,875.6 seconds. Every
number below is **measured** and read from `results.json` (protocol sha256 `f3e25084...`, which matches the committed protocol),
or computed from its fields where marked.

## Terms

- A **row** is one stored grouping of a pool's failing routes: m23, B3-behaviour (speed and stop behaviour) or B3-infraction (the
  infraction log), one run each.
- A row's **margin** is its real score minus the median of its own-shape null (failing routes swap group memberships within each
  seed, so every group keeps its place, its size per seed and every overlap). **d** is m23's margin minus the rival's margin.
- **D60's interval** for d is the 2.5th and 97.5th percentiles of d over the locked pair bootstrap's 2,000 outer draws. An **outer
  draw** resamples the pool's 100 Fail2Drive pairs with replacement.
- The **swap null** makes the true d exactly 0. A random mask marks each of the 100 pairs kept or swapped. Two new rows A and B are
  built group place by group place: A takes m23's memberships for kept pairs and the rival's for swapped pairs, and B takes the
  opposite. The complement mask gives the same rows reversed, so d of the complement is exactly minus d, and d's mean over masks is 0.
- A **simulated pool** is the real pool with the two stored rows replaced by A and B. There are 400 per pool and family.
- **Coverage** is the share of simulated pools whose interval holds 0. A **left miss** is an interval wholly above 0; a **right
  miss** is one wholly below 0. A calibrated 95% interval covers about 95% (380 of 400) and misses about 2.5% on each side.
- **Clopper-Pearson** (CP) is the exact binomial interval for a share.
- **Route level** counts each seed copy of a route; **collapsed** counts each pair's seed copies once (D26's any-copy rule).
  **Rank-averaged** is the primary metric; **top-10** is secondary.

## Answer

**D60's interval for d overcovers in all 16 cells.** It holds the true d = 0 in 391 to 400 of 400 simulated pools (0.9775 to
1.0000), not about 380, and every CP lower end (0.9577 or more) is above 0.95.

- **H21b, m23 against B3-behaviour, route level, rank-averaged (headline; dev pool, not evidence):** 399 of 400, 0.9975
  [0.9862, 0.9999], *overcovers*. One left miss, no right miss. Mean width 0.1151 against D60's 0.1389 on the stored rows.
- **H27 two-seed, m23 against B3-behaviour, route level, rank-averaged (headline, the main H27 reading):** 398 of 400, 0.9950
  [0.9821, 0.9994], *overcovers*. One left miss, one right miss. Mean width 0.0759 against D60's 0.1152.

The protocol's reading rule allowed for about 0.4 cells per direction to read other than *not distinguishable from 0.95* by
chance if every cell covered exactly 0.95. All 16 read *overcovers*.

## What this means for D60's intervals

Wording corrected on 2026-12-28 after code audit r55 (`results/h21/code-audit-20261228-r55.md`, part 5). No number changed.

Under this null, D60's percentile interval for d covers too often in every cell. In 14 of 16 cells it is **wider than it needs to be**. In the
two H21b cells against B3-infraction, rank-averaged, its width fits, and it covers too often because it leans toward 0 (code audit r55). Over the outer draws, d's spread
averages 1.01 to 1.55 times d's real spread over the 400 masks (computed from `results.json`: `outer_sd_mean` over `point.sd`).
By the protocol's reading rule, **D60's words stand as they are**:

- Under this null, an interval wholly below 0 came up in 1 and 0 of 400 pools in the two cells where D60 reads *below 0* (m23 against
  B3-infraction, H27 two-seed, rank-averaged, route and collapsed). Those two cells cover 0.9925 and 1.0000 here.
- D60's *interval includes 0* words are, if anything, conservative under this null.
  D61 does not say whether any of them would then exclude 0, because it measures coverage at d = 0 on swapped rows, not the
  interval D60 needs on the stored rows.

So "the percentile interval's coverage for d is not tested" (D60's report and code audit r54) can now read: at a true d of 0, on
these 100 pairs, it covers more often than 95% in every cell. H27 stays `no_conclusion`, and nothing here changes a locked word.

## Every cell

Coverage is the count of 400 simulated pools whose interval holds 0, with its share and CP 95% interval. The word is the
protocol's. Width is the mean width over the 400 simulated pools, then D60's width of d on the stored rows in the same cell, then
their ratio. D60's d word is from D60's `results.json`, for context.

| Pool, rival, level, metric | Coverage | Word | Left | Right | Mean width (D60; ratio) | D60's d word |
|---|---|---|---:|---:|---|---|
| H21b, B3-behaviour, route, rank-averaged (headline) | 399, 0.9975 [0.9862, 0.9999] | *overcovers* | 1 | 0 | 0.1151 (0.1389; 0.828) | includes 0 |
| H21b, B3-behaviour, route, top-10 | 398, 0.9950 [0.9821, 0.9994] | *overcovers* | 1 | 1 | 0.1841 (0.1861; 0.989) | includes 0 |
| H21b, B3-behaviour, collapsed, rank-averaged | 397, 0.9925 [0.9782, 0.9985] | *overcovers* | 1 | 2 | 0.1355 (0.1846; 0.734) | includes 0 |
| H21b, B3-behaviour, collapsed, top-10 | 398, 0.9950 [0.9821, 0.9994] | *overcovers* | 0 | 2 | 0.2222 (0.2388; 0.930) | includes 0 |
| H21b, B3-infraction, route, rank-averaged | 392, 0.9800 [0.9610, 0.9913] | *overcovers* | 4 | 4 | 0.1327 (0.1538; 0.863) | includes 0 |
| H21b, B3-infraction, route, top-10 | 398, 0.9950 [0.9821, 0.9994] | *overcovers* | 0 | 2 | 0.2208 (0.2019; 1.093) | includes 0 |
| H21b, B3-infraction, collapsed, rank-averaged | 391, 0.9775 [0.9577, 0.9897] | *overcovers* | 3 | 6 | 0.1312 (0.1712; 0.766) | includes 0 |
| H21b, B3-infraction, collapsed, top-10 | 394, 0.9850 [0.9676, 0.9945] | *overcovers* | 0 | 6 | 0.2422 (0.2392; 1.012) | includes 0 |
| H27 two-seed, B3-behaviour, route, rank-averaged (headline) | 398, 0.9950 [0.9821, 0.9994] | *overcovers* | 1 | 1 | 0.0759 (0.1152; 0.659) | includes 0 |
| H27 two-seed, B3-behaviour, route, top-10 | 398, 0.9950 [0.9821, 0.9994] | *overcovers* | 0 | 2 | 0.1736 (0.1825; 0.951) | includes 0 |
| H27 two-seed, B3-behaviour, collapsed, rank-averaged | 399, 0.9975 [0.9862, 0.9999] | *overcovers* | 0 | 1 | 0.0726 (0.1104; 0.658) | includes 0 |
| H27 two-seed, B3-behaviour, collapsed, top-10 | 396, 0.9900 [0.9746, 0.9973] | *overcovers* | 2 | 2 | 0.1732 (0.1758; 0.986) | includes 0 |
| H27 two-seed, B3-infraction, route, rank-averaged | 397, 0.9925 [0.9782, 0.9985] | *overcovers* | 2 | 1 | 0.0981 (0.1018; 0.964) | below 0 |
| H27 two-seed, B3-infraction, route, top-10 | 399, 0.9975 [0.9862, 0.9999] | *overcovers* | 1 | 0 | 0.1866 (0.1884; 0.990) | includes 0 |
| H27 two-seed, B3-infraction, collapsed, rank-averaged | 400, 1.0000 [0.9908, 1.0000] | *overcovers* | 0 | 0 | 0.0953 (0.0980; 0.972) | below 0 |
| H27 two-seed, B3-infraction, collapsed, top-10 | 399, 0.9975 [0.9862, 0.9999] | *overcovers* | 1 | 0 | 0.1903 (0.1811; 1.051) | includes 0 |

**Miss rates.** Each miss count is of 400, against a nominal 10 (0.025). Its CP 95% interval, from `results.json`: 0 misses
[0, 0.0092]; 1 [0.0001, 0.0138]; 2 [0.0006, 0.0179]; 3 [0.0015, 0.0218]; 4 [0.0027, 0.0254]; 6 [0.0055, 0.0324]. Every upper end
is at or below 0.0324, and only the cells with 4 or 6 misses reach above 0.025. In all 16 cells there are 17 left and 30 right
misses of 6,400 (computed). The protocol gives the miss rates no word: by the swap's symmetry they have the same expected value,
so their difference is Monte Carlo noise. The largest difference is 0.015 (H21b, B3-infraction, collapsed, top-10).

**Context.** Over the 400 masks, d's point averages within 1.32 of its own standard errors of 0 in every cell (computed), as
the symmetry requires. d's spread over outer draws, averaged over pools, is larger than its spread over masks in every cell. The
two closest are H21b against B3-infraction, rank-averaged: 1.009 times at route level and 1.038 collapsed (computed). These are
the two cells with the lowest coverage (0.9800 and 0.9775). The simulated widths are 0.658 to 1.093 times D60's widths. They are
smallest in the rank-averaged B3-behaviour cells on H27 two-seed (0.659 and 0.658), so there the swapped rows' d moves less under
resampling than the stored rows' d does. Most of it is B3-behaviour's one-route group, which the swaps break up (code audit r55).

## Gate: passed (measured)

- **Gate 1, D60's fixed gates on the stored rows:** H21b 51 values and 13 committed lead intervals, largest difference 1.4e-16;
  H27 two-seed 27 values and 5 lead intervals, largest difference 0; tolerance 1e-9. Each mask order has 100 pairs.
- **Gate 2, the swap at the identity:** on both pools and both rivals, the all-zeros mask rebuilds the stored rows as sets at
  every place and gives their real scores in all 2,001 outer draws exactly; the all-ones mask gives them reversed.
- **Gate 3, exact antisymmetry at k = 0:** d of the complement mask plus d of the mask is 0 exactly in all 2,001 outer draws,
  both levels and metrics (largest absolute sum 0.0), with 53 and 58 swapped pairs on H21b and 53 and 57 on H27 two-seed.

## Monte Carlo error (measured)

The null medians use 500 inner draws per row, not D60's 10,000. In every cell, 100% of simulated pools pass D60's criterion (the
largest order-statistic standard error of either row's null median, over the 2,001 outer draws, is below a tenth of d's width).
The largest such error seen is 0.0054 (H21b, B3-infraction, collapsed, top-10), against the protocol's estimate of about 0.0042.
At the identity column, the two rows' errors combined as if independent average 0.0005 to 0.0015 per cell. The rows share their
relabellings, so the real error in d should be smaller than that; this is not measured.

## Smoke check of the code (this session)

The full run was not repeated. On this branch I ran gates 1 to 3 on both pools (pass, the same swapped-pair counts as above) and
reran the first 8 simulated pools of H27 two-seed against B3-behaviour (k = 0 to 7) with the protocol's seeds and 500 inner
draws. All 8 records are byte-identical to the lines in `records.jsonl` (67.8 s). D61's 14 tests pass. A file-open trace of one
simulated pool per pool opens no file whose path names H28, `sealed` or UniAD; the gate's inputs are the 31 files hashed in
`results.json`, none of them an H28 file. All 31 hashes match the files here.

## Predictions against what came out

The protocol's guesses were written before any number.

- Headline cells: guessed *not distinguishable* 60%, *undercovers* 32%, *overcovers* 8%. Both *overcover*, the outcome given 8%.
- Top-10 cells undercover at least as often as rank-averaged cells (65%): true, but trivially, since no cell undercovers.
- Cells that undercover, of 16 (none 35%): none.
- Left and right miss rates differ by at most 0.03 in every cell (75%): true (largest 0.015).
- Mean simulated width 0.8 to 1.25 times D60's width in every cell (70%): false. Four rank-averaged cells fall below 0.8 (0.658,
  0.659, 0.734, 0.766).
- The Monte Carlo check passes in at least 99% of simulated pools in every cell (85%): true (100%).
- The gate passes on the first run (85%): it passed in the reported run; whether there was an earlier attempt is not recorded.

## Deviation

None in method. The run took 4,876 seconds (81 minutes) against an estimate of 30 to 50 minutes (cap 4 hours). `run.log` does not
record the exact command, so whether it ran under `nice` and outside the sandbox is not recorded here.

## What this cannot show

- H21b chose m23; nothing on H21b bears on held-out pools.
- Coverage is measured at one true value, d = 0, made by swapping the two rows within pairs. Coverage when the rows truly differ is
  not measured, and that is the case D60's stored rows are in if their d is not 0.
- The swapped rows are mixtures of two stored groupings, not groupings any method produced. Their intervals are 0.66 to 1.09 times
  as wide as D60's, so they are not D60's intervals; what this says about D60's own intervals is an inference.
- A swap treats both rows alike, so an error that falls on one row only cannot show, and it breaks up B3-behaviour's one-route group on H27.
  The stored interval against B3-behaviour there (rank-averaged) is wider and further below its point than all 400 simulated ones; without that group it is inside their range
  (code audit r55). On H21b, collapsed and rank-averaged, the stored intervals against both rivals are wider than all 400 too.
- The 100 pairs are held fixed and only each pair's side varies. Drawing fresh pairs is not simulated, so coverage is conditional
  on these pairs.
- The null uses 500 inner draws per row, both rows share them, and the 2,000 outer draws are the same in every simulated pool.
- Why the bootstrap's spread of d exceeds its spread over masks is not tested.
- The three-seed H27 pool, and so D60's three-seed cells, were not run. SimLingo only.
- This is not a significance test, and no word here says either row is better.

## Proposed line for `research/findings.md` (not applied)

> - Coverage of d's interval (D61, post hoc, descriptive, protocol ad6b83a5, measured, `results/h21/d61-d-interval-coverage/report.md`;
>   H21b is dev data, not evidence; not a significance test): with the true d made 0 by swapping m23's and the rival's memberships
>   within random pairs (400 simulated pools per pool and rival, 500 inner draws), D60's percentile interval for d holds 0 in 0.9775
>   to 1.0000 of pools in all 16 cells, so it overcovers; H21b 0.9975 [0.986, 1.000] and H27 two-seed 0.9950 [0.982, 0.999], route
>   level, rank-averaged, against B3-behaviour. Under this null D60's intervals are, if anything, wider than needed, so its words
>   stand. Coverage at a true d other than 0 is not measured. H27's locked `no_conclusion` stands.

## Commands

The full run (not repeated in this session; from the protocol):

```bash
OMP_NUM_THREADS=1 PYTHONPATH=src nice -n 10 /opt/miniconda3/bin/python results/h21/d61-d-interval-coverage/run.py   # writes results.json and records.jsonl; stdout is run.log
```

This session:

```bash
git fetch ~/autoresearch-local/land lw/20261227-203605-6850 && git merge FETCH_HEAD
cp ~/autoresearch-local/data/results/h21/d61-d-interval-coverage/{results.json,records.jsonl,run.log} results/h21/d61-d-interval-coverage/
OMP_NUM_THREADS=1 PYTHONPATH=src /opt/miniconda3/bin/python $TMPDIR/d61smoke/smoke.py   # gates 1-3 on both pools; k = 0-7 on two-seed B3-behaviour against records.jsonl
OMP_NUM_THREADS=1 PYTHONPATH=src PYTHONDONTWRITEBYTECODE=1 /opt/miniconda3/bin/python $TMPDIR/d61smoke/trace.py   # files opened by one simulated pool per pool
OMP_NUM_THREADS=2 PYTHONPATH=src /opt/miniconda3/bin/python -m pytest -q tests/test_d61_*.py
python scripts/check_sealed_imports.py
```

The two smoke scripts were scratch files outside the repo. Each imports `run.py` and calls `gate`, `simulate` and, for the trace,
an audit hook on file opens.
