# Consistency round 15: do the documents outside the mock papers agree with review r55, D50 and code audit r42?

**No new computation on scores.** Base: dacf1307 (main, after consistency r14) on branch `lw/20261225-113556-14797`. Since
round 14 ran, main gained the post hoc D50 (a6612e95, committed 06:29 PT), code audit r42 of the post hoc D49 (73916499), review
r55 (22dcd327) and round 14 itself (dacf1307), all by 06:42 PT 2026-12-25. Each landing commit was checked with
`git merge-base --is-ancestor` and `git diff --stat`. In the NeurIPS mock, review r55 scoped two D48 clauses, listed the
audits' rereadings of D46 to D48 in Appendix G and added a source comment. Its post hoc count stays 49 in five places, with at
least eight more not reported. D50 is not printed in the mock. H28 stays
`not_shown` everywhere, and H29 is not touched.

## Step 1: round 14's check on main

`consistency-20261224-r14/check.py` on main (dacf1307) gives **1 failed in owned files, 18 open in proposed files**, as the
orchestrator said:

| Row | Cause |
|---|---|
| `docs/STATUS.md`: the Next paragraph names the latest review, r55, as landed | it named r54; review r55 landed after round 14 wrote it |

Round 14's check already treats D50 as a tracked post hoc check (its report is titled "# D50:" and its label says post hoc and
names H28), so it would have asked for D50's label and pending count as soon as a file named it. No file did yet.

This round's check on main gives **30 failed, 19 open** (590 rows). The 29 more failures are the rows that this round adds for
D50, r42 and r55. The one more open row is new: `research/research-state.yaml`'s H28 note does not name D50 or code audit r42.

## The check

`check.py` reruns round 10's 34 checks (all pass) and runs 592 rows of its own (590 on main, where the two rows that need a
sentence naming D50 do not exist yet). These are round 14's rows, with these changes:

1. **D50's numbers** in `research/findings.md` and `docs/STATUS.md` are formed from its `results.json` at run time: the range
   with one pair left out (+0.013 to +0.031), the top two pairs' drop (+0.015 of +0.021), the greedy set's last value (-0.034),
   the 100 pairs and the ten CustomObstacles pairs.
2. **Nine FACT rows recheck D50's claims.** The label and gate; its full lead is H28's; no single removal reaches 0 under either
   reading; both readings agree; the top two pairs are FullyBlocked and hold three quarters of the lead (within 0.025); the
   greedy set is three of FullyBlocked's four pairs; the last step is mostly B3-behaviour's rise. One row reads the stored
   groups (`results/savio/f2d-h27/axes-s27-31all/b3_behaviour.json`): among B3-behaviour's first ten distinct groups is a
   one-route group of `f2d-30`, the FullyBlocked pair left in, whose unit score jumps more than fivefold. The last row checks
   that CustomObstacles' ten pairs pull both ways.
3. **A count that a pending check would raise is read in D50's wording.** Round 14 read "post hoc checks from N to M".
   D50 writes "raise the post hoc count from 49 to 50", so that row found nothing to check. Now it is read, and it must be the
   mock's count and that count plus one. "The post hoc count stays N" now counts as a present-tense count.
