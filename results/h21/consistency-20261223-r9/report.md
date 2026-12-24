# Consistency pass round 9: do the paper, findings, status, table, poster and research page state the same facts?

**No new computation on scores.** This pass started from round 8's open list, then compared the surfaces on the facts
that reviews r46 and r47 changed, then read H27b's reader against its protocol. Base: `main` at 6cdd05a7; branch
`desk/consist9`. The findings ledger (`results/h21/findings-ledger-20261221/`) already checked `research/findings.md`
number by number, so that was not repeated. "Read" means the source file was opened this round.

Edited: `docs/STATUS.md`, `docs/research/comparison-table.md` (prose only), `research/research-state.yaml`, three files
of the research page's source (`dashboard/`, not deployed), and one dated correction in an old `docs/JOURNAL.md` entry.
Not edited: `docs/mock-paper/`, `research/findings.md`, `docs/paper/`, both H27b files and every other protocol.

## Counts

| Verdict | Count | Where |
|---|---:|---|
| Round 8 items closed | 6 | A1-A4, A6, A7 |
| Round 8 items carried | 4 | A5, A8-A10 |
| Facts compared, all surfaces agree | 7 | B1-B7 |
| Mismatches fixed | 15 | C1-C15 |
| Mismatches proposed (files this pass may not edit) | 4 | D1-D4 |
| Stale, left and reported | 4 | E1-E4 |
| H27b reader against protocol: mismatches | 2 | F1, F2 |

No printed score is wrong on any surface checked. The mismatches are wording, scope and stale status lines.

## A. Round 8's open list

| # | Item | Verdict | Evidence |
|---|---|---|---|
| A1 | "kept 93% or more" in four places | closed | `main.tex`:103, :183, :677, :1031 now say "93% to 116%"; no "93% or more" is left in the printed text |
| A2 | Missing post hoc label on the window rescore | closed | `main.tex`:800, "Post hoc, other window lengths ..." |
| A3 | Two meanings of "calibrated" | closed | `main.tex`:1607 says "calibrated two-sided coverage" |
| A4 | Printing D42 | closed | D42 and D43 are printed, count 42. The tag at `main.tex`:1063 names 41 folders under `results/h21/`, each with a `protocol.md`, plus `results/h27/fixed-units` (counted by script) |
| A5 | Line numbers in source comments drift | carried | The `VARIANTS.md` tags checked (:620, :729, :953, :1441) land on the cited text. The `docs/STATUS.md` tags do not: see D4 |
| A6 | Caption retention 0.9286 was copied | closed at printed precision | Review r46 reads 2.513 / 2.706 = 0.9287 and the findings ledger 0.928596; both print as 93%. Not recomputed here |
| A7 | Do D42's shared seed streams move its counts? | closed | D43 and code audit r36: 15 misses with separate streams, 16 with the shared stream put back; 18 of 20 redraws give 13 or more |
| A8 | Cite audit r36's external reads | carried | Not redone |
| A9 | The fact check's 252 tag paths | carried, partly checked | By script, 230 of the 231 distinct plain paths in `main.tex` comments exist. The other, `results/closed-loop/lists/garage-town12.txt` (:903), is not in git; the scripts that read it are. Whether each path supports its sentence was not redone, and paths with wildcards were skipped |
| A10 | Code audit r35's "9 counts" and its m40 sub-pool 83 detail | carried | Not redone |

## B. Facts that agree wherever they are stated

| # | Fact (r47 text) | Result |
|---|---|---|
| B1 | A route passes when it finishes with no infraction other than low speed | Only the paper states it. No other surface contradicts it |
| B2 | UniAD is Bench2Drive's version, trained on its data | Only the paper states it. No other surface contradicts it |
| B3 | "every method is blind to" | No surface still says it |
| B4 | Retention: 93% to 116% for captions and window means, 27% to 36% for the finalists | Paper, findings and STATUS agree; the research page computes it from its data file |
| B5 | m23 alone fell furthest (27%); m40 (36%) fell about as much as B7-pool (35%) | Paper and findings agree; the research page and poster only say the finalists fell below random groups, which is true |
| B6 | The post hoc count is 42 | Paper and STATUS agree |
| B7 | Fresh seeds: 1.27 on two, 2.78 on three, locked result `no_conclusion` | Paper, findings, STATUS, poster v3 and the research page agree with `results/h27/report.md` and `read3.json` |

## C. Mismatches fixed

Line numbers are at 6cdd05a7.

