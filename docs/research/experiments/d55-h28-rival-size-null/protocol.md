# D55: do H28's rival rows score above their own group sizes? (protocol)

**Post hoc, descriptive.** Written 2026-12-26 PT by laptop worker 20261226-125342-11913, after H28's locked read and D46 to D54
were known, and before any D55 code or number exists. Standing backlog item 4. It is a null for stored groups, not a try: no
method is chosen, tuned or ranked, and the `VARIANTS.md` count does not change. **It cannot change H28's locked `not_shown`**
(protocol 7c8b2b77, result 6bbb8252), any locked secondary reading, any stored group or any bar. Dev data only; nothing reads
`gaps/sealed/` or any UniAD file. H28's and D46 to D54's files are not edited.

**It is not a significance test.** It was designed after both rival rows' scores on P5, the caption row's scores and nine post hoc
checks on them had been read, and it holds the 963 routes fixed instead of resampling pairs, so a tail share below describes this
one pool and is not an error rate for any claim.

**It is a look at H28's pool:** look 20 under code audit r47's count (`results/h21/code-audit-20261226-r47/ledger.tsv`, 19 looks).
r47's ledger does not list D54, which it was committed after (D54 results da0e3923, r47 7ab86837); if D54 is entered too, as
M1's rule would have it once D54 is printed, D55 is the 21st.

## Why

D54 found that the caption row (0.1675) sits far above a null that keeps its groups' sizes on every seed and gives them random
members (median 0.0727 over 10,000 draws; `results/h21/d54-h28-size-null/report.md`). D54 placed B3-behaviour against the
caption row's null, not against a null of B3-behaviour's own sizes, and said so ("What this cannot show"). The rival rows' groups
have other shapes: B3-behaviour holds two groups of 288 and 240 of the 315 failing routes and four of one or two. A rival's own
null may sit at another level, and then the rows' leads over their nulls differ even where their scores are close. D55 asks, for
B3-behaviour and B3-infraction: how far does each real row sit above a null of its own group sizes, and how does the caption
row's margin over its null compare with the rival's margin over its own?

## Already known (read before this was written)

- `results/h28/read-s27-31.json`, `rows`: B3-behaviour 0.14670 rank-averaged and 0.19064 top-10; B3-infraction 0.16767 and
  0.20458; caption 0.16750 and 0.29670; `floor` 0.06873. `caption_minus`: B3-behaviour +0.0208 [-0.0270, 0.0618], B3-infraction
  -0.0002 [-0.0384, 0.0361]. `order-free-s27-31.json`: top-10 floor 0.08475.
- D49 (`results/h21/d49-h28-other-rivals/results.json`, `q1_shares.P5.B3_infraction`): B3-infraction's seven per-unit
  rank-averaged points on P5 (`rival_on_unit`), CustomObstacles 0.3464, PedestriansOnRoad 0.2382, Animals 0.2412 among them;
  their mean is the row's 0.16767.
- D54 (`results/h21/d54-h28-size-null/results.json`): the caption null's median is 0.07269 rank-averaged and 0.08522 top-10, so
  the caption row's margin over its null (`readings.<metric>.members_part`, real minus null median) is +0.09481 and +0.21148.
  B3-behaviour is above every draw of the caption row's null on both metrics.
- No analysis under `results/h21/` scores size-matched random groupings against B3-behaviour or B3-infraction on P5 (searched
  2026-12-26: D54 places behaviour in the caption's null only; `h27b-check-20261224/check.py` shuffles m23's routes on seeds
  30 + 31; the chance-floor, failure-type and best-of-N nulls are on H21b).
- **Structure, read from the files with no score computed.** Both rows have one run, hold only failing routes of P5, no id
  outside it, and cover all 315 failing routes; all their groups are distinct. **Their groups overlap**, which D54's caption
  groups do not:
  - B3-behaviour, 10 groups, sizes 288, 27, 26, 1, 240, 46, 2, 1, 1, 137 in stored order (769 memberships); every failing route
    is in at least two groups.
  - B3-infraction, 9 groups, sizes 163, 101, 53, 45, 32, 6, 1, 1, 1 (403 memberships); 63 routes are in more than one group.
  D54's `relabel` stops on a route in two groups, so the rule below applies it to membership classes instead (next section).
