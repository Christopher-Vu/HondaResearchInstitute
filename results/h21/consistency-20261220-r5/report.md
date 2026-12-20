# Consistency pass round 5: results and audits since round 4, against findings, STATUS, the journal and the mock paper

**No new computation.** This pass read each source below and every place that restates its values:
`research/findings.md`, `docs/STATUS.md`, `docs/JOURNAL.md`, `docs/WHAT_BROKE.md`, the other result reports and
`docs/mock-paper/neurips/main.tex` (at 89b9de0b, review round 40; the folder has no separate appendix files). Branch
base `origin/main` 19ed6bf9; the branch was not behind it, so no merge was needed. Where a committed `results.json`,
axis file or `chance.json` held a value, it was recomputed with a one-line Python read (commands at the end);
"copied" means read from the report and not recomputed, because the audit kept its numbers in scratch. Nothing was
scored, refit or selected. Edited: `research/findings.md`, `docs/STATUS.md` and five result reports (dated notes
only). Not edited: `docs/mock-paper/` (review r41 owns it this hour), `docs/paper/`, every `docs/JOURNAL.md` entry
except this round's new one, `gaps/sealed/` and UniAD data.

This round ran in two sessions. The first stopped at a usage limit after one commit (617423ae: STATUS, findings and
three report notes); this session checked every inherited edit against its source (all reproduce, rows 35-38) and
did the rest.

