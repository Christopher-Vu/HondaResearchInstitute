# Consistency round 19: do the mock paper's printed numbers match their sources?

2026-12-28. Seven readers each took one part of the texts and followed the printed numbers, dates and claims back to a committed file.
An eighth reader then opened the source of every reported problem and tried to refute it. The readers reported 40 problems, of which one
was reported twice. **All 39 distinct problems held up, and all are fixed.** No headline, conclusion or locked word changed: H27
`no_conclusion`, H28 `not_shown`, H29 `replicates`.

This round computes no new number on H28's or H29's pool, so it adds no look. It read stored files, and at most subtracted or divided
two numbers that a file already holds. It opened no raw UniAD file and nothing in `gaps/sealed/`. Earlier rounds used a check program,
and round 18's grew to 2,629 lines and never landed, so this round reads by hand instead.

## What was read

| Part | Claims followed (the readers' own counts, some estimated) | Problems |
|---|---:|---:|
| Neurips paper, abstract to methods | 98 | 5 |
| Neurips paper, results and limits | 185 | 4 |
| Appendix, tables | 430 | 3 |
| Appendix, fresh seeds | 430 | 2 |
| Appendix, the rest and the checklist | 390 | 5 |
| Timeline and figures | 240 | 6 |
| Side draft, findings, status, research page, poster | 640 | 15 |
| Total | 2,413 | 40 |

## What was wrong and how it was fixed

None of the 39 is a wrong score. Most are words around a number that say more, or something else, than the file does. Each change in the
Neurips paper has a source comment that starts with "consistency r19".

**Neurips paper** (`docs/mock-paper/neurips/main.tex`)

| Where | It said | It says now | Source |
|---|---|---|---|
| Section 3 | The UniAD dev screen was driven to test the read pipeline | The screen was driven; a test of the pipeline on it showed two of its units, and the record does not settle whether they were seen before the tag | `configs/rollout/f2d-screen-uniad.yaml`; commits 56a42ed3, dac5035c |
| Section 3, Appendix A, Timeline | The interim UniAD read had 869 routes | 872 routes, 869 of them scored | `docs/JOURNAL.md`, 2026-11-22; `docs/research/comparison-table.md:64` |
| Section 3 | 219 configurations had been scored at the plan's tag | 216 scored, and the plan's three rows, two of them not new on SimLingo (Appendix B) | `docs/prereg-views.md`, Rows; `docs/STATUS.md`, 2026-11-19 |
| Table of rows | Every window mean uses 50 frames | 12.5 s; SimLingo's `img-mean` uses 25 saved frames (Appendix E) | `f2d-views-caption/score_simlingo.sh`; `f2d-unpooled/protocol.md` |
| Section 3 | SimLingo's floor is 0.062 | The floor of SimLingo's test pool is 0.062; its other pools have their own | `results/h21/chance-floor/report.md`, B; `results/h27/report.md` |
| Section 4.2, Appendix E | One interval method puts m23's gap above 0 and one does not | One of three does; the third interval is printed | `results/h21/h27-three-seed-bca/report.md`, R3 |
| Section 5, Appendix F | The plan's wording for a tie, with one phrase changed and not said | Appendix F gives the changed phrase | `docs/prereg-closed-loop.md`, section 8 |
| Appendix A | m23's only lead on SimLingo | Its only lead on SimLingo's test pool | `results/h27b/read-s28-30a5k.json`; `results/h21/rescore-final/h21b-check/score-seed0.json` |
| Appendix D | The candidates are every grouping on disk | Except the refits of a robustness check | `results/h21/selection-inflation/protocol.md` |
| Appendix E | m23's "in-sample" 2.11 | "Dev-pool" 2.11; the quoted locked sentence keeps its words | `results/h21/freeze-provenance.md` |
| Appendix E | Six two-seed pools read | Six fresh ones; three more are dev pools | `results/h21/unit-reliance/results.json` |
| Appendix E | H28's plan had three words | Four; `untested` did not apply | `h28-fresh-captions/protocol.md` |
| Appendix E | D60's margin gap is below 0 on H27 | On H27's two seeds | `results/h21/d60-margin-d-interval/report.md` |
| Appendix G | Behaviour's gap to UniAD's floor is within rounding | Larger than rounding, small beside the spread of random draws; the floor report had the same slip | `results/h21/chance-floor/chance.json` |
| Appendix G | H25 was the first method above behaviour (two problems) | Above an older baseline that also read exact distances; on its second planned pool it was below it | `h25-caption-cluster/protocol.md`; `h24-error-aware-grouping/protocol.md` |
| Appendix G | No power check used a planner's own outcomes | Two did, after both lanes were read, for a second round on TF++ that is paused with development results only | `results/closed-loop/r2/power-early.md`; `closed-loop-r2/VARIANTS.md` |
| Appendix G | Nothing about the plan's H5 | Only A1 against A0 is reported; the all-routes drives never ran, and the reproduction rate is recorded in part only | `docs/prereg-closed-loop.md`, section 1; `docs/JOURNAL.md`, 2026-12-10 |
| Appendix G, checklist | The list of uncorrected intervals left out H27's | H27's are named | `results/h27/read.json` |
| Checklist | Retention comes from the figure script | The script gives the ratios; retention is their quotient | `docs/mock-paper/figures/make_figures.py` |
| Checklist | Prompts, settings and scenario specs are in the two plans | The files that hold them, and that the caption arm's specs are not public | `docs/prereg-views.md`; `results/closed-loop/README.md` |
| Checklist | UniAD's captions cost $1.93 (reported twice) | About $6.30 at the interim read (552 descriptions and the grouping runs) and $1.93 for the final read's 285 new descriptions; its grouping runs have no recorded cost | `docs/JOURNAL.md`, 2026-11-22; `docs/research/comparison-table.md:21` |
| Checklist | 17,800 SU for UniAD's first arrays | For all UniAD jobs by that date | `docs/WHAT_BROKE.md`, 2026-11-18 |
| Checklist | Fail2Drive is MIT | And its rule that nothing in it is used for training, with the two audits | `docs/step0-trackA-findings.md`, A2 |

**Other texts**

- **Side draft** (`docs/mock-paper/main.tex`), nine places: how the tree is cut, which frames the captions read, what behaviour and the infraction log read, what a fleet
  logs, two scores at the bar and not three, 53% to 62% of random draws and not 62%, and that the interim lead came mostly from one cluster. The 869 and 219 fixes are there too.
- **Findings** (`research/findings.md`), two places: the finalists were frozen on scores from SimLingo's test pool and dev seed 24, not on seed 24 alone.
- **Research page:** the plan was tagged before any UniAD test-pool outcome; the tree is cut until ten groups are listed; two scores sit at the bar; the caption method
  is ahead on every model's test pool, not on "every model", because H28 did not show it on fresh SimLingo drives.
- **Poster v3:** UniAD's test pool was blind, not UniAD. The PDF and the preview were made again; the rest of the picture is the same to the pixel.
- **Status:** the paper has 36 pages, not 34.

## What could not be traced

- **Three routes of the interim UniAD read.** 872 had a valid drive and 869 were scored. By the scoring code, a route with a valid drive is left out only when the simulator skipped its scenario
  (`route_outcome` in `adapters/simlingo/sweep_local.py`, `outcomes_by_route` in `src/harness/efficacy.py`). That is read from the code; no committed file names the three. The final read's 1,198 is the same kind of count as
  872, so its scored number is not recorded either.
- **When the UniAD dev screen's two units were first seen.** The commits that show them are minutes after the tag. Some of its coverage was already in the status page the day before.
- **That methods never see the scenario name.** The code agrees: the cache holds no such field and its rows are in a hashed order, and the caption row gets hashed names. No stored
  check tests it.
- **A reproduction rate per target (H5).** The plan defines it as the released model's failure rate on the development scenarios against the same roads without the hazard. Committed files give the failure rate for all targets together
  (132 of 288 for PlanT, 174 of 288 for TF++) and for one TF++ target (82%). They give none for the other targets, and no drives without the hazard.
- **Facts that live only on web pages:** release dates, what PlanT 2.0 reads, and the licence pages of the assets.
- **Some cells of Figure 1.** Their last committed source is the comparison table, not a scorer's output file.

## What was refuted

Nothing was refuted in full. Two problems are of low weight: the poster's word "blind" and the page count in a dated status paragraph. Both were still worth one line each.

## Second reader

Added 2026-12-28, after the fixes. Two more readers opened the sources of the changed sentences again, and a third looked for the missing part of H5. They reported 18 points, some of them twice. This
section's author tried to refute each one. All 18 held at least in part. Most were caveats that a fix had dropped or worded too strongly. The table and the list above carry the corrected wording. No score, interval or
locked word changed, and nothing was run.

- **One point held only in part.** "No reproduction rate per target is recorded" is true of the rate as the plan defines it, but it hid the failure rates that are recorded. The limits now give both.
- **Cost of UniAD's captions.** $6.30 covers descriptions and grouping runs, and $1.93 covers descriptions only. The checklist now says so.
- **Power checks.** There were two later ones. The limits also say that the second round is paused, that no version was trained for its comparison, and that no fine-tuned model drove its test routes.
- **UniAD's dev screen.** Section 3 again says that its two units may have been seen before the tag. The first fix had dropped that. The side draft says the same.
- **872, 869 and 1,198.** Section 3 and Appendix A now say which of these count drives and which count scores.
- **The plan's three rows.** On SimLingo `img-mean` was one of the 216 already scored (0.121). `query-mean` nearly repeats another (0.157 against 0.158), which the readers had only mentioned. Section 3 no longer calls the rows new,
  and Appendix B explains.
- **Behaviour's features.** Both tables of rows left out how long the route lasted, which the code reads (`kinematics()` in `b3_behaviour.py`).
- **Names.** Appendix E now says what H5 is.
- **Floors.** Section 3 now says that no other model or unit set of the test pools has a floor. The fix had named only TF++ and the pooled units.
- **Side draft.** Section 1 now says that the plan counts the three signals as a fleet's logs, and that the infraction counts are the simulator's.
- **Journal and status.** The lines on H5, the power checks, the caption method's first trial, the finalist's other leads, the three routes and the cost are corrected.
- **Found beside the round.** `explainer/facts.md` still said that 869 routes were driven.

Left as they are: `docs/research/comparison-table.md` and `docs/paper/` give 869, which is right as a count of scored routes. `results/h21/freeze-provenance.md` proposes a sentence ("frozen on seed 24's scores alone") that its own
verdict contradicts. It is a dated proposal, and the texts that had used it were corrected in the round.

## Checks

The Neurips paper builds with no undefined reference and no overfull line, has 36 pages, and its body ends at the foot of page 9. The side draft has 9 pages. The dashboard's own
54 tests pass. The dashboard was not type-checked or built, because its packages are not installed here; its changes are to words only.
