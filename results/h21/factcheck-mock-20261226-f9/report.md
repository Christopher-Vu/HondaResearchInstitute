Supported 51 / wrong 0 / unsupported 0 (`recount.py`: 51 claims in 19 printed sentences of the NeurIPS mock added or changed since F8). The look ledger recounts to 23 looks, 14 of 14 including 0 and 16 above 0, which is what the mock prints.
# Fact check F9: the NeurIPS mock paper, text changed since fact check F8

Post hoc, descriptive. Branch `lw/20261226-230553-8324`, read at main 9501cd68. F8 (`results/h21/factcheck-mock-20261226-f8/`)
judged `docs/mock-paper/neurips/main.tex` as it stood at 6bd5d045 and made no fix. This check judges every printed sentence that
`git diff 6bd5d045 9501cd68` adds or changes.

**Scope.** Six commits touch main.tex in that range. Review r62 (9b3bb484, 40719a25, 1a35f84e) printed D55, gave D54 code audit
r48's wording, and raised the counts to 22 looks and 55 post hoc checks. Review r63 (cce03572) applied code audit r49 to D55's
sentence, raised the look count to 23 and the unreported checks to "at least nine". Cite audits r47 (323fcac7) and r48 (2b4cb849)
add source comments only: `recount.py` finds 0 changed printed lines in either. F8 left r62 and r47 out of its range, because they
were on other branches then, so they are judged here for the first time. The rest of the diff is source-tag comments, which are not
printed and are not judged. Review r64 and cite audit r49 edit main.tex in parallel and are not in this range.

## Method

The method is F8's. A claim is one printed statement and can hold several numbers. **S** means supported, **W** wrong and **U**
unsupported. A number is S when the source value rounds to it at the printed precision. An inequality ("less than 0.001") is
judged on the unrounded value. Nothing is rerun: every value is read from the committed file that the sentence rests on.

`recount.py` reads main.tex at 9501cd68 with `git show`. Its helpers, its post hoc count and its ledger rows 1 to 20 are F8's code,
with the range moved. For each claim it asserts that the printed words are on the named line or the next two printed lines. It
names each source as file:line. For a JSON value this is the line that holds its key. It runs four checks and stops if one fails:

1. **Coverage.** Every changed printed line must be reached by a row. Result: 24 changed printed lines, all 24 reached, 0 left.
2. **The count.** The 55 reported checks are recounted from the repository, as F8 did for 54: the 41 folders in Section 6's tag,
   `results/h27/fixed-units`, D44, D45, H28's second round and D46 to D55. Each has its protocol file and is named on a printed
   line. For D46 to D55 the git order is checked: each protocol was committed alone, after H28's result (6bbb8252, 2026-12-24
   01:48 PT) and before its `run.py`. "At least nine" unreported: r54's eight are still unprinted, and so are D56 (protocol
   e9a2ef46, the dev pool) and D57 (protocol 390d39b3, H27's pool). So ten are unreported now. The protocols added since
   2026-12-24 18:00 PT are D49 to D57 and no others.
3. **The look ledger,** row by row (next section).
4. **Fixes.** There are none, so this check is empty.

Method of the 51 rows: 21 read from committed result files, 11 quoted from the file that holds the words, 14 counted from the
repository, its git log and the ledger, and 5 from git order alone. Eight rows reread numbers or words that F8 had already judged,
because their sentence changed around them (lines 1778, 1781, 1783 and 1815 to 1817).

## The look ledger, recounted

The mock's count passage (`main.tex:1777-1786`) rests on code audit r47's ledger (`results/h21/code-audit-20261226-r47/ledger.tsv`,
19 rows), review r61's row for D54 (`results/h21/review-20261226-r61.md:86-95`), review r62's rows for looks 21 and 22
(`results/h21/review-20261226-r62.md:58-68`) and review r63's row for look 23 (`results/h21/review-20261226-r63.md:42-52`).
`recount.py` rechecks each of the 23 rows against its own sources. `ledger.tsv` here holds the result with a file:line for each
cell. For each row:

- **Time.** The commit that first holds the row's numbers is after H28's result. All 23 are. For rows 21 to 23 the script also
  checks that the named commit is the first one to hold the row's output file: a6be1299 (`recount-seed48.json`), edca56ed (D55's
  `results.json`) and 98ec5bbd (`recount-seed49.json`).
