Supported 50 / wrong 1 / unsupported 0 (`recount.py`: 51 claims in the printed text of the NeurIPS mock added or changed since F5).
# Fact check F7: the NeurIPS mock paper, text changed since fact check F5

Post hoc, descriptive. Branch `lw/20261226-024350-10287`, read at main c758ef60. F5
(`results/h21/factcheck-mock-20261225/`) landed at fb45acbd and judged main.tex as it stood at dacf1307 (r54 and r55). This
check judges every printed sentence of `docs/mock-paper/neurips/main.tex` that `git diff fb45acbd c758ef60` adds or changes.

**Scope.** The range holds three reviews, not two. Review r56 (f53e8b8e) landed in merge 6b944155, the first parent of F5's
merge 3de363be, so F5 never judged it. r56 printed D50, code audit r42's twelve-seed rereading and "On the primary pool" in the
D49 sentence. Review r57 (2b8aef4b) printed D51. Review r58 (5d258df8) printed D52, rewrote the seed-cut scorer sentence and
printed code audit r44's middle-run terms. All three raised the post hoc count, to 50, 51 and 52, in five places. The rest
of the diff is source-tag comments, which are not printed and are not judged.

## Method

The method is F5's. A claim is one printed statement and can hold several numbers. **S** means supported, **W** wrong and **U**
unsupported. A number is S when the source value rounds to it at the printed precision; an inequality is judged on the unrounded
value. Nothing is rerun: every value is read from the committed file that the sentence rests on.

`recount.py` reads main.tex at c758ef60 with `git show` and, for each claim, asserts that the printed words are on the named line
or the next two printed lines. It names each source as file:line; for a JSON value this is the line that holds its key, and for
scalars it asserts that the value is on that line. It then runs three checks and stops if one fails:

1. **Coverage.** Every changed printed line must be reached by a row or be named as layout. Result: 29 changed printed lines,
   28 reached by a row, 1 layout (1785, the unchanged end of the D49 sentence, which r56 split from the next sentence), 0 left.
2. **The count.** 52 reported checks are recounted from the repository, as F5's part R did for 49: the 41 folders in Section 6's
   tag plus `results/h27/fixed-units`, D44, D45, H28's second round and D46 to D52, each with its protocol file and each named on
   a printed line. "At least eight" unreported: r54's eight are still unprinted, and D53 (protocol 4e1aa9bb, 2026-12-25 21:35 PT,
   after r58) is also unprinted, so nine are unreported now. For D46 to D52, git order is checked: each protocol was committed
   alone, after H28's result (6bbb8252, 2026-12-24 01:48 PT) and before its `run.py`.
3. **Fixes.** The wrong phrase must be in c758ef60 and gone from the working tree's printed lines, and the fix and its
   `% fact check 2026-12-26 (F7)` tag must be there. Result: passes.

Method of the 51 rows: 35 read from committed result files, 7 quoted from the file that holds the words, 8 counted from the
repository and its git log, 1 from git order alone. Four rows re-read numbers that F5 had already judged, because their
sentence changed around them (lines 1741 and 1765).

## Counts

| Text (lines at c758ef60) | Claims | S | W | U |
|---|---:|---:|---:|---:|
| Section 4.2, the post hoc count (722) | 2 | 2 | 0 | 0 |
| Section 6, limits list (1144-1148) | 3 | 3 | 0 | 0 |
| Appendix E, H28 paragraph: r42, D46-D52 header, scorer rule, D52, D49, D50, D51, r44 (1741-1803) | 41 | 40 | 1 | 0 |
| Appendix G, many intervals (2298) | 3 | 3 | 0 | 0 |
| Appendix H, Timeline row (2560) | 1 | 1 | 0 | 0 |
| Checklist item 7 (2696) | 1 | 1 | 0 | 0 |
| **Total** | **51** | **50** | **1** | **0** |

No printed number is off by more than its rounding. The one W is a worded claim that says more than its source.

## W, with the fix

| Where | Printed | Source and value | Fix |
|---|---|---|---|
| main.tex:1770-1771 (Appendix E, D52) | "with the same pairs resampled at every size" | `results/h21/d52-h28-seed-count/results.json` `subsets.*.pairs`: 100 pairs on 24 subsets, 99 on the 7 subsets drawn only from seeds 28 to 30 (28, 29, 30, 28+29, 28+30, 29+30, 28+29+30; first at `results.json:212`). The protocol says a pair whose routes were all lost on the subset's seeds is absent (`docs/research/experiments/d52-h28-seed-count/protocol.md:69`); code audit r45 names the pair, `f2d-59` (`results/h21/code-audit-20261225-r45.md:187`) | "with the same pairs resampled at every size (100, or 99 on the seven subsets drawn only from seeds 28 to 30)" |

