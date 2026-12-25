# Consistency round 14: do the documents outside the mock papers agree with reviews r53 and r54, the audits, D49 and T2?

**No new computation on scores.** Base: 7f65f8a6 (main, after review r54 and cite audit r40) on branch
`lw/20261225-062522-1310`. Since round 13 ran, main gained review r53 (6fe5ad14), code audit r41 of the post hoc D47 (f9d3ba57),
the post hoc D49 (932276a1), health check T2 (0f290b01), code audit r40 of the post hoc D48 (19351e90), cite audit r40
(36c46ad5) and review r54 (7f65f8a6). Review r54 printed D47 and D49 in the NeurIPS mock. It raised the post hoc count from 47
to 49 and made it say "reported", with "at least eight" more not reported (its concern 354). H28 stays `not_shown` everywhere,
and H29 is only quoted.

This round was restarted. The first attempt (01:13 to 01:25 PT) was based on 19351e90, before r54 and cite audit r40. It
committed three changes on `lw/20261225-011348-32459` and saved more work outside its clone. All of it was merged or applied
here, and it was checked again before anything was kept:

- **1c267cb0** (r40's W1 to W7 in D48's report, `check.py` and `check.log`). Each edit equals r40's table (`code-audit-20261224-r40.md`:149-160).
  D48's `check.py`, rerun here, writes a log equal to the committed `check.log` byte for byte, so the log is a rerun and not a hand edit.
- **972a8c18** (r53, r40, r41, D49 and T2 carried into findings.md and STATUS.md). The numbers equal their sources (the check's
  NUMBERS rows), and the landing commits were checked with `git merge-base --is-ancestor` and `git diff --stat`. **But this commit
  broke `research/findings.md`.** It printed "Post hoc and descriptive" twice and cut "2. **What held on the blind " from the
  start of item 2, so the items ran 1, 3, 4 (measured on 972a8c18). The first attempt's own check, run on a snapshot of its tip
  (5953288d), passed all 479 rows on that text (measured). The saved `tracked.patch` repaired both lines. After the repair, the
  file's diff against main is the D47, D48 and D49 lines only.
- **The saved `check.py`** was identical to the one that the patch produced. The saved `proposals.patch` predates r54. Its
  `research-state.yaml` and `progress.yaml` hunks named r53 and "review 54", so they were updated (section B).
- **The saved WHAT_BROKE entry** on the splice was kept. Its numbers were measured again: the doubled text and the lost text
  are 28 characters each, and 479 rows passed.

## Step 1: round 13's check on main

`consistency-20261224-r13/check.py` on a snapshot of main (7f65f8a6) gives **10 failed in owned files, 15 open in proposed
files**, as review r54 said. Each failure was caused by a check that landed after r13:

