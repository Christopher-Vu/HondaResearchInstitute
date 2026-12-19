# Consistency pass round 3: findings and the NeurIPS mock paper against results since 2026-12-14

**No new computation.** This pass read each source named below and the matching sentence in `research/findings.md`
and in `docs/mock-paper/neurips/main.tex` (at 1d9b7bbc, review round 32). Every source value is copied from the cited
file. Where a committed `results.json`, `summary.json` or `tally.json` held the value, it was recomputed with a
one-line Python read (commands at the end); "copied" means read from the report and not recomputed. Nothing was
scored, refit or selected. `research/findings.md` was edited; `docs/mock-paper/`, `docs/paper/`, `docs/STATUS.md`,
`gaps/sealed/` and UniAD data were not touched.

Scope. Results first committed on or after 2026-12-14 (`git log --since=2026-12-14 -- results/ research/`): D19
`h27-selection-inflation`, D20 `failure-type-null`, D21 `h27-m15-vs-m23`, D22 `failure-type-null-pairs`, D23
`h27-m15-vs-m23-ci`, D24 `failure-type-null-testpool`, D25 `h27-m15-vs-m23-refit`, D26 `pair-collapsed-rescore`,
D27 `h27-three-seed-robust`, `method-search-synthesis-20261214`, j163-j194, and the seed-29 GPU correction in
`h27-seed-pairs` and `h27-selection-inflation`. Also, as the brief asks: `top10-secondary` (2026-12-08),
`results/h27/report.md` Three-seed read (2026-12-11), `pool-size-img` (2026-12-10) and `h27-pool-size` (2026-12-12).
D26 is the folder that holds the H27 m15-source edge (+0.034 [+0.00005, +0.057], any-copy rule).

## Counts

| | Findings | Mock paper | Total |
|---|---:|---:|---:|
| Claims checked | 29 | 24 | 53 |
| Mismatch (wrong value, source, unit set) | 1 | 3 | 4 |
| Overstatement | 2 | 0 | 2 |
| Post hoc label missing | 0 | 2 | 2 |
| Omission (a later three-seed result not beside a two-seed one) | 0 | 3 | 3 |
| Fixed in findings | 3 | | 3 |
| Listed for the paper (sentences; plus 2 tag-only nits) | | 8 | 8 |

Of the 31 recomputable values, 31 were recomputed and all match their reports. No printed number is wrong. Every
problem found is scope, wording, a label or a pointer.

## Findings (`research/findings.md`)

