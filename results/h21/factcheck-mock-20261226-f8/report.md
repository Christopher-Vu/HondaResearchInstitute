Supported 63 / wrong 0 / unsupported 0 (`recount.py`: 63 claims in 28 printed sentences of the NeurIPS mock added or changed since F7). The look ledger recounts to 20 looks, 14 of 14 including 0 and 16 above 0, which is what the mock prints.
# Fact check F8: the NeurIPS mock paper, text changed since fact check F7

Post hoc, descriptive. Branch `lw/20261226-180829-10270`, read at main 6bd5d045. F7 (`results/h21/factcheck-mock-20261226-f7/`)
judged `docs/mock-paper/neurips/main.tex` as it stood at c758ef60, and its one fix landed as 0a23a05a. This check judges every
printed sentence that `git diff 0a23a05a 6bd5d045` adds or changes.

**Scope.** The task names 7dd4cda4 (F7's merge) as the start. But two commits landed between F7's base and that merge, and no
fact check judged them. Review r59 (417e4111) printed D53, raised the count to 53 and merged r45's wording into F7's D52 fix.
Audit M1 (8559ec64) changed "two looks" to "three looks" and added "The third look, also without a plan". F7 found the same kind
of gap for r56. So the range starts at 0a23a05a. It holds r59, M1, review r60 (f20dd13a), review r61 (c228bd6d, b3fdccfc,
b1dd3bce) and cite audit r46 (dba9f51d). Cite audit r45 (876d05b3) and W1 (05d538dc, 61f0f660, b9b23eed) changed no line of
main.tex: r45 added no citation, and W1 edited D51's, D52's and D53's reports. r46 added one comment and no printed word. The rest
of the diff is source-tag comments, which are not printed and are not judged. Review r62 and cite audit r47 edit main.tex on other
branches and are not in this range.

## Method

The method is F7's. A claim is one printed statement and can hold several numbers. **S** means supported, **W** wrong and **U**
unsupported. A number is S when the source value rounds to it at the printed precision. An inequality ("at most 0.0005") is
judged on the unrounded value. Nothing is rerun: every value is read from the committed file that the sentence rests on.

`recount.py` reads main.tex at 6bd5d045 with `git show`. For each claim it asserts that the printed words are on the named line
or the next two printed lines. It names each source as file:line. For a JSON value this is the line that holds its key. It runs
four checks and stops if one fails:

1. **Coverage.** Every changed printed line must be reached by a row or be named as layout. Result: 36 changed printed lines,
   35 reached by a row, 1 layout (1776, D46's unchanged sentence, which r60 moved to its own line; the script checks that the
   text is in 0a23a05a), 0 left.
2. **The count.** 54 reported checks are recounted from the repository, as F7 did for 52: the 41 folders in Section 6's tag plus
   `results/h27/fixed-units`, D44, D45, H28's second round and D46 to D54. Each has its protocol file and is named on a printed
   line. For D46 to D54 the git order is checked: each protocol was committed alone, after H28's result (6bbb8252, 2026-12-24
   01:48 PT) and before its `run.py`. "At least eight" unreported: r54's eight are still unprinted. D55 (protocol 83e6b9a6,
   2026-12-26 12:58 PT) is on main and is also unprinted, so nine are unreported now. The protocols added since 2026-12-24
   18:00 PT are D49 to D55 and no others.
3. **The look ledger,** row by row (next section).
4. **Fixes.** There are none, so this check is empty.

Method of the 63 rows: 27 read from committed result files, 14 quoted from the file that holds the words, 14 counted from the
repository, its git log and the ledger, and 8 from git order alone. Six rows reread numbers that F7 or F5 had already judged,
because their sentence changed around them (lines 1747, 1871, 2369 and 2485).

## The look ledger, recounted

The mock's count passage (`main.tex:1767-1775`) rests on code audit r47's ledger (`results/h21/code-audit-20261226-r47/ledger.tsv`,
19 rows) and review r61's row for D54 (`results/h21/review-20261226-r61.md:86-95`). `recount.py` rechecks each of the 20 rows
against its own sources, and `ledger.tsv` here holds the result with a file:line for each cell. For each row:

- **Time.** The commit that first holds the row's numbers is after H28's result. All 20 are. The earliest is 1f275c3a
  (01:57:30, nine minutes after 6bbb8252), which holds the second round, the order-free score and the recount.
- **Plan.** For the 10 rows with a plan (the second round and D46 to D54), the plan was committed alone, before the first number.
  All 10 pass.
- **Locked cell.** Where the row puts an interval on the locked lead (caption minus B3-behaviour, rank-averaged, seeds 27 to 31)
  or a direct variant of it, the interval is read from its source and its word is recomputed from the two ends. 14 rows have one:
  1, 3 to 8, 10 to 13, 16, 18 and 19. All 14 include 0. For D46, D49, D52 and D53, every cell of the set (5, 5, 31, and 6 + 63)
  is read from `results.json`. For r42, no cell of D49's leave-one-seed-out lead is among the cells whose word changes on its
  eleven new streams (`compare.txt:51-59`).
- **Above 0 for captions.** Each row's example is read from its source and its lower end is checked to be above 0. 16 rows have
  one: 1 to 13, 16, 18 and 19. D50, r43 and r44 report points only (their sources are in the ledger), and D54 has no interval on
  a caption contrast (`results.json` `readings`). Each of the 16 fits one of the six kinds the mock names.
