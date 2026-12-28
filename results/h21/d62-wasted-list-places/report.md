# D62: wasted places in the lists on the SimLingo pools (report)

**Post hoc and descriptive.** By H29's rule, B3-behaviour wastes 1 to 4 of its ten counted places on the five SimLingo pools stored here, and m23
and the captions waste none. When every row gives such places up, 1 of 18 leads over B3-behaviour changes word in the locked 2,000 draws: B3-infraction's
on seeds 30 and 31, `lost`. With more draws a second one would: m23's on seeds 27 to 29 gets smaller, but its lower end rises to just above 0
(sections 2 and 6). None of the three caption leads changes word, but with the second set of descriptions the one on seeds 30 and 31 does (`lost`). On H28's
primary pool the caption lead falls from +0.021 to +0.007, so about two thirds of that small lead goes. It already included 0.

**No locked word changes:** H27 stays `no_conclusion`, H28 `not_shown`, H29 `replicates`. H21b chose m23, so nothing on it is evidence.

Protocol `docs/research/experiments/d62-wasted-list-places/protocol.md` (7a91cbdc, 02:57:59 PST on 2026-12-28) was committed alone, before any D62
code or number. The runner and tests followed (96e784fd), then the results (1a765bdf). All numbers here are measured on 2026-12-28, from
`results.json`, unless a source is named.

A **row** is one method's ranked list of groups of failing routes, and its first ten distinct groups are its **counted places**. The rule drops a
group that holds fewer than 2 routes, or whose overlap (Jaccard: shared routes over all routes in either) with an earlier kept group is above 0.95.
"Wasted" means "dropped by this rule". Freed places stay empty and later groups move up. Intervals are the locked pair bootstrap (2,000 draws, seed 0, 95%).

## 1. How many places does each row waste?

| Pool (seeds) | m23 | m40 | B3-infraction | B3-behaviour | Captions, each run |
|---|---:|---:|---:|---:|---:|
| H21b (24 to 26, dev) | 0 of 10 | 1 of 10 | 0 of 8 | **1 of 10** | none stored |
| 27, 28 | 0 of 10 | 0 of 10 | 1 of 7 | **1 of 10** | none stored |
| 27 to 29 | 0 of 10 | 1 of 10 | 2 of 8 | **2 of 10** | 0 of 10 |
| 30, 31 | 0 of 10 | 0 of 10 | 1 of 7 | **2 of 10** | 0 of 8 to 10 |
| 27 to 31 | 0 of 10 | 0 of 10 | 3 of 9 | **4 of 10** | 0 of 9 or 10 |
| H29, for comparison (`results/h29/report.md`) | not reported | not reported | not reported | 4 of 10 | 0 in the first set |

- **B3-behaviour's 10 wasted places** are three near copies (158 of 160 routes on H21b, 95 of 96 on seeds 30 and 31, 26 of 27 on seeds 27 to 31) and
  seven one-route groups. Every wasted place of m40 and B3-infraction is a one-route group.
- **Cut-offs.** 0.96 drops the same groups as 0.95 in every row. 0.80 drops more of B3-behaviour's: 2, 3, 4, 4 and 5 in the table's order. No other
  row changes with the cut-off.
- **Dropped is not the same as worthless.** Without its one-route groups B3-infraction scores 0.004 lower on seeds 27 and 28 and 0.002 lower on 27 to 29.
  m40 scores 0.008 higher on H21b and 0.014 higher on 27 to 29. B3-behaviour's own changes are in section 2, and every other change is 0 at the point.
- The second set of descriptions wastes none either.

## 2. How far do the leads over B3-behaviour move?

One of 18 changes word: **B3-infraction on seeds 30 and 31**, from +0.035 [0.004, 0.072] to +0.031 [-0.001, 0.068], `lost`. That depends on the draws:
with ten other random streams the lower end runs from -0.0022 to +0.0003, and 8 of the 10 include 0. Five streams of 40,000 draws all include 0, with
lower ends from -0.0012 to -0.0008 (`recount.txt`). Either half of the rule alone keeps it above 0.

