# D60: how wide is d's pair-bootstrap interval? (report)

**Post hoc, descriptive. Not a significance test.** D60 gives an interval to d, the number that D56 (H21b), D57 (H27) and D59 (seed
copies counted once) reported as a point. **H21b is the dev pool that chose m23**, so nothing on H21b is evidence. H27's locked word
stays `no_conclusion`. Every row's scores, its own-shape null and d had been read before this was designed. Nothing was refit,
chosen or added. No locked word, tagged row, `VARIANTS.md` or the method count (325) changes. **No H28 file was read.** The
three-seed H27 pool holds the same routes as H28's seeds 27 to 29 (review r65, concern 445); whether scoring it again counts as a
look at H28 is still that concern's open question. Nothing read `gaps/sealed/` or any UniAD file.

Protocol `docs/research/experiments/d60-margin-d-interval/protocol.md` (88d22a58) was committed alone, before `run.py` (6a6749b0),
its test (609b62c1) and any D60 number. Run 2026-12-27 PT, 1,331.4 seconds. Every number below is **measured** and stored in
`results.json` (protocol sha256 `0a09405d...`, which matches the committed protocol).

## Terms

- A **row** is one stored grouping of a pool's failing routes: m23, B3-behaviour (speed and stop behaviour) or B3-infraction (the
  infraction log), one run each.
- A row's **own-shape null** (D56's and D57's) shuffles group memberships among each seed's failing routes, so every group keeps its
  place, its route count on every seed and every overlap. Its **margin** is its real score minus the median of that null.
- **d** is m23's margin minus the rival's margin. The **lead** is m23's real score minus the rival's. The **gap** is m23's null
  median minus the rival's. In every draw, d = lead - gap.
- An **outer draw** resamples the pool's 100 Fail2Drive pairs with replacement. D60 uses the locked pair bootstrap's own 2,000 draws
  (`build_pool`, seed 0). Inside each outer draw, each row's real score and its null median (10,000 relabellings from
  `default_rng(60)`, the same relabellings in every outer draw) are recomputed.
- **Collapsed** means each pair's seed copies count once (D26's any-copy rule). **Route level** means they do not.
- **Rank-averaged** is the primary metric (the best match averaged over the first 1 to 10 groups). **Top-10** is secondary.

## Answer

**d's interval includes 0 in both headline cells, and it is about as wide as the lead's interval.**

- **H21b, primary units, route level, rank-averaged (dev pool, not evidence):** d = +0.0531 [-0.0115, +0.1274], *interval includes
  0*. It is *about as wide as the lead's interval* (width 0.139 against the locked lead's [-0.0043, +0.1349], 0.139; ratio 0.998).
- **H27 two-seed, route level, rank-averaged (the main H27 reading):** d = +0.0061 [-0.0805, +0.0347], *interval includes 0*. It is
  *about as wide as the lead's interval* (width 0.115 against the locked lead's [-0.0748, +0.0385], 0.113; ratio 1.016).

**Secondary cells.** d's interval for m23 against B3-behaviour *includes 0* in all 12 cells (3 pools, 2 metrics, 2 levels). Against
B3-infraction it *includes 0* in 10 of 12 cells and is *below 0* in two: H27 two-seed at route level (-0.0570 [-0.1138, -0.0120]) and
collapsed (-0.0542 [-0.1052, -0.0072]), both rank-averaged. In all 24 cells d's word is the same as the lead's word, d's width is
0.981 to 1.016 times the lead's (*about as wide* every time), and no word sits on the edge (the end nearer 0 is at least 4.8 of its
own standard errors away from 0).

So "d is a point with no interval" can now be read as: d's interval is about as wide as the lead's interval in every cell, and it
includes 0 wherever the lead's does. Splitting the lead into d and the gap does not narrow it.

## Why d's interval matches the lead's

The gap moves little under resampling. Its 95% range is 0.003 to 0.020 wide across cells, against 0.10 to 0.32 for d. So d's
interval is the lead's interval moved by roughly the gap.

