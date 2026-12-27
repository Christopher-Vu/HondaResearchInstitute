# Fact check F10: the side documents changed since fact check F6

Post hoc, descriptive. Branch `lw/20261227-094146-22002`, HEAD 865373a2 (main when this round started). F6
(`results/h21/factcheck-f6/`) landed in 4e66aa20 (2026-12-25 21:57 PT), the first commit on main's first-parent line that
holds it; c758ef60 came 12 minutes later. So this check reads `git diff 4e66aa20 865373a2` and judges every claim on a
changed line.

**Scope.** Of the named side documents, only three files changed after F6:

| Document | Changed lines since F6 |
|---|---:|
| `research/findings.md` | 58 |
| `docs/STATUS.md` | 181 |
| `research/research-state.yaml` (matched by the task's grep) | 1 |
| side mock (`docs/mock-paper/` outside `neurips/`), poster, research page, `docs/research/comparison-table.md` | 0 |

The four named merges 3d46d007 (D58), 5753d727 (D59), 367bbc91 (code audit r52) and 865373a2 (D58 report wording) change
no side document. They add only protocols, results, a test and journal entries. `recount.py` prints this check. So there is
no line from them to check. The D58 and D59 protocols that the grep also matches are sources, not side documents (as in F6).
No D57, D58 or D59 line is in any side document yet. The changed lines that print looks and counts are the D50 to D56 and
review r56 to r62 lines that consistency r16 and r17 added.

**Method.** The method is F6's. A claim is one printed statement and can hold several numbers. A number is **S** (supported)
when the source value rounds to it at the printed precision. **W** means wrong. **U** means unsupported or not checkable
here. `recount.py` reads the three documents at HEAD. Before it judges a claim, it asserts two things: the printed words are on
the named line or the two lines after it, and that span touches a changed line. Each number comes from the source file
itself: the `results.json` of D45 and D48 to D56, H28's `read-s27-31.json`, the code audit, review, cite audit and fact
check reports (for what each report says), the H29 protocol's approval diff (6bd5d045) and its route manifest and seed
configs, `git` for commits and times, and `pdfinfo` for the NeurIPS mock's page count at each review. The last part of
`recount.py` lists each changed line that has a digit, a backticked path or a locked word and that no claim covers. That
list is empty. Every row is in `claims.tsv`, and `recount.txt` is the run's output.

## Counts

| Document | Changed lines | Claims | S | W | U |
|---|---:|---:|---:|---:|---:|
| `research/findings.md` | 58 | 93 | 92 | 1 | 0 |
| `docs/STATUS.md` | 181 | 207 | 201 | 6 | 0 |
| `research/research-state.yaml` | 1 | 5 | 5 | 0 | 0 |
| **Total** | **240** | **305** | **298** | **7** | **0** |

**No number read from a results file is wrong.** Every D45 and D48 to D56 number on a changed line matches its
`results.json`. These include D51's any-copy lead and unit terms, D52's per-size means and widths, D53's per-run leads and
63 subsets, D54's null, D55's two nulls and margins, and D56's five nulls. The seven W are three stale counts, two counts
attached to the wrong noun, one page attribution and one time stamp.

**Independent spot check (outside `recount.py`, measured).** Ten derived numbers were recomputed from raw fields in a
different way: D52's log-log slope by `numpy.polyfit` on the per-size mean widths (-0.188); D52's per-size means from the
31 subsets (0.0162, 0.0144, 0.0163, 0.0185, 0.0208); D53's run range from the six per-run deltas (0.0173); D55's two
margin differences from the real rows and null medians (+0.017374, +0.000424); D56's spread of null medians (0.006) and
m23's margin difference (+0.0533 of +0.057); D51's CustomObstacles offset share (0.723) and the sum of its unit terms
(0.0215 = the lead); and D54's members and sizes parts (+0.0948, -0.074). All of them agree with the printed values.

## W and U

Lines are at HEAD 865373a2. The proposed text is in `proposals.patch` (not applied). It applies at HEAD, and it still applies
after consistency r17's patch.

| Claim | Where | Printed | Verdict | Source and right value | Proposal |
|---|---|---|---|---|---|
| C073 | `research/findings.md:92-93` | D55: review r62 put it in the NeurIPS mock paper, "which now counts 55 reported post hoc checks and at least eight more that it does not report" | W | 56 reported and at least nine not at HEAD (`docs/mock-paper/neurips/main.tex:1170`, "56 reported here and at least nine not"). Review r63 (cce03572, landed 98e35b4b) made the floor nine for D56. Review r64 (7d79013c) made the count 56 for D57. True when r62 landed | "which then counted 55 reported post hoc checks and at least eight more that it did not report (56 and at least nine since reviews r63 and r64)" |
| C099 | `docs/STATUS.md:9` | "Last updated: 2026-12-26 PT 19:30 (consistency r17: ...)" | W | The last STATUS commit is 49f533a1 at 18:53:55 PT, and it landed on main in 9501cd68 at 19:01:54. 19:30 is later than both (`git log -1 -- docs/STATUS.md`) | "2026-12-26 PT 18:53". Consistency r18 rewrites this line anyway |
| C109 | `docs/STATUS.md:48` | "30 pages since r62" | W | 30 pages since review r60 (f20dd13a): `pdfinfo` gives 29 at r59 (417e4111) and 30 at r60, r61, r62 and HEAD. `results/h21/review-20261226-r60.md:34`, "Build: 30 pages (29 before)" | "30 pages since r60" |
| C139 | `docs/STATUS.md:73-75` | review r62 put D55 in Appendix E, "so the mock paper now counts 55 reported post hoc checks and at least eight more that it does not report" | W | As C073 | "so the mock paper then counted 55 reported post hoc checks and at least eight more that it did not report (56 and at least nine since reviews r63 and r64)" |
| C168 | `docs/STATUS.md:104-105` | M1: "all 12 intervals they put on the locked contrast include 0" | W | M1 counts 12 **looks** with an interval on the locked cell or a direct variant (`results/h21/m1-h28-posthoc-chain/ledger.md`, Counts: "Twelve looks give an interval ..."). They hold more than 12 intervals: look 1 alone prints two (+0.023 [-0.014, 0.067] and the 12-run median), look 5 one per left-out seed, and look 9 one per method and tie order. The conclusion, that every such interval includes 0, holds | "the 12 looks that put an interval on the locked contrast all include 0" |
| C174 | `docs/STATUS.md:108` | code audit r47: "all 14 intervals they put on the locked contrast include 0" | W | As C168. r47 counts 14 looks (`results/h21/code-audit-20261226-r47.md:7-8`, "All 14 looks that put an interval on the locked contrast include 0"; `:68`) | "the 14 looks that put an interval on the locked contrast all include 0" |
| C298 | `docs/STATUS.md:272-273` | D56 "has no independent recount yet" | W | Code audit r50 (`results/h21/code-audit-20261226-r50.md:1-6`, 35c1cf9b) recounts D56 with code that imports nothing from D56, D55 or D54: 612 fields, largest difference 0. The call is keep, with corrections in wording. It landed on main in 424fe047 at 18:42 PT, before consistency r17 committed this line (49f533a1, 18:53) | "It is not a significance test, and it is not a look at H28's pool. Code audit r50 (`results/h21/code-audit-20261226-r50.md`, 35c1cf9b) recounts it with separate code and keeps it, with corrections in wording." |

There is no U row. Two S rows rest only on the repository's record of a GitHub post: C097 (state line, "notice to Chris
posted 2026-12-26") and C106 (`STATUS.md:37`, "comment 8107520809"). The H29 protocol's approval diff (6bd5d045) records the
post with that URL and "16:29 PST". The comment itself was not opened, because `gh api` fails TLS in this sandbox
(`x509: OSStatus -26276`), as it did for F6.

S rows with a note that the owner may want:

- `STATUS.md:79-81` (C143, C144) is true of review r62, but the mock has moved on. r63 now prints D55's tie as "by less than
  0.001" (r49's stream gives +0.000472), and it counts r49's stream, so the look count is "at least 23"
  (`neurips/main.tex:1789`).
- `STATUS.md:131-132` (C201) is true of r62's open item, but review r63 has since decided it: D56 is not printed, and the floor is
  nine (`results/h21/review-20261226-r63.md`, concern 428).
- `findings.md:380-381` (C085) is true of D56's 10,000 draws. Code audit r50 found that on a 100,000-draw stream, 7 draws reach
  B3-behaviour's primary score. The answer word does not change.
- `STATUS.md:193` (C212). r43's two failed checks are one sentence that is "true only up to three pairs" and one deviation
  note that r43 calls wrong, not too broad. "Said more than its numbers" fits the first better than the second.
- `findings.md:254` (C082). The largest drop is 0.271 (the pool of seeds 27 + 29 in D45's `results.json`), so "at most about
  0.27" is right, and "about" is needed.

## Looks and post hoc counts, recounted

Every look count and post hoc count that the changed lines print was recounted from the ledgers and from the NeurIPS mock's
printed text at each commit (`recount.txt`, "Count ledger"):

| Printed in the side files | Recount | Verdict |
|---|---|---|
| M1: 18 looks; 12 on the locked contrast; 13 above 0 | `ledger.md`: 18 numbered rows; Counts: 12 looks, 13 of 18 | S, but "12 intervals" is W (C168) |
| r47: at least 19 looks; 14 on the locked contrast; 16 above 0 | `ledger.tsv`: 19 numbered rows (E1 to E3 are extras); 14 of 14; 16 of 19 | S, but "14 intervals" is W (C174) |
| r60: at least 18, the 12 on the locked lead | mock at f20dd13a: "at least 18 analyses"; count 53 at r59 and r60, so "left the count unchanged" | S |
| r61: at least 20; 53 to 54 | mock at c228bd6d: 20 looks, 54 reported; look-20 row in `review-20261226-r61.md:192` | S |
| r62: looks 21 and 22, at least 22; 54 to 55; "at least eight" | mock at 1a35f84e: 22 looks, 55 reported, eight not; rows at `review-20261226-r62.md:58` and `:33` | S as history; "now counts 55 ... eight" is W at HEAD (C073, C139) |
| r58: 51 to 52; r59: 52 to 53 | mock at 5d258df8: 52; at 417e4111: 53 | S |
| r49's stream "counts itself as look 23" | `code-audit-20261226-r49.md`; the mock says "at least 23" since cce03572 | S |

At HEAD the mock prints **56 reported and at least nine not, and at least 23 looks**. Review r63's 23 looks and 55 checks
were right at r63. r64 then printed D57 (56). D57 reads H27's pool, so the look count did not move. Two facts are past HEAD's
mock. They are for review r66 and consistency r18, who own them, and this check does not act on them:

- **D58 is look 24.** Its `run.py` reads H28's pool and calls itself "look 24 under review r63's count"
  (`results/h21/d58-size-null-per-unit/run.py:6`). Code audit r52's seed-52 stream may be look 25 under M1's rule
  (`results/h21/code-audit-20261226-r52.md:217-224`). D59 reads no H28 file.
- **The floor of "at least nine not" leaves out D58 and D59.** Both have committed protocols (`git log --since=2026-12-24
  18:00 --diff-filter=A` finds D49 to D59) and are not printed. So the floor is at least eleven unless r66 prints them.

No side document prints a current look count. The newest in them is r62's 22, with r49's 23 named as its own claim.

## F6's open proposals

| F6 item | F6's target | Status at HEAD | Why |
|---|---|---|---|
| C049 | `findings.md:47-48`, "now counts 49" | **Applied** | Consistency r16 dropped the count clause. `:47` now reads "review r54 put it in the NeurIPS mock paper)" |
| C061 | `findings.md:54-55`, D50 "not yet in ..., 49 to 50" | **Applied** | `:53-54`: "review r56 put it in the NeurIPS mock paper" |
| C094 | `STATUS.md:52-53`, "now counts 49" | **Applied** | The clause was dropped (`:51-52`) |
| C112 | `STATUS.md:62-64`, D50 "not yet in the mock paper" | **Applied** | `:117-118`: "has landed (below)" |
| C172 | `STATUS.md:121`, the same in D50's block | **Applied** | `:189`: "Review r56 printed it in the mock paper's Appendix E." |
| C083 | `STATUS.md:37-38`, notice "(drafted, not posted)" | **Moot** | 6bd5d045 replaced the line with "Chris has been told on issue 9 (comment 8107520809)". The new claim rests on the protocol's record (C106 above) |
| C193 | `research-state.yaml:17`, "issue 9 comment 8044684355, item 2" | **Still open, unverified** | The line is unchanged since F6, and the comment cannot be read from this sandbox. It needs `gh` from a machine where TLS works |

F6's `proposals.patch` also carried F4's public-page items P1, R1, R2, R3, R5, R6 and R8. The poster and research page have not
changed since F6, and those hunks still apply at HEAD, also after consistency r17's patch. So they are **still needed and not
applied**. Its findings and STATUS hunks no longer apply, because consistency r16 made those changes in other words. F4's R4
and R7 (the clip title and the timeline row) are now carried by consistency r17's patch, which replaces r15's and r16's.

## Side mock build (tectonic, measured)

| Check | F6's build | This build |
|---|---|---|
| Pages | 9 | 9 |
| "undefined" in `main.log` | 0 | 0 |
| Overfull boxes | 0 | 0 |
| Underfull boxes | 2 | 2 |

The new build is 100,210 bytes, the same as the committed `docs/mock-paper/mock-paper.pdf`, and its `pdftotext` output is
identical (md5 1bb6fc51...). No side-mock sentence changed since F6, so nothing in it was fixed and the PDF was not replaced.

## Not done, and unverified

- **Public files are not edited.** All seven fixes are proposals for the owner of `research/findings.md` and `docs/STATUS.md`
  (consistency r18 runs now). If the patch is applied, the "Last updated" line should change with it.
- **Carrying D57, D58, D59, code audits r50 to r52, reviews r63 to r65 and cite audits r48 to r50 into the side files** is a
  consistency job, not a fact check. This check names only the lines that became wrong.
- **GitHub facts** (C097, C106, F6's C193): the comments on issue 9 were not read (TLS fails in the sandbox).
- **"Landed" times** are judged against commit times on main's first-parent line. "By 03:02" for code audit r46 is a bound
  on a commit made at 02:54. "16:30" for the H29 approval is a hand-written time for a commit made at 16:31:15.
- **"Do not yet carry H28"** (`STATUS.md:132-133`) was checked by the absence of the string "H28" in `page.tsx`,
  `ThreeModelsClip.tsx` and `docs/steps/progress.yaml`, and by r17's patch touching all three. The pages were not read for
  the result in other words.
- **H29**: only its protocol's approval diff, the route manifest, the route file and the seed configs were read. "Not
  started" rests on there being no `results/h29/` folder.
- **Tests**: this round changes no code or test, so no test file applies. `scripts/check_sealed_imports.py` passes (see
  Commands).
- Nothing under `gaps/sealed/`, no UniAD data file, no TF++ seed 107-118 file and not `VARIANTS.md` was read. Nothing under
  `docs/paper/`, `docs/mock-paper/neurips/` or any H29 folder was edited.

## Commands

```bash
cd ~/autoresearch-local/wt/20261227-094146-22002
for c in $(git log --format=%h --first-parent main | head -80); do
  git merge-base --is-ancestor 4e66aa20 $c && ! git merge-base --is-ancestor 4e66aa20 $c^1 && echo $c; done   # F6 landed: 4e66aa20
git diff --stat 4e66aa20 HEAD -- docs/mock-paper ':!docs/mock-paper/neurips' poster dashboard research docs/STATUS.md docs/research/comparison-table.md
for c in 3d46d007 5753d727 367bbc91 865373a2; do git diff --stat $c^1 $c; done
PYTHONPATH=src /opt/miniconda3/bin/python results/h21/factcheck-f10/recount.py > results/h21/factcheck-f10/recount.txt
/opt/miniconda3/bin/python -I - < spot-check (inline, see "Independent spot check")
gh api repos/Christopher-Vu/HondaResearchInstitute/issues/comments/8107520809      # fails: x509 OSStatus -26276
(cd docs/mock-paper && tectonic -X compile main.tex --keep-logs --outdir "$TMPDIR/f10build")
pdfinfo "$TMPDIR/f10build/main.pdf"; grep -c -i undefined "$TMPDIR/f10build/main.log"; grep -c Overfull "$TMPDIR/f10build/main.log"
git apply --check results/h21/factcheck-f10/proposals.patch
git apply --check --include=<file> results/h21/factcheck-f6/proposals.patch       # per file
GIT_INDEX_FILE=$TMPDIR/f10idx: git read-tree HEAD; git apply --cached <r17 patch>; git apply --cached --check <F6 public hunks>, <F10 patch>
PYTHONPATH=src /opt/miniconda3/bin/python scripts/check_sealed_imports.py
```
