# D62: how many counted places do the lists waste on the SimLingo pools, and do the leads need them?

**Post hoc and descriptive.** Written 2026-12-28, after every score of these lists was read, and committed alone before any D62 code or
number exists. It chooses and tunes nothing, m23 stays frozen, and no locked word changes: H27 stays `no_conclusion`, H28 stays
`not_shown`, H29 stays `replicates`.

A **row** is one method's ranked list of groups of failing routes. The score counts a row's first ten distinct groups. Each of those is
a **counted place**. A place is **wasted** here if its group nearly copies an earlier one or holds a single route.

## Why

On fresh TF++ drives (H29) four of B3-behaviour's ten counted places add almost nothing. Without them the caption lead's interval includes 0
(`results/h29/report.md`, "Places the rival wastes"). B3-behaviour is the main rival on SimLingo too, so the same question holds for the leads
printed there. Two questions:

1. How many counted places does each compared row waste on each SimLingo pool stored here?
2. How far do the printed leads over B3-behaviour and B3-infraction move when every row gives such places up by one rule?

## Known before this was written

- **H29's four lines** (post hoc, second count's 20,000 draws), captions minus B3-behaviour: as locked +0.093 [0.034, 0.147]; no near copies
  +0.070 [0.003, 0.135]; no one-route groups +0.070 [0.002, 0.135]; neither +0.048 [-0.033, 0.126]. A cut-off of 0.80 drops the same
  groups, and 0.96 drops one copy fewer (+0.058 [-0.016, 0.129]). B3-behaviour rises from 0.072 to 0.117. The rule here comes from there.
- **H28's points under the rule.** A checker already saw captions minus B3-behaviour on H28's three pools (seeds 27 to 29, 27 to 31, 30 and 31)
  move from +0.051, +0.021 and +0.056 to +0.037, +0.007 and +0.052, with the cut-off 0.95 and one-route groups dropped. So the main cell of the
  caption row is known at the point on all three pools. Its new intervals, and every other row's change, are not known to me.
- **Every lead as printed**, with its interval, from the files named under "Gate".
- **Group sizes that earlier protocols print**, in stored order:

  | Row | H21b (D56) | Seeds 27, 28 (D57) | Seeds 27 to 31 (D55) |
  |---|---|---|---|
  | m23 | 167, 7, 8, 8, 12, 116, 20, 38, 4, 5 | 98, 101, 28, 25, 19, 16, 9, 9, 7, 6 | not printed there |
  | m40 | 166, 8, 1, 3, 6, 9, 7, 3, 7, 6 | 122, 4, 4, 14, 10, 11, 103, 3, 7, 2 | not printed there |
  | B3-behaviour | 160, 14, 158, 2, 136, 19, 3, 11, 3, 78 | 113, 13, 12, 1, 94, 19, 9, 3, 77, 17 | 288, 27, 26, 1, 240, 46, 2, 1, 1, 137 |
  | B3-infraction | 87, 64, 29, 21, 15, 3, 3, 2 | 64, 44, 20, 20, 12, 2, 1 | 163, 101, 53, 45, 32, 6, 1, 1, 1 |

- **B3-behaviour's counts on those three pools follow from its sizes.** Its groups are the clusters of one tree, cut into 2, 3, 5 and then more parts
  (`b3_behaviour.py`), so a later group is part of an earlier one or shares nothing with it, and the overlap of the two is the ratio of
  their sizes. Worked out by hand at cut-offs 0.80, 0.95 and 0.96: H21b wastes 2, 1 and 1 places, seeds 27 and 28 waste 3, 1 and 1, and
  seeds 27 to 31 waste 5, 4 and 4. The run checks this.
- **The near-copy half of the rule cannot touch m23, m40 or the captions.** `pool_axes.py`, which builds m23 and m40, already skips a group whose
  overlap with a kept one is 0.8 or more. A caption run puts each route in at most one group. So for these rows only one-route groups can go,
  and the near-copy half can only hit the two B3 rows. The rule is the same for all, but its effect is not even.
- **No file holds a later group.** I counted the stored groups per run and nothing else: 10 for m23, m40 and B3-behaviour on every pool, 7 to 9 for
  B3-infraction, 8 to 10 per caption run.

## Pools, rows, units

| Pool | Seeds | Routes, failing | Primary units | Outcomes | Groups | Captions |
|---|---|---:|---:|---|---|---|
| H21b | 24 to 26 | 593, 174 | 6 | `results/h21/h21b` | `results/h21/h21b/axes` | none |
| H27 two-seed | 27, 28 | 393, 126 | 7 | `results/h27` | `results/h27/axes` | none |
| H27 three-seed, also H28's | 27 to 29 | 589, 188 | 5 | `results/savio/f2d-h27/res3` | `results/h27/axes3` | `results/h28/axes-s27-29.json` |
| H27b, also H28's | 30, 31 | 374, 127 | 5 | `.../res-s30-31` | `.../axes-s30-31` | `results/h28/axes-s30-31.json` |
| H28 primary | 27 to 31 | 963, 315 | 7 | `.../res-s27-31all` | `.../axes-s27-31all` | `results/h28/axes-s27-31.json` |

- **H21b chose m23, so nothing on it is evidence.** The four fresh pools share drives and the same 100 pairs. They are not four results.
- **Rows:** m23, m40, B3-infraction and B3-behaviour, one stored run each, and captions (six grouping runs; the median over runs in every draw,
  as locked). The second set of descriptions (`results/h28/round2`) is a side read.
