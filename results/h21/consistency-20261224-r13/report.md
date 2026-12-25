# Consistency round 13: do the documents outside the mock papers agree with review r52's post hoc count and with D48?

**No new computation on scores.** Base: 16ef150a (main, after cite audit r39) on branch `lw/20261224-200624-32287`. Round 12
landed in 0584d7f5 (15:23 PT). Review r52 had landed ten minutes before it (8900edac, journal f84cae26) and put the post hoc D46
into the NeurIPS mock, so the mock's count of post hoc checks went from 45 to 46 while round 12's texts still said "D46 would make
it 46". D48 (post hoc, descriptive, `results/h21/d48-h28-metric-interval/report.md`) landed in bfbcc4ed. After round 12 was
briefed, three more results landed: code audit r38 (b0a4571e), D47 (post hoc, descriptive, 3526178a) and cite audit r39
(16ef150a). H28 stays `not_shown` everywhere, and H29 is only quoted.

This round was restarted. The first attempt (15:24 to 15:32 PT) left an uncommitted patch to `research/findings.md` and
`docs/STATUS.md` and a draft `check.py`. Both were copied in and checked again before anything was kept:

- The patch applied cleanly on 16ef150a. Every D48 number in it equals `results.json` (the check's NUMBERS rows), and every
  D48 claim matches the report's Answers 1 to 4 and sections 2 and 3 (read here).
- Changed after checking. (1) It said review r52 and D48 "have landed on main (bfbcc4ed)"; r52 landed in f84cae26, so each now
  has its own commit. (2) It said D48 "would raise the count of post hoc checks from 46 to 47". D47, also post hoc and also not
  in the mock, landed after the draft was written. If both go in, the count is 48, so the texts now say each would add one.
  (3) The times were 15:45 PT; they are now 20:30 PT.
- The draft check's WHAT_BROKE row looked for "in the same merge". That is not what happened: r52 and round 12 landed in
  different commits, ten minutes apart. The row now looks for the entry this round wrote.

## The check

`check.py` reruns round 10's 34 checks (all pass) and runs 382 of its own: round 12's rows, with these changes.

1. **The post hoc count is read from the mock at run time.** It is the one number N in "N post hoc checks" in the visible
   text of `docs/mock-paper/neurips/main.tex` (comments dropped). Today N is 46. A FACT row fails if the mock gives more than
   one count. Every present-tense count ("post hoc count is N", "counts N post hoc checks", "count of post hoc checks is N")
   in a checked file must equal it, and STATUS.md and findings.md must each state it. Round 12's row that wanted the
   exact phrase "still counts N post hoc checks after review rNN" is dropped.
2. **One rule set for each tracked post hoc check (D46, D47, D48).** Every sentence that names it says post hoc. If the mock
   names it, no sentence still says it is pending ("would raise" or "not yet in the mock"). If the mock does not name it,
   any "from X to Y" in a sentence that names it starts at the mock's count and adds the number of pending checks that the
   sentence names. When review r53 adds D48, the rules switch by themselves. For D48 the post hoc rule also covers
   `docs/WHAT_BROKE.md`. Older WHAT_BROKE entries name D46 and D47 without it, and the log is not rewritten.
3. **D48's numbers and facts.** Each printed D48 number must equal `results.json`. Seven FACT rows check the claims
   again there: the gate passed on every pool; on P5 the locked metric gives `not_shown` under every method, tie order and
   bootstrap seed; only top-10 is above 0 on P5; P5's top-10 lead is H28's order-free cell; on P2 with reversed ties only BCa
   and two-stage clusters include 0; on P3 the word differs only under pair-and-seed clusters.
4. **STATUS.md's Next paragraph**, read sentence by sentence, must name the latest review (r52, from the newest
   `results/h21/review-*-r*.md`) as landed. It must also name D48 as landed and give the mock's count.

