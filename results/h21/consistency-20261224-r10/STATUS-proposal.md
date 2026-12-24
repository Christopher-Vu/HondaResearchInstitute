# Status

One page: where the project is, what waits on a person, what is next. **Rewrite it when the answer changes; do not add
dated entries.** What each session did goes in `docs/JOURNAL.md`. Older dated entries are in `docs/status-history.md`.

Last updated: 2026-12-24 PT (H27b read and checked; mock paper at review r48)

## Position

| Question | Answer | Source |
|---|---|---|
| Which way of grouping failures beats logged behaviour on the blind model (UniAD)? | Frame captions, +0.048 [0.010, 0.114], and the infraction log by a small margin, +0.015 [0.002, 0.042]. No activation method. Captions read what is in view, and Fail2Drive's failure types are visible objects, so this favours them. | `docs/research/comparison-table.md` |
| Did the search finalists hold on UniAD? | No. m23 and m40 score below random groups (post hoc). Unsearched rows fell too, so the cause is open. | `research/findings.md`, item 2 |
| Does m23 keep its level on fresh SimLingo seeds? | Two locked tests. Seeds 27 + 28 (H27): 1.27 times random groups, `no_conclusion`. Seeds 30 + 31 (H27b): 2.18 [1.14, 2.30], `high`; one failure type carries it, and without that type it is 1.21 (post hoc). m23 is not shown to beat behaviour on either. Neither test covers other models or whether the search inflated m23. | `results/h27/report.md`, `results/h27b/report.md` |
| Does retraining on the found failures help? | Not shown. PlanT 2.0: +1.0 points [-4.1, 8.0]. TF++: +7.7 [0.0, 16.3], p 0.027 where 0.025 was needed, and generic data gained about as much. | `results/closed-loop/holm.json`, `score-P.json`, `score-T.json` |

The method search on H21b is stopped and m23 is frozen (Jerry, 2026-12-14). The sealed-gap test of `PRD.md` §13.1 has not
been run.

## Needs a person

- **Chris:** read the final comparison and decide what to present; confirm the pooled-caption reading of 2026-11-22.
- **Chris:** closed loop round 2 has been paused since 2026-12-15, before any round-2 test read (`docs/research/experiments/closed-loop-r2/VARIANTS.md`).
- **Chris:** copy three caption and behaviour files from `hri-tfpp` for the test-pool crash-type check
  (`results/h21/failure-type-null-testpool/report.md`).
- **Chris or Jerry:** `ssh savio` (PIN and code, then exit) about every 12 hours while a job needs watching.
- **Chris and Jerry:** write `docs/paper/`. Agents do not edit it.

## Next

- Review r49 of the mock paper (`docs/mock-paper/neurips/`).
- Nothing of Jerry's side is driving on Savio.

## Compute

`ic_cdss170fall` ends 2027-01-30. 165,027 of 200,000 SU were used program-wide on 2026-12-23, before H27b, which cost about
800 SU (estimate). GPU profiles are in `configs/cluster/savio.yaml`.
