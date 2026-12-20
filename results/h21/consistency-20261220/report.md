# Consistency pass round 4: findings, STATUS and the NeurIPS mock paper against results since round 3

**No new computation.** This pass read each source below and the matching sentence in `research/findings.md`,
`docs/STATUS.md` and `docs/mock-paper/neurips/main.tex` (main.tex at 1ddc621e, review round 38; STATUS as last
updated 2026-12-19 20:46 PT; branch base `origin/main` 9a66bec2). Where a committed `results.json`, `compare.json`,
`lopo.csv` or `counts.json` held a value, it was recomputed with a one-line Python read (commands at the end);
"copied" means read from the report and not recomputed. Nothing was scored, refit or selected. Only
`research/findings.md` was edited. `docs/mock-paper/`, `docs/paper/`, `docs/STATUS.md`, `gaps/sealed/` and UniAD
data were not touched.

This round ran in three sessions. The first two stopped at usage limits; the first committed part of the findings
fixes (09c02d24), and the second's commits were lost. This session merged `origin/main`, checked every inherited
edit against its source (all reproduce, listed under "Inherited fixes"), and redid the rest.

Scope. Results first committed after round 3 (`git log --since=2026-12-19 -- results/ research/ docs/mock-paper/`):
D27 `h27-three-seed-robust` (checked again; round 3 covered it), D28 `d27-repro`, D29 `h27-three-seed-sens`, D30
`h27-pair-influence`, D31 `h27-three-seed-resample-key`, D32 `h27-three-seed-metric-admission`, D33
`h27-three-seed-seed-repeat`, and, landed since the brief was written, D34 `h27-three-seed-bca`, D35
`h27-three-seed-rank-transfer`, D36 `h27-three-seed-unit-size` and `grid-shares-merged` (review r37's count). Also
reviews r33 to r38 and citation audits r24 to r30.

## Counts

| | Findings | STATUS | Mock paper | Total |
|---|---:|---:|---:|---:|
| Claims checked | 31 | 5 | 6 | 42 |
| Number wrong (rounding) | 3 | 0 | 0 | 3 |
| Label wrong (measured, descriptive, "clear") | 2 | 1 | 0 | 3 |
| Overstatement or scope | 0 | 1 | 0 | 1 |
| Omission (a fact that changes the reading) | 2 | 2 | 1 | 5 |
| Fixed in findings this session | 7 | | | 7 |
| Listed for their owners (not edited) | | 4 | 1 | 5 |

Every value that a committed file holds was recomputed, and all match their reports at the reports' precision. Three
printed findings numbers were rounded wrongly from the stored value (F14, F19, F29). No number is wrong in the mock
paper.

## Findings (`research/findings.md`)

Line numbers are after this session's edits (08705d11).

| # | Result | Source | Findings says | Source value | Verdict | Change |
|---|---|---|---|---|---|---|
| F1 | D27 gap | `h27-three-seed-robust/results.json` `A.rows.m23` | +0.67 [−0.21, +1.38]; two-seed −0.70 [−1.70, −0.16] (:58-60) | 0.6706 [−0.2124, 1.3848]; [−1.7035, −0.1604] (recomputed) | match | none |
| F2 | D27 Part B | same, `B.three_seed.rows.B3_infraction` | no longer clears B3-behaviour under either metric | +0.028 [−0.034, +0.077], +0.014 [−0.032, +0.067] (recomputed) | match | none |
| F3 | D27 Part C | same, `C.decomposition` | 70% of the drop, 112% of the rise | 0.700, 1.117 (recomputed) | match | none |
| F4 | D28 counts | `d27-repro/compare.json` | 207 numbers, 199 within tolerance, 8 noise (5 interval ends, 3 per-unit floor ratios), none mismatch (:65-69) | 207; match 199, noise 8; noise keys 5 `.lo`/`.hi` and 3 `C.*.ratio` (recomputed) | match | none |
| F5 | D28 gap | same, `A.m23.gap.*`; report Answer | +0.668 [−0.242, +1.429], "includes" on all five runs; 2 of 33 differ | 0.668 [−0.242, 1.429]; `facts_equal` 31 of 33 (recomputed); five-run label copied | match | none |
| F6 | D28 label | `d27-repro/protocol.md` header | "descriptive reproduction, not a new post hoc check" | "**Descriptive.**" | match | none |
| F7 | D29 grid | `h27-three-seed-sens/results.json` `family_1` | holds at W 50 for k 5 to 15; breaks only at W 20 / k 5 (1.44, recorded from D17) (:77-79) | label `stable` rescored; W20_k5 m23 ratio 1.4398 (recorded there) | match | none |
| F8 | D29 folds | same, `family_2.folds` | 1.93 fixed, 1.27 refit; drop 28: 2.14 fixed, 2.79 refit | 1.93, 2.14 (recomputed); 1.27, 2.79 recorded from D15 | match | none |
| F9 | D29 B3-infraction | same, `family_2.folds.*.primary.rows.B3_infraction` | clears when seed 28 is dropped (+0.039 [+0.003, +0.087]) | drop 28 [+0.003, +0.087]; drop 29 lower end +0.0019, "on the edge band" (report) | **omission** | edge-band fold added (:81-83) |
| F10 | D30 verdicts | `h27-pair-influence/results.json` `pools.h27x3` | "spread"; top 3 move 0.032, 0.053, 0.24 under 0.099, 0.144, 0.81; same under re-evaluated admission (:194-201) | drops 0.0316, 0.0531, 0.2411; h 0.0986, 0.1437, 0.8086; mode R all "spread" (recomputed) | match | none |
| F11 | D30 PedestriansOnRoad pairs | same, `pedestrians.pairs` | f2d-86 lowers the ratio by 0.098; removing f2d-85 raises lead +0.031, +0.038 and ratio +0.34 | +0.0979; −0.0310, −0.0384, −0.3445 (influence = full − without; recomputed) | match | none |
| F12 | D30 joint removal, shares | same, `pedestrians.joint_removal`; `verdict_quantities` | ratio 2.78 to 1.48, lead +0.085 to −0.004; top pair 17-21% | 1.4826, −0.0040; shares 0.171, 0.206 (recomputed) | match | none |
| F13 | D31 reading | `h27-three-seed-resample-key/results.json` `survival.scenario` | 0 of D27's 10 pair-key separations survive the scenario key (:221-223) | kept 0, lost 10, new 1 (recomputed) | match | none |
| F14 | D31 scenario gap | same, `families.C` | m23 three seeds − H21b, scenario key [−0.68, +1.44] | [−0.6748, +1.4408] (recomputed); the report's Answer prints −0.68 from its table's −0.675 | **number (rounding)** | −0.68 → −0.67, dated note (:224-225) |
| F15 | D31 new separation | same, `families.A` | query-mean − B3-behaviour +0.059 [+0.002, +0.148], bootstrap median, marginal | median 0.0593 [0.0023, 0.1479], marginal true (recomputed) | match | none |
| F16 | D31 label | same, `label`; report header | "post hoc, protocol 9b69fe7b, measured" | "post hoc, exploratory, descriptive" | **label** (descriptive missing) | "descriptive" added (:221) |
| F17 | D32 reading 1 | `h27-three-seed-metric-admission/results.json` `readings.1` | leads in all 72 A0 / A1 / A5 cells; "fails in a slice" at A2 to A4 (−0.001, near tie) | 54 cells not above, all A2-A4; slice lead −0.0014 (recomputed) | match | none |
| F18 | D32 reading 2 | same, `readings.2`; `grid-shares-merged/counts.json` | 118 of 144; B3-infraction 113, m23 19, query-mean 11; merged 49 of 80 (61%) | 118, 113, 19, 11; 49/80 = 0.6125 (recomputed) | match | none |
| F19 | D32 reading 3 | same, `readings.3` | ratio 2.47, 2.60, 1.57; PedestriansOnRoad share 0.37 to 0.64 | 2.4702, 2.6002, 1.5656; A5 share 0.3646, A1 0.6387 (recomputed); the report prints 0.37 | **number (rounding)** | 0.37 → 0.36, dated note (:175-177) |
| F20 | D32 reading 4 | same, `readings.4` | gap includes 0 in every one-factor cell (A1 at the edge), negative at A2 to A4 (−0.24, −0.15) | A1 edge, lower −0.0172; −0.2409, −0.1458 (recomputed) | match | none |
| F21 | D32 scope sentence | report, "In plain words" and Reading 2 | three m23 readings hold where PedestriansOnRoad is admitted; "no row clears" breaks in slices that keep it | slice clearings at A5, W1, W2 | match (fixed in 09c02d24) | none |
| F22 | D33 Part 1 | `h27-three-seed-seed-repeat/results.json` `part1.readings`; protocol :85-87, :188-189 | every row groups seed copies above random, and m23 sits between the logs, both marked "clear" | R1-random "agrees", `clear` true; R1-m23 "between", which the protocol calls descriptive; the findings line "states only the clear readings" | **label** | m23 clause cut, dated note (:146-148) |
| F23 | D33 floor and ratio | same, `part2.cells`, `part2.shifts` | floor ×1.25 to ×1.60; m23 ratio −0.53 to −0.98; floor carries every cell | factors 1.2496 to 1.6047; shifts −0.528 to −0.975; carrier "floor" in all six (recomputed) | match | none |
| F24 | D33 gap | same, `part2.paired_gap_three_minus_h21b` | +0.36 to +0.56, includes 0 | 0.361, 0.419, 0.561, all "includes" (recomputed) | match | none |
| F25 | D33 R3 | same, `part3.pools.*.decomposition` | lead 0.38 and 0.57 (one seed), 0.34 and 0.63 (whole pairs), "clear" | 0.380, 0.572, 0.339, 0.632; lead `clear` true, ratio `clear` false (recomputed) | match | none |
| F26 | seed-repeat bullet | same | "D33's control matched on failing routes gives 0.34" (:141) | 0.339 | match | none |
| F27 | D34 | `h27-three-seed-bca/results.json` | m23 above 1 under all three (BCa [2.40, 3.57], basic [2.43, 4.04]); gap −0.67: percentile [−1.38, +0.21], basic [−1.55, +0.04], BCa [−1.68, −0.10] (:95-100) | all match (recomputed); the BCa upper end 3.57 has `unstable` true (level 0.9997), and the header says "post hoc, descriptive" | **omission** (unstable end) and **label** (descriptive) | both added |
| F28 | D35 | `h27-three-seed-rank-transfer/report.md`, Answer; protocol :111-112 | no line | R1 "no conclusion"; a line only if R1 is clear | correct to leave out | none |
| F29 | D36 | `h27-three-seed-unit-size/results.json` | +0.090 of +0.085, +0.043 of +0.057; small-axis shares −0.17 and 0.24; 0.57, 0.29; 0.655 of 0.663; 1.58, 2.10 (:204-213) | PedestriansOnRoad gap shares 1.0627, 0.7583; small −0.1648, 0.2375; U_score 0.5654, 0.2853; supply 0.6545 of 0.6627; le10 1.5839, 2.0957 (recomputed) | **number (rounding)**: −0.1648 prints −0.16; the report prints −0.165 | −0.17 → −0.16, dated note |
| F30 | merged grid shares (r38) | `grid-shares-merged/counts.json` | 10% (10 of 104), 91% (95 of 104), 75% (42 of 56) (:159-161) | 0.0962, 0.9135, 0.75 (recomputed) | match | none |
| F31 | two-seed scope labels | `metric-admission-sensitivity`, `pair-influence`, `resample-key` reports | "two-seed H27" on the drop, the "mixed" pair reading and the scenario-key B3-infraction interval | all three ran before seed 29 (H27 = seeds 27 + 28) | match (fixed in 09c02d24) | none |

### Inherited fixes (09c02d24), each checked against its source this session

- D28 line added (F4-F6).
- D29 sentence: R1 to R3 spelled out; 1.44 and 1.27 marked "recorded"; the both-directions clause (2.14 against 2.79);
  B3-infraction clearing when seed 28 is dropped (F7-F9).
- D30: the sign of `f2d-86`'s effect ("lowers the ratio most (by 0.098)", where the old text read "(−0.098)"),
  `f2d-85`'s values, and the five-pair joint removal (F11, F12).
- D31: the scenario key's one new marginal separation (F15).
- D32: the overstatement "every reading holds while PedestriansOnRoad is admitted" corrected (F21); the "between the
  bars" wording for 1.57.
- D33: 1.61 → 1.60 (the report's Answer rounds a stored 1.6047; its table prints ×1.60); the "clear" labels; the
  0.34 control in the seed-repeat bullet (F23-F26).
- "Two-seed H27" scope on three older two-seed results (F31).

## STATUS (`docs/STATUS.md`, not edited)

| # | Line | Says | Source | Verdict | Corrected text |
|---|---|---|---|---|---|
| S1 | :34-35 | "every m23 reading holds while that unit is scored and breaks when only CustomObstacles is admitted (D32)" | D32 report, Reading 2 and 3: m23 clears B3-behaviour in 19 A5 cells; "no row clears B3-behaviour" breaks in A5, W1 and W2 slices, which all keep PedestriansOnRoad; its dominance is "weakened" in A5 and W1 | **overstatement** (the same one findings fixed in 09c02d24) | "m23's point lead over B3-behaviour, its floor ratio at the held level and its positive gap over H21b hold in every cell that scores that unit and all go when only CustomObstacles is admitted (D32)" |
| S2 | :36-37 | "D28: 199 of 207 numbers within tolerance, 8 bootstrap noise" | `d27-repro/compare.json`: 5 of the 8 are bootstrap interval ends, 3 are per-unit floor ratios (permutation noise) | **label** | "8 Monte Carlo noise (5 bootstrap interval ends, 3 floor ratios)" |
| S3 | :35-36 | "Its gap to H21b, +0.67 [-0.21, +1.38], includes 0 under route, pair and scenario resampling (D31) and with seed copies counted once (D33)" | D34 (landed 2026-12-20 00:43, after this entry): BCa gives H21b − three seeds [−1.68, −0.10], which excludes 0; no coverage test has scored a correction on a paired gap | **omission** (stale) | add: "; a BCa interval excludes 0 (D34), and no coverage test covers a paired gap" |
| S4 | :38-40 | "Next (Jerry): whether to drive H27 seeds 30 and 31 ... to separate 'seed 29 high' from '27+28 low'" | D29 (fold 27 + 28 reads 1.93 on fixed three-seed groups against 1.27 refit); reviews r35, r36, r37 carry the same open item | **omission** | add: "such a run needs a fixed-groups reading as well as refits (D29)" |
| S5 | :33, :38 | D27-D33 "all post hoc and descriptive"; "Review r34 and cite audit r25 found no wrong number" | D28's protocol calls it a descriptive reproduction (the paper does not count it as a post hoc check); reviews r35-r38 and audits r26-r30 have landed since | minor: label and stale | "D27 and D29-D33 post hoc, D28 a descriptive reproduction"; refresh the review line |

## Mock paper (`docs/mock-paper/neurips/main.tex` at 1ddc621e, not edited)

| # | Line | Printed | Source | Verdict |
|---|---|---|---|---|
| P1 | 706-708, 1481-1483 | m23's three-seed minus H21b gap "includes 0" (`\ci{+0.67}{-0.21}{1.38}`, post hoc, groups fixed) | D27 (percentile), match. D34: basic [−1.55, +0.04] includes 0, BCa [−1.68, −0.10] does not; "Nothing has tested a correction on the paired gap" (`h27-three-seed-bca/report.md`, Answer R3 and "How far to trust") | numbers match; **omission**: the reading depends on the interval method. Optional addition after `:707`'s interval: "(a percentile interval; a bias-corrected one excludes 0, and no correction has been tested on a paired gap)". Printing it adds D34 to the post hoc count (36 → 37) and moves the Timeline row (r37's rule). The next review's call. |
| P2 | 1329-1330 | "Held fixed (post hoc), the three-seed groups give m23 1.93 on seeds 27 and 28, against 1.27 with groups fit on those seeds." | as F8 | match |
| P3 | 1922-1925 | infraction log's lead held in 94% (91%) dev, 75% (75%) two-seed H27, 67% (66%) over m23; three seeds 78% (61%), "never under the plan's units and weighting" | as F18, F30; B3-infraction clears in none of the 8 A0 / W0 cells (D32 report, Reading 2) | match |
| P4 | 982, 1812, 2028, 2151 | "36 post hoc checks" | recount below | match |
| P5 | 997 (tag), 990-991 (printed) | "an independent scorer has matched one row of the comparison"; the tag says D28 reproduced D27's three-seed numbers | `rescore-final/report.md`; `d27-repro/report.md` | match (r35's scope holds) |
| P6 | (none) | D30, D31, D33, D34, D35, D36 | | not printed, so not counted. Section 6's "rests mostly on one pair" is scoped to H21b (r32 concern 213); D30's "spread" is the three-seed pool and does not contradict it. |

**Post hoc count.** Section 6's tag (`:976`) lists 35 folders under `results/h21/` plus `results/h27/fixed-units` = 36,
and every one holds a `protocol.md` (checked with `test -f`). The three-seed checks counted are D27, D29 and D32, the
ones with a printed result. D28 is cited only in a tag and printed nowhere, `grid-shares-merged` is a recount without
a protocol, and D30, D31 and D33-D36 are not printed. So 36 stands, as printed at `:982`, `:1812`, `:2028`, `:2151`.

## Reviews r33-r38 and citation audits r24-r30

- **Reviews.** Every review read `research/findings.md` without editing it. The one finding about this file, r37's
  open item "merged grid shares are missing outside the paper", was closed by r38 (F30 checks the numbers r38 added).
  The r35-r37 open item on seeds 30 and 31 is S4 here. r38's open items for r39 (Gupta et al. and Fail2Drive's
  no-training rule, labelled extras, `selection-inflation/report.md`'s limit, the Timeline rule) concern the paper or
  reports, not findings, and are left to their owners.
- **Citation audits.** r24 to r30 edit docstrings, reports, `VARIANTS.md` notes and `docs/WHAT_BROKE.md`, and found
  no result number wrong. `research/findings.md` cites no external work, and the j-methods it names (j40-j77, j71,
  j138, j193, j194) are named for results, not attributions. So no audit changes a findings sentence.

## Result-report rounding (for each report's owner, not edited)

These reports print a rounding that a second reader would copy wrongly; the stored value is right in each case.

- `h27-three-seed-resample-key/report.md:27`: "scenario [−0.68, +1.44]"; stored −0.6748 (−0.67). Its table (`:136`)
  gives −0.675.
- `h27-three-seed-metric-admission/report.md:23, :142, :156`: A5 share "0.37"; stored 0.3646 (0.36).
- `h27-three-seed-seed-repeat/report.md:30`: "1.25 to 1.61"; stored maximum 1.6047 (1.60), as its own table prints.

## Unverified

- D28's "includes on all five runs" and the edge-band labels behind its 2 of 33 differences were copied from its
  report, not recomputed (only the main run's numbers are in `compare.json`).
- D29's recorded W 20 cells (D17) and refit fold ratios (D15) were not reread at their source.
- Whether P1's addition fits the page budget was not built or tested (no `tectonic` run here).
- The second session's lost commits could not be read, so this session cannot say whether it found anything beyond
  the caller's note (D29-D33 scope, labels and rounding; the D32 0.36 share). Everything in that note is covered above.

## Commands

```bash
L=~/autoresearch-local; wt=$L/wt/20261220-055336-4101
git clone -q --local $L/land $wt && cd $wt && git fetch -q $L/land lw/20261220-055336-4101:lw/20261220-055336-4101
git checkout -q lw/20261220-055336-4101; git merge --no-edit origin/main   # findings.md conflict, both sides kept
git log --since=2026-12-19 --name-only --format='' -- results/ research/ docs/mock-paper/ | sort -u
git log --reverse --format='%h %ad' --date=format:'%Y-%m-%d %H:%M' -- results/h21/<folder> | head -1   # per folder
grep -n -i 'findings' results/h21/<folder>/protocol.md                                                   # per folder
sed -n 976p docs/mock-paper/neurips/main.tex | grep -o 'results/h21/{[^}]*}'   # then test -f <dir>/protocol.md
P=/opt/miniconda3/bin/python
$P -c "import json;c=json.load(open('results/h21/d27-repro/compare.json'));print(c['verdicts'],c['facts_equal'],[n['key'] for n in c['numbers'] if n['verdict']=='noise'])"
$P -c "import json;r=json.load(open('results/h21/h27-three-seed-sens/results.json'));[print(k,v['primary']['rows']['m23']['ratio'],v['primary']['rows']['B3_infraction']['minus_B3_behaviour']) for k,v in r['family_2']['folds'].items()]"
$P -c "import json;p=json.load(open('results/h21/h27-pair-influence/results.json'))['pools']['h27x3'];print(p['pedestrians'],p['verdict'],p['half_widths'])"
$P -c "import json;r=json.load(open('results/h21/h27-three-seed-resample-key/results.json'));print([(c['key'],c['lower'],c['upper']) for c in r['families']['C'] if c['statement'].startswith('m23 floor ratio, three')],r['survival']['scenario']['counts'])"
$P -c "import json;r=json.load(open('results/h21/h27-three-seed-metric-admission/results.json'));print(r['readings']['3']['slices']['A5/W0/J-RA10']['pedestrians']['share'],r['readings']['2']['three_seed'],r['readings']['4']['slices']['A2/W0/J-RA10'])"
$P -c "import json;r=json.load(open('results/h21/h27-three-seed-seed-repeat/results.json'));print(r['part1']['readings'],r['part2']['readings'],r['part3']['readings'])"
$P -c "import json;r=json.load(open('results/h21/h27-three-seed-bca/results.json'));print(r['pools']['three_seed']['ratios']['m23'],r['gap_h21b_minus_three_seed']['m23'])"
$P -c "import json;p=json.load(open('results/h21/h27-three-seed-unit-size/results.json'))['pools'];print(p['h27x3']['gaps']['rank_averaged']['B3_behaviour']['size'],p['h21b']['rows']['m23']['units']['F2D_PedestriansOnRoad']['share_of_row'])"
$P -c "import json;r=json.load(open('results/h21/h27-three-seed-robust/results.json'));print(r['A']['rows']['m23']['three_minus_h21b'],r['B']['three_seed']['rows']['B3_infraction'])"
cat results/h21/grid-shares-merged/counts.json
PYTHONPATH=src $P scripts/check_sealed_imports.py
```
