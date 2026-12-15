# Method-search synthesis after 325 tries (task O1, 2026-12-14)

**Outer-loop synthesis, post hoc, descriptive.** Protocol `protocol.md` (`94f78db`), committed before the tallies were
written to file. No method was scored, nothing was refit, and H27 was read only through committed reports. Every
number is copied from a committed report or JSON file, or is a plain count over committed JSON by `tally.py`
(`tally.txt`, `tally.json`). "Measured" below means measured by the run that wrote the cited file.

## Answers

1. **What the recent families share, and how they lose.** All 26 scored families from j71 to j194 (52 tries, tries
   274 to 325) put a new grouping in front of the same partner, m23's whole-route L8 axes, by m23's round robin. Those
   L8 axes alone set two of the three units: every one of the 52 rows holds route-L8's 12-route axis, and every row's
   Wall top-10 is m23's 0.529. So the only unit a new source can move is PedestriansOnRoad, and that is where they
   lose: 46 of 52 rows are below m23's 0.444 there, and a median 82% of each row's rank-averaged deficit sits on that
   one unit. m23's PedestriansOnRoad score comes from two small groups of m15's own Ward tree (7 and 4 routes). The 4
   routes are three seed copies of one scenario, `f2d-86`, and one route of `f2d-88`. All six rows that reached
   m23's 0.444 contain that 4-route group, and all six were built on m15's own points or on m23's own axes. Within
   those six, the earlier the group sits in the list, the higher the score, because the rank-averaged metric rewards
   an early match.
2. **Is the space near m23 exhausted?** For the template the search has used since j59 (a new source, route-L8 as
   partner, m15's cut schedule, round robin, 10 axes), yes, as far as H21b can show. No row has a point estimate
   above m23, and the best row (j139, 0.288) is a near-copy of m23's own pool. This synthesis found **no untried
   direction with a label-free reason** to expect a different outcome. Every option the reports left unrun either
   sits on the edge of a rule fixed before output, or was declined because its only reason was the
   PedestriansOnRoad scores already read. The structural changes that remain (axis order, the partner, the budget)
   draw their reason from scores already read on both H21b and H27, so no clean pool is left to test them.
3. **What the dev-pool score can still tell.** On the fixed pool, m23 is not chance. But across resampled pairs,
   neither m23's excess over chance (D22) nor its lead over B3-behaviour on the prereg units (D20, D22) is shown.
   Selection inflation could not be measured on either pool. Against m23, a new row's interval reaches a median 0.134
   below its point estimate. So by that spread, a new row would need a point lead of roughly 0.13 for its lower end
   to clear 0 (an extrapolation, not a measurement). That is about three quarters of m23's own lead over B3-behaviour
   (+0.173). Among the recent rows, the score mostly measures whether one pair's seed copies form an early group.
4. **Recommendation (a judgment, not a result): stop backlog item 1 in its current form.** Stop adding families on
   H21b. Keep m23 frozen as it is. Reopen the search only together with a pool that nobody has read (new seeds) and
   a scoring unit that counts the seed copies of a pair once. Details are at the end.

## 1. What the families since j71 have in common

### The template

From j59 on, each family's `VARIANTS.md` recipe says the same thing: the new grouping is cut on m15's schedule
(cuts 2, 3, 5, then more until 10 distinct axes). It is then "pooled source first, then whole-route L8 (m23's
order)", for example in the j123, j138, j143, j148, j153, j158, j173 and j183 rows. The families changed the input
representation or the grouping rule, one at a time. They did not change the partner, the cut schedule, the round
robin or the budget of 10. j193 and j194 kept m23's own ten axes and changed only their order.

`tally.py` labels m23's ten axes, in order, by exact route-set equality with the stored sources: m15-source #1 (167
routes), m15-source #2 (7), route-L8 #2 (8), m15-source #4 (8), route-L8 #4 (12), route-L8 #5 (116), m15-source #6
(20), route-L8 #6 (38), m15-source #7 (4), route-L8 #7 (5).

### Counts over the 52 rows (`tally.txt`, plain counts of committed JSON)

| What is counted | Rows |
|---|---:|
| pool holds route-L8 #4 (12 routes, Wall's axis) exactly | 52 of 52 |
| pool holds route-L8 #2 (8 routes) exactly | 52 of 52 |
| pool holds route-L8 #5 (116 routes) exactly | 50 of 52 |
| Wall top-10 equal to m23's 0.529 | 52 of 52 |
| CustomObstacles top-10 within 0.02 of m23's 0.210 | 45 of 52 |
| PedestriansOnRoad top-10 below m23's 0.444 | 46 of 52 |
| PedestriansOnRoad top-10 at or below 0.068, the best any route-L8 axis gives on that unit (`research/findings.md`) | 15 of 52 |
| pool holds m15-source #7 (the 4-route group) exactly | 5 of 52 (j92, j94, j139, j193, j194) |
| pool holds m15-source #2 (the 7-route group) exactly | 2 of 52 (j193, j194) |
| rank-averaged minus m23: interval above 0 / point above 0 / interval below 0 | 0 / 0 / 21 |
| rank-averaged minus B3-behaviour: interval above 0 | 37 of 52 |