But the gap does not stay at its point. In 14 of 24 cells its interval does not hold its own point, and in 13 of those it lies above it:
for m23 against B3-behaviour on H21b at route level, rank-averaged, the gap is +0.0039 at the point and [+0.0044, +0.0094] across
outer draws. A resampled pool holds on average about 63% of the pairs, so each unit has fewer distinct failing routes. Random groups then
match units better, and every null median's 95% range is centred above its point (m23's on H21b: 0.0941 at the point,
[0.0869, 0.1257] across draws). Judged by those centres, m23's null median rises more than B3-behaviour's in all 12 cells and more
than B3-infraction's in 8 of 12. So against B3-behaviour, d's ends sit 0.001 to 0.027 below the lead's ends.
This is a measured feature of these nulls under pair resampling; it moves no word.

Each row's margin taken alone has a wide interval too. In the two headline cells: H21b m23 +0.0959 [+0.0085, +0.1744], B3-behaviour
+0.0427 [-0.0092, +0.0799]; H27 two-seed m23 +0.0317 [-0.0066, +0.0672], B3-behaviour +0.0256 [-0.0017, +0.1078]. These say how far a
margin moves when the pairs are resampled. They are not D56's or D57's answers on whether a row scores above its own group sizes,
which hold the routes fixed.

## Gate: passed (measured)

- **Layout:** routes, failing routes per seed and units equal D59's committed values on all three pools: H21b 593 routes, 174
  failing (52, 56, 66), six units; H27 two-seed 393, 126 (61, 65), seven units; three-seed 589, 188 (61, 65, 62), five units. Each
  pool's outer draws have 100 pairs and an all-ones column 0.
- **Real scores at the identity, and the committed lead intervals:** H21b 51 values (13 committed lead intervals), largest
  difference 1.4e-16; H27 two-seed 27 values (5), 0; three-seed 39 values (9), 1.5e-16; tolerance 1e-9. The lead intervals come
  from `score-seed0.json`, `read.json`, `read3.json`, `top10.json` and D26. So the route-level rank-averaged lead intervals in the
  headline cells are the locked ones, on the same draws as d.
- **Null medians, so d, at the identity:** all 36 committed null medians (D56 and D57 at route level, D59 collapsed) sit at a
  mid-rank share of this run's identity null within 0.0163 of 0.5 (band 0.4717 to 0.5283). Each identity d differs from the
  committed d by at most 1.39 of its standard errors (largest: three-seed, route, top-10, m23 against B3-behaviour, -0.0004).

`tests/test_d60_margin_d_interval.py` reruns the fixed gates on every pool, runs gate 4 and the identity-d check with 400 inner draws,
recounts one outer draw of every row (stored and relabelled groups, both levels) by hand from plain sets and pair counts to 1e-12,
and checks the fixed words. All 10 tests pass.

## Monte Carlo error