- **Plan.** For the 11 rows with a plan (the second round and D46 to D55), the plan was committed alone, before the first number.
  All 11 pass.
- **Locked cell.** 14 rows put an interval on the locked lead or a direct variant: 1, 3 to 8, 10 to 13, 16, 18 and 19. All 14
  include 0. The three new rows have none. r48's `recount-seed48.json` holds one interval, and it is the gate's copy of the stored
  locked cell (+0.0208 [-0.0270, 0.0618], equal to `results/h28/read-s27-31.json`). D55's `results.json` and `run.py` and r49's two
  recount files hold no interval or bootstrap key.
- **Above 0 for captions.** 16 rows have one: 1 to 13, 16, 18 and 19, as in F8. Rows 21 to 23 have none. A null's spread with the
  routes held fixed is not an interval on a contrast (review r62, concern 415).
- **Against r47, r61, r62 and r63.** Every row's commit, locked cell and above-0 call matches its ledger row.

So the mock's numbers hold. There are 23 looks: 4 in H28's own files (three looks and the recount), 10 checks with a protocol (D46
to D55) and 9 code audits (r37, r38, r40, r41, r42, r43, r44, r48 and r49). The 14 locked cells all include 0, and 16 looks put
some other interval above 0 for captions.

## Counts

| Text (lines at 9501cd68) | Claims | S | W | U |
|---|---:|---:|---:|---:|
| Section 4.2, the post hoc count (729) | 2 | 2 | 0 | 0 |
| Section 6, limits list (1160) | 3 | 3 | 0 | 0 |
| Appendix E, H28: the count of looks (1777-1784) | 16 | 16 | 0 | 0 |
| Appendix E, H28: D54 with r48's wording (1815-1819) | 10 | 10 | 0 | 0 |
| Appendix E, H28: D55 with r49's wording (1823-1828) | 15 | 15 | 0 | 0 |
| Appendix G, many intervals (2368) | 3 | 3 | 0 | 0 |
| Appendix H, Timeline row (2636) | 1 | 1 | 0 | 0 |
| Checklist item 7 (2776) | 1 | 1 | 0 | 0 |
| **Total** | **51** | **51** | **0** | **0** |

## Fixes

None. No claim is wrong or unsupported, so `docs/mock-paper/neurips/` is not edited and the PDF is not rebuilt into the repository.

## Notes that need no fix

- **D57 landed after r63 and is not printed.** D57 (protocol 390d39b3, 2026-12-26 18:30 PT; results f67121cc, 18:36 PT) is a size
  null for H27's rows on H27's pool. Its `run.py` reads `results/h27/` and names no H28 file. So it is one more unreported post hoc
  check of fresh seeds, and "at least nine" still holds as a floor (ten). H27's three-seed pool uses the same drives as H28's seeds
  27 to 29 (61, 65 and 62 failing routes, `d57.../run.py:48`). Whether a check of H27's rows on those drives is a look at H28's pool
  is not settled by M1's rule, which speaks of "H28's fresh pool". Review r64 may want to decide it. Either way "at least 23" holds,
  because it is a floor.
- **r63's tags name only D49 to D56.** The tags at `main.tex:1159`, `:2367` and `:2775` say the protocols added since 2026-12-24
  18:00 PT are "only D49 to D56". At 9501cd68 the list is D49 to D57. The tags are not printed, and the printed "at least nine" is
  true. A later round that moves the count should name D57.
- **D55's own label says "look 20".** D55's `results.json` label and its protocol (`protocol.md:13-15`) call it look 20 under r47's
  count, or the 21st with D54. The mock does not number the looks, and review r62's ledger makes D55 look 22, after r48 (look 21).
  Both reflect what was committed when each was written. No printed word depends on it.
- **"Differs from the infraction log's by less than 0.001" (1826-1827).** The value is +0.000424 on D55's stream and +0.000472 on
  r49's seed 49 (`recount-seed49.json`). Both are below 0.001, and the wording does not print the fourth decimal, which depends on
  the stream.
