# Consistency pass round 6: results and audits since round 5, against findings, STATUS, the journal and the mock paper

**No new computation.** This pass read each source below and every place that restates its values:
`research/findings.md`, `docs/STATUS.md`, `docs/JOURNAL.md`, `docs/WHAT_BROKE.md`, the other result reports and
`docs/mock-paper/neurips/main.tex` (at bf22bafb, review round 42; the folder has no separate appendix files). Branch
base `origin/main` 1a0898c0; the branch was not behind it, so no merge was needed. Where a committed `results.json`,
`run.log`, `read.json` or audit output held a value, it was recomputed with a one-line Python read (commands at the
end); "copied" means read from the report and not recomputed. Two reruns of existing code were made as checks, not
as new results: H27's `read.py` (output equal to the stored `read.json` and `read3.json`) and the tests named by D39,
D40 and code audit r33. Nothing was scored, refit or selected. Edited: `docs/STATUS.md` and three result reports
(dated notes only). Not edited: `docs/mock-paper/` (review r43 owns it this hour), `docs/paper/`, every
`docs/JOURNAL.md` entry except this round's new one, `gaps/sealed/` and UniAD data.

This round ran in two sessions. The first stopped at a usage limit after one commit (44d21bda: STATUS and three
report notes); this session checked every inherited edit against its source. The three report notes and the D39
label reproduce (rows 11, 14, 19, 34, 38); the new STATUS paragraph on D40, r33, r34, r41 and r42 had three wording
or label slips and one omission, fixed here (rows 20, 23, 27, 29). Then it did the rest.

Scope (`git log --since="2026-12-20 11:55" -- results/ research/ docs/`, plus D40, whose report landed at 11:54 and
which round 5 did not cover): D39 `paired-gap-coverage`, D40 `test-pool-local-checks`, code audit r33, cite audit
r34, reviews r41 and r42, `docs/STATUS.md`, `research/findings.md` (1a0898c0), the 2026-12-20 `docs/WHAT_BROKE.md`
entry from r33 and the 2026-12-20 `docs/JOURNAL.md` entries from D39 onward.

## Counts

Over the 40 rows of the table below:

