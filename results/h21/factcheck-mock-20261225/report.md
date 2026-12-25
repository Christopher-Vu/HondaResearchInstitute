Supported 423 / wrong 4 / unsupported 0 (recount.py: 427 claims in the text of the NeurIPS mock added or changed since 2026-12-20).
# Fact check F5: the NeurIPS mock paper, text added or changed since 2026-12-20

Post hoc, descriptive. Branch lw/20261225-113539-25910. The last full checks of `docs/mock-paper/neurips/main.tex` are
`results/h21/factcheck-mock-body-20261220/` (body, read at 012d44bc) and `results/h21/factcheck-mock-appendices-20261220/`
(appendices and checklist, read at 1a0898c0). This check covers every sentence that is not word for word in those versions.

Four sessions did the work. The first (01:14 PT) checked lines 1-1481 and fixed one claim (5a5106d9). The second (06:25 PT)
moved its parts to review r54's text (7f65f8a6), finished Appendix E onward and the r54 and cite audit r40 changes, and left
two fixes uncommitted. The third (06:42 PT) added one more fix and left it uncommitted. This session applied both saved patches,
reran every part from scratch, re-verified each fix against its source, judged what review r55 (34c4b2cc) changed after the
parts were written, and built the paper. The three text files the first brief named (review6-8.txt, robust.txt, twoseed.txt)
were never saved, and no script reads them.

## Method

The format follows the 2026-12-20 checks and F4 (`results/h21/factcheck-side-20261224/`):

- A claim is one printed statement, and it can hold several numbers. **S** means supported, **W** wrong, **U** unsupported.
- A number is S when the source value rounds to it at the printed precision. An inequality is judged on the unrounded value.
- Each part reads main.tex with `git show` at a fixed commit and asserts that the printed words are on the named line before it
  judges the claim. Parts M, A, B and R read r54's text (7f65f8a6). Part N reads main as it is now (dacf1307, r54 plus r55).
- `recount.py` runs the five parts, maps every row to its line at dacf1307 and writes `claims.tsv` (with the commit and line each
  row was judged at). It then runs three checks and stops if one fails:
  1. **Coverage.** Every changed sentence at dacf1307 must hold a row, be layout, or be named with the reason it needs none.
     Result: 346 changed sentences. 305 hold a row, 37 are layout, 4 are headings or lead-ins whose claims are judged in the
     next row, and 0 have no row.
  2. **r55.** Any older row on a line that r55 replaced must have a part N row in the replacing lines. Result: 4 such rows, all
     backed. Two more rows read a window that reaches a replaced line; their printed words are on unchanged lines.
  3. **Fixes.** Each wrong phrase must be in main.tex at 7f65f8a6 and at dacf1307, and must be gone from the working tree. Each
     fix must be in the working tree with its source comment. Result: all four pass.
- Method of the 427 rows: 227 recomputed from committed files, 166 quoted from the file that holds the words, 34 carried (a value
  an earlier check verified, rechecked against the line of its source).

## Counts

| Part | Text (lines at dacf1307) | Claims | S | W | U |
|---|---|---:|---:|---:|---:|
| M | Title to the end of Appendix D (96-1486) | 158 | 157 | 1 | 0 |
| A | Appendix E to the end of H28 (1490-1804) | 151 | 150 | 1 | 0 |
| B | The rest of Appendix E to the checklist's end (1808-2730) | 79 | 77 | 2 | 0 |
| R | r54's post hoc count and D46-D49, r40's REFLECT pages, sentences the others left without a row (614-2647, refs.bib) | 31 | 31 | 0 | 0 |
| N | What r55 changed (1798-2257) | 8 | 8 | 0 | 0 |
| **Total** | | **427** | **423** | **4** | **0** |

No printed number is off by more than its rounding. The four W are one inequality that rounding hid and three worded claims
that said more than their sources.

## W, with the fix

Lines are at dacf1307. Each fix carries a `% fact check 2026-12-25 (F5)` comment that names its source.

| Where | Printed | Source and value | Fix |
|---|---|---|---|
| main.tex:871 (Section 4.2) | "The infraction log loses at most 0.27 on the pools we could check" | The largest fall is 0.2711, on seeds 27 + 29 (2.0764 to 1.8054; `results/h21/unit-reliance/results.json`, `pools.27+29.rows.B3_infraction`) | "at most about 0.27" (5a5106d9) |
| main.tex:1659 (Table 6 caption, H27b) | "the protocol named every other reading before the routes ran" | The protocol's readings 1-6 name all eight pools but only one of the table's intervals, R's (reading 6). Reading 1's intervals are row minus B3-behaviour, not these ratios. Reading 4 fixes m23's groups only. The other 21 intervals and the logs' fixed-groups cells came with 3f7d9596 (2026-12-24 00:22 PT), after the result bbda6206 (2026-12-23 23:00 PT) (`docs/research/experiments/h27b-seeds-30-31/protocol.md`; `results/h21/h27b-check-20261224/report.md`, section 2) | "The protocol named every pool before the routes ran, but of the intervals only the first row's m23." |
| main.tex:2554 (checklist item 2) | "the post hoc checks and audits come from their own reports under results/h21/ (one, fixed-units, under results/h27/)" | Two H28 looks are under `results/h28/`: the second round (one of the 49; plan `second-round.md`, numbers in `round2/read-*.json` and `results/h28/report.md`, no report of its own) and the order-free check, post hoc with no plan (`results/h28/check.md`: "Every new number here is post hoc") | "come from files under results/h21, results/h27/fixed-units and results/h28" |
| main.tex:2721 (checklist item 12) | "the paper states no licence outside this item" | Item 5 states the study repository's own MIT licence (main.tex:2598). No existing asset's licence is stated elsewhere (grep of every non-comment line). Item 13 says the repository is not offered as an asset | "the paper states no asset's licence outside this item" |

