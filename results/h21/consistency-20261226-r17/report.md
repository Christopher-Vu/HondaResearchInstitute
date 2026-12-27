# Consistency round 17: do the documents outside the mock papers agree with reviews r61 and r62, cite audits r46 and r47, code audits r48 and r49, health check T3 and the post hoc D55 and D56?

**No new computation on scores.** Every number was read from a committed file or counted by `check.py`. The round started on main
b9d74706, resumed from a session stopped by the usage limit (its saved edits were re-verified against each source before use), and
merged main at 81a00891, which had gained review r62, cite audit r47, code audit r49 of D55 and the post hoc D56. Fact check F8 had
not landed. H28 stays `not_shown` everywhere. `docs/paper/`, `docs/mock-paper/`, H29, `VARIANTS.md`, TF++ seeds 107 to 118 and
`gaps/sealed/` were not touched, and no UniAD file was read.

## Counts (measured)

| Check | Tree | Rows | Failed (owned and facts) | Open (proposed) |
|---|---|---:|---:|---:|
| round 16's `check.py` | main b9d74706 (the brief) | 998 | 13 | 25 |
| round 17's `check.py`, before the merge | this branch, saved edits applied | 1000 | 6 | 25 |
| round 17's `check.py`, after the merge, before the merge's fixes | this branch | 1059 | 14 | 26 |
| round 17's `check.py` | this branch | 1107 | **0** | 27 |
| round 17's `check.py` | this branch with `proposals.patch` applied | 1107 | 0 | **0** |

`mutate.py` makes one deliberate wrong edit per case on a fresh scratch copy: **398 of 398 caught**, scratch restored; 132 cases
are new this round and 21 of round 16's were updated to text that changed. Every new or renamed row has a case, except 32 rows on
proposed files that are round 16's generic rules renamed by the count 54 to 55; the same rules are tested on the owned files.

## The two [fact] rows that failed on b9d74706: changed on purpose

- **r58 371** asked for "(code audit)" after r44's middle-run terms. Review r61 changed it to "(code audit, post hoc)" (concern 402,
  code audit r47's proposed line). The row now asks for r61's words.
- **r60 389 to 393** asked for "at least 18" looks. r61 raised it to 20 (concerns 398, 400) and r62 to 22 (concern 412). The row
  now reads the floor from r47's ledger, r61's D54 row and r62's rows for looks 21 and 22; the printed floor may rise, not fall.

No fix for the mock is proposed. After the merge, two of this round's own rows failed for the same reason: r62 changed D54's
"near the random floor" to "just above" (410, from r48) and added D55 to the in-view sentence (416). They take r62's words.

## Fixes, each from its source

| File | Fix | Source |
|---|---|---|
| `research/findings.md` | D54's line: r48's line (the relabelled row, not the caption row, scores 0.073; "just above" B1 random, its 4th percentile; lead scoped); count clause moved to D55 | `code-audit-20261226-r48.md`; D54 `results.json`; r61, r62 |
| | D55's line: r49's line, with r62's "differs ... by 0.0004" for the tie; 55 reported post hoc checks | `code-audit-20261226-r49.md`; D55 `results.json`; r62 concern 417 |
| | D56's line after the Best-of-N bullet, as D56 proposed, plus "not a significance test" | D56 `report.md`, `results.json` |
| `docs/STATUS.md` | Next paragraph: reviews r50 to r62; r61, r62, cite audits r46, r47, code audits r48, r49, T3, D55, D56 named as landed with report and commit; looks 20 then 22; the mock's 22 leaves out r49's stream (look 23) | each report; `git log --first-parent` |
| | D54 paragraph: r48's corrections and recount; D55 paragraph: r62 printed it, r49's recount; new D56 and T3 paragraphs | r48, r49 `compare.txt`; D55, D56 `results.json`; T3 report |
| `docs/WHAT_BROKE.md` | six entries: r16's exact-text rows, r48's wrong findings row, r61's D48 note, the counts of looks (updated after r62 and r49), "within" on a rounded tie, r49's CustomObstacles finding | the reports named in each |
| D54 `report.md` | r48's seven replacements and its findings line; a note on later edits | r48, parts 3 and 4 |
| D55 `report.md` | r49's three replacements, with "span 0.0040" where r49 wrote "within 0.004" (the medians are 0.00402 apart); a note | r49, part 5; D55 `results.json` |

The check gained rows 36 to 49 (docstring), loaders for r61's and r62's ledger rows, r48's and r49's `compare.txt`, D55, D56, T3
and cite audits r46 and r47, and two round 16 rows were tightened because D55's paragraph repeated their phrases.

## Open proposals (`proposals.patch`, not applied)

Round 16's eight files, rebuilt on this branch: `research/research-state.yaml` (latest review r62; H28's note names D46 to D55 and
code audits r41 to r49, D54 "just above B1 random"; the H29 line is untouched), `docs/steps/progress.yaml` (reviews 46 to 62,
next review 63), the research page, the clip, the poster, the side mock, the PlanT plan and the comparison table's r47 label.

For review r63: D56 is not in the mock (print it, 55 to 56, or count it unreported, eight to nine); r49's stream is look 23; r49's
D55 recount can replace the D55 tag's "No independent recount".

## Unverified

- That the live research page and status dashboard show what their sources say.
- D56 has no independent recount. The counts of looks are floors.

## Commands

```bash
git apply /Users/yanzihao/autoresearch-local/wip/20261226-132233-8865/uncommitted.patch
PYTHONPATH=src /opt/miniconda3/bin/python results/h21/consistency-20261225-r16/check.py   # on b9d74706: 998, 13 failed, 25 open
PYTHONPATH=src /opt/miniconda3/bin/python results/h21/consistency-20261226-r17/check.py   # 1107, 0 failed, 27 open
git fetch origin; git merge refs/remotes/origin/main                                       # 81a00891
# proposals.patch: copy of the proposed files at HEAD, git init, apply r16's patch (--reject), edit, git diff
# scratch: git ls-files | tar into $S, results/savio linked, git apply proposals.patch, check.py   # 0 open
PYTHONPATH=src /opt/miniconda3/bin/python results/h21/consistency-20261226-r17/mutate.py . $S  # 398 of 398 caught
OMP_NUM_THREADS=2 PYTHONPATH=src /opt/miniconda3/bin/python -m pytest -q tests/test_d54_h28_size_null.py tests/test_d55_h28_rival_size_null.py tests/test_slow_watchdog.py   # 7 + 11 passed
/opt/miniconda3/bin/python scripts/check_sealed_imports.py
```