The rules were tested with eight made-up sentences (for example "D48 would raise ... from 45 to 46" must fail and "D47 and D48
would raise ... from 46 to 48" must pass). All eight gave the expected result.

**Base 16ef150a: 20 failed in owned files and facts, 15 open in proposed files. Now: 0 failed, 15 open. With
`proposals.patch` applied (in the working tree, then reverted): 0 open.** All FACT rows pass on both. Round 12's own check on
this branch fails one row, the exact phrase in item 1 above. Round 13 replaces that row.

## A. Fixed in the files this round owns

Line numbers are those of this branch.

| # | File:line | Stale or missing | Source | Fix |
|---|---|---|---|---|
| 1 | `research/findings.md`:23-24 | "D46, which would raise the mock paper's count of post hoc checks from 45 to 46" | mock: "The 46 post hoc checks" (`main.tex`:1126), D46 printed (:1729-1731) | "review r52 put it in the NeurIPS mock paper, whose post hoc count is 46" |
| 2 | `research/findings.md`:30-37 | No D48 line | D48 report, proposed line and Answers 1, 2 | D48's line, labelled post hoc and descriptive, "not yet in the NeurIPS mock paper, where it would add one to the 46 post hoc checks" |
| 3 | `research/findings.md`:360-362 | The metric question had no answer on H28's pool | D48 Answer 1 | "on H28's pool it does (D48, post hoc: only top-10 puts the lead above 0)" |
| 4 | `docs/STATUS.md`:47-55 | Next: "review r52 can add them"; no D48; count 45 | r52 report, f84cae26; bfbcc4ed; mock count | r52 (f84cae26) and D48 (bfbcc4ed) landed; count 46; D48 and D47 are not yet in the mock, and each would add one |
| 5 | `docs/STATUS.md`:59 | "The post hoc count is 45 (review r50)" in the present tense | r50 history | "was 45 then" |
| 6 | `docs/STATUS.md`:69-70 | "The NeurIPS mock still counts 45 ... and D46 would make it 46" | mock count | "counted 45 ... after review r51; review r52 added D46, the 46th" |
| 7 | `docs/STATUS.md`:73-79 | No D48 paragraph | D48 report | D48 paragraph, post hoc and descriptive, with its four numbers |
| 8 | `docs/research/comparison-table.md`:128-131 | No word that every cell uses one metric, which matters for H28 | D48 sections 1, 4 | Caveat: on H28's pool, post hoc, the lead is above 0 only at top-10; the test pools are unscored at other metrics |
| 9 | `docs/WHAT_BROKE.md`:11-19 | Not logged: round 12's check failed on main right after it landed | measured below | New entry |

Measured for row 9: round 12's `check.py` run on a snapshot of its branch tip (0584d7f5^2) gives 0 failed. Run on a snapshot of
the merge (0584d7f5), it gives 4 failed.

## B. Proposals for files others own (`proposals.patch`, not applied)

The patch replaces round 12's. It applies with `git apply --check` on this branch. Those seven files are the same on main
(16ef150a), so it applies there too. It holds round 12's nine hunks; three of them have new text.

| # | File | Change | Since round 12 |
|---|---|---|---|
| P1 | `dashboard/src/components/research/ThreeModelsClip.tsx` | Clip title "...on every model's test pool"; caption says the fresh SimLingo seeds are not plotted and the lead is not shown again | same |
| P2 | `dashboard/src/app/research/page.tsx` | Timeline row for 2026-12-24 (H28's read) | same |
| P3 | `poster/poster-v3.html` | Last bullet names SimLingo: "not clearly on fresh SimLingo seeds" | same |
| P4 | `docs/steps/progress.yaml` | week.done gains H28 and "reviews 46 to 52"; week.next "Mock paper review 53" | was 51 and 52 |
| P5 | `research/research-state.yaml` | latest review r52; F1 scoped to the test pools; H28's note gains the Animals caveat, D46, the tie order and D48 (post hoc) | r52 and D48 new |
| P6 | `docs/research/experiments/plant-fourth-model/plan.md` | "on the test pools of all three models", plus one H28 sentence | same |
| P7 | `docs/mock-paper/main.tex` (side mock) | Drop "strong" from "a strong baseline" | same. Review r53 owns `docs/mock-paper/` this round, so it decides |

With the patch applied in a scratch copy, the side mock builds with tectonic: 9 pages, no undefined reference, no overfull box
(measured). The dashboard tests were not run: this clone has no `node_modules`, and installing them needs the network. P1 and P2
change only strings.

## C. Not carried, and why

- **D47's findings line.** Its report proposes one, but gate check G3 failed as written, and the report leaves keeping it to
  the reviewer. STATUS.md names D47 as landed and not in the mock; findings.md does not carry it until a reviewer keeps it.
- **Code audit r38's proposals** are for D46's report, which this round does not own. r38 proposes no change to D46's findings
  line ("its '-0.016' is under the scorer's reading", r38 Proposals), so the line stays.
- **Review r53 may add D48 (and D47) to the mock in parallel.** Then the mock's count moves, and the "not yet in the mock" lines
  here become stale. The check will then fail them. Rerun it after both branches have merged.
- Whether the live research page carries any of this was not checked.

## Reproduce

```bash
PYTHONPATH=src /opt/miniconda3/bin/python results/h21/consistency-20261224-r12/check.py   # base: 4 failed; branch: 1 (replaced row)
PYTHONPATH=src /opt/miniconda3/bin/python results/h21/consistency-20261224-r13/check.py   # branch: 0 failed, 15 open
git apply --check results/h21/consistency-20261224-r13/proposals.patch
```