The rank-averaged score over the reports' three units ranges from 0.154 to 0.288 (m23 0.288). For the rows below
m23, the PedestriansOnRoad share of the deficit, (unit difference / 3) / row difference, has a median of 0.82.

### Mechanism: which units, which axes

- **Wall and CustomObstacles come from the partner.** route-L8 #4 carries Wall at Jaccard 0.529. The broad route-L8
  #5 (116 routes) and m15-source #1 (167 routes) are CustomObstacles' best matches, at 0.210 and 0.168
  (`results/h21/j193/report.md`, unit table). Every recent pool holds route-L8 #4, so no new source could change
  Wall's top-10. CustomObstacles has no specific axis in m23 at all.
- **PedestriansOnRoad comes from m15's two small groups.** The unit has 9 failing routes from 4 pairs
  (`results/h21/seed-repeat-inflation/report.md`). m23's rank-averaged 0.325 on it comes mostly from the 7-route
  m15-source #2 at position 2 (Jaccard 0.333). The top-10 0.444 comes from the 4-route m15-source #7 at position 9
  (`results/h21/j91/report.md`, post hoc position check; `results/h21/j193/report.md`). The 4-route group is three
  seed copies of `f2d-86` and one route of `f2d-88` (`results/h21/j193/report.md`, Limits). `f2d-86` holds 62% to 65%
  of m23's PedestriansOnRoad unit score (`results/h21/pair-influence/report.md`).
- **Only m15's own geometry forms that group.** The six rows that reach 0.444 on the unit are j92 and j94 (affinity
  propagation and isolation-tree mass on m15's exact points), j138 and j139 (consensus clustering on m15's points),
  and j193 and j194 (m23's own axes, reordered). j138 holds the 4 routes inside a 5-route group
  (`results/h21/j138/report.md`). These six rows come from four families. In the other 22, the group either never
  formed (frames, codewords, mixtures, graphs, embeddings, symbolic words, recurrence measures) or formed but was
  ranked out of the pool. j148: "this family never forms the 7- and 4-route ones". j183: the 4-route group comes back
  only when the distance ranks pairs as m15's means do. j188: the group is one of the method's own groups, but it is
  isolated and sparse, so a density rule ranks it last, "as OPTICS did in j99".
- **Different groupings, one score band.** The reports repeat that groupings with almost no shared structure score
  alike. Examples are SAX (co-membership Spearman with m23 about 0), j183 and j184 (0.26 and 0.017), and j153 and j154
  (two very different trees of the same distances, 0.201 and 0.202). The frame rows sit at 0.17 to 0.22 rank-averaged
  (`results/h21/j173/report.md`, `results/h21/j183/report.md`). This is what one would expect if the shared partner
  fixes the score on two units and one small group fixes it on the third.

### The role of axis order

The rank-averaged score is the mean over k = 1 to 10 of a unit's best Jaccard among the first k axes, so an axis
counts from the place where it first appears. Among the rows that hold the 4-route group exactly, PedestriansOnRoad's
rank-averaged score rises as the group moves earlier (`tally.txt`):

| Row | position of the 4-route group | 7-route group held | PedestriansOnRoad rank-averaged |
|---|---:|---|---:|
| j92 | 8 | no | 0.176 |
| j94 | 5 | no | 0.298 |
| j139 | 4 | no | 0.327 |
| m23 | 9 | yes, position 2 | 0.325 |
| j194 | 3 | yes, position 9 | 0.358 |
| j193 | 1 | yes, position 9 | 0.444 |

But order trades units. With m23's ten axes held fixed, the three orders tried score 0.288 (m23), 0.266 (j193) and
0.217 (j194), measured. j193 gains PedestriansOnRoad and loses 0.099 on CustomObstacles, because only the broadest
axes match that unit. j194 moves Wall's axis to the end and loses 0.231 on Wall, because that axis is the least
stable one (`results/h21/j193/report.md`). On H27 the same mechanism drives m15-source's lead over m23. Delay (m23's
round robin placing m15-source's own axes later) is +0.034 of a +0.027 lead (D21,
`results/h21/h27-m15-vs-m23/report.md`). The delay is shown, +0.034 [+0.014, +0.059], but the lead is not, +0.027
[−0.012, +0.056] (D23, `results/h21/h27-m15-vs-m23-ci/report.md`). On H27 too, PedestriansOnRoad carries 55% of the
lead, through a 9-route m15-source axis that holds every failing copy of `f2d-86` to `f2d-89` and that m23 places
third instead of second.