- **Not known:** any score of a relabelled rival row.

## Pool, rows, relabelling rule

**Pool.** P5 exactly as D54 loads it: D52's `load_pool` (`results/h21/d52-h28-seed-count/run.py`), through D46's `load`;
`results/savio/f2d-h27/res-s27-31all`, failing routes without frames dropped (none are). **Units:** the seven `primary_units` of
`read-s27-31.json`.

**Rows.** B3-behaviour, `results/savio/f2d-h27/axes-s27-31all/b3_behaviour.json`, and B3-infraction,
`results/savio/f2d-h27/axes-s27-31all/b3_infraction.json`, each one stored run, as `load_pool` reads them. The caption row's null
is **not** drawn again: its margin is read from D54's committed `results.json`.

**Relabelling rule: D54's, applied to membership classes.** In a row's run, every failing route of P5 has a *pattern*: the set of
group places that hold it (empty if none). Routes with the same pattern form a *class*. Classes are disjoint, and each group is the
union of the classes whose pattern contains its place. For one null draw, the run of classes (in ascending order of pattern, as a
sorted tuple of places) is passed to D54's `relabel`, imported from `results/h21/d54-h28-size-null/run.py` and not copied: for
each seed 27 to 31 in turn, the class labels of that seed's failing routes, in P5's route order, are put in a uniformly random
order and handed back to the same routes. Each group is then rebuilt as the union of its classes. So:

- every group keeps its place and, on every seed, its number of routes, as in D54;
- every overlap is kept too: on every seed, the number of routes held by any given set of groups, and the number held by none,
  is unchanged; distinct groups stay distinct, so the scorer's first 10 distinct groups are the same places in every draw;
- every route keeps its own seed, pair and outcome; only which routes of a seed carry which pattern changes.

For disjoint groups the classes are the groups, and the rule is D54's exactly, random stream included (the test checks this on
the caption runs). Keeping the overlaps follows D54's rule, which keeps every shape of the row but its members;
`h27b-check-20261224/check.py` kept m23's overlaps the same way. A null that draws each group on its own, with random overlaps, is
not run.

