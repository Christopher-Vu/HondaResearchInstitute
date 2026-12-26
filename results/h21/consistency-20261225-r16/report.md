# Consistency round 16: do the documents outside the mock papers agree with reviews r56 to r60, cite audits r41 to r45, code audits r43 to r47, fact checks F5 to F7, audit M1, W1 and the post hoc D51 to D54?

**No new computation on scores.** Every number below was read from a committed file or counted by `check.py`. The round started
on main 3de363be (2026-12-25) and ran over four sessions, three of which were stopped by the usage limit. Its work was saved on
`lw/20261226-075247-76`, merged here on `lw/20261226-125315-6098` with main at 7cd3d34d (2026-12-26 08:12 PT). Main gained these
while the round ran, and each is carried into the owned files: reviews r56 to r60, cite audits r41 to r45, code audits r43 to
r47, fact checks F5 to F7, audit M1 of H28's post hoc chain, W1's wording fixes to the D51 to D53 reports, and the post hoc D51 to
D54. A `git fetch origin` before the last commit found nothing newer than 7cd3d34d. H28 stays `not_shown` everywhere. H29,
`docs/paper/`, `VARIANTS.md`, TF++ seeds 107 to 118 and `gaps/sealed/` were not touched, and no UniAD file was read.

**Terms.** An *owned* file is one this round fixes; its rows set the exit code. A *proposed* file is one that another worker or
Jerry owns; its rows print OPEN until the edit in `proposals.patch` lands. A *look* is audit M1's: a committed analysis, made after
H28's locked read, that computed a number on H28's pool that the read did not.

## Counts (measured)

| Check | Tree | Rows | Failed (owned and facts) | Open (proposed) |
|---|---|---:|---:|---:|
| round 15's `check.py` | main 3de363be (the brief) | | 10 | 19 |
| round 15's `check.py` | main 7cd3d34d | 738 | 10 | 19 |
| round 15's `check.py` | this branch | 740 | 2 | 19 |
| round 16's `check.py` | main 7cd3d34d | 961 | 126 | 25 |
| round 16's `check.py` | this branch | 963 | **0** | 25 |
| round 16's `check.py` | this branch with `proposals.patch` applied | 963 | 0 | **0** |

Round 10's 34 checks, rerun inside the check, all pass. Round 15's two failures on this branch are on purpose: its rows ask for
"with the reverse order on ties the lead is" and "the reverse order gives", and code audit r47 asked for "(post hoc)" in both.

On main, round 16's 126 failures are in `docs/STATUS.md` (60), `research/findings.md` (38), `docs/WHAT_BROKE.md` (15), D50's
report (11) and D45's report (2). No FACT row fails on main: every stored number that this round cites agrees with its source.

`mutate.py` makes one deliberate wrong edit per new row, each on a fresh copy of the branch, and checks that the named rows fail:
**266 of 266 wrong edits are caught**, and the copy is restored after each one. 38 of the 266 are new in this session.

## The check

`check.py` is round 15's check with these additions (its docstring numbers them 16 to 35):

