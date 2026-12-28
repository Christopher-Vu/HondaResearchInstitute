Supported 67 / wrong 1 / unsupported 0 (`recount.py`: 68 claims in 25 printed sentences of the NeurIPS mock added or changed since F9). The one wrong claim is a scope word, "the recounts", and it is fixed. The look ledger recounts to 25 looks, 14 of 14 locked cells including 0 and 16 above 0, which is what the mock prints.

# Fact check F11: the NeurIPS mock paper, text changed since fact check F9

Post hoc, descriptive. Branch `lw/20261227-203541-8982`, read at origin/main fe082e93. F9
(`results/h21/factcheck-mock-20261226-f9/`) judged `docs/mock-paper/neurips/main.tex` as it stood at 9501cd68 and made no fix.
This check judges every printed sentence that `git diff 9501cd68 fe082e93` adds or changes. Line numbers are at fe082e93.

**Scope.** Nine commits and three merges touch main.tex in that range. Review r64 (7d79013c, ca03e491) printed D57, named D54's statistic as a
median and raised the count to 56. Review r65 (c378d748) changed "m23 shows no fall" to "no fall of m23 is shown". Review r66
(52ebd261) printed D59, raised the counts to 57 reported and at least ten unreported, named D58 as an eleventh unreported check of
H28's pool, counted 25 looks, and settled the UniAD tie in Appendix A (concern 444). Cite audits r49 to r53 (8bee6b35, 752df209,
5a2ec549, b2a5181b, d3906261) add source comments only: `recount.py` finds 0 changed printed lines in any of them. Cite audit r53
landed after this check began (its first run read eb670361); moving the base to fe082e93 shifts line numbers by one to four and
changes no printed word. Review r67 edits main.tex in parallel and is not in this range.

## Method

The method is F9's. A claim is one printed statement and can hold several numbers. **S** means supported, **W** wrong and **U**
unsupported. A number is S when the source value rounds to it at the printed precision. Nothing is rerun: every value is read
from the committed file that the sentence rests on.

`recount.py` reads main.tex at fe082e93 with `git show`. Its helpers and ledger rows 1 to 23 are F9's code, with the range moved.
For each claim it asserts that the printed words are on the named line or the next two printed lines, and names each source as
file:line (for a JSON value, the line that holds its key; where a value sits deep in a JSON file, the key path). It stops if any
of these fails:

1. **Coverage.** Every changed printed line must be reached by a row. Result: 29 changed printed lines, all 29 reached.
2. **The count.** The 57 reported checks are recounted from the repository: the 41 folders in Section 6's tag,
   `results/h27/fixed-units`, D44, D45, H28's second round, D46 to D55, D57 and D59. Each has its protocol file and is named on a
   printed line. For D46 to D55 and D58 the git order is checked: each protocol was committed alone, after H28's result
   (6bbb8252, 2026-12-24 01:48 PT) and before its `run.py`. D57 and D59 pass the same order check against their own `run.py` and
   `results.json`. "At least ten" unreported: r54's eight are still unprinted, and so are D56, D58 and D60, so eleven are
   unreported now. The protocols added since 2026-12-24 18:00 PT are D49 to D60 and no others.
3. **The look ledger,** row by row (next section).
4. **Fixes.** The one fix is in the working tree, and it is the only printed change against fe082e93.

Method of the 68 rows: 33 read from committed result files, 16 quoted from the file that holds the words, 14 counted from the
repository, its git log and the ledger, and 5 from git order alone. Every row names a source; none says unsupported.

**Rows checked by hand.** The first run of `recount.py` (saved before a usage limit and restored here in d0bfdfa4) was rerun at
eb670361 and gave the same output. Then the judgement rows were reread against their sources without the script: H27's locked
`no_conclusion` at 1.27 and H27b's `high` at 2.18 (`results/h27/report.md:7-13`, `results/h27b/report.md:7-8`); the
RightConstruction null-2 table, where 10.1% to 62.0% of draws reach caption's 0.03 and 11.3% to 98.6% reach behaviour's 0.02
(`results/h21/chance-floor/report.md:203-214`); D59's "rise and widen" (`results/h21/d59-collapsed-size-null/report.md:62-64`);
review r66's ledger rows 24 and 25 (`results/h21/review-20261227-r66.md:49-69`); and every D57 and D59 number, read again from
the two `results.json` files with a separate few lines of Python. All agree with the rows.

## The look ledger, recounted

The mock's count passage (`main.tex:1801-1807`) rests on code audit r47's ledger (`results/h21/code-audit-20261226-r47/ledger.tsv`,
19 rows), review r61's row 20, review r62's rows 21 and 22, review r63's row 23 and review r66's rows 24 and 25
(`results/h21/review-20261227-r66.md:49-69`). `recount.py` rechecks each of the 25 rows against its own sources; `ledger.tsv`
here holds the result with a file:line for each cell.