Review r58 saw the 99 (its concern 372) and dropped "100" from D52's proposed "the same 100 pairs", but it kept "the same pairs".
On 7 of the 31 subsets the set of resampled pairs is not the same, so the sentence still says more than `results.json`. The fix
takes code audit r45's wording for the same phrase in D52's report (proposal 3, `results/h21/code-audit-20261225-r45.md:240-241`),
so the paper and the report can say the same thing once r45's proposal is applied. Only line 1771 and one new tag line change.
The fix keeps r58's choice to state the fact and not the untested "because".

## Notes that need no fix

- **"At least eight not" is now nine.** D53 (`docs/research/experiments/d53-h28-run-count/`, protocol 4e1aa9bb) came after r58
  and is printed nowhere. "At least eight" stays true. If review r59 prints D53, every count (722, 1148, 2298, 2560, 2696) moves
  to 53 and Section 6's tag gains D53.
- **"Audits' rereadings of D46 to D49" (2298).** Each is printed with "code audit": r38 on D46 (1765), r41 on D47 (1779), r40 on
  D48 (1836) and r42 on D49 (1741). Code audit r44's terms for D51 (1802) are points, not intervals, so they add nothing to an item
  about uncorrected intervals; r58's tag says the same.
- **"Three quarters" (1791)** is D50's top-two share, 0.740, judged at a precision of one quarter.
- **"0.000" (1797)** is the route-level caption minus the infraction log, -0.000169, which rounds to zero.
- **"On the primary pool" (1787)**, which r56 added: on seeds 27 to 31 the largest move is 0.0126 (caption minus m23, both
  readings), and no word changes. On seeds 30 and 31 caption minus m23 moves by up to 0.029, so the qualifier is needed.

## Build

Built with tectonic 0.17.0 from the working tree: 29 pages, 0 undefined references, 0 overfull boxes, 8 underfull boxes. The same
build of c758ef60 gives 29 pages and 8 underfull boxes, and its text equals the committed PDF on every page. The body ends on
page 9 with the same text as before (pdftotext, page 9 identical), and the references start on page 10. Pages 19 to 22 change:
the fix adds one line to the D52 sentence, and the next three page breaks move by that line. The committed
`mock-paper-neurips.pdf` is this build.

## Not verified, and limits

- Quoted claims show that the source holds the words. They do not re-derive what the source itself measured.
- Nothing was rerun. Each number is read from D49 to D52's `results.json`, code audits r38, r42 and r44, H28's
  `read-s30-31.json` and D46's `results.json`. Code audit r45 recounted D52 with separate code; F7 did not repeat that.
- The count rests on F5's recount of 49 at 7f65f8a6 and on the tags as they stand. F7 rechecked that the 49 plus D50 to D52 each
  have a protocol and a printed name, and that r54's eight are still unprinted. It did not reread the 49 checks themselves.
- No UniAD file, nothing under `gaps/sealed/` and nothing under `docs/paper/` was opened.
- Review r59 edits main.tex in parallel. If it lands first and changes lines 1741-1803, `recount.py`'s `BASE` must move forward
  and the coverage check will list any new sentence.

## Commands

```bash
git diff -U0 fb45acbd origin/main -- docs/mock-paper/neurips/main.tex
PYTHONPATH=src /opt/miniconda3/bin/python results/h21/factcheck-mock-20261226-f7/recount.py > results/h21/factcheck-mock-20261226-f7/recount.txt
cd docs/mock-paper/neurips && tectonic --keep-logs --outdir $TMPDIR/f7build main.tex && cp $TMPDIR/f7build/main.pdf mock-paper-neurips.pdf
pdfinfo $TMPDIR/f7build/main.pdf; grep -c Underfull $TMPDIR/f7build/main.log; pdftotext -f 9 -l 9 ...   # page and box checks
python scripts/check_sealed_imports.py
```

## Rows

`claims.tsv` holds every row with its method and note; `recount.txt` is the run's output.

### Sentences

