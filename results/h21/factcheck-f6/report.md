# Fact check F6: the side documents changed since fact check F4

Post hoc, descriptive. Branch `lw/20261225-213058-2755`, HEAD 7daa19a7 (main when this round started). F4
(`results/h21/factcheck-side-20261224/`) landed in merge 03c395d9 (2026-12-24 10:04 PT), so this check reads
`git diff 03c395d9 7daa19a7` and judges every claim on a changed line.

**Resume.** A first attempt (branch `lw/20261225-162857-12886`) checked HEAD 3de363be and was stopped by the usage limit. Its two
commits and its uncommitted critic pass were carried over. Main then moved by 14 commits (D52, review r57, cite audit r42, code
audit r44, the H29 amendment). So every saved row was rerun against its source at 7daa19a7, the rows on lines that changed again
were rewritten, and the count of the NeurIPS mock's post hoc checks, which the five W rows rest on, was read again (now 51).
The saved report's ids C166 and C184 did not match `claims.tsv` (C167 and C185). The ids below are the ones `recount.py` writes
at this HEAD.

**Scope.** Three of the named documents did not change after F4 (`git diff --stat 03c395d9 7daa19a7` is empty for each):

- the side mock (`docs/mock-paper/` outside `neurips/`);
- the poster (`poster/`, and the dashboard's poster files);
- the research page (`dashboard/src/app/research/`, its components and data files).

So there is no new claim in them to check. The changed lines are in `research/findings.md` (46 lines, item 1 and the open
questions) and `docs/STATUS.md` (83 lines). The task's grep, `git ls-files | grep -iE 'poster|research'`, also matches two more
changed files, `docs/research/comparison-table.md` (12 lines) and `research/research-state.yaml` (2 lines), so they are checked
too. It also matches the protocols under `docs/research/experiments/`. They are sources that the claims rest on, not side
documents, so they are read but not checked.

**Method.** The method is F4's. A claim is one printed statement and can hold several numbers. A number is **S** (supported)
when the source value rounds to it at the printed precision. **W** means wrong and **U** means unsupported or not checkable here.
`recount.py` reads the four documents at 7daa19a7. Before it judges a claim, it asserts two things: the printed words are on the
named line or the two lines after it, and that span touches a changed line. Each number comes from the source file itself,
mostly the `results.json` of D46 to D50, H28's `read-*.json` and, for H29, the route file and seed configs. Another report's prose
is used only for claims about what that report says. The last part of `recount.py` lists each changed line that has a digit, a
backticked path or a locked word and that no claim covers. That list is empty. Every row is in `claims.tsv`, and `recount.txt` is
the run's output.

## Counts

| Document | Changed lines | Claims | S | W | U |
|---|---:|---:|---:|---:|---:|
| `research/findings.md` | 46 | 71 | 69 | 2 | 0 |
| `docs/STATUS.md` | 83 | 106 | 102 | 3 | 1 |
| `docs/research/comparison-table.md` | 12 | 10 | 10 | 0 | 0 |
| `research/research-state.yaml` | 2 | 6 | 5 | 0 | 1 |
| Side mock, poster, research page | 0 | 0 | 0 | 0 | 0 |
| **Total** | **143** | **193** | **186** | **5** | **2** |

**No number is wrong against its source.** All 39 rows that compare printed numbers with stored values (the `num` rows) are S.
The other 154 rows judge words, commits, times and what a report or protocol says. The numbers include D46's seed and unit
splits, D47's Jaccard range, D48's 96-cell decision table (32 cells differ from the stored word, recounted), D49's shares, D50's
pair removals, H28's tie-order lead and H29's pool (100 pairs, seeds 113 to 118, 1,200 routes, counted from
`configs/rollout/f2d-h29.xml`, its manifest and the six seed configs).

**Independent spot check.** Outside `recount.py`, 19 printed numbers were read straight from the JSON files (D46 lead, share,
lead without CustomObstacles and the two caption ratios; D48's top-1, top-5, top-10 and reversed-tie cells and the 32 of 96;
D49's 0.346, 0.352 and catch-up; D50's +0.013, +0.031, the 0.74 share and -0.034; H28's 0.149455 and its lead without
CustomObstacles). All agree with the printed values.

**All five W are one stale fact.** Review r56 landed in merge 6b944155 (2026-12-25 12:08 PT). It printed D50 in the NeurIPS
mock's Appendix E and raised the post hoc count from 49 to 50. Review r57 landed in merge c5d5116c (16:46 PT). It printed D51
and raised the count to 51 (`docs/mock-paper/neurips/main.tex:1146`, "51 reported here and at least eight not"; D50 at `:1780`,
D51 at `:1785`; `results/h21/review-20261225-r57.md:18-22`). Consistency r15 landed in 3fa3ffc9, the same second as r56 but
first: 3fa3ffc9 is 6b944155's first parent. It wrote "not yet in the mock paper" and "now counts 49", which were true then and
are wrong at HEAD. The rest of the record checks.

## W and U

Lines are at HEAD 7daa19a7. The proposed text is in `proposals.patch` (not applied).

| Claim | Where | Printed | Verdict | Source and right value | Proposal |
|---|---|---|---|---|---|
| C049 | `research/findings.md:47-48` | "review r54 put it in the NeurIPS mock paper, which now counts 49 reported post hoc checks" | W | 51 at HEAD: 50 since review r56, 51 since review r57 (`docs/mock-paper/neurips/main.tex:1146`; `results/h21/review-20261225-r57.md:18-22`) | "which counted 49 reported post hoc checks then (51 since reviews r56 and r57)" |
| C061 | `research/findings.md:54-55` | D50 "not yet in the NeurIPS mock paper, where it would raise the post hoc count from 49 to 50" | W | D50 is printed (`neurips/main.tex:1780`), and the count is 51 (`:1146`) | "review r56 put it in the NeurIPS mock paper and raised the post hoc count from 49 to 50, and review r57 to 51 with D51" |
| C094 | `docs/STATUS.md:52-53` | r54 landed, "so the mock paper now counts 49 reported post hoc checks" | W | As C049. This was true when r54 landed | "so the mock paper then counted 49" |
| C112 | `docs/STATUS.md:62-64` | D50 "has landed (below) and is not yet in the mock paper, where it would raise the post hoc count from 49 to 50" | W | As C061 | "has landed (below). Review r56 (`results/h21/review-20261225-r56.md`, 6b944155) printed it in Appendix E and raised the post hoc count from 49 to 50; review r57 (`results/h21/review-20261225-r57.md`, c5d5116c) printed the post hoc D51 and raised it to 51." |
| C172 | `docs/STATUS.md:121` | D50 block: "It is not yet in the mock paper, where it would raise the post hoc count from 49 to 50." | W | As C061 | "Review r56 printed it in the mock paper's Appendix E and raised the post hoc count from 49 to 50 (51 since review r57)." |
| C083 | `docs/STATUS.md:37-38` | the notice to Chris is "(drafted, not posted)" | U | "Not posted" agrees with the H29 journal entry ("Left open: ... the notice to Chris"). No draft is committed, and issue 9 cannot be read here: the GitHub API fails TLS in this sandbox | None. Name where the draft is, or check it with `gh` |
| C193 | `research/research-state.yaml:17` | "issue 9 comment 8044684355, item 2" | U | Commit 1b5607cf's state line listed the asks in this order: round 2 drives, private read by type, whose account drives. So "item 2" fits, but the comment itself was not read (as C083) | None |

If the owner applies the patch, the STATUS "Last updated" line should change with it.

Two S rows carry a note:

- "Reviews r50 to r54 put this in the mock paper (29 pages; the body ends on page 9)" (`STATUS.md:48`) is still true: the PDF has 29
  pages (`pdfinfo`), and r57 says the main text still ends on page 9. It could name r55 to r57 too, but that is a choice, not a fix.
- `research-state.yaml:15` says H29 "waits for Jerry's yes to the cost and a Savio login". That is true but shorter than
  `STATUS.md:37-38`, which also lists the TF++ install and the notice to Chris (gate 1, protocol `:192`).

The old STATUS line with "no answer yet" for the request of 2026-12-24 (a U in the first attempt) was replaced by the H29
amendment, so it is no longer a claim at HEAD.

## F4's open proposals

F4 made nine proposals for the public pages: P1 for the poster and R1 to R8 for the research page. Between 03c395d9 and
7daa19a7, none of `poster/`, `dashboard/src/` or `docs/mock-paper/main.tex` changed (`git diff --stat`), so **none was
applied**. Each was checked again at HEAD:

| F4 item | Target at HEAD | Status | Why |
|---|---|---|---|
| P1 | `poster/poster-v3.html:73`, "**UniAD** blind until a pre-registered read" | **Still needed**; in `proposals.patch` | Only UniAD's test pool was blind (`docs/prereg-views.md:74-76`) |
| R1 | `dashboard/src/app/research/page.tsx:23`, "before any UniAD outcome was read" | **Still needed**; in `proposals.patch` | As P1 |
| R2 | `page.tsx:31`, "targeted retraining did not help" | **Still needed**; in `proposals.patch` | H1 is a tie, +1.0 [-4.1, 8.0]. The page's own intro says "measurably" |
| R3 | `dashboard/src/components/research/BlindModelClip.tsx:16`, "Activation methods tie behaviour monitoring" | **Still needed**; in `proposals.patch` | m23 is below behaviour on UniAD, -0.009 [-0.025, -0.002] (`docs/research/comparison-table.md:15`, unchanged). The new title is true because the caption row (+0.048 [0.010, 0.114]) is not an activation method; the clip's caption already says "the activation views tie" |
| R4 | `ThreeModelsClip.tsx:133` title and the caption at :143-144 | **Still needed; carried by consistency r15** | r15's P1 (`results/h21/consistency-20261225-r15/proposals.patch`) has the same text. It is left out of this patch so that the two patches do not both make the change |
| R5 | `MethodSearch.tsx:72`, "A better clustering recipe is not what the activation methods were missing on the blind model." | **Still needed**; in `proposals.patch` | None of the ten was scored on UniAD. m23's 0.395 is its top-10 score (`research/findings.md:342-343`). That the ten rows' 0.149 to 0.327 are top-10 scores rests on F4's reading of `VARIANTS.md:1534`, which this check does not read |
| R6 | `MethodSearch.tsx:84`, "... and none exist yet." | **Still needed**; in `proposals.patch` | Frozen m23 has been scored on fresh seeds (H27, H27b), and captions on H28 |
| R7 (optional) | `page.tsx` timeline, no row for 2026-12-24 | **Still needed; carried by consistency r15** | r15's P2 has the same row, so it is left out here |
| R8 (optional) | `page.tsx:39-44` `OPEN`, no fresh-drive caption test listed | **Still needed, text updated**; in `proposals.patch` | F4's text said "none exists yet". H29 is now locked (amended 2026-12-25, and the amendment is the lock) but not started, so the item reads "...; the TransFuser++ one (H29) is locked but not started." |

F4's 13 fixes in the side mock are all still in place, because `docs/mock-paper/main.tex` has not changed since d382fb52.
No proposal is moot.

`proposals.patch` applies with `git apply --check` at 7daa19a7. After it is applied, consistency r15's patch still applies to
every file it touches except `research/research-state.yaml`. That hunk fails at HEAD with or without this patch, because the H29
amendment (7daa19a7) changed its context. So r15's patch needs a rebase before the owner applies it.

## Side mock build (tectonic, measured)

| Check | F4's build | This build |
|---|---|---|
| Pages | 9 | 9 |
| "undefined" in `main.log` | 0 | 0 |
| Overfull boxes | 0 | 0 |
| Underfull boxes | 2 | 2 |

The side mock reads `docs/mock-paper/neurips/refs.bib`, which gained 55 lines after F4 and did not change after 3de363be. The new
build has the same size as the committed `docs/mock-paper/mock-paper.pdf` (100,210 bytes), and its `pdftotext` output is
identical. So the committed PDF was not replaced. No side-mock sentence changed, so nothing in it was fixed.

## Not done, and unverified

- **Consistency r15's P7** proposes to drop "strong" from "a strong baseline" in the side mock (`main.tex:277`). That sentence
  has not changed since F4, so it is outside this check, and r15 owns the proposal. It is not applied here.
- **D51, D52, code audit r44 and cite audit r42** landed after the first attempt. None of the four checked documents names them
  yet, and they add no line to the changed set. Carrying them, and the count of 51, is a consistency job. Review r57 says the
  same (`results/h21/review-20261225-r57.md`).
- **The GitHub facts** (C083, C193): the draft of the notice to Chris, the comment's item numbers and any reply were not read.
- **"Landed" times** in STATUS are judged against commit times. Where STATUS writes "~", the merge time is used. Consistency
  r12 merged at 15:23 (0584d7f5) and r13 at 20:25 (2309d46c). "Landed 05:37 to 05:47" for D46 and r37 is their commit times;
  both merged at 05:52. The H29 amendment's "18:30" is a hand-written time for commits made at 18:31:19.
- **H29**: only its protocol, route file, manifest and seed configs were read, to check the STATUS and state lines. No H29
  output or TF++ seed 107-118 file was opened. "Not started" rests on there being no `results/h29/` folder.
- **Tests** (measured, at b545d1ad): `scripts/check_sealed_imports.py` passes (45 files clean). `pytest -q` gives 1482 passed,
  3 failed, 51 skipped, 1 xfailed. The 3 failures are the `tests/test_savio_runtime.py` cases that health check T2 lists as
  sandbox-only (no port binding, no `/tmp` writes; `results/h21/test-health-20261224-t2/report.md:30-32`). This round changed no
  code or test.
- Nothing under `gaps/sealed/`, no UniAD data file and not `VARIANTS.md` was read. Nothing under `docs/paper/` or
  `docs/mock-paper/neurips/` was edited; `neurips/main.tex` and its PDF were only read.

## Commands

```bash
cd ~/autoresearch-local/wt/20261225-213058-2755
git log --format='%h %P %s' --ancestry-path d46d04fc..HEAD --merges | tail -1      # F4's merge: 03c395d9
git diff --stat 03c395d9 7daa19a7 -- docs/mock-paper ':!docs/mock-paper/neurips' poster dashboard research/findings.md docs/STATUS.md
PYTHONPATH=src /opt/miniconda3/bin/python results/h21/factcheck-f6/recount.py > results/h21/factcheck-f6/recount.txt
pdfinfo docs/mock-paper/neurips/mock-paper-neurips.pdf | grep Pages
(cd docs/mock-paper && tectonic -X compile main.tex --keep-logs --outdir "$TMPDIR/f6build")
grep -c -i undefined "$TMPDIR/f6build/main.log"; grep -c Overfull "$TMPDIR/f6build/main.log"
git apply --check results/h21/factcheck-f6/proposals.patch
git apply --check --exclude=research/research-state.yaml results/h21/consistency-20261225-r15/proposals.patch   # after applying ours
PYTHONPATH=src /opt/miniconda3/bin/python scripts/check_sealed_imports.py
PYTHONPATH=src /opt/miniconda3/bin/python -m pytest -q
```