- **Against r47 and r61.** Every row's commit, locked cell and above-0 call matches r47's ledger or r61's D54 row.

So the mock's numbers hold. There are 20 looks: 4 in H28's own files (three looks and the recount), 9 checks with a protocol (D46
to D54) and 7 code audits (r37, r38, r40, r41, r42, r43 and r44). The 14 locked cells all include 0, and 16 looks put some other
interval above 0 for captions.

## Counts

| Text (lines at 6bd5d045) | Claims | S | W | U |
|---|---:|---:|---:|---:|
| Section 4.2, the post hoc count (725) | 2 | 2 | 0 | 0 |
| Section 6, limits list (1153) | 3 | 3 | 0 | 0 |
| Appendix E, H28: r42's mark, the count of looks, D52's merged clause, D53, D54, r44's and r37's marks, H28's own looks, D48's note (1747-1871) | 48 | 48 | 0 | 0 |
| Appendix G: many intervals (2340), the second round (2369), top-10 (2485-2486) | 8 | 8 | 0 | 0 |
| Appendix H, Timeline row (2607) | 1 | 1 | 0 | 0 |
| Checklist item 7 (2745) | 1 | 1 | 0 | 0 |
| **Total** | **63** | **63** | **0** | **0** |

## Fixes

None. No claim is wrong or unsupported, so `docs/mock-paper/neurips/` is not edited and the PDF is not rebuilt into the repository.

## Notes that need no fix

- **"The one-unit-out check above" (1773)** means the D45 paragraph, "Leaving one unit out (post hoc)" (`main.tex:1691`). D49's
  protocol cites it: PedestriansOnRoad "carries m23's level on every fresh pool that reads high (D45)" (`d49.../protocol.md:16`).
  H28's own lines on leaving each unit out (`main.tex:1755-1758`) are also above, and they also name PedestriansOnRoad. A reader
  could take the phrase to mean them. "The one-unit-out paragraph (D45) above" would remove that reading, if a later round wants
  it.
- **"Besides a recount" (1849).** H28's files hold two recounts: `recount.py`'s (`results/h28/report.md:79-80`) and the order
  check's own (`results/h28/check.md:9-10`). r47's ledger puts the second inside the third look (row 4), and the mock follows it.
  Neither recount changes a word.
- **"Every top-10 number below cuts one of these looks again" (1773-1775).** The top-10 numbers below are D52's (1790), D53's
  (1798-1800), D51's (1837-1838), D48's (1869-1871) and look 2's own (1852-1856). Look 2's +0.106 is that look, not a second cut
  of it. The sentence's point, that none is a separate result, holds for all of them.
- **"Seven code audits that computed a new reading" (1768).** r40 and r42 computed new random streams, and r43 a new exhaustive
  search. r47's rule counts "a new reading, a new random stream or a new search" (`code-audit-20261226-r47.md`, Terms), and the
  mock shortens this to "a new reading".
- **r40's locked cell.** `code-audit-20261224-r40.md:31` gives the stored stream. Lines 41-45 show that on r40's five new streams
  only P3's copy-as-cluster cell (3a) and P5's top-1 cell against the infraction log under the two-stage method (3b) move, so no P5 rank-averaged cell changes its word.
- **D49 and D54 both reproduce stored cells in their gates.** D49 also reports its own leave-one-seed-out cells as outputs
  (`results.json` `q2_leave_one_seed_out`), so it has a locked cell. D54 has only its gate, so r61 counts it as a recount. The
  two calls are consistent.
- **"The routes are held fixed, so ... is not a test" (1805).** D54's protocol gives a second reason, that it was designed after
  the scores were read (`protocol.md:9-11`). The sentence before already says "D54 was planned after D46 to D53 were known".
