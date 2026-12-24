# Consistency round 12: do the documents outside the mock papers agree with code audit r37, D46 and cite audit r38?

**No new computation on scores.** Base: 1b5607cf on branch `lw/20261224-150539-26324`. Since round 11 landed, three results
arrived: code audit r37 (`results/h21/code-audit-20261224-r37.md`), which corrected two printed H28 numbers and found that caption
groups of equal size are ranked by name; D46 (`results/h21/d46-h28-seeds-units/report.md`, post hoc, descriptive), which asks
whether one seed or one unit carries H28's lead; and cite audit r38 (`results/h21/cite-audit-neurips-20261224-r38.md`), which
reads only the NeurIPS mock. H28 stays `not_shown` everywhere.

This round was restarted. The first attempt (10:02 to 10:22 PT) stopped at a usage limit and left its edits uncommitted. Main then
gained fact check f4 (d382fb52, merged 10:04: the side mock now names H28 and Lane T) and the H29 plan (783bd31e). Every saved
edit and number was checked again against its source before it was kept (section B). The saved STATUS edit conflicted with
H29's "Last updated" line and was merged by hand. The saved `proposals.patch` no longer applied, so it was rebuilt on 1b5607cf.

`check.py` reruns round 10's 34 checks (all pass) and runs 287 of its own: each printed r37 and D46 number against its result
file, one rule for each kind of stale statement, applied to every checked file, and exact rows for the lines only an exact text
can catch. **Now: 0 failed in the four owned files and the facts, 14 open in files owned by others.** On the base commit it fails
25 owned checks, one for each owned fix below. With `proposals.patch` applied (scratch copy): 0 open.

## A. Mismatches

### Fixed in the files this round owns

Line numbers are those of this branch after the fix.

| # | File:line | Stale or missing | Source | Fix |
|---|---|---|---|---|
| 1 | `research/findings.md`:20-29 | Item 1 did not have r37's tie note or D46 | r37 summary, `score.json` `r1_ties_reversed` (+0.0156 [-0.0286, 0.0587]); D46 `results.json` | Two sentences for r37 and D46's line, labelled post hoc with the count it raises (45 to 46). Every number recounted from the result files (B) |
| 2 | `findings.md`:356-357 | No open question on the tie order on the test pools | r37: "Its effect on the three test pools is not measured here" | One bullet |
| 3 | `findings.md`:353-355 | "a second caption test on fresh TF++ or UniAD drives would reach past SimLingo", with no word that H29 is that test for TF++ | H29 protocol, locked 783bd31e | Names H29 as locked and not started |
| 4 | `docs/STATUS.md`:46 | "no order of the same groups could add more than 0.09" | r37: 0.2566 - 0.1675 = 0.089 | "0.089" |
| 5 | `STATUS.md`:47-50 | Next line: r50 only, consistency r11 proposes, no word on f4, r37 or D46 | r51 landed; f4 (d382fb52) put H28 in the side mock | Names r50 and r51, f4's side-mock fix, round 12's patch, and that the NeurIPS mock lacks r37's tie note and D46 |
| 6 | `STATUS.md`:58-66 | No paragraph for r37 and D46 | as 1 | One paragraph: both corrections, the tie order, D46's finding, the secondary-pool `replicates`, the count (45 after r51; 46 with D46) |
| 7 | `docs/research/comparison-table.md`:107-108 | "Caption's lead is spread across types on TF++ and SimLingo", with no pool | D46: on H28's fresh seeds one unit, CustomObstacles, carries the lead | Scoped to the test pools; points to the caveat |
| 8 | `comparison-table.md`:122-127 | The H28 caveat did not say what carries the fresh lead, or that ties are broken by name | D46 `q3_units`; `read-s27-31.json` `without_unit` (-0.010 [-0.068, 0.043]); r37 | Two caveat sentences, with D46 labelled post hoc |
| 9 | `docs/WHAT_BROKE.md`:31-34 | The rounding entry did not say where the rounded inputs come from | `results/h28/check.json` stores `best_order` 0.257 and `as_ranked` 0.167, rounded; round 11's `check.py`:96 subtracted them | Four lines; round 12's check takes the unrounded points from r37's `score.json` |

`STATUS.md` also has a new "Last updated" line that keeps H29's.

### Proposed, not applied (owned by Jerry or the side mock's fact check)

