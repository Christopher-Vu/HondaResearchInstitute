# Consistency round 11: do the documents outside the mock paper agree with H28 and review r50?

**No new computation on scores.** Base: 42a78fc0 on branch `lw/20261224-052406-24222`. H28, the locked test of the caption row on five
fresh SimLingo seeds, reads `not_shown`; its order-free lead is post hoc; its ranking explanation was withdrawn (3e91046b). Review r50
carried all of this into the NeurIPS-format mock. This round looked for the statements that were left behind elsewhere.

`check.py` reruns round 10's 34 checks (all pass) and adds 165 of its own: H28 numbers against their result files, and one rule for each
kind of stale statement found here, applied to every checked file. **Now: 0 failed in the three owned files and the facts, 15 open in
files owned by others.** With `proposals.patch` applied (in a scratch copy): 0 open. On the base commit the script fails 19 owned
checks, which cover every owned-file fix below except #5, an added open question.

## A. Mismatches

Line numbers are those of the base commit. "Source" decides the fix.

### Fixed in the files this round owns

| # | File:line | Stale text | Source | Fix |
|---|---|---|---|---|
| 1 | `research/findings.md`:10-11 | "clears B3-behaviour on SimLingo, TF++, UniAD and pooled" | r50 concern 329: the claim holds for the test pools only | "on the SimLingo, TF++ and UniAD test pools and pooled" |
| 2 | `findings.md`:14-15 | "a second set of descriptions gives +0.023 [-0.014, 0.067]", no label | `results/h28/report.md` ("post hoc, locked at be847861"); r50 concern 330 counts it as post hoc check 45 | "(post hoc, plan locked first)" |
| 3 | `findings.md`:16-17 | the group-order check cited to `report.md` with no label | `results/h28/check.md`: "Every new number here is post hoc" | "post hoc, `results/h28/check.md`" |
| 4 | `findings.md`, item 1 | Did not say that H28 does not show a change from the test pool's lead, that it covers SimLingo only, or what happens without PedestriansOnRoad | `report.md`, para. 2; `read-s27-31.json` `without_unit` (+0.022 [-0.033, 0.070]); r50 open item 320 | Two sentences added (now :15-17) |
| 5 | `findings.md`, Open questions | No entry for r50's open items 333 (top-10 caption score on the test pools) and the second caption test | r50, Open items | One bullet (now :343-345) |
| 6 | `docs/STATUS.md`:18 | "Read the final comparison ... and decide what to present", with no word on H28 | `results/h28/report.md` | Adds "H28 did not show the caption lead again on fresh SimLingo seeds" |
| 7 | `STATUS.md`:34 | "with a second set of descriptions", no label | as 2 | "(post hoc, plan locked first)" |
| 8 | `STATUS.md`:35 | "not shown again on fresh drives" | H28 protocol: SimLingo only | "fresh SimLingo drives" |
| 9 | `STATUS.md`:37 | "**Next:** the mock paper (r50), poster and research page carry this." | r50 landed (42a78fc0). 62acaeec changed the poster and research page sources, but the clip title and timeline still lag (P1, P3), and the deploy was not checked | A new Next line that says which parts carry it and which do not |
| 10 | `STATUS.md`:51 | "(review r49, 27 pages; the body ends on page 9)" | r50 build gate: 28 pages | "(review r49)"; the page count is in the Next line |
| 11 | `STATUS.md`:55-56 | "**Next:** check if the caption row's SimLingo level rests on the same unit (concern 320 ...), then review r50 of the mock paper." | r50: 320 answered on H28's pool only; r50 has landed | Says this |
| 12 | `STATUS.md`:83 | "**the post hoc count is 42**" | r49 concern 326 (42 to 44), r50 concern 330 (44 to 45); NeurIPS `main.tex` "The 45 post hoc checks" | "the post hoc count was 42 then (44 after review r49, 45 after r50)" |
| 13 | `docs/research/comparison-table.md`:118 | The fresh-seed pointer names H27 and H27b, not H28 | `results/h28/report.md` | Names H28, gives +0.021 [-0.027, 0.062] beside the test pool's +0.038 [0.006, 0.077], and says the SimLingo column holds for the test pool only |
| 14 | `comparison-table.md`:119 | "it is a strong 'describe what's in view' baseline" | r50 cut "strong baseline" from the NeurIPS mock (Section 4.1) | "strong" removed |