| Pool | Row | As stored | Under the rule | Shift | Shift's word | Cell | Cut-off 0.80 | Near copies only | One-route only |
|---|---|---|---|---|---|---|---|---|---|
| H21b (dev) | m23 | +0.057 [-0.004, 0.135] | +0.054 [-0.007, 0.130] | -0.003 [-0.008, -0.002] | shrinks | kept | +0.052 [-0.007, 0.130] | +0.054 [-0.007, 0.130] | +0.057 [-0.004, 0.135] |
| H21b (dev) | m40 | +0.035 [-0.002, 0.102] | +0.040 [-0.011, 0.115] | +0.005 [-0.031, 0.021] | no clear move | kept | +0.038 [-0.011, 0.114] | +0.032 [-0.006, 0.097] | +0.043 [-0.007, 0.119] |
| H21b (dev) | B3-infraction | +0.081 [0.036, 0.121] | +0.078 [0.030, 0.118] | -0.003 [-0.008, -0.002] | shrinks | kept | +0.077 [0.030, 0.118] | +0.078 [0.030, 0.118] | +0.081 [0.036, 0.121] |
| 27, 28 | m23 | +0.008 [-0.075, 0.039] | +0.005 [-0.036, 0.032] | -0.003 [-0.015, 0.071] | no clear move | kept | -0.013 [-0.061, 0.016] | +0.008 [-0.075, 0.039] | +0.005 [-0.036, 0.032] |
| 27, 28 | m40 | +0.019 [-0.065, 0.076] | +0.016 [-0.041, 0.069] | -0.003 [-0.015, 0.071] | no clear move | kept | -0.003 [-0.064, 0.052] | +0.019 [-0.065, 0.076] | +0.016 [-0.041, 0.069] |
| 27, 28 | B3-infraction | +0.069 [0.021, 0.105] | +0.062 [0.022, 0.094] | -0.007 [-0.015, 0.020] | no clear move | kept | +0.044 [0.003, 0.070] | +0.069 [0.021, 0.105] | +0.062 [0.022, 0.094] |
| 27 to 29 | m23 | +0.085 [-0.041, 0.157] | +0.079 [-0.001, 0.152] | -0.006 [-0.017, 0.113] | no clear move | kept | +0.065 [-0.013, 0.144] | +0.085 [-0.041, 0.157] | +0.079 [-0.001, 0.152] |
| 27 to 29 | m40 | +0.019 [-0.090, 0.123] | +0.027 [-0.037, 0.142] | +0.008 [-0.004, 0.128] | no clear move | kept | +0.012 [-0.055, 0.128] | +0.019 [-0.090, 0.123] | +0.027 [-0.037, 0.142] |
| 27 to 29 | B3-infraction | +0.028 [-0.034, 0.077] | +0.021 [-0.017, 0.068] | -0.008 [-0.017, 0.057] | no clear move | kept | +0.006 [-0.034, 0.059] | +0.028 [-0.034, 0.077] | +0.021 [-0.017, 0.068] |
| 27 to 29 | **captions** | +0.051 [-0.061, 0.121] | +0.045 [-0.014, 0.115] | -0.006 [-0.017, 0.113] | no clear move | kept | +0.031 [-0.029, 0.102] | +0.051 [-0.061, 0.121] | +0.045 [-0.014, 0.115] |
| 30, 31 | m23 | +0.048 [-0.022, 0.110] | +0.044 [-0.026, 0.106] | -0.004 [-0.009, -0.001] | shrinks | kept | +0.032 [-0.039, 0.094] | +0.046 [-0.024, 0.108] | +0.046 [-0.023, 0.108] |
| 30, 31 | m40 | +0.047 [-0.065, 0.133] | +0.043 [-0.070, 0.128] | -0.004 [-0.009, -0.001] | shrinks | kept | +0.031 [-0.080, 0.118] | +0.045 [-0.068, 0.130] | +0.045 [-0.068, 0.131] |
| 30, 31 | B3-infraction | +0.035 [0.004, 0.072] | +0.031 [-0.001, 0.068] | -0.004 [-0.009, -0.001] | shrinks | **lost** | +0.019 [-0.015, 0.057] | +0.033 [0.001, 0.070] | +0.033 [0.001, 0.070] |
| 30, 31 | **captions** | +0.056 [0.013, 0.111] | +0.052 [0.008, 0.107] | -0.004 [-0.009, -0.001] | shrinks | kept | +0.041 [-0.004, 0.093] | +0.054 [0.011, 0.109] | +0.054 [0.011, 0.109] |
| 27 to 31 | m23 | +0.069 [-0.001, 0.125] | +0.055 [-0.006, 0.114] | -0.014 [-0.022, 0.027] | no clear move | kept | +0.050 [-0.011, 0.111] | +0.063 [-0.008, 0.119] | +0.061 [-0.002, 0.120] |
| 27 to 31 | m40 | -0.008 [-0.062, 0.052] | -0.022 [-0.069, 0.041] | -0.014 [-0.022, 0.027] | no clear move | kept | -0.027 [-0.075, 0.038] | -0.014 [-0.070, 0.045] | -0.016 [-0.061, 0.046] |
| 27 to 31 | B3-infraction | +0.021 [-0.010, 0.050] | +0.007 [-0.015, 0.036] | -0.014 [-0.022, 0.014] | no clear move | kept | +0.002 [-0.022, 0.033] | +0.015 [-0.018, 0.043] | +0.013 [-0.009, 0.043] |
| 27 to 31 | **captions** | +0.021 [-0.027, 0.062] | +0.007 [-0.029, 0.049] | -0.014 [-0.022, 0.027] | no clear move | kept | +0.002 [-0.034, 0.046] | +0.015 [-0.035, 0.055] | +0.013 [-0.022, 0.055] |

