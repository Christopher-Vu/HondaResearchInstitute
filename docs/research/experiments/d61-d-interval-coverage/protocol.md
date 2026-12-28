# D61: does D60's interval for d cover a known true d? (protocol)

**Post hoc, descriptive.** Drafted 2026-12-27 PT by laptop worker 20261227-155746-29683 and finished by laptop worker
20261227-203605-6850, before any D61 code or number exists. The only runs so far were two timing runs of D60's own
`null_summaries` (seconds printed, no score), described under Cost.

D60's report lists "The percentile interval's coverage for d is not tested" as an open limit
(`results/h21/d60-margin-d-interval/report.md`, section "What this cannot show"; code audit r54 repeats it). D61 measures that
coverage by simulation. It is a test of an interval procedure, not a try: no method is chosen, tuned or ranked, nothing is refit,
m23 stays frozen, and the method count (325) and `VARIANTS.md` do not change. **It cannot change any locked word** (H27's
`no_conclusion` and H28's `not_shown` stay), any tagged row, any stored group or any bar. **H21b is the dev pool that chose m23**,
so nothing on H21b is evidence. **No H28 data file is read** (D60's import chain loads H28's `read.py` as code, code audit r54),
and the three-seed H27 pool (whose routes are H28's seeds 27 to 29, review r65 concern 445) is not run. Nothing reads
`gaps/sealed/` or any UniAD file. No file of D26 or D54 to D60 is edited. Every D60 number, and code audit r54, had been read
before this was written.

## Question

D60 gives d an interval: the 2.5th and 97.5th percentiles of d over the locked pair bootstrap's 2,000 outer draws, with each row's
real score and own-shape null median recomputed in every draw. **When the true d is 0, how often does that interval hold 0?** A
calibrated 95% interval holds the truth in about 95% of pools and misses on each side in about 2.5%.

## Terms

- A **row** is one stored grouping of a pool's failing routes (m23, B3-behaviour, B3-infraction), one run each, as D60 loads them.
- A row's **margin** is its real score minus the median of its own-shape null (D55's class `relabel`: within each seed the failing
  routes swap group memberships at random, so each group keeps its place, its route count per seed and every overlap). **d** is the
  first row's margin minus the second row's margin.
- A **pair** is one Fail2Drive pair: `score_views.pair_key`, the manifest pair with the `-sNN` suffix stripped (prereg A1). Each
  pool has 100. The pair bootstrap resamples pairs.
- A **simulated pool** is the real pool with the two rows replaced by the swapped rows A(s) and B(s) defined below.
- **Coverage** is the share of simulated pools whose interval holds the true d. A **left miss** is a pool whose interval lies wholly
  above the truth (lower end > 0); a **right miss** is one whose interval lies wholly below it (upper end < 0).
- **Clopper-Pearson** is the exact binomial interval for a share (`scipy.stats.binomtest(hits, n).proportion_ci(0.95, "exact")`).

## The swap null (how the true d is made 0)

A row's unit score is a weighted Jaccard between whole sets of routes, maximised over groups, so no single pair has its own unit
score or margin. The per-pair exchange that does exist is this: **each pair's routes trade their group memberships between the two
rows.** Everything a pair's routes contribute to either row's real score, null and margin then moves with them.

For a mask s that marks each of the 100 pairs kept (0) or swapped (1), build two rows place by place, at each group place k from 0
to the longer row's last place (a place missing from one row counts as an empty group; m23 and B3-behaviour have 10 groups,
B3-infraction has 8):

    A_k(s) = (m23_k restricted to routes of kept pairs) together with (rival_k restricted to routes of swapped pairs)
    B_k(s) = (rival_k restricted to routes of kept pairs) together with (m23_k restricted to routes of swapped pairs)