| Row | Cause |
|---|---|
| findings.md, STATUS.md: every present-tense count is 49; each states 49 | they said 47 (r53's count) |
| findings.md: no sentence still waits for D48; STATUS.md: none waits for D47 or D48 | "not yet in the mock" after r53 and r54 printed them |
| STATUS.md: the Next paragraph names r54 as landed and gives 49 | it named r53 and 47 |
| WHAT_BROKE.md: every sentence naming D48 says post hoc | code audit r40's entry named D48 without the label |

This round's check on the same snapshot gives **55 failed, 16 open**. The 45 more rows are the ones that r14 added for checks
that landed after r13.

## The check

`check.py` reruns round 10's 34 checks (all pass) and runs 506 of its own. These are round 13's rows, with the changes below.

1. **The count is read from every place in the mock that prints it.** Round 13's pattern, "N post hoc checks", finds only one
   of r54's five places. The others now read "49 reported here", "49 reported post hoc checks" (twice) and "Section 6's 49
   dev-pool and fresh-seed checks". The reader takes all five. A FACT row fails if they give more than one number, or if it
   finds fewer than five. The floor of unreported checks ("at least eight") is read the same way. A FACT row fails if the mock
   gives more than one floor.
2. **r54's scope rule.** Every present-tense count outside the mock must say "reported" and give "at least N more", where N is
   the mock's floor. "Counts 49 reported post hoc checks" now counts as a present-tense count.
3. **Tracked post hoc checks** are found in their folders (a report titled "# D<n>:" whose results.json label says post hoc and
   names H28), not typed in. Today these are D46 to D49, and all four are named in the mock, so the rules ask that no sentence
   still waits for any of them.
4. **D49's printed numbers** equal its `results.json`, and seven FACT rows check its claims there again.
5. **Code audit r41's narrowed D47 line.** Its numbers equal D47's `results.json`. Its k\* equals r41's recount under both
   removal readings (`compare.txt`).
6. **Code audit r40's W1 to W7.** Each is checked in D48's report, `check.py` and `check.log` against D48's `results.json` or
   r40's `compare.log`.
7. **Health check T2's line** in STATUS.md is checked against T2's report, and its open item against `pytest.ini`.
8. **Cite audit r40.** STATUS.md's numbers (7 claims, 6 supported, 1 unverified) are checked against its Counts. A FACT row
   checks that no claim row is wrong or unsupported. Another checks that the mock's REFLECT entry has PMLR 229, pages 3468 to
   3484. The latest cite audit, like the latest review, is read from `results/h21/` and must be named as landed in the Next
   paragraph. That paragraph must also say that the SEDE sentence is proposed and not applied.
9. **findings.md's Current understanding items must run 1 to N.** A row that looks for a phrase cannot see that a phrase is
   missing. This row catches the splice above.
10. **WHAT_BROKE.md's post hoc label** is checked once per entry, from D48 on. It is a log, and older entries named D46 and D47
   without the label.

Ten made-up edits were run against a scratch copy. Each gave the expected failure, and no other row failed:

| Edit | Rows that failed |
|---|---|
| findings.md: "counts 49 post hoc checks" (without "reported") | the r54 scope row |
| findings.md: "counts 49 reported post hoc checks" (without the floor) | the r54 scope row |
| findings.md: "counts 48 reported" | the count rows (2) |
| STATUS.md: "The post hoc D49 is not yet in the mock paper." | no sentence still waits for D49 |
| findings.md: item 2's "2. " deleted | the items run 1 to N |
| STATUS.md: cite audit r40 "is done" (not "has landed") | the latest cite audit row |
| STATUS.md: "applied a SEDE sentence" | the SEDE row |
| mock: "48 reported here" in one place | the one-count FACT, and every count row (6) |
| mock: "at least seven not" in one place | the one-floor FACT, and the scope rows (3) |
| mock: "Section 6's 48 dev-pool" | the one-count FACT, and every count row (6) |

**Base 7f65f8a6: 55 failed, 16 open. Branch now: 0 failed, 18 open. With `proposals.patch` applied (scratch copy): 0
failed, 0 open.** The open count rose from 16 to 18 because two rows were added for the patch's own numbers.

## A. Fixed in the files this round owns

Line numbers are those of this branch.

| # | File:line | Stale or missing | Source | Fix |
|---|---|---|---|---|
| 1 | `research/findings.md`:30, :53 | The splice from 972a8c18 (see above) | main's text (7f65f8a6) | Both lines restored |
| 2 | `research/findings.md`:30-37 | No D47 line | D47 report; r41's narrowed claim (`code-audit-20261224-r41.md`); D47 `results.json` | D47's line: post hoc and descriptive, G3 failed and the protocol says stop, recounted by r41 |
| 3 | `research/findings.md`:32 | (after r54) D47 "not yet in the mock, where it would add one to the 47" | r54 Summary; mock Appendix E | "review r54 put it in the NeurIPS mock paper and names the failed gate there" |
| 4 | `research/findings.md`:38-45 | D48's line predated r40; "whose post hoc count is 47" | r40's proposed findings line (`code-audit-20261224-r40.md`:171-178); mock | r40's line, with "recounted by code audit r40"; the count moved to the D49 line |
| 5 | `research/findings.md`:46-52 | No D49 line | D49 report and `results.json` | D49's line, post hoc and descriptive, "review r54 put it in the NeurIPS mock paper, which now counts 49 reported post hoc checks and at least eight more that it does not report" |
| 6 | `docs/STATUS.md`:47-60 | Next: r53, count 47, D47 and D49 waiting; no cite audit r40 | r54; cite audit r40 Counts; landing commits | r54 (7f65f8a6) and cite audit r40 (36c46ad5) landed; "counts 49 reported post hoc checks and at least eight more"; the SEDE sentence is proposed, not applied |
| 7 | `docs/STATUS.md`:86-109 | No paragraphs for r40, r41, D49 or T2 | their reports | One paragraph each; r54's printing added to the D47 and D49 ones |
| 8 | `docs/STATUS.md`:9 | Last updated 2026-12-24 | this round | 2026-12-25 PT 07:30 |
| 9 | `results/h21/d48-h28-metric-interval/report.md` | r40's W1 to W7 | r40 table, :149-160 | Applied as proposed |
| 10 | `results/h21/d48-h28-metric-interval/check.py`:118, `check.log`:1 | "3 pools x 6 rows" | r40 W1 | "5 rows"; the log was rerun |
| 11 | `docs/WHAT_BROKE.md`:38 | r40's entry named D48 without the post hoc label | round 13's rule, PRD §6 | "the post hoc D48's" (one word added to a log entry; nothing else changed) |
| 12 | `docs/WHAT_BROKE.md`:11 | Not logged: the printed count read as every look at the pools | r54 concern 354 and its table of eight | New entry |
| 13 | `docs/WHAT_BROKE.md`:24 | Not logged: this round's splice | measured above | New entry (kept from the first attempt) |

`docs/research/comparison-table.md` needed no change. Review r54 carries "comparison-table.md does not name H28" as an item for
a consistency round, but the table has named H28 since round 11 (`comparison-table.md`:107, :118-129). That item can be
closed.

## B. Proposals for files others own (`proposals.patch`, not applied)

The patch replaces round 13's. It applies with `git apply --check` on this branch and on main (7f65f8a6), because none of its
seven files has changed since round 13. Every proposal still open from rounds 11 to 13 is in it:

| # | File | Change | Open since | New in r14 |
|---|---|---|---|---|
| P1 | `dashboard/src/components/research/ThreeModelsClip.tsx` | Clip title "...on every model's test pool"; caption says the fresh SimLingo seeds are not plotted and the lead is not shown again | r11 P1, P2 | none |
| P2 | `dashboard/src/app/research/page.tsx` | Timeline row for 2026-12-24 (H28's read) | r11 P3 | none |
| P3 | `poster/poster-v3.html` | Last bullet names SimLingo: "not clearly on fresh SimLingo seeds" | r11 P5 | none |
| P4 | `docs/steps/progress.yaml` | week.done gains H28 and "reviews 46 to 54"; week.next "Mock paper review 55"; updated 2026-12-25 | r11 P4 | was 53 and 54 |
| P5 | `research/research-state.yaml` | Latest review r54; F1 scoped to the test pools; H28's note labels every post hoc reading and adds the Animals caveat, D46 to D49 and r37's tie order | r11 P6, P7; r12 P8 | r54; D47 and D49 |
| P6 | `docs/research/experiments/plant-fourth-model/plan.md` | "on the test pools of all three models", plus one H28 sentence | r11 P8 | none |
| P7 | `docs/mock-paper/main.tex` (side mock) | Drop "strong" from "a strong baseline" | r11 P11 | none |

Round 11's P9, P10, P12 and P13 (side mock) were closed by fact check f4, as round 12 recorded. If review r55 lands before
Jerry applies P4, "review 55" becomes stale, and the check will flag it. The side mock was not rebuilt with P7. Round 13 built
it with the same hunk (9 pages, 0 undefined references, 0 overfull boxes). The dashboard tests were not run, because this clone
has no `node_modules`. P1 and P2 change only strings.

## C. Not carried, and why

- **Cite audit r40's SEDE sentence (its P1)** is for a review round. It costs one body line, which r40 measured. STATUS.md
  says only that it is proposed.
- **Code audit r41's proposals for D47's own report** are for that report's owner. r54 also left them there.
- **For review r55: one of the five count places does not say "reported".** At `main.tex`:718 the text is "Section 6's 49
  dev-pool and fresh-seed checks". It points to Section 6, which does say "reported", so it is not wrong. But r54's
  statement that "all five places now say 'reported'" is four of five, read literally. This file is not this round's.
- **Work running now.** D50 (pair influence), code audit r42 of D49, fact check F5 and review r55 were not read, and their
  files were not touched. If r55 changes the count or the floor, the check reads the new value and will fail the files here
  until the next round.
- Whether the live research page carries any of this was not checked.

## Unverified

- The first attempt says that its script found each block's bounds before an earlier replacement shortened the text. That
  account was not reproduced here. The 28-character shift agrees with it.
- That the published texts behind cite audit r40's unverified row support it. This round only copied r40's verdicts.
- D49 has no independent recount, as its report says. This round read its numbers from `results.json` and did not recompute them.

## Reproduce

```bash
git archive 7f65f8a6 | tar -x -C $TMPDIR/main
(cd $TMPDIR/main && PYTHONPATH=src python results/h21/consistency-20261224-r13/check.py)   # base: 10 failed, 15 open
(cd $TMPDIR/main && PYTHONPATH=src python <this>/results/h21/consistency-20261224-r14/check.py)  # base: 55 failed, 16 open
git archive 5953288d | tar -x -C $TMPDIR/b14 && (cd $TMPDIR/b14 && PYTHONPATH=src python results/h21/consistency-20261224-r14/check.py)  # 479, 0 failed
PYTHONPATH=src python results/h21/consistency-20261224-r14/check.py      # branch: 0 failed, 18 open
PYTHONPATH=src python results/h21/d48-h28-metric-interval/check.py | diff - results/h21/d48-h28-metric-interval/check.log   # same
git apply --check results/h21/consistency-20261224-r14/proposals.patch    # applies on this branch and on main
```
