# D51: does H28's caption row move against its rivals when a pair's seed copies count once? (report)

**Answer (the protocol's fixed headline): "sign flips", and only against B3-infraction.** In the primary cell (any-copy
rule, rank-averaged), the caption row keeps its position against B3-behaviour, which is H28's locked rival. The lead
goes from +0.0208 [-0.0270, +0.0618] to +0.0215 [-0.0490, +0.0717], and the change is +0.0007 [-0.0415, +0.0436]
(0.01 h). Against m23 the caption row also keeps its position: -0.0483 [-0.1084, +0.0215] becomes -0.0424 [-0.1133,
+0.0449]. Against B3-infraction the point crosses zero, from -0.0002 to +0.0038, so the headline is "sign flips". Both
of those intervals include 0, and the move is 0.11 h, so the tie stays a tie. All six intervals include 0. Among the
eight rows of H28's read, the caption row moves from 4th to 3rd, and Kendall's tau-b between the two orders is 0.857
("order kept").

**Four of the five other cells give a different headline.** Three read "position kept": any-copy on top-10, majority
on top-10 and role-merged on rank-averaged. Role-merged on top-10 reads **"side changes"**: the top-10 lead over
B3-behaviour (route level +0.1061 [+0.0335, +0.1736], above 0) becomes +0.0867 [-0.0227, +0.1722], and the lead over
B3-infraction (+0.0921 [+0.0164, +0.1619]) becomes +0.0804 [-0.0222, +0.1703]. Both now include 0. Majority on
rank-averaged reads "sign flips", as the primary cell does: the lead over B3-behaviour shrinks to +0.0048 [-0.0658,
+0.1082], and the B3-infraction contrast crosses to +0.0084.

**Against D50: the lead keeps its size, but FullyBlocked now pulls against the caption row and CustomObstacles carries
all of the lead.** D50 found that B3-behaviour's one-route `f2d-30` group decides the sign once three FullyBlocked pairs
are removed. Under the any-copy rule the same effect appears on the full pool, with no pair removed. That group becomes
the item `f2d-30`, which is one of FullyBlocked's 4 failing items. Its Jaccard with the unit rises from 0.059 to 0.250.
So B3-behaviour's FullyBlocked score rises from 0.062 to 0.192, and the caption row's falls from 0.159 to 0.129.
FullyBlocked's term in the lead goes from +0.0138 to -0.0089. CustomObstacles' term grows from +0.0270 to +0.0434 and
offsets about 70% of that change (+0.0164 against -0.0227). The caption row rises from 0.352 to 0.418 there, and
B3-behaviour falls from 0.163 to 0.114. The rest nets out over the other units. Animals moves the lead by -0.0132,
because B3-behaviour rises from 0.192 to 0.263 there, and PedestriansOnRoad (+0.0083), RightConstruction (+0.0072) and
BadParking (+0.0046) move it the other way (code audit r44).

This analysis is post hoc and descriptive (standing backlog item 4). The protocol (63a1934e) was committed alone, before
`run.py` (77ead20f) and before any pair-collapsed score existed. It rescored the stored groups only. Nothing was refit,
chosen or added, and `VARIANTS.md` is unchanged. **H28's locked `not_shown` stays as it is.** Nothing read
`gaps/sealed/` or any UniAD file. Every number below was **measured** by `run.py` and is stored in `results.json`.

## How it was measured

- **Pool.** P5 is SimLingo on Fail2Drive seeds 27 to 31 (`results/savio/f2d-h27/res-s27-31all/`). It has 963 scored
  routes, 315 of them failing, and 100 pairs. It is loaded as H28's `read.py` loads it, through D46's `load`.
- **Units.** The seven primary units of `read-s27-31.json` are held fixed.
- **Rows.** These are H28's eight read rows. The caption row uses its locked round-1 groups, and its score is the median
  over 6 grouping runs. The other seven rows are m23, m40, j09, B3-behaviour, B3-infraction, query-mean and
  img-mean-allseq, read from `results/savio/f2d-h27/axes-s27-31all/`. m23's P5 groups are local, so m23 is included.
- **Collapse.** This is the pair-collapsed rescore's rule (`results/h21/pair-collapsed-rescore/protocol.md` lines 57 to
  74, ba06cd40), and its code is imported unchanged. An **item** is (pair key, role). The pair key is the manifest
  `pair` with `-sNN` stripped, as prereg A1 says.
  - Under the **any-copy rule** (primary), a unit or a group holds an item if it holds any copy of it.
  - Under the **majority rule** (secondary), it must hold more than half of the item's scored copies.
  - Under the **role-merged rule** (secondary), the item is the pair alone.
