# Consistency pass: `research/findings.md` against the 2026-12-14/15 results (task O2)

**No new computation.** This pass read each source report named below and the matching `research/findings.md`
sentence, and fixed findings where it said more than its source. Every number quoted here is copied from the cited
file. Nothing was scored, refit or selected. `docs/mock-paper/`, `docs/paper/`, `docs/STATUS.md` and `dashboard/` were
not edited.

## What was checked, and what changed in findings

| Result | Source | What findings said | Verdict | Change |
|---|---|---|---|---|
| D19, H27 selection inflation | `results/h21/h27-selection-inflation/report.md` | folds +0.012, −0.025, +0.006 over 9 groupings; "m23 wins no fold and m15-source wins all three" | numbers match; the "no fold" clause is true only on the prereg primary units. On the reports' three units m23 wins all three folds (+0.019, −0.012, +0.013) | scope added: "on the prereg primary units", plus the reports'-units folds |
| D21, decomposition | `results/h21/h27-m15-vs-m23/report.md` | "m15-source leads m23 by 0.027", delay +0.034, dropped +0.010, route-L8 −0.017, PedestriansOnRoad 55% | numbers match. "Leads" is stated as a fact, but D21 has no interval and D23 finds the lead not shown | marked "superseded in part 2026-12-15: a point estimate only"; text kept |
| D23, pair-bootstrap interval | `results/h21/h27-m15-vs-m23-ci/report.md` | lead +0.027 [−0.012, +0.056] not shown; delay +0.034 [+0.014, +0.059] shown | numbers and labels match. Findings did not say that the axes were held fixed | scope added: "with the stored axes held fixed", and "covers route resampling only, not refitting" (D23's own Limits) |
| D25, refit interval | `results/h21/h27-m15-vs-m23-refit/report.md` | nothing | correct to leave out. Its locked answer is "not clear" (route-L8's upper bound is −0.0002 on one bootstrap seed and 0.000 on the other), and its protocol (rule 5) says findings is not touched unless the answer is clear. Its lead label ("not shown", +0.027 [−0.103, +0.045]) agrees with D23, so the D23 sentence does not overstate | none |
| D20, crash-type null | `results/h21/failure-type-null/report.md` | nothing from D20's reading | correct to leave out (m23 "mixed"; the protocol allows a sentence only for "type-explained" or "beyond type") | none for D20's reading. Its raw-lead interval is now cited once as a qualifier (see the row on m23's dev lead) |
| D22, crash-type null by pair | `results/h21/failure-type-null-pairs/report.md` | nothing | correct to leave out (m23 "no reading"; same protocol rule) | none |
| D26, pair-collapsed rescore | `results/h21/pair-collapsed-rescore/report.md` | nothing | correct to leave out (locked reading "no clear answer"; the protocol allows a sentence only if clear) | none |
| m23's dev lead over B3-behaviour | pair-influence bullet; D20 raw lead | "m23's lead over B3-behaviour is carried by a few pairs" | the lead meant is the six prereg units' point lead (0.190 against 0.133). Its pair-bootstrap interval, +0.057 [−0.004, +0.135], already includes 0 (D20 raw; D22 reports the same raw interval). Read alone, the sentence implied a shown lead | qualifier added with the interval; the few-pair reading itself is unchanged |
| m23's excess over chance | best-of-N bullet; D22 | "no size-matched random relabelling reaches its 0.288 (0 of 20,000)" | consistent with D22: at unit weight m23 is above every chance range on the fixed pool. D22's "not shown" concerns the excess across resampled pairs, which findings never claims | none |
| Method-search synthesis | `results/h21/method-search-synthesis-20261214/report.md`, `tally.txt` | "all pool a new source with m23's L8 axes"; "None has a point estimate above m23"; "order alone moves the score from 0.217 to 0.288"; "No untried direction with a label-free reason was found" | (a) j193 and j194 reorder m23's own axes and pool no new source (report §1, "The template"). (b) "None above" holds on the rank-averaged score only; on top-10, j138 is above at the point, 0.432 against 0.395, +0.037 [−0.001, +0.327] (`results/h21/j138/report.md`), and tries before j71 were not tallied. (c) Three orders were tried: 0.217, 0.266, 0.288. (d) The report names one label-free change, counting a pair's seed copies once, which changes what is measured and is expected to lower scores | all four narrowed; the old wording is recorded as "corrected 2026-12-15" |
| Stop decision | `docs/STATUS.md` (Current position, 2026-12-14 ~23:50 PT); `docs/JOURNAL.md` 2026-12-14 "The H21b method search is stopped" | absent | added: stopped by Jerry on 2026-12-14, m23 frozen, reopens only with pair-collapsed units, a changed template and an unread pool. "0 above m23" is scoped to the 52 tallied tries on the rank-averaged score, as the brief and review round 29 require | sentence added to the synthesis bullet |
| Seed-29 GPU | `results/h21/h27-seed-pairs/report.md` lines 118-120 and 141; `results/h21/h27-selection-inflation/report.md`, Limits | item 5 says only "seed 28 drove on A5000s" (two-seed read; true) | nothing wrong, but the correction was missing: seeds 28 and 29 on A5000, seed 27 on A40 (Savio `sacct` records); 28 + 29 is high, so A5000 seeds alone do not make a pool low; seed 28 and GPU type cannot be told apart | sentence added after the seed-pairs sentence |
| Method rows j163-j194 | `tally.txt`; the `results/h21/j163`, `j173`, `j183`, `j188` and `j193` reports; the j168 and j178 reports | covered only through the synthesis bullet | every rank-averaged difference from m23 in `tally.txt` for j163, j164, j173, j174, j183, j184, j188, j189, j193 and j194 equals the figure in its journal entry and report (for example j189 −0.134 [−0.276, −0.025], j193 −0.022 [−0.081, +0.063]). j168 and j178 stopped before scoring and add no row. They are tries 316-325 | none needed beyond the synthesis fixes |

Why D25 is not cited in findings even though the brief names it: its protocol, committed before its output, says
findings is not touched when the answer is not clear. The D21 sentence is marked superseded by D23 alone, which is
in findings and reads "not shown". D25's lead label is the same, so nothing in findings disagrees with it. The same
holds for D20, D22 and D26: their protocols allow a findings sentence only for a clear reading, and none had one.

## Stale statements elsewhere (listed, not fixed)

### `docs/research/comparison-table.md`

1. Line 111: "219 tries in total across the project (prereg count)". This is correct as the count at the
   `views-prereg-v1` tag, but the H21b pool has since been read by 325 tries
   (`results/h21/method-search-synthesis-20261214/report.md`). A reader may take 219 as current.

No other stale statement was found. The table holds the final UniAD read and no H21b, H27 or method-search claim.

### Research page source, `dashboard/` (read only)

2. `dashboard/src/app/research/page.tsx`, `OPEN`: "The TransFuser++ retraining test is frozen and queued to drive; it
   is read once when its drives finish." Lane T was scored once on 2026-12-09 (`results/closed-loop/score-T.json`).
   The same page's `ClosedLoop` section already shows it from `dashboard/src/data/closed-loop.json`.
3. `dashboard/src/components/research/ClosedLoop.tsx`: "The secondary checks for TF++ wait on three resubmitted
   drives." H3 and the corrected H4 are scored in `results/closed-loop/checks-T-fixed.json` (findings item 6: H3
   +2.78 [−4.17, 9.72]; H4 +1.88 [−1.83, 5.30], non-inferior).
4. `dashboard/src/components/research/MethodSearch.tsx` with `dashboard/src/data/method-search.json` (dated
   2026-12-01): "This pool has now been read by 242 methods" (`pool.triesAfter`). The count is 325, and the search
   was stopped on 2026-12-14. "No new method scores above 0.167 on the pedestrian failures" is true of the ten
   2026-12-01 methods, but not of the search since: j92, j94, j139, j193 and j194 reach m23's 0.444 top-10 on
   PedestriansOnRoad, and j138 reaches 0.556 (`tally.txt`). The section title "Ten new activation methods" covers
   the 2026-12-01 batch only.
5. `dashboard/src/app/research/page.tsx`, `TIMELINE`: it ends on 2026-12-07. It lacks the H27 read (2026-12-08,
   locked `no_conclusion`), the Lane T read (2026-12-09) and the search stop (2026-12-14). This is an omission, not a
   wrong line.
6. `dashboard/src/app/research/page.tsx`, intro: "In a separate test, retraining PlanT 2.0 ... did not make it fail
   measurably less." This is true, but it omits Lane T (A2 +7.7 [0.0, 16.3], misses the Holm level; A1 and A3
   gained as much), which the page's own `ClosedLoop` section reports.
7. `dashboard/src/components/research/Transfer.tsx`, "Fresh seeds, same model", with
   `dashboard/src/data/transfer.json` `freshSeeds` (`results/h27/read.json`): it gives only the two-seed read (m23
   1.27×). It omits the descriptive three-seed read (m23 2.78), the seed-pairs result (the rise comes with seed 29)
   and the window/top-k dependence of the two-seed read (findings item 5).
8. `dashboard/src/app/research/page.tsx`, `OPEN`: "The independent rescore waits for each method's groups from the
   cluster" and the owed matching chance tests. The newest journal mention (around line 2648) still says the files
   are not on the laptop, so these may still be open. Not verified either way.

### Poster files

9. `poster/poster-v3.html`, "What held on the blind model": "On fresh SimLingo drives m23 fell to 1.27×, but
   unsearched baselines fell too, so selection is not proven." The locked H27 reading is `no_conclusion`, not "fell".
   The sentence also omits the three-seed read (m23 2.78), and that the two-seed read moves between "fell" and
   "held" with the window and top-k (`results/h21/h27-window-topk/report.md`). The poster copies the mock paper,
   which another worker is reviewing.
10. `poster/README.md`, poster-v3 section: it says the figures are made from `results/closed-loop/score-P.json` among
    others, but not from `score-T.json`. The closed-loop figure shows TF++ too, and
    `docs/mock-paper/figures/make_figures.py` reads `results/closed-loop/score-T.json` (line 25).
11. `poster/poster-v2.html`: "Next: TransFuser++ test and a fresh blind pool". The TF++ test was read on 2026-12-09.
    v2 is the earlier symposium export, so this may be kept as history.

### Aside (a results file, outside the brief's list)

12. `results/h21/method-search-synthesis-20261214/tally.txt` names the 4-route group's position column `m15#4@` and
    the 7-route group's `m15#7@`, while the same file names m23's axes "m15-source #7 (4)" and "m15-source #4 (8)".
    The positions agree with the report's table (for example j193: the 4-route group at 1, the 7-route group at 9);
    only the column names are confusing.

## Commands

No scorer was run. Files were read with `cat`, `sed` and `grep`. Before the last commit:

```bash
PYTHONPATH=src /opt/miniconda3/bin/python scripts/check_sealed_imports.py
```