- **Null medians (the protocol's criterion):** the largest order-statistic standard error of any null median over the 2,001 outer
  draws is 0.00093 (H21b, collapsed, top-10, B3-infraction). In every cell the largest error is at most 0.039 of the limit (a tenth
  of d's width), so every cell passes, with the limit at least 25 times the error.
- **Split-half check:** d's interval from inner draws 0 to 4,999 and from 5,000 to 9,999 differs by at most 0.0016 at any end (half
  the difference 0.0008, three-seed, collapsed, top-10).
- **Interval ends from the 2,000 outer draws** (the locked read's own error, not controlled here): 0.0016 to 0.0126 per end. The
  largest is three-seed, route level, top-10, lower end.

## H21b (dev pool, not evidence), primary units

Each cell: point [2.5%, 97.5%] over the 2,000 outer draws. Ratio is d's width over the lead's. Every d word is *interval includes 0*,
every width word is *about as wide as the lead's interval*, and every d word equals the lead's.

| Level, metric, rival | d | Lead | Gap | Ratio |
|---|---|---|---|---:|
| route, rank-averaged, B3-behaviour (headline) | +0.0531 [-0.0115, +0.1274] | +0.0570 [-0.0043, +0.1349] (locked) | +0.0039 [+0.0044, +0.0094] | 0.998 |
| route, rank-averaged, B3-infraction | -0.0233 [-0.0929, +0.0609] | -0.0242 [-0.0930, +0.0600] | -0.0009 [-0.0057, +0.0036] | 1.005 |
| route, top-10, B3-behaviour | +0.0669 [-0.0140, +0.1721] | +0.0725 [-0.0049, +0.1831] | +0.0056 [+0.0057, +0.0127] | 0.989 |
| route, top-10, B3-infraction | -0.0238 [-0.1098, +0.0921] | -0.0198 [-0.1039, +0.0967] | +0.0040 [+0.0014, +0.0097] | 1.007 |
| collapsed, rank-averaged, B3-behaviour | +0.0428 [-0.0560, +0.1286] | +0.0480 [-0.0422, +0.1431] | +0.0052 [+0.0088, +0.0187] | 0.996 |
| collapsed, rank-averaged, B3-infraction | -0.0129 [-0.0934, +0.0779] | -0.0126 [-0.0890, +0.0856] | +0.0003 [+0.0001, +0.0100] | 0.981 |
| collapsed, top-10, B3-behaviour | +0.0554 [-0.0728, +0.1660] | +0.0615 [-0.0537, +0.1836] | +0.0060 [+0.0104, +0.0261] | 1.006 |
| collapsed, top-10, B3-infraction | -0.0073 [-0.1234, +0.1158] | -0.0031 [-0.1090, +0.1306] | +0.0042 [+0.0078, +0.0218] | 0.999 |

The identity d differs from D56's and D59's committed d by Monte Carlo error only (for example +0.0531 here against D56's +0.0533).

## H27 two-seed (the main H27 reading)

Every width word is *about as wide as the lead's interval*, and every d word equals the lead's.

| Level, metric, rival | d | Word | Lead | Gap | Ratio |
|---|---|---|---|---|---:|
| route, rank-averaged, B3-behaviour (headline) | +0.0061 [-0.0805, +0.0347] | *includes 0* | +0.0083 [-0.0748, +0.0385] (locked) | +0.0022 [+0.0020, +0.0061] | 1.016 |
| route, rank-averaged, B3-infraction | -0.0570 [-0.1138, -0.0120] | *below 0* | -0.0606 [-0.1200, -0.0191] | -0.0036 [-0.0091, -0.0036] | 1.009 |
| route, top-10, B3-behaviour | -0.0362 [-0.1455, +0.0370] | *includes 0* | -0.0363 [-0.1440, +0.0378] | -0.0001 [-0.0008, +0.0025] | 1.004 |
| route, top-10, B3-infraction | -0.0589 [-0.1674, +0.0210] | *includes 0* | -0.0569 [-0.1637, +0.0238] | +0.0020 [+0.0010, +0.0068] | 1.005 |
| collapsed, rank-averaged, B3-behaviour | -0.0037 [-0.0773, +0.0331] | *includes 0* | -0.0048 [-0.0758, +0.0347] | -0.0011 [-0.0009, +0.0040] | 0.998 |
| collapsed, rank-averaged, B3-infraction | -0.0542 [-0.1052, -0.0072] | *below 0* | -0.0631 [-0.1167, -0.0182] | -0.0089 [-0.0134, -0.0086] | 0.995 |
| collapsed, top-10, B3-behaviour | -0.0413 [-0.1432, +0.0326] | *includes 0* | -0.0437 [-0.1419, +0.0333] | -0.0025 [-0.0013, +0.0037] | 1.003 |
| collapsed, top-10, B3-infraction | -0.0597 [-0.1597, +0.0214] | *includes 0* | -0.0594 [-0.1546, +0.0295] | +0.0003 [+0.0029, +0.0110] | 0.983 |

The two *below 0* cells are m23 against B3-infraction, where the lead's interval was already below 0 (`top10.json`, route level).
The collapsed two-seed leads had no committed interval before; these are the first.

## H27 three-seed (descriptive only, no answer read)

Every d word is *interval includes 0*, every width word is *about as wide as the lead's interval*, and every d word equals the lead's.

| Level, metric, rival | d | Lead | Gap | Ratio |
|---|---|---|---|---:|
| route, rank-averaged, B3-behaviour | +0.0809 [-0.0471, +0.1496] | +0.0850 [-0.0405, +0.1567] | +0.0041 [+0.0049, +0.0089] | 0.997 |
| route, rank-averaged, B3-infraction | +0.0574 [-0.0295, +0.1262] | +0.0566 [-0.0304, +0.1238] | -0.0008 [-0.0048, +0.0022] | 1.009 |
| route, top-10, B3-behaviour | +0.1013 [-0.0763, +0.2124] | +0.1087 [-0.0617, +0.2256] | +0.0074 [+0.0085, +0.0187] | 1.004 |
| route, top-10, B3-infraction | +0.0898 [-0.0780, +0.1941] | +0.0948 [-0.0707, +0.2035] | +0.0050 [+0.0040, +0.0142] | 0.992 |
| collapsed, rank-averaged, B3-behaviour | +0.0510 [-0.0709, +0.1367] | +0.0543 [-0.0611, +0.1474] | +0.0033 [+0.0066, +0.0130] | 0.996 |
| collapsed, rank-averaged, B3-infraction | +0.0473 [-0.0453, +0.1231] | +0.0418 [-0.0488, +0.1207] | -0.0055 [-0.0057, -0.0002] | 0.994 |
| collapsed, top-10, B3-behaviour | +0.0477 [-0.1296, +0.1886] | +0.0555 [-0.1025, +0.2153] | +0.0079 [+0.0151, +0.0351] | 1.001 |
| collapsed, top-10, B3-infraction | +0.0517 [-0.1216, +0.1825] | +0.0555 [-0.1024, +0.2042] | +0.0039 [+0.0108, +0.0299] | 0.992 |

## Predictions against what came out

Of the 27 guesses that leaned one way, 26 came out as leaned. Both headline cells *include 0* (75%, 97%) and are *about as wide*
(65% each). d's word equals the lead's in all 12 B3-behaviour cells (75%). All ten secondary B3-behaviour cells *include 0*
(75% to 95%). Against B3-infraction, two-seed route rank-averaged is *below 0* (65%), and all eight H21b and three-seed cells
*include 0* (85% each). The Monte Carlo criterion and the gate both passed (95%, 85%). Wrong: "all 12 B3-behaviour cells include 0"
at 45%, a lean against, and they all do. Not guessed: the collapsed two-seed B3-infraction cell, which is *below 0*. The protocol's
cost estimate was also wrong: 22 minutes, not under 15 (cap 3 hours).

## Deviation

None in method. The run used 1,331 seconds against an estimate of under 15 minutes; it ran outside the sandbox because the sandbox
refuses `nice` (as D59 found).

## What this cannot show

- H21b chose m23; nothing on H21b bears on held-out pools.
- The interval covers pair resampling with each row's stored groups fixed, not refitting the groupings.
- Inside each outer draw the null relabels the pool's own routes, so a pair drawn twice keeps one set of labels on both copies. A null
  that relabels a resampled pool's copies apart was not run; it could be wider.
- The 10,000 relabellings are the same in every outer draw. The split-half check puts their effect on any end at 0.0016 or less.
- The percentile interval's coverage for d is not tested.
- Each margin is a row against its own shape, not a common yardstick.
- This is not a significance test, and no word here says either row is better. SimLingo only. The three-seed pool shares two seeds
  with the two-seed pool, and its routes with H28's seeds 27 to 29.

## Proposed line for `research/findings.md` (not applied)

> - Pair-bootstrap interval of d (D60, post hoc, descriptive, protocol 88d22a58, measured, `results/h21/d60-margin-d-interval/report.md`;
>   H21b is dev data, not evidence; not a significance test): with each row's real score and own-shape null median recomputed in each
>   of the locked bootstrap's 2,000 pair draws, d (m23's margin minus B3-behaviour's) includes 0 in all 12 cells, at about the lead's
>   own width (0.98 to 1.02 times); H21b +0.053 [-0.012, +0.127] and H27 two-seed +0.006 [-0.080, +0.035], route level, rank-averaged.
>   Against B3-infraction it is below 0 only on two-seed H27, rank-averaged (route level -0.057 [-0.114, -0.012]), where the lead is
>   already below 0. H27's locked `no_conclusion` stands.

## Commands

```bash
OMP_NUM_THREADS=2 PYTHONPATH=src /opt/miniconda3/bin/python -m pytest -q tests/test_d60_margin_d_interval.py
OMP_NUM_THREADS=2 PYTHONPATH=src nice -n 10 /opt/miniconda3/bin/python results/h21/d60-margin-d-interval/run.py   # writes results.json; stdout is run.log
python scripts/check_sealed_imports.py
```