- **Groups.** Each stored group is mapped to items. Empty groups are dropped, and the first 10 distinct groups are kept.
  The pool has 200 items under the any-copy and majority rules and 100 under role-merged.
- **Scores.** The primary metric is the locked rank-averaged best match over k = 1..10, and top-10 is secondary.
- **Intervals.** There are 2,000 pair-bootstrap draws (`build_pool`, seed 0), the same draws as H28's read. Each item
  carries its pair's weight. Route level and pair level use the same draws, so the change between them has its own
  interval. **h** is half the width of the route-level interval of the same contrast.

## Gate: passed (measured)

1. **H28's number.** At route level, through the collapse code with the identity key, caption minus B3-behaviour is
   +0.020800. The committed value is +0.020800, so the difference is 2.8e-17 (tolerance 1e-4).
2. All eight rows' rank-averaged and top-10 scores, and the three contrasts' points and interval ends, match
   `read-s27-31.json`. The largest difference is 5.6e-17 (tolerance 1e-9).
3. The identity key through D26's collapse code equals H28's scorer (D48's `unit_scores`) exactly. This holds for every
   row, run, unit, metric and draw.
4. Layout: 100 pairs, 963 scored routes and 315 failing. Every stored group has a scored route.

A second run gave a byte-identical `results.json` (sha256 `30890ff5…`). `tests/test_d51_h28_pair_collapsed.py` (2
passed) checks the gate. It also rebuilds FullyBlocked under the any-copy rule by hand from plain sets: the unit is the
four items `f2d-30` to `f2d-33`. For B3-behaviour and for each of the six caption runs, it recomputes the rank-averaged
score on that unit with `rank_averaged_best_match`. Every value matches `run.py` to 1e-12.

## The three contrasts in every cell

"Route" and "pair" are each a point and a 95% interval. The change is the pair-level contrast minus the route-level
contrast, over the same draws. Route-level h: B3-behaviour 0.0444, B3-infraction 0.0373 and m23 0.0650 on
rank-averaged; 0.0700, 0.0727 and 0.1021 on top-10.

| Rule, metric | Caption minus | Route | Pair | Change [95%] | Change / h | Description |
|---|---|---|---|---|---:|---|
| **any, rank-avg (primary)** | **B3-behaviour** | **+0.0208 [-0.0270, +0.0618]** | **+0.0215 [-0.0490, +0.0717]** | +0.0007 [-0.0415, +0.0436] | +0.01 | position kept |
| any, rank-avg | B3-infraction | -0.0002 [-0.0384, +0.0361] | +0.0038 [-0.0299, +0.0418] | +0.0039 [-0.0246, +0.0372] | +0.11 | sign flips |
| any, rank-avg | m23 | -0.0483 [-0.1084, +0.0215] | -0.0424 [-0.1133, +0.0449] | +0.0059 [-0.0283, +0.0451] | +0.09 | position kept |
| majority, rank-avg | B3-behaviour | +0.0208 [-0.0270, +0.0618] | +0.0048 [-0.0658, +0.1082] | -0.0160 [-0.0732, +0.0662] | -0.36 | position kept |
| majority, rank-avg | B3-infraction | -0.0002 [-0.0384, +0.0361] | +0.0084 [-0.0542, +0.0980] | +0.0086 [-0.0387, +0.0822] | +0.23 | sign flips |
| majority, rank-avg | m23 | -0.0483 [-0.1084, +0.0215] | -0.0460 [-0.1231, +0.0662] | +0.0023 [-0.0516, +0.0815] | +0.04 | position kept |
| merged, rank-avg | B3-behaviour | +0.0208 [-0.0270, +0.0618] | +0.0105 [-0.0590, +0.0586] | -0.0103 [-0.0549, +0.0307] | -0.23 | position kept |
| merged, rank-avg | B3-infraction | -0.0002 [-0.0384, +0.0361] | -0.0154 [-0.0479, +0.0275] | -0.0152 [-0.0422, +0.0240] | -0.41 | position kept |
| merged, rank-avg | m23 | -0.0483 [-0.1084, +0.0215] | -0.0466 [-0.1136, +0.0341] | +0.0017 [-0.0327, +0.0392] | +0.03 | position kept |
| any, top-10 | B3-behaviour | +0.1061 [+0.0335, +0.1736] | +0.1286 [+0.0235, +0.2010] | +0.0225 [-0.0597, +0.0984] | +0.32 | position kept |
| any, top-10 | B3-infraction | +0.0921 [+0.0164, +0.1619] | +0.1171 [+0.0088, +0.1947] | +0.0250 [-0.0605, +0.1029] | +0.34 | position kept |
| any, top-10 | m23 | +0.0274 [-0.0778, +0.1265] | +0.0636 [-0.0573, +0.1694] | +0.0363 [-0.0503, +0.1201] | +0.36 | position kept |
| majority, top-10 | B3-behaviour | +0.1061 [+0.0335, +0.1736] | +0.0976 [+0.0030, +0.2703] | -0.0085 [-0.0710, +0.1327] | -0.12 | position kept |
| majority, top-10 | B3-infraction | +0.0921 [+0.0164, +0.1619] | +0.0876 [+0.0011, +0.2608] | -0.0045 [-0.0676, +0.1387] | -0.06 | position kept |
| majority, top-10 | m23 | +0.0274 [-0.0778, +0.1265] | +0.0090 [-0.1289, +0.2047] | -0.0184 [-0.1153, +0.1394] | -0.18 | position kept |
| merged, top-10 | B3-behaviour | +0.1061 [+0.0335, +0.1736] | +0.0867 [-0.0227, +0.1722] | -0.0194 [-0.1089, +0.0723] | -0.28 | side changes |
| merged, top-10 | B3-infraction | +0.0921 [+0.0164, +0.1619] | +0.0804 [-0.0222, +0.1703] | -0.0117 [-0.0923, +0.0834] | -0.16 | side changes |
| merged, top-10 | m23 | +0.0274 [-0.0778, +0.1265] | +0.0438 [-0.0886, +0.1493] | +0.0165 [-0.0874, +0.1002] | +0.16 | position kept |

| Cell | Headline | tau-b, 8 rows | Order | tau-b, 4 question rows | Caption rank, route to pair |
|---|---|---:|---|---:|---|
| **any, rank-avg (primary)** | **sign flips** | 0.857 | kept | 0.667 | 4 to 3 |
| any, top-10 | position kept | 0.786 | partly changed | 1.000 | 1 to 1 |
| majority, rank-avg | sign flips | 0.714 | partly changed | 0.333 | 4 to 3 |
| majority, top-10 | position kept | 0.714 | partly changed | 1.000 | 1 to 1 |
| merged, rank-avg | position kept | 0.857 | kept | 1.000 | 4 to 4 |
| merged, top-10 | side changes | 0.714 | partly changed | 1.000 | 1 to 1 |

No change interval excludes 0. Every interval is wider at pair level than at route level except one: caption minus
B3-infraction on rank-averaged under the any-copy rule (width 0.0745 to 0.0717). The locked contrast's interval widens
from 0.0888 to 0.1207 under the any-copy rule.

## Each row, route level and pair level

Point scores, with each row's rank among the eight in brackets (1 is the highest).

| Row | Rank-avg: route | any | majority | merged | Top-10: route | any | majority | merged |
|---|---|---|---|---|---|---|---|---|
| m23 | 0.2158 (1) | 0.2148 (1) | 0.2372 (1) | 0.2411 (1) | 0.2694 (2) | 0.2719 (2) | 0.3067 (2) | 0.2962 (2) |
| query-mean | 0.1949 (2) | 0.1786 (2) | 0.2161 (2) | 0.2188 (2) | 0.2598 (3) | 0.2399 (3) | 0.2917 (3) | 0.2843 (3) |
| B3-infraction | 0.1677 (3) | 0.1686 (4) | 0.1829 (5) | 0.2099 (3) | 0.2046 (4) | 0.2184 (4) | 0.2281 (6) | 0.2597 (4) |
| **caption** | **0.1675 (4)** | **0.1723 (3)** | **0.1912 (3)** | **0.1945 (4)** | **0.2967 (1)** | **0.3355 (1)** | **0.3157 (1)** | **0.3401 (1)** |
| B3-behaviour | 0.1467 (5) | 0.1509 (5) | 0.1865 (4) | 0.1839 (5) | 0.1906 (7) | 0.2069 (5) | 0.2181 (8) | 0.2534 (5) |
| m40 | 0.1388 (6) | 0.1076 (6) | 0.1542 (8) | 0.1467 (7) | 0.1883 (8) | 0.1443 (8) | 0.2190 (7) | 0.1957 (7) |
| img-mean-allseq | 0.1378 (7) | 0.1053 (8) | 0.1620 (6) | 0.1413 (8) | 0.2042 (5) | 0.1527 (7) | 0.2372 (5) | 0.1889 (8) |
| j09 | 0.1275 (8) | 0.1070 (7) | 0.1609 (7) | 0.1480 (6) | 0.2035 (6) | 0.1603 (6) | 0.2586 (4) | 0.2066 (6) |

## Per unit, primary cell (any-copy, rank-averaged)

"Routes" and "items" count failing slice routes and failing slice items. A unit's term is the per-unit difference
divided by 7, so the seven terms add up to the contrast. The caption row's per-unit score is D46's median-run split. The
two middle runs are runs 2 and 5 at route level and runs 1 and 2 at pair level. Runs are numbered 0 to 5 by the `run` field
of `results/h28/axes-s27-31.json`, as in D47 and D53; code audit r44 counts from 1 and calls them 3 and 6, and 2 and 3.
With runs 2 and 5 kept at pair level, CustomObstacles' term is +0.0354 and FullyBlocked's -0.0107, so both directions
hold. On CustomObstacles runs 0 to 3 rise, by 0.051 to 0.065, and runs 4 and 5 fall, by 0.086 and 0.033 (code audit r44).

**Caption minus B3-behaviour, +0.0208 to +0.0215**

| Unit | Routes | Items (majority) | Caption | B3-behaviour | Term, route | Term, pair | Change |
|---|---:|---:|---|---|---:|---:|---:|
| Animals | 22 | 8 (4) | 0.196 to 0.175 | 0.192 to 0.263 | +0.0006 | -0.0126 | -0.0132 |
| BadParking | 21 | 8 (4) | 0.124 to 0.126 | 0.136 to 0.107 | -0.0018 | +0.0028 | +0.0046 |
| CustomObstacles | 44 | 10 (9) | 0.352 to 0.418 | 0.163 to 0.114 | +0.0270 | +0.0434 | +0.0164 |
| FullyBlocked | 17 | 4 (3) | 0.159 to 0.129 | 0.062 to 0.192 | +0.0138 | -0.0089 | -0.0227 |
| PedestrianCrowd | 6 | 2 (1) | 0.084 to 0.067 | 0.166 to 0.150 | -0.0118 | -0.0118 | -0.0000 |
| PedestriansOnRoad | 17 | 5 (5) | 0.202 to 0.239 | 0.186 to 0.165 | +0.0023 | +0.0106 | +0.0083 |
| RightConstruction | 8 | 3 (2) | 0.056 to 0.051 | 0.121 to 0.066 | -0.0093 | -0.0021 | +0.0072 |

**Caption minus B3-infraction, -0.0002 to +0.0038.** The terms change as follows: Animals -0.0065 to -0.0218,
CustomObstacles +0.0008 to +0.0128, FullyBlocked +0.0125 to +0.0033, PedestriansOnRoad -0.0052 to +0.0051, and the
other three units by 0.004 or less. B3-infraction gains on Animals (0.241 to 0.328) and loses a little on
CustomObstacles (0.346 to 0.328).

**Caption minus m23, -0.0483 to -0.0424.** PedestriansOnRoad still decides this contrast: the term goes from -0.0772
to -0.0689, with m23 at 0.742 to 0.721 there. m23's FullyBlocked score also rises, from 0.098 to 0.208, so the term
goes from +0.0087 to -0.0113. CustomObstacles goes from +0.0253 to +0.0374.

**Other rules.**
- Under the majority rule, `f2d-30` has only 2 failing copies of 5, so it is not a failing FullyBlocked item. B3-behaviour's
  three one-route groups and its two-route group become empty, and its 27- and 26-route groups become the same 4
  items, so 5 of its 10 groups are left. FullyBlocked's term in the lead rises to
  +0.0190, and B3-behaviour scores 0.064 there. But PedestrianCrowd (1 item, -0.0179) and PedestriansOnRoad (-0.0126)
  pull the other way, so the lead falls to +0.0048.
- Under the role-merged rule, FullyBlocked's term is -0.0092 and CustomObstacles' +0.0276, so the lead is +0.0105.
  The details are in `results.json`, `cells.<rule>.<metric>.contrasts.<rival>.unit_terms`.

## FullyBlocked's groups (measured, `results.json` `focus_groups`)

Each entry gives a kept group's size and its point Jaccard with FullyBlocked's failing items.

- **Route level.** The unit has 17 routes. B3-behaviour's best match is 0.066 (group 5 of 240 routes). Its one-route
  `f2d-30` group (group 4) has 0.059.
- **Any-copy rule.** The unit has 4 items. The same group 4 is the one item `f2d-30` and has a Jaccard of 0.250, and
  from k = 4 on it is B3-behaviour's best match. Rank-averaged, that gives (0.041 + 0.062 + 0.062 + 7 × 0.250) / 10 =
  0.192. The caption runs' best FullyBlocked matches are 0.097 to 0.231 under the any-copy rule, against 0.128 to
  0.229 at route level. Those best groups hold 12 to 30 items each.

## Plain reading

Counting each Fail2Drive pair once leaves H28's locked contrast where it was. The caption row leads B3-behaviour by
+0.0208 at route level and by +0.0215 at pair level. The interval includes 0 at both levels and is about a third wider
at pair level. The caption row still ties B3-infraction and trails m23 at the point, and both intervals include 0. The
protocol's headline reads "sign flips" only because B3-infraction sat 0.0002 below zero, and it moved 0.004. Collapsing
pairs does change where the lead comes from:

- At route level, FullyBlocked supplied two thirds of the lead (+0.014 of +0.021).
- At pair level, FullyBlocked pulls against the caption row. B3-behaviour's one-route group gets a whole FullyBlocked
  pair, and that pair is a quarter of the unit. D50 found this same mechanism, but only after three FullyBlocked pairs
  were removed. Here it needs no removal.
- CustomObstacles, the unit D46 named as the carrier, then carries more than the whole lead (+0.043 of +0.021).

Under the stricter majority rule, a group must hold most of a pair's copies. There the one-route groups vanish,
FullyBlocked supports the caption row again, and the lead shrinks to +0.005. Which units support the lead therefore
depends on the counting rule, and no rule moves the lead out of its sampling noise. The secondary top-10 lead stays
above 0 under the any-copy and majority rules, but includes 0 when twin routes merge with their pair. None of this
changes H28's locked `not_shown`.

## Proposed lines (not applied)

For `research/findings.md`, item 1, after the D50 line if it has landed, else after the D49 paragraph:

> Post hoc and descriptive (D51, protocol 63a1934e, measured, `results/h21/d51-h28-pair-collapsed/report.md`;
> recounted by code audit r44): when the seed copies of each Fail2Drive route count once (D26's any-copy rule), the
> five-seed lead over B3-behaviour is +0.021 [-0.049, 0.072], as at route level (+0.021 [-0.027, 0.062]). The caption
> row still ties B3-infraction (+0.004) and trails m23 at the point (-0.042), both intervals including 0. But
> FullyBlocked turns against the caption row (term +0.014 to -0.009), mostly because B3-behaviour's one-route `f2d-30`
> group then holds a quarter of that unit, and CustomObstacles' term (+0.043) is more than the whole lead. Under the
> majority rule the lead is +0.005, and the top-10 lead includes 0 only when twin routes merge with their pair (+0.087
> [-0.023, 0.172]).

For Appendix E of `docs/mock-paper/neurips/main.tex`, in the H28 paragraph, after D50's sentence if it has landed (else
after D49's last sentence):

> Post hoc (D51), counting each pair's five seed copies once leaves the primary lead at $+0.021$ $[-0.049, 0.072]$, but
> FullyBlocked then counts against the caption row, because one of behaviour's one-route groups holds a quarter of that
> unit, and CustomObstacles carries all of the lead.

The paragraph's opening would then name one more check ("D46 to D51 name six checks" once D50 is in), and the post hoc
count would go up by one wherever it is printed (from 50 to 51 once D50 is in). Review r57 printed the Appendix E line in its
own words, with $+0.021$. Consistency r16 put the findings line, with code audit r44's changes, in `research/findings.md`.

## Deviations and notes

- **None in method.** The gate, rules, draws and scale are as the protocol fixed them.
- **Additions, all descriptive.** `focus_groups` stores every kept group's size and point Jaccard with FullyBlocked for
  B3-behaviour and the caption runs under each rule. The plain reading that the protocol asks for is read from it.
- **The scale.** A move across zero inside the interval counts as "sign flips". The primary headline comes from
  B3-infraction, which sat 0.0002 below zero. D50 disclosed the same closeness for its mirror search. The protocol's
  word is kept, and this report gives the size beside it (0.11 h).

## Limits

- **Post hoc.** H28's read, D26 and D46 to D50 were known first, and D50 pointed at FullyBlocked.
- **Rescore only.** The groups were made from routes. Collapsing them is a rescore, not what a method fit on pairs
  would give.
- **Small units.** Collapsing shrinks the units to 2 to 10 items (1 to 9 under the majority rule). So one item moves a
  per-unit score in large steps, and FullyBlocked's change rests on one item.
- **Rule effects.** The any-copy rule gives a group a whole pair when it holds one copy. That is the mechanism here, and
  the majority rule is the check on it. The majority rule can also empty a group, as it does for B3-behaviour's three
  one-route groups.
- **Few rows.** Without ties, Kendall's tau over eight rows changes in steps of 1/14, because each swapped pair of rows
  moves it by 2/28. Over the four question rows it changes in steps of 1/3.
- **Coverage.** One model, one pool and one description round. Nothing is corrected for multiplicity. The test pools,
  TF++ and UniAD are not covered.

## Files and commands

`docs/research/experiments/d51-h28-pair-collapsed/protocol.md` (63a1934e), `run.py` (77ead20f), `results.json`
(gate, item counts, every cell's rows with per-unit scores and ranks, contrasts with unit terms, readings, answer,
FullyBlocked groups), `run.log`, and the test `tests/test_d51_h28_pair_collapsed.py`.

```bash
PYTHONPATH=src /opt/miniconda3/bin/python results/h21/d51-h28-pair-collapsed/run.py > results/h21/d51-h28-pair-collapsed/run.log   # about 1 s
PYTHONPATH=src /opt/miniconda3/bin/python -m pytest -q tests/test_d51_h28_pair_collapsed.py      # 2 passed
/opt/miniconda3/bin/python scripts/check_sealed_imports.py
PYTHONPATH=src /opt/miniconda3/bin/python scripts/check_configs.py
```

## Corrections (W1, 2026-12-26)

Wording only. No number in `results.json` changed, and nothing was rerun. Each fix is code audit r44's, part (4), and each
number was read again from the stored file named.

- Plain reading (two places), the findings line and the Appendix E text: the pair-level lead is +0.021 at three
  decimals, not +0.022.
  `results.json` `cells.any.rank_averaged.contrasts.B3_behaviour.delta` = 0.021463; the plain reading now prints
  +0.0208 and +0.0215 (`readings.any/rank_averaged.contrasts.B3_behaviour.route` and `.pair`).
- Against D50: CustomObstacles offsets about 70% of FullyBlocked's change, not all of it (+0.0164 against -0.0227, ratio
  0.72), and the other units are named. `cells.route` and `cells.any`, `rank_averaged.contrasts.B3_behaviour.unit_terms`.
- Per unit: the two middle runs are named, with r44's pair-level check. `code-audit-20261225-r44/score.json`
  `extras.caption_middle_runs` and `extras.route_middle_runs_kept`. r44 numbers runs from 1. This report uses the
  axes file's `run` field (0 to 5), as D47 and D53 do. The per-run CustomObstacles and FullyBlocked scores at route level
  in r44's file equal D53's per-unit table (`d53-h28-run-count/results.json` `per_run.*.per_unit_point.rank_averaged`).
- Plain reading and the findings line: the caption row trails m23 at the point (-0.042), as `research/findings.md` item 1
  (D49) says, and does not merely tie it. `cells.any.rank_averaged.contrasts.m23`, interval [-0.113, 0.045].
- Findings line: "the seed copies of each Fail2Drive route" replaces "each pair's five seed copies", because an item is
  a pair key plus a role (`pool.failing_items_per_unit`; 200 items). "mostly because" replaces "because":
  B3-behaviour's rise on FullyBlocked is 81% of that term's change (`cells.*.rank_averaged.rows.B3_behaviour.per_unit`).
- Limits: Kendall's tau-b moves in steps of 1/14 over eight rows and 1/3 over four, not 1/28 and 1/6.
  `readings.*.tau_b` takes 24/28, 22/28 and 20/28, and `tau_b_question_rows` 2/6, 4/6 and 6/6.
- Not applied: r44's optional "each route's seed copies" in the Appendix E text, and the paper placement and count
  (`main.tex`). Review r57 already printed D51 in its own words with +0.021.