- **Time.** The commit that first holds each row's numbers is after H28's result. All 25 are. For rows 21 to 25 the script also
  checks that the named commit is the first to hold the row's output file: rows 24 and 25 are 9cb0266f (D58's `results.json`) and
  bbd993d6 (r52's `recount-seed52.json`).
- **Plan.** For the 12 rows with a plan (the second round, D46 to D55 and D58), the plan was committed alone, before the first
  number. All 12 pass.
- **Locked cell.** 14 rows put an interval on the locked lead or a direct variant: 1, 3 to 8, 10 to 13, 16, 18 and 19. All 14
  include 0. Rows 24 and 25 have none: D58's `results.json` and `run.py` and r52's two recount files hold no interval or
  bootstrap key, and both reports say so (`d58-size-null-per-unit/report.md:5`, `code-audit-20261226-r52.md:223`).
- **Above 0 for captions.** 16 rows: 1 to 13, 16, 18 and 19, as in F9. Rows 24 and 25 add none.
- **Against r47, r61, r62, r63 and r66.** Every row's commit, locked cell and above-0 call matches its ledger row.

So there are 25 looks: 4 in H28's own files (three looks and the recount), 11 checks with a protocol (D46 to D55 and D58) and 10
code audits (r37, r38, r40 to r44, r48, r49 and r52). The mock's "ten code audits" and "at least 25" hold.

**How D57, D58 and D59 were decided.** D58 splits D54's and D55's margins on H28's pool by unit; its `run.py` reads P5 through
D54's and D55's loaders. It is look 24, and review r66 decided not to print it (concern 448: it restates printed per-unit facts),
so the mock names it only in the count passage. Its code audit, r52, is look 25. D57 and D59 score H27's rows on H27's pools, and
their `run.py` files name no H28 file. Review r66 settled that they are not looks under r47's definition, which speaks of the
caption row on SimLingo seeds 27 to 31 (concern 445), and the same holds for code audits r51 and r53. Both are printed in the H27
paragraph and counted among the 57 reported checks. `recount.py` confirms r66's reason for doubt: D57's three-seed real rows equal
H28's seeds-27-to-29 rival rows (7 rows), so a reading by routes alone would count them, which is how r66 reaches 28.

## Counts

| Text (lines at fe082e93) | Claims | S | W | U |
|---|---:|---:|---:|---:|
| Section 4.2, the post hoc count (742) | 2 | 2 | 0 | 0 |
| Section 6, no fall of m23 and the limits list (1133, 1178) | 7 | 7 | 0 | 0 |
| Appendix A, TF++ and UniAD units (1297-1300) | 5 | 5 | 0 | 0 |
| Appendix E, H28: the count passage and D54's median (1802-1807, 1841) | 15 | 14 | 1 | 0 |
| Appendix E, H27: D57 and D59 (1942-1957) | 34 | 34 | 0 | 0 |
| Appendix G, many intervals (2417) | 3 | 3 | 0 | 0 |
| Appendix H, Timeline row (2687) | 1 | 1 | 0 | 0 |
| Checklist item 7 (2829) | 1 | 1 | 0 | 0 |
| **Total** | **68** | **67** | **1** | **0** |

## Fixes

1. **C028, `main.tex:1807`. "D58 and the recounts" becomes "D58 and their recounts".** Review r66 replaced the r63 wording "and
   their recounts" with "D58 and the recounts". Without the possessive, "the recounts" takes in every recount that the passage has
   just named, and some of those put new intervals: H28's own recount gives +0.021 [-0.024, 0.060] with other draws
   (`results/h28/report.md:79`), and code audits r37, r38, r40, r41 and r42 form intervals (ledger rows 5, 7, 9, 11 and 13). The
   recounts that are meant are D54's, D55's and D58's own (code audits r48, r49 and r52), and none of them forms a new interval
   (`code-audit-20261226-r48.md:181`, `code-audit-20261226-r49.md:226`, `code-audit-20261226-r52.md:223`). The fix restores the
   possessive. Its source tag is the comment line above the sentence. The PDF is rebuilt and committed.

## Notes that need no fix

- **D60 landed after r66 and is not printed.** D60 (protocol 88d22a58, 2026-12-27 10:27 PT) puts a pair-bootstrap interval on d
  for H27's rows. Its protocol and `run.py` say it reads no H28 file. So it is one more unreported post hoc check of fresh seeds,
  and "at least ten" holds as a floor (eleven). It also scores H27's three-seed pool, whose routes are those of H28's seeds 27 to
  29, so a reading by routes alone would count it as a 29th look. Its intervals are on m23's and behaviour's margins, not on a
  caption contrast, so neither "14" nor "Sixteen" would move. "At least 25" is a floor either way.
- **Two UniAD per-unit tables in `docs/research/comparison-table.md`.** Appendix A prints the final UniAD points (caption 0.11 and
  0.03, behaviour 0.04 and 0.02; `comparison-table.md:30`, `:37`). The per-unit table at `:96-98` holds the interim UniAD run
  (its `query-mean` 0.42 on PedestriansOnRoad is the interim value, `:34`), with caption 0.13 and 0.04 there. Caption is above
  behaviour on both units in both tables, so no printed word depends on which is read. The mock's comment tag at `main.tex:1291`
  cites `:96-103` only for "no per-unit interval", which holds for both.
- **"The nulls on H27 rise and widen" (1953).** On two-seed H27 every row's collapsed null median and SD exceed its route-level
  ones (SDs 1.01 to 1.39 times). On H21b they only mostly widen (j09 0.94 times), but the sentence speaks of H27.
- **"none reaches the other four rows" (1946)** is D57's statement. Under D59's collapse `query-mean` is reached by 11 draws; the
  D59 sentence makes no claim about the other rows.

## Build

Built with tectonic from the working tree (fe082e93 plus the fix): 30 pages, 0 undefined references. The body ends on page 9
("Proxy and simulator" closes page 9) and the references start on page 10. The fixed sentence prints "D58 and their recounts" once
and "the recounts put no new" no longer prints. The PDF is committed as `docs/mock-paper/neurips/mock-paper-neurips.pdf`.

## Not verified, and limits

- A quoted claim shows that the source holds the words. It does not re-derive what the source itself measured.
- Nothing was rerun. Every number is read from D54's, D57's, D58's and D59's `results.json`, H27's and H27b's reports, the
  chance-floor report, the comparison table, code audits r48, r49, r51 and r52 and the review ledgers.
- The ledger recount checks each row's commit, plan order, locked cell and above-0 call. It does not search for looks that the
  ledgers missed. r47 calls its count a floor, and so does this check. D60 is the one new candidate (notes).
- The count of 57 rests on F5's to F9's earlier recounts. F11 rechecked that the 57 each have a protocol and a printed name and
  that r54's eight are still unprinted. It did not reread the earlier checks themselves.
- No UniAD file, nothing under `gaps/sealed/` and nothing under `docs/paper/` was opened. UniAD per-unit points were read from
  `docs/research/comparison-table.md` and `results/h21/chance-floor/report.md`, as fact checks since 2026-12-20 have done.
- Review r67 edits main.tex in parallel. Whichever lands first moves the line numbers; then `recount.py`'s `BASE` must move
  forward, and the coverage check will list any new sentence.

## Commands

```bash
cp ~/autoresearch-local/wip/20261227-154021-5898/factcheck-mock-20261227-f11/* results/h21/factcheck-mock-20261227-f11/
git apply --3way ~/autoresearch-local/wip/20261227-154021-5898/uncommitted.patch
git log --format='%h %ad %s' --date=format:'%m-%d %H:%M' 9501cd68..origin/main -- docs/mock-paper/neurips/main.tex
git diff -U0 --word-diff=plain 9501cd68 eb670361 -- docs/mock-paper/neurips/main.tex
git diff eb670361 origin/main -- docs/mock-paper/neurips/main.tex
PYTHONPATH=src /opt/miniconda3/bin/python results/h21/factcheck-mock-20261227-f11/recount.py > results/h21/factcheck-mock-20261227-f11/recount.txt
cd docs/mock-paper/neurips && tectonic -X compile --outdir $TMPDIR/f11build --keep-logs main.tex
pdfinfo $TMPDIR/f11build/main.pdf; grep -ci undefined $TMPDIR/f11build/main.log
pdftotext -f 10 -l 10 -layout $TMPDIR/f11build/main.pdf - | head -3
python scripts/check_sealed_imports.py
```

## Rows

`claims.tsv` holds every claim row with its method and note. `ledger.tsv` holds the 25 ledger rows. `recount.txt` is the run's
output.

### Sentences

| Id | Where (line at fe082e93) | Sentence as printed |
|---|---|---|
| T01 | Section 4.2, main.tex:742 | So are Section 6's 57 dev-pool and fresh-seed checks, none corrected. |
| T02 | Section 6, main.tex:1133 | On fresh SimLingo seeds no fall of m23 is shown (no conclusion, then high at 2.18), but those seeds reuse the searched model and pairs, so they cannot rule out selection. |
| T03 | Section 6, main.tex:1178 | Post hoc checks add more, all descriptive: 57 reported here and at least ten not. |
| T04 | App. A, main.tex:1299 | It is above behaviour on every TF++ unit and, at the point, on both UniAD units, though on RightConstruction both are at chance (0.03 against 0.02). |
| T05 | App. A, main.tex:1297 | ... CustomObstacles (0.32 against 0.17), the unit that adds the most to the lead on fresh seeds (Appendix E; all point estimates, with no per-unit interval). |
| T06 | App. E, H28, main.tex:1802 | D46 to D55 name ten checks of this pool made after H28's result, each with a protocol committed before its code and a report under results/h21/; an eleventh, D58, splits D54's and D55's margins below by unit and is not reported here. |
| T07 | App. E, H28, main.tex:1803 | Counting H28's own three looks and its recount (below) and ten code audits that computed a new reading, random stream or search as well, at least 25 analyses looked at this pool after the result, each with the locked read known. |
| T08 | App. E, H28, main.tex:1803 | The 14 that put an interval on the locked lead or on a direct variant of it all include 0, so H28 stays "not shown". |
| T09 | App. E, H28, main.tex:1805 | Sixteen put some other interval above 0 for captions: on another metric, a unit's term, one seed or run, one of the pool's two parts, an interval method that the plan rules out, or another rival. |
| T10 | App. E, H28, main.tex:1807 | The random-member nulls of D54 and D55 below, D58 and the recounts put no new interval on any contrast. |
| T11 | App. E, H28, main.tex:1841 | Post hoc (D54), random members in the caption row's own groups, with each group's place and size kept on every seed, score a median of 0.073 over 10,000 draws (the middle 95% of draws lie between 0.068 and 0.077), ... |
| T12 | App. E, H27, main.tex:1942 | The locked sentence's "random groups" are the floor's, disjoint and of one size (Section 3). |
| T13 | App. E, H27, main.tex:1943 | Post hoc (D57), planned after this reading and many checks of H27 were known, random members from the same seed fill each H27 row's own groups instead, with each group's place, size and overlaps with the others kept on every seed, as in D55 above. |
| T14 | App. E, H27, main.tex:1945 | Over 10,000 draws per row the seven null medians are 0.93 to 1.00 times the floor. |
| T15 | App. E, H27, main.tex:1945 | Of the draws, 2 reach m23's 0.125 (1.34 times its null's median of 0.094), 27 reach m40's and 76 reach behaviour's 0.117 (1.28 times its 0.091); none reaches the other four rows. |
| T16 | App. E, H27, main.tex:1947 | Measured from each row's own null, m23's margin exceeds behaviour's by 0.006 of its +0.008 lead (on top-10 behaviour's is larger by 0.036), and on PedestriansOnRoad m23 scores below its null's mean (0.061 against 0.075). |
| T17 | App. E, H27, main.tex:1949 | A recount on another random stream agrees (code audit, post hoc). |
| T18 | App. E, H27, main.tex:1950 | These are points without an interval, with the routes held fixed, and the locked reading stays no conclusion. |
| T19 | App. E, H27, main.tex:1952 | D59, planned after D57 and its recount, asks the same with each pair's seed copies counted once. |
| T20 | App. E, H27, main.tex:1952 | Post hoc and descriptive (D59), counted by distinct scenarios (slice and twin kept apart, as in D51 above) after the same shuffle, the nulls on H27 rise and widen: 108 of 10,000 draws reach m23's 0.119, but 283 reach behaviour's 0.124 and 3,760 reach m40's, so those two no longer sit in their nulls' top 2.5% (behaviour's 2.8% is two Monte Carlo standard errors from that line), and behaviour's margin exceeds m23's by 0.004 (by 0.041 on top-10). |
| T21 | App. E, H27, main.tex:1956 | On H21b, the dev pool that chose m23, 785 draws reach behaviour's score and 6 reach m23's. |
| T22 | App. E, H27, main.tex:1957 | The routes are again held fixed, and the locked reading stays no conclusion. |
| T23 | App. G, main.tex:2417 | The 57 post hoc checks reported here, at least ten more of the dev pool and fresh seeds that are not, H27b's descriptive readings and its recount, and H28's secondary, order-free and group-order readings, its recount and audits' rereadings of D46 to D49 add more. |
| T24 | App. H (Timeline), main.tex:2687 | 2026-12-27 & 57 reported post hoc checks of the dev pool and fresh seeds since 2026-12-07, and H27b's recount |
| T25 | Checklist 7, main.tex:2829 | The 42 final intervals, those of the 57 reported post hoc checks and at least ten unreported ones, H27b's and H28's are not corrected for each other (Section 6). |

### Claims

| Id | Sentence | Claim | Printed | Source value | Source file:line | Verdict |
|---|---|---|---|---|---|---|
| C001 | T01 | 57 dev-pool and fresh-seed post hoc checks reported | 57 dev-pool and fresh-seed checks | 57 reported (41 listed + fixed-units + D44, D45, H28 round 2 + D46-D55 + D57, D59; protocols present True; unnamed []) | main.tex:1155 (folder tag), main.tex:733 (r54's eight); protocol files; docs/research/experiments/d57-h27-size-null/protocol.md:1; docs/research/experiments/d59-collapsed-size-null/protocol.md:1 | S |
| C002 | T01 | none corrected: D57 and D59, the two added, are not significance tests and store no interval | none corrected | D57, D59 results.json hold no interval key: True | docs/research/experiments/d57-h27-size-null/protocol.md:10; docs/research/experiments/d59-collapsed-size-null/protocol.md:11 | S |
| C003 | T02 | no conclusion: H27's locked word for m23 (ratio 1.27, above the 'fell' bar of 1.2) | no fall of m23 is shown (no conclusion | no_conclusion; R 1.27; fell at 1.2 or below | results/h27/report.md:7; results/h27/report.md:12-13 | S |
| C004 | T02 | then high at 2.18: H27b's locked word and ratio | 2.18 | 2.1800 | results/h27b/report.md:8-9 | S |
| C005 | T02 | no fall is shown: neither locked fresh-seed test (H27, H27b) read 'fell'; the protocol's 'fell' is R <= 1.2 | seeds no fall of m23 is shown | H27 no_conclusion True; H27b high True; 'fell' rule: \| `fell` \| R <= 1.2 \| "On fresh SimLingo | docs/research/experiments/h27-fresh-seeds/protocol.md:40; results/h27/report.md:7; results/h27b/report.md:9 | S |
| C006 | T02 | those seeds reuse the searched model (SimLingo) and pairs: H21b's configs with only the route seed changed | but those seeds reuse | quotes '`f2d-h21b-s25.yaml` unchanged except `route.seed` (27, 28)' | docs/research/experiments/h27-fresh-seeds/protocol.md:20 | S |
| C007 | T03 | 57 reported here | 57 reported here | 57 reported (41 listed + fixed-units + D44, D45, H28 round 2 + D46-D55 + D57, D59; protocols present True; unnamed []) | main.tex:1155 (folder tag), main.tex:733 (r54's eight); protocol files; docs/research/experiments/d57-h27-size-null/protocol.md:1; docs/research/experiments/d59-collapsed-size-null/protocol.md:1 | S |
| C008 | T03 | at least ten not reported (r54's eight, D56 and D58; D60 also unprinted) | at least ten not | 8 of r54's 8 still unprinted with protocols; unprinted: D56 True, D58 True, D60 True (D58 named only on lines [1802, 1807]); so 11 unreported; protocols added since 2026-12-24 18:00 PT: ['d49', 'd50', 'd51', 'd52', 'd53', 'd54', 'd55', 'd56', 'd57', 'd58', 'd59', 'd60'] | main.tex:1155 (folder tag), main.tex:733 (r54's eight); protocol files; docs/research/experiments/d57-h27-size-null/protocol.md:1; docs/research/experiments/d59-collapsed-size-null/protocol.md:1; docs/research/experiments/d56-h21b-size-null/protocol.md:1; docs/research/experiments/d58-size-null-per-unit/protocol.md:1; docs/research/experiments/d60-margin-d-interval/protocol.md:1 | S |
| C009 | T03 | all descriptive: D57 and D59 say 'Post hoc, descriptive' in their protocol headers | descriptive: 57 reported here | {'d57': True, 'd59': True} | docs/research/experiments/d57-h27-size-null/protocol.md:3; docs/research/experiments/d59-collapsed-size-null/protocol.md:3 | S |
| C010 | T04 | TF++: caption above B3-behaviour on all six units (per-unit points) | It is above behaviour on every TF++ unit | caption [0.2, 0.16, 0.29, 0.06, 0.22, 0.07], behaviour [0.12, 0.05, 0.07, 0.04, 0.08, 0.03] | docs/research/comparison-table.md:100-101 | S |
| C011 | T04 | UniAD: caption above B3-behaviour at the point on both primary units (PedestriansOnRoad, RightConstruction) | at the point, on both UniAD units | caption [0.11, 0.03], behaviour [0.04, 0.02]; two primary units, PedestriansOnRoad and RightConstruction | docs/research/comparison-table.md:30; docs/research/comparison-table.md:37; results/h21/chance-floor/report.md:59; main.tex:2362 (units with 16 and 11 failing routes) | S |
| C012 | T05 | the per-unit numbers are points: the per-unit table prints no interval | point estimates, with no per-unit interval) | 8 table lines, none with a bracketed interval | docs/research/comparison-table.md:96-103 | S |
| C013 | T04 | RightConstruction points, caption and B3-behaviour | 0.03 0.02 | 0.0300 0.0200 | docs/research/comparison-table.md:30; docs/research/comparison-table.md:37 | S |
| C014 | T04 | both at chance on RightConstruction: a large share of null-2 draws reaches each score | though on RightConstruction both are at chance | conservative shares by size: caption 0.101 to 0.62, behaviour 0.113 to 0.986; report: 'caption ... is at chance on RightConstruction' | results/h21/chance-floor/report.md:203-214; results/h21/chance-floor/report.md:38 | S |
| C015 | T06 | an eleventh check of this pool: D58's protocol committed alone after H28's result and before run.py; report under results/h21/; run.py reads P5 (D54's and D55's loaders) | an eleventh, D58 | d58 protocol 953c276e 2026-12-26 23:15:09 alone True, run.py 895257b4 2026-12-26 23:18:43, report True; reads H28 True; all eleven True | git log of docs/research/experiments/d58-size-null-per-unit/protocol.md and results/h21/d58-size-null-per-unit/run.py; results/h21/d58-size-null-per-unit/run.py:65-66 | S |
| C016 | T06 | splits D54's and D55's margins by unit: D58's H28 cell splits the caption row's, behaviour's and the infraction log's margins | splits D54's and D55's margins below by unit | splits.H28 rows ['B3_behaviour', 'B3_infraction', 'caption'] | results/h21/d58-size-null-per-unit/results.json:277 | S |
| C017 | T06 | not reported here: no D58 number is printed; 'D58' appears only in the count passage | and is not reported here | printed lines naming D58: [1802, 1807]; unprinted True | main.tex printed lines; results/h21/review-20261227-r66.md:195 | S |
| C018 | T07 | H28's files: three looks and the recount (ledger rows 1 to 4) | three looks and its recount (below) | 4 rows: second round, order-free, recount, order check | results/h28/report.md:26; results/h28/report.md:37; results/h28/report.md:79; results/h28/check.md:3 | S |
| C019 | T07 | ten code audits (r37, r38, r40 to r44, r48, r49, r52) | ten code audits that computed a new reading, | 10 audit rows: ['r37', 'r38', 'r41', 'r40', 'r42', 'r43', 'r44', 'r48', 'r49', 'r52'] | ledger.tsv here, rows 5, 7, 9, 11, 13, 15, 17, 21, 23, 25 | S |
| C020 | T07 | the rule: a new reading, random stream or search (M1's words) | random stream or search as well | quotes '(another reading, another random stream or a new search)' | results/h21/m1-h28-posthoc-chain/ledger.md:14 | S |
| C021 | T07 | at least 25 looks after the result (r63's 23 + r66's 24 and 25), a floor | at least 25 analyses looked at this pool after the result | 25 looks: 4 in H28's files (3 + recount), 11 D-checks with a protocol, 10 code audits ['r37', 'r38', 'r41', 'r40', 'r42', 'r43', 'r44', 'r48', 'r49', 'r52']; every first number after 6bbb8252 True; locked cell 14, all include 0 True; above 0 for captions 16 | results/h21/code-audit-20261226-r47/ledger.tsv:2-20; results/h21/review-20261226-r61.md:86-95; results/h21/review-20261226-r62.md:58-68; results/h21/review-20261226-r63.md:42-52; results/h21/review-20261227-r66.md:49-69; row sources in ledger.tsv here; results/h21/code-audit-20261226-r47.md:237 (a floor) | S |
| C022 | T07 | each with the locked read known: every row's first number is after H28's result 6bbb8252 | each with the locked read known | all 25 first-number commits after 2026-12-24 01:48:28: True | ledger.tsv here (column after) | S |
| C023 | T08 | 14 of 25 looks put an interval on the locked lead or a direct variant; all include 0 | The 14 that put | rows [1, 3, 4, 5, 6, 7, 8, 10, 11, 12, 13, 16, 18, 19]: 14, every one includes 0 | ledger.tsv here (columns locked, locked source) | S |
| C024 | T09 | 16 of 25 looks put some other interval above 0 for captions | Sixteen put some other | rows [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 16, 18, 19]: 16 | ledger.tsv here (columns above 0, above-0 source) | S |
| C025 | T10 | D54 and r48 (its recount) form no new interval: D54's one interval is its gate copy of the locked cell | The random-member nulls of D54 and D55 below | D54: True; True; r48: only interval is the gate's copy of the stored locked cell (+0.0208 [-0.0270, 0.0618], equal True); r48: 'Neither adds an interval on the locked contrast' | results/h21/d54-h28-size-null/results.json:33; results/h21/d54-h28-size-null/results.json:54; results/h21/code-audit-20261226-r48.md:181; results/h21/code-audit-20261226-r48/recount-seed48.json:200 | S |
| C026 | T10 | D55 and r49 (its recount) form no interval | D58 and the recounts put no new interval on any contrast | D55: no interval or bootstrap key in results.json or run.py; d is 'a ruler for a point, not a test'; r49: no interval key in either recount; r49: 'None of the three puts an interval on the locked cell or on any caption contrast'; its 'about [-0.030, 0.058]' for d is 'my reasoning, not a measurement' | docs/research/experiments/d55-h28-rival-size-null/protocol.md:129; results/h21/d55-h28-rival-size-null/results.json; results/h21/code-audit-20261226-r49.md:226; results/h21/code-audit-20261226-r49.md:186 | S |
| C027 | T10 | D58 and r52 (its recount) form no interval | D58 and the recounts put no new interval | D58: no interval or bootstrap key in results.json or run.py; report: 'Every number below is a point ... with no interval'; r52: no interval key in either recount; r52: 'It forms no interval and puts nothing above 0' | results/h21/d58-size-null-per-unit/report.md:5; results/h21/code-audit-20261226-r52.md:223 | S |
| C028 | T10 | scope: 'the recounts' (no possessive) covers the recounts the passage names, H28's own among them | D58 and the recounts put no new interval | recounts on this pool that put a new interval: ['H28 recount, other draws (600, seed 7)', 'code audit r37 (reverse tie order)', 'code audit r38 of D46', 'code audit r41 of D47', 'code audit r40 of D48', 'code audit r42 of D49']; H28's recount: +0.021 [-0.024, 0.060] with other draws | results/h28/report.md:79; ledger.tsv here, rows 3, 5, 7, 9, 11, 13 | W |
| C029 | T11 | the null's median (rank-averaged), the statistic now named | 0.073 | 0.0727 | results/h21/d54-h28-size-null/results.json:60 | S |
| C030 | T12 | the locked sentences name 'random groups', and R is the ratio to the floor | The locked sentence's "random groups" | quotes "the search finalist's level is between its in-sample level and random " | docs/research/experiments/h27-fresh-seeds/protocol.md:41 | S |
| C031 | T12 | the floor's groups are disjoint and of one size (null 2: 10 disjoint random axes of s failing routes each) | are the floor's, disjoint and of one size | quotes '10 disjoint random axes of s failing routes each' | results/h21/chance-floor/report.md:46 | S |
| C032 | T13 | post hoc, planned after H27's locked read and many checks (D15 to D45) | Post hoc (D57), planned after this reading and many checks of H27 were known | quotes "It was designed after H27's locked read (`no_conclusion`, m23's ratio " | docs/research/experiments/d57-h27-size-null/protocol.md:4 | S |
| C033 | T13 | planned: protocol committed alone before run.py and results | Post hoc (D57) | protocol 390d39b3 2026-12-26 18:30:27 alone True, run.py 835f9e0e 2026-12-26 18:32:23, results f67121cc 2026-12-26 18:36:08 | git log of docs/research/experiments/d57-h27-size-null/protocol.md, results/h21/d57-h27-size-null/run.py and results.json | S |
| C034 | T13 | same-seed members fill each row's own groups; place, size and overlaps kept on every seed (D55's class rule) | with each group's place, size and overlaps with the others kept on every seed, as in D55 above | quotes 'So every group keeps its place, its route count on every seed and ever' | docs/research/experiments/d57-h27-size-null/protocol.md:100 | S |
| C035 | T14 | draws per row; the lowest and highest null median over B1 random (the floor) of the seven rows | 10,000 0.93 1.00 | 10000 0.9257 1.0034 | results/h21/d57-h27-size-null/results.json:6; results/h21/d57-h27-size-null/results.json pools.two_seed.readings.*.rank_averaged.null_median_over_B1 | S |
| C036 | T15 | m23: draws at or above, real score, times its null's median, the median | 2 0.125 1.34 0.094 | 2 0.1252 1.3377 0.0936 | results/h21/d57-h27-size-null/results.json:661 | S |
| C037 | T15 | m40: draws at or above | 27 | 27 | results/h21/d57-h27-size-null/results.json:739 | S |
| C038 | T15 | B3-behaviour: draws at or above, real score, times its null's median, the median | 76 0.117 1.28 0.091 | 76 0.1168 1.2813 0.0912 | results/h21/d57-h27-size-null/results.json:895 | S |
| C039 | T15 | none reaches the other four rows (j09, B3-infraction, query-mean, img-mean-allseq) | none reaches the other four | at or above: {'j09': 0, 'B3_infraction': 0, 'query-mean': 0, 'img-mean-allseq': 0} | results/h21/d57-h27-size-null/results.json pools.two_seed.readings.*.rank_averaged.real | S |
| C040 | T16 | d (m23's margin minus behaviour's) and the lead it is part of | 0.006 +0.008 | 0.0060 0.0083 | results/h21/d57-h27-size-null/results.json:1193 | S |
| C041 | T16 | top-10 d, behaviour's margin the larger | 0.036 | 0.0362 | results/h21/d57-h27-size-null/results.json:1203 | S |
| C042 | T16 | m23 on PedestriansOnRoad: real score and its null's mean | 0.061 0.075 | 0.0612 0.0748 | results/h21/d57-h27-size-null/results.json:1255 | S |
| C043 | T17 | r51 (separate code) equals D57 on seed 57, and on its seed-51 stream every printed rounded number and 'none of the other four' hold | A recount on another random stream agrees (code | seed 57 equal True; seed 51 printed values hold True; counts there 2, 25, 85 (D57's own stream gives 2, 27, 76); call 'keep, with corrections in wording' | results/h21/code-audit-20261226-r51/compare.txt:1; results/h21/code-audit-20261226-r51/recount-seed51.json; results/h21/code-audit-20261226-r51.md:3 | S |
| C044 | T17 | post hoc: r51's stream committed after H28's locked read and after D57's results | (code | r51 aba410c0 2026-12-26 23:22:54; D57 results f67121cc 2026-12-26 18:36:08 | git log results/h21/code-audit-20261226-r51/recount-seed51.json | S |
| C045 | T18 | points without an interval: D57's results.json holds no interval key | These are points without an interval | no interval key True | results/h21/d57-h27-size-null/results.json | S |
| C046 | T18 | routes held fixed | with the routes held fixed | quotes 'It holds the 393 routes fixed' | docs/research/experiments/d57-h27-size-null/protocol.md:10 | S |
| C047 | T18 | the locked reading stays no conclusion | the locked reading stays no conclusion | post hoc, descriptive; cannot change H27's locked no_conclusion; not a significa | results/h21/d57-h27-size-null/results.json:5 | S |
| C048 | T19 | planned after D57 and its recount (code audit r51) | D59, planned after D57 and its recount | quotes 'It was designed after D56 (H21b) and D57 (H27) and their code audits (' | docs/research/experiments/d59-collapsed-size-null/protocol.md:4 | S |
| C049 | T19 | planned: protocol committed alone after D57's results and r51's stream, before run.py and results | D59, planned after D57 | protocol 666146c8 2026-12-27 05:23:53 alone True, run.py f126d202 2026-12-27 05:41:46, results ecc0daa7 2026-12-27 06:05:04; D57 results 2026-12-26 18:36:08, r51 2026-12-26 23:22:54 | git log of docs/research/experiments/d59-collapsed-size-null/protocol.md, results/h21/d59-collapsed-size-null/run.py and results.json | S |
| C050 | T19 | the same question with each pair's seed copies counted once | asks the same with each pair's seed copies counted once | quotes 'does each row still score above random groups of its own shape when a ' | docs/research/experiments/d59-collapsed-size-null/protocol.md:1 | S |
| C051 | T20 | post hoc and descriptive: D59's label | Post hoc and descriptive (D59) | post hoc, descriptive; H21b chose m23 (not evidence); cannot | results/h21/d59-collapsed-size-null/results.json:5 | S |
| C052 | T20 | counted by distinct scenarios, slice and twin kept apart: D26's any-copy rule, an item is a pair with its role | counted by distinct scenarios (slice and twin kept apart, as in D51 above) | D26 any-copy rule: item = (pair key, role) | results/h21/d59-collapsed-size-null/results.json:8 | S |
| C053 | T20 | after the same shuffle: D56's and D57's within-seed shuffle on routes, then the collapse | after the same shuffle | quotes "**Relabelling: D56's and D57's own-shape rule, imported**" | docs/research/experiments/d59-collapsed-size-null/protocol.md:81 | S |
| C054 | T20 | the nulls on H27 rise and widen: every two-seed row's collapsed null median and SD exceed its route-level ones | the nulls on H27 rise and widen | median up, SD up by row: {'m23': (True, True), 'm40': (True, True), 'j09': (True, True), 'B3_behaviour': (True, True), 'B3_infraction': (True, True), 'query-mean': (True, True), 'img-mean-allseq': (True, True)}; report: medians +0.004 to +0.014, SDs 1.01 to 1.39 times | results/h21/d59-collapsed-size-null/results.json pools.two_seed.cells.primary.rank_averaged.rows.*.route/any.null; results/h21/d59-collapsed-size-null/report.md:62-64 | S |
| C055 | T20 | m23: draws at or above, of 10,000, and its collapsed real score | 108 10,000 0.119 | 108 10000 0.1191 | results/h21/d59-collapsed-size-null/results.json pools.two_seed.cells.primary.rank_averaged.rows.m23.any.real | S |
| C056 | T20 | B3-behaviour: draws at or above and its collapsed real score; m40: draws at or above | 283 0.124 3,760 | 283 0.1238 3760 | results/h21/d59-collapsed-size-null/results.json pools.two_seed.cells.primary.rank_averaged.rows.{B3_behaviour,m40}.any.real | S |
| C057 | T20 | those two no longer in their nulls' top 2.5%: shares above 0.025 collapsed, below it at route level (D57) | so those two no longer sit in | collapsed shares {'B3_behaviour': 0.0283, 'm40': 0.376, 'm23': 0.0108}; D57 route-level counts behaviour 76, m40 27 of 10,000 | results/h21/d59-collapsed-size-null/results.json; results/h21/d57-h27-size-null/results.json | S |
| C058 | T20 | behaviour's 2.8%, two Monte Carlo standard errors from the 0.025 line | behaviour's 2.8% is two Monte Carlo standard errors | share 0.0283; report: '0.0283, is 2.0 Monte Carlo SEs of 0.0017 above 0.025' | results/h21/d59-collapsed-size-null/results.json; results/h21/d59-collapsed-size-null/report.md:39 | S |
| C059 | T20 | collapsed d: behaviour's margin minus m23's, rank-averaged and top-10 | 0.004 0.041 | 0.0038 0.0413 | results/h21/d59-collapsed-size-null/results.json pools.two_seed.cells.primary.{rank_averaged,top10}.comparison.any.difference | S |
| C060 | T21 | H21b: draws at or above behaviour's and m23's collapsed scores | 785 6 | 785 6 | results/h21/d59-collapsed-size-null/results.json pools.h21b.cells.primary.rank_averaged.rows.{B3_behaviour,m23}.any.real | S |
| C061 | T21 | H21b is the dev pool that chose m23 (so not evidence) | On H21b, the dev pool that chose m23 | post hoc, descriptive; H21b chose m23 (not evidence); cannot change H2 | results/h21/d59-collapsed-size-null/results.json:5 | S |
| C062 | T22 | routes held fixed | The routes are again held fixed | quotes "Each pool's routes are held fixed" | docs/research/experiments/d59-collapsed-size-null/protocol.md:11 | S |
| C063 | T22 | the locked reading stays no conclusion | the locked reading stays no conclusion | post hoc, descriptive; H21b chose m23 (not evidence); cannot change H27's locked no_conclu | results/h21/d59-collapsed-size-null/results.json:5 | S |
| C064 | T23 | 57 reported | The 57 post hoc checks reported here | 57 reported (41 listed + fixed-units + D44, D45, H28 round 2 + D46-D55 + D57, D59; protocols present True; unnamed []) | main.tex:1155 (folder tag), main.tex:733 (r54's eight); protocol files; docs/research/experiments/d57-h27-size-null/protocol.md:1; docs/research/experiments/d59-collapsed-size-null/protocol.md:1 | S |
| C065 | T23 | at least ten more not reported, of the dev pool (D56, D58, r54's) and fresh seeds | at least ten more of the dev pool and fresh seeds that are not | 8 of r54's 8 still unprinted with protocols; unprinted: D56 True, D58 True, D60 True (D58 named only on lines [1802, 1807]); so 11 unreported; protocols added since 2026-12-24 18:00 PT: ['d49', 'd50', 'd51', 'd52', 'd53', 'd54', 'd55', 'd56', 'd57', 'd58', 'd59', 'd60'] | main.tex:1155 (folder tag), main.tex:733 (r54's eight); protocol files; docs/research/experiments/d57-h27-size-null/protocol.md:1; docs/research/experiments/d59-collapsed-size-null/protocol.md:1; docs/research/experiments/d56-h21b-size-null/protocol.md:1; docs/research/experiments/d58-size-null-per-unit/protocol.md:1; docs/research/experiments/d60-margin-d-interval/protocol.md:1 | S |
| C066 | T23 | audits with intervals reread H28 (r37) and D46 to D49 only; r43, r44, r48, r49, r52 form none | audits' rereadings of D46 to D49 add more | with an interval: ['code audit r37 (reverse tie order)', 'code audit r38 of D46', 'code audit r41 of D47', 'code audit r40 of D48', 'code audit r42 of D49']; none: ['code audit r43 of D50', 'code audit r44 of D51', 'code audit r48 of D54 (seed-48 stream)', 'code audit r49 of D55 (seed-49 stream, per-unit places)', 'code audit r52 of D58 (seed-52 stream)'] | ledger.tsv here | S |
| C067 | T24 | row dated 2026-12-27, when the count reached 57 (D59's results) | 2026-12-27 & 57 reported post hoc checks | 57 reported (41 listed + fixed-units + D44, D45, H28 round 2 + D46-D55 + D57, D59; protocols present True; unnamed []); D59 results ecc0daa7 2026-12-27 06:05:04 | main.tex:1155 (folder tag), main.tex:733 (r54's eight); protocol files; docs/research/experiments/d57-h27-size-null/protocol.md:1; docs/research/experiments/d59-collapsed-size-null/protocol.md:1; git log results/h21/d59-collapsed-size-null/results.json | S |
| C068 | T25 | 57 reported and at least ten unreported | those of the 57 reported post hoc checks and at least ten unreported ones | 57 reported (41 listed + fixed-units + D44, D45, H28 round 2 + D46-D55 + D57, D59; protocols present True; unnamed []); 8 of r54's 8 still unprinted with protocols; unprinted: D56 True, D58 True, D60 True (D58 named only on lines [1802, 1807]); so 11 unreported; protocols added since 2026-12-24 18:00 PT: ['d49', 'd50', 'd51', 'd52', 'd53', 'd54', 'd55', 'd56', 'd57', 'd58', 'd59', 'd60'] | main.tex:1155 (folder tag), main.tex:733 (r54's eight); protocol files; docs/research/experiments/d57-h27-size-null/protocol.md:1; docs/research/experiments/d59-collapsed-size-null/protocol.md:1; docs/research/experiments/d56-h21b-size-null/protocol.md:1; docs/research/experiments/d58-size-null-per-unit/protocol.md:1; docs/research/experiments/d60-margin-d-interval/protocol.md:1 | S |

### Look ledger

| Row | Look | Protocol | First number (PT) | Locked cell | Its source | Above 0 for captions | Its source | Kind | Against r47 / r61 / r62 / r63 / r66 |
|---|---|---|---|---|---|---|---|---|---|
| 1 | H28 second set of descriptions | be847861 | 1f275c3a 2026-12-24 01:57:30 | includes 0 | results/h28/report.md:30 | yes | results/h28/report.md:32 | one of the pool's two parts (P2, round 2) | agrees |
| 2 | H28 order-free score (top-10) | none | 1f275c3a 2026-12-24 01:57:30 | none | results/h28/report.md:44 | yes | results/h28/report.md:48 | another metric (top-10) | agrees |
| 3 | H28 recount, other draws (600, seed 7) | none | 1f275c3a 2026-12-24 01:57:30 | includes 0 | results/h28/report.md:79 | yes | results/h28/report.md:80 | one of the pool's two parts (P2) | agrees |
| 4 | H28 order check and its own recount | none | 92ed9667 2026-12-24 02:06:26 | includes 0 | results/h28/check.md:10 | yes | results/h28/check.md:10 | one of the pool's two parts (P2) | agrees |
| 5 | code audit r37 (reverse tie order) | none | bd088ec0 2026-12-24 05:47:20 | includes 0 | results/h21/code-audit-20261224-r37.md:36 | yes | results/h21/code-audit-20261224-r37.md:37 | one of the pool's two parts (P2, reverse ties) | agrees |
| 6 | D46 seeds and units | 5d733478 | 23845874 2026-12-24 05:37:36 | includes 0 | results/h21/d46-h28-seeds-units/results.json:131 | yes | results/h21/d46-h28-seeds-units/report.md:89 | a unit's term (CustomObstacles share) | agrees |
| 7 | code audit r38 of D46 | none | e2656969 2026-12-24 15:06:34 | includes 0 | results/h21/code-audit-20261224-r38.md:138 | yes | results/h21/code-audit-20261224-r38.md:31 | one seed (seed 29 alone, P3 groups) | agrees |
| 8 | D47 inside CustomObstacles | 0e5bb005 | ded51e37 2026-12-24 15:07:52 | includes 0 | results/h21/d47-customobstacles-share/report.md:216 | yes | results/h21/d47-customobstacles-share/report.md:140 | a unit's term (CustomObstacles share) | agrees |
| 9 | code audit r41 of D47 | none | e6cc3050 2026-12-24 20:12:26 | none | results/h21/code-audit-20261226-r47/ledger.tsv:10 | yes | results/h21/code-audit-20261224-r41.md:130 | a unit's term on one part (rebuilt P2 share) | agrees |
| 10 | D48 metric, interval and tie order | ff9cc553 | 358e022a 2026-12-24 10:13:34 | includes 0 | results/h21/d48-h28-metric-interval/report.md:48 | yes | results/h21/d48-h28-metric-interval/report.md:77 | another rival and metric (top-1 minus B3-infraction); also top-10 | agrees |
| 11 | code audit r40 of D48 | none | 8368ef0c 2026-12-24 20:09:15 | includes 0 | results/h21/code-audit-20261224-r40.md:31 | yes | results/h21/code-audit-20261224-r40.md:44 | another rival (top-1 minus B3-infraction, two-stage method 3b, on its five new streams) | agrees |
| 12 | D49 other rivals | fb468311 | 2ffed6ba 2026-12-24 20:11:49 | includes 0 | results/h21/d49-h28-other-rivals/results.json:840 | yes | results/h21/d49-h28-other-rivals/report.md:213 | another rival (minus m23, without PedestriansOnRoad, P2 +0.112 [0.040, 0.186]) | agrees |
| 13 | code audit r42 of D49 | none | 072733b0 2026-12-25 06:29:09 | includes 0 | results/h21/code-audit-20261224-r42/compare.txt:51-59 | yes | results/h21/code-audit-20261224-r42/compare.txt:52 | one of the pool's two parts (P2 without FullyBlocked, seed 42) | agrees |
| 14 | D50 single pairs | e1da2892 | 3f485c71 2026-12-25 06:26:30 | none | results/h21/d50-h28-pair-influence/report.md:248 | no | results/h21/d50-h28-pair-influence/report.md:248 |  | agrees |
| 15 | code audit r43 of D50 | none | eaafbf5d 2026-12-25 11:41:09 | none | results/h21/code-audit-20261225-r43.md:78 | no | results/h21/code-audit-20261225-r43.md:78 |  | agrees |
| 16 | D51 seed copies counted once | 63a1934e | aa63d33e 2026-12-25 11:48:30 | includes 0 | results/h21/d51-h28-pair-collapsed/results.json:2614 | yes | results/h21/d51-h28-pair-collapsed/report.md:88 | another metric (top-10, any-copy) | agrees |
| 17 | code audit r44 of D51 | none | d7110a21 2026-12-25 16:42:31 | none | results/h21/code-audit-20261225-r44/score.json:1857 | no | results/h21/code-audit-20261225-r44/score.json:1857 |  | agrees |
| 18 | D52 every seed subset | 273598c3 | 4930e044 2026-12-25 16:39:30 | includes 0 | results/h21/d52-h28-seed-count/results.json:37 | yes | results/h21/d52-h28-seed-count/report.md:21 | another metric (top-10) on seed subsets | agrees |
| 19 | D53 each grouping run | 4e1aa9bb | 2cc220d7 2026-12-25 21:41:56 | includes 0 | results/h21/d53-h28-run-count/results.json:575 | yes | results/h21/d53-h28-run-count/results.json:71 | another metric (top-10), one run | agrees |
| 20 | D54 size-matched null | 2e25a8c4 | da0e3923 2026-12-26 08:01:21 | none | results/h21/d54-h28-size-null/results.json:33 | no | results/h21/d54-h28-size-null/results.json:54 |  | agrees |
| 21 | code audit r48 of D54 (seed-48 stream) | none | a6be1299 2026-12-26 13:03:17 | none | results/h21/code-audit-20261226-r48.md:181; results/h21/code-audit-20261226-r48/recount-seed48.json:200 | no | results/h21/code-audit-20261226-r48.md:181; results/h21/code-audit-20261226-r48/recount-seed48.json:200 |  | agrees |
| 22 | D55 rival size-matched null | 83e6b9a6 | edca56ed 2026-12-26 13:04:43 | none | docs/research/experiments/d55-h28-rival-size-null/protocol.md:129; results/h21/d55-h28-rival-size-null/results.json | no | docs/research/experiments/d55-h28-rival-size-null/protocol.md:129; results/h21/d55-h28-rival-size-null/results.json |  | agrees |
| 23 | code audit r49 of D55 (seed-49 stream, per-unit places) | none | 98ec5bbd 2026-12-26 18:19:24 | none | results/h21/code-audit-20261226-r49.md:226; results/h21/code-audit-20261226-r49.md:186 | no | results/h21/code-audit-20261226-r49.md:226; results/h21/code-audit-20261226-r49.md:186 |  | agrees |
| 24 | D58 per-unit split on P5 | 953c276e | 9cb0266f 2026-12-26 23:21:42 | none | results/h21/d58-size-null-per-unit/report.md:5 | no | results/h21/d58-size-null-per-unit/report.md:5 |  | agrees |
| 25 | code audit r52 of D58 (seed-52 stream) | none | bbd993d6 2026-12-27 07:23:59 | none | results/h21/code-audit-20261226-r52.md:223 | no | results/h21/code-audit-20261226-r52.md:223 |  | agrees |