Exact edits are in `proposals.patch` (`git apply --check` passes on this branch). It replaces round 11's patch. Line numbers as now.

| # | File:line | Stale text | Source | Proposed text | Since |
|---|---|---|---|---|---|
| P1 | `dashboard/src/components/research/ThreeModelsClip.tsx`:133 | `title="Only the caption method stays ahead on every model"` | H28; f4 R4 | `"...stays ahead on every model's test pool"` | r11 P1 |
| P2 | `ThreeModelsClip.tsx`:144 | The caption has no word on fresh seeds | H28; f4 R4 | Appends "On five fresh SimLingo seeds, not plotted, the caption method&apos;s lead is not shown again." | r11 P2 |
| P3 | `dashboard/src/app/research/page.tsx`:36 | The timeline ends at 2026-12-23 | H28 read 2026-12-24 (6bbb8252); f4 R7 | Row: "Captions read once on five fresh SimLingo seeds under a locked plan: the lead over behaviour monitoring is not shown again." | r11 P3 |
| P4 | `docs/steps/progress.yaml`:18-20 | `done`: "reviews 46 to 49", no H28; `next`: "Mock paper review 50" | reviews r50 and r51 have reports; H28 read this week | `done`: an H28 line and "reviews 46 to 51"; `next`: "Mock paper review 52" | r11 P4, now to r51 |
| P5 | `poster/poster-v3.html`:1309 | "but not clearly on fresh seeds" | H28 is SimLingo only | "not clearly on fresh SimLingo seeds" | r11 P5 |
| P6 | `research/research-state.yaml`:6 | F1 has no scope | H28 | `note: "on the three test pools; not shown again on fresh SimLingo seeds (H28)"` | r11 P6 |
| P7 | `research-state.yaml`:14 | H28 note: second round unlabelled, no Animals caveat, no D46, no tie order | `check.md`; D46; r37 | The note labels both post hoc readings, adds +0.069 [-0.009, 0.131] without Animals, D46's unit (-0.010 without it) and r37's +0.016 [-0.029, 0.059] | r11 P7, extended |
| P8 | `research-state.yaml`:3 | "latest review: r50" | `results/h21/review-20261224-r51.md` | "r51" | new |
| P9 | `docs/research/experiments/plant-fourth-model/plan.md`:8 | "on all three models" | H28 | "on the test pools of all three models", plus one H28 sentence | r11 P8 |
| P10 | `docs/mock-paper/main.tex`:277 | "It is a strong baseline" | r50 cut "strong" from the NeurIPS mock | "strong" removed | r11 P11 |

**Two texts for the same lines, now one.** Fact check f4 proposed its own text for P1 to P3 (its R4 and R7). Round 11 had
"every test pool" and "their lead"; this patch takes f4's wording, "every model's test pool" and "the lead", so Jerry sees one
version. The poster says "every test pool" (62acaeec); both are true.

**Closed by fact check f4, dropped from the patch.** r11's P9 (a pointer in the side mock's date line to the NeurIPS mock), P10
("everywhere"), P12 (an H28 sentence) and P13 (the Lane T timeline row). f4 rewrote the date line and added H28 to Sections 3 and 6
and the timeline, so P9's pointer no longer has a place and its check row is removed.

**What the proposals were checked with (scratch copy of 1b5607cf, not this branch).** `check.py`: 287 checks, 0 open. `node --test`
on each file in `dashboard/tests/`: 51 passed, 0 failed. `tectonic` builds the side mock: 9 pages, as after f4; 0 undefined
references, 0 overfull boxes. Not checked: `tsc` and `eslint` (no `node_modules`), the pages in a browser, and the poster's layout
(P5 adds 5 characters to a 30 px bullet; the PDF and preview need a new export).

**P4 goes public on landing.** The live status site reads `progress.yaml` from `main` about every 10 minutes (round 10, B2).

## B. Checked and consistent