- **The shifts are small beside H29's.** Dropping its places raises B3-behaviour by 0.003, 0.003, 0.006, 0.004 and 0.014 (table's order), against 0.045
  on H29's pool. m23 and the captions give up nothing, so their leads fall by exactly that much.
- **The one caption lead above 0 on the locked metric is fragile.** On seeds 30 and 31 it stays above 0 under the rule, but not with the cut-off 0.80, and not with the second
  set of descriptions (next table). H28 already gave this pool no bearing on its result.
- **Refilling would not help the leads.** No list stores a later group, so no refilled version is reported. But a group added at the end can only raise
  a row or leave it (tested). So for every row that gives up no place, the lead shown is the most it could keep over a refilled B3-behaviour.
- **Two more cells depend on the draws.** m23 on seeds 27 to 29 under the rule: the lower end runs from -0.005 to +0.003, and only 4 of 10 other streams
  include 0. Five streams of 40,000 draws all put it above 0, by 0.0008 to 0.0016 (`recount.txt`). So `kept` here comes from the 2,000 draws of seed 0, and
  with more draws the cell would be `gained`. That is not evidence for m23: its lead falls, and only the lower end rises, for the reason in section 6.
  m23 on seeds 27 to 31 as stored: 8 of 10 include 0, and so do all five of 40,000. No other
  word, as stored or under the main rule, changes with 40,000 draws.

| Second set of descriptions | As stored | Under the rule | Shift | Cell | Cut-off 0.80 |
|---|---|---|---|---|---|
| 27 to 29 | +0.045 [-0.067, 0.112] | +0.039 [-0.010, 0.107] | -0.006 [-0.017, 0.113] no clear move | kept | +0.025 [-0.027, 0.096] |
| 30, 31 | +0.046 [0.002, 0.101] | +0.042 [-0.004, 0.098] | -0.004 [-0.009, -0.001] shrinks | **lost** (9 of 10 other streams agree) | +0.030 [-0.017, 0.086] |
| 27 to 31 | +0.023 [-0.014, 0.067] | +0.009 [-0.019, 0.055] | -0.014 [-0.022, 0.027] no clear move | kept | +0.004 [-0.025, 0.052] |

## 3. How far do the leads over B3-infraction move?

None of 13 changes word, and all 13 words hold in all ten other streams. Shifts run from 0.000 to +0.015. The cut-off changes nothing here.