1. **The tracked post hoc checks are read from the folders**, as before, so D51 to D54 were tracked as soon as their reports
   landed: each needs "post hoc" in every sentence that names it, and a pending one needs "not yet in the mock" and the count
   it would raise ("from 53 to 54" for D54, from the mock's count read at run time).
2. **Each new result's printed numbers are formed from its stored file**: D51 to D54 from their `results.json`, code audits r43
   to r46 from their `compare.txt` and `score.json`, r47 from its `ledger.tsv`, F5 to F7 from their `claims.tsv`, M1 from its
   ledger, and cite audits r41 to r45 from their Counts sections.
3. **FACT rows recheck the claims** in the stored files: for example, no D54 null draw reaches the caption row or B3-behaviour,
   D54's two parts sum to the lead, every one of r47's 14 locked-cell intervals includes 0, and reviews r56 to r60's fixes are in
   the mock.
4. **Landed rows** need the name before "landed" in its sentence, or right after "so has". The latest review, cite audit and
   code audit are read from `results/h21/`. The rows also name r59, r60, cite audits r44 and r45, code audits r46 and r47, D54
   and W1 by name, so they keep asking once newer reports become the latest.
5. **Run numbers (new this session).** Code audit r44 names a caption run by its place in its lists, from 1. The post hoc D47
   and D53 name it by the `run` field of `results/h28/axes-s27-31.json`, from 0. A FACT row checks that r44's per-run scores on
   CustomObstacles and FullyBlocked equal D53's runs 0 to 5 in that order, and that r44's route-level middle runs are D53's two
   middle caption points (runs 2 and 5, 0.1670 and 0.1680). The rows on D51's report and STATUS.md print the run numbers from
   there. A row asks that any sentence with r44's names ("3 and 6") also says "from 1".
6. **Corrections logs (new this session).** W1 ended each of D51 to D53's reports with a "Corrections (W1, 2026-12-26)" list
   that quotes the old text on purpose. So the rows on those reports read the text above that list, and a row checks that the
   list is the last section. Without this, three "old text is gone" rows failed on W1's quotes.
7. **The comparison table is a proposed file now.** This round does not edit it, so its rows print OPEN, not FAIL, and its r47
   label is in `proposals.patch`.

## Fixes, each from its source

### `research/findings.md`

| Fix | Source |
|---|---|
| D49's line no longer says the mock "now counts 49" | the mock's count, read at run time (53); fact check F6 |
| D50's line: recounted by code audit r43, "the only such set of up to three pairs" by r43's exhaustive search, review r56 printed it | `code-audit-20261225-r43/compare.txt`, `score.json`; review r56 |
| New D51 line (any-copy lead +0.021 [-0.049, 0.072], "sign flips" from caption minus B3-infraction only, trails m23 at the point, "mostly because") | `d51-h28-pair-collapsed/results.json`; code audit r44; review r57 |
| New D52 line (31 subsets, both empty-group rules, width 0.124 to 0.089, the reason marked untested, 99 pairs on seven subsets) | `d52-h28-seed-count/results.json`; code audit r45; review r58; fact check F7 |
| New D53 line (six runs +0.012 to +0.029, at most 0.0005 moved, top-10 split by run) | `d53-h28-run-count/results.json`; code audit r46; review r59 |
| New D54 line: null 0.073 [0.068, 0.077] over 10,000 draws, B1 random 0.069, behaviour 0.147, caption 0.167, members +0.095, sizes 0.074 short; not a significance test; would raise the count from 53 to 54 | `d54-h28-size-null/results.json` (`readings.rank_averaged`, `null_draws`) |
| "falls by at most about 0.27" (the fall is 0.2711) | fact check F5; `unit-reliance/results.json` |
| Code audit r37's reverse tie order labelled "(post hoc)" in two places | code audit r47, Proposed lines |

### `docs/STATUS.md`

| Fix | Source |
|---|---|
| The Next paragraph opens "reviews r50 to r60" (30 pages since r60) and names each review, cite audit, code audit, fact check, M1, W1 and D50 to D54 as landed, with its report and commit | each report; `git log --first-parent` on main |
| Review r60: M1's count of looks ("at least 18", the 12 on the locked lead all including 0) printed in Appendix E, top-10 framed as one look, r46's caution on D53's merge clause, the tie order given to r37, count unchanged | `review-20261226-r60.md`, Summary |
| Cite audit r45: 4 more uses supported; four `docs/paper/refs.bib` fixes proposed for that file's owner | `cite-audit-20261226-r45.md`, Counts |
| Code audit r47: at least 19 looks, not 18; all 14 locked-cell intervals include 0; 16 looks put some interval above 0; only its "post hoc" labels applied here | `code-audit-20261226-r47/ledger.tsv` |
| W1 applied code audits r44 to r46's text to D51 to D53's reports, and found no stored file that disagreed | `w1-report-fixes-20261226.md` |
| New paragraphs for D51, r44, D52, r45, D53, r46 and D54, each with its numbers | each `results.json`, `compare.txt`, `score.json` |
| r44's middle runs renumbered "2 and 5" (r44's "3 and 6", said so) | r44 `score.json` against D53 `results.json` (FACT row) |
| "W1 applied rN's replacement text", not "consistency r16 applied", for r44 to r46 | W1's commits 05d538dc, 61f0f660, b9b23eed |
| Code audit r37's reverse tie order labelled "(post hoc)" | code audit r47 |
| D54 "is not yet in the mock paper, where it would raise the post hoc count from 53 to 54" | the mock's count; `grep D54` in `main.tex` finds nothing |

### `docs/WHAT_BROKE.md`

Thirteen new entries, newest first: r16's own copy of r44's run numbers (new this session), r47's missed look, M1's three looks,
r46's run-1 sentence, D53's top-10 split by run, F7's half fix, F6's line stale at landing, r45's untested reason, D52's
empty-group rule, r44's middle runs, D51's headline from a contrast 0.0002 below zero, r43's restrict wording, and F5's rounded
bound. The r44 entry now uses the run numbers from 0, and the r44 to r46 entries say that W1 applied the report text.