- **Units:** each pool's locked primary units. On H21b its three named units are a side read, because the search printed those.
- **Leads, main table (18 cells):** m23, m40 and B3-infraction on five pools and captions on three, each minus B3-behaviour.
- **Leads, second table (13 cells):** m23 and m40 on five pools and captions on three, each minus B3-infraction.

## The rule, the same for every row

Take the row's counted places: cut each group to the pool's scored routes and take the first ten distinct groups. Walk down them in order.
Drop a group if it holds **fewer than 2** scored routes, or if its Jaccard overlap (shared routes over all routes in either) with an earlier **kept**
group is **above the cut-off**. This is H29's `tidy`, imported from `results/h29/rival_places.py`.

- **Main rule:** cut-off 0.95 with smallest group 2.
- **Beside it:** cut-offs 0.80 and 0.96 with smallest group 2, and at 0.95 each half alone (near copies only, one-route groups only).
- The rule is applied once, on the full pool. The kept groups then stay fixed in every draw, as groups and units do in every locked read.
- H29's extra line (also drop groups of 5 or fewer) is not run. It was a probe of that pool.

**Freed places stay empty, and the groups below move up.** The scorer fills missing places with the best match so far. No refilled version is
reported, because no list stores a later group. For B3-behaviour more cuts could be made from the cached features, but that is a new list and
not a stored one. Groups added at the end can only raise a row's score or leave it, at the point and in every draw. So for a row that gives up no
place itself, the lead shown over a rival is an upper bound on its lead over the refilled rival.

## Scoring

- **Metric:** the locked one (`score_views.py`): the best Jaccard match in the first 1, 2, up to 10 groups, averaged, then the mean over units.
  Side read: top-10, the best match among all ten, which ignores order.
- **Intervals:** the locked pair bootstrap, by import: 2,000 draws of the 100 pairs, seed 0, 95% percentile interval.
- **Shift:** the lead under the rule minus the lead as stored, in the same draws, so it has its own paired interval. The report also splits the shift
  at the point into the row's own change and the rival's.
- **Stream check:** the word of each main cell again with pair-draw seeds 1 to 10, before and after the rule.

## Words, fixed now

- **A lead's word:** `above 0`, `below 0` or `includes 0`, by its interval.
- **A cell's word** (main rule against as stored): `kept` if the lead's word is the same; `lost` if it was `above 0` and is not; `gained` if it is
  `above 0` and was not; `changed` for any other change.
- **The shift's word:** `shrinks` if its interval is below 0, `grows` if above 0, `same` if the lead is identical in every draw, else `no clear move`.
- **Notes on a cell:** `depends on the cut-off` if the lead's word differs between 0.80, 0.95 and 0.96; `depends on the draws` if any of the ten
  other streams gives another word, before or after.
- **Answer to 1:** the range of wasted places per row over the pools. **Answer to 2:** "x of the 18 leads over B3-behaviour change word", with the
  cells named, then the same for the 13. Only 4 of the 18 are `above 0` as printed (B3-infraction on H21b, seeds 27 and 28, and seeds 30 and 31;
  captions on seeds 30 and 31), so at most 4 can be `lost`.

These words describe intervals. They are not tests, and nothing is corrected for the number of cells.

## Gate, before any new number is written

1. Routes, failing routes and units per pool equal the committed reads.
2. With nothing dropped, every score and every lead equals the committed one, point and both ends, within 1e-12:
   `results/h21/rescore-final/h21b-check/score-seed0.json` (both unit sets), `results/h27/read.json` and `read3.json`,
   `results/h27b/read-s30-31.json` and `read-s27-31all.json`, `results/h28/read-*.json` and `order-free-*.json` (both rounds), and
   `results/h21/top10-secondary/top10.json` (m23 and m40 minus B3-infraction on H21b and on seeds 27 and 28). On the other pools m23 and m40 minus
   B3-infraction have no committed lead, so only their scores are checked.
3. `tidy` with cut-off 1 and smallest group 1 gives back the scorer's own ten groups for every run.

If any check fails, the run stops and the report gives the failure only. After the gate, the checker's three points and the hand counts above
are compared with the new numbers. A mismatch is reported and does not stop the run.

## Guesses

- **Wasted places at 0.95:** B3-behaviour 1, 1 and 4 on the three pools worked out above, 3 on seeds 27 to 29, 2 on seeds 30 and 31. m23 none on
  any pool. m40 one on H21b, none or one elsewhere. B3-infraction 0 on H21b, 1 on seeds 27 and 28, 3 on seeds 27 to 31. Captions 0 or 1 per run.
- **Leads over B3-behaviour:** every m23 and caption lead gets smaller, by under 0.02. None reverses at the point.
- **Words:** none of the 18 changes 55%, one changes 35%, two or more 10%. The likeliest loss is B3-infraction on seeds 30 and 31, which
  starts at +0.035 [0.004, 0.072]. Captions there stay `above 0`, 85%.
- **Over B3-infraction:** no word changes, 85%.

## What this cannot show

- That a locked word is wrong. The rules for the lists and the score were fixed before the fresh drives, and this check came after every read.
- Whether a better-built behaviour list would do better. Dropping places is not a new rival.
- The three test pools, where captions lead. Their group files are with Chris.
- A fair handicap. The near-copy half can only hit the B3 rows, by the way the lists are built.
- Refit noise. Groups and units are fixed in each draw, and no interval method here is calibrated at 100 pairs
  (`results/h21/paired-gap-double-bootstrap/`).

## Files and cost

`results/h21/d62-wasted-list-places/run.py`, `results.json`, `report.md`, `tests/test_d62_wasted_list_places.py`. The report gives no caption text, group
name or per-type number of H29. Laptop only, one process, minutes. `results/savio/f2d-h27` is a link to a local data folder and is only read.