| Pool | Row | As stored | Under the rule | Shift | Shift's word | Cell |
|---|---|---|---|---|---|---|
| H21b (dev) | m23 | -0.024 [-0.093, 0.060] | the same | 0.000 | same | kept |
| H21b (dev) | m40 | -0.046 [-0.103, 0.043] | -0.038 [-0.102, 0.053] | +0.008 [-0.024, 0.024] | no clear move | kept |
| 27, 28 | m23 | -0.061 [-0.120, -0.019] | -0.057 [-0.109, -0.013] | +0.004 [0.000, 0.050] | no clear move | kept, below 0 |
| 27, 28 | m40 | -0.050 [-0.121, 0.010] | -0.046 [-0.107, 0.016] | +0.004 [0.000, 0.050] | no clear move | kept |
| 27 to 29 | m23 | +0.057 [-0.030, 0.124] | +0.058 [-0.020, 0.127] | +0.002 [0.000, 0.055] | no clear move | kept |
| 27 to 29 | m40 | -0.009 [-0.092, 0.100] | +0.006 [-0.069, 0.123] | +0.015 [0.007, 0.069] | grows | kept |
| 27 to 29 | captions | +0.023 [-0.049, 0.083] | +0.024 [-0.032, 0.086] | +0.002 [0.000, 0.055] | no clear move | kept |
| 30, 31 | m23 | +0.013 [-0.066, 0.076] | the same | 0.000 | same | kept |
| 30, 31 | m40 | +0.012 [-0.100, 0.103] | the same | 0.000 | same | kept |
| 30, 31 | captions | +0.022 [-0.022, 0.070] | the same | 0.000 | same | kept |
| 27 to 31 | m23 | +0.048 [-0.023, 0.104] | +0.048 [-0.022, 0.106] | 0.000 [0.000, 0.013] | no clear move | kept |
| 27 to 31 | m40 | -0.029 [-0.088, 0.038] | -0.029 [-0.087, 0.038] | 0.000 [0.000, 0.013] | no clear move | kept |
| 27 to 31 | captions | 0.000 [-0.038, 0.036] | 0.000 [-0.037, 0.036] | 0.000 [0.000, 0.013] | no clear move | kept |

Second set of descriptions, under the rule: +0.018 [-0.031, 0.073] on seeds 27 to 29 (was +0.016), +0.011 [-0.029, 0.059] on 30 and 31 and +0.002
[-0.023, 0.039] on 27 to 31 (both unmoved at the point). All `kept`.

## 4. Side reads

**H21b's three named units** (the search's own units, dev data): m23 +0.173 [0.033, 0.340] to +0.169 [0.030, 0.334], B3-infraction +0.137 [0.074, 0.200] to
+0.133 [0.071, 0.195], m40 +0.083 [-0.008, 0.200] to +0.100 [-0.010, 0.238], each minus B3-behaviour. All `kept`. Minus B3-infraction: m23 +0.036
[-0.101, 0.208], the same; m40 -0.053 [-0.163, 0.079] to -0.032 [-0.153, 0.120], shift +0.021 [0.002, 0.046], `grows`, `kept`.

**Top-10**, the best match in any order, minus B3-behaviour. On this metric dropping places can only lower a row's score or leave it, so the rule
can only help a row that drops nothing itself. The three `gained` words below come from that, so they are not evidence for m23 or captions.