- **Main has moved past r61.** D55 (protocol 83e6b9a6, results edca56ed) and code audit r48 (a6be1299, D54's recount) are
  committed on main, and neither is printed. "At least 20" looks and "at least eight" unreported checks still hold, because both
  are floors. Review r62 prints D55 on its own branch. When it lands, the next fact check should recount the ledger with D55's
  row and decide whether r48 is a look. This check did not do either.

## Build

Built with tectonic from the working tree, which equals 6bd5d045 for `docs/mock-paper/neurips/`: 30 pages, 0 undefined
references, 0 overfull boxes and 8 underfull boxes. The body ends on page 9 and the references start on page 10. pdftotext of
every page equals the committed `mock-paper-neurips.pdf`, so that file is current and is not recommitted.

## Not verified, and limits

- A quoted claim shows that the source holds the words. It does not re-derive what the source itself measured.
- Nothing was rerun. Every number is read from D52's, D53's and D54's `results.json`, H28's read files and report, the order
  check, and code audits r37, r38, r40, r41, r42, r44 and r46. Code audit r46 recounted D53 with separate code. Code audit r48
  (D54) is on main but was not read here.
- The ledger recount checks each row's commit, plan order, locked cell and above-0 example against its sources. It does not
  search for looks that r47 missed. r47 calls its count a floor, and so does this check.
- The count of 54 rests on F5's recount of 49 and F7's of 52. F8 rechecked that the 54 each have a protocol and a printed name,
  and that r54's eight are still unprinted. It did not reread the earlier checks themselves.
- No UniAD file, nothing under `gaps/sealed/` and nothing under `docs/paper/` was opened.
- Review r62 and cite audit r47 edit main.tex in parallel. Whichever lands first moves the line numbers. Then `recount.py`'s
  `BASE` must move forward, and the coverage check will list any new sentence.

## Commands

```bash
git log -p 7dd4cda4..origin/main -- docs/mock-paper/neurips/main.tex        # r60, r61, r46
git log --oneline c758ef60..7dd4cda4 -- docs/mock-paper/neurips/main.tex     # r59, M1, F7: the gap
git diff -U0 0a23a05a origin/main -- docs/mock-paper/neurips/main.tex
PYTHONPATH=src /opt/miniconda3/bin/python results/h21/factcheck-mock-20261226-f8/recount.py > results/h21/factcheck-mock-20261226-f8/recount.txt
cd docs/mock-paper/neurips && tectonic --keep-logs --outdir $TMPDIR/f8build main.tex
pdfinfo $TMPDIR/f8build/main.pdf; grep -c -i undefined $TMPDIR/f8build/main.log; grep -c Underfull $TMPDIR/f8build/main.log
for p in $(seq 1 30); do pdftotext -f $p -l $p $TMPDIR/f8build/main.pdf - | shasum; pdftotext -f $p -l $p mock-paper-neurips.pdf - | shasum; done
python scripts/check_sealed_imports.py
```

## Rows

`claims.tsv` holds every claim row with its method and note. `ledger.tsv` holds the 20 ledger rows. `recount.txt` is the run's
output.

### Sentences

| Id | Where (line at 6bd5d045) | Sentence as printed |
|---|---|---|
| T01 | Section 4.2, main.tex:725 | So are Section 6's 54 dev-pool and fresh-seed checks, none corrected. |
| T02 | Section 6, main.tex:1153 | Post hoc checks add more, all descriptive: 54 reported here and at least eight not. |
| T03 | App. E, H28, main.tex:1747 | ...or without FullyBlocked (+0.054 [-0.002, 0.119], whose lower end is above 0 in six of twelve bootstrap seeds, code audit, post hoc), and, post hoc, with the five-seed groups and units (+0.003 [...]) |
| T04 | App. E, H28, main.tex:1767 | D46 to D54 name nine checks made after H28's result, each with a protocol committed before its code and a report under results/h21/. |
| T05 | App. E, H28, main.tex:1768 | Counting H28's own three looks and its recount (below) and seven code audits that computed a new reading as well, at least 20 analyses looked at this pool after the result, each with the locked read known. |
| T06 | App. E, H28, main.tex:1769 | The 14 that put an interval on the locked lead or on a direct variant of it all include 0, so H28 stays "not shown". |
| T07 | App. E, H28, main.tex:1770 | Sixteen put some other interval above 0 for captions: on another metric, a unit's term, one seed or run, one of the pool's two parts, an interval method that the plan rules out, or another rival. |
| T08 | App. E, H28, main.tex:1772 | Some took their unit or question from earlier work: D47 its unit from D46, D49 the unit it leaves out from the one-unit-out check above, and D53 its question from D52. |
| T09 | App. E, H28, main.tex:1773 | Every top-10 number below cuts one of these looks again, H28's own top-10 score, a metric first used on this pool after the locked read, so none of them is a separate result. |
| T10 | App. E, H28, main.tex:1789 | ...in its plan's words (...), where the bootstrap resamples the subset's pairs at every size (100, or 99 on the seven subsets drawn only from seeds 28 to 30). |
| T11 | App. E, H28, main.tex:1793 | D53 was planned after D52's results were read, and it asks of the caption row's six grouping runs what D52 asked of the seeds. |
| T12 | App. E, H28, main.tex:1794 | Post hoc (D53), each run leads behaviour on its own by +0.012 to +0.029, the interval includes 0 for each run and for all 63 subsets of runs, and leaving one run out moves the lead by at most 0.0005, so it is "not carried by one run" in its plan's words. |
| T13 | App. E, H28, main.tex:1798 | The runs' leads span 0.017, "small against the interval" of width 0.089. |
| T14 | App. E, H28, main.tex:1798 | On top-10 their spread is "a sizeable part of the interval". |
| T15 | App. E, H28, main.tex:1799 | The two runs that put people and animals in one group lead by +0.031 and +0.039, against +0.104 to +0.119 for the other four, but with four runs against two this does not show that the merge causes the gap (code audit). |
| T16 | App. E, H28, main.tex:1802 | D54 was planned after D46 to D53 were known. |
| T17 | App. E, H28, main.tex:1802 | Post hoc (D54), random members in the caption row's own groups, with each group's place and size kept on every seed, score 0.073 over 10,000 draws (the middle 95% of draws lie between 0.068 and 0.077), near the random floor of 0.069, and no draw reaches behaviour's 0.147 or the caption row's 0.167, so "the lead does not come from the sizes" in its plan's words. |
| T18 | App. E, H28, main.tex:1805 | The routes are held fixed, so this describes the pool and is not a test, and H28 stays "not shown". |
| T19 | App. E, H28, main.tex:1837 | ...with the route level's two kept, the terms are -0.011 and +0.035 (code audit, post hoc). |
| T20 | App. E, H28, main.tex:1849 | H28's own files hold three looks made after the result, besides a recount with other random draws that changes no word. |
| T21 | App. E, H28, main.tex:1856 | The third look, also without a plan, rescored the same groups in other orders. |
| T22 | App. E, H28, main.tex:1860 | Groups of equal size are ranked by name; in reverse name order the locked primary lead is +0.016 [-0.029, 0.059] (code audit, post hoc), and under the locked interval none of H28's three pools changes its word. |
| T23 | App. E, H28, main.tex:1871 | ...in four of the six caption runs their best match comes after the fifth group, a note D48 added beyond its plan. |
| T24 | App. G, main.tex:2340 | The 54 post hoc checks reported here, at least eight more of the dev pool and fresh seeds that are not, H27b's descriptive readings and its recount, and H28's secondary, order-free and group-order readings, its recount and audits' rereadings of D46 to D49 add more. |
| T25 | App. G, main.tex:2369 | One rerun, post hoc, has measured it, on the fresh SimLingo seeds: a second set of descriptions and groupings moved the lead over behaviour from +0.021 to +0.023, and by at most 0.011 on the two parts of that pool (Appendix E). |
| T26 | App. G, main.tex:2485 | For captions the choice of metric may matter: on H28's pool their lead over behaviour is not shown on the rank-averaged score and is above 0 on top-10, though not without one unit, Animals, and it depends on the grouping run (Appendix E, post hoc, where the looks are counted). |
| T27 | App. H (Timeline), main.tex:2607 | 2026-12-26 & 54 reported post hoc checks of the dev pool and fresh seeds since 2026-12-07, and H27b's recount |
| T28 | Checklist 7, main.tex:2745 | The 42 final intervals, those of the 54 reported post hoc checks and at least eight unreported ones, H27b's and H28's are not corrected for each other (Section 6). |

### Claims

| Id | Sentence | Claim | Printed | Source value | Source file:line | Verdict |
|---|---|---|---|---|---|---|
| C001 | T01 | 54 dev-pool and fresh-seed post hoc checks reported | 54 dev-pool and fresh-seed checks | 54 reported (41 listed + fixed-units + D44, D45, H28 round 2 + D46-D54; protocols present True; unnamed []) | main.tex:1134 (folder tag), main.tex:719 (r54's eight); protocol files; docs/research/experiments/d5{3,4}-*/protocol.md:1 | S |
| C002 | T01 | none corrected: D53 makes no correction, D54 is not a significance test and puts no interval on a contrast | none corrected | each protocol says so | docs/research/experiments/d53-h28-run-count/protocol.md:95; docs/research/experiments/d54-h28-size-null/protocol.md:9 | S |
| C003 | T02 | 54 reported here | 54 reported here | 54 reported (41 listed + fixed-units + D44, D45, H28 round 2 + D46-D54; protocols present True; unnamed []) | main.tex:1134 (folder tag), main.tex:719 (r54's eight); protocol files; docs/research/experiments/d5{3,4}-*/protocol.md:1 | S |
| C004 | T02 | at least eight not reported | at least eight not | 8 of r54's 8 still unprinted with protocols; D55 (protocol 83e6b9a6, 2026-12-26 12:58 PT) unprinted True; so 9 unreported; protocols added since 2026-12-24 18:00 PT: ['d49', 'd50', 'd51', 'd52', 'd53', 'd54', 'd55'] | main.tex:1134 (folder tag), main.tex:719 (r54's eight); protocol files; docs/research/experiments/d5{3,4}-*/protocol.md:1; docs/research/experiments/d55-h28-rival-size-null/protocol.md:1 | S |
| C005 | T02 | all descriptive: D53 and D54 say descriptive in their protocol headers | 54 reported here | {'d53-h28-run-count': True, 'd54-h28-size-null': True} | docs/research/experiments/d5{3,4}-*/protocol.md:3 | S |
| C006 | T03 | seeds 30+31 without FullyBlocked | +0.054 -0.002 0.119 | 0.0541 -0.0018 0.1191 | results/h28/read-s30-31.json:360 | S |
| C007 | T03 | r42's twelve-stream rereading was made after H28's locked read (so post hoc) | six of twelve bootstrap seeds, code audit, post hoc) | r42 072733b0 2026-12-25 06:29:09 after 6bbb8252 2026-12-24 01:48:28 | git log; results/h21/code-audit-20261226-r47/ledger.tsv:14 | S |
| C008 | T04 | nine checks, D46-D54: each protocol after H28's result, committed alone before run.py, report under results/h21/ | D46 to D54 name nine checks made after H28's result | H28 result 6bbb8252 2026-12-24 01:48:28; d46 protocol 5d733478 12-24 05:28 alone True, run.py 23845874 12-24 05:37, report True; d47 protocol 0e5bb005 12-24 10:07 alone True, run.py ded51e37 12-24 15:07, report True; d48 protocol ff9cc553 12-24 10:10 alone ... | git log of docs/research/experiments/d4{6..9},d5{0..4}-*/protocol.md and results/h21/<d>/run.py | S |
| C009 | T05 | H28's files: three looks and the recount (ledger rows 1 to 4) | Counting H28's own three looks and its recount (below) | 4 rows: second round, order-free, recount, order check | results/h28/report.md:26; results/h28/report.md:37; results/h28/report.md:79; results/h28/check.md:3 | S |
| C010 | T05 | seven code audits that computed a new reading, stream or search (r37, r38, r41, r40, r42, r43, r44) | seven code audits that computed a new reading as well | 7 audit rows: r37 (reverse tie order), r38, r41, r40, r42, r43, r44 | ledger.tsv rows 5, 7, 9, 11, 13, 15, 17; results/h21/code-audit-20261226-r47.md:66-67 | S |
| C011 | T05 | at least 20 looks after the result (19 in r47's ledger + D54), a floor | at least 20 analyses looked at this pool after the result | 20 looks: 4 in H28's files (3 + recount), 9 D-checks with a protocol, 7 code audits; every first number after 6bbb8252 True; locked cell 14 of 14, all include 0 True; above 0 for captions 16 | results/h21/code-audit-20261226-r47/ledger.tsv:2-20; results/h21/review-20261226-r61.md:86-95; row sources in ledger.tsv here; results/h21/code-audit-20261226-r47.md:237 (a floor) | S |
| C012 | T05 | each with the locked read known: every row's first number is after H28's result 6bbb8252 | each with the locked read known | all 20 first-number commits after 2026-12-24 01:48:28: True; second round locked after the result was read | ledger.tsv here (column after); docs/research/experiments/h28-fresh-captions/second-round.md:3 | S |
| C013 | T06 | 14 looks put an interval on the locked lead or a direct variant; all include 0 | The 14 that put an interval on the | rows [1, 3, 4, 5, 6, 7, 8, 10, 11, 12, 13, 16, 18, 19]: 14, every one includes 0 | ledger.tsv here (columns locked, locked source) | S |
| C014 | T07 | 16 looks put some other interval above 0 for captions | Sixteen put some other interval above 0 for | rows [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 16, 18, 19]: 16 | ledger.tsv here (columns above 0, above-0 source) | S |
| C015 | T07 | the six kinds cover every above-0 example | on another metric, a unit's term, one seed or run | 1: one of the pool's two parts (P2, round 2); 2: another metric (top-10); 3: one of the pool's two parts (P2); 4: one of the pool's two parts (P2); 5: one of the pool's two parts (P2, reverse ties); 6: a unit's term (CustomObstacles share); 7: one seed (see... | ledger.tsv here (column kind) | S |
| C016 | T08 | D47 took CustomObstacles from D46 | D47 its unit from D46 | quotes 'D46 (`results/h21/d46-h28-seeds-units/report.md`, protocol 5d733478) f' | docs/research/experiments/d47-customobstacles-share/protocol.md:11 | S |
| C017 | T08 | D49 left out PedestriansOnRoad because D45 (main.tex:1691, 'Leaving one unit out') found it carries m23 | D49 the unit it leaves out | quotes "and is PedestriansOnRoad, which carries m23's level on every fresh poo" | docs/research/experiments/d49-h28-other-rivals/protocol.md:16 | S |
| C018 | T08 | D53 asked of the runs what D52 asked of the seeds | and D53 its question from D52 | quotes 'D52 cut the same pool by seed. D53 cuts the same caption row by groupi' | results/h21/d53-h28-run-count/report.md:268 | S |
| C019 | T09 | top-10 is H28's order-free score: no plan, first committed after the result; H28's protocol has no top-10 | Every top-10 number below | order-free first 1f275c3a 2026-12-24 01:57:30 after 2026-12-24 01:48:28; 'top-10' or 'order-free' in H28 protocol: False; printed top-10 lines below: [1782, 1790, 1798, 1837, 1851, 1852, 1864, 1869] | results/h28/report.md:37; git log results/h28/order-free-s27-31.json | S |
| C020 | T10 | the bootstrap resamples the subset's pairs (build_pool on the subset's routes, pairs with -sNN stripped) | where the bootstrap | quotes "`build_pool` on that subset's routes, 2,000 draws, seed 0, resampling " | docs/research/experiments/d52-h28-seed-count/protocol.md:66 | S |
| C021 | T10 | 100 pairs, or 99 on the seven subsets drawn only from seeds 28 to 30 | (100, or 99 on the seven subsets drawn only from seeds 28 to 30) | 100 on 24 subsets, 99 on 7 ['28', '28+29', '28+29+30', '28+30', '29', '29+30', '30'] | results/h21/d52-h28-seed-count/results.json:37 | S |
| C022 | T11 | planned after D52's results were read: D52 results committed before D53's protocol, which says so | D53 was planned after D52's results were read | D52 results 4930e044 2026-12-25 16:39:30 < D53 protocol 4e1aa9bb 2026-12-25 21:35:16 | docs/research/experiments/d53-h28-run-count/protocol.md:3; git log | S |
| C023 | T11 | six grouping runs (the round-1 runs of axes-s27-31.json) | six grouping runs | 6 runs | results/h21/d53-h28-run-count/results.json:44; docs/research/experiments/d53-h28-run-count/protocol.md:38 | S |
| C024 | T12 | each run's own lead over B3-behaviour, smallest and largest (all six positive) | +0.012 +0.029 | 0.0116 0.0289 | results/h21/d53-h28-run-count/results.json:160 (run 1), 424 (run 4) | S |
| C025 | T12 | interval includes 0 for each run and for all 63 subsets | the interval includes 0 for each run and for all 63 | runs 6 of 6 and subsets 63 of 63 include 0 | results/h21/d53-h28-run-count/results.json:575; results/h21/d53-h28-run-count/results.json:78 | S |
| C026 | T12 | leaving one run out moves the lead by at most 0.0005 | moves the lead by at most 0.0005 | largest \|change\| 0.00046 | results/h21/d53-h28-run-count/results.json:5497 | S |
| C027 | T12 | word 'not carried by one run', the plan's fixed words | so it is "not carried by one run" in its plan's words | not carried by one run | results/h21/d53-h28-run-count/results.json:5507; docs/research/experiments/d53-h28-run-count/protocol.md:100 | S |
| C028 | T13 | range of the six runs' leads; six-run interval width | 0.017 0.089 | 0.0173 0.0888 | results/h21/d53-h28-run-count/results.json:5385 | S |
| C029 | T13 | spread word 'small against the interval' (q < 0.25) | small against the interval | small against the interval, q 0.195 | results/h21/d53-h28-run-count/results.json:5390; docs/research/experiments/d53-h28-run-count/protocol.md:96 | S |
| C030 | T14 | top-10 spread word | On top-10 their spread is "a sizeable part of the | a sizeable part of the interval, q 0.624 | results/h21/d53-h28-run-count/results.json:5957 | S |
| C031 | T15 | runs 4 and 5 hold one group for people and animals; runs 0 to 3 keep them apart | The two runs that put people and animals in one group | runs with a merged group [4, 5] | results/h28/axes-s27-31.json:1416 | S |
| C032 | T15 | top-10 leads of runs 5 and 4 | +0.031 +0.039 | 0.0312 0.0387 | results/h21/d53-h28-run-count/results.json:512 | S |
| C033 | T15 | top-10 leads of runs 0 to 3, smallest and largest | +0.104 +0.119 | 0.1044 0.1186 | results/h21/d53-h28-run-count/results.json:72 | S |
| C034 | T15 | code audit r46: four runs against two cannot isolate the merge as the cause | with four runs against two this does not show that the merge causes the gap (code audit) | quotes 'a comparison of four runs with two cannot isolate the merge as the cau' | results/h21/code-audit-20261226-r46.md:188 | S |
| C035 | T16 | protocol written after D46 to D53; D53's results before it | D54 was planned after D46 to D53 were known | D53 results 2cc220d7 2026-12-25 21:41:56 < D54 protocol 2e25a8c4 2026-12-26 07:58:08 | docs/research/experiments/d54-h28-size-null/protocol.md:3; git log | S |
| C036 | T17 | null: each run's groups keep their place and per-seed size; members are shuffled within seed | random members in the caption row's own groups | quotes 'So every group keeps its place and, on every seed, its number of route' | docs/research/experiments/d54-h28-size-null/protocol.md:53 | S |
| C037 | T17 | null median and its 2.5% and 97.5% quantiles (rank-averaged) | 0.073 0.068 0.077 | 0.0727 0.0684 0.0774 | results/h21/d54-h28-size-null/results.json:60 | S |
| C038 | T17 | 10,000 draws | over 10,000 draws | 10000 | results/h21/d54-h28-size-null/results.json:6 | S |
| C039 | T17 | the random floor (B1 random, H28's floor) | 0.069 | 0.0687 | results/h21/d54-h28-size-null/results.json:88; docs/research/experiments/d54-h28-size-null/protocol.md:23 | S |
| C040 | T17 | behaviour's and the caption row's scores | 0.147 0.167 | 0.1467 0.1675 | results/h21/d54-h28-size-null/results.json:81 | S |
| C041 | T17 | no draw reaches either (0 of 10,000 at or above; null maximum below both) | no draw reaches behaviour's | at or above: behaviour 0, caption 0; max 0.0820 | results/h21/d54-h28-size-null/results.json:84 | S |
| C042 | T17 | answer in the plan's fixed words (p < 0.025 and s < 0.5) | the lead does not come from the	the lead does not come from the sizes	results/h21/d54-h28-size-null/results.json:163; docs/research/experiments/d54-h28-size-null/protocol.md:117	S	read	
C043	App. E, H28	main.tex:1805	The routes are held fixed, so this describes the pool and is not a test, and H28 stays not shown". | routes held fixed, a description of this pool, not a significance test | The routes are held fixed, so this describes the pool and is not a test | quotes '**It is not a significance test.**' |
| C044 | T18 | H28 stays not shown | and H28 stays "not shown" | quotes "**It cannot change H28's locked `not_shown`**" | docs/research/experiments/d54-h28-size-null/protocol.md:5 | S |
| C045 | T19 | r44's pair-level terms were computed after the locked read | (code audit, post hoc) | r44 d7110a21 2026-12-25 16:42:31 after 2026-12-24 01:48:28 | git log; results/h21/code-audit-20261226-r47/ledger.tsv:18 | S |
| C046 | T20 | three looks in H28's files (second round, order-free, order check), each first committed after the result | H28's own files hold three looks made after the result | 1f275c3a 2026-12-24 01:57:30, 92ed9667 2026-12-24 02:06:26 after 2026-12-24 01:48:28 | results/h28/report.md:26; results/h28/report.md:37; results/h28/report.md:55 | S |
| C047 | T20 | the recount uses other draws (600, seed 7) and changes no pool's word | besides a recount with other random draws that changes no word | recount ['+0.021 [-0.024, 0.060]', '+0.051 [-0.059, 0.115]', '+0.056 [0.016, 0.110]'] -> ['not_shown', 'not_shown', 'replicates']; locked ['not_shown', 'not_shown', 'replicates'] | results/h28/report.md:79; results/h28/read-s27-31.json, read-s27-29.json, read-s30-31.json (result) | S |
| C048 | T21 | the order check had no plan and rescored the same groups in other orders | The third look, also without a plan, rescored the same groups in other orders. | quotes 'Every new number here is post hoc (`check.py`, `check.json`).' | results/h28/check.md:3 | S |
| C049 | T22 | reverse name order on ties, primary lead (code audit r37) | +0.016 -0.029 0.059 | 0.0160 -0.0290 0.0590 | results/h21/code-audit-20261224-r37.md:36 | S |
| C050 | T22 | the rescoring is r37's, made after the locked read | (code audit, post hoc) | r37 bd088ec0 2026-12-24 05:47:20 after 2026-12-24 01:48:28; check.py (92ed9667) rescored random, best and size order only | results/h28/report.md:83; git log | S |
| C051 | T22 | no pool changes its word | none of H28's three pools changes its word | ['not_shown', 'not_shown', 'replicates'] against ['not_shown', 'not_shown', 'replicates'] | results/h21/code-audit-20261224-r37.md:37 | S |
| C052 | T23 | the per-run note is D48's addition beyond its protocol | a note D48 added beyond its plan | quotes 'Added beyond the protocol: `check.py` (independent recount), and the p' | results/h21/d48-h28-metric-interval/report.md:226 | S |
| C053 | T23 | four of six runs: Animals 0.066 to 0.068 at top-5 against 0.636 at top-10 | in four of the six caption runs their best match comes after the fifth group | quotes 'the best Animals match is 0.066 to 0.068 at top-5 and 0.636 at top-10 ' | results/h21/d48-h28-metric-interval/report.md:129 | S |
| C054 | T24 | 54 reported | The 54 post hoc checks reported here | 54 reported (41 listed + fixed-units + D44, D45, H28 round 2 + D46-D54; protocols present True; unnamed []) | main.tex:1134 (folder tag), main.tex:719 (r54's eight); protocol files; docs/research/experiments/d5{3,4}-*/protocol.md:1 | S |
| C055 | T24 | at least eight more not reported | at least eight more of the dev pool and fresh seeds that are not | 8 of r54's 8 still unprinted with protocols; D55 (protocol 83e6b9a6, 2026-12-26 12:58 PT) unprinted True; so 9 unreported; protocols added since 2026-12-24 18:00 PT: ['d49', 'd50', 'd51', 'd52', 'd53', 'd54', 'd55'] | main.tex:1134 (folder tag), main.tex:719 (r54's eight); protocol files; docs/research/experiments/d5{3,4}-*/protocol.md:1 | S |
| C056 | T24 | H28's recount computed new intervals with other draws | its recount and audits' rereadings of D46 to D49 | ['+0.021 [-0.024, 0.060]', '+0.051 [-0.059, 0.115]', '+0.056 [0.016, 0.110]'] | results/h28/report.md:79 | S |
| C057 | T25 | the second round is post hoc: locked after H28's result was read | One rerun, post hoc, has measured it | quotes '# H28, second round of descriptions (post hoc)' | docs/research/experiments/h28-fresh-captions/second-round.md:1 | S |
| C058 | T25 | lead over behaviour, round 1 to round 2, primary pool; largest move on the two parts | +0.021 +0.023 0.011 | 0.0208 0.0229 0.0106 | results/h28/read-s27-31.json:424; results/h28/round2/read-s27-31.json, read-s27-29.json, read-s30-31.json (caption_minus.B3_behaviour.delta) | S |
| C059 | T26 | the top-10 lead's word depends on the run: runs 0-3 alone above 0, runs 4 and 5 include 0 | and it depends on the grouping run | top-10, runs [0, 1, 2, 3] alone above 0 (run 0 +0.1044 [0.0320, 0.1729]); runs 4, 5 words ['includes 0', 'includes 0'] | results/h21/d53-h28-run-count/results.json:71; results/h21/d53-h28-run-count/report.md:276 | S |
| C060 | T26 | above 0 on top-10 (+0.106 [0.033, 0.174]), not without Animals (+0.069 [-0.009, 0.131]) | is above 0 on top-10, though not without one unit, Animals | above 0; without Animals includes 0 | results/h28/report.md:48; results/h28/report.md:53 | S |
| C061 | T26 | the reference is the appendix that counts the looks | post hoc, where the looks are counted) | app:h27 at main.tex:1499, next section at 2147; the count at 1767-1775 | main.tex (labels) | S |
| C062 | T27 | row dated 2026-12-26, when the count reached 54 (D54's results) | 2026-12-26 & 54 reported post hoc checks | 54 reported (41 listed + fixed-units + D44, D45, H28 round 2 + D46-D54; protocols present True; unnamed []); D54 results da0e3923 2026-12-26 08:01:21 | main.tex:1134 (folder tag), main.tex:719 (r54's eight); protocol files; docs/research/experiments/d5{3,4}-*/protocol.md:1; git log results/h21/d54-h28-size-null/results.json | S |
| C063 | T28 | 54 reported and at least eight unreported | those of the 54 reported post hoc checks and at least eight unreported ones | 54 reported (41 listed + fixed-units + D44, D45, H28 round 2 + D46-D54; protocols present True; unnamed []); 8 of r54's 8 still unprinted with protocols; D55 (protocol 83e6b9a6, 2026-12-26 12:58 PT) unprinted True; so 9 unreported; protocols added since 202... | main.tex:1134 (folder tag), main.tex:719 (r54's eight); protocol files; docs/research/experiments/d5{3,4}-*/protocol.md:1 | S |

### Look ledger

| Row | Look | Protocol | First number (PT) | Locked cell | Its source | Above 0 for captions | Its source | Kind |
|---|---|---|---|---|---|---|---|---|
| 1 | H28 second set of descriptions | be847861 | 1f275c3a 2026-12-24 01:57:30 | includes 0 | results/h28/report.md:30 | yes | results/h28/report.md:32 | one of the pool's two parts (P2, round 2) |
| 2 | H28 order-free score (top-10) | none | 1f275c3a 2026-12-24 01:57:30 | none | results/h28/report.md:44 | yes | results/h28/report.md:48 | another metric (top-10) |
| 3 | H28 recount, other draws (600, seed 7) | none | 1f275c3a 2026-12-24 01:57:30 | includes 0 | results/h28/report.md:79 | yes | results/h28/report.md:80 | one of the pool's two parts (P2) |
| 4 | H28 order check and its own recount | none | 92ed9667 2026-12-24 02:06:26 | includes 0 | results/h28/check.md:10 | yes | results/h28/check.md:10 | one of the pool's two parts (P2) |
| 5 | code audit r37 (reverse tie order) | none | bd088ec0 2026-12-24 05:47:20 | includes 0 | results/h21/code-audit-20261224-r37.md:36 | yes | results/h21/code-audit-20261224-r37.md:37 | one of the pool's two parts (P2, reverse ties) |
| 6 | D46 seeds and units | 5d733478 | 23845874 2026-12-24 05:37:36 | includes 0 | results/h21/d46-h28-seeds-units/results.json:131 | yes | results/h21/d46-h28-seeds-units/report.md:89 | a unit's term (CustomObstacles share) |
| 7 | code audit r38 of D46 | none | e2656969 2026-12-24 15:06:34 | includes 0 | results/h21/code-audit-20261224-r38.md:138 | yes | results/h21/code-audit-20261224-r38.md:31 | one seed (seed 29 alone, P3 groups) |
| 8 | D47 inside CustomObstacles | 0e5bb005 | ded51e37 2026-12-24 15:07:52 | includes 0 | results/h21/d47-customobstacles-share/report.md:216 | yes | results/h21/d47-customobstacles-share/report.md:140 | a unit's term (CustomObstacles share) |
| 9 | code audit r41 of D47 | none | e6cc3050 2026-12-24 20:12:26 | none | results/h21/code-audit-20261226-r47/ledger.tsv:10 | yes | results/h21/code-audit-20261224-r41.md:130 | a unit's term on one part (rebuilt P2 share) |
| 10 | D48 metric, interval and tie order | ff9cc553 | 358e022a 2026-12-24 10:13:34 | includes 0 | results/h21/d48-h28-metric-interval/report.md:48 | yes | results/h21/d48-h28-metric-interval/report.md:77 | another rival and metric (top-1 minus B3-infraction); also top-10 |
| 11 | code audit r40 of D48 | none | 8368ef0c 2026-12-24 20:09:15 | includes 0 | results/h21/code-audit-20261224-r40.md:31 | yes | results/h21/code-audit-20261224-r40.md:44 | another rival (top-1 minus B3-infraction, two-stage method 3b, on its five new streams) |
| 12 | D49 other rivals | fb468311 | 2ffed6ba 2026-12-24 20:11:49 | includes 0 | results/h21/d49-h28-other-rivals/results.json:840 | yes | results/h21/d49-h28-other-rivals/report.md:213 | another rival (minus m23, without PedestriansOnRoad, P2 +0.112 [0.040, 0.186]) |
| 13 | code audit r42 of D49 | none | 072733b0 2026-12-25 06:29:09 | includes 0 | results/h21/code-audit-20261224-r42/compare.txt:51-59 | yes | results/h21/code-audit-20261224-r42/compare.txt:52 | one of the pool's two parts (P2 without FullyBlocked, seed 42) |
| 14 | D50 single pairs | e1da2892 | 3f485c71 2026-12-25 06:26:30 | none | results/h21/d50-h28-pair-influence/report.md:248 | no | results/h21/d50-h28-pair-influence/report.md:248 |  |
| 15 | code audit r43 of D50 | none | eaafbf5d 2026-12-25 11:41:09 | none | results/h21/code-audit-20261225-r43.md:78 | no | results/h21/code-audit-20261225-r43.md:78 |  |
| 16 | D51 seed copies counted once | 63a1934e | aa63d33e 2026-12-25 11:48:30 | includes 0 | results/h21/d51-h28-pair-collapsed/results.json:2614 | yes | results/h21/d51-h28-pair-collapsed/report.md:88 | another metric (top-10, any-copy) |
| 17 | code audit r44 of D51 | none | d7110a21 2026-12-25 16:42:31 | none | results/h21/code-audit-20261225-r44/score.json:1857 | no | results/h21/code-audit-20261225-r44/score.json:1857 |  |
| 18 | D52 every seed subset | 273598c3 | 4930e044 2026-12-25 16:39:30 | includes 0 | results/h21/d52-h28-seed-count/results.json:37 | yes | results/h21/d52-h28-seed-count/report.md:21 | another metric (top-10) on seed subsets |
| 19 | D53 each grouping run | 4e1aa9bb | 2cc220d7 2026-12-25 21:41:56 | includes 0 | results/h21/d53-h28-run-count/results.json:575 | yes | results/h21/d53-h28-run-count/results.json:71 | another metric (top-10), one run |
| 20 | D54 size-matched null | 2e25a8c4 | da0e3923 2026-12-26 08:01:21 | none | results/h21/d54-h28-size-null/results.json:33 | no | results/h21/d54-h28-size-null/results.json:54 |  |
