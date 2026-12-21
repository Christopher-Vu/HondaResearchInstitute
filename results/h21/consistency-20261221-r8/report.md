# Consistency pass round 8: results and audits since round 7, against findings, STATUS, the journal and the mock paper

**No new computation.** This pass read each source below and every place that restates its values:
`research/findings.md`, `docs/STATUS.md`, `docs/JOURNAL.md`, `docs/WHAT_BROKE.md`, the other result reports and
`docs/mock-paper/neurips/main.tex` (at 6b83acfd, which holds review r45's text; the appendices are in the same file).
Branch `lw/20261221-015711-1411`, cut from `main` at 6b83acfd; that worker stopped at a usage limit, and worker
20261221-065750-4950 finished the pass on `lw/20261221-065750-4950` (it re-read the key values of rows 2, 3, 7, 13,
20 and 30, added row 43, and confirmed that `main` had no newer commit under `results/`, `research/` or `docs/`). Where a committed `results.json`, `records.json`,
`recompute.json`, `h27_read.json`, `recount.txt`, `gate.log` or shard log held a value, it was recomputed with a
one-line Python read (commands at the end). "Copied" means read from the report and not recomputed. Five checks
reran or recounted existing material and are not new results: the tests of D42, D39 and code audit r35; an
independent recount of D42's 18 cells from its 200 stored records; the BCa pole bound on D42's stored cells; a
citation recount of main.tex; and a scratch build of the mock paper from the committed source, from the cached TeX
bundle only. Nothing was scored, refit or selected.

Edited: `docs/STATUS.md` (rows 16, 39-41), `research/findings.md` (row 20), dated notes in the D42 report (rows 7,
12, 13), the code audit r35 report (rows 27, 30) and the body fact check report (rows 35, 36) and the D40 report (row 43), and one
new `docs/WHAT_BROKE.md` entry (row 13). Not edited: `docs/mock-paper/` (review r46 owns it this round), `docs/paper/`,
old `docs/JOURNAL.md` and `docs/WHAT_BROKE.md` entries, `gaps/sealed/` and UniAD data.

Scope (`git log --since="2026-12-20 20:50" -- results/ research/ docs/`, less round 7's own commits a925b173 and
7d091d58): D42 `paired-gap-double-bootstrap` (protocol 201f1bad, code bddad4a2, results b9631eda, report 1d464d00,
findings and journal 207349ef), review r45 (3a5f83e8, c02285d2), cite audit r36 (a91309d2), code audit r35
(a41db2b2), the body fact check (4b9c9a60), `docs/STATUS.md`, `research/findings.md`, the 2026-12-20
`docs/WHAT_BROKE.md` entry from code audit r35, and the `docs/JOURNAL.md` entries from cite audit r36 to D42.

## Counts

Over the 43 rows of the table below:

| Verdict | Rows | Where | Fixed |
|---|---:|---|---|
| Match | 27 | | |
| Not rechecked (copied or external) | 3 | rows 23, 34, 37 | |
| Label or scope wrong | 3 | D42 report "+0.161 is D39's" (row 7); findings and STATUS "no method is calibrated on the gap" (rows 20, 41) | dated note; findings corrected; STATUS qualified |
| Number or wording wrong | 2 | r35 compute times (row 30); r35 and WHAT_BROKE "four" calls (row 27) | dated notes in r35 report |
| Stale | 7 | D42's round-46 section (row 12); fact check line numbers and count (rows 35-36); STATUS count, top lines and stamp (rows 16, 39, 40); D40 report's "the count is 39" (row 43) | dated notes; STATUS updated |
| New finding, effect not measured | 1 | D42 seed streams overlap (row 13) | WHAT_BROKE entry; note in D42 report |

**The post hoc count is 40.** Section 6's tag (main.tex:1019) lists 39 folders under `results/h21/` plus
`results/h27/fixed-units`, each with a `protocol.md`, first committed 2026-12-07 to 2026-12-20. The five printed
places (main.tex:642, :1029, :1890, :2110, :2237) all say 40. D42 has a protocol but is not printed, so it is not
counted; printing it makes 41. `research/findings.md` does not state the count. `docs/STATUS.md` said 39 at :9, :51
and :56; it now says 40. The one other present-tense "39" outside the paper, a dated note in the D40 report
(`test-pool-local-checks/report.md`:89), now carries a note that the count is 40. Older review and consistency
reports state the count of their own day and were left as written.

Every value that D42, review r45, cite audit r36, code audit r35 and the body fact check state matches its committed
source at the printed precision, except rows 7, 27 and 30. No printed value in the mock paper is newly wrong. The body
fact check's four W and one U are still unapplied at 6b83acfd (r45 ran beside it), and they are listed again below.

## Table: value, source, restatements, verdict, fix

Line numbers are as of this branch. JOURNAL entries are named by their heading. "Recomputed" means read from the
committed file named in Source.

| # | Value | Source | Every restatement | Verdict | Fix |
|---|---|---|---|---|---|
| 1 | D42 truth m23 −0.6706, m40 −0.1311, B3-behaviour −0.2961; gates 12 axis lists, 9 values, 108 fields (89 s), identity points +0.0073, +0.0062, +0.0050; 200 pools, 54 to 73 distinct pairs, mean 63.2; outer pool indices 0 to 199 | `paired-gap-double-bootstrap/results.json` `gate`, `truth`, `records[*].{j,distinct_pairs}` (recomputed); `gate.log` | D42 report intro, Gates; both JOURNAL D42 entries ("All five gates passed") | match | none |
| 2 | D42 m23, refit, raw: L 30, 43, 36; U 4, 9, 12; coverage 0.830 [0.745, 0.896], 0.740 [0.646, 0.821], 0.760 [0.667, 0.838]; BCa U 0.060 Bonferroni [0.023, 0.122], 95% [0.031, 0.102]; the call needs 13 (Clopper-Pearson lower end 0.0233 at 12, 0.0264 at 13) | `summary.refit.raw.*.rows.m23` (recomputed); `scipy.stats.beta` at the stored level 0.99444 | report Answer, both m23 tables, Monte Carlo error; findings:117-122; STATUS:33-45 (new); both JOURNAL D42 entries | match | none |
| 3 | D42 case 3 (raw and "rescaled", which equal raw); control "a property of the interval methods on this pair of pools"; B3-behaviour U 0, 6, 6 and L 37, 70, 59 | `reading`; `summary.refit.raw.*.rows.B3_behaviour` (recomputed) | report Answer; findings:120 ("case 3"; the control is not restated there or in STATUS) | match | none |
| 4 | D42 all 18 cells: every refit cell under-covers (0.62 to 0.89, each Bonferroni upper end below 0.95) and has an end called; m40 percentile U 18, basic L 16 U 28, BCa L 18 U 29; fixed arm m23 0.950, 0.910, 0.905 (L 8, 11, 9; U 2, 7, 10), percentile calibrated in all rows, basic and BCa fail on m40 only; 0 undefined | `summary.*` (recomputed); independent recount of all 18 cells from the 200 stored intervals and the truth: 0 mismatches | report tables; findings:122 ("with stored axes held fixed all three methods are calibrated"); JOURNAL D42 entries | match | none |
| 5 | D42 shift table: m23 refit +0.162, +0.044, 0.504 / 0.387 = 1.30, z0 −0.12, levels 0.000 and 0.948; m23 fixed +0.086, +0.047, 0.94, −0.14, 0.018, 0.893; m40 and B3-behaviour rows | `summary.*.shift` (recomputed) | report "Why the refit arm under-covers"; JOURNAL D42 finished ("1.30 times", "0.16 above", "the ratio is 0.94") | match | none |
| 6 | D42 z0 below 0 in 124 of 200; D34's −0.40; D41's −0.17 to −0.20 | `records[*].arms.refit.gap.m23.bca_z0` (recomputed); r34 `check.json` −0.3961 and D41 shifts (round 7 rows 8, 16) | report | match | none |
| 7 | D42 "m23's real shift at 100 pairs (+0.162) equals D39's at 50 pairs (+0.161, recorded)" | D41 `sizes.0.5.first_100.real_mean` 0.1609 (D39's first 100 sub-pools); D39 `summary.refit.shift.m23.real_mean` 0.1832 (N = 300, D39 report:91) | D42 report:131 | **label wrong**: +0.161 is D39's first 100 sub-pools, not D39; the report's own 50-pair trend row uses D39's 300 | dated note (D42 report:135); the falling pattern still holds with +0.183 |
| 8 | D42 trend table: m23 miss rates at 30, 50, 70 pairs and their calls | D41 `sizes.{0.3,0.7}.summary.refit`, `reading.calls`; D39 `summary.refit`, `reading.calls` (recomputed) | report trend table and bullets | match. D39's 50-pair raw percentile U 0.000 is called "too wide", unbolded because bold marks only too high or too low | none |
| 9 | D42 compute: gate 99 s wall, 95 s user+sys; 30 to 108 s per outer pool; 1,951 to 2,099 s per shard; 9,626 process-seconds in shards, about 9,720 in all, 2.7 CPU-hours, about 37 minutes; `results.json` 2.1 MB (2,208,825 bytes), `shards/` 1.4 MB; estimate 10,400 s, cap 4 CPU-hours | `gate.log`; `shards/shard-*.out` (recomputed); `ls -l`; `du`; `protocol.md` | report Compute | match | none |
| 10 | D42 tests 12 passed; D39's 15 still pass | `pytest` (rerun: 12, 15) | report Gates | match | none |
| 11 | D42 labels and dates: post hoc, descriptive, rescore not a try; protocol 201f1bad alone (21:02:07 PT) before `run.py` and tests bddad4a2 (21:05:06) before results b9631eda (21:42:23); report 1d464d00 (21:56:23) | `results.json` `label`; `git show --stat` | report :3-5; findings:117 ("post hoc, descriptive, protocol 201f1bad, measured"); STATUS:34; JOURNAL D42 | match | none |
| 12 | D42 "For review round 46": "prints D39, not D41 or D42"; quotes the old main.tex:744 and :1542 text; "(D41 is not yet printed either)" | main.tex at 3a5f83e8 (r45, 21:06 PT, 50 minutes before the report) | D42 report:187-218; JOURNAL D42 finished ("about lines 744, 1542 and 1588") | **stale on landing**: written on a base before r45 | dated note with the current sentences (main.tex:745, :1544, :1592); the JOURNAL line describes the report correctly and is left |
| 13 | D42 seed streams: outer pool j's inner pair counts `default_rng((20261220, j))` and its outer-point floor `default_rng((20261220, j, 0))` are one stream (numpy's trailing-zero rule, r35); for j = 0 so are the outer slots `default_rng(20261220)` | `run.py`:65, :112, :114; a two-line numpy check (identical draws) | D42 protocol:51 ("New seeds, separate from D39's and D41's streams", which holds across tests) | **new finding**, follows the protocol; effect not measured | `docs/WHAT_BROKE.md` 2026-12-21 entry; note in D42 Limits; for the next code audit |
| 14 | r45 D41 table: BCa U rescaled 11 [0.041, 0.223], 37 [0.076, 0.185], 14 [0.060, 0.260]; raw 9 [0.029, 0.198], 29 [0.055, 0.153], 7 [0.019, 0.171]; rescaled coverage 0.77, 0.59, 0.62 / 0.82, 0.63, 0.64 / 0.73, 0.64, 0.70; raw percentile 0.89 [0.777, 0.959], 0.93 [0.879, 0.964], 0.95 [0.857, 0.990]; raw basic and BCa 0.66, 0.66 / 0.74, 0.73 / 0.87 [0.752, 0.946], 0.83 | D41 `sizes.*.summary.refit`; D39 `summary.refit` (recomputed) | r45 report table and bullets; JOURNAL r45; main.tex:745, :1544 | match | none |
| 15 | r45 spread ratio 0.518 / 0.488 = 1.062; refit range 0.93 to 1.33; control BCa U 4 of 100 at both sizes | D41 `sizes.*.summary.refit.shift` (recomputed: 0.926 to 1.333); `…rows.B3_behaviour.above` | r45 report (the range was copied there) | match | none |
| 16 | Post hoc count 40: 39 folder names (no duplicates, each with `protocol.md`, first committed 2026-12-07 to 2026-12-20) plus `results/h27/fixed-units`; printed 40 in five places | main.tex:1019 tag (recounted); `test -f`; `git log --diff-filter=A` | main.tex:642, :1029, :1890, :2110, :2237; r45 report; JOURNAL r45; **STATUS:9, :51, :56 (39)** | paper match; **STATUS stale** | STATUS:9 replaced; :67-68 and :72-74 now say 40 (the history kept) |
| 17 | r45 VARIANTS tag refs :953-954 ("B3-behaviour 0.219 ... m23 0.372, delta +0.153 [−0.064, +0.463]") and :620 ("+0.183 [−0.035, +0.513]") | `VARIANTS.md` at 6b83acfd | main.tex tag; r45 report | match | none |
| 18 | r45 build: 24 pages; nonblank lines per page 44 52 54 55 50 55 53 56 52 50 50 53 51 56 55 54 57 56 51 58 56 50 54 48; References 9, Appendix A 12, Timeline 21; 0 undefined, 0 overfull, 4 underfull; 0 `??` | scratch build at 6b83acfd (`tectonic --only-cached`); its `pdftotext -layout` text equals the committed PDF's | r45 report Build gate; JOURNAL r45 | match; the committed PDF is current | none |
| 19 | r45 "unrescaled, the percentile interval is calibrated at 30, 50 and 70 pairs" (two-sided 0.89, 0.93, 0.95) | D39 and D41 two-sided calls (recomputed). D42's rule (both ends not shown off) would not call 30 or 50 calibrated: the raw percentile lower end is called too high there (11 of 100, 21 of 300) | r45 report; JOURNAL r45; main.tex:1544 | match under D39's and D41's rule | none; the two rules are listed for round 47 (item 3) |
| 20 | findings D39 line "(no method is calibrated on the gap)" | D39 raw percentile 0.930 [0.879, 0.964], calibrated (D39 report:79) | findings:108-110 | **scope**: true on rescaled ends only, the claim r45 fixed in the paper (concern 274) | findings corrected with a date |
| 21 | r36: 40 citation commands, 47 key uses, 39 distinct keys, equal to `refs.bib`'s 39; 47 S, 0 P, 0 U, 0 W | main.tex at 012d44bc and 6b83acfd (recounted: 40, 47, 39, no difference from `refs.bib`); r36 table (recounted: 47 rows, all S) | r36 Counts; JOURNAL r36 ("47 of 47") | match | none |
| 22 | r36 evidence split 39 + 4 + 4 = 47; 7 attributed claims, all S | r36 tables (recounted) | r36 Counts; JOURNAL r36 | match (internal arithmetic) | none |
| 23 | r36 source reads (30 arXiv abstracts, 8 HTML full texts, 5 OpenAlex, 1 Crossref) | external records | r36; JOURNAL r36 | not rechecked (external, not re-fetched) | none |
| 24 | r35 recount: 30 pairs 5.8e-14, BCa U 3 / 3 rescaled, 2 / 2 raw; 70 pairs 3.6e-15, 2 / 2 and 2 / 2; 0 side disagreements; strict z0 the same | `code-audit-20261220-r35/recompute.json` `sizes.*` (recomputed) | r35 Summary and table; JOURNAL r35 ("to 6e-14") | match | none |
| 25 | r35 records: 36 refit cells, 0 mismatches; all 200 pair lists equal the formula; exact-mean factor 0.8510 and 0.5517; with it m23 BCa U 10 at 30 and 14 at 70; D39's first 100: 13 rescaled, 11 raw | `records.json` (recomputed) | r35 Summary, (a); JOURNAL r35 | match. "9 counts move by one" over 18 cells is not stored (copied) | none |
| 26 | r35 (c): 3 intervals that miss their own point, all at 30 pairs; BCa upper below percentile upper in 71 of 100 at 70, mean z0 −0.196; 7 raw misses plus 7 in the band make 14; spread 1.0620, RMS ratio 1.069; shifts +0.0785 and +0.0922 | `records.json` `size_*` (recomputed); m40, sub-pool 83 and z0 +2.0 copied | r35 (c) | match | none |
| 27 | r35 "four secondary raw-end calls sit one count from their bar" | `records.json` `subpool0.flips_if_different`: four flips of three calls (m40 BCa two-sided at 70 flips on either side) | r35 Summary; WHAT_BROKE 2026-12-20 ("Four ... (m23 basic upper at 30, m23 basic lower at 70, m40 BCa two-sided at 70)") | **wording**: four flips, three calls | dated note in r35 report; old WHAT_BROKE entry not edited |
| 28 | r35 WHAT_BROKE: m23 BCa U rescaled 11 or 12 and 14 or 15, raw 9 or 10 and 7 or 8 | D41 stored 11, 14, 9, 7; sub-pool 0 not a miss (`records.json`) | WHAT_BROKE 2026-12-20 | match | none |
| 29 | r35 (d): 589 routes (199, 194, 196), 188 failing (61, 65, 62), 100 clusters (99 with three seeds, 1 with one), floor 0.084383, 7 ratios identical (m23 2.7779), largest difference 1.2e-16; H21b in-sample m23 2.1073, m40 1.8640, B3-infraction 2.3761, B3-behaviour 1.4751 | `h27_read.json` (recomputed) | r35 (d); JOURNAL r35 | match | none |
| 30 | r35 compute "30-pair sub-pools 19 to 33 s, 70-pair 57 to 78 s, about 0.6 CPU-hours" | `recompute/shard-*.out` and `recompute.json` `sizes.*.seconds`: 18 to 33 s and 49 to 78 s; 2,119 s in all | r35 report:149 | **number wrong** (both minimums) | dated note in r35 report |
| 31 | r35 tests 12 passed; undefined m23 gap draws 116 at 30 (28 sub-pools, at most 21), 0 at 70 | `pytest` (rerun: 12); `records.json` | r35; JOURNAL r35 | match | none |
| 32 | Body fact check totals: 253 claims, 248 S, 4 W, 1 U; 215 recomputed and 38 quoted | `recount.txt`:257; report "Every claim" table (recounted: 253 rows, 248 / 4 / 1) and quoted-claims table (38 rows) | report line 1; JOURNAL fact check | match | none |
| 33 | Fact check sums and cross-checks (42 intervals, 16-cell family, 510 and 405 drives, 821 infractions, 52 tries) | recomputed by `recount.py` and listed in its report | fact check report | match (their arithmetic re-added here) | none |
| 34 | W: caption retention 0.9286, so "93% or more" fails by a hair | `results/h21/chance-floor/chance.json` (holds UniAD scores; not opened this round) | fact check; findings item 2 "caption 93%" (whole percent, consistent) | not rechecked (copied) | none |
| 35 | Fact check line numbers 102, 177, 647, 985 (W) and 758 (U, "Rescored with other window lengths") | main.tex at 6b83acfd: 102, 177, 648, 987; 760 now reads "With other window lengths" (r45 cut "Rescored"), still unlabelled | fact check report table | **stale** after r45 | dated note in fact check report |
| 36 | Fact check "Post hoc count. 39 holds ... if r46 prints it, 39 becomes 40" | row 16 | fact check report | **stale** (r45 printed D41 in parallel) | same dated note |
| 37 | Fact check: 252 tag paths, all present but `garage-town12.txt` (Savio) | copied | fact check; JOURNAL fact check | not rechecked | none |
| 38 | Fact check tag drift: VARIANTS.md :1415 and later line tags, :718, STATUS :413 and :442 | main.tex at 6b83acfd: 16 tags still cite `VARIANTS.md:1415`; STATUS lines move with every STATUS edit (the "172 of 257" line is now :487) | main.tex tags (comments) | match (still drifted, comment only) | listed for round 47 (item 5) |
| 39 | STATUS top lines describe the present | rows 1-38 | STATUS "Current position" opened with the 2026-12-20 08:25 paragraph (no D42, r45, r35, r36 or fact check) | **stale** | new 2026-12-21 paragraph (STATUS:33-47): D42 case 3, count 40, audits, method search stopped, next rounds |
| 40 | STATUS "Last updated: 2026-12-20 PT 21:10 (consistency r7 ... the post hoc count stays 39)" | row 16 | STATUS:9 | **stale** | updated |
| 41 | STATUS 2026-12-19 paragraph "no interval method is calibrated on it" (D39) | row 20 | STATUS:87-88 | **scope** | qualified "on rescaled ends (on raw ends the percentile one is, two-sided 0.93; review r45)" |
| 42 | JOURNAL D42 finished: "The lower end sitting too high is the steady pattern across 30, 50, 70 and now 100 pairs" | D42 trend table: BCa's lower end called at every size and end type; percentile and basic not at 70 raw | JOURNAL D42 finished | match for BCa and the report's "most stable pattern"; loose for the other two at 70 raw | none (summary wording, not a factual error) |
| 43 | D40 report note (consistency r6): "The count is 39 because r42 printed D39" | row 16 | `test-pool-local-checks/report.md`:89 | **stale** (present tense, now 40) | dated note added |

## Mock paper (`docs/mock-paper/neurips/main.tex` at 6b83acfd; not edited; for review round 47)

No printed value is newly wrong. Rows 14-18 and 21 hold. Review r46 owns the paper this round and may already apply
items 1 and 2, which the body fact check listed for it. The list:

1. **main.tex:102, :177, :648, :987, "kept 93% or more" (wrong, from the body fact check).** The caption row kept
   0.9286 of its score-to-floor ratio (copied, row 34); img-mean 1.162, query-mean 1.013. Correct value: "kept 93% to
   116%" (the form the other rows use) or "about 93% or more". main.tex:650 "0.93 for the caption row" is right.
2. **main.tex:760, missing post hoc label (from the body fact check).** "With other window lengths and axis counts,
   the two-seed reading turns to ..." is the post hoc window and top-k rescore (`h27-window-topk/report.md`:3, "Post
   hoc, descriptive") in the paragraph that opens with the locked read. Correct: "Post hoc, with other window lengths
   ..." or "Rescored post hoc with ...".
3. **main.tex:1544, "Rescaled, no method is calibrated on the gap; unrescaled, only the percentile one is."** True by
   D39's and D41's two-sided rule (coverage 0.89, 0.93, 0.95 on raw ends). D42 calls a cell calibrated only if both
   ends are "not shown off". On that rule the raw percentile interval is not calibrated at 30 or 50 pairs: its end
   that is the paper's upper end misses 11 of 100 and 21 of 300, called too high in D41's and D39's own end calls. If
   a round prints D42, it should name the rule once ("two-sided coverage") so that "calibrated" means one thing.
4. **Printing D42 (r45 open items 278 and 279).** D42 (post hoc, descriptive, protocol 201f1bad) is the only test at
   100 pairs, in the bootstrap world. In the paper's sign: BCa's lower end missed 12 of 200 (0.060, one short of the
   call), so case 3, neither repeating nor reversing D39's reading; every upper end sits too low (30, 43, 36 of 200),
   so no method is calibrated with refit rows; with stored groups fixed, all three are calibrated on m23's gap
   (0.950, 0.910, 0.905). Printing it adds `paired-gap-double-bootstrap` to the tag at :1019 and the Timeline and moves
   40 to 41 at :642, :1029, :1890, :2110 and :2237. main.tex:1592 ("These tests used none of the readings' 100-pair
   pools") stays true of the single-pool tests; if D42 is printed nearby, say that D42 uses resampled 100-pair pools.
5. **Source-comment drift (from the body fact check; comments only).** 16 tags (main.tex:372-388 and nearby) cite
   `VARIANTS.md:1415` for "230 methods tried in total", now :1441, and the later try-count lines moved by 64 to 67;
   main.tex:278 and :395 cite :718 (now :729). Tags that cite `docs/STATUS.md` by line (:335 cites :413, :409 cites
   :442) drift with every STATUS update ("172 of 257 re-driven pairs reproduced" is now :487); citing STATUS by its
   dated heading would stop the drift.

## Journal and WHAT_BROKE

Every number in the journal entries from cite audit r36 to D42 matches its source (rows 1-5, 11, 14, 16, 18, 21,
24-25, 29, 31-32), with one loose summary (row 42), left as written. No old entry has a factual error, so no journal
line was changed. The WHAT_BROKE r35 entry matches its numbers (row 28); its "Four secondary raw-end calls" counts
four flips of three calls (row 27), recorded in the r35 report's note rather than by rewriting the entry. One new
WHAT_BROKE entry records the D42 seed-stream overlap (row 13).

## Unverified

- The caption retention 0.9286 (row 34) is copied from the body fact check. Its source, `chance.json`, holds UniAD
  scores and was not opened this round.
- Cite audit r36's external reads (row 23) and the fact check's 252 tag paths (row 37) were not redone.
- r35's "9 counts move by one" under the exact factor and its m40 sub-pool 83 detail are copied (rows 25-26).
- Whether D42's shared seed streams (row 13) move any of its 200-pool counts was not measured. That needs a rerun
  with separate streams, which is new computation and is left for the next code audit.

## Commands

```bash
cd ~/autoresearch-local/wt/20261221-015711-1411   # first worker; the resume ran the same reads in wt/20261221-065750-4950
git log --since="2026-12-20 20:50" --format='%h %ad %s' --date=iso -- results/ research/ docs/
git show --stat --date=format:%H:%M:%S <each commit in scope>; git log --merges -8
git diff 09326f27 HEAD -- docs/JOURNAL.md docs/WHAT_BROKE.md research/findings.md
P=/opt/miniconda3/bin/python; export PYTHONPATH=src; D=results/h21/paired-gap-double-bootstrap
$P -c "import json;r=json.load(open('$D/results.json'));S=r['summary'];[print(a,m,row,x['inside'],x['below'],x['above'],x['coverage']['share'],x['coverage']['ci_bonferroni'],x['upper_miss']['ci_bonferroni'],x['upper_miss']['ci95'],x['call']) for a in ['refit','fixed'] for m in ['percentile','basic','bca'] for row,x in S[a]['raw'][m]['rows'].items()]"
$P -c "import json;r=json.load(open('$D/results.json'));print(r['gate'],r['reading']['case'],r['reading']['control'],r['summary']['refit']['shift'],r['summary']['fixed']['shift'])"
$P -c "<D42 recount: for 2 arms x 3 methods x 3 rows, count truth below / above / inside each of the 200 stored intervals; compare with summary>"   # 0 mismatches
$P -c "<D42: distinct_pairs min/max/mean; bca_z0 < 0 count; scipy.stats.beta.ppf(0.0028, k, 201-k) for k = 12, 13; max |a (z0 + z)|>"   # 54, 73, 63.22; 124; 0.0233, 0.0264; 0.55
$P -c "<D41 sizes.{0.3,0.7} and D39 summary.refit m23 rates with reading.calls; sizes.0.5.first_100 and D39 shift real_mean>"   # 0.1609, 0.1832
cat $D/gate.log; tail $D/run.log; $P -c "<shard-*.out: per-pool seconds, real, user+sys>"; ls -l $D/results.json; du -sh $D/shards
sed -n 100,175p $D/run.py; $P -c "import numpy as np;a=lambda s:np.random.default_rng(s).random(3);print(np.allclose(a((20261220,7)),a((20261220,7,0))),np.allclose(a(20261220),a((20261220,0))))"   # True True
$P -c "<D41 and D39 results.json: m23 above, upper_miss ci_bonferroni, coverage share and ci, call per scaling and method; shift spread ratios; B3 above>"
A=results/h21/code-audit-20261220-r35; $P -c "<walk records.json, recompute.json, h27_read.json>"
cat $A/recompute/shard-*.out | grep "n 30 " | grep -oE "in [0-9]+ s" | sort -n   # 18 .. 33; n 70: 49 .. 78
grep -n "253 claims" results/h21/factcheck-mock-body-20261220/recount.txt; sed -n '122,380p' <fact check report> | grep -oE "\| (S|W|U) \|" | sort | uniq -c
$P -c "<main.tex at 012d44bc and HEAD, comments stripped: \cite commands, key uses, distinct keys; refs.bib keys>"   # 40 47 39 39, no difference
sed -n 1019p docs/mock-paper/neurips/main.tex   # 39 names + results/h27/fixed-units; test -f protocol.md; git log --diff-filter=A dates
grep -vn '^\s*%' docs/mock-paper/neurips/main.tex | grep -E "\b40\b"   # :642, :1029, :1890, :2110, :2237
grep -n "93\\\\% or more\|With other window" docs/mock-paper/neurips/main.tex   # 102, 177, 648, 987; 760
cp -R docs/mock-paper $TMPDIR/mp8/; (cd $TMPDIR/mp8/mock-paper/neurips && tectonic -X compile --only-cached main.tex --keep-logs --outdir $TMPDIR/mp8/out)
pdfinfo; pdftotext -layout (scratch and committed PDF); cmp   # identical; per-page nonblank line counts
$P -m pytest -q tests/test_paired_gap_double_bootstrap.py   # 12 passed
$P -m pytest -q tests/test_paired_gap_coverage.py           # 15 passed
$P -m pytest -q tests/test_code_audit_r35.py                # 12 passed
$P scripts/check_sealed_imports.py
# resume (wt/20261221-065750-4950): re-read rows 2, 3, 7, 13, 20, 30; grep for the count outside the paper
$P -c "import json;r=json.load(open('$D/results.json'));S=r['summary']['refit']['raw'];[print(m,S[m]['rows']['m23']['below'],S[m]['rows']['m23']['above']) for m in ['percentile','basic','bca']];print(r['reading']['case'])"   # 30 4, 43 9, 36 12; 3
grep -rnE "post hoc count|count (is|stays|was|then) (3[89]|4[01])|(39|40) post hoc" docs research results dashboard/src | grep -v docs/mock-paper   # STATUS and D40 note only
git fetch <landing clone> main; git log 6b83acfd..FETCH_HEAD -- results/ research/ docs/   # empty
```