| Id | Where (line at c758ef60) | Sentence as printed |
|---|---|---|
| T01 | Section 4.2, main.tex:722 | So are Section 6's 52 dev-pool and fresh-seed checks, none corrected. |
| T02 | Section 6, main.tex:1148 | Post hoc checks add more, all descriptive: 52 reported here and at least eight not. |
| T03 | App. E, H28, main.tex:1741 | ...there too the interval includes 0 without CustomObstacles (...) or without FullyBlocked (+0.054 [-0.002, 0.119], whose lower end is above 0 in six of twelve bootstrap seeds, code audit), and, post hoc, with the five-seed groups and units (+0.003 [...]) |
| T04 | App. E, H28, main.tex:1758 | D46 to D52 name seven checks made after H28's result, each with a protocol committed before its code and a report under results/h21/. |
| T05 | App. E, H28, main.tex:1764 | This range and the +0.003 above follow the scorer: after a seed cut it skips each group of behaviour's that equals an earlier one, so the first group the cut leaves empty keeps its place and matches nothing. |
| T06 | App. E, H28, main.tex:1765 | Keeping the five-seed pool's first ten groups instead gives -0.009 to +0.006 and +0.012 [-0.022, 0.057] (code audit, post hoc), every interval again including 0. |
| T07 | App. E, H28, main.tex:1768 | Post hoc (D52), on all 31 subsets of the five seeds, scored with the five-seed groups and units, every interval of the lead includes 0, and the five-seed point lies "inside the spread" of each smaller size. |
| T08 | App. E, H28, main.tex:1769 | The interval "shrinks slower than 1/sqrt(seeds)", in its plan's words (mean width 0.124 on one seed and 0.089 on five; slope -0.19 on log scales, against -0.5), with the same pairs resampled at every size. |
| T09 | App. E, H28, main.tex:1771 | On top-10 the lead is above 0 on 27 of the 31. |
| T10 | App. E, H28, main.tex:1771 | Dropping every emptied group instead moves no subset's lead by more than 0.010 and changes no interval's word. |
| T11 | App. E, H28, main.tex:1787 | On the primary pool, leaving out one seed moves either contrast by at most 0.013 and changes neither word. |
| T12 | App. E, H28, main.tex:1790 | Post hoc (D50), the lead "rests on a few pairs", in its plan's fixed words: leaving out one of the 100 pairs keeps it between +0.013 and +0.031, but two FullyBlocked pairs hold up three quarters of it, and without three of that type's four pairs it is -0.034, mostly because one of behaviour's one-route groups then matches half of what is left of the unit. |
| T13 | App. E, H28, main.tex:1792 | CustomObstacles' ten pairs pull both ways: six hold the lead up and four hold it down. |
| T14 | App. E, H28, main.tex:1793 | These are points with the groups held fixed, without intervals. |
| T15 | App. E, H28, main.tex:1795 | Post hoc (D51), counted by distinct scenarios (slice and twin kept apart), the primary lead stays at +0.021 with a wider interval ([-0.049, 0.072]), "position kept" in its plan's words; the plan's headline, "sign flips", comes only from caption minus the infraction log, which moves from 0.000 to +0.004 [-0.030, 0.042]. |
| T16 | App. E, H28, main.tex:1797 | FullyBlocked's term turns from +0.014 to -0.009, mostly because that one-route group of behaviour's then stands for one of the unit's four scenarios, and CustomObstacles' grows from +0.027 to +0.043, more than the whole lead. |
| T17 | App. E, H28, main.tex:1801 | The caption's terms come from its two middle runs of six, which change between the two ways of counting; with the route level's two kept, the terms are -0.011 and +0.035 (code audit). |
| T18 | App. E, H28, main.tex:1802 | On top-10 the lead stays above 0 unless slice and twin are merged as well (+0.087 [-0.023, 0.172]). |
| T19 | App. G, main.tex:2298 | The 52 post hoc checks reported here, at least eight more of the dev pool and fresh seeds that are not, H27b's descriptive readings and its recount, and H28's secondary, order-free and group-order readings and audits' rereadings of D46 to D49 add more. |
| T20 | App. H (Timeline), main.tex:2560 | 2026-12-25 & 52 reported post hoc checks of the dev pool and fresh seeds since 2026-12-07, and H27b's recount |
| T21 | Checklist 7, main.tex:2696 | The 42 final intervals, those of the 52 reported post hoc checks and at least eight unreported ones, H27b's and H28's are not corrected for each other (Section 6). |

### Claims