| # | Where | Old | Now | Source |
|---|---|---|---|---|
| C1 | `dashboard/src/components/research/ClosedLoop.tsx`:95 | "at the same frame budget" | "at the same planned frame budget" | `docs/prereg-closed-loop.md`:48-52 (measured shortfall: 30,535 of 34,000 frames); `main.tex`:964 |
| C2 | same file, :112 | "with the same frame budget" | "with the same planned frame budget" | as C1 |
| C3 | same file, :99 | "PlanT plans from a list of objects ..." | No camera image; a list of objects, a coarse road map and the route. The list holds static objects from construction scenarios only. Still marked as not checked on these drives | cite audit r37, rows for L837 and L946; `main.tex`:863-864, :973-976 |
| C4 | `dashboard/src/components/research/MethodSearch.tsx`:76 | "all six hold the finalist's own 4-route group" | Five hold it exactly; one holds it inside a 5-route group | `method-search-synthesis-20261214/tally.json` `counts.rows_holding_m15_4` (j92, j94, j139, j193, j194); `results/h21/j138/report.md`:134 |
| C5 | `dashboard/src/data/final-read.json`:50 | B3-behaviour reads "Only what a fleet logs: ... and infraction counts" | The same inputs, with "the simulator's infraction counts" | `main.tex`:436-438 and review r46's item 292 (the row counts CARLA's infractions) |
| C6 | `docs/research/comparison-table.md`:38 | "The only row above behaviour everywhere on UniAD is B3-infraction" | "Besides caption, the only row ..." | the same file's final table: caption's interval is above 0 in all three UniAD columns |
| C7 | same file, :116 | "4-46 failing routes per gap; UniAD primary has 3 units" | SimLingo's seven primary units hold 6 to 46; UniAD's two in the final read hold 16 and 11; the interim had 3 units | `results/h21/rescore-final/simlingo/score.json` `units_rule.counts`; the same file's final-read section. The rule needs 5 failing routes, so 4 could not be right |
| C8 | `docs/STATUS.md`:49-50 (D43) | "What repeats in both runs: no method is calibrated with refit rows, and every m23 lower end sits too high" | Both halves limited to refit rows, and the sign is stated: the paper prints the gap the other way round | `paired-gap-double-bootstrap/results.json` and `d42-seed-streams/results.json`, `summary.*.raw.*.rows.m23` |
| C9 | `docs/JOURNAL.md`:1664 (2026-12-14) | "all with m23's own 4-route group" | Dated correction, as C4 | as C4 |
| C10 | `research/research-state.yaml`, F3 for TF++ | "waiting ... A3/A1 queued" | Scored 2026-12-09: 79.8% against 87.4%, +7.7 [0.0, 16.3], p 0.027 where 0.025 was needed | `results/closed-loop/score-T.json`, `holm.json` |
| C11 | same file, H27 | "read3 pending", and a passed deadline | Three-seed read done 2026-12-11, m23 2.78; deadline removed | `results/h27/read3.json` |
| C12 | same file, waiting list | "Lane P H3/H4 status" | Removed: scored | `results/closed-loop/checks-P-fixed.json` |
| C13 | same file, waiting list | "fourth-model proposal" | Removed: the file's own F4 line says it was dropped | the same file; `docs/STATUS.md`, 2026-12-07 entry |
| C14 | same file, paper line | "four critic passes" | Latest review: r47 | `results/h21/review-20261223-r47.md` |
| C15 | same file | H27b missing | Added: driving, no result | H27b `protocol.md`; `docs/STATUS.md`:113-116 |

