# W1: code-audit wording fixes to the D51, D52 and D53 reports (2026-12-26)

Scope: standing backlog item 4 follow-up. Code audits r44 (D51), r45 (D52) and r46 (D53) each called their analysis
"keep, narrowed in wording" and gave exact replacement text in part (4). Review r59 (item 13) carried the report half of
those fixes as open. This worker applied them to the three `report.md` files only. No `results.json`, `run.py`, protocol,
`research/findings.md`, `docs/STATUS.md`, mock paper, `docs/paper/`, H29 or `gaps/sealed/` file was touched, and no UniAD
file was read.

Each proposed number was read again from the stored file the audit cites before the edit. Where an audit's number comes
from its own recount, the recount's `score.json` was read, and where possible a second stored file was read too. No
stored file disagreed with an audit's number. One audit text was changed before it was applied (r44 item 2, run
numbering). Every number here is **measured**, meaning read from a committed file. None was computed by new analysis.

## Another branch already made most of these edits

Consistency r16 (branch `lw/20261226-024326-31962`, commits `ce43b908` and `820587f7`, not on `main`) applied r44's text
to D51's report and r45's text to D52's report. Where the text is the same, this branch uses r16's line wrapping, so the
same lines change in the same way on both branches. The two branches differ in four places:

- **D51, middle runs (r44 item 2).** r16 applied r44's "runs 3 and 6 ... runs 2 and 3" as written. r44 counts runs from 1:
  its route-level per-run scores (`code-audit-20261225-r44/score.json`
  `extras.route_middle_runs_kept.units.*.per_run.route`) equal D53's per-unit table for runs 0 to 5. D47 and D53 number
  the same runs 0 to 5 by the axes file's `run` field and call the route-level middle runs "runs 2 and 5". So this branch
  prints "runs 2 and 5 at route level and runs 1 and 2 at pair level" and says how r44 numbers them. r16's text would
  give the same two runs two names in two reports.
- **D51 and D52, "Proposed lines".** r16 added a paragraph saying that consistency r16 put the findings lines in
  `research/findings.md`. That is not true on `main`, so this branch does not add it.
- **All three reports.** This branch adds a "Corrections (W1, 2026-12-26)" list at the end.
- **D53.** r16 did not edit D53's report.

So if both branches land, the D51 middle-runs sentence and the two "Proposed lines" paragraphs will conflict. The
orchestrator decides which to keep. This file recommends this branch's run numbering.

## Every proposed fix

"Key" is a JSON path in the stored file. Report line numbers are the line numbers before this edit.

### D51 (code audit r44, `results/h21/code-audit-20261225-r44.md`, part 4)