| # | Result | Source | Findings says | Source value | Verdict | Change |
|---|---|---|---|---|---|---|
| F1 | D19 H27 folds | `h27-selection-inflation/results.json` `rows.h27_primary` | +0.012, −0.025, +0.006 over 9 groupings | 0.012, −0.025, 0.006 (recomputed) | match | none |
| F2 | D19 winners | same, report Answer | on prereg units m23 wins no fold, m15-source all three | "m23 wins no primary fold ... m15-source wins all three" | match | none |
| F3 | D19 reports' units | same, `rows.h27_reports_units` | m23 wins all three folds (+0.019, −0.012, +0.013) | 0.019, −0.012, 0.013 (recomputed) | match | none |
| F4 | D21 lead | `h27-m15-vs-m23/report.md`, Answer | 0.027 (0.262 against 0.234), just over 0.02 | +0.027, 0.262, 0.234, "only 0.007 above the 0.02 bar" | match | none |
| F5 | D21 terms | same | delay +0.034, dropped +0.010, route-L8 −0.017, same on each seed | same, "same on every seed" | match | none |
| F6 | D21 unit | same | 55% PedestriansOnRoad, 9-route axis third not second | "55% of G", "m23 puts that axis third" | match | none |
| F7 | D23 interval | `h27-m15-vs-m23-ci/results.json` `bootstrap.0` | +0.027 [−0.012, +0.056] not shown; delay +0.034 [+0.014, +0.059]; axes fixed, route resampling only | G [−0.0118, +0.0559], delay [+0.0140, +0.0592] (recomputed); Limits | match | none |
| F8 | Three-seed read | `results/h27/read3.json`; `results/h27/report.md`, Three-seed read | m23 2.78 (2.11), m40 2.00 (1.86), infraction 2.11 (2.38); every interval against behaviour includes 0 | 2.778, 1.995, 2.107 (recomputed); in-sample column 2.11, 1.86, 2.38 | match | none |
| F9 | D27 Part A | `h27-three-seed-robust/results.json` `A.rows.m23` | +0.67 [−0.21, +1.38]; two-seed −0.70 [−1.70, −0.16] | 0.6706 [−0.2124, 1.3848]; −0.6994 [−1.7035, −0.1604] (recomputed) | match | none |
| F10 | D27 Part B | same, `B.three_seed.rows.B3_infraction` | B3-infraction no longer clears B3-behaviour under either metric | rank-avg +0.028 [−0.034, +0.077], top-10 +0.014 [−0.032, +0.067] (recomputed) | match | none |
| F11 | D27 Part C | same, `C.decomposition`, `C.pedestrians_axis` | 70% of the two-seed drop, 112% of the three-seed rise; 9-route axis, f2d-86 to f2d-89 | −0.5856/−0.8367 = 0.70; share 1.117; axis 9 routes (recomputed) | match | none |
| F12 | D27 framing | report, Answer table and Limits | "Three earlier two-seed checks ... do not carry over for m23" | labels: A differs, B rank-avg differs (about B3-infraction, not m23), B top-10 agrees, C **agrees** (sign flipped); "The axes are fixed in every interval" | **overstatement**; scope omission (axes fixed) | "two do not carry over ... The third names the same carrier with the sign flipped"; "axes fixed in every draw" added |
| F13 | Seed-29 GPU | `h27-seed-pairs/report.md:118-120`, `:141` | "... seed 28 and GPU type still cannot be told apart (same report)" | the sentence before it now cites D27 (inserted by fb5ad49d), whose report does not say this; seed-pairs does | **mismatch** (citation drift) | "(same report)" → "(`results/h21/h27-seed-pairs/report.md`)" |
| F14 | D14 two-seed rise | `h27-pool-size/summary.json` `a.rise_34_to_100` | m23 +0.02 H27; +0.72, +0.19, +0.48; "not seen at two seeds per pair" | 0.02, 0.72, 0.19, 0.48 (recomputed); Answer (a) | match | none |
| F15 | D14 three-seed rise | same | 0.35 under 0.5; query-mean +0.62, H27 +0.59 | h21b3 0.35; qm 0.62, 0.59 (recomputed) | match | none |
| F16 | D14 matched size | same, `b` | gap −0.015, −0.20, −0.31, −0.37; infraction lower at 34 and 100 | −0.015, −0.200, −0.308, −0.367; B3-infraction lower at 34, 100 (recomputed) | match | none |
| F17 | pool-size-img | `pool-size-img/summary.json` | 1.79 to 1.81, +0.01; llm10 untested | 1.79, 1.81, rise 0.012, `not_size_dependent` (recomputed); Limits | match | none |
| F18 | m23's dev lead qualifier | `failure-type-null/report.md`, Answer | 0.190 against 0.133; +0.057 [−0.004, +0.135] | same | match (copied) | none |
| F19 | Synthesis, template | `method-search-synthesis-20261214/tally.json` | 52 tries, 26 families; 50 pool a new source, j193/j194 reorder; all 52 hold Wall's 12-route axis, Wall top-10 0.529 | rows 52, families 26, `wall_top10_equals_m23` 52 (recomputed); report §1 | match | none |
| F20 | Synthesis, none above | same; `j138/report.md:116` | none above m23 at the point on the rank-averaged score over the reports' three units; j138 top-10 0.432 against 0.395, +0.037 [−0.001, +0.327] | `minus_m23_point_above_0` 0 (recomputed); j138 row | match (scope stated) | none |
| F21 | Synthesis, unit | `tally.json` | 46 below on PedestriansOnRoad, median 82% | 46; 0.8166 (recomputed) | match | none |
| F22 | Synthesis, groups | report §1 Mechanism | 7- and 4-route groups; f2d-86 ×3 plus one f2d-88 | same | match | none |
| F23 | Synthesis, six rows | same | six rows match, all hold the group, built on m15's points or m23's axes | same | match | none |
| F24 | Synthesis, order | report, "The role of axis order" | 0.217, 0.266, 0.288 | same | match | none |
| F25 | Synthesis, pair-once | report §2, last paragraph | counting copies once "is expected to lower every score" | "The expected effect on the H21b score is down, not up: merging copies raised the chance floor from 0.090 to 0.134" | **overstatement** ("every score" is more than the source; D26 later measured some rows rising, e.g. j164 0.207 → 0.225, but its protocol bars a findings sentence) | narrowed to the report's words |
| F26 | Synthesis, resolution | `tally.json` | median 0.134, about 0.13, an extrapolation | 0.1340 (recomputed); "an extrapolation, not a measurement" | match | none |
| F27 | Stop | `docs/STATUS.md:33-36` | stopped by Jerry 2026-12-14, m23 frozen; reopen conditions | "the H21b method search is stopped (Jerry's decision); m23 stays frozen ... Reopen only with pair-collapsed units, a changed template and an unread pool" | match | none |
| F28 | Seed-29 GPU facts | `h27-seed-pairs/report.md:118-120` | seeds 28, 29 A5000, 27 A40; 28 + 29 high | same (2.66) | match | (citation fixed in F13) |
| F29 | D20, D22, D24, D25, D26 | each protocol | no findings sentence | D20, D22: only for "type-explained"/"beyond type"; D25, D26: only if clear (`pair-collapsed-rescore/protocol.md:123`); D24 blocked | correct to leave out | none |