Two of the saved fixes were changed before they were kept:

- **Item 2.** The saved patch named `results/h28/round2/`, which misses the order-free check in `results/h28/` itself. The fix now
  names `results/h28`. The folder names lost their trailing slash, because the PDF broke the line after `results/h21/` and
  started the next line with a comma.
- **Item 12.** "no existing asset's licence" matches item 12's title more closely, but it adds a line and puts the checklist's
  last item on a 30th page (measured in a scratch build). "no asset's licence" is also true, because item 13 says the repository
  is not an asset, so the saved wording stays.

## What r54 and cite audit r40 changed in lines 1-1481

Review r54 changed three printed lines there (7f65f8a6:718, 1139, 1140, found by comparing the text with 19351e90). All three
carry the post hoc count: "49 dev-pool and fresh-seed checks" and "49 reported here and at least eight not". Part R recounts
the count from the repository: the folder list in Section 6's tag, each check's protocol file, and the lines of main.tex that
name it. 49 checks are reported, and eight more checks of the dev pool and fresh seeds have protocols but are printed nowhere. Both
claims are S. Cite audit r40 added REFLECT's PMLR fields to refs.bib (volume 229, pages 3468-3484; S, quoted from the
proceedings record the audit names) and changed only comments in main.tex.

## What review r55 changed while this ran

Review r55 landed on main (34c4b2cc) after the parts were written. It changed two sentences of Appendix E's H28 paragraph and one
in Appendix G. Part N judges them at dacf1307. All 8 rows are S:

- "on the locked score with reversed ties it includes 0 under BCa and the two-stage bootstrap" (1798). On seeds 30 and 31 the
  rank-averaged lead, which D48's protocol calls the locked score, includes 0 under BCa and the two-stage bootstrap. It is above 0
  under the percentile and copy-as-cluster intervals (`results/h21/d48-h28-metric-interval/results.json`, `decision_table`).
- "on seeds 27 to 29 only the copy-as-cluster interval puts it above 0" (1798). Every P3 cell above 0 uses `pair_and_seed`,
  D48's method 3a, which takes each copy as its own cluster.
- "with reversed ties it does so on three of six bootstrap seeds (code audit, post hoc)" (1799). Measured: code audit r40's
  lower ends by seed are +0.00120, -0.00013, -0.00089, +0.00008, +0.00010 and -0.00063, so 3 of 6 are above 0. Seed 0 equals
  D48's own value. I reran the audit's scorer (`score_r40.py`) to a temporary file, and its output equals the committed
  `score.json` except for the run time. With locked ties the same interval is above 0 on all six seeds.
- "None of these 648 intervals" (1800). 648 = 288 method intervals + 360 percentile intervals at bootstrap seeds 1-5, counted
  from D48's `results.json`. The audit's reruns at seeds 1-5, now printed just before this sentence, are not among the 648.
  They are not readings and are not corrected either, so the sentence stays true.
- "audits' rereadings of D46 to D48" (2257). Code audits r38, r41 and r40 reread D46, D47 and D48. Each rereading is printed with
  "(code audit, post hoc)" (lines 1752, 1760, 1799), and no audit folder has a protocol, so none is counted among the 49.

## Build

Built with `tectonic` from the working tree. 29 pages, 0 undefined references, 0 overfull boxes. The body ends on page 9 at the
same line as main's PDF, and the references start on page 10. Four pages changed (pdftotext against main's PDF): page 7 gains one
line from "about", page 17 rewraps the Table 6 caption, and pages 27 and 29 rewrap the two checklist items. The working tree
has 8 underfull boxes, and main has 9. The committed PDF is this build.

## Not verified, and limits

- The check covers text added or changed since 2026-12-20. Sentences that are word for word in the 2026-12-20 versions keep
  those checks' verdicts and were not judged again.
- Quoted claims show that the source holds the words. They do not re-derive what the source itself measured.
- Part M reads `results/h21/chance-floor/chance.json`, which holds UniAD's chance floor next to the other models'. The
  2026-12-20 body check and F4 read the same file. No UniAD route, axis or sealed file was opened, and nothing under
  `gaps/sealed/` or `docs/paper/` was read.
- If main moves past dacf1307 before this lands, any new sentence has no row until `recount.py` is rerun with `NEW` moved
  forward. The coverage check will list such sentences.

## Commands

```bash
git fetch /Users/yanzihao/autoresearch-local/land lw/20261225-062531-3382 && git merge FETCH_HEAD
git apply ~/autoresearch-local/wip/20261225-064240-15089/uncommitted.patch   # its main.tex hunks equal the 062531 patch's
cp ~/autoresearch-local/wip/20261225-062531-3382/factcheck-mock-20261225/recount.py results/h21/factcheck-mock-20261225/
for p in M A B R N; do PYTHONPATH=src /opt/miniconda3/bin/python results/h21/factcheck-mock-20261225/parts/recount-$p.py; done
PYTHONPATH=src /opt/miniconda3/bin/python results/h21/factcheck-mock-20261225/recount.py > results/h21/factcheck-mock-20261225/recount.txt
# score_r40.py rerun with its output redirected to $TMPDIR (exec of the file with the write path replaced), then compared with score.json
cd docs/mock-paper/neurips && tectonic --keep-logs --outdir $TMPDIR/build main.tex   # then grep Overfull/undefined main.log, pdfinfo, pdftotext
python scripts/check_sealed_imports.py
```