4. **The post hoc label is not satisfied by a count.** A mutation (below) showed that removing "Post hoc" from D50's line still
   passed. The same sentence says "the post hoc count", and round 13's rule only asked for the words "post hoc". The rule now
   ignores "post hoc count" and "post hoc checks" (plural). This found one sentence in `docs/STATUS.md` (:79, "review r52
   added D46, the 46th post hoc check"). The singular "post hoc check" there does label D46, so the rule still accepts it.
5. **Code audit r42 in D49's report**, which this round owns for r42's sentence changes. Five NUMBERS rows form r42's
   replacement text from D49's `results.json` and r42's `score.json` streams ("0 or above in 3 of 11 other streams"). Six exact
   rows check that the old text is gone and the new text is there.
6. **Six FACT rows recheck r42's claims.** Every numeric leaf recounts within 1e-12 (`compare.txt`). Every interval word that
   seed 42 changes rests on an end in D49's band list. CustomObstacles' catch-up is more than B3-infraction's whole lead on all
   three pools. On P5 it is the carrier for caption minus m23, with a share that includes 0. Caption minus B3-behaviour changes
   word on removal only on P2. P3 PedestriansOnRoad's m23 share is below 0 by a band end.
7. **The latest code audit**, like the latest review and the latest cite audit, is read from `results/h21/` and must be named as
   landed in STATUS.md's Next paragraph.
8. **Review r55.** Two FACT rows check that its two D48 clauses are in the mock (358: "on the locked score with reversed ties
   it includes 0"; 357: "three of six bootstrap seeds"). An owned row checks that the Next paragraph gives r55's measured
   reason for leaving SEDE out.

Ten made-up edits were run against a scratch copy of the branch. Each gave the expected failure, and no other row failed:

| Edit | Rows that failed |
|---|---|
| findings.md: D50 "from 49 to 51" | the count that D50 adds to |
| findings.md: D50's parenthetical without "not yet in the NeurIPS mock" | says D50 is not yet in the mock |
| findings.md: D50 "+0.013 to +0.032" | the D50 range row |
| findings.md: "Descriptive (D50," without "Post hoc" | every sentence naming D50 says post hoc (passed before change 4) |
| STATUS.md: D50 "is ready" instead of "has landed" | the Next paragraph names D50 as landed |
| STATUS.md: code audit r42 "is done" | the latest code audit row |
| STATUS.md: "the post hoc count stays 48" | the count rows (2) |
| D49 report: r42's item 1 reverted | its number row and its "is gone" row (2) |
| mock: r55's 358 clause reverted | the r55 358 FACT |
| a file `code-audit-20261225-r43.md` added | the latest code audit row, now r43 |

**Base dacf1307: 30 failed, 19 open. Branch now: 0 failed, 19 open (592 rows). With `proposals.patch` applied: 0 failed, 0
open.**

## A. Fixed in the files this round owns

Line numbers are those of this branch.

| # | File:line | Stale or missing | Source | Fix |
|---|---|---|---|---|
| 1 | `docs/STATUS.md`:47-65 | Next named r54 as the latest review; no r55, r42 or D50 | r55 Summary; r42 Summary; D50 report; landing commits | r55 (22dcd327), code audit r42 (73916499) and the post hoc D50 (a6612e95) named as landed; D50 "is not yet in the mock paper, where it would raise the post hoc count from 49 to 50"; the SEDE sentence gives r55's measured reason (Section 6's last bullet moves to page 10); "consistency r15 proposes the edits" |
| 2 | `docs/STATUS.md`:109-113 | No paragraph for code audit r42 | `code-audit-20261224-r42.md` Summary, (3), (5); `compare.txt` part 1 | Added to the D49 paragraph: 1,147 numbers within 2.8e-17, keep; three words change at seed 42, all on band ends; r42's text applied |
| 3 | `docs/STATUS.md`:115-120 | No paragraph for D50 | D50 report; `results.json` | One paragraph: 100 pairs, +0.013 to +0.031, three quarters, -0.034, the one-route group, `not_shown` stays |
| 4 | `docs/STATUS.md`:9 | Last updated 06:35 by r14 | this round | 2026-12-25 PT 11:40 |
| 5 | `research/findings.md`:46-47 | D49's line did not say it was recounted | r42 (5): "Findings line: no change" | Its parenthetical adds "recounted by code audit r42" and the report path; the line is otherwise unchanged |
| 6 | `research/findings.md`:54-59 | No D50 line | D50's proposed line (`report.md`, "Proposed lines"), each number rechecked in `results.json` | D50's line, with two changes (see below) |
| 7 | `results/h21/d49-h28-other-rivals/report.md`:37, :40-42, :58-61, :70-75, :269 | r42's items 1 to 5 | `code-audit-20261224-r42.md` (5), items 1 to 5 | Applied as written, after each number was rechecked (see below) |
| 8 | `docs/WHAT_BROKE.md`:11 | Not logged: D50's sign set by a one-route group | D50 report, greedy table and Answer | New entry |
| 9 | `docs/WHAT_BROKE.md`:25 | Not logged: D49's words on one stream; prose against its tables | r42 (3), (4) | New entry |

**D50's line: two changes from its proposal.** (1) "Not yet in the NeurIPS mock paper, where it would raise the post hoc count
from 49 to 50" was a sentence of its own, so the sentence that names D50 did not say it. The clause now sits in the
parenthetical, as the D46 to D49 lines carry theirs. (2) "three quarters of it" gains "(+0.015 of +0.021)", so the check can
test it: the top two pairs' joint drop is 0.0154 of 0.0208, a share of 0.740. The line goes after D49's, at the end of item 1.
D50 asked for "after the D48 paragraph", but on D50's base (cf6e3525) the D48 paragraph was the last one, because D49's line had
not landed yet. Every other number was rechecked. Leaving one of the 100 pairs out gives +0.0131 to +0.0313. Both top pairs
(`f2d-32`, `f2d-31`) are FullyBlocked. The greedy set `f2d-32`, `f2d-31`, `f2d-33` is three of the four FullyBlocked pairs and
ends at -0.0342. In its last step B3-behaviour rises by 0.036 and the caption row falls by 0.003. B3-behaviour's fourth group is
one route of `f2d-30`, seed 28; the group sizes are 288, 27, 26, 1, 240, 46, 2, 1, 1 and 137, as the report says. The two
readings agree. The ten CustomObstacles shifts have both signs, six positive and four negative.

**D49's report: r42's text, rechecked.** The catch-ups are +0.0262, +0.0368 and +0.0364, more than the whole leads +0.0210,
+0.0284 and +0.0348. On P5 the CustomObstacles share of caption minus m23 is +0.025 [-0.005, 0.054], `includes 0`, and it is
that contrast's carrier for captions. Caption minus B3-behaviour changes word only on P2, without CustomObstacles (+0.012
[-0.031, 0.076]) and without FullyBlocked (+0.054 [-0.002, 0.119]). P3's upper end is -0.0032, and it is 0 or above in
streams 42, 1 and 5 (3 of 11). `seconds` is 2.4. One word was added that r42 did not give: after r42's inserted sentence in
Answer 3, the next sentence's "Its carrier for captions" would refer to caption minus B3-behaviour, so it now reads "Caption
minus B3-infraction's carrier for captions". The edited paragraphs were rewrapped. No other line changed.