## Mock paper (`docs/mock-paper/neurips/main.tex`, not edited)

Line numbers are at 1d9b7bbc.

| # | Line | Printed | Source | Verdict |
|---|---|---|---|---|
| P1 | 634-636 | D19 on H27: 9 groupings, +0.012, −0.025, +0.006, "read only descriptively" | as F1; subsection heading "Finding 2 (post hoc)" | match |
| P2 | 693-697 | D27: 2.78 against 2.11, "post hoc paired interval, groups fixed, includes 0 (+0.67 [−0.21, 1.38])", infraction 2.11 against 2.38 | as F8, F9 | match |
| P3 | 699-702 | seed pairs 2.79, 2.66, intervals exclude 0 | `h27-seed-pairs/report.md`, Answer | match (copied) |
| P4 | 937-938 | "m23's ratio moved with the pool more than the infraction log's did" | 1.27 → 2.78 against 1.89 → 2.11 (`read.json`, `read3.json`) | match at the point |
| P5 | 940-941 | "none of its last 52 tries beat m23's rank-averaged score even at the point" | true on the dev reports' three units only (`tally.json`). On the prereg primary units, the paper's default (Section 3, Score), j139 (try 302) is above m23 at the point, +0.009 [−0.026, +0.031] (`pair-collapsed-rescore/results.json` `pools.h21b.cells.primary.rank_averaged.route.rows.j139`, recomputed) | **mismatch: unit set unstated** |
| P6 | 941-943 | "most lost on one unit, on which m23's score rests mostly on one pair" | 46 of 52; f2d-86 62-65% on H21b (`pair-influence/report.md:7`); r32 concern 213 | match |
| P7 | 962-964 | "The 34 post hoc checks" | recount below | match |
| P8 | 1191-1207 | D19 paragraph: 589 routes, 188 failing; m15-source every fold; reports' units within 0.02; 0.257, 0.291, 0.261 against 0.230, 0.174, 0.164 | D19 report, Table and baselines | match |
| P9 | 1209-1226 | D21/D23/D25: 0.2615, 0.2344, 0.027, 0.007; [−0.012, 0.056]; [−0.103, 0.045]; 0.034 [0.014, 0.059] or [0.001, 0.078]; 0.010; −0.017; 55%; top-10 0.022 from dropped axes | D21 report; D23 and D25 `results.json` (recomputed) | match |
| P10 | 1240-1250 | img-mean-allseq 1.79 and 1.81 | as F17 | match |
| P11 | 1252-1262 | 20 draws: 1.76, rise 0.35, m40 0.16, query-mean 0.62; two seeds 0.72, 0.19, 0.48, 0.02 | as F14, F15; m40 h21b3 +0.16 | match |
| P12 | 1298-1302 | three-seed read: 2.78/2.11, 2.00/1.86, 2.11/2.38; m23's lead over behaviour +0.085 [−0.041, 0.157] | `results/h27/report.md`, Three-seed read: "every interval against B3-behaviour includes 0", B3-infraction +0.028 [−0.034, 0.077] | numbers match; **omission**: Table 5 prints the two-seed infraction lead in bold (+0.069 [0.021, 0.105]) and its three-seed counterpart is not printed |
| P13 | 1414-1421 | "A later check, with its protocol committed first, matched size ...": −0.015 to −0.37; infraction at 34 and 100; 8/12, 14/20, 16/20 | `h27-pool-size/report.md` (b) and paired check; header "Post hoc, exploratory" | numbers match; **post hoc label missing** (the next paragraph starts "Post hoc interval checks", this one does not) |
| P14 | 1446-1451 | m23 −0.70 [−1.70, −0.16], variants [−2.21, 0.29], [−1.50, 0.50] | two-seed values correct (`h27-three-seed-robust/report.md`, Part A, recorded) | **omission**: D27's three-seed counterpart (+0.67 [−0.21, 1.38]) is in Section 4.2 only; r32 concern 212, open |
| P15 | 1566-1570 | "none has a rank-averaged point estimate above m23 (21 are wholly below), and 46 ...; j138 ... 0.432 against 0.395" | as F19-F21 | numbers match; **mismatch: unit set unstated** (as P5) |
| P16 | 1572-1575 | D26: "kept m23 first on the rank-averaged score and f2d-86's group at half the unit; 2 of 33 rows stayed wholly below m23, against 11" | `pair-collapsed-rescore/report.md`, Answer; `results.json` named cell: 11 route, 2 any-copy, 33 rows (recomputed); prereg units read "passed, not shown" (B3-infraction +0.013, j139 +0.001 at pair level) | numbers match; **mismatch: unit set unstated** ("m23 first" holds on the reports' three units only) |
| P17 | 1615-1619 | top-10 on H27: m23 1.29, behaviour 1.57, above both finalists, no pair separated | `top10-secondary/top10.json` `h27.rows.*.top10.ratio` 1.29, 1.32, 1.57 (recomputed); report header "Post hoc" | numbers match; **post hoc label missing** in this paragraph (the label is in Appendix G) |
| P18 | 1855-1857 | "On H27 the top-10 metric separates no pair of rows, so the infraction log's lead there over behaviour and over m23 depends on the choice of metric" | true on two seeds (`top10-secondary`); on three seeds D27 finds no lead over behaviour under either metric (+0.028 [−0.034, +0.077]; +0.014 [−0.032, +0.067]) | **omission**: "H27" means two seeds here, unstated |
| P19 | 1772 | "The 34 post hoc checks add more." | recount | match |
| P20 | 1910-1926 | D20/D22: +0.081 [0.036, 0.121] → −0.008 [−0.033, 0.012]; R 0.79 [−0.79, 0.90]; +0.057 [−0.004, 0.135]; +0.064 [−0.022, 0.128]; +0.013 [−0.015, 0.042] | `failure-type-null/report.md:81`, Answer; `failure-type-null-pairs/report.md:84`, Answer | match (copied) |
| P21 | 1960-1971 | Timeline rows 2026-12-11, 2026-12-14, 2026-12-18 | `git log` (r31, r32 tags); D27 protocol 40294856 2026-12-18 21:52 PT | match |
| P22 | 2092 | checklist 7: "the 34 post hoc checks" | recount | match |
| P23 | (none) | D26's H27 edge +0.034 [+0.00005, +0.057] | standing rule: print only as "on the edge of 0" | not printed; the only printed 0.034 (`:1215`) is D23's delay term. Holds |
| P24 | 364-366 | "at least 325 by 2026-12-14, when the search was stopped" | STATUS:33-34; commit 4a09287 | match |

## Mock-paper items, with corrected sentences

For the next review round. None adds a post hoc check: D26 and D27 are already counted, so the count stays 34.
P5 and P15 to P18 may each cost a line; the layout is the next round's call.

1. **P5, `main.tex:940-941`, Section 6 (mismatch, unit set).**
   - Printed: "We stopped the dev-pool search when none of its last 52 tries beat m23's rank-averaged score even at
     the point;"
   - Source: `method-search-synthesis-20261214/report.md`, §1: "The rank-averaged score over the reports' three units
     ranges from 0.154 to 0.288 (m23 0.288)". On the prereg primary units, `pair-collapsed-rescore/results.json`
     gives j139 (try 302) +0.009 [−0.026, +0.031] above m23 at the point.
   - Corrected: "We stopped the dev-pool search when none of its last 52 tries beat m23's rank-averaged score on the
     dev reports' three units even at the point;"
2. **P15, `main.tex:1566-1567`, Appendix E, Seed copies (mismatch, unit set).**
   - Printed: "A tally of the 52 tries since j71, its protocol committed first, found the same: none has a
     rank-averaged point estimate above m23 (21 are wholly below),"
   - Source: as item 1.
   - Corrected: "A tally of the 52 tries since j71, its protocol committed first, found the same on the dev reports'
     three units: none has a rank-averaged point estimate above m23 (21 are wholly below),". Optional, from D26:
     "On the plan's primary units j139 is above at the point (+0.009, interval includes 0)."
3. **P16, `main.tex:1572-1573`, Appendix E, Seed copies (mismatch, unit set).**
   - Printed: "After the stop, a rescore counting each pair once (protocol first) kept m23 first on the
     rank-averaged score and \code{f2d-86}'s group at half the unit;"
   - Source: `pair-collapsed-rescore/report.md`, Answer: "In the primary cell (H21b, the reports' three units,
     rank-averaged, any-copy rule) the rule reads 'm23 first'"; "The prereg primary units read 'm23 passed, not
     shown' (B3-infraction +0.013, j139 +0.001)".
   - Corrected: "After the stop, a rescore counting each pair once (protocol first) kept m23 first on the
     rank-averaged score over those three units and \code{f2d-86}'s group at half the unit;"
