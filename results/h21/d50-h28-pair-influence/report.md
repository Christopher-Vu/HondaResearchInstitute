# D50: does H28's caption lead rest on single Fail2Drive pairs? (report)

**Answer (the protocol's fixed description): "rests on a few pairs".** No single pair carries H28's lead of the
caption row over B3-behaviour on the five-seed pool P5. Removing any one of the 100 pairs leaves the lead between
+0.013 and +0.031 (full pool +0.0208), and no single removal takes it to zero or below. But two FullyBlocked pairs,
`f2d-32` and `f2d-31`, hold up three quarters of it: without both, the lead is +0.0054. The greedy search finds a set
of 3 pairs that turns it negative: `f2d-32`, `f2d-31` and then `f2d-33`, which takes it to -0.034. These are 3 of
FullyBlocked's 4 pairs (15 of its 17 failing slice routes). Both readings of "groups stay as on the pool" give the
same top pair, the same greedy set and the same description.

**Most of the final step comes from B3-behaviour, not from the caption row.** B3-behaviour's fourth group is a
single failing FullyBlocked route of `f2d-30` (seed 28). With `f2d-31`, `f2d-32` and `f2d-33` gone,
FullyBlocked keeps only `f2d-30`'s 2 failing routes, and that one-route group matches half of them. So B3-behaviour's
FullyBlocked score jumps from 0.062 to 0.358, while the caption row's falls from 0.159 to 0.034. A unit that has
almost emptied out decides the sign. This is fixed-group arithmetic, not evidence about either method.

**CustomObstacles, the unit that D46 found carries the lead, is spread over its 10 pairs, and they pull both ways.**
Six of them hold the lead up and four hold it down. They rank 7th to 96th of 100 one at a time. Removing all ten
together takes the lead from +0.0208 to +0.0005. **Caption minus B3-infraction** is -0.0002 on the full pool, so it
has no lead to remove. One pair (`f2d-25`, CustomObstacles) lifts it to +0.0061, as the protocol expected.

This analysis is post hoc and descriptive (standing backlog item 4). The protocol (e1da2892) was committed alone
before `run.py` existed and before any reduced-pool score was computed. It rescored the stored groups only. Nothing
was refit, chosen or added, and `VARIANTS.md` is unchanged. **H28's locked `not_shown` stays as it is:** the lead
was inside its sampling noise before any removal, and every value here is a point estimate without an interval.
Nothing read `gaps/sealed/` or any UniAD file. Every number below was **measured** by `run.py` and is stored in
`results.json` and `lopo.csv`, unless it is marked "recorded".

## How it was measured

The pool is P5, Fail2Drive seeds 27 to 31 for SimLingo (`results/savio/f2d-h27/res-s27-31all/`). It is loaded as
H28's `read.py` loads it, through D46's `load`. The pool has 963 scored routes, 315 failing routes and 100 pairs. A
**pair** is a Fail2Drive scenario. Its key is the manifest `pair` with any `-sNN` seed suffix removed (prereg A1).
Removing a pair removes all of its routes: the slice and twin routes on all five seeds. The seven primary units of
`read-s27-31.json` stay fixed. A unit that loses all its failing slice routes scores 0 for every row.

The rows are H28's locked round-1 caption groups (`results/h28/axes-s27-31.json`: the median over 6 grouping runs
of each run's mean over units), B3-behaviour and B3-infraction. The metric is the locked rank-averaged best match
over k = 1 to 10. The scorer is D48's `unit_scores` and `row_score`, imported unchanged. **Q_b** is caption minus
B3-behaviour, which is H28's primary number. **Q_i** is caption minus B3-infraction, which is descriptive. A pair's
**shift** is Q(full pool) minus Q(pool without the pair). A positive shift means that the pair holds Q up.

Code audit r38 found two readings of "groups stay as on the pool". Both were computed:

- **keep** (D50's reading): each row keeps its first 10 distinct groups from the full pool, and the removed pair's
  routes weigh 0. This is how the locked bootstrap treats a pair that a draw does not pick, and how D48 builds its
  jackknife rows.
- **restrict**: the scorer is fed the smaller pool. Each group loses the removed routes, and then the first 10
  distinct groups are taken. This is the reading of D30, the H21b pair study and D46.

The **greedy set** removes, one at a time, the remaining pair whose removal gives the lowest Q, and it stops at the
first Q at or below zero. Ties to 12 decimals go to the smaller N in `f2d-N`. Greedy gives an upper bound on the
smallest such set, not the exact minimum. **D30's labels** use the top 1, 2 and 3 pairs by shift, removed together,
and compare their joint drop with h. Here h is half the width of the locked interval (Q_b 0.0444, Q_i 0.0373).

## Gate: passed (measured)

- **Full pool against `results/h28/read-s27-31.json`.** Q_b +0.020800, Q_i -0.000169 and the three rows' scores
  (caption 0.16750, B3-behaviour 0.14670, B3-infraction 0.16767) match it. The largest difference is 2.8e-17
  (tolerance 1e-4).
- **The two readings give the same full pool.** The difference is 0 for Q_b, Q_i and all three rows.
- **The keep reading's 100 leave-one-pair-out weight rows equal D48's jackknife rows** (`d48.leave_one_pair_out`)
  exactly.
- **Layout.** There are 100 pair keys, 963 scored routes and 315 failing routes.
- **Addition (not in the protocol).** The 100 keep values reproduce D48's stored BCa acceleration exactly
  (Q_b -0.0150089, Q_i +0.0025060).
- **Test.** `tests/test_d50_h28_pair_influence.py` (4 passed). It checks the gate. It also recomputes the removal of
  `f2d-32` (the top pair under keep) and of `f2d-30` (where the readings differ most) by hand, under both readings,
  from `rank_averaged_best_match` on plain route sets. Both match to 1e-12.

## Caption minus B3-behaviour, Q_b = +0.0208 (measured)

**Leave one pair out.** 65 of the 100 pairs have a failing route on P5, and exactly those 65 move Q_b. Under keep,
40 hold it up and 25 hold it down (restrict: 41 and 24). Without one pair, Q_b ranges from +0.0131 (without
`f2d-32`) to +0.0313 (without `f2d-94`), with a median of +0.0208. No single removal takes it to zero or below,
under either reading.

**The five pairs with the largest shifts (keep).** The row columns show how much each row's own score falls without
the pair. "Failing" counts all failing routes of the pair over five seeds. The units are those of its failing slice
routes.

| # | Pair | Shift | Q_b without | Caption falls by | B3-behaviour falls by | Failing: units |
|---|---|---|---|---|---|---|
| 1 | `f2d-32` | +0.0077 | +0.0131 | +0.0055 | -0.0021 | 8: FullyBlocked 5 |
| 2 | `f2d-31` | +0.0075 | +0.0133 | +0.0056 | -0.0019 | 6: FullyBlocked 5 |
| 3 | `f2d-12` | +0.0036 | +0.0172 | -0.0029 | -0.0065 | 4: none in a primary unit |
| 4 | `f2d-90` | +0.0032 | +0.0176 | +0.0010 | -0.0022 | 3: RightConstruction 3 |
| 5 | `f2d-11` | +0.0029 | +0.0179 | -0.0005 | -0.0034 | 10: none in a primary unit |

Under restrict, `f2d-30` (FullyBlocked, 2 failing routes) enters at rank 3 with +0.0073, and the rest move down one
rank. The section on the readings explains why. Each of the two FullyBlocked pairs lifts the caption row and lowers
B3-behaviour. `f2d-12` and `f2d-11` have no failing route in a primary unit. They move both rows only because their
routes sit in stored groups, and they lower B3-behaviour more than the caption row.

**The five pairs that most hold the lead down (keep and restrict alike):** `f2d-94` (RightConstruction, -0.0105,
lead +0.0313 without it), `f2d-69` (PedestrianCrowd, -0.0065), `f2d-95` (no primary unit, -0.0050), `f2d-87`
(PedestriansOnRoad, -0.0044) and `f2d-25` (CustomObstacles, -0.0038).

**The greedy set (both readings).**

| Step | Removed | Q_b | Caption | B3-behaviour |
|---|---|---|---|---|
| 0 | none | +0.0208 | 0.1675 | 0.1467 |
| 1 | `f2d-32` | +0.0131 | 0.1620 | 0.1488 |
| 2 | `f2d-31` | +0.0054 | 0.1605 | 0.1551 |
| 3 | `f2d-33` | **-0.0342** | 0.1572 | 0.1914 |

The size is **3**, out of 65 pairs with a failing route. So the fixed description is **"rests on a few pairs"**.
The set is 3 of FullyBlocked's 4 pairs. FullyBlocked has 17 failing slice routes on P5: 2 from `f2d-30` and 5
each from `f2d-31`, `f2d-32` and `f2d-33`. On the FullyBlocked unit, the caption row falls from 0.159 to 0.034 and
B3-behaviour rises from 0.062 to 0.358. On the other six units no row moves by more than 0.092: the caption row's
CustomObstacles score rises from 0.352 to 0.444, because the removed routes leave its groups. These per-unit scores
are D46's median-run split, and the middle two runs change with the removal; with the full pool's two runs kept, the
score rises to 0.408. Every run's score rises, by 0.040 to 0.072. The jump in step 3 is the case described in the
answer: B3-behaviour's fourth group, one route of `f2d-30`, matches half of what is left of the unit.

**D30's labels.**

| Reading | Top 1, 2, 3 by shift | Q_b without them | Joint drops | h | Half-width label | Share band |
|---|---|---|---|---|---|---|
| keep | `f2d-32`, `f2d-31`, `f2d-12` | +0.0131, +0.0054, +0.0010 | 0.0077, 0.0154, 0.0198 | 0.0444 | spread | few-pair (0.37, 0.74, 0.95) |
| restrict | `f2d-32`, `f2d-31`, `f2d-30` | +0.0131, +0.0054, +0.0104 | 0.0077, 0.0154, 0.0104 | 0.0444 | spread | few-pair (0.37, 0.74, 0.50) |

- The two rules disagree, and the half-width rule could hardly say anything else. The lead (0.0208) is less than
  half of h. So a drop larger than h needs a removal that pushes the lead below -0.0236. None of the ranked top-k
  sets does that. The greedy set does (drop 0.055), but the rule ranks pairs by their single shifts, and `f2d-33`
  alone holds the lead down (shift -0.0013, rank 91). The share band asks a different question: how much of the
  point estimate the top pairs hold. The top two hold 74% of it.
- Under restrict, adding `f2d-30` to the top two raises the lead again (from +0.0054 to +0.0104). Shifts do not add.
- D30's code and the protocol's wording of the half-width rule would differ only if drop_2 > h >= drop_3. That
  does not happen here.

## Caption minus B3-infraction, Q_i = -0.0002 (measured)

There is no lead to remove. Its greedy set to zero or below is empty (size 0), and both D30 labels read "no lead".
78 of the 100 single removals leave it at or below zero, and 22 lift it above zero. The mirror search (the set whose
removal turns Q_i above zero) has size 1: `f2d-25` (CustomObstacles), which takes it to +0.0061. As the protocol
disclosed, this is close to trivial, because Q_i sits 0.0002 below zero. The pairs that hold Q_i up most are
`f2d-31` (+0.0088), `f2d-11`, `f2d-32`, `f2d-13` and `f2d-12`, and those that hold it down most are `f2d-25`
(-0.0063), `f2d-94`, `f2d-87`, `f2d-33` and `f2d-26`. The two readings agree on every Q_i value to 1e-12.

## The CustomObstacles pairs (keep, measured)

D46 found that CustomObstacles carries the lead (share +0.027 of +0.021, recorded). It has 44 failing slice routes
from 10 pairs on P5.

| Pair | Failing: CustomObstacles slice | Q_b shift (rank of 100) | Q_i shift (rank) |
|---|---|---|---|
| `f2d-20` | 8: 5 | +0.0020 (10) | -0.0031 (93) |
| `f2d-21` | 6: 5 | +0.0022 (7) | +0.0002 (34) |
| `f2d-22` | 9: 5 | -0.0010 (87) | -0.0020 (91) |
| `f2d-23` | 6: 5 | +0.0021 (9) | +0.0001 (36) |
| `f2d-24` | 9: 5 | -0.0017 (92) | -0.0024 (92) |
| `f2d-25` | 8: 4 | -0.0038 (96) | -0.0063 (100) |
| `f2d-26` | 6: 4 | -0.0023 (93) | -0.0038 (96) |
| `f2d-27` | 5: 5 | +0.0019 (11) | +0.0000 (38) |
| `f2d-28` | 4: 2 | +0.0010 (16) | +0.0015 (12) |
| `f2d-29` | 4: 4 | +0.0001 (39) | -0.0002 (81) |
| All ten removed together | 44 | Q_b +0.0208 to +0.0005 | Q_i -0.0002 to +0.0117 |

- Under restrict, `f2d-20`, `f2d-21`, `f2d-23`, `f2d-27` and `f2d-28` rank one place lower and `f2d-29` two
  places lower (41st), mainly because `f2d-30` enters at rank 3. `f2d-28`'s Q_b shift is +0.0012 under restrict.
- With all ten removed, the caption row falls from 0.1675 to 0.1407, B3-behaviour from 0.1467 to 0.1402 and
  B3-infraction from 0.1677 to 0.1290.
- This is not D46's "-0.010 without the unit". D46 dropped the unit from the mean, which leaves six units. Here the
  unit stays in the mean of seven and scores 0 for every row, and the removed routes also leave the groups that
  serve other units.

## The two readings (measured)

They differ for only 3 of the 100 single removals: `f2d-30`, `f2d-28` and `f2d-57`. All three differences come
through B3-behaviour, whose 10 stored groups have 288, 27, 26, 1, 240, 46, 2, 1, 1 and 137 routes. Its groups 4, 8
and 9 are single routes of `f2d-30`, `f2d-57` and `f2d-28` (read from `b3_behaviour.json`). The largest difference
is `f2d-30`. Under keep its shift is -0.0003 (rank 82). Under restrict it is +0.0073 (rank 3), because without it
B3-behaviour scores 0.0076 higher under restrict than under keep. Without `f2d-30`'s routes, B3-behaviour's 27-route group becomes identical to its
26-route group, so the scorer drops the copy, and every later group moves up one rank. `f2d-28` and `f2d-57` differ
by 0.0002 each. The protocol's agreement test holds for both quantities: the same description, the same top pair
and the same greedy set.

## Plain reading

H28's lead of +0.021 is not the work of one scenario. No single pair moves it below +0.013. Most of it sits in two
FullyBlocked scenarios, `f2d-31` and `f2d-32`, whose 10 failing slice routes the caption groups match better than
B3-behaviour's groups do. Among all sets of up to three scenarios, the lead turns negative only when three of
FullyBlocked's four are gone (an exhaustive search, code audit r43), and then mostly because one of B3-behaviour's
one-route groups holds one of the two routes that remain. With four scenarios removed it can also turn negative with
only `f2d-31` and `f2d-32` of FullyBlocked gone (80 of 677,040 sets), but every set of four that turns it negative
includes both. CustomObstacles' part of the lead is spread over its ten scenarios, which pull both ways. None of this
moves H28's locked `not_shown`: the lead was already inside its sampling noise (h = 0.044), and no interval was
computed under any removal.

## Proposed lines (not applied)

For `research/findings.md`, item 1, after the D48 paragraph:

> Post hoc and descriptive (D50, protocol e1da2892, measured, `results/h21/d50-h28-pair-influence/report.md`): no
> single Fail2Drive pair carries H28's five-seed lead (leaving one of 100 out leaves +0.013 to +0.031), but two
> FullyBlocked pairs hold up three quarters of it, and with three of that type's four pairs removed it is -0.034,
> mostly through a one-route B3-behaviour group (greedy, groups fixed; both of code audit r38's readings agree);
> CustomObstacles' share is spread over its ten pairs, which pull both ways. Not yet in the NeurIPS mock paper, where
> it would raise the post hoc count from 49 to 50.

For Appendix E of `docs/mock-paper/neurips/main.tex`, in the H28 paragraph that opens "D46 to D49 name four checks",
after D49's last sentence ("Leaving out one seed moves either contrast by at most 0.013 and changes neither word."):

> Post hoc (D50), no single Fail2Drive pair carries the primary lead: leaving one of the 100 pairs out keeps it between
> $+0.013$ and $+0.031$. Two FullyBlocked pairs hold up three quarters of it, and without three of that type's four
> pairs it is $-0.034$, mostly because one of behaviour's one-route groups then matches half of what is left of the unit.

The paragraph's opening would become "D46 to D50 name five checks", and the post hoc count would go from 49 to 50
wherever it is printed (Section 4.2, Appendix G, checklist item 7 and the Timeline, as review r52 to r54's tags list
them).

## Deviations and notes

- **The protocol could not be fast-forwarded.** `main` had moved on since commit e1da2892, so it was merged with
  `--no-ff` (merge 39a35533). The protocol file is unchanged, and its commit precedes `run.py` (4ff45df7, 79d3b6be)
  and this report.
- **This report comes from a restarted session.** The first attempt (laptop worker 20261225-011344-6770) committed
  `run.py` and the test, then a usage limit stopped it before its outputs and this report were committed. Laptop
  worker 20261225-062518-1695 merged that branch onto `main` (merge 574abdc3, after cite audit r40 and review r54),
  reran `run.py` and the test, and kept the saved outputs only after they matched: `results.json` equal except its
  run time, `lopo.csv` byte for byte, `run.log` equal except its timings (all measured). It also recomputed by hand,
  as the test does, the greedy set's Q_b and Q_i (-0.034206, -0.019805), the Q_i mirror without `f2d-25`
  (+0.006102) and the joint removal of the ten CustomObstacles pairs (+0.000509, +0.011655) under both readings;
  all match `run.py` (ad hoc, not stored). The facts about B3-behaviour's groups below were read again from
  `b3_behaviour.json` in the same way.
- **The protocol words "restrict" a little wrongly.** It says that "an emptied group ... is skipped". The scorer
  keeps the first emptied group as an empty group. It skips only a group that equals an earlier one, and a second
  emptied group is such a group. The run follows the scorer, which the protocol names as the definition ("what a
  scorer fed the reduced pool does"). In the one case that matters here, `f2d-30`, the scorer skips a copy (group 2
  then equals group 3) and keeps the emptied group 4. Under the protocol's literal wording group 4 would be skipped
  too: `f2d-30`'s restrict shift would be +0.0149, not +0.0073, it would be restrict's top pair, and restrict's
  greedy set would be `f2d-30`, `f2d-32` and `f2d-12` (-0.0029). The size class stays 3, but the protocol's
  agreement test would then read "differ" (code audit r43, measured).
- **Additions, all descriptive:** the D48 acceleration check in the gate, each row's per-unit scores before and after
  each greedy set (`results.json`, `greedy.unit_scores`), and the hand check of `f2d-30` in the test.

## Limits

- **Post hoc.** H28's read, D46, D47, D48 and code audits r37 and r38 were known first.
- **Groups are held fixed.** The H21b refit study found that refitting moves leads more than removing pairs does.
  Refitting was not run here.
- **Greedy is not exhaustive,** but code audit r43 searched every set of up to four pairs with a failing route. No
  set of one or two pairs turns the lead negative (the lowest two leave +0.0054), greedy's three pairs are the only
  set of three that does, and all 141 sets of four that do include `f2d-31` and `f2d-32`.
- **h is a scale, not a test.** The lead is smaller than h, so a removal that wipes it out can still be inside its
  sampling noise. No interval was computed under any removal, and nothing is corrected for multiplicity.
- **A pair's five seed copies leave together,** so this cannot separate one scenario from five correlated drives.
- **One model and one pool.** The pool is SimLingo P5 with round-1 descriptions. The test pools, TF++ and UniAD are
  not covered.

## Files and commands

`docs/research/experiments/d50-h28-pair-influence/protocol.md` (e1da2892, unchanged), `run.py`, `results.json` (gate,
half-widths, per reading and quantity: top and bottom five, every shift and rank, spread, top-k sets and labels,
greedy sets with per-unit scores, the CustomObstacles pairs, agreement), `lopo.csv` (reading, quantity, pair, full,
without, shift: 1,000 rows), `run.log`; test `tests/test_d50_h28_pair_influence.py`.

```bash
PYTHONPATH=src /opt/miniconda3/bin/python results/h21/d50-h28-pair-influence/run.py > results/h21/d50-h28-pair-influence/run.log   # 2 s
PYTHONPATH=src /opt/miniconda3/bin/python -m pytest -q tests/test_d50_h28_pair_influence.py      # 4 passed
/opt/miniconda3/bin/python scripts/check_sealed_imports.py
PYTHONPATH=src /opt/miniconda3/bin/python scripts/check_configs.py
```