So on both pools the decisive axis is a small m15-source group of seed copies of a few pairs. What separates rows is
whether they hold it and how early.

## 2. Is the space near m23 exhausted?

**For the template, yes, as far as H21b can show.** Rows that rebuild m15's own points reach the template's
ceiling: j139 ties m23 at 0.288 (−0.000 [−0.051, +0.052]), with 8 of its 10 pool axes matching m23's at 0.89 or more
(`results/h21/j138/report.md`). Rows that move away from m15's points lose the 4-route group and fall into the band.
Rows that keep it converge on m23. Neither kind has produced a point estimate above m23 in 52 tries.

**No untried direction with a label-free reason was found.** The "Not run" and stop sections of the reports from
j123 on list what remained. Each item falls into one of two groups:

- **The edge of a rule fixed before output**, so choosing it would mean tuning to pass the rule: SAX d = 8 (j158),
  ordinal tau = 3 (j173), a wider Theiler window (j163), MMD c = 0.5 (j183), fewer codewords or tempered posteriors
  (j168, j178).
- **An order or setting that would bring m15's small groups into the pool**, whose only reason is the
  PedestriansOnRoad scores already read: j123 (an order bringing j124's 9-route axis in), j133 (a pool order for a
  small source axis), j148 (settings that form the 7- and 4-route groups), j188 (rank centres by delta alone, or more
  pool places), j193 (an order of the 20 candidate axes before the budget).

The structural parts of the template have never been varied in this run: the route-L8 partner, m15's cut schedule,
the budget and the round robin. The reasons to vary them come from scores: D21's delay and dropped-axis terms on H27,
the small-axis-displacement rescore on H21b, and j193's order effect. H27 has now been read for exactly this
question (D19, D21, D23), and H21b by 325 tries. So a method chosen for its order or merge rule could not be tested
blind on either pool.

One direction does have a label-free reason, but it changes the question rather than continuing the search: grouping
that treats the seed copies of a pair as one item. Two label-free facts motivate it. Every row, unfitted baselines
included, groups seed copies more than random groups do (`results/h21/seed-repeat-inflation/report.md`). And the
4-route group that decides the ranking is mostly one pair's copies. The expected effect on the H21b score is down,
not up: merging copies raised the chance floor from 0.090 to 0.134 (same report). So it is a reason to change what
is measured, not a reason to expect a new row to beat m23.

## 3. How much the dev-pool score can still tell

- **On the fixed pool, m23 is not chance.** At unit weight, m23's 0.190 on the prereg primary units lies above the
  97.5th percentile of every chance model in D22. Under the per-pair plain null, for example, chance has a mean of
  0.126 and a 95% range of [0.095, 0.164] (`results/h21/failure-type-null-pairs/report.md`).
- **Across resampled pairs, m23's excess is not shown.** When the three seed copies of a pair are shuffled together,
  m23's excess over chance is +0.064 [−0.022, +0.128]. It is at or below 0 in 8.3% of draws, so the share of it that
  is crash type cannot be read ("no reading", D22). With routes shuffled singly it was +0.095 [+0.007, +0.172]
  ("mixed", R 0.79; D20, `results/h21/failure-type-null/report.md`). Its lead over B3-behaviour on the primary units
  is +0.057 [−0.004, +0.135] raw, and +0.027 [−0.034, +0.084] after conditioning on crash type with the pair null
  (D22).
- **The search's own metric looks better, but for a narrow reason.** On the reports' three units, m23 reads "beyond
  type" even under the pair null (D +0.069 [+0.004, +0.129], D22). But that unit set adds Wall, which the prereg
  leaves out, and it leans on PedestriansOnRoad and `f2d-86`, as D20 and D22 both say. `f2d-86` carries 45% of m23's
  rank-averaged lead over B3-behaviour (`results/h21/pair-influence/report.md`).
- **Selection inflation is not measurable here.** Leave-one-seed-out folds give +0.042, −0.058 and +0.008 on H21b
  (`results/h21/selection-inflation/report.md`) and +0.012, −0.025 and +0.006 on H27
  (`results/h21/h27-selection-inflation/report.md`). Both read "no conclusion" by their rule. Both are weak tests:
  every candidate saw all seeds, so the inflation found is a lower bound. On H27, m23 wins no primary fold and
  m15-source wins all three. The best-of-N null calls m23 "ordinary for a best-of-300": Ward cuts on random
  projections of m15's own space reach a best-of-300 median of 0.346, against m23's 0.288
  (`results/h21/best-of-n-null/report.md`).