The interval counts behind C8, read this round (misses of 200, bar 13, in the reports' sign, m23 only):

| Run | Groups | Percentile, lower / upper | Basic | BCa |
|---|---|---|---|---|
| D42 | refit | 30 / 4 | 43 / 9 | 36 / 12 |
| D43 | refit | 35 / 6 | 57 / 13 | 49 / 15 |
| D42 | fixed | 8 / 2 | 11 / 7 | 9 / 10 |
| D43 | fixed | 12 / 0 | 17 / 12 | 13 / 8 |

These match `main.tex`: refit runs miss 12 and 15, fixed groups 10 and 8, on the end that is the paper's lower end.

## D. Proposed, not edited

| # | Where | Now | Proposed | Source |
|---|---|---|---|---|
| D1 | `research/findings.md`:308 | "Per-rollout closed-loop data, H3/H4 and Lane T arrive only through him" | "Per-rollout closed-loop data arrive only through Chris." H3, H4 and Lane T are scored and in the repo | `score-T.json`, `checks-T-fixed.json`, `checks-P-fixed.json` |
| D2 | `research/findings.md`:117-135 (D42, D43) | Uses H21b minus three-seed, and never says that the paper prints the opposite | Add once: "The paper prints three-seed minus H21b, so its lower end is the upper end here." | `main.tex`:1607 |
| D3 | `main.tex`:1925-1926 (comments) | Quote "4-46" and "UniAD primary has 3 units" from the comparison table | Update the tag: the table now gives 6 to 46, and 16 and 11 (C7). The printed sentence is already right | C7 |
| D4 | `main.tex`:348, :407, :425, :1019, :1020, :1458, :1869 (comments) | Cite `docs/STATUS.md` by line; those lines hold other text, and did at 6cdd05a7 | Cite STATUS by dated heading. The three `:15` tags are still right | read on both versions |

Optional: `findings.md` and the comparison table do not say what a failure is or which UniAD is driven (B1, B2).

## E. Stale, left as is

- **E1.** `poster/poster-v2.html`:117 says the TransFuser++ test is next. The 2026-12-14 journal entry keeps v2 as history.
- **E2.** `results/h21/consistency-20261214/fixes.md`, row 4a, holds C4's old wording. It is a dated report.
- **E3.** `README.md`:45-73 still says "Blocked on Savio GPU access" and "45 tests". Outside this pass's files.
- **E4.** `docs/steps/progress.yaml` was last updated 2026-11-30, and its week block covers 2026-11-23 to 11-29. The
  status site reads it. Outside this pass's files.

No mismatch was seen in `docs/research/research-state.yaml` or `docs/research/research-log.md` (the older planted-gap
study, last touched in November) or in poster v3's text.

## F. H27b: `run.py` against `protocol.md`

No seed 30 or 31 result was looked for or read. Neither file was edited.

**Agrees:** the four fixed sentences, word for word (compared by script); bars 1.7 and 1.2, both inclusive; the limits of
300 routes and 2 units, tested before the bars; 200 routes per seed; 2,000 draws; the four U4 units; all six refit pools
and both fixed-group pools; lost and failing routes per seed. On seeds 27 + 28, `run.py`'s points equal the stored `read.json` with
difference 0.0 for all four rows and the floor. The seed 30 and 31 configs equal seed 29's except for the seed.
`tests/test_h27b_read.py`: 11 passed. With 0 or 1 admitted unit, the functions return `untested` without a crash.
The protocol commit (1027a01a, 15:24 PT) comes before the reader's (abd1aac3, 15:47 PT).

- **F1. A seed that does not drive.** `protocol.md`:67 says the primary reading is then `untested`. `run.py`:73-74 raises
  `ValueError: a seed has no scored route`, so it writes no result file and no sentence (run on seeds 27 + 30 with the
  27-to-29 data, which has no seed 30). It cannot give a wrong verdict, but a person would have to write `untested` by hand.
- **F2. Three rows are missing from the output.** `protocol.md`:51-54 asks for j09, query-mean and img-mean-allseq, and for
  each row's interval minus B3-behaviour. `run.py` reports only m23, m40, B3-infraction and B3-behaviour. The rest is in the
  `read-*.json` files that `read.py` writes, so the H27b report must take them from there.

Either fix is safe while no outcome is read, and belongs to H27b's owner. Under `protocol.md`:68, write any deviation
there, with its time, before the read job's output is opened.

## Unverified

- A5 and A8 to A10 above. TF++'s failing routes per unit are in no committed file (`main.tex`:1926), so C7 leaves them out.
- The Savio job scripts for H27b, their GPU types and their output folder names. No ssh was used.
- The research page was not opened in a browser, and the live site was not compared with the source.
- The committed poster v3 PDF and preview, which `poster/README.md` says predate the last text fix.
- UniAD values were compared only between published copies (the comparison table, the page's data files and the paper's
  tables). No UniAD result file was opened.

## Commands

- `PYTHONPATH=src python -m pytest -q tests/test_h27b_read.py`: 11 passed.
- `node --test dashboard/tests/*.test.mjs`, one file at a time: 48 passed, 0 failed, before and after the edits.
- `next typegen`, then `tsc --noEmit`: 0 errors. `eslint src/components/research`: 0 errors, 2 warnings about unused names
  in `Transfer.tsx`, which was not edited. `node_modules` was linked from the landing clone and unlinked after.
- `python scripts/check_sealed_imports.py`: passed.
- One-off Python reads for the tag paths, folder count, final table against the page's data (42 of 42 cells equal, and
  equal to the paper's appendix table), unit counts and D42/D43 counts. They were scratch scripts and are not committed.