| Pool | m23 | m40 | B3-infraction | Captions | Captions, second set |
|---|---|---|---|---|---|
| H21b, as stored | +0.072 [-0.005, 0.183] | +0.059 [-0.015, 0.209] | +0.092 [0.043, 0.134] | | |
| Under the rule | +0.072 [-0.005, 0.183] | +0.057 [-0.022, 0.204] | +0.092 [0.043, 0.135] | | |
| 27, 28, as stored | -0.036 [-0.144, 0.038] | -0.033 [-0.139, 0.060] | +0.021 [-0.023, 0.051] | | |
| Under the rule | -0.027 [-0.102, 0.047] | -0.023 [-0.103, 0.072] | +0.020 [-0.024, 0.051] | | |
| 27 to 29, as stored | +0.109 [-0.062, 0.226] | +0.055 [-0.077, 0.214] | +0.014 [-0.032, 0.067] | +0.053 [-0.102, 0.141] | +0.049 [-0.073, 0.143] |
| Under the rule | +0.113 [0.017, 0.230] `gained` | +0.060 [-0.021, 0.219] | +0.012 [-0.032, 0.068] | +0.057 [-0.010, 0.147] | +0.054 [0.015, 0.149] `gained` |
| 30, 31, as stored | +0.059 [-0.044, 0.153] | +0.029 [-0.100, 0.144] | +0.014 [-0.025, 0.060] | +0.118 [0.047, 0.218] | +0.103 [0.031, 0.202] |
| Under the rule | +0.059 [-0.044, 0.153] | +0.029 [-0.100, 0.145] | +0.014 [-0.025, 0.060] | +0.118 [0.047, 0.218] | +0.103 [0.031, 0.202] |
| 27 to 31, as stored | +0.079 [-0.007, 0.160] | -0.002 [-0.086, 0.094] | +0.014 [-0.013, 0.044] | +0.106 [0.033, 0.174] | +0.093 [0.033, 0.162] |
| Under the rule | +0.081 [0.009, 0.168] `gained` | 0.000 [-0.069, 0.101] | +0.016 [-0.009, 0.047] | +0.108 [0.049, 0.180] | +0.095 [0.048, 0.165] |

Top-10 minus B3-infraction changes no word. It, every rule's lead and every score are printed by `run.py --tables` or stored in `results.json`.

## 5. The checker's +0.037 is not reproduced by the rule as written

The checker had seen +0.037, +0.007 and +0.052 for captions on H28's three pools. This run gives **+0.045**, +0.007 and +0.052. The first differs because one
overlap sits exactly on the cut-off: on seeds 27 to 29 B3-behaviour's third group shares 19 of 20 routes with its second, 0.95. The protocol
and H29's code drop a copy *above* 0.95. "0.95 or more" drops this one too and gives +0.037 [-0.022, 0.106], so the checker most likely used that.

Under "0.95 or more" B3-behaviour wastes 3 places on that pool, not 2, and nothing changes on the other four pools. Its leads there: m23 +0.071 [-0.006, 0.146],
m40 +0.018 [-0.047, 0.134], B3-infraction +0.012 [-0.026, 0.060], second descriptions +0.030 [-0.019, 0.099]. No word differs from the main rule's.

## 6. Why some lower ends rise when the lead falls

On seeds 27 and 28, and 27 to 29, the lower ends of the leads over B3-behaviour go up, though every lead but m40's on 27 to 29 shrinks at the point
(captions on 27 to 29: -0.061 to -0.014). The one-route groups cause this. Units are small, and a draw of the pairs sometimes takes one of a unit's failing routes and none of the others. If a group holds
just that route, it matches the unit perfectly. That happens in 3.1% of draws on both pools, just over the 2.5% that set the lower end. There B3-behaviour
loses 0.052 to 0.129 when the group goes. On the other three pools it never happens. So on these two pools the printed lower ends partly measure
one-route groups, not a rival that finds the failure type.

## Gate and hand checks

| Check | Result |
|---|---|
| 1. Routes, failing routes and units per pool | equal to the committed reads on all five pools |
| 2. As-stored scores and leads against 18 committed files (`by_file` in `results.json`) | 532 values, largest difference 5.6e-17 |
| 3. The rule with nothing to drop gives the scorer's own list | every run |
| B3-behaviour's counts worked out by hand in the protocol, three pools at three cut-offs | all 9 agree |
| The checker's three points | two agree, one explained in section 5 |
| Two draws recounted from plain sets in the tests, all rows, all pools | within 1e-12 |
| A second reader's program that imports nothing from the repository (`recount.py`, `recount.txt`) | every count and word equal; 3,696 values, largest difference 1.7e-16 |

m23 and m40 minus B3-infraction have no committed lead on seeds 27 to 29, 30 and 31, and 27 to 31. Only their scores are checked there.

## Guesses against results