- **"And their recounts, put no new interval on any contrast" (1782).** r49 writes that an interval for d "would be about [-0.030,
  0.058]" and calls this "my reasoning, not a measurement" (`code-audit-20261226-r49.md:185-186`). It was not computed, so it is not
  a new interval. r48's only interval is its gate copy of the locked cell, and a gate copy is not new.
- **"Audits' rereadings of D46 to D49" (2368).** This bullet counts uncorrected intervals (review r61's tag at `main.tex:2366`). Of
  the nine audits, r37, r38, r40, r41 and r42 form intervals, and they reread H28's group order and D46 to D49. r43, r44, r48 and
  r49 form none. So the list does not need D50 to D55.
- **"Every top-10 number below" (1784).** The sentence is unchanged; only its line moved. D55's new sentences hold no top-10
  number, so F8's note on it still covers everything below.

## Build

Built with tectonic from the working tree, which equals 9501cd68 for `docs/mock-paper/neurips/`: 30 pages, 0 undefined
references, 0 overfull boxes and 8 underfull boxes. The body ends on page 9 ("6 Discussion and limitations" is on page 9) and the
references start on page 10. pdftotext of every page equals the committed `mock-paper-neurips.pdf`, so that file is current and is
not recommitted.

## Not verified, and limits

- A quoted claim shows that the source holds the words. It does not re-derive what the source itself measured.
- Nothing was rerun. Every number is read from D54's and D55's `results.json`, H28's read file, code audit r48's and r49's
  recount files and compare output, and the review ledgers. Code audits r48 and r49 recounted D54 and D55 with separate code; this
  check did not recount them again.
- The ledger recount checks each row's commit, plan order, locked cell and above-0 call against its sources. It does not search for
  looks that the ledgers missed. r47 calls its count a floor, and so does this check. D57 is the one candidate found (notes).
- The count of 55 rests on F5's recount of 49, F7's of 52 and F8's of 54. F9 rechecked that the 55 each have a protocol and a
  printed name, and that r54's eight are still unprinted. It did not reread the earlier checks themselves.
- No UniAD file, nothing under `gaps/sealed/` and nothing under `docs/paper/` was opened.
- Review r64 and cite audit r49 edit main.tex in parallel. Whichever lands first moves the line numbers. Then `recount.py`'s `BASE`
  must move forward, and the coverage check will list any new sentence.

## Commands

```bash
git log --format='%h %ad %s' --date=format:'%m-%d %H:%M' 6bd5d045..origin/main -- docs/mock-paper/neurips/main.tex
git diff -U0 6bd5d045 origin/main -- docs/mock-paper/neurips/main.tex | grep -v '^[+-]%'
PYTHONPATH=src /opt/miniconda3/bin/python results/h21/factcheck-mock-20261226-f9/recount.py > results/h21/factcheck-mock-20261226-f9/recount.txt
cd docs/mock-paper/neurips && tectonic --keep-logs --outdir $TMPDIR/f9build main.tex
pdfinfo $TMPDIR/f9build/main.pdf; grep -c -i undefined $TMPDIR/f9build/main.log; grep -c Overfull $TMPDIR/f9build/main.log; grep -c Underfull $TMPDIR/f9build/main.log
for p in $(seq 1 30); do pdftotext -f $p -l $p $TMPDIR/f9build/main.pdf - | shasum; pdftotext -f $p -l $p mock-paper-neurips.pdf - | shasum; done
python scripts/check_sealed_imports.py
```

## Rows

`claims.tsv` holds every claim row with its method and note. `ledger.tsv` holds the 23 ledger rows. `recount.txt` is the run's
output.

### Sentences

| Id | Where (line at 9501cd68) | Sentence as printed |
|---|---|---|
| T01 | Section 4.2, main.tex:729 | So are Section 6's 55 dev-pool and fresh-seed checks, none corrected. |
| T02 | Section 6, main.tex:1160 | Post hoc checks add more, all descriptive: 55 reported here and at least nine not. |
| T03 | App. E, H28, main.tex:1777 | D46 to D55 name ten checks of this pool made after H28's result, each with a protocol committed before its code and a report under results/h21/. |
| T04 | App. E, H28, main.tex:1778 | Counting H28's own three looks and its recount (below) and nine code audits that computed a new reading, random stream or search as well, at least 23 analyses looked at this pool after the result, each with the locked read known. |
| T05 | App. E, H28, main.tex:1779 | The 14 that put an interval on the locked lead or on a direct variant of it all include 0, so H28 stays "not shown". |
| T06 | App. E, H28, main.tex:1780 | Sixteen put some other interval above 0 for captions: on another metric, a unit's term, one seed or run, one of the pool's two parts, an interval method that the plan rules out, or another rival. |
| T07 | App. E, H28, main.tex:1782 | The random-member nulls of D54 and D55 below, and their recounts, put no new interval on any contrast. |
| T08 | App. E, H28, main.tex:1783 | Some took their unit or question from earlier work: D47 its unit from D46, D49 the unit it leaves out from the one-unit-out check above, and D53 and D55 their questions from D52 and D54. |
| T09 | App. E, H28, main.tex:1815 | Post hoc (D54), random members in the caption row's own groups, with each group's place and size kept on every seed, score 0.073 over 10,000 draws (the middle 95% of draws lie between 0.068 and 0.077), just above the random floor of 0.069, and no draw reaches behaviour's 0.147 or the caption row's 0.167. |
| T10 | App. E, H28, main.tex:1816 | So the group sizes alone give neither the row's score nor any lead over behaviour ("the lead does not come from the sizes", in its plan's words), and a recount on another random stream agrees (code audit, post hoc). |
| T11 | App. E, H28, main.tex:1818 | The routes are held fixed, so this describes the pool and does not test the lead, whose interval still includes 0: H28 stays "not shown". |
| T12 | App. E, H28, main.tex:1823 | D55 was planned after D54 and asks D54's question of the two rivals. |
| T13 | App. E, H28, main.tex:1823 | Post hoc (D55), random members in behaviour's and the infraction log's own groups, with each group's place, size and overlaps with the others kept on every seed, score medians of 0.069 and 0.073 over 10,000 draws each, near the caption null's 0.073, and no draw reaches the real rows' 0.147 and 0.168. |
| T14 | App. E, H28, main.tex:1826 | Measured from each row's own null, the caption row's margin exceeds behaviour's by +0.017 of the +0.021 lead and differs from the infraction log's by less than 0.001. |
| T15 | App. E, H28, main.tex:1827 | A recount on another random stream agrees (code audit, post hoc). |
| T16 | App. E, H28, main.tex:1827 | These are points without an interval, with the routes held fixed. |
| T17 | App. G, main.tex:2368 | The 55 post hoc checks reported here, at least nine more of the dev pool and fresh seeds that are not, H27b's descriptive readings and its recount, and H28's secondary, order-free and group-order readings, its recount and audits' rereadings of D46 to D49 add more. |
| T18 | App. H (Timeline), main.tex:2636 | 2026-12-26 & 55 reported post hoc checks of the dev pool and fresh seeds since 2026-12-07, and H27b's recount |
| T19 | Checklist 7, main.tex:2776 | The 42 final intervals, those of the 55 reported post hoc checks and at least nine unreported ones, H27b's and H28's are not corrected for each other (Section 6). |