4. **P13, `main.tex:1414`, Appendix E, Reading against the dev pool (post hoc label).**
   - Printed: "A later check, with its protocol committed first, matched size and two seeds per pair:"
   - Source: `h27-pool-size/report.md`, header: "Post hoc, exploratory."
   - Corrected: "A later post hoc check, with its protocol committed first, matched size and two seeds per pair:"
5. **P17, `main.tex:1615`, Appendix E, Single seeds paragraph (post hoc label).**
   - Printed: "Under the plan's secondary metric (Appendix~\ref{app:limits}), m23's fresh ratio is about the same
     (1.29),"
   - Source: `top10-secondary/report.md`, header: "Post hoc, exploratory, descriptive."
   - Corrected: "Under the plan's secondary metric, computed post hoc (Appendix~\ref{app:limits}), m23's fresh ratio
     is about the same (1.29),"
6. **P12, `main.tex:1301-1302`, Appendix E, three-seed paragraph (omission).**
   - Printed: "and the infraction log 2.11 against 2.38, and m23's lead over behaviour, $+0.085$ $[-0.041, 0.157]$,
     includes 0."
   - Source: `results/h27/report.md`, Three-seed read: "every interval against B3-behaviour includes 0"; table row
     B3-infraction +0.028 [−0.034, 0.077] (the same values are D27 Part B, gate B).
   - Corrected: "and the infraction log 2.11 against 2.38, and no row's lead over behaviour excludes 0 (m23
     $+0.085$ $[-0.041, 0.157]$, the infraction log $+0.028$ $[-0.034, 0.077]$)." This is the three-seed counterpart
     of Table 5's bold +0.069, read descriptively under the pre-run amendment, so it is not a post hoc result.