Each group's routes are listed in the pool's route order, each once. Each mask bit is 0 or 1 with probability one half,
independently. A pair's routes are all its seeds and both its roles, so the swap unit is the bootstrap's unit, and at the collapsed
level (D26's any-copy rule, items = (pair, role)) the swap acts on whole items. The scorer, the units, the outer draws and the
relabelling are D60's, imported; only the two stored runs are replaced by A(s) and B(s). As for any row, the scorer drops a group
that is empty and a group equal to an earlier one (D26's `collapsed_axes`, the locked `first_distinct`), so a later group moves up.

**Why the true d is 0.** For every mask, A(1 - s) = B(s) and B(1 - s) = A(s), place by place. Both rows of a simulated pool use the
same relabellings (below), and D54's relabel draws one `Generator.permutation` per seed whose length is that seed's failing count,
whatever the groups are. So d(1 - s) = -d(s) exactly, in every outer draw, at both levels and both metrics. A mask and its
complement are equally likely, so d's distribution over masks is symmetric about 0 and its mean is exactly 0. With the pairs
fixed, the mean of d over masks is 0 for any set of pairs, so the spread of d over masks is the whole sampling spread of d in a
population of pairs whose orientation is random; coverage over masks is therefore a fair test of an interval that resamples pairs.
The all-zeros mask gives back the stored rows (A = m23, B = rival).

## Families and cells

| Family | First row | Second row | Role |
|---|---|---|---|
| 1 | m23 | B3-behaviour | the question |
| 2 | m23 | B3-infraction | second family |

| Pool | Role | Loaded by | Units |
|---|---|---|---|
| H21b (`results/h21/h21b/`) | dev pool that chose m23, not evidence | D60's `load("h21b")` | the six primary units |
| H27 two-seed (`results/h27/`, routes from `results/savio/f2d-h27/pooled`) | the main H27 reading | D60's `load("two_seed")` | the seven primary units |

Each family is scored on both pools, both metrics (rank-averaged, primary; top-10, secondary) and both levels (route; collapsed,
each pair's seed copies counted once): **16 cells**, the same pools, levels and metrics as D60's tables. **Headline cells:** family
1, route level, rank-averaged, on H21b (dev, not evidence) and on H27 two-seed. Every other cell is secondary.

## One simulated pool, step by step

Pools are numbered P = 0 (H21b) and 1 (H27 two-seed); families F = 0 (B3-behaviour) and 1 (B3-infraction); simulated pools
k = 0 to 399.

1. **Mask:** `numpy.random.default_rng((61, P, F, k, 0)).integers(0, 2, size=100)`, one bit per pair in `build_pool`'s sorted pair
   order.
2. **Rows:** A(s) and B(s) as above.
3. **Outer draws, reused from D60:** `score_views.build_pool({pool: model}, 2000, 0)`, column 0 the identity (D60 `run.py:58`,
   `OUTER_DRAWS, OUTER_SEED, PAIRS = 2000, 0, 100`; D60 protocol, "The resampling"). The same 2,000 draws for every simulated pool:
   that is D60's procedure as it stands. Both levels through D60's `Level` (`run.py:65`).
4. **Real scores:** D60's `Level.scores` of A(s) and of B(s) in every outer draw.
5. **Nulls, reused from D60 with one count changed:** D60's `null_summaries` (`run.py:169`), D55's class relabel, the same
   relabellings under every outer draw. **N = 500** inner draws per row, not D60's 10,000 (`run.py:59`): see Cost. The relabellings
   come from `numpy.random.default_rng((61, P, F, k, 1))`, a fresh generator of that seed for each of the two rows, so A and B get
   the same permutations. D60 drew all rows from one `default_rng(60)` in sequence; the shared stream is what makes
   d(1 - s) = -d(s) exact, and a fresh stream per simulated pool keeps the pools independent.
6. **d and its interval:** in every outer draw, margin = real minus null median and d = margin(A) - margin(B) (D60 protocol,
   "Inside outer draw b"). D60's `described` (`run.py:221`): the point at b = 0 and the 2.5th and 97.5th percentiles of b = 1 to
   2,000, numpy's linear interpolation (D60's `interval_of`, the locked rule of `score_views.contrast`). The interval **covers** if
   lower end <= 0 <= upper end, which is D60's word *interval includes 0* (`zero_word`).

Each simulated pool gives all four level-metric cells of its pool and family at once. The 400 simulated pools of one pool and
family share the 100 pairs and differ only in the mask and the relabellings. **K = 400 per pool and family, 1,600 simulated
pools in all.**

## Outputs

Per cell (n = 400 simulated pools):

- **coverage of 0**, with its Clopper-Pearson 95% interval;
- **left miss rate** and **right miss rate**, each with its Clopper-Pearson 95% interval (nominal 0.025 each);
- **mean interval width** (and the median);
- descriptive context: the mean and SD of d's point over the simulated pools, the mean over pools of d's SD over the outer draws
  (numpy `std` of b = 1 to 2,000), and D60's measured width of d in the same cell on the stored rows;
- **Monte Carlo check** (D60's criterion, `run.py:240`): in each simulated pool, whether the largest order-statistic standard error
  of A's and B's null medians over the 2,001 outer draws is smaller than a tenth of d's interval width. Reported as the share of
  pools that pass and the largest error seen. No simulated pool is dropped for failing it.

Per simulated pool, one line in `records.jsonl`: pool, family, k, the number of swapped pairs, and per cell d's point, interval,
SD over outer draws, the largest null-median standard error and the two rows' null-median standard errors at the identity column.
`results.json` holds the settings, the gates, the 16 cell summaries, the words, the protocol's sha256 and the seconds.

## Reading rule (fixed now)

Nominal coverage is 0.95. In each cell, from the Clopper-Pearson 95% interval of coverage:

- upper end below 0.95: *undercovers*;
- lower end above 0.95: *overcovers*;
- otherwise: *not distinguishable from 0.95*.

The headline answer is the word in the two headline cells; the other 14 are secondary. No correction is made for 16 cells: if every
cell covered exactly 0.95, each word other than *not distinguishable* would appear in a given cell with probability at most 0.025,
about 0.4 cells per direction in all. The miss rates get no word; by the symmetry above they have the same expected value in every
cell, so their difference measures Monte Carlo noise only.

**What a word means for D60.** An interval that undercovers is too narrow, so a calibrated one would be wider. D60's *interval
includes 0* words would then still stand. D60's two *below 0* words (family 2, H27 two-seed, rank-averaged, route and collapsed)
rest on the upper end; if either of those cells *undercovers*, the report says that word is not supported by a calibrated interval.
If the cells are *not distinguishable from 0.95* or *overcover*, D60's words stand as they are. No word here changes any locked
reading.

## Gate (before anything is reported)

If any gate fails, the run stops and nothing is reported but the failure. Nothing is repaired after a failure.

1. **D60's fixed gates on the stored rows, imported:** D60's `load` (D59's layout check, 100 pairs, all-ones identity column) and
   `gate_fixed` (real points and committed lead intervals within 1e-9) on both pools. The mask's pair order has 100 pairs.
2. **The swap at the identity:** the all-zeros mask rebuilds the stored rows (A = m23, B = rival, as sets at every place), and their
   real scores in all 2,001 outer draws, both levels and metrics, equal D60's `Level.scores` of the stored rows exactly. The all-ones
   mask gives them reversed.
3. **Exact antisymmetry:** for simulated pool k = 0 of each pool and family, the complement mask with the same relabelling seed gives
   d(1 - s) = -d(s) exactly in all 2,001 outer draws, both levels and metrics.

## Cost

Timing first (cost only, no score printed). The earlier draft measured D60's `null_summaries` on one row with 1,000 inner draws and
all 2,001 outer draws at 3.4 s (H21b) and 3.2 s (H27 two-seed). Rerun 2026-12-27 at 20:40 PT (`OMP_NUM_THREADS=1`, 200 inner
draws scaled to 1,000, laptop load average 9 to 20): 5.2 and 5.9 s per 1,000 on H21b (m23, B3-infraction), 4.0 and 2.8 s on
H27 two-seed. At N = 500 one simulated pool (two rows) is then about 5.6 s on H21b and 3.4 s on H27 two-seed, so 1,600 simulated
pools are about 800 x 5.6 + 800 x 3.4 = 7,200 CPU-seconds, **about 2.0 CPU-hours**, the budget set for D61. The gates add 8
simulated pools. Run as 4 worker processes (`concurrent.futures.ProcessPoolExecutor`), `nice -n 10`, `OMP_NUM_THREADS=1`:
**estimated 30 to 50 minutes**; cap 4 hours. It runs outside the sandbox if the sandbox refuses `nice` (as D59 and D60 found).

**Why N = 500 and K = 400.** D60's 10,000 inner draws would make 1,600 pools about 40 CPU-hours. With the CPU fixed, K sets the
precision of coverage: at K = 400, 380 covering pools (0.95) give a Clopper-Pearson interval of [0.924, 0.969], and a cell reads
*undercovers* when 370 or fewer of its 400 pools cover (0.925 or lower). N enters only as Monte Carlo error in the null medians. D60's largest
null-median standard error at N = 10,000 was 0.00093, so about 0.0042 at N = 500. Because the same relabellings serve every outer
draw, that error moves a pool's whole interval rather than widening it, so it adds spread to d's point that the interval does not
hold. Taking the worst case (two independent errors of 0.0042, about 0.006 in all) against the smallest spread of d in D60 (width
0.098 / 3.92, about 0.025), a 0.95 coverage would read about 0.943. The two rows share their relabellings, which should make the
real error smaller; the Monte Carlo check and the identity-column errors in `records.jsonl` measure it. The outer draws stay
exactly D60's, since the percentile over them is the procedure under test. Neither N nor K is changed after any coverage number is
seen; progress lines print counts and elapsed time only.

## Predictions (guesses, written before any number)

D60 found the null medians rise under pair resampling (a resampled pool holds about 63% of the pairs). Here both rows are mixtures
of the same two groupings, so that rise should be similar for A and B, but the score is a maximum of Jaccards, which a percentile
bootstrap can handle badly. The draft's guesses were made for K = 1,000; these are revised for K = 400.

- Headline, H21b route rank-averaged, family 1: *not distinguishable from 0.95* 60%, *undercovers* 32%, *overcovers* 8%. The same
  guesses for H27 two-seed route rank-averaged.
- Top-10 cells undercover at least as often as rank-averaged cells (summed over pools, families and levels): 65%.
- Cells that *undercover*, of 16: none 35%, one to four 40%, five or more 25%.
- In every cell, the left and right miss rates differ by at most 0.03: 75%.
- In every cell, the mean simulated width is 0.8 to 1.25 times D60's width of d in the same cell: 70%.
- The Monte Carlo check passes in at least 99% of simulated pools in every cell: 85%. The gate passes on the first run: 85%.

## What this cannot show

- H21b chose m23; nothing on H21b bears on held-out pools.
- Coverage is measured at one true value, d = 0, made by exchanging the two rows within pairs. Coverage when the rows differ (d not
  0) is not measured.
- The simulated pools keep the observed 100 pairs and vary only which row each pair's memberships go to. Variation from drawing
  fresh pairs is not simulated; coverage is conditional on these pairs.
- The swapped rows A and B are mixtures of two stored groupings, not groupings any method produced.
- The null uses 500 inner draws per row, not D60's 10,000, and both rows share them; this adds a small Monte Carlo error, which the
  check above measures.
- The outer draws are D60's fixed 2,000 in every simulated pool, so their own Monte Carlo error is common to all pools.
- SimLingo only. The three-seed H27 pool is not run.

## Files

`results/h21/d61-d-interval-coverage/`: `run.py` (imports D60's `run.py`, and through it D59's to D54's, D26's and the locked
scorer; no scorer is copied); `results.json`, `records.jsonl`, `run.log`; `report.md` (what was measured, numbers tagged measured,
"What this cannot show", the exact commands, and a proposed `research/findings.md` line, not applied). Test
`tests/test_d61_d_interval_coverage.py`: the swap's d is exactly 0 on the mean of a mask and its complement; the all-zeros mask
rebuilds the stored rows and, on the same relabellings, reproduces D60's d computation and D60's committed lead; a simulated pool
rerun with the same seed is byte-identical.

    OMP_NUM_THREADS=1 PYTHONPATH=src nice -n 10 /opt/miniconda3/bin/python results/h21/d61-d-interval-coverage/run.py