### Result reports the check owns

| Report | Fix | Source |
|---|---|---|
| D50 | r43's four replacement texts (the exhaustive search, the restrict wording, the per-unit split) | `code-audit-20261225-r43.md`, part 4 |
| D45 (`unit-reliance`) | "at most about 0.27 (0.271 on 27 + 29; fact check F5)" | F5; `unit-reliance/results.json` |
| D51 | W1's text kept in the merge (runs 2 and 5); a note that review r57 printed the line and r16 put the findings line in | W1; review r57 |
| D52 | the note for the reviewer now says what review r58 did (placement, "D46 to D52 name seven checks", 51 to 52) | review r58, Summary |
| D53 | W1's text kept in the merge | W1 |

## Merge choices

The saved branch and W1 both applied r44 to r46's text to the D51 to D53 reports. They conflicted in two places, and W1's text
was kept in both, because W1 is on main and its run numbers are the ones D47 and D53 use: D51's middle-runs sentence, and in
D53 a source tag on the per-unit sentence and two line wraps. The merge took W1's whole D51 file, which dropped the saved branch's note that review r57 printed the line and
r16 put the findings line in. That note was put back by hand.

## Open proposals (`proposals.patch`, not applied)

The patch applies cleanly to this branch, and with it applied all 25 open rows pass.

| File | Owner | Proposed |
|---|---|---|
| `research/research-state.yaml` (14 rows) | Jerry | latest review r60; F1's scope; H28's note names D46 to D54 and code audits r41 to r46, gives the Animals caveat, and labels the second round and r37's tie order post hoc |
| `docs/steps/progress.yaml` (4) | Jerry | `updated` 2026-12-26; week.done gains H28's read and reviews 46 to 60; week.next asks for review 61 |
| `dashboard/src/components/research/ThreeModelsClip.tsx` (2) | Jerry | no caption lead claimed everywhere; the fresh seeds are said not to be plotted |
| `dashboard/src/app/research/page.tsx` (1) | Jerry | the timeline has H28's read |
| `poster/poster-v3.html` (1) | Jerry | the fresh-seed sentence names SimLingo |
| `docs/mock-paper/main.tex` (1) | the side mock's owner | captions not called a strong baseline |
| `docs/research/experiments/plant-fourth-model/plan.md` (1) | Jerry | no caption lead claimed everywhere |
| `docs/research/comparison-table.md` (1) | Jerry | "Code audit r37 measured, post hoc, the other order" (code audit r47) |

Not proposed here: M1's and r47's other lines (look counts in findings and STATUS, the standing rule, the mock's "at least 19").
They change framing, not facts, and M1 leaves them for Jerry. The mock still prints "at least 18" looks; r47's count of 19 is for
the next review.

## Unverified

- That the live research page and the status dashboard show what their sources say was not checked.
- D54 has no independent recount yet.
- The count of looks is a floor (M1 and r47 both say so).

## Commands

```bash
git fetch origin lw/20261226-075247-76; git merge origin/lw/20261226-075247-76        # resolved D51 and D53 with main's (W1's) text
git apply --exclude=docs/research/comparison-table.md /Users/yanzihao/autoresearch-local/wip/20261226-075247-76/uncommitted.patch
PYTHONPATH=src /opt/miniconda3/bin/python results/h21/consistency-20261225-r16/check.py          # 963 rows, 0 failed, 25 open
PYTHONPATH=src /opt/miniconda3/bin/python results/h21/consistency-20261225-r15/check.py          # 740 rows, 2 failed, 19 open
S=$TMPDIR/r16mut; mkdir -p $S; git archive HEAD | tar -x -C $S; rm -rf $S/results/savio; ln -s $PWD/results/savio $S/results/savio; cp -a $S $S-pristine
PYTHONPATH=src /opt/miniconda3/bin/python results/h21/consistency-20261225-r16/mutate.py . $S   # 266 of 266 caught
# main 7cd3d34d, with this check copied in: git archive 7cd3d34d into $TMPDIR/r16main, results/savio linked, then the same command
# proposals.patch: git archive of the proposed files, git init, apply the old patch, edit, git diff > proposals.patch
OMP_NUM_THREADS=2 PYTHONPATH=src /opt/miniconda3/bin/python -m pytest -q tests/test_d51_h28_pair_collapsed.py tests/test_d52_h28_seed_count.py tests/test_d53_h28_run_count.py   # 7 passed
/opt/miniconda3/bin/python scripts/check_sealed_imports.py                                         # before each commit
git fetch origin                                                                                   # main still 7cd3d34d
```