| Verdict | Rows | Where | Fixed |
|---|---:|---|---|
| Match | 26 | | |
| Not rechecked (copied) | 4 | rows 25, 28, 35, 36 | |
| Number wrong (rounding or a range the log does not hold) | 2 | D39 report (rows 9, 11) | dated note |
| Label or wording wrong | 3 | STATUS (rows 23, 27, 29) | yes |
| Label missing | 1 | STATUS (row 14) | yes (44d21bda, checked) |
| Stale (written before a later round) | 3 | D40 report (row 19), r42 report (row 34), STATUS "Last updated" (row 38) | dated notes (44d21bda, checked); updated |
| Omission (TF++'s none axis) | 1 | STATUS (row 20) | yes |

Edited files: `docs/STATUS.md` (rows 14, 20, 23, 27, 29, 38), `results/h21/paired-gap-coverage/report.md` (rows 9,
11), `results/h21/test-pool-local-checks/report.md` (row 19), `results/h21/review-20261220-r42.md` (row 34).
`research/findings.md` needed no change: its D39 and D40 lines (1a0898c0, 9ad1ef4b, 2778961f's merge) match their
sources. The mock paper was checked on 14 rows: no value is wrong (section below).

Every value that a committed file holds matches its source at the source's precision once the D39 report's two
notes are read. No number, label, protocol hash, date or count is wrong in the mock paper; the post hoc count of 39
holds (38 folders under `results/h21/` plus `results/h27/fixed-units`, each with a `protocol.md`).

## Table: value, source, restatements, verdict, fix

Line numbers are as of this branch. JOURNAL entries are named by their heading, since this round's entry moves the
lines. "Recomputed" means read from the committed file named in Source.

| # | Value | Source | Every restatement | Verdict | Fix |
|---|---|---|---|---|---|
| 1 | D39 truth (full-pool gap, H21b − three seeds): m23 −0.6706, m40 −0.1311, B3-behaviour −0.2961; equals D34's point | `paired-gap-coverage/results.json` `truth`; `h27-three-seed-bca/results.json` `gap_h21b_minus_three_seed.m23.point` −0.6706 (recomputed) | D39 report :13, Gate 2; `run.log` gate 2 | match | none |
| 2 | D39 m23 upper-end misses, rescaled (primary): percentile 2 (0.007), basic 33 (0.110), BCa 37 (0.123, Bonferroni [0.076, 0.185]) | `summary.refit.rescaled.*.rows.m23` (recomputed) | D39 report Answer and table; findings:105-109; STATUS:58-60 (no number); JOURNAL D39 and r42 entries ("37 of 300", "33", "2"); r42 report :16, :65-66; main.tex:736, :1531 ("37 misses in 300, against about 8"; 0.025 × 300 = 7.5); tags :749, :1533 | match. The paper's "lower end ... too high" is BCa's upper end in the flipped sign | none |
| 3 | D39 two-sided coverage, rescaled: 0.820, 0.627, 0.643 (m23); all 9 cells under-cover | `summary.refit.rescaled.*.rows.*.coverage` (recomputed) | report table; main.tex tag :749 ("0.82, 0.63, 0.64") | match | none |
| 4 | D39 case 1, clear on raw ends: BCa raw 29 of 300 (0.097 [0.055, 0.153]); percentile raw 0.930 two-sided, lower end 21 misses | `reading.case`, `case_raw`, `clear`; `summary.refit.raw` (recomputed) | report Answer, raw table; findings:106 ("clear on raw ends too"); JOURNAL D39 entry; main.tex tag :749 | match | none |
| 5 | D39 control: B3-behaviour's upper-end calls equal m23's on rescaled ends; on raw ends its basic and BCa upper ends are not shown off (15, 16) | `reading.calls`; `summary.refit.raw.*.rows.B3_behaviour.above` (recomputed) | report Answer, raw section; JOURNAL D39 entry ("shows the same pattern", no raw qualifier) | match (the journal's shorter wording is not a factual error) | none |
| 6 | D39 m23 lower ends too high in every method, percentile 52 of 300 | `summary.refit.rescaled.percentile.rows.m23.below` 52 (recomputed) | report Answer, Limits; JOURNAL D39 entry | match | none |
| 7 | D39 fixed-axes arm, 9 cells rescaled and m23's 3 raw cells (e.g. m23 BCa 0.770, L 41, U 28) | `summary.fixed.*` (recomputed) | report fixed-axes table | match | none |
| 8 | D39 shift table: real shift +0.183, bootstrap +0.102, SD ratio 0.618 / 0.537 = 1.15 (m23 refit), other five rows; spread ratio 0.96 to 1.19; BCa z0 mean −0.18, negative in 200 of 300 | `summary.*.shift`; `records[*].arms.*.gap.*.bca_z0` (recomputed) | report "Why the corrections miss high", Limits | match | none |
| 9 | D39 refit sub-pool m23 means: H21b 1.9874, three seeds 2.4748 | `records[*].arms.refit.{h21b,three_seed}.m23.point` (recomputed) | report :99 ("1.99", "2.48") | **number (rounding)**: 2.4748 is 2.47 | dated note |
| 10 | D39 routes per sub-pool 293-300 (H21b), 289-300 (three seeds); 5 undefined draws (sub-pools 64, 151, 216, 250 ×2); 0 of 1,800 BCa undefined | `records[*].routes`, `.arms.refit.gap.m23.undefined_draws`, `summary.*.shift.*.bca_undefined` (recomputed) | report :14, Undefined counts | match | none |
| 11 | D39 timing: 62 to 110 s per sub-pool; gate and sub-pool 0, 66 s | `run.log`: 300 sub-pools, 59 to 129 s, mean 83.7; gate 3 63 s = `gate.subpool0_seconds` 63.2 (recomputed) | report Compute | **number** (range not in the log; "66 s" not checkable) | dated note (44d21bda, checked) |
| 12 | D39 `results.json` 3.1 MB; tests 15 passed | 3,086,732 bytes; `pytest tests/test_paired_gap_coverage.py` 15 passed (rerun) | report Compute, Gates | match | none |
| 13 | D34 values recorded in D39: percentile [−1.38, +0.21], basic [−1.55, +0.04], BCa [−1.68, −0.10], z0 −0.40 | `h27-three-seed-bca/results.json` (recomputed: −1.3848, 0.2124; −1.5536, 0.0436; −1.6815, −0.1047; z0 −0.396) | D39 report; findings:101-103; STATUS:56-58; main.tex:736, :1530-1531 ([0.10, 1.68] flipped) | match | none |
| 14 | D39 label and dates: post hoc, descriptive, measured; protocol 8d5ca84d (2026-12-20 10:54 PT) before `run.py` and tests 67c8b884 (11:58), results 7be1c164 (13:12) | `results.json` `label`; `git log` | report :3-4; findings:105; STATUS:58-59 (had only "post hoc"); JOURNAL D39 entry; main.tex tags :634, :749, :1015, :1533 | **label** (STATUS) | "2026-12-20, descriptive, measured, protocol 8d5ca84d" added (44d21bda, checked); line reflowed |
| 15 | D40 none axis: 0 of 357 failing; 1,185 scored; eight axes 172, 133, 62, 56, 41, 6, 3, 1 | `test-pool-local-checks/results.json` `gates.N1`, `none_axis_simlingo_test` (recomputed) | report Answer, Numbers; findings:272-275; STATUS:45-46; JOURNAL D40 and r42 entries; main.tex tag :449 | match | none |
| 16 | D40 windows: 26, 18, 29 short (all failing), proxy 0 on every pool; shortest 13.45, 13.75, 13.75, 13.35 s; shortest failing test route 15.1 s | `results.json` `window` (recomputed) | report table; JOURNAL D40 entry; r32 counts (round 5 row 19) | match | none |
| 17 | D40 protocol f9993b4b (10:52 PT), `run.py` and tests d4748a59 (10:53), report 2778961f (11:54); tests 6 passed | `git log`; `pytest tests/test_test_pool_local_checks.py` (rerun) | report :3-4; findings:272; STATUS:45; JOURNAL D40 entry; main.tex tag :449 | match | none |
| 18 | D40 open items: exact PCA (test pool, TF++), short window (both), none axis (TF++); UniAD out of bounds | `results.json` `open` (recomputed) | report table; findings:274-275 | match | none |
| 19 | D40 report: "Whether D40 counts ... (38 to 39, in four places)" | r42 concern 259 (not counted); count 39 from D39; printed in five places since r41 added Section 4.2 (main.tex:635, :1017, :1870, :2089, :2215) | report :79-81 | **stale** (written before r41 merged and r42 decided) | dated note (44d21bda, checked) |
| 20 | D40 in STATUS | rows 15, 18 | STATUS:45-47 (omitted TF++'s none axis) | omission | "and TF++'s none axis" added |
| 21 | r33 gate: m23 0.12516 / floor 0.09850 (size 12) = 1.2706, `no_conclusion`; three seeds 2.7779, floor 0.08438 (size 18) | `results/h27/read.json`, `read3.json`; `read.py` rerun here gives objects equal to both (recomputed) | r33 report Summary; `out.txt`; JOURNAL r33 entry ("1.2706"); main.tex:103-104, :176 (r41, "no conclusion") | match | none |
| 22 | r33 hand recompute 5.6e-17 on 7 rows × 2 pools; three-seed ratios 2.7779, 1.9951, 2.1072, 1.7711 | `code-audit-20261220-r33/out.txt` "hand" sections (committed output); `read3.json` `ratios` (recomputed) | r33 report; JOURNAL r33 entry ("6e-17") | match | none |
| 23 | r33 three latent gaps: float 1.5× test and no-twin case in `units_rule.py`; null `success` in `score_views.load_model`; none on any local pool | r33 report Summary; `out.txt` "units" (ratio_edge and types-without-twins empty, `success=None` 0 on all four pools) | WHAT_BROKE:11-26 (same three, numbered differently); JOURNAL r33 entry; STATUS:48 ("three latent unit-rule gaps") | **wording** (STATUS: one gap is in the scorer) | "three latent gaps in the unit rule and the scorer" |
| 24 | r33 tests: 131 passed, 1 xfailed over 16 files | `pytest` on the 16 files (rerun: 131 passed, 1 xfailed) | r33 report Commands | match | none |
| 25 | r33 independent floor 0.09820 / 0.08394; bootstrap lower ends −0.061 to −0.077 over seeds 0-5; m23 − B3-behaviour +0.0083 [−0.067, 0.038] | `out.txt` "floor", "boot", "boot2" (committed output; scripts not rerun) | r33 report Summary | not rechecked (copied from committed output) | none |
| 26 | r33: "nothing to change in the paper" | r33 report Defects | r42 report (no r33 concern) | match | none |
| 27 | r34: 40 commands, 47 uses, 39 keys; 39 of 39 records match (25 arXiv, 22 Crossref, 3 PMLR, 4 OpenAlex); 0 unsupported, with 8 uses reread and 39 carried from earlier rounds | r34 report Summary | JOURNAL r34 entry; STATUS:49 ("every citing sentence supported") | **wording** (STATUS read as if every sentence was reread) | "39 of 39 references match a primary record and no citing sentence is unsupported" |
| 28 | r34 record checks against arXiv, Crossref, PMLR and OpenAlex | external records | r34 report | not rechecked (external, not re-fetched) | none |
| 29 | r41: abstract and Section 1 now say no row is clearly past chance on UniAD and H27 read `no_conclusion` | `chance-floor/report.md`:21-27 (shares 0.00304, 0.00325 against the post hoc bar 0.003125); `results/h27/read.json` (row 21) | main.tex:103-104, :175-176; JOURNAL r41 entry; STATUS:49-51 ("the locked UniAD and H27 reads") | **label** (STATUS: the UniAD chance reading uses a post hoc bar; only H27's is a locked read) | reworded: "no row clearly past chance on UniAD, a post hoc bar; H27's locked `no_conclusion`" |
| 30 | r41: Section 4.2 prints the post hoc count (then 38), a fifth printed place | r41 report concern 251; main.tex:635 | JOURNAL r41 entry; r42 report concern 257 ("five printed places") | match | none |
| 31 | Post hoc count 39 | Section 6 tag main.tex:1008 lists 38 folders under `results/h21/` plus `results/h27/fixed-units`; no duplicates; every one has `protocol.md` (`test -f`) | main.tex:635, :1017, :1870, :2089 (Timeline, 2026-12-20 = D39's first commit), :2215; STATUS:51; JOURNAL r42 entry ("38 to 39 in the five places"); r42 report :19-21, :83-87 | match. D40 is a source tag (row 33) and not counted | none |
| 32 | r42 concern 258: m23 two-seed top-10 under exact PCA 1.6636 against behaviour's 1.5720 | `pca-solver-sensitivity/results.json` `pools.h27.arms.exact.m23.top10.ratio`; `top10-secondary/top10.json` `h27.rows.B3_behaviour.top10.ratio` (recomputed) | main.tex:1710 ("m23 1.66 under exact PCA"); JOURNAL r42 entry; consistency r5 item 1 | match | none |
| 33 | r42 concern 259: D40 tagged on Table 1, not counted | main.tex tag :449 (protocol f9993b4b, 0 of 357) | r42 report; STATUS:51; JOURNAL r42 entry | match | none |
| 34 | r42 concern 261: STATUS and findings kept the old "no coverage test" caveat | `git show 7dbddb9a:docs/STATUS.md` has no D39 (recomputed: 0 matches); 1a0898c0 (13:21:11 PT, 38 s after r42's commits) fixed both | r42 report :109-112; JOURNAL r42 entry ("Left open") | **stale** (closed after the round) | dated note in r42 report (44d21bda, checked); this entry records the closure |
| 35 | r42 build gate: 24 pages, references on page 9, every page's line count unchanged | r42 report Build gate | JOURNAL r42 entry | not rechecked (no `tectonic` run here) | none |
| 36 | r42: Section 4.2 prints ten of the 39 | main.tex tag :634 | r42 report concern 257 | not rechecked (copied) | none |
| 37 | findings item 5: "corrected 2026-12-20: this said no coverage test had scored a paired gap; D39, next line, has" | 1a0898c0; row 2 | findings:103-104 | match | none |
| 38 | STATUS "Last updated" | this round | STATUS:9 | stale | updated (44d21bda's text kept; time set) |
| 39 | WHAT_BROKE r33 entry: scope and "Not checked: UniAD's blind read" | r33 report Still open | WHAT_BROKE:11-26; STATUS:48-49 | match | none |
| 40 | JOURNAL consistency r5 entry: 38 values, 25 match, three roundings | `consistency-20261220-r5/report.md` Counts | JOURNAL r5 entry | match | none |

## Mock paper (`docs/mock-paper/neurips/main.tex` at bf22bafb; not edited; for review round 44)

No printed value is wrong. Checked: rows 2-4, 13-15, 17, 19, 21, 29-33, the abstract (:103-104) and Finding 2
(:175-176), and Appendix G's single-pool coverage sentence (:1920-1928), which is about single-pool ratios and is
not contradicted by D39.

Optional items for review round 44, none a wrong value:

1. **Stale source comments, each followed by a superseding one.** main.tex:633 (r41, "38"), :738 (r39, "'no coverage
   test covers gaps' holds for all three methods") and :1532 (r39, "Nothing has tested a correction on the paired
   gap") are now out of date; the r42 comments at :634, :749 and :1533 correct each. A reader of the tags alone gets
   the right reading from the later line, so no change is needed; r44 may mark the three as superseded.
2. **main.tex:736**, "post hoc on half pools its lower end sits too high and no method is calibrated": correct in the
   paper's three-minus-H21b sign (row 2) and on D39's primary (rescaled) ends. On raw ends m23's percentile interval
   reads 0.930 two-sided, which D39 calls calibrated, while its lower end still misses 21 times; the tag at :749 says
   so. Nothing to change unless r44 wants "on rescaled ends" in the text.

## Journal and WHAT_BROKE

Every number in the 2026-12-20 entries from D39 onward matches its source (rows 2-6, 14-17, 21-24, 27, 29-33, 40).
The r42 entry's "Left open: STATUS and findings still carry the old caveat" was true when written and closed 38 s
later by 1a0898c0; this round's entry says so rather than editing r42's. The WHAT_BROKE r33 entry numbers the three
gaps in a different order from the r33 report; the gaps are the same.

## Unverified

- Code audit r33's independent floor and bootstrap figures (row 25) were read from its committed `out.txt`; its
  scripts were not rerun.
- Cite audit r34's record checks (row 28) were not re-fetched.
- Review r42's build gate and "ten of the 39" (rows 35, 36) were not rebuilt or recounted.
- D39's "gate and sub-pool 0: 66 s" is not in `run.log` (row 11).

## Commands

```bash
L=~/autoresearch-local; STAMP=20261220-154531-30618; BRANCH=lw/$STAMP; wt=$L/wt/$STAMP
git clone -q --local $L/land $wt && cd $wt && git fetch -q $L/land $BRANCH:$BRANCH 2>/dev/null; git checkout -q $BRANCH
mkdir -p results/savio results/h21; for d in $L/data/results/savio/*; do [ -e results/savio/$(basename $d) ] || ln -s $d results/savio/$(basename $d); done; cp -Rn $L/data/results/h21/. results/h21/
git fetch -q origin; git log --oneline HEAD..origin/main          # empty: not behind
git show 44d21bda; git log --since="2026-12-20 11:55" --format='%h %ad %s' --date=iso -- results/ research/ docs/
git log --format='%h %ad %s' --date=iso -- results/h21/test-pool-local-checks results/h21/paired-gap-coverage/protocol.md
P=/opt/miniconda3/bin/python; export PYTHONPATH=src; D=results/h21/paired-gap-coverage
$P -c "import re;t=[int(m) for m in re.findall(r'sub-pool \d+ done \(\d+, (\d+) s\)',open('$D/run.log').read())];print(len(t),min(t),max(t),sum(t)/len(t))"
$P -c "import json;r=json.load(open('$D/results.json'));s=r['summary'];[print(a,e,m,{k:(v['coverage']['share'],v['below'],v['above']) for k,v in s[a][e][m]['rows'].items()}) for a in s for e in ['rescaled','raw'] for m in ['percentile','basic','bca']];print(r['truth'],r['gate'],{k:v for k,v in r['reading'].items() if k!='calls'})"
$P -c "import json;r=json.load(open('$D/results.json'));[print(a,r['summary'][a]['shift']) for a in ['refit','fixed']]"
$P -c "import json,statistics as st;R=json.load(open('$D/results.json'))['records'];print([round(st.mean(x['arms']['refit'][p]['m23']['point'] for x in R),4) for p in ['h21b','three_seed']],[(a,m,round(st.mean(x['arms'][a]['gap'][m]['bca_z0'] for x in R),3),sum(x['arms'][a]['gap'][m]['bca_z0']<0 for x in R)) for a in ['refit','fixed'] for m in ['m23','m40','B3_behaviour']])"
$P -c "import json;R=json.load(open('$D/results.json'))['records'];print(min(x['routes']['h21b'] for x in R),max(x['routes']['h21b'] for x in R),min(x['routes']['three_seed'] for x in R),max(x['routes']['three_seed'] for x in R),[(x['k'],x['arms']['refit']['gap']['m23']['undefined_draws']) for x in R if x['arms']['refit']['gap']['m23']['undefined_draws']])"
$P -c "import json;print(json.load(open('results/h21/test-pool-local-checks/results.json')))"
$P -c "import json;print(json.load(open('results/h21/h27-three-seed-bca/results.json'))['gap_h21b_minus_three_seed']['m23'])"
$P -c "import json;[print(f,json.load(open(f))['floor']['best_size_mean'],json.load(open(f))['ratios'],json.load(open(f))['result']) for f in ['results/h27/read.json','results/h27/read3.json']]"
$P docs/research/experiments/h27-fresh-seeds/read.py --res results/h27 --axes results/h27/axes --output $TMPDIR/read.json
$P docs/research/experiments/h27-fresh-seeds/read.py --res results/savio/f2d-h27/res3 --axes results/h27/axes3 --output $TMPDIR/read3.json
#   both equal to the stored read.json / read3.json as JSON objects
$P -c "import json;print(json.load(open('results/h21/pca-solver-sensitivity/results.json'))['pools']['h27']['arms']['exact']['m23']['top10']['ratio'],json.load(open('results/h21/top10-secondary/top10.json'))['h27']['rows']['B3_behaviour']['top10']['ratio'])"
sed -n 1008p docs/mock-paper/neurips/main.tex | grep -o 'results/h21/{[^}]*}'   # 38 names, no duplicates; test -f <dir>/protocol.md for each, plus results/h27/fixed-units
grep -vn '^\s*%' docs/mock-paper/neurips/main.tex | grep "\b39\b"                # :635, :1017, :1870, :2089, :2215
git show 7dbddb9a:docs/STATUS.md | grep -c D39                                  # 0
$P -m pytest -q tests/test_paired_gap_coverage.py tests/test_test_pool_local_checks.py tests/test_h27_read_rule.py   # 23 passed
$P -m pytest -q <r33's 16 test files>                                           # 131 passed, 1 xfailed
$P scripts/check_sealed_imports.py
```
