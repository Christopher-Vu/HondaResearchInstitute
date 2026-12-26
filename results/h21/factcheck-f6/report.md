# Fact check F6: the side documents changed since fact check F4

Post hoc, descriptive. Branch `lw/20261225-162857-12886`, HEAD 3de363be. F4 (`results/h21/factcheck-side-20261224/`) landed in
merge 03c395d9 (2026-12-24 10:04 PT), so this check reads `git diff 03c395d9 HEAD` and judges every claim on a changed line.

**Scope.** Four of the named documents did not change after F4:

- the side mock (`docs/mock-paper/` outside `neurips/`);
- the poster (`poster/`, and the dashboard's poster files);
- the research page (`dashboard/src/app/research/`, its components and data files).

So there is no new claim in them to check. The changed lines are in `research/findings.md` (46 lines, item 1 and the open
questions) and `docs/STATUS.md` (82 lines). The task's grep, `git ls-files | grep -iE 'poster|research'`, also matches two more
changed files, `docs/research/comparison-table.md` (12 lines) and `research/research-state.yaml` (2 lines), so they are checked too.

**Method.** The method is F4's. A claim is one printed statement and can hold several numbers. A number is **S** (supported)
when the source value rounds to it at the printed precision. **W** means wrong and **U** means unsupported or not checkable here.
`recount.py` reads the four documents at HEAD. Before it judges a claim, it asserts two things: the printed words are on the
named line or the two lines after it, and that span touches a changed line. Each number comes from the source file itself,
mostly the `results.json` of D46 to D50 and H28's `read-*.json`. Another report's prose is used only for claims about what that
report says. The last part of `recount.py` lists each changed line that has a digit, a backticked path or a locked word and that
no claim covers. That list is empty. Every row is in `claims.tsv`, and `recount.txt` is the run's output.

## Counts

| Document | Changed lines | Claims | S | W | U |
|---|---:|---:|---:|---:|---:|
| `research/findings.md` | 46 | 71 | 69 | 2 | 0 |
| `docs/STATUS.md` | 82 | 100 | 96 | 3 | 1 |
| `docs/research/comparison-table.md` | 12 | 10 | 10 | 0 | 0 |
| `research/research-state.yaml` | 2 | 3 | 2 | 0 | 1 |
| Side mock, poster, research page | 0 | 0 | 0 | 0 | 0 |
| **Total** | **142** | **184** | **177** | **5** | **2** |

**No number is wrong against its source.** All 38 rows that compare printed numbers with stored values are S. The other 146 rows
judge words, commits, times and what a report says. The numbers include D46's seed and unit splits, D47's Jaccard range, D48's
96-cell decision table (32 cells differ from the stored word, recounted), D49's shares, D50's pair removals and H28's tie-order
lead. The commit hashes, commit times and the H29 protocol figures (73 and 27 pairs, 324 routes, about 590 SU, three gates)
also check.

**All five W are one stale fact.** Review r56 landed in merge 6b944155 (2026-12-25 12:08 PT). It printed D50 in the NeurIPS
mock's Appendix E and raised the post hoc count from 49 to 50 (`docs/mock-paper/neurips/main.tex:1144`, "50 reported here and
at least eight not"; D50's paragraph at `:1776`). Consistency r15 had landed one merge earlier (3fa3ffc9, the same minute). It
wrote "not yet in the mock paper" and "now counts 49", which were true then and are wrong at HEAD. The rest of the record checks.

## W and U

Lines are at HEAD 3de363be. The proposed text is in `proposals.patch` (not applied).

| Claim | Where | Printed | Verdict | Source and right value | Proposal |
|---|---|---|---|---|---|
| C049 | `research/findings.md:47-48` | "review r54 put it in the NeurIPS mock paper, which now counts 49 reported post hoc checks" | W | 50 since review r56 (`docs/mock-paper/neurips/main.tex:1144`; `results/h21/review-20261225-r56.md:13-19`) | "which counted 49 reported post hoc checks then (50 since review r56)" |
| C061 | `research/findings.md:54-55` | D50 "not yet in the NeurIPS mock paper, where it would raise the post hoc count from 49 to 50" | W | D50 is printed (`neurips/main.tex:1776`), and the count is 50 (`:1144`) | "review r56 put it in the NeurIPS mock paper and raised the post hoc count from 49 to 50" |
| C089 | `docs/STATUS.md:51-52` | r54 landed, "so the mock paper now counts 49 reported post hoc checks" | W | As C049. This was true when r54 landed | "so the mock paper then counted 49" |
| C107 | `docs/STATUS.md:61-63` | D50 "has landed (below) and is not yet in the mock paper, where it would raise the post hoc count from 49 to 50" | W | As C061 | "has landed (below). Review r56 (`results/h21/review-20261225-r56.md`, 6b944155) printed it in Appendix E and raised the post hoc count from 49 to 50." |
| C166 | `docs/STATUS.md:120` | D50 block: "It is not yet in the mock paper, where it would raise the post hoc count from 49 to 50." | W | As C061 | "Review r56 printed it in the mock paper's Appendix E and raised the post hoc count from 49 to 50." |
| C079 | `docs/STATUS.md:37` | issue 9 comment 8044684355; "no answer yet" | U | The STATUS commit 1b5607cf (2026-12-24 11:56:18 PT) records the post at 11:56. I could not read the comment or any reply: the GitHub API fails TLS in this sandbox | None. Recheck with `gh` before relying on "no answer yet" |
| C184 | `research/research-state.yaml:17` | "issue 9 comment 8044684355, 2026-12-24" | U | As C079 | None |

If the owner applies the patch, the STATUS "Last updated" line should change with it. "Reviews r50 to r54 put this in the mock
paper (29 pages; the body ends on page 9)" (`STATUS.md:47`) is still true. The PDF has 29 pages (`pdfinfo`), and r56 says the
body still ends on page 9. So it is S. It could name r55 and r56 too, but that is a choice, not a fix.

## F4's open proposals

F4 made nine proposals for the public pages: P1 for the poster and R1 to R8 for the research page. Between 03c395d9 and HEAD,
none of `poster/`, `dashboard/src/` or `docs/mock-paper/main.tex` changed (`git diff --stat`), so **none was applied**. Each
was checked again at HEAD:

| F4 item | Target at HEAD | Status | Why |
|---|---|---|---|
| P1 | `poster/poster-v3.html:73`, "**UniAD** blind until a pre-registered read" | **Still needed**; in `proposals.patch` | Only UniAD's test pool was blind (`docs/prereg-views.md:74-76`) |
| R1 | `dashboard/src/app/research/page.tsx:23`, "before any UniAD outcome was read" | **Still needed**; in `proposals.patch` | As P1 |
| R2 | `page.tsx:31`, "targeted retraining did not help" | **Still needed**; in `proposals.patch` | H1 is a tie, +1.0 [-4.1, 8.0]. The page's own intro says "measurably" |
| R3 | `dashboard/src/components/research/BlindModelClip.tsx:16`, "Activation methods tie behaviour monitoring" | **Still needed**; in `proposals.patch` | m23 is below behaviour on UniAD, -0.009 [-0.025, -0.002] (`docs/research/comparison-table.md:15`, unchanged) |
| R4 | `ThreeModelsClip.tsx:133` title and the caption at :143-144 | **Still needed; carried by consistency r15** | r15's P1 (`results/h21/consistency-20261225-r15/proposals.patch`) has the same text. It is left out of this patch so that the two patches do not both make the change |
| R5 | `MethodSearch.tsx:72`, "A better clustering recipe is not what the activation methods were missing on the blind model." | **Still needed**; in `proposals.patch` | None of the ten was scored on UniAD, and the scores are top-10 scores |
| R6 | `MethodSearch.tsx:84`, "... and none exist yet." | **Still needed**; in `proposals.patch` | Frozen m23 has been scored on fresh seeds (H27, H27b), and captions on H28 |
| R7 (optional) | `page.tsx` timeline, no row for 2026-12-24 | **Still needed; carried by consistency r15** | r15's P2 has the same row, so it is left out here |
| R8 (optional) | `page.tsx:39-44` `OPEN`, no fresh-drive caption test listed | **Still needed, text updated**; in `proposals.patch` | F4's text said "none exists yet". H29 is now locked but not started, so the item reads "...; the TransFuser++ one (H29) is planned but not started." |

F4's 13 fixes in the side mock are all still in place, because `docs/mock-paper/main.tex` has not changed since d382fb52.
No proposal is moot.

`proposals.patch` applies with `git apply --check` at HEAD. On a copy of HEAD, consistency r15's patch still applies after it,
so the owner can apply both.

## Side mock build (tectonic, measured)

| Check | F4's build | This build |
|---|---|---|
| Pages | 9 | 9 |
| "undefined" in `main.log` | 0 | 0 |
| Overfull boxes | 0 | 0 |
| Underfull boxes | 2 | 2 |

The side mock reads `docs/mock-paper/neurips/refs.bib`, which gained 55 lines after F4. The new build has the same size as the
committed `docs/mock-paper/mock-paper.pdf` (100,210 bytes), and its `pdftotext` output is identical. So the committed PDF was
not replaced. No side-mock sentence changed, so nothing in it was fixed.

## Not done, and unverified

- **Consistency r15's P7** proposes to drop "strong" from "a strong baseline" in the side mock (`main.tex:277`). That sentence
  has not changed since F4, so it is outside this check, and r15 owns the proposal. It is not applied here.
- **The GitHub comment** (C079, C184): its id, and whether Chris has answered, were not read.
- **"Landed" times** in STATUS are judged against commit times. Where STATUS writes "~", the merge time is used. Consistency
  r12 merged at 15:23 (0584d7f5) and r13 at 20:25 (2309d46c). "Landed 05:37 to 05:47" for D46 and r37 is their commit times; both merged at 05:52.
- **H29**: only its protocol text was read, to check the STATUS and state lines. No H29 or TF++ seed 107-112 file was opened.
  "Not started" rests on there being no `results/h29/` folder.
- Nothing under `gaps/sealed/`, no UniAD data file and not `VARIANTS.md` was read. Nothing under `docs/paper/` or
  `docs/mock-paper/neurips/` was edited; `neurips/main.tex` and its PDF were only read.

## Commands

```bash
cd ~/autoresearch-local/wt/20261225-162857-12886
git log --format='%h %P %s' --ancestry-path d46d04fc..HEAD --merges | tail -1      # F4's merge: 03c395d9
git diff --stat 03c395d9 HEAD -- docs/mock-paper ':!docs/mock-paper/neurips' poster dashboard research/findings.md docs/STATUS.md
PYTHONPATH=src /opt/miniconda3/bin/python results/h21/factcheck-f6/recount.py > results/h21/factcheck-f6/recount.txt
pdfinfo docs/mock-paper/neurips/mock-paper-neurips.pdf | grep Pages
(cd docs/mock-paper && tectonic -X compile main.tex --keep-logs --outdir "$TMPDIR/f6build")
grep -c -i undefined "$TMPDIR/f6build/main.log"; grep -c Overfull "$TMPDIR/f6build/main.log"
git apply --check results/h21/factcheck-f6/proposals.patch
PYTHONPATH=src /opt/miniconda3/bin/python scripts/check_sealed_imports.py
PYTHONPATH=src /opt/miniconda3/bin/python -m pytest -q
```