| # | Proposed fix | Stored value read | Result | Why |
|---|---|---|---|---|
| 3 | Plain reading `:172`: "+0.021 ... +0.022" becomes "+0.0208 ... +0.0215" | `results.json` `readings.any/rank_averaged.contrasts.B3_behaviour.route[0]` 0.020800, `.pair[0]` 0.021463 | applied | 0.021463 is +0.021 at three decimals |
| 4 | Plain reading `:181`: "(+0.043 of +0.022)" becomes "+0.021" | `cells.any.rank_averaged.contrasts.B3_behaviour.delta` 0.021463; `unit_terms.F2D_CustomObstacles` 0.043411 | applied | the same rounding slip |
| 6 | Findings line `:193-198`: +0.021, "trails m23 at the point", "each Fail2Drive route", "mostly because", CustomObstacles "more than the whole lead", names r44 | pair +0.021463 [-0.048994, 0.071670]; route +0.020800 [-0.027037, 0.061781]; B3-infraction +0.003769; m23 -0.042423 [-0.113292, 0.044925]; FullyBlocked term +0.013811 to -0.008905; B3-behaviour's FullyBlocked rise is 81% of that change; majority +0.004755; merged top-10 +0.086683 [-0.022679, 0.172210]; 200 items (`pool.failing_items_per_unit`) | applied | every number holds. r44 says 82% where this read gives 81%. The share is not printed, and "mostly" holds either way |
| 7 | Appendix E text `:203`: "$+0.022$" becomes "$+0.021$" | as row 3 | applied | the same slip |
| 7, optional | Appendix E text: "each route's seed copies" replaces "each pair's five seed copies" | `pool.failing_items_per_unit`: an item is a pair key plus a role | not applied | r44 marks it optional. Review r57 already printed D51 in its own words, so this text is no longer used, and r16 left it as is |
| 7, paper | Placement after D50's sentence; "D46 to D51 name six checks"; count 50 to 51 | none (`main.tex`) | not applied | `main.tex` is out of scope, and review r57 already did it |
| 1 | Against D50 `:24-25`: CustomObstacles "offsets about 70%", not "makes up the difference"; name the other units | `cells.route` and `cells.any`, `rank_averaged.contrasts.B3_behaviour.unit_terms`: changes CustomObstacles +0.0164, FullyBlocked -0.0227 (ratio 0.72), Animals -0.0132, PedestriansOnRoad +0.0083, RightConstruction +0.0072, BadParking +0.0046; B3-behaviour Animals 0.192 to 0.263 (`rows.B3_behaviour.per_unit`) | applied | every number holds |
| 2 | Per unit `:126`: name the two middle runs and give r44's check with the route-level runs kept | `code-audit-20261225-r44/score.json` `extras.caption_middle_runs` (route [3, 6], any [2, 3], counted from 1); `extras.route_middle_runs_kept`: CustomObstacles term +0.035428, FullyBlocked -0.010691, per-run changes +0.051, +0.065, +0.053, +0.052, -0.086, -0.033 | applied, **renumbered** | r44's numbers hold, but r44 counts runs from 1. D47 and D53 call the same runs 2 and 5 (0 to 5, by the `run` field). Checked by matching r44's route per-run scores to D53's `per_run.*.per_unit_point.rank_averaged` |
| 5 | Limits `:229-230`: tau steps of 1/14 and 1/3, not 1/28 and 1/6 | `readings.*.tau_b` 0.857, 0.786, 0.714 (24/28, 22/28, 20/28); `tau_b_question_rows` 0.667, 1.000, 0.333 | applied | each swapped pair of rows moves tau by 2/28, or 2/6 |
| part 3 nit | Plain reading `:173`: "ties with B3-infraction and m23 also stay ties" becomes "still ties B3-infraction and trails m23 at the point" | m23 as row 6 | applied | r44's nit names the findings line. The plain reading repeats the same phrase, and r16 changed it the same way |

Review r59 counted "+0.022" five times in D51's report (`grep -c`). One of those five is "+0.0225" (`:85`, the any-copy
top-10 change, `readings.any/top10.contrasts.B3_behaviour.change.delta` 0.022486), which is a different number and is
right as printed. So there were four wrong roundings, not five.

### D52 (code audit r45, `results/h21/code-audit-20261225-r45.md`, part 4)

| # | Proposed fix | Stored value read | Result | Why |
|---|---|---|---|---|
| 1 | Empty-group rule `:180`: the two-seed dropped-rule mean is +0.009, not +0.010 | `results.json` `readings.empty_dropped:rank_averaged:B3_behaviour.per_size.2.mean_point` 0.009457 | applied | 0.009457 rounds to +0.009 |
| 2 | Answer 5 `:27-28`: "moves six later groups up" becomes "every later kept group ... (3 to 6 groups, by subset)" | `code-audit-20261225-r45/score.json` `audit_facts.b3_behaviour_first_emptied.*.moved_up_if_dropped` on the 15 subsets without seed 28: 3 on 3, 4 on 8, 6 on 4; D52's own seed-27 example (kept groups 56, 5, 0, 51, 5, 30) has 3 after the emptied one | applied | six holds on only 4 of 15 subsets |
| 3 | Width against size `:169-170`: "the same pairs ... (100, or 99 on the seven subsets drawn only from seeds 28 to 30)" | `results.json` `subsets.*.pairs` 99 on {28}, {29}, {30}, {28, 29}, {28, 30}, {29, 30}, {28, 29, 30}, 100 elsewhere; r45 `audit_facts.missing_pairs` `f2d-59`; `results/savio/f2d-h27/res-s27-31all/` routes: seeds 28 to 30 have no scored `f2d-59` route, seeds 27 and 31 do | applied | the report's own `:62-63` already gave the right count |
| 4 | Plain reading `:220-222`: "puts the lead above 0" replaces "carries" | `subsets.*.scorer.rank_averaged.minus.B3_behaviour.word` "includes 0" on all 31 | applied | an interval that includes 0 does not show that a subset fails to carry the lead |
| 5 | Gate `:42-44`: the test checks rank-averaged points and contrast points | `tests/test_d52_h28_seed_count.py` `test_one_subset_by_hand` asserts `points` and `minus.*.delta` on `rank_averaged` only | applied | no interval or top-10 is checked |
| 6 | Findings line `:259-264`: name the empty-group rule; give the slow narrowing's reason as the protocol's guess; drop "100" | scorer `per_size.*.mean_point` 0.0144 to 0.0208; dropped 0.0091 to 0.0208; mean width 0.1244 and 0.0888; slope -0.188; `protocol.md:113` gives the reason | applied | every number holds |
| 7 | Appendix E text `:268-269`: "where the bootstrap resamples the same pairs at every size" | as row 3 | applied | drops "100" and no longer reads as a cause |
| 7, paper | Placement after D51's sentences; "D46 to D52 name seven checks"; count 51 to 52 | none (`main.tex`) | not applied | `main.tex` is out of scope, and review r58 already printed D52 with "the same pairs" |