`docs/research/comparison-table.md` needed no change. It names H28, D46 and D48 for the fresh seeds, and nothing in it depends
on r42, r55 or D50.

## B. Proposals for files others own (`proposals.patch`, not applied)

The patch replaces round 14's. None of its seven files has changed since round 13, so it applies with `git apply --check` on
this branch and on a snapshot of main (dacf1307). It differs from round 14's patch in three lines, and every proposal still open
from rounds 11 to 14 is in it:

| # | File | Change | Open since | New in r15 |
|---|---|---|---|---|
| P1 | `dashboard/src/components/research/ThreeModelsClip.tsx` | Clip title "...on every model's test pool"; caption says the fresh SimLingo seeds are not plotted and the lead is not shown again | r11 P1, P2 | none |
| P2 | `dashboard/src/app/research/page.tsx` | Timeline row for 2026-12-24 (H28's read) | r11 P3 | none |
| P3 | `poster/poster-v3.html` | Last bullet names SimLingo: "not clearly on fresh SimLingo seeds" | r11 P5 | none |
| P4 | `docs/steps/progress.yaml` | week.done gains H28 and "reviews 46 to 55"; week.next "Mock paper review 56"; updated 2026-12-25 | r11 P4 | was 54 and 55 |
| P5 | `research/research-state.yaml` | Latest review r55; F1 scoped to the test pools; H28's note labels every post hoc reading and adds the Animals caveat, D46 to D50, code audits r37, r41 and r42 | r11 P6, P7; r12 P8 | r55; D50; r42 |
| P6 | `docs/research/experiments/plant-fourth-model/plan.md` | "on the test pools of all three models", plus one H28 sentence | r11 P8 | none |
| P7 | `docs/mock-paper/main.tex` (side mock) | Drop "strong" from "a strong baseline" | r11 P11 | none |

Round 11's P9, P10, P12 and P13 were closed by fact check f4, as round 12 recorded. No proposal from rounds 11 to 14 was
applied by its owner since. Today is a Friday, the day `progress.yaml`'s week block is rewritten. P4 only updates the current
block (2026-12-21 to 2026-12-27). The rewrite is Jerry's. If review r56 lands before Jerry applies P4, "review 56" becomes stale,
and the check will flag it. The side mock was not rebuilt with P7. The dashboard tests were not run, because this clone has no
`node_modules`. P1 and P2 change only strings.

## C. Not carried, and why

- **D50's proposed Appendix E sentence** and the count going from 49 to 50 are for a review round (r56 is running). Until then
  findings.md and STATUS.md say that D50 is not yet in the mock. When r56 prints it, the check reads 50 from the mock and asks
  these lines to change.
- **Code audit r42's item 7** (optional, `main.tex:1766`: "On the primary pool, leaving out one seed moves") is for a review
  round. **Its item 6:** D49's report still says, under "Proposed line", that the line "would raise the count of post hoc checks
  by one (46 in `docs/mock-paper/neurips/main.tex` on this branch ...)". r42 calls this stale but not wrong, and gives no new
  text, so it was left.
- **For review r56, carried from round 14:** one of the five count places still does not say "reported" (`main.tex`:719,
  "Section 6's 49 dev-pool and fresh-seed checks"). It points to Section 6, which does say "reported". Review r55 did not
  mention it.
- **Review r55's SEDE result needs no new WHAT_BROKE entry.** One free line at the foot of page 9 did not absorb one added line.
  The 2026-12-24 entry ("hold only one added line") already says that white space at the foot of page 9 is not a line budget.
- **D50's note that the protocol words "restrict" a little wrongly** (the scorer keeps the first emptied group and skips only
  copies) is recorded in D50's own report. It changed no number, so it was not logged again.