- **The saved edits, checked again.** Every number in the restored lines equals its source at the printed precision (measured
  here): r37 `score.json` gives B3-behaviour on 27 to 29 as 0.149455 and the gain as 0.256592 - 0.167498 = 0.0891. The reversed ties
  give +0.0156 [-0.0286, 0.0587], +0.0474 [-0.0654, 0.1166] and +0.0449 [0.0055, 0.0965], so each pool keeps its locked word under
  H28's rule. D46 `results.json`: one seed left out moves the lead by -0.0165 to +0.0056, and all five intervals include 0.
  CustomObstacles is the carrier on P5, P3 and P2. Its P5 share is +0.0270 of +0.0208, and the lead without it is -0.0095, equal to
  `read-s27-31.json`'s locked secondary. The caption ratio is 2.437, and 2.364 without PedestriansOnRoad. The lowest caption ratio
  with one unit left out is 1.929 (P2, without CustomObstacles). With the five-seed groups and units, seeds 30 + 31 give +0.0029
  [-0.0325, 0.0468]. The D46 gate's largest difference is 0.0 on all four pools.
- **The post hoc count.** The NeurIPS mock prints 45 in all four places that give the count of post hoc checks, and it does not name D46. Review r51 added a
  post hoc top-10 reading for H27b but did not change the count. So D46 would make it 46, as its report says.
- **0.150 and 0.090 elsewhere.** A search of every tracked text file outside the mock papers, `docs/paper/` and `results/` found no
  H28 0.150 or 0.090 left. Hits in `docs/JOURNAL.md`, `docs/research/dev-report.md`, `VARIANTS.md` and the comparison table are other
  quantities: for example m23's 0.150 on the SimLingo test pool, and H27's report, whose 0.150 D27 already logged.
- **"replicates", "beats", "leads", "every model".** Outside the proposals, every hit is right. The research page's headline is
  about UniAD's test pool. Its intro and its Transfer card say the lead is not shown again on fresh SimLingo seeds. "Not on every
  model" is about `query-mean`. `docs/prereg-views.md`:27 is a locked record. The only `replicates` about seeds 30 + 31 outside the
  mocks and `results/` are in `findings.md` and `STATUS.md`, and both call it a secondary pool with its own groups.
- **Cite audit r38.** Its four proposals (R1 to R4) are for review round 52 in the NeurIPS mock. Its finding 3, that H28 sent the
  prompts through a command-line client that adds a system line, is about text outside this round's files. No owned document says
  "prompts and model unchanged". No owned line changes.
- **H29.** Untouched. Only the findings open question now names its protocol.

## C. Stale, left as is

- `docs/steps/progress.yaml`'s week block also lacks H29, which is locked and waiting. That is for the H29 owner.
- The NeurIPS mock does not yet have r37's tie note or D46 (review r52's call; `STATUS.md` says so).
- `docs/JOURNAL.md`: the H28 entry's title says the lead "is there but smaller" (round 11, C). The journal is append-only.
- Older dated paragraphs in `STATUS.md` keep their counts with "then" or "was", as in round 11.

## D. Unverified

- Whether the tie order moves the caption row on the three test pools. Their groups are on Savio.
- The +0.038 [0.006, 0.077] test-pool lead is taken from the comparison table; its result files are not on this machine.
- Whether the live research page shows 62acaeec. It was not opened.

## E. Commands

```bash
git apply --3way ~/autoresearch-local/wip/20261224-100237-22378/tracked.patch     # 3 files clean, STATUS.md merged by hand
cp ~/autoresearch-local/wip/20261224-100237-22378/consistency-20261224-r12/* results/h21/consistency-20261224-r12/
python results/h21/consistency-20261224-r12/check.py        # round 10: 34, 0 failed; round 12: 287, 0 failed in owned files and facts, 14 open
git archive 1b5607cf | tar -x -C $TMPDIR/r12-base           # check.py there: 25 failed in owned files
git archive HEAD | tar -x -C $TMPDIR/r12-after; git apply proposals.patch   # check.py there: 287, 0 open
node --test dashboard/tests/<each>.test.mjs                  # 51 passed, 0 failed (with the proposals)
tectonic -X compile docs/mock-paper/main.tex --keep-logs     # 9 pages, 0 undefined, 0 overfull (with the proposals)
git apply --check results/h21/consistency-20261224-r12/proposals.patch    # on this branch: applies
python scripts/check_sealed_imports.py                       # ok: 45 files clean
python scripts/check_configs.py                              # 89 configs, 0 unresolved
PYTHONPATH=src python -m pytest -q                           # every file passes except 3 tests in test_savio_runtime.py (sandbox)
```

The three failures write under `/tmp` or bind a local port, which the agent sandbox blocks (`mkdtemp failed ... Operation not
permitted`); round 11 saw the same three pass outside the sandbox. This round changed no Python file that a test covers.