**Random generator.** One `numpy.random.default_rng(55)` (PCG64) for the whole run, not D54's 54. Order of use: draw 0 to N-1;
inside a draw, B3-behaviour, then B3-infraction; inside a row, its one run; inside the run, seed 27 to 31, one
`Generator.permutation` call per seed (inside D54's `relabel`).

**Null draws.** N = 10,000 per row. This suffices because everything reported is a share, a quantile or the median of the null:
the Monte Carlo standard error of a share p is sqrt(p(1-p)/N), at most 0.005 and 0.0016 at p = 0.025, small next to the bands
below; a central 95% quantile range has about 250 draws in each tail; and for a null as tight as D54's (SD 0.0023) the median's
Monte Carlo error is about 0.00003, far inside the 0.01 band that describes the margins. If no draw reaches a value, the report
says "0 of 10,000" and does not turn it into a p-value.

**B1 random** (context only). H28's best-size floor, recomputed with D54's `b1_random` and placed in each null.

**Metric.** The locked scorer, `score_views.model_row_scores`, at the point (every route weight 1, D54's `point`): rank-averaged
best match over k = 1..10, the row's score the median over runs (one run here) of the mean over the seven units (**primary**);
top-10, the best match among the first 10 distinct groups (**secondary**, no bearing on the answer).

## Outputs

1. **Each rival's null,** per metric: mean, SD, minimum, maximum and the 0.5, 2.5, 5, 25, 50, 75, 95, 97.5 and 99.5% quantiles of
   its 10,000 null rows.
2. **Where each real row sits in its own null,** per metric: the share of draws at or above it, the share strictly above it, and
   its word (scale below). B1 random's place in each null, for context.
3. **Each rival's margin over its null:** real row minus its null's median, per metric, and the ratio real row over null median.
4. **The margins compared:** for each rival and metric, d = (caption margin, from D54) minus (rival margin). **Point only, no
   interval.** Beside it, the identity caption minus rival = d + (caption null median minus rival null median), with both parts
   as points.
5. **Per unit (secondary, rank-averaged):** each rival's real score on each unit and its null's mean there.
6. **Plain reading against D54.**

## Gate (before anything is reported)

The run stops, and nothing is reported but the failure, unless, with both rows passed through the relabelling code with **no
shuffle** (D54's `relabel` with no generator):

- every rebuilt group equals its stored group as a set, in stored order, for both rows;
- B3-behaviour's rank-averaged and top-10 points equal H28's committed `read-s27-31.json` (`rows.B3_behaviour`), and its seven
  per-unit rank-averaged points equal `rows.B3_behaviour.per_unit`, each within 0.0001;
- B3-infraction's seven per-unit rank-averaged points equal D49's committed `results.json`
  (`q1_shares.P5.B3_infraction.<unit>.rival_on_unit`), and its rank-averaged row point equals their mean, each within 0.0001.
  D49 stores no top-10, so B3-infraction's top-10 point is checked against H28's `rows.B3_infraction.top10`, within 0.0001;
- D54's `results.json`, whose caption margins D55 reads, names protocol commit 2e25a8c4 and its caption points equal H28's
  `rows.caption` within 0.0001;
- B1 random equals `read-s27-31.json`'s `floor` and `order-free-s27-31.json`'s `top10.floor` within 0.0001.

## How each outcome is described (fixed now)

- **Place of a real row in its own null,** from p, the share of null draws at or above it (D54's words): p = 0, *above every null
  draw*; 0 < p < 0.025, *in the null's top tail*; 0.025 <= p <= 0.975, *inside the null*; p > 0.975, *below the null*.
- **The answer for each rival** (rank-averaged only): p < 0.025, *the row scores above its own group sizes*; p >= 0.025, *the row
  is not told apart from its own group sizes*.
- **The margins compared,** from d (rank-averaged; top-10 gets the same words, secondary): |d| < 0.01, *about the same margin*;
  d >= 0.01, *the caption row's margin is the larger*; d <= -0.01, *the rival's margin is the larger*. The band 0.01 is about half
  of H28's locked lead (0.0208) and over four times the SD of D54's null (0.0023). It is a ruler for a point, not a test: no
  interval is formed for d, so no word on d says it would survive route sampling.

All metrics, rows and units are reported whatever they show.

## Predictions (guesses, written before any number)

B3-behaviour's 288- and 240-route groups match any unit poorly, so its null's best matches come from the 26- to 137-route groups:
its null median is expected between 0.06 and 0.10 (70%), and the real row above every draw of its own null (80%). B3-infraction's
null median is expected between 0.06 and 0.10 (70%), and the real row above every draw (85%). d is expected to be *the caption
row's margin is the larger* against B3-behaviour (65%) and *about the same margin* against B3-infraction (50%).

## What this cannot show

- The null holds the 963 routes fixed, so it does not cover route sampling, which the locked interval does (0.0888 wide for
  caption minus B3-behaviour). d has no interval, and a d past the band is not shown to exceed that noise.
- The caption null (D54: six disjoint runs, median over runs) and the rival nulls (one overlapping run each) keep different
  shapes and use different random streams. Each margin is a row against its own shape, not against a common yardstick.
- Keeping the overlaps is a choice; a null with each group drawn on its own is not run.
- Relabelling within seed breaks any link between a pair's copies on different seeds that the real groups keep, so these nulls,
  like D54's, may be narrower than one that kept it.
- One pool of one model (SimLingo, P5); the test pools, the secondary pools and m23 are not covered.

## Cost and files

Laptop CPU only, estimated under 1 minute (cap 15), run with `nice -n 10` and `OMP_NUM_THREADS=2`. Code
`results/h21/d55-h28-rival-size-null/run.py`, output `results.json` and `run.log`, report `report.md`, test
`tests/test_d55_h28_rival_size_null.py` (the gate; that one relabelling keeps every group's size and every overlap on every seed;
and that on the caption runs the class rule gives D54's own relabelling).