### Claims

| Id | Sentence | Claim | Printed | Source value | Source file:line | Verdict |
|---|---|---|---|---|---|---|
| C001 | T01 | 55 dev-pool and fresh-seed post hoc checks reported | 55 dev-pool and fresh-seed checks | 55 reported (41 listed + fixed-units + D44, D45, H28 round 2 + D46-D55; protocols present True; unnamed []) | main.tex:1139 (folder tag), main.tex:722 (r54's eight); protocol files; docs/research/experiments/d55-h28-rival-size-null/protocol.md:1 | S |
| C002 | T01 | none corrected: D55 is not a significance test and forms no interval | none corrected | D55's protocol says so; results.json holds no interval or bootstrap key | docs/research/experiments/d55-h28-rival-size-null/protocol.md:9 | S |
| C003 | T02 | 55 reported here | 55 reported here | 55 reported (41 listed + fixed-units + D44, D45, H28 round 2 + D46-D55; protocols present True; unnamed []) | main.tex:1139 (folder tag), main.tex:722 (r54's eight); protocol files; docs/research/experiments/d55-h28-rival-size-null/protocol.md:1 | S |
| C004 | T02 | at least nine not reported (r54's eight and D56; D57 also unprinted) | at least nine not | 8 of r54's 8 still unprinted with protocols; D56 unprinted True, D57 unprinted True; so 10 unreported; protocols added since 2026-12-24 18:00 PT: ['d49', 'd50', 'd51', 'd52', 'd53', 'd54', 'd55', 'd56', 'd57'] | main.tex:1139 (folder tag), main.tex:722 (r54's eight); protocol files; docs/research/experiments/d55-h28-rival-size-null/protocol.md:1; docs/research/experiments/d56-h21b-size-null/protocol.md:1; docs/research/experiments/d57-h27-size-null/protocol.md:1 | S |
| C005 | T02 | all descriptive: D55 says descriptive in its protocol header | descriptive: 55 reported here | D55 descriptive True | docs/research/experiments/d55-h28-rival-size-null/protocol.md:3 | S |
| C006 | T03 | ten checks, D46-D55: each protocol after H28's result, committed alone before run.py, report under results/h21/ | D46 to D55 name ten checks of this pool made after H28's result | H28 result 6bbb8252 2026-12-24 01:48:28; d46 protocol 5d733478 12-24 05:28 alone True, run.py 23845874 12-24 05:37, report True; d47 protocol 0e5bb005 12-24 10:07 alone True, run.py ded51e37 12-24 15:07, report True; d48 protocol ff9cc553 12-24 10:10 alone ... | git log of docs/research/experiments/d4{6..9},d5{0..5}-*/protocol.md and results/h21/<d>/run.py | S |
| C007 | T03 | of this pool: each of the ten run.py files names H28's files; D56 (dev pool) and D57 (H27) do not | ten checks of this pool | read results/h28: 10 of 10; D56, D57 name no results/h28: {'D56': True, 'D57': True} | results/h21/d4{6..9},d5{0..5}-*/run.py; results/h21/d56-h21b-size-null/run.py; results/h21/d57-h27-size-null/run.py; results/h21/review-20261226-r63.md:62 | S |
| C008 | T04 | H28's files: three looks and the recount (ledger rows 1 to 4) | Counting H28's own three looks and its recount (below) | 4 rows: second round, order-free, recount, order check | results/h28/report.md:26; results/h28/report.md:37; results/h28/report.md:79; results/h28/check.md:3 | S |
| C009 | T04 | nine code audits (r37, r38, r41, r40, r42, r43, r44, r48, r49) | nine code audits that computed a new reading, | 9 audit rows: ['r37', 'r38', 'r41', 'r40', 'r42', 'r43', 'r44', 'r48', 'r49'] | ledger.tsv here, rows 5, 7, 9, 11, 13, 15, 17, 21, 23 | S |
| C010 | T04 | the rule: a new reading, random stream or search (M1's words) | random stream or search as well | quotes '(another reading, another random stream or a new search)' | results/h21/m1-h28-posthoc-chain/ledger.md:14 | S |
| C011 | T04 | at least 23 looks after the result (19 in r47's ledger + r61's 20 + r62's 21, 22 + r63's 23), a floor | at least 23 analyses looked at this pool after the result | 23 looks: 4 in H28's files (3 + recount), 10 D-checks with a protocol, 9 code audits ['r37', 'r38', 'r41', 'r40', 'r42', 'r43', 'r44', 'r48', 'r49']; every first number after 6bbb8252 True; locked cell 14, all include 0 True; above 0 for captions 16 | results/h21/code-audit-20261226-r47/ledger.tsv:2-20; results/h21/review-20261226-r61.md:86-95; results/h21/review-20261226-r62.md:58-68; results/h21/review-20261226-r63.md:42-52; row sources in ledger.tsv here; results/h21/code-audit-20261226-r47.md:237 (a floor) | S |
| C012 | T04 | each with the locked read known: every row's first number is after H28's result 6bbb8252 | each with the locked read known | all 23 first-number commits after 2026-12-24 01:48:28: True | ledger.tsv here (column after) | S |
| C013 | T05 | 14 of 23 looks put an interval on the locked lead or a direct variant; all include 0 | The 14 that put | rows [1, 3, 4, 5, 6, 7, 8, 10, 11, 12, 13, 16, 18, 19]: 14, every one includes 0 | ledger.tsv here (columns locked, locked source) | S |
| C014 | T06 | 16 of 23 looks put some other interval above 0 for captions | Sixteen put some other | rows [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 16, 18, 19]: 16 | ledger.tsv here (columns above 0, above-0 source) | S |
| C015 | T06 | the six kinds cover every above-0 example | a unit's term, one seed or run | 1: one of the pool's two parts (P2, round 2); 2: another metric (top-10); 3: one of the pool's two parts (P2); 4: one of the pool's two parts (P2); 5: one of the pool's two parts (P2, reverse ties); 6: a unit's term (CustomObstacles share); 7: one seed (see... | ledger.tsv here (column kind) | S |
| C016 | T07 | D54 and r48 (its recount) form no new interval: D54's one interval is its gate copy of the locked cell | The random-member nulls of D54 and D55 below, and their recounts, put no new interval on any | D54: True; True; r48: only interval is the gate's copy of the stored locked cell (+0.0208 [-0.0270, 0.0618], equal True); r48: 'Neither adds an interval on the locked contrast' | results/h21/d54-h28-size-null/results.json:33; results/h21/d54-h28-size-null/results.json:54; results/h21/code-audit-20261226-r48.md:181; results/h21/code-audit-20261226-r48/recount-seed48.json:200 | S |
| C017 | T07 | D55 and r49 (its recount) form no interval | and their recounts, put no new interval on any | D55: no interval or bootstrap key in results.json or run.py; d is 'a ruler for a point, not a test'; r49: no interval key in either recount; r49: 'None of the three puts an interval on the locked cell or on any caption contrast'; its 'about [-0.030, 0.058]'... | docs/research/experiments/d55-h28-rival-size-null/protocol.md:129; results/h21/d55-h28-rival-size-null/results.json; results/h21/code-audit-20261226-r49.md:226; results/h21/code-audit-20261226-r49.md:186 | S |
| C018 | T08 | D47 took CustomObstacles from D46 | D47 its unit from D46 | quotes 'D46 (`results/h21/d46-h28-seeds-units/report.md`, protocol 5d733478) f' | docs/research/experiments/d47-customobstacles-share/protocol.md:11 | S |
| C019 | T08 | D49 left out PedestriansOnRoad because D45 found it carries m23 | D49 the unit it leaves out | quotes "and is PedestriansOnRoad, which carries m23's level on every fresh poo" | docs/research/experiments/d49-h28-other-rivals/protocol.md:16 | S |
| C020 | T08 | D53 asked of the runs what D52 asked of the seeds | and D53 and D55 | quotes 'D52 cut the same pool by seed. D53 cuts the same caption row by groupi' | results/h21/d53-h28-run-count/report.md:268 | S |
| C021 | T08 | D55 took its question from D54 (D54's limit: behaviour placed only in the caption row's null) | their questions from D52 and D54 | quotes "D54 placed B3-behaviour against the caption row's null, not against a " | docs/research/experiments/d55-h28-rival-size-null/protocol.md:20 | S |
| C022 | T09 | null median and its 2.5% and 97.5% quantiles (rank-averaged) | 0.073 0.068 0.077 | 0.0727 0.0684 0.0774 | results/h21/d54-h28-size-null/results.json:60 | S |
| C023 | T09 | just above the random floor: the null median sits 0.004 above B1 random, which is near the null's 4th percentile | just above | median 0.0727 - B1 0.0687 = +0.0040; 9632 of 10,000 draws at or above B1 | results/h21/d54-h28-size-null/results.json:91; results/h21/code-audit-20261226-r48.md:10 | S |
| C024 | T09 | the random floor (B1 random, H28's floor) | 0.069 | 0.0687 | results/h21/d54-h28-size-null/results.json:88 | S |
| C025 | T09 | behaviour's and the caption row's scores | 0.147 0.167 | 0.1467 0.1675 | results/h21/d54-h28-size-null/results.json:81 | S |
| C026 | T10 | neither the row's score nor any lead over behaviour: no draw reaches the caption row or behaviour | So the group sizes alone give neither | at or above: caption 0, behaviour 0; null max 0.0820 < behaviour 0.1467 | results/h21/d54-h28-size-null/results.json:84; results/h21/code-audit-20261226-r48.md:201 | S |
| C027 | T10 | answer in the plan's fixed words | the lead does not come from the sizes, in its plan's words | the lead does not come from the sizes | results/h21/d54-h28-size-null/results.json:163; docs/research/experiments/d54-h28-size-null/protocol.md:117 | S |
| C028 | T10 | r48's seed-48 stream gives the same answer and fixed words | and a recount on | seed 48: 114 fields; largest difference 100 (top10 B1_random at or above); answer 'the lead does not come from the sizes' equal | results/h21/code-audit-20261226-r48/compare.txt:2; results/h21/code-audit-20261226-r48.md:5 | S |
| C029 | T10 | r48's recount was made after the locked read (so post hoc) | (code audit, post hoc) | r48 a6be1299 2026-12-26 13:03:17 after 2026-12-24 01:48:28 | git log; ledger.tsv here row 21 | S |
| C030 | T11 | routes held fixed; a description of this pool, not a test of the lead | The routes are held fixed, so this describes the pool and does not test the | quotes '**It is not a significance test.**' | docs/research/experiments/d54-h28-size-null/protocol.md:9 | S |
| C031 | T11 | the lead's locked interval includes 0; H28 reads not_shown | lead, whose interval still includes 0: H28 stays | +0.0208 [-0.0270, 0.0618] includes 0; result not_shown | results/h28/read-s27-31.json:424; results/h28/read-s27-31.json:452 | S |
| C032 | T12 | planned after D54: D54's results committed before D55's protocol, which says so | D55 was planned after D54 | D54 results da0e3923 2026-12-26 08:01:21 < D55 protocol 83e6b9a6 2026-12-26 12:58:17 | docs/research/experiments/d55-h28-rival-size-null/protocol.md:3; git log | S |
| C033 | T12 | D54's question (how far a row sits above a null of its own group sizes) asked of B3-behaviour and B3-infraction | and asks D54's question of the two rivals | quotes 'D55 asks, for B3-behaviour and B3-infraction: how far does each real r' | docs/research/experiments/d55-h28-rival-size-null/protocol.md:23 | S |
| C034 | T13 | post hoc: D55's label | Post hoc (D55) | post hoc, descriptive; cannot change H28's locked not_shown; | results/h21/d55-h28-rival-size-null/results.json:5 | S |
| C035 | T13 | the null keeps each group's place, size and every overlap on every seed | with each group's place, size and overlaps with the others kept on every seed | quotes 'every group keeps its place and, on every seed, its number of routes, ' | docs/research/experiments/d55-h28-rival-size-null/protocol.md:67 | S |
| C036 | T13 | null medians of B3-behaviour and B3-infraction (rank-averaged) | 0.069 0.073 | 0.0693 0.0733 | results/h21/d55-h28-rival-size-null/results.json:263; results/h21/d55-h28-rival-size-null/results.json:337 | S |
| C037 | T13 | 10,000 draws for each rival | over 10,000 draws each | 10000 | results/h21/d55-h28-rival-size-null/results.json:6 | S |
| C038 | T13 | the caption null's median (D54's, as D55 stores it) | 0.073 | 0.0727 | results/h21/d55-h28-rival-size-null/results.json:408 | S |
| C039 | T13 | the real rows' scores | 0.147 0.168 | 0.1467 0.1677 | results/h21/d55-h28-rival-size-null/results.json:276; results/h21/d55-h28-rival-size-null/results.json:350 | S |
| C040 | T13 | no draw reaches either real row (0 of 10,000; null maximum below each) | no draw reaches the real rows' | B3_behaviour: at or above 0, max 0.0965 < 0.1467; B3_infraction: at or above 0, max 0.1010 < 0.1677 | results/h21/d55-h28-rival-size-null/results.json:279; results/h21/d55-h28-rival-size-null/results.json:353 | S |
| C041 | T14 | caption margin minus behaviour's margin, and the lead it is part of | +0.017 +0.021 | 0.0174 0.0208 | results/h21/d55-h28-rival-size-null/results.json:422; results/h21/d55-h28-rival-size-null/results.json:424 | S |
| C042 | T14 | caption margin minus the infraction log's margin is below 0.001 (on D55's stream and on r49's seed 49) | differs from the infraction | +0.000424 (seed 55), +0.000472 (seed 49) | results/h21/d55-h28-rival-size-null/results.json:444; results/h21/code-audit-20261226-r49/recount-seed49.json:368 | S |
| C043 | T15 | r49's seed-49 stream: every fixed word equal | A recount on another random stream agrees (code audit, post hoc) | 4 reading lines on seed 49, all 'words equal True': True | results/h21/code-audit-20261226-r49/compare.txt:15; results/h21/code-audit-20261226-r49.md:6 | S |
| C044 | T15 | r49's recount was made after the locked read (so post hoc) | (code audit, post hoc) | r49 98ec5bbd 2026-12-26 18:19:24 after 2026-12-24 01:48:28 | git log; ledger.tsv here row 23 | S |
| C045 | T16 | points without an interval: D55 forms no interval | These are points without an interval, | no interval or bootstrap key in results.json or run.py; d is 'a ruler for a point, not a test' | docs/research/experiments/d55-h28-rival-size-null/protocol.md:129; results/h21/d55-h28-rival-size-null/results.json | S |
| C046 | T16 | the routes are held fixed | with the routes held fixed. | quotes 'it holds the 963 routes fixed instead of resampling pairs' | docs/research/experiments/d55-h28-rival-size-null/protocol.md:10 | S |
| C047 | T17 | 55 reported | The 55 post hoc checks reported here | 55 reported (41 listed + fixed-units + D44, D45, H28 round 2 + D46-D55; protocols present True; unnamed []) | main.tex:1139 (folder tag), main.tex:722 (r54's eight); protocol files; docs/research/experiments/d55-h28-rival-size-null/protocol.md:1 | S |
| C048 | T17 | at least nine more not reported, of the dev pool (D56 and r54's) and fresh seeds | at least nine more of the dev pool and fresh seeds that are not | 8 of r54's 8 still unprinted with protocols; D56 unprinted True, D57 unprinted True; so 10 unreported; protocols added since 2026-12-24 18:00 PT: ['d49', 'd50', 'd51', 'd52', 'd53', 'd54', 'd55', 'd56', 'd57'] | main.tex:1139 (folder tag), main.tex:722 (r54's eight); protocol files; docs/research/experiments/d55-h28-rival-size-null/protocol.md:1; docs/research/experiments/d56-h21b-size-null/protocol.md:1; docs/research/experiments/d57-h27-size-null/protocol.md:1 | S |
| C049 | T17 | audits with intervals reread H28 (r37, the group-order reading) and D46 to D49 only; r43, r44, r48, r49 form none | audits' rereadings of D46 to D49 add more | with an interval: ['code audit r37 (reverse tie order)', 'code audit r38 of D46', 'code audit r41 of D47', 'code audit r40 of D48', 'code audit r42 of D49']; none: ['code audit r43 of D50', 'code audit r44 of D51', 'code audit r48 of D54 (seed-48 stream)', ... | ledger.tsv here | S |
| C050 | T18 | row dated 2026-12-26, when the count reached 55 (D55's results) | 2026-12-26 & 55 reported post hoc checks | 55 reported (41 listed + fixed-units + D44, D45, H28 round 2 + D46-D55; protocols present True; unnamed []); D55 results edca56ed 2026-12-26 13:04:43 | main.tex:1139 (folder tag), main.tex:722 (r54's eight); protocol files; docs/research/experiments/d55-h28-rival-size-null/protocol.md:1; git log results/h21/d55-h28-rival-size-null/results.json | S |
| C051 | T19 | 55 reported and at least nine unreported | those of the 55 reported post hoc checks and at least nine unreported ones | 55 reported (41 listed + fixed-units + D44, D45, H28 round 2 + D46-D55; protocols present True; unnamed []); 8 of r54's 8 still unprinted with protocols; D56 unprinted True, D57 unprinted True; so 10 unreported; protocols added since 2026-12-24 18:00 PT: ['... | main.tex:1139 (folder tag), main.tex:722 (r54's eight); protocol files; docs/research/experiments/d55-h28-rival-size-null/protocol.md:1; docs/research/experiments/d56-h21b-size-null/protocol.md:1; docs/research/experiments/d57-h27-size-null/protocol.md:1 | S |

### Look ledger

| Row | Look | Protocol | First number (PT) | Locked cell | Its source | Above 0 for captions | Its source | Kind | Against r47 / r61 / r62 / r63 |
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
