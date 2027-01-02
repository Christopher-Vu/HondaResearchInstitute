# Consistency round 20: do the numbers that entered the mock paper since round 19 match their sources?

2027-01-01. Six readers followed the printed numbers, intervals, dates and locked words of the Neurips mock paper back to a committed file. They read what was added or changed since round 19
(commit 978fdf5b) in all parts, and the abstract, pages 1 to 9 and Tables 1 to 4 in full. They passed 1,332 claims, a few of which the critics later corrected. They found one claim that differs and one sentence that had lost a condition. The writer of the round found one
more. Two critics then tried to break the result. They corrected the writer's point again and found seven further ones, six in the paper and one in the status page. A last critic read all the fixes and found three more in the paper. **All are fixed. No score, interval or locked word was wrong,** and none changed: H27 `no_conclusion`, H28 `not_shown`,
H29 `replicates`.

The round computes nothing on any drive, so it adds no look at H28's drives (35) and no post hoc check (65). It read stored files, and at most added, subtracted or divided two numbers that a file already holds. It opened no raw
UniAD file and nothing in `gaps/sealed/`. The readers and critics are language models of one family, which also wrote much of the paper.

## What was read

| Part | Passed by the reader | Differ | No source |
|---|---:|---:|---:|
| Abstract, introduction, Section 3 | 83 | 0 | 0 |
| Section 4 with Tables 1 to 4 and Figure 1 | 178 | 0 | 0 |
| Sections 5 and 6, Appendices A to C | 131 | 1 | 0 |
| Appendix D, Appendix E.1 to E.3 | 709 | 0 | 0 |
| Appendix E, the rest, with its long table of questions | 110 | 0 | 0 |
| Appendices F to I and the checklist | 121 | 0 | 0 |
| Total | 1,332 | 1 | 0 |

The readers counted in different ways. One counted every table cell, and another took a whole table row or estimate as one claim. So the total says how much was read and is no score. The readers' lists are not committed.

- **Numbers with the sign †** (D80: a number that stands only in our notes). All 61 are still on a number whose only public source is a Markdown table. The IDs in the table of marked numbers equal the 61 entries of class D in both directions.
- **Repeats.** Every number that the paper prints in two places agrees with itself. "65 post hoc checks" agrees in all places, and "at least 35 looks" is printed once and agrees with its own sum.

## What was wrong and how it was fixed

Most changes in the paper have a source comment with "r20" in it. This table is the full list.

| Where | It said | It says now | Source | Found by |
|---|---|---|---|---|
| Section 6 | Each planner was retrained with one seed | Each planner's tests use one training seed | `docs/prereg-closed-loop.md:132`; `results/closed-loop/freeze-P.md`, `freeze-T.md`: seeds 1 and 2 were trained, seed 1 decides | reader |
| Appendix E, D63 row | The deals' mean lead | The matched deals' mean lead | `results/h21/d63-dealt-units-null/results.json`, `lead.matched` | reader |
| Section 3 | The finalists came from a search that had tried 219 configurations at the plan's tag | They came from a search; the project counted 219 tries at the plan's tag | `docs/prereg-views.md`, Rows; `docs/prereg-fail2drive.md:199`; `docs/research/comparison-table.md:112` | writer, then critic |
| Appendix D | 219 configurations, 216 of them scored ones | When the finalists were frozen the search had made 188 tries. The 219 are 216 scored before the tag, these 188 among them, and the three rows that the plan adds. One of the three, `img-mean`, had been scored on SimLingo already, so 219 counts tries and not different methods | the same; `f2d-dev-simlingo/VARIANTS.md:902` | critic |
| Appendix G.1, table of marked numbers | 219 configurations | 219 tries | `docs/prereg-views.md`, Rows | critic |
| Appendix B | Two of the plan's three rows | Two of the three rows that the plan adds as new tries (the plan lists nine rows) | `docs/prereg-views.md`, Rows | critic |
| Section 4.3 | 54% to 59% of random draws reach behaviour's 0.029 | 54% reach 0.029, 59% reach 0.028 | `results/h21/chance-floor/chance.json`, `null2_max_share` 0.543 and `null2_max_share_rounding_low` 0.586 | critic |
| Section 6 | Captions rank above the infraction log only pooled | They are shown above it only pooled: no interval on UniAD alone is on record | `docs/research/comparison-table.md` | critic |
| Appendix E, one-seed row | No fresh seed is unusual | Neither fresh seed tested (27 and 28) is | `results/h21/per-seed-floor/report.md` | critic |
| Section 4.3 | 12% to 14% of draws reach the infraction log's score | 12% reach its 0.044, 14% reach 0.043 | `chance.json`, `null2_joint_tail` | last critic |
| Appendix C | 53% to 62% of draws reach the caption row's 0.03 on RightConstruction | 53% reach 0.03, 62% reach 0.025 | `chance.json`, `null2_per_unit` | last critic |
| Appendix D, and the timeline in Appendix H | The search reached (timeline: stopped after) at least 325 tries | The project's count reached at least 325 when the search stopped | `docs/research/comparison-table.md:112` | last critic |
| `docs/STATUS.md` | 34 looks at H28's drives | 34, and 35 since D74 | `results/h21/m1-h28-posthoc-chain/ledger.md` | critic |

To keep the main text on nine pages, a few words were cut in Section 6 ("All driving is simulated" is now "Driving is simulated", and "Appendix G lists all limits" is now "Full list: Appendix G").

**What the round teaches.** Six readers passed "54% to 59%" and "219 configurations", because both numbers stand in the sources. What was wrong was the thing counted. Two critics who asked what each number counts found both, and the last critic found the same slip in two more places.

## Second reader

Two critics worked on the fixed text. One had the sentences changed by this round and the claims beside them, 12 in all: 10 held and 2 failed (the 219 tries and the 54% to 59%). The other drew 30 of the claims that the readers had passed: 28 held and
two sentences needed a word. Beside its 12 claims the first critic noted the row on the 219 tries in Appendix G.1, "the plan's three rows" in Appendix B, and the line in the status page. The last critic read every sentence that this round or code audit r58 had changed. The writer of this report opened the source of every point before changing anything. None was refuted.

## Not checked

- The 219 tries one by one. No file lists them. The running totals of the search ledger add up (188, 2, 12, 14 and 3).
- The files behind `docs/research/comparison-table.md`. They are not public, so a match there means that the paper repeats the table.
- The 65 post hoc checks one by one against the printed text, and rows 20 to 35 of the ledger of looks.
- One source comment in the paper keeps an old count ("none of the 64"). It is not printed.
- No study program was run for this round. Code audit r58 (`results/h21/code-audit-20270101-r58.md`) ran those of D80 and D81.

## Checks

The Neurips paper builds with no undefined reference and no overfull line, has 55 pages, and its body ends on page 9.