7. **P14, `main.tex:1451`, Appendix E, Against random dev-pool sets (omission; r32 concern 212).**
   - Printed: "... also gives an interval that includes 0 ($[-1.50, 0.50]$)."
   - Source: `h27-three-seed-robust/results.json` `A.rows.m23.three_minus_h21b`: +0.6706 [−0.2124, +1.3848].
   - Corrected: add after it: "On all three fresh seeds the paired gap to the full dev pool, groups fixed, includes 0
     ($+0.67$ $[-0.21, 1.38]$; Section~\ref{sec:f2})."
8. **P18, `main.tex:1855-1857`, Appendix G, secondary metric (omission).**
   - Printed: "On H27 the top-10 metric separates no pair of rows, so the infraction log's lead there over behaviour
     and over m23 depends on the choice of metric."
   - Source: two seeds, `top10-secondary/report.md`, H27 reading 2-3; three seeds,
     `h27-three-seed-robust/report.md`, Part B: B3-infraction − B3-behaviour +0.028 [−0.034, +0.077] (rank-avg),
     +0.014 [−0.032, +0.067] (top-10), "It is not separated on three seeds."
   - Corrected: "On H27's two seeds the top-10 metric separates no pair of rows, so the infraction log's lead there
     over behaviour and over m23 depends on the choice of metric; on all three fresh seeds a post hoc rerun finds no
     lead over behaviour under either metric."