| Id | Sentence | Claim | Printed | Source value | Source file:line | Verdict |
|---|---|---|---|---|---|---|
| C001 | T01 | 52 dev-pool and fresh-seed post hoc checks reported | 52 dev-pool and fresh-seed checks | 52 reported (41 listed + fixed-units + D44, D45, H28 round 2 + D46-D52; protocols present True; unnamed []) | main.tex:1131 (folder tag), main.tex:718 (r54's eight); protocol files; docs/research/experiments/d5{0,1,2}-*/protocol.md:1 | S |
| C002 | T01 | none corrected: D50-D52, the three added, make no multiplicity correction | none corrected | each protocol says so | docs/research/experiments/d50-h28-pair-influence/protocol.md:79; docs/research/experiments/d51-h28-pair-collapsed/protocol.md:138; docs/research/experiments/d52-h28-seed-count/protocol.md:98 | S |
| C003 | T02 | 52 reported here | 52 reported here | 52 reported (41 listed + fixed-units + D44, D45, H28 round 2 + D46-D52; protocols present True; unnamed []) | main.tex:1131 (folder tag), main.tex:718 (r54's eight); protocol files; docs/research/experiments/d5{0,1,2}-*/protocol.md:1 | S |
| C004 | T02 | at least eight not reported | at least eight not | 8 of r54's 8 still unprinted with protocols; D53 (protocol 4e1aa9bb, 2026-12-25 21:35 PT) unprinted True; so 9 unreported | main.tex:1131 (folder tag), main.tex:718 (r54's eight); protocol files; docs/research/experiments/d5{0,1,2}-*/protocol.md:1; docs/research/experiments/d53-h28-run-count/protocol.md:1 | S |
| C005 | T02 | all descriptive: the three added (D50-D52) say descriptive in their protocol headers | Post hoc checks add more, all descriptive | {'d50-h28-pair-influence': True, 'd51-h28-pair-collapsed': True, 'd52-h28-seed-count': True} | docs/research/experiments/d5{0,1,2}-*/protocol.md:3 | S |
| C006 | T03 | seeds 30+31 without CustomObstacles | +0.012 -0.031 0.076 | 0.0120 -0.0312 0.0760 | results/h28/read-s30-31.json:353 | S |
| C007 | T03 | seeds 30+31 without FullyBlocked | +0.054 -0.002 0.119 | 0.0541 -0.0018 0.1191 | results/h28/read-s30-31.json:360 | S |
| C008 | T03 | its lower end is above 0 in 6 of 12 bootstrap seeds (seed 0, seed 42, seeds 1-10) | whose lower end is above 0 in six of twelve bootstrap seeds, code audit | above 0 at seeds ['1', '2', '3', '6', '8', '42'] (6 of 12); word differs from seed 0 in ['42', '1', '2', '3', '6', '8'] | results/h21/code-audit-20261224-r42/compare.txt:57, results/h21/code-audit-20261224-r42/compare.txt:94 | S |
| C009 | T03 | post hoc (D46): five-seed groups and units on 30+31 | +0.003 -0.033 0.047 | 0.0029 -0.0325 0.0468 | results/h21/d46-h28-seeds-units/results.json:1363 | S |
| C010 | T04 | seven checks (D46-D52), each protocol after H28's result, committed alone before run.py, report under results/h21/ | D46 to D52 name seven checks made after H28's result | H28 result 6bbb8252 2026-12-24 01:48:28; d46 protocol 5d733478 12-24 05:28 alone True, run.py 23845874 12-24 05:37, report True; d47 protocol 0e5bb005 12-24 10:07 alone True, run.py ded51e37 12-24 15:07, report True; d48 protocol ff9cc553 12-24 10:10 alone True, run.py 358e022a 12-24 10:13, report True; d49 protocol fb468311 12-24 20:08 alone True, run.py e14aca26 12-24 20:11, report True; d50 protocol e1da2892 12-24 20:27 alone True, run.py 4ff45df7 12-25 01:19, report True; d51 protocol 63a1934e 12-25 11:39 alone True, run.py 77ead20f 12-25 11:40, report True; d52 protocol 273598c3 12-25 16:32 alone True, run.py ac88ed2a 12-25 16:33, report True | git log of docs/research/experiments/d4{6..9},d5{0,1,2}-*/protocol.md and results/h21/<d>/run.py, results/h28/read-s27-31.json | S |
| C011 | T05 | the scorer cuts each group to the subset's routes, then skips only a group equal to one already kept | follow the scorer: after a seed cut it skips each group of behaviour's that equals an earlier one | first_distinct keeps a group unless it equals a kept one; model_row_scores cuts each group to the subset first | results/h21/rescore-final/score_views.py:58-65, results/h21/rescore-final/score_views.py:203 | S |
| C012 | T05 | so the first emptied group keeps its place (and later empty ones equal it and are skipped) | so the first group the cut leaves empty keeps its place and matches nothing | quotes "The first emptied group keeps its place (on seed 27, B3-behaviour's ke" | results/h21/d52-h28-seed-count/report.md:253 | S |
| C013 | T05 | it applies to 'this range' (D46 leave one seed out) and the +0.003 (D46's ladder on 30+31) | This range and the +0.003 above | D52's gate reproduces D46's committed values through this scorer to 5.6e-17 | results/h21/d52-h28-seed-count/results.json:17 | S |
| C014 | T06 | keep reading (code audit r38): leave-one-seed-out range and 30+31 | -0.009 +0.006 +0.012 -0.022 0.057 | -0.0087 0.0056 0.0118 -0.0218 0.0569 | results/h21/code-audit-20261224-r38.md:117; results/h21/code-audit-20261224-r38/score.json:1651 | S |
| C015 | T07 | 31 subsets of the five seeds | on all 31 subsets of the five seeds | 31 subsets, sizes [1, 2, 3, 4, 5] | results/h21/d52-h28-seed-count/results.json:37 | S |
| C016 | T07 | scored with the five-seed groups and units | scored with the five-seed groups and units | quotes 'seven `primary_units` of `read-s27-31.json`, held fixed on every subse' | docs/research/experiments/d52-h28-seed-count/protocol.md:39 | S |
| C017 | T07 | every interval of the lead (rank-averaged, caption minus B3-behaviour, scorer's rule) includes 0 | every interval of the lead includes 0 | 31 of 31 'includes 0' | results/h21/d52-h28-seed-count/results.json:5267 | S |
| C018 | T07 | the five-seed point is 'inside the spread' at sizes 1 to 4 | and the five-seed point lies "inside the spread" of each smaller size | {'1': 'inside the spread', '2': 'inside the spread', '3': 'inside the spread', '4': 'inside the spread'} | results/h21/d52-h28-seed-count/results.json:5351; docs/research/experiments/d52-h28-seed-count/protocol.md:99 | S |
| C019 | T08 | the width word is 'shrinks slower than 1/sqrt(seeds)', the plan's word for -0.35 < b <= -0.10 | The interval "shrinks slower than 1/sqrtseeds" | shrinks slower than 1/sqrt(seeds) | results/h21/d52-h28-seed-count/results.json:5338; docs/research/experiments/d52-h28-seed-count/protocol.md:104 | S |
| C020 | T08 | mean interval width on one seed and on five | 0.124 0.089 | 0.1244 0.0888 | results/h21/d52-h28-seed-count/results.json:5274, :5326 | S |
| C021 | T08 | slope of log mean width on log size, beside -0.5 | -0.19 -0.5 | -0.1880 -0.5000 | results/h21/d52-h28-seed-count/results.json:5336; docs/research/experiments/d52-h28-seed-count/protocol.md:78 | S |
| C022 | T08 | the same pairs are resampled at every size | with the same pairs | 100 pairs on 24 subsets, 99 on 7 (28, 28+29, 28+29+30, 28+30, 29, 29+30, 30): one pair is absent from every subset drawn only from seeds 28 to 30 | results/h21/d52-h28-seed-count/results.json:212; docs/research/experiments/d52-h28-seed-count/protocol.md:69 | W |
| C023 | T09 | top-10 lead above 0 on 27 of 31 | On top-10 the lead is above 0 on 27 of the 31 | above 0 by size [4, 9, 9, 4, 1] = 27 | results/h21/d52-h28-seed-count/results.json:5607 | S |
| C024 | T10 | the other empty-group rule moves no subset's lead by more than 0.010 | Dropping every emptied group instead moves no subset's lead by | largest_delta_difference 0.00992 (rank-averaged), 0.00000 (top-10) | results/h21/d52-h28-seed-count/results.json:6643 | S |
| C025 | T10 | and changes no interval's word | changes no interval's word | word_changes empty for all 6 metric-rival cells: True | results/h21/d52-h28-seed-count/results.json:6641 | S |
| C026 | T11 | P5: caption minus B3-infraction and minus m23 move by at most 0.013 without one seed, no word changes | On the primary pool, leaving out one seed moves either contrast by at most 0.013 and changes neither word. | largest move 0.0126 (('scorer', 'm23')); a word changes: False | results/h21/d49-h28-other-rivals/results.json:837 | S |
| C027 | T12 | outcome 'rests on a few pairs', the plan's fixed word (greedy size 2 or 3) | the lead "rests on a few pairs", in its plan's fixed words | outcome 'rests on a few pairs', greedy size 3 | results/h21/d50-h28-pair-influence/results.json:896; docs/research/experiments/d50-h28-pair-influence/protocol.md:98 | S |
| C028 | T12 | one of 100 pairs left out: lead between | 100 +0.013 +0.031 | 100 0.0131 0.0313 | results/h21/d50-h28-pair-influence/results.json:547; results/h21/d50-h28-pair-influence/results.json:9 | S |
| C029 | T12 | two FullyBlocked pairs hold up three quarters of the lead | two FullyBlocked pairs hold up three quarters of it | top-2 set ['f2d-32', 'f2d-31'], share 0.740; FullyBlocked pairs with failing routes ['f2d-30', 'f2d-31', 'f2d-32', 'f2d-33'] | results/h21/d50-h28-pair-influence/results.json:792 | S |
| C030 | T12 | without three of FullyBlocked's four pairs (greedy set) the lead is | -0.034 | -0.0342 | results/h21/d50-h28-pair-influence/results.json:805 | S |
| C031 | T12 | mostly because behaviour's one-route group then matches half of what is left of FullyBlocked | mostly because one of behaviour's one-route groups then matches half of what is left of the unit | last step: caption -0.0033, B3-behaviour +0.0363 (92% of the move); group 4 is one f2d-30 route, Jaccard 0.5 with the 2 routes left | results/h21/d50-h28-pair-influence/results.json:805; results/h21/d50-h28-pair-influence/report.md:11-13; results/h21/code-audit-20261225-r43.md:187 | S |
| C032 | T13 | CustomObstacles' ten pairs: six hold the lead up, four hold it down (delta = full - without) | CustomObstacles' ten | 10 pairs, 6 positive, 4 negative | results/h21/d50-h28-pair-influence/results.json:1443; results/h21/d50-h28-pair-influence/run.py:199 | S |
| C033 | T14 | points with groups held fixed, no interval under any removal | These are points with the groups held fixed, without intervals. | quotes 'No interval was computed under any removal' | results/h21/d50-h28-pair-influence/report.md:240 | S |
| C034 | T15 | distinct scenarios, slice and twin apart = the any-copy rule, the primary cell | counted by distinct scenarios (slice and twin kept apart) | quotes '**Any-copy rule: primary.**' | docs/research/experiments/d51-h28-pair-collapsed/protocol.md:60 | S |
| C035 | T15 | primary lead at pair level, interval | +0.021 -0.049 0.072 | 0.0215 -0.0490 0.0717 | results/h21/d51-h28-pair-collapsed/results.json:2614 | S |
| C036 | T15 | wider than the route-level interval | with a wider | width 0.1207 against route 0.0888 | results/h21/d51-h28-pair-collapsed/results.json:2620 | S |
| C037 | T15 | 'position kept' for the lead | position kept in its plan's words | position kept | results/h21/d51-h28-pair-collapsed/results.json:2612; docs/research/experiments/d51-h28-pair-collapsed/protocol.md:98 | S |
| C038 | T15 | headline 'sign flips' comes only from caption minus B3-infraction | the plan's headline, "sign flips", comes only from caption | headline 'sign flips'; contrasts with 'sign flips': ['B3_infraction']; others [('B3_behaviour', 'position kept'), ('m23', 'position kept')] | results/h21/d51-h28-pair-collapsed/results.json:2677; docs/research/experiments/d51-h28-pair-collapsed/protocol.md:103 | S |
| C039 | T15 | caption minus B3-infraction: route point, pair point and interval | 0.000 +0.004 -0.030 0.042 | -0.0002 0.0038 -0.0299 0.0418 | results/h21/d51-h28-pair-collapsed/results.json:2638 | S |
| C040 | T16 | FullyBlocked's term, route to any-copy | +0.014 -0.009 | 0.0138 -0.0089 | results/h21/d51-h28-pair-collapsed/results.json:32; results/h21/d51-h28-pair-collapsed/results.json:1004 | S |
| C041 | T16 | mostly because behaviour's one-route group then stands for one of the unit's four scenarios | mostly because that one-route group of behaviour's then stands for one of the unit's four scenarios | group 4 is 1 item with Jaccard 0.25; FullyBlocked failing items 4; behaviour 0.062 to 0.192, caption 0.159 to 0.129, so 0.130 of the 0.160 move is behaviour's | results/h21/d51-h28-pair-collapsed/results.json:1318; results/h21/d51-h28-pair-collapsed/report.md:23 | S |
| C042 | T16 | CustomObstacles' term, route to any-copy, more than the whole lead | +0.027 +0.043 | 0.0270 0.0434 | results/h21/d51-h28-pair-collapsed/results.json:31 | S |
| C043 | T17 | the caption's per-unit score is the mean of its two middle runs of six; they differ by counting rule | The caption's terms come from its two middle runs of six, which change between the two ways of counting | middle runs {'any': [2, 3], 'majority': [2, 3], 'merged': [3, 6], 'route': [3, 6]} | results/h21/code-audit-20261225-r44/score.json:1763; results/h21/code-audit-20261225-r44.md:22 | S |
| C044 | T17 | with runs 3 and 6 kept at pair level: FullyBlocked and CustomObstacles terms (code audit r44) | -0.011 +0.035 | -0.0107 0.0354 | results/h21/code-audit-20261225-r44/score.json:1905, :1883 | S |
| C045 | T18 | top-10 lead with slice and twin merged | +0.087 -0.023 0.172 | 0.0867 -0.0227 0.1722 | results/h21/d51-h28-pair-collapsed/results.json:3034 | S |
| C046 | T18 | on top-10 the lead stays above 0 under every other counting | On top-10 the lead stays above 0 unless slice and twin are merged as well | {'any': 'above 0', 'majority': 'above 0', 'merged': 'includes 0', 'route': 'above 0'} | results/h21/d51-h28-pair-collapsed/results.json:2698; results/h21/d51-h28-pair-collapsed/results.json:2866 | S |
| C047 | T19 | 52 reported | The 52 post hoc checks reported here | 52 reported (41 listed + fixed-units + D44, D45, H28 round 2 + D46-D52; protocols present True; unnamed []) | main.tex:1131 (folder tag), main.tex:718 (r54's eight); protocol files; docs/research/experiments/d5{0,1,2}-*/protocol.md:1 | S |
| C048 | T19 | at least eight more not reported | at least eight more of the dev pool and fresh seeds that are not | 8 of r54's 8 still unprinted with protocols; D53 (protocol 4e1aa9bb, 2026-12-25 21:35 PT) unprinted True; so 9 unreported | main.tex:1131 (folder tag), main.tex:718 (r54's eight); protocol files; docs/research/experiments/d5{0,1,2}-*/protocol.md:1 | S |
| C049 | T19 | audits' rereadings of D46 to D49 are printed (and none has a protocol, so none is counted) | audits' rereadings of D46 to D49 add more | D46: r38 at main.tex:[1765]; D47: r41 at main.tex:[1779]; D48: r40 at main.tex:[1836]; D49: r42 at main.tex:[1741] | results/h21/code-audit-20261224-r{38,41,40,42}.md:1 | S |
| C050 | T20 | row dated 2026-12-25, when the count reached 52 (D52's results) | 2026-12-25 & 52 reported post hoc checks | 52 reported (41 listed + fixed-units + D44, D45, H28 round 2 + D46-D52; protocols present True; unnamed []); D52 results 4930e044 2026-12-25 16:39:30 | main.tex:1131 (folder tag), main.tex:718 (r54's eight); protocol files; docs/research/experiments/d5{0,1,2}-*/protocol.md:1; git log results/h21/d52-h28-seed-count/results.json | S |
| C051 | T21 | 52 reported and at least eight unreported | those of the 52 reported post hoc checks and at least eight unreported ones | 52 reported (41 listed + fixed-units + D44, D45, H28 round 2 + D46-D52; protocols present True; unnamed []); 8 of r54's 8 still unprinted with protocols; D53 (protocol 4e1aa9bb, 2026-12-25 21:35 PT) unprinted True; so 9 unreported | main.tex:1131 (folder tag), main.tex:718 (r54's eight); protocol files; docs/research/experiments/d5{0,1,2}-*/protocol.md:1 | S |