- **Work running now.** Fact check F5, cite audit r41, review r56, code audit r43 of D50 and D51 were not read, and their files
  were not touched. When r43 lands, the latest code audit row fails until the next round names it. That is how the review and
  cite audit rows already work. If D51 is a post hoc check on H28, the check tracks it from its folder.
- Whether the live research page carries any of this was not checked.

## Unverified

- D50 has no independent recount yet (code audit r43 is running). Its numbers were read from `results.json`, and only the
  B3-behaviour group sizes were recounted here, from the stored groups.
- Code audit r42's streams were read from its `score.json`. They were not recomputed here.
- The three test failures in the full suite (`tests/test_savio_runtime.py`, port binding and `/tmp`) are the sandbox-only
  failures that health check T2 named. They were not rerun outside the sandbox this round.
- `check.py` reads `results/savio/f2d-h27/` (shared, mostly untracked) for D50's pool and groups. A snapshot made with `git
  archive` needs that folder linked in, as the commands below do.

## Reproduce

```bash
git archive dacf1307 | tar -x -C $TMPDIR/r15main && rm -rf $TMPDIR/r15main/results/savio && ln -s $PWD/results/savio $TMPDIR/r15main/results/savio
PYTHONPATH=src python results/h21/consistency-20261224-r14/check.py      # on main (dacf1307): 1 failed, 18 open
(cd $TMPDIR/r15main && PYTHONPATH=src python <this>/results/h21/consistency-20261225-r15/check.py)   # base: 30 failed, 19 open
PYTHONPATH=src python results/h21/consistency-20261225-r15/check.py      # branch: 0 failed, 19 open
git apply --check results/h21/consistency-20261225-r15/proposals.patch   # applies on this branch and on main
git apply results/h21/consistency-20261225-r15/proposals.patch && PYTHONPATH=src python results/h21/consistency-20261225-r15/check.py  # 0 failed, 0 open
git checkout -- dashboard docs/steps/progress.yaml poster docs/mock-paper/main.tex research/research-state.yaml docs/research/experiments/plant-fourth-model/plan.md
python $TMPDIR/mutate.py $TMPDIR/r15mut   # the ten edits above, on a git archive of the branch with results/savio linked
```