**Tag-only nits** (comments, not printed):
- `main.tex:1770`: "the list of 33 result folders is tagged in Section 6's matching bullet". The list at `:959` now
  holds 34.
- `main.tex:364`, `:939`, `:1564` cite `docs/STATUS.md` "2026-12-14 ~23:50 PT". b7bbcf57 changed that entry to
  "~21:00 PT" (`docs/STATUS.md:33`); the stop commit 4a09287 is 21:18 PT.

## Post hoc count

Recounted: 34, the same as Section 6 (`:963`), Appendix G (`:1772`) and checklist item 7 (`:2092`).

- `grep -o 'results/h2[17]/[A-Za-z0-9_.-]*' main.tex` gives every cited result folder; 35 of them hold a
  `protocol.md`.
- `results/h21/median-reversal` is cited only in the tag at `:350` and its result is not printed, so it does not
  count (r31's rule). That leaves 34.
- Each of the 34 has a printed result. The least-cited ones were checked by the printed line after their tag:
  `rank-transfer-why` (`:1519`), `small-axis-displacement` (`:1558`), `freeze-rule` (`:1532`), `two-seed-floor`
  (`:1459`), `per-seed-floor` (`:1603`), `pair-collapsed-rescore` (`:1572`), `h27-three-seed-robust` (`:696`).
- The 34 equal the Section 6 tag's list (33 folders under `results/h21/` plus `results/h27/fixed-units`).
- Every printed post hoc result in scope carries "post hoc" in its sentence or its section heading, except P13 and
  P17 above. D24 (`failure-type-null-testpool`) is blocked and printed nowhere.

## No change needed

- F1-F11, F14-F24, F26-F29: match, as in the table.
- D20, D22, D25, D26: findings correctly holds no sentence (their protocols allow one only for a clear or named
  reading).
- D23's findings sentence still reads "not shown"; D25's refit (+0.027 [−0.103, +0.045]) and D26's any-copy edge
  (+0.034 [+0.00005, +0.057]) do not contradict it.
- Section 4.2's D27 sentence (P2) carries "post hoc" and "groups fixed", as r32 decided.
- Section 6's "rests mostly on one pair" (P6) describes H21b; D27's "not one-pair" is about H27 (r32 concern 213).
- The D26 H27 edge is still unprinted (P23).
- j163-j194: no printed number outside tags. Round 2 matched their `tally.txt` rows to their reports.
- Timeline (P21) and checklist 7 (P22): match.

## Unverified

- D20 and D22 lead values (F18, P20) and the seed-pairs values (P3) were copied from the reports' tables, not
  recomputed.
- The j139 counterexample on the prereg units covers only the 27 j-rows that D26 rescored (j123-j194). Tries
  j71-j122 were never scored on those units, so the 52-try tally there is unknown.
- STATUS's account of the stop (F27) was read; Jerry's own words were not checked.
- Whether items 1-8 fit the page budget was not built or tested (no `tectonic` run here).

## Commands

```bash
cd ~/autoresearch-local/wt/20261219-024252-21930
git log --since=2026-12-14 --name-only --format='' -- results/ research/ | sort -u
git log --reverse --format='%h %ad' --date=format:'%Y-%m-%d %H:%M' -- results/h21/<folder> | head -1   # per folder
git show fb5ad49d -- research/findings.md            # where the "(same report)" drift came from
git log -S'~23:50' --format='%h %ad %s' --date=short -- docs/STATUS.md
grep -o 'results/h2[17]/[A-Za-z0-9_.-]*' docs/mock-paper/neurips/main.tex | sort | uniq -c   # then test -f <dir>/protocol.md
sed -n / grep -n on main.tex, the source reports and docs/STATUS.md
P=/opt/miniconda3/bin/python
$P -c "import json;r=json.load(open('results/h21/h27-three-seed-robust/results.json'));print(r['A']['rows']['m23']['three_minus_h21b'],r['A']['rows']['m23']['two_minus_h21b_67']['interval'])"
$P -c "import json;r=json.load(open('results/h21/h27-three-seed-robust/results.json'));print(r['B']['three_seed']['rows']['B3_infraction'])"
$P -c "import json;r=json.load(open('results/h21/h27-three-seed-robust/results.json'));d=r['C']['decomposition'];print(d['h21b_to_two_seed']['m23']['terms']['F2D_PedestriansOnRoad']/d['h21b_to_two_seed']['m23']['total'],d['h21b_to_three_seed']['m23']['share_of_total']['F2D_PedestriansOnRoad'])"
$P -c "import json;r=json.load(open('results/h27/read3.json'));print(r['ratios'])"
$P -c "import json;r=json.load(open('results/h21/h27-selection-inflation/results.json'));print({k:[round(f['selection_inflation'],3) for f in x] for k,x in r['rows'].items()})"
$P -c "import json;r=json.load(open('results/h21/h27-m15-vs-m23-ci/results.json'));print(r['bootstrap']['0']['rank_averaged']['row'])"      # and h27-m15-vs-m23-refit
$P -c "import json;s=json.load(open('results/h21/h27-pool-size/summary.json'));print(s['a']['rise_34_to_100'],s['b']['h27_minus_lowest_two_seed']['m23'],s['b']['lower']['B3_infraction'])"
$P -c "import json;s=json.load(open('results/h21/pool-size-img/summary.json'));print(s['rise_34_to_100'],s['reading'])"
$P -c "import json;r=json.load(open('results/h21/top10-secondary/top10.json'))['h27']['rows'];print({k:round(v['top10']['ratio'],2) for k,v in r.items()})"
$P -c "import json;t=json.load(open('results/h21/method-search-synthesis-20261214/tally.json'));print(t['counts'])"
$P -c "import json;r=json.load(open('results/h21/pair-collapsed-rescore/results.json'));c=r['pools']['h21b']['cells']['named']['rank_averaged'];print({l:sum(v['vs_m23']['interval'][1]<0 for k,v in c[l]['rows'].items() if k!='m23') for l in ['route','any']})"
$P -c "import json;r=json.load(open('results/h21/pair-collapsed-rescore/results.json'));x=r['pools']['h21b']['cells']['primary']['rank_averaged']['route']['rows'];print(x['j139']['vs_m23'],x['m23']['score'])"
PYTHONPATH=src $P scripts/check_sealed_imports.py
PYTHONPATH=src $P -m pytest -q
```