- **Right:** B3-behaviour's 1, 1, 4 (worked out by hand) and 2 on seeds 30 and 31; m23 none; m40 one on H21b; B3-infraction 0, 1 and 3; captions 0 or 1 per run
  (all 0); every m23 and caption lead falls by under 0.02 and none reverses; captions on seeds 30 and 31 stay above 0; no word over B3-infraction changes.
- **Wrong:** "none of the 18 words changes" had 55%. One changed, which had 35%, and it is the cell named as likeliest. B3-behaviour wastes 2 places on seeds 27 to 29,
  not the 3 guessed.

## Departures from the protocol

Three things were added after the first run, when its numbers had been seen: the "0.95 or more" reading (section 5), the range of lower ends in the
other streams, and the count of perfect one-route matches (section 6). None feeds an answer. A field-by-field comparison found every value of the first run
unchanged, apart from the run time and the layout of the checker's comparison. The second reader ran 96e784fd's runner again and found the same.
The recount and its 40,000-draw streams were added by the second reader.

## What this cannot show

- **That a locked word is wrong.** The rules for the lists and the score were fixed before the fresh drives, and this check came after every read.
- **That B3-behaviour deserves the higher score.** Dropping places is not a new rival, and which places to drop was learned from H29's list.
- **A test that is even for all rows.** m23's and m40's builder already skips near copies at 0.8, and caption groups never overlap. So the near-copy half can
  only hit the two B3 rows, and in fact hits only B3-behaviour.
- **The three test pools**, where captions lead. Their group files are with Chris, so the question stays open there.
- **Four separate results.** The four fresh pools share drives and the same 100 pairs.
- **Refit noise.** Groups and units are fixed in each draw, so noise from fitting them again is not in these intervals. In
  `results/h21/paired-gap-double-bootstrap/` no interval method was calibrated once that noise was in, for a different quantity (wording from code audit r55). The words describe intervals, with no correction for the number of cells.

## Proposed, not applied

This was the state of D62's own branch. Both were applied when it landed on 2026-12-28: the findings line in 2d35e6c6, and the mock paper's sentences in
ae04ebf6, reworded, with one fact added from section 2 (the second set of descriptions on seeds 30 and 31).

**One line for `research/findings.md`** (Finding 1, after the H29 lines):

> Post hoc (D62, protocol 7a91cbdc, measured, `results/h21/d62-wasted-list-places/report.md`): by the same rule B3-behaviour wastes 1 to 4 of its ten places on the
> five SimLingo pools stored here, and m23 and captions none. Without them 1 of the 4 leads over B3-behaviour that were above 0 no longer is (B3-infraction on seeds 30
> and 31, now +0.031 [-0.001, 0.068]), and H28's caption lead goes from +0.021 to +0.007 [-0.029, 0.049]. No locked word changes, and the three test pools are still unchecked.

**Two sentences for the mock paper's appendix** (after the H29 paragraph on wasted places):

> The same rule (post hoc) drops one to four of behaviour's ten places on our five SimLingo pools, the dev pool included, and none of the captions' or m23's. H28's caption lead then
> falls from $+0.021$ to $+0.007$ $[-0.029, 0.049]$ and still includes 0, and of 18 leads over behaviour only the infraction log's on seeds 30 and 31 no longer clears 0
> ($+0.031$ $[-0.001, 0.068]$).

## Commands

From the repository root. `results/savio/f2d-h27` is a link to a local data folder, which was only read. No H29 data file was opened, only the code in `results/h29/`.

```bash
export OMP_NUM_THREADS=2 PYTHONPATH=src
/opt/miniconda3/bin/python results/h21/d62-wasted-list-places/run.py            # gate, then results.json; 9 seconds
/opt/miniconda3/bin/python results/h21/d62-wasted-list-places/run.py --tables   # every table, from results.json
/opt/miniconda3/bin/python -m pytest -q tests/test_d62_wasted_list_places.py    # 24 tests
/opt/miniconda3/bin/python results/h21/d62-wasted-list-places/recount.py        # the second reader's; prints recount.txt; 25 seconds
/opt/miniconda3/bin/python scripts/check_sealed_imports.py
```

`results.json` SHA-256 3dce6e6f, `run.log` the output of the last run. The input files' hashes are in `results.json` (`inputs_sha256`).