`STATUS.md` also has a short round 11 paragraph and a new "Last updated" line.

### Proposed, not applied (owned by Jerry, review r51 or the fact-check worker)

Exact edits are in `proposals.patch` (`git apply --check` passes on this branch). Line numbers as now.

| # | File:line | Stale text | Source | Proposed text |
|---|---|---|---|---|
| P1 | `dashboard/src/components/research/ThreeModelsClip.tsx`:133 | `title="Only the caption method stays ahead on every model"` | H28; the poster already says "every test pool" (62acaeec) | `title="Only the caption method stays ahead on every test pool"` |
| P2 | `ThreeModelsClip.tsx`:144 | The clip's caption has no word on fresh seeds | r50 concern 329, the same fix in Figure 1 | Append: "On five fresh SimLingo seeds, not plotted, the caption method&apos;s lead is not shown again." |
| P3 | `dashboard/src/app/research/page.tsx`:36 | The timeline ends at 2026-12-23 | H28 read 2026-12-24 (6bbb8252) | New row: `{ date: "2026-12-24", event: "Captions read once on five fresh SimLingo seeds under a locked plan: their lead over behaviour monitoring is not shown again." }` |
| P4 | `docs/steps/progress.yaml`:18, :20 | `done`: "Mock paper reviews 46 to 49"; no H28. `next`: "Mock paper review 50" | r50's report exists; H28 read this week | `done`: new first line "Captions on five fresh SimLingo seeds: lead over behaviour not shown again, +0.021 [-0.027, 0.062]", and "reviews 46 to 50". `next`: "Mock paper review 51" |
| P5 | `poster/poster-v3.html`:1309 | "led behaviour on every test pool, but not clearly on fresh seeds" | H28 is SimLingo only | "led behaviour on every test pool, not clearly on fresh SimLingo seeds" |
| P6 | `research/research-state.yaml`:6 | `F1_caption_beats_behaviour: {status: supported, ...}`, no scope | r50 concern 329; H28 | Adds `note: "on the three test pools; not shown again on fresh SimLingo seeds (H28)"` |
| P7 | `research-state.yaml`:14 | H28 note: "second description round +0.023 [-0.014, 0.067]; order-free +0.106 [0.033, 0.174] is post hoc" | `check.md`, item 2; r50 concern 330 | "second description round +0.023 [-0.014, 0.067], post hoc; order-free +0.106 [0.033, 0.174], also post hoc, and +0.069 [-0.009, 0.131] without Animals" |
| P8 | `docs/research/experiments/plant-fourth-model/plan.md`:8 | "ranks above grouping by behaviour on all three models" | r50 concern 329; H28 | "on the test pools of all three models", and a sentence: on five fresh SimLingo seeds the lead was not shown again (H28) |
| P9 | `docs/mock-paper/main.tex`:54-55 | The 2026-12-07 draft does not say that later results are elsewhere | it predates H27, H27b and H28 | Add to `\date`: "Later results, H27, H27b and H28 among them, are only in the NeurIPS-format mock, docs/mock-paper/neurips/." |
| P10 | `main.tex`:254 | `\paragraph{The caption row ranks above behaviour everywhere.}` | H28 | "...ranks above behaviour in every column." (the next sentence names the six columns) |
| P11 | `main.tex`:261 | "It is a strong baseline that describes what is in view" | as 14 | "strong" removed |
| P12 | `main.tex`:480 | "What this does and does not show" has no H28 | H28 | After "defined by what is placed in view.": "Nor does it show the caption lead again on fresh drives: a later locked test on five fresh SimLingo seeds (H28) reads $+0.021$ $[-0.027, 0.062]$.", with a `% measured:` tag |
| P13 | `main.tex`:546 | Timeline: "Open & Lane T (TransFuser++) closed-loop read" | Lane T was scored 2026-12-09 (`results/closed-loop/holm.json`; findings item 6) | A dated row: "2026-12-09 & Lane T (TransFuser++) scored once: H1 misses the Holm level" |

