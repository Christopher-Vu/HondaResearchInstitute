# Consistency pass round 7: results and audits since round 6, against findings, STATUS, the journal and the mock paper

**No new computation.** This pass read each source below and every place that restates its values:
`research/findings.md`, `docs/STATUS.md`, `docs/JOURNAL.md`, `docs/WHAT_BROKE.md`, the other result reports and
`docs/mock-paper/neurips/main.tex` (at 025cee27, after review r44; the appendices are in the same file). Branch
`lw/20261220-205447-22495`, cut from `origin/main` 025cee27; `git log HEAD..origin/main` was empty, so no merge was
needed. Where a committed `results.json`, `check.json`, `recount.txt`, `run.log` or shard log held a value, it was
recomputed with a one-line Python read (commands at the end); "copied" means read from the report and not
recomputed. Four checks reran or rebuilt existing material and are not new results: the tests of D39, D41 and code
audit r34; an independent recount of D41's 72 miss-count cells from its stored records; the BCa pole bound on D41's
stored cells (which landed after code audit r34 measured the bound); and a scratch build of the mock paper from the
committed source, from the cached TeX bundle only. Nothing was scored, refit or selected.

Edited: `docs/STATUS.md`, four result reports (dated notes only) and one old `docs/JOURNAL.md` line (a factual error,
corrected inline with a date). Not edited: `docs/mock-paper/` (review r45 owns it this round), `docs/paper/`,
`docs/WHAT_BROKE.md`, `gaps/sealed/` and UniAD data.

Scope (`git log --since="2026-12-20 15:40" -- results/ research/ docs/`): D41 `paired-gap-coverage-size` (protocol
6629ece9, code 52e65e20, results 65901274, findings and journal d1e69f84), code audit r34 (bdc0bac4, 089c8ef6), cite
audit r35 (19ca948f), the appendix fact check (acd6f683), review r43 (139a53c2, 81fe670f, a7cb02d0; merged before
round 6 but owned by r43 then), review r44 (012d44bc, 5258932d, a0f6e68b), `docs/STATUS.md`, `research/findings.md`,
the 2026-12-20 `docs/WHAT_BROKE.md` entry from code audit r34, and the `docs/JOURNAL.md` entries from code audit r34
onward. Review r44's corrections to `h27-window-topk/report.md` and `seed-repeat-inflation/report.md` were checked
against their own results files.

## Counts

Over the 46 rows of the table below:

| Verdict | Rows | Where | Fixed |
|---|---:|---|---|
| Match | 34 | | |
| Not rechecked (copied or external) | 3 | rows 25, 27, 38 | |
| Wording or scope wrong | 2 | D41 report (row 7), code audit r34 report (row 18) | dated notes |
| Number wrong, left over from before | 2 | old JOURNAL line (row 29), review r24 report (row 31) | inline correction; dated note |
| Claim wrong ("no other copy") | 1 | review r44 report (row 32) | dated note |
| Stale | 3 | STATUS: no D41, r34, r35, fact check, r43, r44 (row 44); STATUS "Last updated" stamped after its commit (row 45); WHAT_BROKE "all 9,471 stored cells" (row 46) | rows 44-45 updated; row 46 recorded here |
| Wording, not a label error | 1 | findings item 1 heading (row 43) | none |