Scope (`git log --since="2026-12-20 06:00" -- results/ research/ docs/`): D37 `h27-three-seed-unit-decomp`, D38
`pca-solver-sensitivity`, code audit r32, cite audit r31, reviews r39 and r40, the dated note in
`selection-inflation/report.md`, `docs/STATUS.md`, the 2026-12-20 `docs/WHAT_BROKE.md` entries and the 2026-12-20
`docs/JOURNAL.md` entries from r31 onward (older 2026-12-20 entries were round 4's scope).

## Counts

Over the 38 rows of the table below:

| Verdict | Rows | Where | Fixed |
|---|---:|---|---|
| Match | 25 | | |
| Not rechecked (copied) | 1 | row 25 | |
| Number wrong (a second rounding of a stored value) | 3 | three result reports (rows 35-37) | dated notes |
| Label missing ("descriptive", "measured", D28's kind) | 3 | findings (row 8), STATUS (rows 15, 33) | yes |
| Stale (written before a later check) | 4 | STATUS (row 34), findings (row 38), D37 and r32 reports (rows 9, 21) | yes |
| List wrong (j39 missing) | 1 | STATUS (row 32) | yes |
| Omission (caveat dropped) | 1 | STATUS (row 23) | yes |

Edited files: `research/findings.md` (rows 8, 38), `docs/STATUS.md` (rows 8, 15, 23, 32-34) and five result reports
(rows 9, 21, 35-37). The mock paper was checked on 11 rows and Table 4: nothing wrong, two optional items listed
below for review round 42.

Every value that a committed file holds matches its source at the source's precision once the three report roundings
are fixed. No number, label, protocol hash, date or count is wrong in the mock paper; the post hoc count of 38 holds.

## Table: value, source, restatements, verdict, fix

Line numbers are as of this branch. "Recomputed" means read from the committed file named in Source.

| # | Value | Source | Every restatement | Verdict | Fix |
|---|---|---|---|---|---|
| 1 | D37: m23 ratio 2.107 (H21b) → 2.778 (three seeds), +0.671 | `h27-three-seed-unit-decomp/results.json` `R2_leave_one_unit_out.rows.m23.full`: 2.1073, 2.7779, 0.6706 (recomputed) | report Answer R2; JOURNAL:133 ("2.11 to 2.78") | match | none |
| 2 | D37: m23 without PedestriansOnRoad 1.502 vs 1.777 (−0.275) | same, `by_unit.F2D_PedestriansOnRoad`: 1.5017, 1.7772, −0.2755 | report; findings:66-67 (1.50, 1.78); STATUS:43; JOURNAL:141 | match | none |
| 3 | D37: any other unit left out keeps the rise, +0.82 to +1.09 | same: +0.8193 to +1.0860 | report; findings:67-68; JOURNAL:142-143 | match | none |
| 4 | D37: PedestriansOnRoad term +0.749 [−0.036, +1.554], "includes" | `R3_term_intervals.rows.m23.terms`: 0.7489 [−0.0358, 1.5544], `includes` | report; findings:66; STATUS:43; JOURNAL:144-145 | match | none |
| 5 | D37: same sign 96.6%, largest term 79.3% | same: 0.966, 0.7935 | report Answer and R3 table (0.793); JOURNAL:144-145 ("97%") | match (0.7935 = 1,587 of 2,000 is an exact tie; the stored float rounds to 0.793) | none |
| 6 | D37: rank keep, PedestriansOnRoad −0.586 (two seeds) → +0.749 | `R1_rank_keep.m23.units`: −0.5856, +0.7489, "top keeps" | report; JOURNAL:139-140 | match | none |
| 7 | D37: sign rests on PedestriansOnRoad for j09 (−0.019), B3-behaviour (−0.017); m40 on it and BadParking (−0.033, −0.129); m40's own PedestriansOnRoad term +0.158 [+0.013, +0.566] | `R2...rows.*.by_unit`; `R3...rows.m40.terms` (recomputed) | report; JOURNAL:142-143 | match | none |
| 8 | D37 label: post hoc, descriptive, protocol be8b607b, measured | report header; `results.json` `label`; `git log` (be8b607b before 0dccaf10) | findings:65 (had no "descriptive"); STATUS:41-42 (D37 absent) | **label** (findings); **stale** (STATUS) | "descriptive" added; STATUS line added (617423ae, checked) |
| 9 | D37 and the PCA: r32 lists D37's axis as resting on the seed-0 PCA | D38 `axes/{h21b,h27x3}/<arm>/m23.json`: one axis list across all six arms on both pools (recomputed) | `code-audit-20261220-r32.md` Still open; D37 report Limits (silent) | **stale** | dated notes in both reports: D37's m23 numbers do not depend on the PCA; its m40 rows describe the seed-0 axes |
| 10 | D38: m23 two-seed ratio 1.2706 (seeds 0, 2, 4) / 1.2524 (exact, seeds 1, 3), `no_conclusion` in all six | `pca-solver-sensitivity/results.json` `pools.h27.arms.*.m23` (recomputed) | report; findings:262; STATUS:37-38; JOURNAL:43-44; main.tex:1498 ("1.25"); tag :1496 | match | none |
| 11 | D38: m40 three-seed interval above 1 under seed 0 [1.085, 2.936], exact [1.029, 3.030], seeds 1, 4; includes under seed 2 [0.830, 2.797] and 3 [0.949, 2.984] | `pools.h27x3.arms.*.m40.ratio` (recomputed) | report; findings:230-231, :263-264; STATUS:38-39 ("four arms and not under two"); JOURNAL:45-46; main.tex:1498-1499, tag :1496 | match | none |
| 12 | D38: m15-source two-seed 1.589 → 1.330, exact − seed 0 −0.260 [−0.483, −0.004] | `pools.h27.exact_minus_seed0.m15-source`: −0.2599 [−0.4829, −0.0035] | report; findings:265; JOURNAL:47 | match | none |
| 13 | D38: m23 two-seed top-10 0.1656 → 0.2137, ratio 1.289 → 1.664; lead over B3-behaviour −0.036 [−0.144, +0.038] → +0.012 [−0.112, +0.106] | `pools.h27.arms.{seed0,exact}.m23.top10` (recomputed) | report; JOURNAL:47; main.tex tag :1690 | match | none |
| 14 | D38: R1 9 of 9 solver-stable; R2 34 stable, 1 sensitive, 1 no reading; widest point range 0.26; seed-0 interval widths 0.61 to 1.85; m40 H21b 1.813 and 1.722, "edge" under four arms | `pools.*.readings`, `arms.*.m40.labels` (recomputed) | report | match | none |
| 15 | D38 label: post hoc, descriptive, protocol 4b95a595 (2026-12-20 08:13 PT, before `run.py` 9ed6d1c2) | `results.json` `label`; `git log` | findings:259; STATUS:36 (had no "measured"); main.tex tag :1496 | **label** (STATUS) | "measured" added (617423ae, checked) |
| 16 | Post hoc count 38 | Section 6 tag (main.tex:993) lists 37 folders under `results/h21/` plus `results/h27/fixed-units`; no duplicates; every one has `protocol.md` (checked with `test -f`) | main.tex:1001, :1851, :2069 (Timeline, dated 2026-12-20, D38's first commit), :2194; STATUS:44; JOURNAL:20-21 | match. D37 is not printed in the paper, so it is not counted; D38 is | none |
| 17 | r32: stored axes kept under exact PCA and seeds 1-4 (m23 two-seed 7, 7, 10, 7, 10; m40 two-seed 10, 9, 5, 5, 9; m40 three-seed 9, 9, 6, 9, 10; m15-source two-seed 4 of 10) | D38 `pools.*.cross_check.kept`, which equals r32's table (`equals_r32` true) (recomputed) | r32 report table; WHAT_BROKE:18-24 ("6 of 10", "3 of 10", "5 to 10"); JOURNAL:65-67; main.tex tag :338 | match | none |
| 18 | r32: SimLingo floor 0.062457 at best size 35 (357 // 10); UniAD best size 32 of 1 to 83 | `chance-floor/chance.json` `simlingo.null2`, `uniad.null2` (recomputed) | r32 report; JOURNAL:62 ("0.0625"); main.tex:481-482 ("largest that fits (35 routes)") and tag | match | none |
| 19 | r32: short windows on 26 of 593, 18 of 393, 29 of 589 routes | r32 report (copied; scratch script) | main.tex:348 ("4--5%"; 4.4%, 4.6%, 4.9% by arithmetic); JOURNAL:15 | match (counts copied) | none |
| 20 | r32: freeze scores 0.372 and 0.398 rest on unchecked test-pool axes | r32 report Still open; D38 What this cannot show | STATUS:39-40; findings:266; main.tex:390, :1499-1500 | match | none |
| 21 | r32: "Whether the changed H27 axes would score differently was not run" | superseded by D38 | `code-audit-20261220-r32.md` Still open | **stale** | dated note (row 9) |
| 22 | D34 (printed by r39): H21b − three seeds −0.6706, percentile [−1.3848, +0.2124], basic [−1.5536, +0.0436], BCa [−1.6815, −0.1047] | `h27-three-seed-bca/results.json` `gap_h21b_minus_three_seed.m23` (recomputed) | findings:99-104; STATUS:50-51; JOURNAL:90-91; main.tex:722 and :1514-1515 ("[0.10, 1.68]", sign flipped) | match | none |
| 23 | r39: paired-gap caveat "no coverage test has scored a correction on a paired gap" | D34 report, "How far to trust" | findings:103-104; STATUS:51-52 (added in 617423ae); main.tex:722, :1515 | **omission** (STATUS had dropped it) | added (617423ae, checked) |
| 24 | r40: Section 3 rewordings (approximate PCA; Jaccard ≥ 0.8 skip; "none" axis empty on SimLingo; window 50 frames, 12.5 s) | r32 Method claims table | main.tex:339-340, :348, :426, :434, :442; JOURNAL:10-17 | match | none |
| 25 | r40: Appendix A, 42 of 42 cells match `docs/research/comparison-table.md` | r40 report (copied) | JOURNAL:22-23 | not rechecked (copied) | none |
| 26 | Selection-inflation note: freeze 2026-11-16 23:03 PT; seeds 25-26 first cached 2026-11-19 (job 41570198) | `freeze-provenance.md`:4, :88; `docs/JOURNAL.md` 2026-11-19 | `selection-inflation/report.md` note; findings:21-22; main.tex:2039 | match | none |
| 27 | r31: j22 and j23 stopped after 101 of 115 steps per pass (0.88) | r31 report (copied; arithmetic 101 / 115 = 0.878) | WHAT_BROKE:44-45; JOURNAL:166-168 | match | none |
| 28 | r31: j24's 28,093 frame pairs | 29,279 − 2 × 593 (arithmetic) | `j24/report.md`:27; JOURNAL:173-175 | match | none |
| 29 | r31: j18 adjusted Rand 0.258 | r31 report :33 (copied) | WHAT_BROKE:60 ("0.26"); JOURNAL:169-170 | match | none |
| 30 | r29, r30 numbers in WHAT_BROKE (j36 0.37 / 0.81 / 0.24, 13 to 17 rounds; j38 0.857, 107 and 123; j48 0.930 / 0.868 / 0.736 against 0.959 / 0.922 / 0.832, 0.90 against 0.39, 0.56 / 0.38 / 0.25) | cite audits r29 and r30 (copied) | WHAT_BROKE:78-115 | match | none |
| 31 | D35 WHAT_BROKE entry: two-seed floor-ratio rho 0.777 [−0.081, 0.747]; 9 of 11 positive Spearman points in the upper half | `h27-three-seed-rank-transfer/results.json` `statistics.*.*.spearman` (recomputed; 9 of 11 recounted) | WHAT_BROKE:68-76 | match | none |
| 32 | Nine faulty tries (j18, j22, j23, j36, j38, j39, j48, j49, j50) | WHAT_BROKE 2026-12-20 entries (j38's entry covers `j38_verify.py`, j38 and j39) | STATUS:40-41 ("nine"); STATUS:54-55 listed r29-r30's as "j36, j38 and j48-j50"; JOURNAL:84-85 | **list** (STATUS:55 missed j39) | j39 added (617423ae, checked) |
| 33 | D27-D33 labels | protocols; D28 "Descriptive" | STATUS:46 ("all post hoc and descriptive") | **label** (D28 is a descriptive reproduction, round 4's S5) | reworded (617423ae, checked) |
| 34 | STATUS "Last updated" | this round | STATUS:9 | stale | updated |
| 35 | D31: scenario key m23 three seeds − H21b lower end | `h27-three-seed-resample-key/results.json` `families.C`: −0.6748 (recomputed) | report Answer :27 printed −0.68; its table −0.675; findings:229-230 (−0.67, round 4) | **number (rounding)** | −0.67, dated note in the report (617423ae, checked) |
| 36 | D32: A5 PedestriansOnRoad share | `h27-three-seed-metric-admission/results.json` `readings.3.slices.A5/W0/J-RA10.pedestrians.share` 0.3646; W1 minor cells 0.2331 to 0.3731 (`cells.*.h27x3.pedestrians`) (recomputed) | report :23, :142, :156 printed 0.37; :164's "0.23 to 0.37" is the W1 cells; findings (0.36, round 4) | **number (rounding)** at :23, :142, :156; :164 correct | 0.36, dated note (617423ae, checked) |
| 37 | D33: largest floor factor | `h27-three-seed-seed-repeat/results.json` `part2.cells`: pair-any over route 1.6047 (three seeds), smallest 1.2496 (recomputed) | report :29 printed 1.61; its table 1.60; findings:153 (1.60) | **number (rounding)** | 1.60, dated note (617423ae, checked) |
| 38 | D31 m40 "above the floor" under the pair key | D38 row 11 | findings:228-231 | **stale** (written before D38) | clause added: holds in four of six PCA arms (617423ae, checked) |

## Mock paper (`docs/mock-paper/neurips/main.tex` at 89b9de0b; not edited; for review round 42)

No printed value is wrong. Checked: rows 10, 11, 13, 16, 17, 18, 19, 20, 22, 24 and 26 above, plus Table 4's m23 and
m40 rows (main.tex:1408-1409: 0.125, 1.27, +0.008 [−0.075, 0.039]; 0.135, 1.38, +0.019 [−0.065, 0.076]), which equal
D38's seed-0 arm and `top10-secondary/top10.json`, and behaviour's top-10 ratio 1.57 (main.tex:1691), which equals
`top10-secondary/top10.json` `h27.rows.B3_behaviour.top10.ratio` 1.5720.

Two optional items, neither a wrong value:

1. **main.tex:1690-1692, scope.** "m23's fresh ratio is about the same (1.29), but behaviour's rises to 1.57, above
   both finalists" is true of the stored seed-0 axes. Under exact PCA, and PCA seeds 1 and 3, m23's two-seed top-10
   ratio is 1.664 (`pca-solver-sensitivity/results.json` `pools.h27.arms.exact.m23.top10.ratio` 1.6636), above
   behaviour's 1.57; m40's stays at 1.31 to 1.33 in every arm. Review r40 saw this and left the sentence (tag at
   :1690), since the interval against behaviour includes 0 in every arm. If r42 wants it scoped: "(stored groups;
   1.66 under exact PCA)". D38 is already counted, so the count stays 38.
2. **D37, not printed.** No printed sentence names what carries m23's three-seed rise (main.tex:718-723 and
   :1342-1380 give the rise, its interval and its seed-29 placement only), so nothing printed contradicts D37's finding
   that the rise rests on PedestriansOnRoad, whose term interval includes 0. Printing it would make D37 a counted post
   hoc check (38 → 39 at :1001, :1851, :2069, :2194, and a 39th folder in :993's tag; the Timeline date stays
   2026-12-20). Round 42's call.

## Journal and WHAT_BROKE

Every number in the 2026-12-20 entries from r31 onward matches its source (rows 1-7, 10-13, 17-19, 22, 24-32). Not
changed, because the rule allows only factual fixes: the D37 entry (committed 06:06) sits below round 4's (06:01),
the D37 and D34 entries are each followed by a doubled `---`, and the r31 entry has none.

## Unverified

- Code audit r32's 24 reproduced axis files, its short-window counts (26, 18, 29) and the cite audits' fit numbers
  (rows 19, 27, 29, 30) were copied from their reports; the scripts behind them were in each session's scratch and
  are not committed.
- Review r40's "42 of 42 cells" (row 25) was not rechecked.
- Whether item 1's wording fits the paper's page budget was not built or tested (no `tectonic` run here).

## Commands

```bash
L=~/autoresearch-local; STAMP=20261220-104814-68; BRANCH=lw/$STAMP; wt=$L/wt/$STAMP
git clone -q --local $L/land $wt && cd $wt && git fetch -q $L/land $BRANCH:$BRANCH 2>/dev/null; git checkout -q $BRANCH
mkdir -p results/savio results/h21; for d in $L/data/results/savio/*; do [ -e results/savio/$(basename $d) ] || ln -s $d results/savio/$(basename $d); done; cp -Rn $L/data/results/h21/. results/h21/
git fetch -q origin; git log --oneline HEAD..origin/main          # empty: not behind
git log --since="2026-12-20 06:00" --format='%h %ad %s' --name-only -- results/ research/ docs/
grep -rn "D37\|be8b607b\|D38\|4b95a595\|post hoc checks" research/findings.md docs/STATUS.md docs/JOURNAL.md docs/WHAT_BROKE.md docs/mock-paper/neurips/main.tex
sed -n 993p docs/mock-paper/neurips/main.tex | grep -o 'results/h21/{[^}]*}'   # 37 names; test -f <dir>/protocol.md for each, plus results/h27/fixed-units
P=/opt/miniconda3/bin/python
$P -c "import json;r=json.load(open('results/h21/h27-three-seed-unit-decomp/results.json'));print(r['R2_leave_one_unit_out']['rows']['m23'],r['R3_term_intervals']['rows']['m23']['terms']['F2D_PedestriansOnRoad'],r['R1_rank_keep']['m23'])"
$P -c "import json;r=json.load(open('results/h21/pca-solver-sensitivity/results.json'));print({a:v['m23']['ratio'] for a,v in r['pools']['h27']['arms'].items()},{a:v['m40']['ratio'] for a,v in r['pools']['h27x3']['arms'].items()},r['pools']['h27']['exact_minus_seed0'],{p:r['pools'][p]['cross_check'] for p in r['pools']})"
$P -c "import json;a=json.load(open('results/h21/pca-solver-sensitivity/results.json'))['pools']['h27']['arms'];print(a['seed0']['m23']['top10'],a['exact']['m23']['top10'])"
$P -c "import json;[print(p,len({json.dumps(json.load(open(f'results/h21/pca-solver-sensitivity/axes/{p}/{a}/m23.json'))['axes']) for a in ['seed0','exact','seed1','seed2','seed3','seed4']})) for p in ['h21b','h27x3']]"
$P -c "import json;c=json.load(open('results/h21/chance-floor/chance.json'));print(c['simlingo']['null2']['best_size'],c['simlingo']['null2']['best_size_mean'],c['uniad']['null2']['best_size'])"
$P -c "import json;print(json.load(open('results/h21/h27-three-seed-bca/results.json'))['gap_h21b_minus_three_seed']['m23'])"
$P -c "import json;print(json.load(open('results/h21/top10-secondary/top10.json'))['h27']['rows']['B3_behaviour'])"
$P -c "import json;print(json.load(open('results/h21/h27-three-seed-rank-transfer/results.json'))['statistics'])"
$P -c "import json;r=json.load(open('results/h21/h27-three-seed-resample-key/results.json'));print([(c['key'],c['lower']) for c in r['families']['C'] if c['statement'].startswith('m23 floor ratio, three')])"
$P -c "import json;r=json.load(open('results/h21/h27-three-seed-metric-admission/results.json'));print(r['readings']['3']['slices']['A5/W0/J-RA10']['pedestrians']['share'])"
$P -c "import json;q=json.load(open('results/h21/h27-three-seed-seed-repeat/results.json'))['part2']['cells'];print({p:{k:v['floor']['best_size_mean']/d['route']['floor']['best_size_mean'] for k,v in d.items()} for p,d in q.items()})"
grep -n "41570198\|23:03" results/h21/freeze-provenance.md; git log --reverse --format='%h %ad' -- docs/research/experiments/f2d-dev-simlingo/cache_methods.py | head -1
PYTHONPATH=src $P scripts/check_sealed_imports.py
```