**What the proposals were checked with (scratch copy, not this branch).** `check.py`: 165 checks, 0 open. `tectonic` builds the old mock: 8
pages, as before; 0 overfull boxes and 0 undefined references; the new sentences were read in the PDF text. `node --test` on each file in
`dashboard/tests/`: 51 passed, 0 failed. Not checked: `tsc` and `eslint` (no `node_modules` on this machine), the page in a browser, the
poster's layout (P5 adds five characters to a 30 px bullet; the PDF and preview need a new export), and the old mock's PDF in the repository,
which would need a rebuild.

**P4 goes public on landing.** The live status site reads `progress.yaml` from `main` about every 10 minutes (round 10, B2), so landing it
changes the public page without a deploy.

## B. Checked and consistent

- **Method count.** Eight rows in the comparison table, `final-read.json`, the research page ("Of the eight methods tested") and both mocks.
  219 tries at the `views-prereg-v1` tag and 325 by 2026-12-14 everywhere outside the NeurIPS mock, which says "at least 325"; its tag calls
  the count "not reconciled", while `VARIANTS.md` (j194) and the synthesis report give 325 after renumbering. Not changed.
- **The one-unit caveat.** Every non-paper statement that PedestriansOnRoad carries m23's fresh levels matches D45
  (`results/h21/unit-reliance/results.json`): STATUS, findings item 8, the poster, the research page, `progress.yaml` and `research-state.yaml`.
  No document says that the unit carries the caption row.
- **H27b.** Round 10's 34 checks still pass.
- **H28 on the research page and poster.** `transfer.json` matches `read-s27-31.json` and the round 2 file; the research page's paragraph and the
  poster's Finding 1 card name SimLingo and give +0.021 [-0.027, 0.062]. The withdrawn ranking explanation appears in no checked file.
- **Experiment reports.** No `docs/research/experiments/*/report.md` exists. Of the protocols and plans that mention captions, only P8 is affected; the
  H28 protocol and second-round plan are locked records.

## C. Stale, left as is

- `docs/mock-paper/main.tex`:506-507, a limitations bullet: "The TransFuser++ lane, the Bench2Drive check (H4) and the second training seed are
  not yet read." Lane T and its H4 were read on 2026-12-09. This is outside this round's topics, so it has no proposed text and no check; the
  fact-check worker should take it.
- `docs/JOURNAL.md`, the H28 entry's title says the lead "is there but smaller". The locked reading is that it is not shown. The journal is
  append-only, so this round's entry says so instead.
- The older dated paragraphs in `docs/STATUS.md` keep their old counts with "then" or "was" (38, 39, 40, 42).
- `explainer/` (dated 2026-12-08), `poster/poster-v2.html` and the dated protocols, as in round 10.

## D. Unverified

- Whether the live research page (failure-axis-status.vercel.app/research) shows commit 62acaeec. It was not opened.
- The test-pool caption lead without PedestriansOnRoad, and a top-10 caption score on the three test pools. The groups are on Savio.
- The +0.038 [0.006, 0.077] test-pool lead is taken from the comparison table; its result files are not on this machine.
- That 325 is the exact count of tries (see B).

## E. Commands

```bash
python results/h21/consistency-20261224-r11/check.py          # round 10: 34, 0 failed; round 11: 165, 0 failed in owned files and facts, 15 open
git archive 42a78fc0 | tar -x -C $TMPDIR/r11-base             # base copy; check.py there: 19 failed in owned files
# scratch copy with the proposals: check.py 165, 0 open; then
tectonic -X compile docs/mock-paper/main.tex --keep-logs --outdir build   # 8 pages, 0 overfull, 0 undefined
node --test dashboard/tests/<each>.test.mjs                   # 51 passed, 0 failed
git apply --check results/h21/consistency-20261224-r11/proposals.patch    # on this branch: applies
PYTHONPATH=src python -m pytest -q                            # 1,419 passed, 51 skipped, 1 xfailed, 3 failed (sandbox)
PYTHONPATH=src python -m pytest -q tests/test_savio_runtime.py::<the 3>   # outside the sandbox: 3 passed
python scripts/check_sealed_imports.py                        # ok: 45 files clean
python scripts/check_configs.py                               # 89 configs, 0 unresolved
```

The three sandbox failures bind a local port or write under `/tmp`, which the agent sandbox blocks. No Python file was changed.