- **Resolution against m23.** Across the 52 rows, the lower end of the interval on "minus m23" lies a median 0.134
  below the point estimate (0.135 for the rows without the 4-route group). If a future row's interval had the same
  spread, it would need a point lead of about 0.13 (a rank-averaged score near 0.42) for its lower end to clear 0.
  This is an extrapolation from the recorded intervals, not a measurement. For scale, m23's own lead over
  B3-behaviour on the same units is +0.173 [+0.033, +0.340] (`results/h21/j193/report.md`). The rows that come
  closest to m23 have narrow intervals (j139: [−0.051, +0.052]) only because they share most of m23's axes.

**Taken together**, the H21b score can still separate gross differences: 21 of 52 rows are wholly below m23, and 37
of 52 are above B3-behaviour on the reports' units. But it cannot resolve a lead over m23 of less than about 0.13. On
the prereg units, m23's own standing against chance and against behaviour is not shown once pairs move as a whole.
Among recent rows, what the score ranks is mostly one pair-copy group's presence and position. What the dev score
cannot tell at all is whether a grouping carries over. On fresh SimLingo seeds, m23's two-seed floor ratio fell to
1.27 (H27, locked `no_conclusion`), and on the blind model m23 kept 27% of its SimLingo level over the floor
(`research/findings.md`, items 2 and 5).

## 4. Recommendation for backlog item 1 (a recommendation, not a result)

Backlog item 1 (`~/autoresearch-local/role.md`, 2026-12-08) asks for new families developed on H21b. A family that
beats m23 there is frozen and scored once on H27.

**Recommended: stop the method search in this form.** The reasons, each traceable above:

- 26 scored families since j71 produced no point estimate above m23 and no lead (`tally.txt`).
- The template fixes two of three units through the partner. The third unit turns on one small seed-copy group,
  which only m15's own geometry forms (section 1).
- The pool cannot resolve a lead smaller than about 0.13 (an estimate). Its standing results for m23 are "not
  shown" once pairs move together (section 3).
- The remaining untried options are either rule-edge tuning or chosen by the scores already read. H27 has already
  been read for the order question, so the freeze-then-H27 step no longer gives a clean test for order-type methods
  (section 2).

**If the search is to continue, change it rather than extend it:**

- Score on units that count a pair once (collapse the seed copies), so that one pair's copies cannot decide a unit.
  This needs a protocol first, and it will lower every row's score, m23's included.
- Develop on H21b only families that vary the template's fixed parts (partner, schedule, budget, merge rule), and
  write the reason down from label-free output before any score.
- Test any frozen row on a pool that no one has read. H27 is no longer clean for order or merge-rule methods. A new
  seed set would need Savio time and Chris, so it is a decision for Jerry and Chris, not for a worker.

The freed worker slots could go to backlog items 2 to 4 (citation audit, reviewer rounds, robustness on local data),
which still produce checkable output.

## Limits

- This synthesis reads reports written by the workers who ran each family. The tally takes every per-row score from
  the committed JSON, and the values it prints match those quoted in the reports read here. It does not rerun any
  scorer.
- `tally.py` uses `results/h21/j193/axes/{m23,m15-source,route-L8}.json` as the reference axes for every row. The
  protocol said each family's own copy, and one family (j74) has none. Every family copy holds the same axes in the
  same order as the reference (37 of 37 `m23.json`, 37 of 37 `m15-source.json`, 44 of 44 `route-L8.json`; the
  `route-L8.json` copies differ in bytes but not in axes). `tally.py` checks this and writes it to
  `reference_axes_check`.
- Exact set equality undercounts near-copies: j138's 5-route group holds the 4-route group plus one route and is not
  counted as holding it.
- The 0.13 resolution figure is an extrapolation from the spread of past intervals. A row that shares many axes with
  m23 would have a narrower interval.
- The try labels in `report-*.json` overlap between parallel workers (for example j78 and j83 both say 280). The 52
  rows are tries 274 to 325 after the orchestrator's reconciliation.
- j168 and j178 stopped at their label-free rules before scoring and add no row.
- The per-row extraction was first printed from a scratch copy of `tally.py` before the protocol was committed
  (disclosed in the protocol). The axis-set tallies were run only after it.

## Files

- `protocol.md`: the questions and tally definitions, committed first (`94f78db`).
- `tally.py`: reads committed JSON only. Run `PYTHONPATH=src /opt/miniconda3/bin/python
  results/h21/method-search-synthesis-20261214/tally.py` from the repo root. It takes under 2 s, and two runs give a
  byte-identical `tally.json`.
- `tally.txt`: the per-row table and the counts. `tally.json`: the same, machine-readable.