Edited files: `docs/STATUS.md` (rows 44, 45), `results/h21/paired-gap-coverage-size/report.md` (row 7),
`results/h21/code-audit-20261220-r34.md` (row 18), `results/h21/review-20261220-r44.md` (row 32),
`results/h21/review-20261213-r24.md` (row 31), `docs/JOURNAL.md` (row 29: the 2026-12-13 window-topk entry's "Larger k
raises every row", corrected inline). `research/findings.md` needed no change: its new D41 line matches its source.

Every value that D41, code audit r34, the fact check and reviews r43-r44 state matches its committed source at the
printed precision once rows 7 and 18 are read. No printed value in the mock paper is wrong. **The post hoc count is
39**: Section 6's tag lists 38 folders under `results/h21/` plus `results/h27/fixed-units`, each with a `protocol.md`,
first committed 2026-12-07 to 2026-12-20, and the five printed places (main.tex:641, :1026, :1885, :2104, :2230) all
say 39. D41 has a protocol but is not printed, so it is not counted; if a round prints it, the count becomes 40 (D41
report). `research/findings.md` does not state the count; `docs/STATUS.md`:51 and :56 say 39.

## Table: value, source, restatements, verdict, fix

Line numbers are as of this branch. JOURNAL entries are named by their heading, since this round's entry moves the
lines. "Recomputed" means read from the committed file named in Source.

| # | Value | Source | Every restatement | Verdict | Fix |
|---|---|---|---|---|---|
| 1 | D41 truth m23 −0.6706, m40 −0.1311, B3-behaviour −0.2961; gates 6 axis lists, 9 values, 273 fields (67 s), 200 pair lists, H21b records "passed" | `paired-gap-coverage-size/results.json` `truth`, `gate`, `sizes.*.gate4_records`; `run.log` (recomputed) | D41 report intro, Gates; JOURNAL D41 ("All four gates passed") | match | none |
| 2 | D41 m23 BCa upper misses, rescaled: 11 of 100 at 30 pairs (0.110, Bonferroni [0.041, 0.223]); 14 of 100 at 70 (0.140, [0.060, 0.260]) | `sizes.{0.3,0.7}.summary.refit.rescaled.bca.rows.m23` (recomputed) | report Answer and table; findings:110-111; STATUS:53-54; JOURNAL D41 | match | none |
| 3 | D41 rule: outcome 1, deciding size 70, case 1 rescaled and 3 raw at 70, `clear` false; raw BCa m23 upper 7 of 100 [0.019, 0.171]; spread ratio 0.518 / 0.488 = 1.06 against c = 0.548, favours raw | `size_rule`; `sizes.0.7.summary.refit.{raw.bca,shift}.m23` (recomputed) | report Answer; findings:110-113; STATUS:52-55; JOURNAL D41 ("only 7 of 100 ... 1.06 times") | match | none |
| 4 | D41 refit cells: all 18 rescaled cells (two sizes × 3 methods × 3 rows: coverage, L, U) and m23's raw rows; calibrated cells: rescaled only percentile m40 at 30 (0.950); raw at 70 percentile m23 0.950 and m40 0.990, basic m40 0.900, BCa m40 0.880; raw at 30 all three percentile cells (0.890, 0.990, 0.890) | `summary.refit.*`, `calibrated_cells` (recomputed); independent recount of all 72 cells (both arms, both sizes, rescaled and raw) from the 200 records: 0 mismatches | report tables and text | match | none |
| 5 | D41 50-pair rows: first 100 of D39's sub-pools (e.g. m23 BCa U 13, L 24; raw BCa U 11) and D39's N = 300 (37, 70; raw 29, 53) | `sizes.0.5.first_100.summary.refit`, `sizes.0.5.recorded` (recomputed) | report m23 table | match | none |
| 6 | D41 control: B3-behaviour's basic and BCa upper ends not shown off at 30 and 70 (BCa 4 of 100 at both), `control` "specific to m23"; on D39's first 100 also "specific to m23" (BCa 7 of 100); D39's 300 read "a property of the methods" | `sizes.*.reading.control`; `first_100.reading`; `recorded.reading` (recomputed) | report Answer; findings:113-114; STATUS:55; JOURNAL D41 | match | none |
| 7 | D41 bold claim "No method is calibrated on m23's gap at any size" | `summary.refit.raw.percentile.rows.m23`: 0.950 at 70 pairs, 0.890 at 30, both called calibrated (recomputed) | report Answer, last bullet (whose own text gives the 70-pair raw exception) | **wording**: holds on rescaled ends only | dated note in D41 report |
| 8 | D41 shift table: m23 refit real shift +0.364, +0.161, +0.078; bootstrap +0.092, +0.098, +0.092; spread ratios 1.32, 1.21, 1.06; fixed 1.33, 0.73; z0 means −0.17, −0.18, −0.20; z0 < 0 in 65 and 75 of 100; m40 and B3-behaviour rows; refit spread ratio range 0.93 to 1.33 | `summary.{refit,fixed}.shift`; `records[*].arms.refit.gap.m23.bca_z0` (recomputed) | report "Why the rescaled and raw ends disagree" | match | none |
| 9 | D41 fixed-axes arm: 18 rescaled cells; case 1 at 30 (BCa m23 U 14 rescaled, 14 raw), case 3 at 70 (6, 3); at 70 all three methods calibrated on m23 rescaled and all 9 raw cells calibrated | `summary.fixed.*`, `fixed_axes_reading`, `calibrated_cells.fixed` (recomputed) | report fixed-axes section; JOURNAL D41 ("all three methods are calibrated on m23's gap at 70 pairs") | match | none |
| 10 | D41 routes per sub-pool: 173-180 / 172-180 (30 pairs), 413-419 / 409-418 (70) | `records[*].routes` (recomputed) | report table headings | match | none |
| 11 | D41 undefined draws: 116 per row per arm in 28 of 100 sub-pools, at most 21; H21b 34, three-seed 104; 0 at 70; 0 of 1,200 BCa undefined; the size test's own H21b count 34 | `records[*].arms.*.{gap,h21b,three_seed}.*.undefined_draws`; `summary.*.shift.*.bca_undefined` (recomputed); `interval-calibration-size/report.md`:160 (copied) | report Undefined counts | match | none |
| 12 | D41 compute: gate 69 s wall, 60 s user; 30-pair jobs 14-36 s (mean 22.7, 2,270 s), 70-pair 55-91 s (mean 73.9, 7,391 s), 9,661 process-seconds, about 32 min on five processes; protocol estimate 10,500 s, cap 4 CPU-hours; `results.json` 2.3 MB, `shards/` 1.4 MB | `run.log`; `shards/shard-*.out` (recomputed); `protocol.md`:162-163; `ls -l` 2,379,025 bytes | report Compute; JOURNAL D41 | match (sizes are binary megabytes, as `ls -h` prints; D39's report used decimal) | none |
| 13 | D41 tests 16 passed; D39's 15 still pass | `pytest tests/test_paired_gap_coverage_size.py tests/test_paired_gap_coverage.py` (rerun: 31 passed) | report Gates | match | none |
| 14 | D41 labels and dates: post hoc, descriptive, rescore not a try; protocol 6629ece9 alone (15:50:30 PT) before `run.py` and tests 52e65e20 (15:57:00) before results 65901274 (16:33:03) | `results.json` `label`; `git show --stat` | report :3-4; findings:110 ("post hoc, descriptive, protocol 6629ece9, measured"); STATUS:52; JOURNAL D41 | match | none |
| 15 | D41 and the paper: not printed; printing it adds `paired-gap-coverage-size` (39 to 40) | D41 report "For review round 44"; main.tex at 025cee27 has no D41 | JOURNAL D41; STATUS:56 | match | none |
| 16 | r34 independent BCa: m23 gap [−1.6815, −0.1047] equal to stored; largest difference 5.0e-16 over 7 gap cells, 5.3e-14 over 14 pool cells; 692 of 2,000 draws below the point, 0 equal in all 21 cells; z0 −0.3961, a 0.0354, levels 0.00507 and 0.8960 | `code-audit-20261220-r34/check.json` `gap`, `pools` (recomputed) | r34 report Summary and m23 table; JOURNAL r34 | match | none |
| 17 | r34 order-statistic rule: m23 gap [−1.6914, −0.1043]; far-tail moves three-seed m40 upper 4.27 → 4.55 (+0.28), B3-infraction gap upper 0.893 → 0.951, j09 gap lower −0.724 → −0.757 | `check.json` `*.bca_strict_order_statistic_b_plus_1` (recomputed) | r34 report; JOURNAL r34 ("up to 0.28") | match | none |
| 18 | r34 "every deciding end moves by at most 0.0007" | `check.json` (recomputed): pools' lower ends at most 0.0006; gaps that exclude 0 at most 0.0005; B3-infraction gap lower 0.0007; but for m40's, query-mean's and B3-behaviour's gaps (which include 0) the end nearest 0 moves +0.0033, +0.0022, +0.0009 | r34 report Summary; JOURNAL r34 ("no deciding end by more than 0.0007") | **scope**: true only if a gap that includes 0 has no deciding end except B3-infraction's; no label changes (nearest end 0.044 from its threshold) | dated note in r34 report; JOURNAL not edited (ambiguous, not false) |
| 19 | r34 key-seed noise: m23 gap a 0.0354, 0.0290, 0.0337, upper end −0.1047, −0.1128, −0.1058; m40 a 0.0023, 0.0006, 0.0023 | `check.json` `jackknife_key_seed_sensitivity`, `gap.m40.stored` (recomputed) | r34 report; WHAT_BROKE:11-21; JOURNAL r34 ("0.029 to 0.035") | match | none |
| 20 | r34 floor noise: point-floor SD 0.00020 / 0.00016 (three seeds / H21b), bootstrap SD of the floor 0.0109 / 0.0099; means 0.08427 and 0.08424, 0.09000 and 0.08998 | `check.json` `floor_noise` (recomputed) | r34 report ("0.0002 on both pools", "0.010 to 0.011") | match | none |
| 21 | r34 D39 recount: stored counts reproduce; with c = 0.7143 BCa U 37 → 37, basic U 33 → 33, percentile U 2 → 1, BCa L 70 → 69, basic L 79 → 78; case 1 | `check.json` `d39_m23_recount` (recomputed) | r34 report; JOURNAL r34 ("at most one") | match | none |
| 22 | r34 pole: 9,471 stored BCa cells (50 + 21 + 1,500 + 1,500 + 1,000 + 5,400), largest a (z0 + z) 0.60; 71 cells with levels, largest level difference 2.2e-16 | `code-audit-20261220-r34/stored_cells.json` (recomputed) | r34 report; WHAT_BROKE:11-21; JOURNAL r34 | match | none |
| 23 | r34 tests: 8 passed | `pytest tests/test_code_audit_r34_bca.py` (rerun) | r34 report; JOURNAL r34 | match | none |
| 24 | r35: 39 cited keys, 39 bib entries, the same set | main.tex and refs.bib at 025cee27 (recounted: 39, 39, no difference) | r35 report Summary; JOURNAL r35 | match | none |
| 25 | r35 record checks (arXiv 27 + 1 = 28 ids, 22 DOIs, 18 OpenAlex titles, PMLR, JAIR, NeurIPS, ICLR, Wikidata); 0 field errors; no published versions | external records | r35 report; JOURNAL r35 ("28 ids", "all 22 DOIs") | not rechecked (external, not re-fetched); internal counts match | none |
| 26 | r35 F1 and O1-O3 | refs.bib at 025cee27: `{I}nterpreting`, `{Spotlight}`, `{End2End}`, `pages = {87191--87214}` | r44 report 271-272; JOURNAL r44 | match | none |
| 27 | r35 build at 1a0898c0: 24 pages, references pp. 9-12 | r35's own build | r35 report; JOURNAL r35 | not rechecked at 1a0898c0 (row 39 checks the current build) | none |
| 28 | Fact check totals: 474 claims, 470 S, 3 W, 1 U (`recount.py` 446 S and 3 W over 449; report-quoted table 24 S and 1 U over 25) | `factcheck-mock-appendices-20261220/recount.txt` tail; report table (recounted) | fact check report line 1; JOURNAL fact check; r44 report | match | none |
| 29 | W1: B3-infraction's two-seed ratio 1.8861 at k 10, 1.8803 at k 15, both windows; every other row rises at each step in both windows; on the three-seed pool every row rises; floors 0.086, 0.098, 0.105 | `h27-window-topk/results.json` `pools.{two,three}.cells.*.rows.*.ratio` (recomputed) | fact check W1; r44 report 267; JOURNAL r44 and fact check; main.tex:1408 (r44 tag) and :1419 ("every ratio but the infraction log's at 15"); `h27-window-topk/report.md`:33-39 (r44's correction); **JOURNAL 2026-12-13 window-topk entry ("Larger k raises every row")**; main.tex:1407 (r25 tag, "k raises every row's ratio") | match, except the old JOURNAL line (**number wrong**) and the r25 tag (stale comment) | JOURNAL line corrected inline with a date; r25 tag listed for round 46 |
| 30 | W2: B3-behaviour H27 pair ratio 1.2247 (so 1.22), dev pool 1.1158; table (b) cell 0.167, 1.22 [0.69, 1.35] | `seed-repeat-inflation/seed-repeat.json` `pools.{h27,h21b}.scoring.pair.rows.B3_behaviour.ratio` (recomputed) | fact check W2; r44 report 268; JOURNAL r44 and fact check; main.tex:1681 (tag), :1687 ("1.12 to 1.22"); `seed-repeat-inflation/report.md`:32-37, :103 (r44's correction); `review-20261211-r19.md`:59 ("1.116 to 1.225", three decimals) | match | none |
| 31 | Same value in review r24's spot-check table: "1.12 to 1.23 ... match (rechecked)" | row 30 | `results/h21/review-20261213-r24.md`:154 | **number wrong** (copied the source report's old slip) | dated note after the table, which also notes the "within 0.02" row |
| 32 | r44: "A grep of `*.md` and `*.tex` found no other copy of '1.12 to 1.23'" | row 31 | r44 report concern 268 | **claim wrong** (r24's copy was missed) | dated note in r44 report |
| 33 | W3: j09 1.6152 − 1.5950 (no24) = 0.0202; behaviour 1.1861 − 1.1742 (no25) = 0.0119; ranges 1.60 to 1.77 and 1.17 to 1.51 | `results/h27/read.json` `ratios`; `docs/research/experiments/h27-fresh-seeds/in-sample-reference.json` `pools.no2*.ratios` (recomputed) | fact check W3; r44 report 269; JOURNAL r44; main.tex:1484, :1487-1489 ("within about 0.02") | match | none |
| 34 | U1: the per-seed split is post hoc | `per-seed-floor/report.md`:3 | main.tex:1708 ("Split by seed (post hoc)"); r44 report 270; JOURNAL r44 | match | none |
| 35 | Fact check sums: 42 final intervals; post hoc count 39 (38 + `results/h27/fixed-units`, first committed 2026-12-07 to 2026-12-20); 325 tries | Section 6 tag (main.tex:1017) recounted: 38 names, no duplicates, `protocol.md` in each, first-commit dates 2026-12-07 to 2026-12-20; `results/h27/fixed-units/protocol.md` (2026-12-11) | fact check report; JOURNAL fact check; main.tex:641, :1026, :1885, :2104, :2230; STATUS:51 | match | none |
| 36 | r43: UniAD per-unit caption 0.11 and 0.03 against behaviour's 0.04 and 0.02; two-unit means 0.077 and 0.029 | `chance-floor/report.md`:245-262 (copied from a result report; no UniAD file read) | r43 report 253; JOURNAL r43; abstract main.tex:87-88 ("mostly from one unit"); tag :83 | match | none |
| 37 | r43 264: D39 B3-behaviour upper misses on rescaled ends 8, 18, 22 of 300; on raw ends basic 15, BCa 16; m40 rescaled coverage 0.907 (272), 0.650 (195), 0.630 (189) | `paired-gap-coverage/results.json` `summary.refit.{rescaled,raw}.*.rows.{m40,B3_behaviour}` (recomputed) | r43 report; main.tex:1543 (tag); JOURNAL r43 | match. The tag's "a property of the interval methods ... not of m23" is D39's N = 300 reading; D41 reads "specific to m23" at 30 and 70 pairs and on D39's first 100 (row 6) | none (comment; listed for round 46) |
| 38 | r43 build: 24 pages, references on page 9, every page's line count unchanged | r43's builds | r43 report; JOURNAL r43 | not rechecked at r43's commit; r44's base build (6b228722, which holds r43's text) reproduces r43's "Now" column (copied) | none |
| 39 | r44 build: 24 pages; nonblank lines per page 44 52 54 55 50 55 53 56 52 50 50 53 51 56 55 54 57 56 51 58 56 50 54 48; References on page 9, Appendix A on 12, Timeline on 21; 0 undefined, 0 overfull, 4 underfull; 0 `??` | scratch build of main.tex at 025cee27 (`tectonic --only-cached`); its `pdftotext -layout` text equals the committed `mock-paper-neurips.pdf`'s | r44 report Build gate; JOURNAL r44 ("Only page 11 ... gains a line": 49 → 50) | match; the committed PDF is current | none |
| 40 | r44 line references: superseded comments at :639, :745, :1544 and the r42 lines that supersede them at :640, :756, :1545; carried tag at :1909 cites VARIANTS.md:942-943, now :953-954 | main.tex and `docs/research/experiments/f2d-dev-simlingo/VARIANTS.md` at 025cee27 | r44 report 273, Standing checks, Open items; JOURNAL r44 | match | none |
| 41 | r44 266: m23's paired interval +0.67 [−0.21, 1.38] | `h27-three-seed-robust/results.json` `A.rows.m23.three_minus_h21b` 0.6706 [−0.2124, 1.3848] (recomputed) | main.tex:744, :993, :1541; r44 report; r43 report 260 | match | none |
| 42 | findings D41 line | rows 2, 3, 6, 14 | findings:110-114 | match | none |
| 43 | findings item 1 heading "Captions beat behaviour everywhere (pre-registered, blind on UniAD)" | r43 255 renamed the paper's Section 4.1 heading to "on the blind model"; r41 had called the old heading "not false" | findings:9 | wording, not a label error: the body gives each model's interval and says only UniAD is blind | none (owner's call) |
| 44 | STATUS covers D41, code audit r34, cite audit r35, the fact check and reviews r43-r44 | rows 1-41 | STATUS 2026-12-20 paragraph (had none of them) | **stale** | added (STATUS:52-60) |
| 45 | STATUS "Last updated: 2026-12-20 PT 16:10" (round 6) | round 6's commit be8f2b4a is 15:59:23 PT, 11 minutes before the stamped time | STATUS:9 | **stale** (stamp later than its own commit) | updated |
| 46 | WHAT_BROKE r34 entry: "the largest a (z0 + z) over all 9,471 stored BCa cells ... is 0.60" | rows 19, 22; D41's 3,600 stored BCa cells (landed after r34) read here: largest a (z0 + z) 0.60 | WHAT_BROKE:11-21 | match for its scope; "all" is now 13,071 cells, still at most 0.60 | none (WHAT_BROKE not in this round's edit scope; recorded here) |

## Mock paper (`docs/mock-paper/neurips/main.tex` at 025cee27; not edited; for review round 46)

No printed value is wrong. Checked: rows 15, 24, 26, 29-37, 39-41, the five printed post hoc counts, and the
abstract (:84-105) and Section 6 (:986-993) sentences that r43 and r44 edited. Items for round 46, none a wrong
printed value:

1. **main.tex:1407, stale source comment.** The r25 tag still says "k raises every row's ratio"; the r44 tag on the
   next line (:1408) corrects it (B3-infraction 1.8861 → 1.8803 from k 10 to 15 on the two-seed pool). Mark it
   "[superseded in part by the r44 line below]", as r44 did for three other comments.
2. **main.tex:744 and :1542, D39 sentences ("post hoc on half pools its lower end sits too high and no method is
   calibrated"; "a post hoc coverage test on 50-pair sub-pools finds too high (37 misses in 300, against about 8)").**
   Both stay true for D39. D41 (row 2-7) adds: the call holds at 30 and 70 pairs on rescaled ends (11 and 14 misses of
   100, in the paper's flipped sign the lower end), not on raw ends at 70 pairs (7 of 100), which the measured spread
   ratio (1.06) favours; and on raw ends m23's percentile interval is calibrated at 30 and 70 pairs. Printing any of
   this makes D41 a printed post hoc check: add `paired-gap-coverage-size` to the tag at :1017 and the Timeline, and
   change 39 to 40 at :641, :1026, :1885, :2104 and :2230.
3. **main.tex:1543, r43's decision comment.** "so the miss is a property of the interval methods on this pair of
   pools, not of m23" is D39's 300-sub-pool reading. On D39's first 100 sub-pools and at 30 and 70 pairs (D41) the
   control does not repeat the miss, so D41 reads "specific to m23". Comment only; a round may add "(D39, N = 300;
   D41 reads specific to m23)".

## Journal and WHAT_BROKE

Every number in the 2026-12-20 entries from code audit r34 onward matches its source (rows 1-3, 6, 9, 12, 16-17,
19, 21-24, 28-30, 33-37, 39-41), with one scope point: r34's "no deciding end by more than 0.0007" (row 18), left as
written because it is ambiguous rather than false; the r34 report carries the note. One older entry had a factual
error: the 2026-12-13 window-topk entry said "Larger k raises every row" (row 29); it now carries an inline dated
correction, the only change to an old entry. The WHAT_BROKE r34 entry matches; its "all 9,471 stored cells" predates
D41, whose cells also stay at or below 0.60 (row 46).

## Unverified

- Cite audit r35's external record checks (row 25) were not re-fetched, and its build at 1a0898c0 (row 27) and
  review r43's builds (row 38) were not rebuilt at their own commits. The current build (row 39) was.
- The chance-floor per-unit scores (row 36) were copied from `chance-floor/report.md`, which is built from UniAD
  counts this round did not open.
- D41's "Recount" script is not committed; its "0 mismatches over 72 cells" is matched by this round's own recount
  from the stored records (row 4), not by rerunning that script.

## Commands

```bash
cd ~/autoresearch-local/wt/20261220-205447-22495
git fetch -q origin; git log --oneline HEAD..origin/main          # empty: not behind
git log --since="2026-12-20 15:40" --format='%h %ad %s' --date=iso -- results/ research/ docs/
git log --graph --format='%h %ad %s' --date=format:%H:%M:%S -40
git diff f457223e..HEAD --stat -- docs/ research/ results/; git diff f457223e..HEAD -- research/findings.md docs/WHAT_BROKE.md
git show --stat 6629ece9 52e65e20; git show 5258932d
P=/opt/miniconda3/bin/python; export PYTHONPATH=src; D=results/h21/paired-gap-coverage-size
$P -c "import json;r=json.load(open('$D/results.json'));[print(sz,a,e,m,{k:(x['coverage']['share'],x['below'],x['above']) for k,x in r['sizes'][sz]['summary'][a][e][m]['rows'].items()}) for sz in ['0.3','0.7'] for a in ['refit','fixed'] for e in ['rescaled','raw'] for m in ['percentile','basic','bca']]"
$P -c "import json;r=json.load(open('$D/results.json'));[print(sz,a,m,v) for sz in ['0.3','0.7'] for a in ['refit','fixed'] for m,v in r['sizes'][sz]['summary'][a]['shift'].items()];print(r['size_rule'],r['gate'])"
$P -c "import json;r=json.load(open('$D/results.json'));[print(sz,{k:v for k,v in r['sizes'][sz][x].items() if k!='calls'}) for sz in ['0.3','0.7'] for x in ['reading','fixed_axes_reading']];print(r['sizes']['0.5']['first_100']['summary']['refit']['rescaled']['bca']['rows']['B3_behaviour'])"
$P -c "import json;r=json.load(open('$D/results.json'));R=r['sizes']['0.3']['records'];print(min(x['routes']['h21b'] for x in R),max(x['routes']['h21b'] for x in R),sum(x['arms']['refit']['gap']['m23']['bca_z0']<0 for x in R),sum(x['arms']['refit']['gap']['m23']['undefined_draws'] for x in R))"   # and the same for 0.7
$P -c "<recount: for each size, arm, end type, method and row, count truth below / above / inside the stored (and rescaled) interval of every record; compare with summary>"   # 72 cells, 0 mismatches
$P -c "<BCa pole: max over D41 records of bca_acceleration * (bca_z0 + z), z = ndtri(0.025), ndtri(0.975)>"   # 3,600 cells, 0.60
$P -c "import re,glob;t={'0.3':[],'0.7':[]};[t[m.group(1)].append(int(m.group(2))) for f in glob.glob('$D/shards/shard-*.out') for m in re.finditer(r'f (0\.\d) sub-pool \d+ done \(\d+, (\d+) s\)',open(f).read())];print({k:(len(v),sum(v),min(v),max(v),sum(v)/len(v)) for k,v in t.items()})"
cat $D/run.log; ls -l $D/results.json; du -sh $D/shards
$P -c "import json;c=json.load(open('results/h21/code-audit-20261220-r34/check.json'));print(c['gap']['m23'],c['jackknife_key_seed_sensitivity'],c['floor_noise'],c['d39_m23_recount'])"
$P -c "<r34: per cell, max |stored - independent| over percentile, basic and BCa; BCa end moves under the (B + 1)alpha rule>"
cat results/h21/code-audit-20261220-r34/stored_cells.json
$P -c "import json;w=json.load(open('results/h21/h27-window-topk/results.json'))['pools'];[print(p,W,row,[w[p]['cells'][f'{W}_k{k}']['rows'][row]['ratio'] for k in (5,10,15)]) for p in w for W in ('W20','W50') for row in w[p]['cells'][W+'_k5']['rows']]"
$P -c "import json;s=json.load(open('results/h21/seed-repeat-inflation/seed-repeat.json'))['pools'];print(s['h27']['scoring']['pair']['rows']['B3_behaviour']['ratio'],s['h21b']['scoring']['pair']['rows']['B3_behaviour']['ratio'])"
$P -c "import json;i=json.load(open('docs/research/experiments/h27-fresh-seeds/in-sample-reference.json'))['pools'];r=json.load(open('results/h27/read.json'))['ratios'];print({row:(r[row],{p:i[p]['ratios'][row] for p in i}) for row in ['j09','B3_behaviour']})"
$P -c "import json;r=json.load(open('results/h21/paired-gap-coverage/results.json'))['summary']['refit'];print({(e,m):{k:(x['coverage']['hits'],x['below'],x['above']) for k,x in r[e][m]['rows'].items()} for e in ['rescaled','raw'] for m in ['percentile','basic','bca']})"
$P -c "import json;print(json.load(open('results/h21/h27-three-seed-robust/results.json'))['A']['rows']['m23']['three_minus_h21b'])"
tail -8 results/h21/factcheck-mock-appendices-20261220/recount.txt
grep -v '^\s*%' docs/mock-paper/neurips/main.tex | grep -o '\\cite[pt]*\*\?{[^}]*}' | ... | sort -u   # 39; refs.bib keys 39; identical
sed -n 1017p docs/mock-paper/neurips/main.tex | grep -o 'results/h21/{[^}]*}'   # 38 names; test -f <dir>/protocol.md; git log --diff-filter=A for first-commit dates
grep -vn '^\s*%' docs/mock-paper/neurips/main.tex | grep -E "\b39\b"           # :641, :1026, :1885, :2104, :2230
grep -rn -E "1\.12 to 1\.23|1\.225|0\.167, 1\.23" results docs research --include='*.md' --include='*.tex'
grep -rn -i "raises every row|raise every row" --include='*.md' --include='*.tex' docs research results
cp -R docs/mock-paper $TMPDIR/mp/; (cd $TMPDIR/mp/mock-paper/neurips && tectonic -X compile --only-cached main.tex --keep-logs --outdir $TMPDIR/mp/out)
pdfinfo $TMPDIR/mp/out/main.pdf; pdftotext -layout (scratch and committed PDF); cmp   # identical; per-page nonblank line counts
$P -m pytest -q tests/test_paired_gap_coverage_size.py tests/test_paired_gap_coverage.py   # 31 passed
$P -m pytest -q tests/test_code_audit_r34_bca.py                                          # 8 passed
$P scripts/check_sealed_imports.py
```