### D53 (code audit r46, `results/h21/code-audit-20261226-r46.md`, part 4)

| # | Proposed fix | Stored value read | Result | Why |
|---|---|---|---|---|
| 1 | Per-unit text `:79`: runs 4 and 5 beat runs 0 to 3 on Animals but only runs 0, 2 and 3 on PedestriansOnRoad; run 1 is higher (0.231) | `results.json` `per_run.*.per_unit_point.rank_averaged`: PedestriansOnRoad 0.1881, 0.2307, 0.1886, 0.1754, 0.2146, 0.2146; Animals 0.169, 0.113, 0.175, 0.175, 0.216, 0.217; FullyBlocked 0.180, 0.167, 0.190, 0.210, 0.139, 0.128. `results/h28/axes-s27-31.json`: run 1's "Hit pedestrian or cyclist" at place 6, runs 0, 2 and 3 at place 7 | applied | the old sentence is wrong for run 1 on PedestriansOnRoad |
| 2 | Deviations `:304`: 0.6 seconds, not 0.3 | `results.json` `seconds` 0.6; `run.log` `"seconds": 0.6` | applied | |
| 3 | Plain reading `:277-278`: the two merging runs "trail the other four by 0.077 on top-10, 0.068 of it on Animals and PedestriansOnRoad", not "whether a run merges ... moves its lead" | `per_run.*.top10.minus.B3_behaviour.delta`: mean of runs 0 to 3 0.1122, of runs 4 and 5 0.0350, gap 0.0772; per-unit split from `per_run.*.per_unit_point.top10` divided by 7: Animals 0.0484, PedestriansOnRoad 0.0196 (0.0680 together), the other five 0.0092 | applied | four runs against two cannot isolate the merge as the cause |
| 4 | Plain reading `:283-284`: "are not expected to", not "cannot" | widths in `readings` (six-run 0.0888; mean single-run 0.0930) | applied | the sentence is an inference, as the report says |
| 5 | Gate `:44-46`: the test checks the caption point and the three contrasts' points | `tests/test_d53_h28_run_count.py` `test_one_run_by_hand` asserts `caption` and `minus.*.delta` only | applied | no interval is checked |
| 6 | Answer 5 `:29`: at the point, the median is run 4, run 5 or, for runs 4 + 5, their mean | `subsets` top-10: runs 4 + 5 +0.0350, the mean of +0.0387 and +0.0312; each three-run subset with runs 4 and 5 +0.0387 (run 4) | applied | for runs 4 + 5 the median is a mean, not one run |
| 7 | Plain reading `:276`: the like-for-like caveat also applies to top-10 | `d52-h28-seed-count/results.json` `subsets.*.routes` for single seeds: 199, 194, 196, 192, 182 of 963 | applied | |
| 8 | Findings line `:308-313`: name code audit r46 | none (a source tag) | applied | |
| 9 | Appendix E placement and count (`main.tex`) | none | not applied | `main.tex` is out of scope, and review r59 already printed D53 with the count 53 |
| 10 | Optional: note that the protocol's closest gap between two run means (0.0002) is 0.0009 on P5 round 1 | `per_run.*.rank_averaged.caption`: closest pair runs 2 and 5, gap 0.00092 | not applied | optional, and it is about `protocol.md`, which is committed and not edited. The value holds and r46 records it |

## Outside this task (noted by the audits, not edited)

- r44: the D50 line in `research/findings.md` item 1 still says D50 is "not yet in the NeurIPS mock paper". The
  consistency worker owns that file.
- r45: the H29 journal entry (`docs/JOURNAL.md`, 2026-12-25, "Why not more seeds") gives D52's untested reason as a cause.
  H29 is not touched here.

## Checks

- `python -m pytest -q tests/test_d51_h28_pair_collapsed.py tests/test_d52_h28_seed_count.py tests/test_d53_h28_run_count.py`: 7 passed.
- `python scripts/check_sealed_imports.py`: passes.
- `git diff --stat` touches only the three `report.md` files, this file and `docs/JOURNAL.md`.
