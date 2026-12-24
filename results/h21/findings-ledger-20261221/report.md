# Findings ledger: every number in research/findings.md against its committed source

Audit of `research/findings.md` (310 lines) at main `a7aa9855`, 2026-12-23. No quantity was recomputed from route data.
Each number was read from the stored file it comes from and compared at its printed precision. The row, pool, unit set and
label were chosen by reading each source, not by searching for digits. The audit itself did not edit `research/findings.md`; the 13 corrections were applied afterwards, on 2026-12-23, so `ledger.py` reads the audited version from git. Line numbers are those of `a7aa9855`; this audit's own journal entry moves later `docs/JOURNAL.md` lines down by 20.

## Counts

| Mark | Meaning | Number tokens | Statements in words | Rows to fix |
|---|---|---:|---:|---:|
| S | matches at printed precision | 505 | 25 | |
| R | rounding slip | 0 | 0 | 0 |
| W | wrong | 0 | 4 | 4 |
| L | label or scope wrong or missing | 10 | 1 | 6 |
| T | source tag missing or pointing at the wrong file | 11 | 1 | 3 |
| U | no committed source | 0 | 0 | 0 |

The script finds 551 number tokens; the list covers all of them and a few digits inside names. 526 number tokens and 31 statements whose count is written in words were checked. Another 29 tokens name a seed, a list
item or a setting. Hashes, dates and paths are counted apart: 31 of 31 hashes exist and touch the named folder, all 28
printed protocol hashes and 9 unprinted ones precede their first result, 23 of 23 checked dates agree with git, and 50 of
50 printed paths exist.

**No printed number is wrong.** The four W rows are sentences whose words say more than the stored values do. None changes
a main result, a locked reading or a pre-registered test.

## Rows to fix (for consistency round 9)

### W: wrong

1. **findings.md:15-16.** Printed: "The finalists fell furthest and ended below the floor, but unsearched baselines also
   fell". The line's own shares contradict it: B7-pool is at 35% (0.3486) and the finalist m40 at 36% (0.3573).
   Right: "m23 fell furthest (27%); m40 (36%) fell about as much as the unsearched B7-pool (35%). Both finalists ended
   below the floor, but so did B7-pool and B3-behaviour". Source: `results/h21/chance-floor/chance.json`
   (`uniad/table_rows`, `null2/best_size_mean`) with `docs/research/comparison-table.md:53-62`. The table scores have three
   decimals, so the order of m40 and B7-pool is itself not resolved.
2. **findings.md:252.** Printed: "The ties and most floor-ratio verdicts hold under all three units." One tie does not:
   m23 minus B3-behaviour on H21b includes 0 under the pair key and is above 0 under the route key, as findings.md:249 says.
   Right: "Two ties (m23 against B3-infraction on H21b, m23 against B3-behaviour on two-seed H27) and most floor-ratio
   verdicts hold under all three units." Source: `results/h21/resample-key/report.md:23-24`; `resample-key.json`,
   statements D1 to D3.
3. **findings.md:260.** Printed: "Row orderings on three seeds hold under the pair key only". The route key keeps all 10
   separations and adds 15; the scenario key loses all 10. Right: "Row orderings on three seeds do not survive the scenario
   key; the route key keeps all 10 and adds 15, but its intervals are too narrow, so those are not evidence". Source:
   `results/h21/h27-three-seed-resample-key/results.json` (`survival/route/counts`, `survival/scenario/counts`);
   `report.md:16-23`. The same sentence stands in `docs/JOURNAL.md:1453`.
4. **findings.md:276.** Printed: "The six rows that match m23 on that unit all hold that group". Five hold the 4-route
   group (j92, j94, j139, j193, j194). j138 holds its four routes inside a 5-route group, and it scores 0.556 there, above
   m23's 0.444. Right: "Of the six rows that reach m23's 0.444 on that unit, five hold that group and j138 holds its
   routes inside a 5-route group (0.556); all six were built on". Source:
   `results/h21/method-search-synthesis-20261214/tally.json` (`counts/rows_holding_m15_4`,
   `counts/rows_ped_top10_at_least_m23`); that folder's `report.md:62, 82-85`; `results/h21/j138/report.md:116`.

### L: label or scope

5. **findings.md:11.** "pooled +0.065 [0.030, 0.095]" has no dev-model caveat, which findings.md:299 asks for beside every
   dev-model number. Right: "pooled +0.065 [0.030, 0.095], two of its three models read before scoring". Source: findings.md:299.
6. **findings.md:37.** "(0.95x)" has no label and no source. Right: "(0.95x, post hoc, `results/h21/chance-floor/report.md`)".
   Source: `results/h21/chance-floor/report.md:3` ("Post hoc, not pre-registered"); value 0.9463.
7. **findings.md:139-140.** "at equal frame budget" states a plan as a fact. Right: "at the same planned frame budget".
   Source: `docs/prereg-closed-loop.md:48-52`: the Lane T dry run gave caption target 3 1,931 of its 2,266 frames, and the
   final counts are in arm manifests that are not in the repo. The mock paper made this change in its review r11
   (`docs/mock-paper/neurips/main.tex:935`).
8. **findings.md:154-155.** The pool-size line has no label and no path, and it calls `f231a1e` "pool-size test"; that is the
   result commit, not the protocol. Right: "(post hoc, measured, protocol 3f15a64, `results/h21/pool-size/report.md`: m23
   median 1.51 on 10 draws at 34 pairs to 2.11 at 100; B3-infraction stays near 2)". Source: `results/h21/pool-size/report.md:3`.
9. **findings.md:189.** "144 rescorings per pool" is the grid size. Two-seed H27 has 120 defined cells, the base of the 75%
   two lines later. Right: "144 rescorings on H21b and the 120 defined on two-seed H27". Source:
   `results/h21/metric-admission-sensitivity/sensitivity.json` (`full_grid/h21b/defined_cells` 144,
   `full_grid/h27/defined_cells` 120).
10. **findings.md:194-195.** "It ranges from 0.19 to 1.02 in floor ratio and never clears its interval" joins two
    quantities. The range is of the ratio drop, and the stored grid intervals are on the score drop; no ratio-drop interval is
    stored for the grid. Right: "It ranges from 0.19 to 1.02 in floor ratio, and the matching score drop's interval includes 0
    in all 120 cells". Source: `results/h21/metric-admission-sensitivity/report.md:25-28`.

### T: source tag

11. **findings.md:3-5.** The header names five sources and says "every number below is copied from them". Most numbers now come
    from other files, which carry inline tags. Right: "Sources of record are [the same five] and the files tagged inline; every
    number below is copied from one of them."
12. **findings.md:14-16.** The eight shares (116%, 101%, 93%, 61%, 45%, 36%, 35%, 27%) are right but carry no tag. Add
    "(`results/h21/chance-floor/chance.json`, `docs/research/comparison-table.md`)".
13. **findings.md:145.** "33,296 on a 0-100 scale" is tagged `checks-T.json`, which does not hold it. Add
    "(`docs/WHAT_BROKE.md`, 2026-12-10)". Source: `docs/WHAT_BROKE.md:268-271`, a recorded value; no committed results JSON
    holds the per-route score.

## Method count, post hoc count, dates

- **325 tries (line 267): matches.** `VARIANTS.md` gives the baseline 219 plus 106 scored rows; its last row reads "323 + 2 (325)".
- **Post hoc count: 42, matches its definition.** The mock paper's Section 6 tag (`docs/mock-paper/neurips/main.tex:1035`) lists
  41 folders under `results/h21/` plus `results/h27/fixed-units`. All 42 are distinct and hold a `protocol.md` first committed
  2026-12-07 to 2026-12-23. `findings.md` does not print this count. The 42 is the number of checks the paper reports: six post
  hoc checks that `findings.md` cites (D30, D31, D33, D36, D37, D40) are outside it by that rule.
- **Dates:** all 23 checked dates match the commit that carries the event (`provenance.log`).

## Not verified

- **findings.md:45, 74-76, GPU types** (A5000 for seeds 28 and 29, A40 for seed 27). The text matches the committed record
  (`results/h21/h27-seed-pairs/report.md:118-120`), but the origin is Savio's `sacct`, which was not read.
- **findings.md:145, 33,296.** Matches the committed record only; the per-route scores are on Savio.
- **findings.md:139-140.** Whether the final Lane T arms have equal frame counts: the manifests are on Savio.
- **findings.md:306, issue 9 comment 7503305962.** Matches `docs/JOURNAL.md:3860`; the GitHub comment was not opened.
- **UniAD values** were checked against `comparison-table.md` and `chance-floor/chance.json`, whose UniAD part is built from that
  table's printed cells. No UniAD result file was opened, so the table itself was not re-derived.
- **Text matches.** 70 of the 526 tokens (settings, budgets, intervals that exist only in a table) were matched by a pattern in a
  report or table, not by a stored JSON value. The table below marks them "text match".

## Commands run

```bash
P=/opt/miniconda3/bin/python; D=results/h21/findings-ledger-20261221
$P $D/ledger.py             # 0 problems, 0 tokens without an entry (ledger.log)
$P $D/ledger.py --control   # 456 numeric tokens moved by one last-place unit, 0 accepted (ledger.log)
$P $D/ledger.py --table     # the table below
$P $D/provenance.py         # hashes, order, dates, paths, counts (provenance.log)
$P scripts/check_sealed_imports.py
```

`entries.py` holds the hand-made list. `ledger.py` fails an entry if the token is not on its line, if the stored value does not
round to it, or if any number in the file has no entry. The script tests values. The row, pool and label behind each key were
chosen by reading the source, so a wrongly chosen key is the error it cannot catch.

## Full table

| Line | Printed | Stored | What it is | Source | Label | Mark |
|---:|---|---|---|---|---|---|
| 11 | +0.048 | 0.048 | caption minus B3-behaviour, UniAD primary units, final read | `results/h21/chance-floor/chance.json` | pre-registered, blind | S |
| 11 | 0.010, 0.114 | text match | its 95% pair-bootstrap interval | `docs/research/comparison-table.md` |  | S |
| 11 | +0.065, 0.030, 0.095 | text match | caption minus B3-behaviour, pooled, primary units | `docs/research/comparison-table.md` | pre-registered; dev-model caveat missing | L |
| 14 | 116% | 1.16221 | UniAD floor ratio as a share of the SimLingo floor ratio, table scores over best-size floors | `results/h21/chance-floor/chance.json` | post hoc, descriptive | T |
| 15 | 101%, 93%, 61%, 45%, 36%, 35%, 27% | 1.01255, 0.928596, 0.61004, 0.451179, 0.357327, 0.34862, 0.271745 | UniAD floor ratio as a share of the SimLingo floor ratio, table scores over best-size floors | `results/h21/chance-floor/chance.json` | post hoc, descriptive | T |
| 19 | +0.042, -0.058 | 0.0418568, -0.0577608 | selection inflation per held-out seed 24, 25, 26 | `results/h21/selection-inflation/inflation.json` | post hoc (item heading) | S |
| 20 | +0.008 | 0.00800555 | selection inflation per held-out seed 24, 25, 26 | `results/h21/selection-inflation/inflation.json` | post hoc (item heading) | S |
| 20 | 53 | 53 | candidates per fold | `results/h21/selection-inflation/inflation.json` |  | S |
| 24 | +0.012, -0.025, +0.006 | 0.0119078, -0.0245902, 0.00633035 | selection inflation, three-seed H27, prereg primary units | `results/h21/h27-selection-inflation/results.json` | measured | S |
| 24 | 9 | 9 | stored groupings per fold | `results/h21/h27-selection-inflation/results.json` |  | S |
| 26 | +0.019, -0.012, +0.013 | 0.0187431, -0.0116924, 0.0127261 | same check on the reports' three units | `results/h21/h27-selection-inflation/results.json` | measured | S |
| 27 | 0.027, 0.262, 0.234 | 0.0271018, 0.261511, 0.234409 | D21 m15-source minus m23: lead, both scores, the bar, delay, dropped and route-L8 terms | `results/h21/h27-m15-vs-m23/results.json` | post hoc, measured | S |
| 28 | 0.02, +0.034 | 0.02, 0.0341584 | D21 m15-source minus m23: lead, both scores, the bar, delay, dropped and route-L8 terms | `results/h21/h27-m15-vs-m23/results.json` | post hoc, measured | S |
| 29 | +0.010, −0.017 | 0.00999869, -0.0170553 | D21 m15-source minus m23: lead, both scores, the bar, delay, dropped and route-L8 terms | `results/h21/h27-m15-vs-m23/results.json` | post hoc, measured | S |
| 29 | 55%, 9 | 0.551413, 9 | PedestriansOnRoad's share of the lead; size of the shared axis | `results/h21/h27-m15-vs-m23/results.json` | post hoc, measured | S |
| 31 | 0.027 | 0.0271018 | the same lead, quoted by the correction | `results/h21/h27-m15-vs-m23/results.json` |  | S |
| 34 | +0.027, -0.012, +0.056, 0, +0.034 | 0.0271018, -0.0117857, 0.0559131, 0, 0.0341584 | D23 intervals on the lead and the delay term | `results/h21/h27-m15-vs-m23-ci/results.json` | post hoc, measured | S |
| 35 | +0.014, +0.059 | 0.0139576, 0.0591625 | D23 intervals on the lead and the delay term | `results/h21/h27-m15-vs-m23-ci/results.json` | post hoc, measured | S |
| 37 | 0.95x | 0.94633 | B3-behaviour's UniAD score over the UniAD best-size floor | `results/h21/chance-floor/chance.json` | post hoc label missing | L |
| 38 | +1.0, -4.1, 8.0, 0.43 | 0.980392, -4.11765, 8.03922, 0.428157 | Lane P H1, A0 minus A2 in points, 95% interval and one-sided p | `results/closed-loop/score-P.json` | pre-registered | S |
| 39 | 581, 821 | 581, 821 | layout collisions of A0, all A0 infractions, layout collisions of A2 and A3 | `results/closed-loop/score-P.json` | descriptive | S |
| 40 | 627, 664 | 627, 664 | layout collisions of A0, all A0 infractions, layout collisions of A2 and A3 | `results/closed-loop/score-P.json` | descriptive | S |
| 43 | 1.27 | 1.27063 | two-seed H27 floor ratios of m23, m40, B3-infraction | `results/h27/read.json` | protocol-first, locked read | S |
| 43 | 1.64, 2.00 | 1.6378, 1.99504 | range of m23's ratio over the two-seed dev pools | `docs/research/experiments/h27-fresh-seeds/in-sample-reference.json` | in-sample | S |
| 43 | 1.33 | 1.33233 | lowest m23 ratio over the 67-pair dev draws | `results/h21/h27-pool-size/summary.json` | in-sample | S |
| 44 | 1.38, 1.89 | 1.37546, 1.88611 | two-seed H27 floor ratios of m23, m40, B3-infraction | `results/h27/read.json` | protocol-first, locked read | S |
| 44 | 2.00, 2.18 | 2.00198, 2.18263 | range of B3-infraction's ratio over the two-seed dev pools | `docs/research/experiments/h27-fresh-seeds/in-sample-reference.json` | in-sample | S |
| 46 | 2.78 | 2.77792 | three-seed H27 ratios: m23, in-sample m23, m40, B3-infraction | `results/h27/read3.json` | descriptive | S |
| 47 | 2.11, 2.00, 2.11 | 2.10877, 1.99508, 2.10717 | three-seed H27 ratios: m23, in-sample m23, m40, B3-infraction | `results/h27/read3.json` | descriptive | S |
| 47 | 1.86 | 1.86397 | in-sample three-seed m40 ratio | `results/h21/resample-key/resample-key.json` | in-sample | S |
| 47 | 2.38 | 2.37608 | in-sample three-seed B3-infraction ratio | `results/h21/pool-size-img/summary.json` | in-sample | S |
| 48 | 0 | 0 | how many of the six rows' three-seed intervals against B3-behaviour exclude 0 | `results/h27/read3.json` |  | S |
| 50 | 1.35, 2.92, 0.08, 0.69 | 1.35316, 2.91553, 0.0825326, 0.687739 | fixed-units rescore: m23 on the four shared units, the unit effect per pool, B3-infraction's range over the cells | `results/h27/fixed-units/results.json` | post hoc, protocol first, descriptive | S |
| 51 | 1.89, 2.23 | 1.88611, 2.23369 | fixed-units rescore: m23 on the four shared units, the unit effect per pool, B3-infraction's range over the cells | `results/h27/fixed-units/results.json` | post hoc, protocol first, descriptive | S |
| 54 | 2.79, 2.66, 1.27 | 2.79157, 2.6649, 1.27063 | m23 on seeds 27+29, 28+29 and 27+28 | `results/h21/h27-seed-pairs/results.json` | post hoc, protocol first, descriptive, measured | S |
| 55 | 0, +1.52, +0.31, +2.24, +1.39, +0.38, +1.78 | 0, 1.52094, 0.30637, 2.24343, 1.39428, 0.382096, 1.78381 | paired differences against 27+28 | `results/h21/h27-seed-pairs/results.json` |  | S |
| 59 | +0.67, −0.21, +1.38 | 0.670619, -0.212358, 1.38484 | D27 m23 minus H21b, three seeds and two seeds | `results/h21/h27-three-seed-robust/results.json` | post hoc, measured | S |
| 60 | −0.70, −1.70, −0.16 | -0.699439, -1.7035, -0.160395 | D27 m23 minus H21b, three seeds and two seeds | `results/h21/h27-three-seed-robust/results.json` | post hoc, measured | S |
| 62 | 70%, 112% | 0.699859, 1.11678 | PedestriansOnRoad's share of the two-seed drop and of the three-seed rise | `results/h21/h27-three-seed-robust/results.json` |  | S |
| 62 | 9 | 9 | size of the carrying axis | `results/h21/h27-three-seed-unit-size/results.json` |  | S |
| 65 | 112% | 1.11678 | the same point share, quoted by D37 | `results/h21/h27-three-seed-robust/results.json` |  | S |
| 66 | 1.50 | 1.50171 | m23 with PedestriansOnRoad left out: three seeds, H21b | `results/h21/h27-three-seed-unit-decomp/results.json` | post hoc, descriptive, measured | S |
| 66 | +0.749, −0.036, +1.554, 0 | 0.748931, -0.0357526, 1.55438, 0 | the PedestriansOnRoad term | `results/h21/h27-three-seed-unit-decomp/results.json` | post hoc, descriptive, measured | S |
| 67 | 1.78 | 1.77716 | m23 with PedestriansOnRoad left out: three seeds, H21b | `results/h21/h27-three-seed-unit-decomp/results.json` | post hoc, descriptive, measured | S |
| 71 | 207, 199, 8 | 207, 199, 8 | D28 reproduction: numbers compared, matches, Monte Carlo noise, counts and labels | `results/h21/d27-repro/compare.json` | descriptive, measured | S |
| 71 | 5 | text match | split of the 8 noise numbers | `results/h21/d27-repro/report.md` |  | S |
| 72 | 3 | text match | split of the 8 noise numbers | `results/h21/d27-repro/report.md` |  | S |
| 72 | +0.668, −0.242, +1.429 | text match | the reproduction's m23 gap | `results/h21/d27-repro/report.md` |  | S |
| 73 | 33 | 33 | D28 reproduction: numbers compared, matches, Monte Carlo noise, counts and labels | `results/h21/d27-repro/compare.json` | descriptive, measured | S |
| 77 | 20, 50, 5, 10, 15 | text match | window and top-k grid settings | `results/h21/h27-window-topk/protocol.md` |  | S |
| 78 | 50, 5 | text match | window and top-k grid settings | `results/h21/h27-window-topk/protocol.md` |  | S |
| 78 | 1.14 | 1.13548 | m23 ratio at W 50 / k 5 and W 20 / k 15 | `results/h21/h27-window-topk/results.json` | post hoc, protocol first, descriptive, measured | S |
| 79 | 20, 15 | text match | window and top-k grid settings | `results/h21/h27-window-topk/protocol.md` |  | S |
| 79 | 1.73 | 1.7334 | m23 ratio at W 50 / k 5 and W 20 / k 15 | `results/h21/h27-window-topk/results.json` | post hoc, protocol first, descriptive, measured | S |
| 79 | 0.07 | 0.07 | largest distance of the two cells to their bar (1.2, 1.7), bound | `results/h21/h27-window-topk/results.json` |  | S |
| 81 | 0, 1.7 | 0, 1.7 | the reading holds at W 50 for k 5, 10, 15 and in the three folds | `results/h21/h27-three-seed-sens/results.json` | post hoc, descriptive, measured | S |
| 82 | 50, 5, 15 | 50, 5, 15 | the reading holds at W 50 for k 5, 10, 15 and in the three folds | `results/h21/h27-three-seed-sens/results.json` | post hoc, descriptive, measured | S |
| 83 | 1.44, 1.93, 1.27 | 1.43977, 1.93072, 1.27063 | D29: W 20 / k 5 refit; no seed 29 fixed and refit; no seed 28 fixed and refit; B3-infraction without 28; its lower end without 29 | `results/h21/h27-three-seed-sens/results.json` | post hoc, descriptive, measured | S |
| 83 | 20, 5 | text match | the D17 setting | `results/h21/h27-three-seed-sens/protocol.md` |  | S |
| 84 | 2.14, 2.79 | 2.14303, 2.79157 | D29: W 20 / k 5 refit; no seed 29 fixed and refit; no seed 28 fixed and refit; B3-infraction without 28; its lower end without 29 | `results/h21/h27-three-seed-sens/results.json` | post hoc, descriptive, measured | S |
| 86 | +0.039, +0.003, +0.087, +0.002 | 0.0390465, 0.0030012, 0.0871445, 0.00190765 | D29: W 20 / k 5 refit; no seed 29 fixed and refit; no seed 28 fixed and refit; B3-infraction without 28; its lower end without 29 | `results/h21/h27-three-seed-sens/results.json` | post hoc, descriptive, measured | S |
| 88 | 1.54, 1.44 | 1.5394, 1.44391 | seeds-25-26 pool: BCa and basic lower ends of m23's ratio | `results/h21/bca-floor/ratios.json` | post hoc, measured | S |
| 89 | 1.27 | 1.27063 | two-seed H27 m23 ratio | `results/h27/read.json` |  | S |
| 91 | 50 | text match | sub-pool size; nominal one-sided miss rate | `results/h21/interval-calibration/report.md` |  | S |
| 92 | 0.025 | text match | sub-pool size; nominal one-sided miss rate | `results/h21/interval-calibration/report.md` |  | S |
| 92 | 0.123, 0.103 | 0.123333, 0.103333 | BCa and basic lower-end miss rates of m23, H21b sub-pools | `results/h21/interval-calibration/results.json` | post hoc, measured | S |
| 95 | 18 | 18 | BCa and basic lower-end misses of m23, three-seed H27 sub-pools | `results/h21/h27-interval-calibration/results.json` | post hoc, protocol first, measured | S |
| 96 | 15, 300 | 15, 300 | BCa and basic lower-end misses of m23, three-seed H27 sub-pools | `results/h21/h27-interval-calibration/results.json` | post hoc, protocol first, measured | S |
| 100 | 1 | 1 | m23's ratio stays above 1 under all three methods | `results/h21/h27-three-seed-bca/results.json` |  | S |
| 101 | 2.40, 3.57, 2.43, 4.04 | 2.40486, 3.57403, 2.42603, 4.04321 | D34: BCa and basic intervals of the ratio; the paired gap under three methods | `results/h21/h27-three-seed-bca/results.json` | post hoc, descriptive, measured | S |
| 102 | −0.67, 0, −1.38, +0.21, −1.55, +0.04 | -0.670619, 0, -1.38484, 0.212358, -1.5536, 0.0436035 | D34: BCa and basic intervals of the ratio; the paired gap under three methods | `results/h21/h27-three-seed-bca/results.json` | post hoc, descriptive, measured | S |
| 103 | −1.68, −0.10 | -1.68152, -0.104693 | D34: BCa and basic intervals of the ratio; the paired gap under three methods | `results/h21/h27-three-seed-bca/results.json` | post hoc, descriptive, measured | S |
| 105 | 300 | 300 | D39: sub-pools; upper-end miss rates; raw percentile coverage; case | `results/h21/paired-gap-coverage/results.json` | post hoc, descriptive, measured | S |
| 105 | 50 | text match | sub-pool size and nominal rate | `results/h21/paired-gap-coverage/protocol.md` |  | S |
| 106 | 1 | 1 | D39: sub-pools; upper-end miss rates; raw percentile coverage; case | `results/h21/paired-gap-coverage/results.json` | post hoc, descriptive, measured | S |
| 107 | 0 | text match | sub-pool size and nominal rate | `results/h21/paired-gap-coverage/protocol.md` |  | S |
| 108 | 0.007, 0.110, 0.123 | 0.00666667, 0.11, 0.123333 | D39: sub-pools; upper-end miss rates; raw percentile coverage; case | `results/h21/paired-gap-coverage/results.json` | post hoc, descriptive, measured | S |
| 108 | 0.025 | text match | sub-pool size and nominal rate | `results/h21/paired-gap-coverage/protocol.md` |  | S |
| 109 | 0.93 | 0.93 | D39: sub-pools; upper-end miss rates; raw percentile coverage; case | `results/h21/paired-gap-coverage/results.json` | post hoc, descriptive, measured | S |
| 112 | 30, 70, 100 | 30, 70, 100 | D41: sizes, sub-pools, outcome, BCa upper-end misses, raw count and case, spread ratio | `results/h21/paired-gap-coverage-size/results.json` | post hoc, descriptive, measured | S |
| 113 | 1 | 1 | D41: sizes, sub-pools, outcome, BCa upper-end misses, raw count and case, spread ratio | `results/h21/paired-gap-coverage-size/results.json` | post hoc, descriptive, measured | S |
| 114 | 30, 11, 100, 0.110, 70, 14, 100, 0.140, 70 | 30, 11, 100, 0.11, 70, 14, 100, 0.14, 70 | D41: sizes, sub-pools, outcome, BCa upper-end misses, raw count and case, spread ratio | `results/h21/paired-gap-coverage-size/results.json` | post hoc, descriptive, measured | S |
| 115 | 7, 100, 3, 1.06 | 7, 100, 3, 1.06196 | D41: sizes, sub-pools, outcome, BCa upper-end misses, raw count and case, spread ratio | `results/h21/paired-gap-coverage-size/results.json` | post hoc, descriptive, measured | S |
| 117 | 200 | 200 | D42: outer pools, inner draws, lower-end misses (percentile, basic, BCa), BCa upper-end misses, case | `results/h21/paired-gap-double-bootstrap/results.json` | post hoc, descriptive, measured | S |
| 117 | 100 | text match | the full pool's pair count | `results/h21/paired-gap-double-bootstrap/report.md` |  | S |
| 118 | 500 | 500 | D42: outer pools, inner draws, lower-end misses (percentile, basic, BCa), BCa upper-end misses, case | `results/h21/paired-gap-double-bootstrap/results.json` | post hoc, descriptive, measured | S |
| 119 | 30, 43, 36, 200 | 30, 43, 36, 200 | D42: outer pools, inner draws, lower-end misses (percentile, basic, BCa), BCa upper-end misses, case | `results/h21/paired-gap-double-bootstrap/results.json` | post hoc, descriptive, measured | S |
| 120 | 12, 200, 0.060, 3 | 12, 200, 0.06, 3 | D42: outer pools, inner draws, lower-end misses (percentile, basic, BCa), BCa upper-end misses, case | `results/h21/paired-gap-double-bootstrap/results.json` | post hoc, descriptive, measured | S |
| 121 | 100 | text match | the full pool's pair count | `results/h21/paired-gap-double-bootstrap/report.md` |  | S |
| 123 | 3 | 3 | D42's case | `results/h21/paired-gap-double-bootstrap/results.json` |  | S |
| 124 | 18, 20 | 18, 20 | r36: floor streams in which pool 182 becomes a miss, which makes 13 | `results/h21/code-audit-20261221-r36/floor_swap.json` | post hoc, measured | S |
| 124 | 13, 200, 1 | text match | r36: the count those streams give | `results/h21/code-audit-20261221-r36.md` |  | S |
| 128 | 200, 15, 200 | 200, 15, 200 | D43: outer pools, BCa upper-end misses, cases of D43 and D42, shared-stream twin | `results/h21/d42-seed-streams/results.json` | post hoc, descriptive, measured | S |
| 129 | 1, 3 | 1, 3 | D43: outer pools, BCa upper-end misses, cases of D43 and D42, shared-stream twin | `results/h21/d42-seed-streams/results.json` | post hoc, descriptive, measured | S |
| 129 | 18 | 18 | D43: refit counts compared, all inside D42's intervals | `results/h21/d42-seed-streams/results.json` |  | S |
| 129 | 13 | text match | the bar and the pair count | `results/h21/d42-seed-streams/report.md` |  | S |
| 130 | 1, 16, 200 | 1, 16, 200 | D43: outer pools, BCa upper-end misses, cases of D43 and D42, shared-stream twin | `results/h21/d42-seed-streams/results.json` | post hoc, descriptive, measured | S |
| 130 | 100 | text match | the bar and the pair count | `results/h21/d42-seed-streams/report.md` |  | S |
| 136 | 79.8%, 87.4%, +7.7, 0.0, 16.3, 0.027 | 0.797531, 0.874074, 7.65432, 0, 16.2963, 0.0269973 | A2 and A0 failure rates; H1 estimate, interval and p | `results/closed-loop/score-T.json` | pre-registered | S |
| 137 | 0.025, 0.43 | 0.025, 0.428157 | Holm level for Lane T; Lane P's p | `results/closed-loop/holm.json` | pre-registered | S |
| 138 | -1.0, -10.9, 6.9, 81.2%, +6.2, 1.0, 12.1 | -0.987654, -10.8642, 6.91358, 0.812346, 6.17284, 0.987654, 12.0988 | H2; A1 and A3 rates and differences from A0 | `results/closed-loop/score-T.json` | descriptive, uncorrected | S |
| 139 | 78.8%, +8.6, 0.5, 19.0 | 0.787654, 8.64198, 0.493827, 19.0123 | H2; A1 and A3 rates and differences from A0 | `results/closed-loop/score-T.json` | descriptive, uncorrected | S |
| 140 | 27, 15, 405 | 27, 15, 405 | routes, seeds per route and drives per arm | `results/closed-loop/score-T.json` |  | S |
| 142 | 288, 144 | 288, 144 | Lane T H3 | `results/closed-loop/checks-T-fixed.json` | descriptive | S |
| 143 | +2.78, -4.17, 9.72, 0.234, 60.4%, 57.6% | 2.77778, -4.16667, 9.72222, 0.233577, 0.604167, 0.576389 | Lane T H3 | `results/closed-loop/checks-T-fixed.json` | descriptive | S |
| 144 | -195.1 | -195.101 | H4 first read, invalid | `results/closed-loop/checks-T.json` | recorded as invalid | S |
| 144 | 100% | text match | the runner's minimum-speed event above 100% | `docs/WHAT_BROKE.md` |  | S |
| 145 | 33,296, 0, 100 | text match | highest single route score of the invalid read | `docs/WHAT_BROKE.md` | recorded; tag points at checks-T.json | T |
| 145 | +1.88, -1.83, 5.30, -1.18, -2 | 1.8825, -1.82752, 5.30456, -1.17728, -2 | H4 corrected | `results/closed-loop/checks-T-fixed.json` | post hoc corrected | S |
| 146 | 59, 118 | 59, 118 | H4 corrected | `results/closed-loop/checks-T-fixed.json` | post hoc corrected | S |
| 146 | 60 | 60 | size of the Bench2Drive subset | `results/closed-loop/checks-P.json` |  | S |
| 148 | -0.35, -3.1, 2.4, 47, 60, -0.19, -2.80, 2.40, -2.35, -2 | -0.347222, -3.125, 2.43056, 47, 60, -0.187623, -2.80276, 2.40262, -2.35, -2 | Lane P H3 and the first H4 read | `results/closed-loop/checks-P.json` | pre-registered (H3 descriptive) | S |
| 149 | 13, 60 | 13, 60 | Lane P H3 and the first H4 read | `results/closed-loop/checks-P.json` | pre-registered (H3 descriptive) | S |
| 149 | 12 | 12 | routes restored: 59 minus 47 | `results/closed-loop/checks-P-fixed.json` |  | S |
| 150 | 59, 60, 118, -1.39, -3.81, 1.01, -3.42 | 59, 60, 118, -1.39068, -3.81356, 1.01268, -3.41519 | Lane P H4 rescore | `results/closed-loop/checks-P-fixed.json` | post hoc rescore | S |
| 154 | 1.51 | 1.50876 | m23 median floor ratio at 34 pairs (10 draws) and 100 pairs | `results/h21/pool-size-img/summary.json` | post hoc label missing | L |
| 154 | 34 | 34 | pair counts | `results/h21/pool-size/draws.json` |  | S |
| 155 | 2.11 | 2.1073 | m23 median floor ratio at 34 pairs (10 draws) and 100 pairs | `results/h21/pool-size-img/summary.json` | post hoc label missing | L |
| 155 | 100 | 100 | pair counts | `results/h21/pool-size/draws.json` |  | S |
| 155 | 2 | text match | B3-infraction 'flat near 2': medians 2.20, 2.11, 2.09, 2.38, a rise of 0.18 under the 0.3 bar | `results/h21/pool-size/report.md` | post hoc label missing | L |
| 157 | 34, 100, +0.02, +0.72, +0.19 | 34, 100, 0.0151311, 0.724469, 0.194077 | m23 rise from 34 to 100 pairs: H27, no24, no25, no26 | `results/h21/h27-pool-size/summary.json` | post hoc, measured | S |
| 158 | +0.48 | 0.476925 | m23 rise from 34 to 100 pairs: H27, no24, no25, no26 | `results/h21/h27-pool-size/summary.json` | post hoc, measured | S |
| 158 | 20 | 20 | draws; three-seed rise of m23 and query-mean; H27 query-mean | `results/h21/h27-pool-size/summary.json` |  | S |
| 159 | 10, 0.35, +0.62 | 10, 0.345361, 0.621548 | draws; three-seed rise of m23 and query-mean; H27 query-mean | `results/h21/h27-pool-size/summary.json` |  | S |
| 159 | 0.5 | text match | the locked bar | `results/h21/pool-size/report.md` |  | S |
| 160 | +0.59 | 0.594921 | draws; three-seed rise of m23 and query-mean; H27 query-mean | `results/h21/h27-pool-size/summary.json` |  | S |
| 160 | −0.015, −0.20, −0.31, −0.37 | -0.0150768, -0.199783, -0.308098, -0.367175 | H27 minus the lowest two-seed dev pool, m23, at 34, 50, 67, 100 pairs | `results/h21/h27-pool-size/summary.json` |  | S |
| 161 | 34, 100, 50, 67 | 34, 100, 50, 67 | sizes at which B3-infraction is also below every dev pool, then those at which it is not | `results/h21/h27-pool-size/summary.json` |  | S |
| 162 | 10 | text match | top-10 budget | `results/h21/small-axis-displacement/protocol.md` |  | S |
| 163 | 35 | 35 | rows; top-10 deficit; m23's PedestriansOnRoad match and its axis size; best route-L8 match; recovery | `results/h21/small-axis-displacement/displacement.json` | post hoc, protocol first, measured | S |
| 163 | 10 | text match | top-10 budget | `results/h21/small-axis-displacement/protocol.md` |  | S |
| 164 | +0.086, -0.037, 0.219, 0.444, 4 | 0.0864068, -0.0366201, 0.219174, 0.444444, 4 | rows; top-10 deficit; m23's PedestriansOnRoad match and its axis size; best route-L8 match; recovery | `results/h21/small-axis-displacement/displacement.json` | post hoc, protocol first, measured | S |
| 164 | 10 | text match | top-10 budget | `results/h21/small-axis-displacement/protocol.md` |  | S |
| 165 | 0.068 | 0.0681818 | rows; top-10 deficit; m23's PedestriansOnRoad match and its axis size; best route-L8 match; recovery | `results/h21/small-axis-displacement/displacement.json` | post hoc, protocol first, measured | S |
| 166 | -0.003 | -0.00254115 | rows; top-10 deficit; m23's PedestriansOnRoad match and its axis size; best route-L8 match; recovery | `results/h21/small-axis-displacement/displacement.json` | post hoc, protocol first, measured | S |
| 167 | 1.79, 34, 1.81 | 1.79298, 34, 1.80538 | img-mean-allseq medians and rise | `results/h21/pool-size-img/summary.json` | post hoc, measured | S |
| 168 | 100, +0.01 | 100, 0.0123985 | img-mean-allseq medians and rise | `results/h21/pool-size-img/summary.json` | post hoc, measured | S |
| 171 | 9, 4, 0.190 | 9, 4, 0.189961 | PedestriansOnRoad routes and pairs; m23 score and floor by route and by pair; lead by route and pair; one-seed and control leads | `results/h21/seed-repeat-inflation/seed-repeat.json` | post hoc, measured in its report | S |
| 172 | 0.193, 0.090, 0.134, 0.63, 0.33 | 0.192705, 0.0901445, 0.133626, 0.632219, 0.326288 | PedestriansOnRoad routes and pairs; m23 score and floor by route and by pair; lead by route and pair; one-seed and control leads | `results/h21/seed-repeat-inflation/seed-repeat.json` | post hoc, measured in its report | S |
| 174 | 0.38, 0.37 | 0.379969, 0.367245 | PedestriansOnRoad routes and pairs; m23 score and floor by route and by pair; lead by route and pair; one-seed and control leads | `results/h21/seed-repeat-inflation/seed-repeat.json` | post hoc, measured in its report | S |
| 174 | 0.34 | 0.338955 | m23's ratio lead at a matched failing count: control (H21b), then one seed per pair and whole pairs on both pools | `results/h21/h27-three-seed-seed-repeat/results.json` | post hoc, measured | S |
| 178 | 2,000 | 2000 | random draws per row, none reaching any row | `results/h21/h27-three-seed-seed-repeat/results.json` |  | S |
| 181 | 1.25, 1.60, 0.53, 0.98 | 1.24955, 1.60473, 0.527783, 0.97518 | counting copies once: floor factor range, m23's ratio cut range, gap range over the collapsed cells | `results/h21/h27-three-seed-seed-repeat/results.json` | post hoc, measured | S |
| 182 | 1.61 | text match | the superseded value quoted by the correction | `git:09c02d24^:research/findings.md` |  | S |
| 183 | 1.6047, 0, +0.36 | 1.60473, 0, 0.36062 | counting copies once: floor factor range, m23's ratio cut range, gap range over the collapsed cells | `results/h21/h27-three-seed-seed-repeat/results.json` | post hoc, measured | S |
| 184 | +0.56, +0.67, −0.21, +1.38 | 0.560787, 0.670619, -0.212358, 1.38484 | counting copies once: floor factor range, m23's ratio cut range, gap range over the collapsed cells | `results/h21/h27-three-seed-seed-repeat/results.json` | post hoc, measured | S |
| 185 | 0.38, 0.57, 0.34 | 0.379969, 0.571945, 0.338955 | m23's ratio lead at a matched failing count: control (H21b), then one seed per pair and whole pairs on both pools | `results/h21/h27-three-seed-seed-repeat/results.json` | post hoc, measured | S |
| 186 | 0.63 | 0.632013 | m23's ratio lead at a matched failing count: control (H21b), then one seed per pair and whole pairs on both pools | `results/h21/h27-three-seed-seed-repeat/results.json` | post hoc, measured | S |
| 189 | 144 | 144 | rescorings per pool: 144 on H21b, 120 defined on two-seed H27 | `results/h21/metric-admission-sensitivity/sensitivity.json` | post hoc, measured | L |
| 190 | 7% | 0.0694444 | share of cells that keep each separation | `results/h21/metric-admission-sensitivity/sensitivity.json` |  | S |
| 191 | 94%, 75% | 0.9375, 0.75 | share of cells that keep each separation | `results/h21/metric-admission-sensitivity/sensitivity.json` |  | S |
| 192 | 10%, 10, 104, 91%, 95, 104, 75%, 42, 56 | 0.0961538, 10, 104, 0.913462, 95, 104, 0.75, 42, 56 | the same shares with repeated scorings merged | `results/h21/grid-shares-merged/counts.json` |  | S |
| 194 | 0.19 | 0.191384 | range of m23's ratio drop over the 13 one-factor cells | `results/h21/metric-admission-sensitivity/sensitivity.json` | post hoc, measured | L |
| 195 | 1.02 | 1.02347 | range of m23's ratio drop over the 13 one-factor cells | `results/h21/metric-admission-sensitivity/sensitivity.json` | post hoc, measured | L |
| 202 | 72, −0.001 | 72, -0.00142602 | D32 readings 1 and 2: cells with m23 ahead under A0, A1, A5; the A2 lead; cells with a clearing row, and by row | `results/h21/h27-three-seed-metric-admission/results.json` | post hoc, measured, descriptive | S |
| 203 | 118, 144 | 118, 144 | D32 readings 1 and 2: cells with m23 ahead under A0, A1, A5; the A2 lead; cells with a clearing row, and by row | `results/h21/h27-three-seed-metric-admission/results.json` | post hoc, measured, descriptive | S |
| 204 | 113, 19, 11 | 113, 19, 11 | D32 readings 1 and 2: cells with m23 ahead under A0, A1, A5; the A2 lead; cells with a clearing row, and by row | `results/h21/h27-three-seed-metric-admission/results.json` | post hoc, measured, descriptive | S |
| 205 | 49, 80, 61%, 78.5% | 49, 80, 0.6125, 0.784722 | B3-infraction, three-seed H27, merged and per cell | `results/h21/grid-shares-merged/counts.json` |  | S |
| 206 | 2.47, 2.60, 1.57 | 2.4702, 2.59773, 1.56558 | D32 readings 3 and 4 | `results/h21/h27-three-seed-metric-admission/results.json` | post hoc, measured, descriptive | S |
| 207 | 0.36, 0.64 | 0.36461, 0.638659 | D32 readings 3 and 4 | `results/h21/h27-three-seed-metric-admission/results.json` | post hoc, measured, descriptive | S |
| 208 | 0.3646 | 0.36461 | D32 readings 3 and 4 | `results/h21/h27-three-seed-metric-admission/results.json` | post hoc, measured, descriptive | S |
| 208 | 0.37 | text match | the superseded value quoted by the correction | `git:08705d11^:research/findings.md` |  | S |
| 209 | 0 | 0 | D32 readings 3 and 4 | `results/h21/h27-three-seed-metric-admission/results.json` | post hoc, measured, descriptive | S |
| 210 | −0.24, −0.15 | -0.24088, -0.145817 | D32 readings 3 and 4 | `results/h21/h27-three-seed-metric-admission/results.json` | post hoc, measured, descriptive | S |
| 213 | 0.190, 0.133 | 0.189961, 0.13297 | m23 and B3-behaviour, rank-averaged, H21b | `results/h21/pair-influence/influence.json` | post hoc, measured | S |
| 213 | +0.057, −0.004, +0.135 | 0.0569911, -0.00426494, 0.134909 | its pair-bootstrap interval | `results/h21/resample-key/resample-key.json` |  | S |
| 214 | 0 | 0 | the interval includes 0 | `results/h21/resample-key/resample-key.json` |  | S |
| 215 | 45%, 47% | 0.450976, 0.474437 | shares of the leads held by the top pair, the top 3 pairs; of m23's own score; of B3-infraction's lead (top-10, rank-averaged; the 6 is a share times 100) | `results/h21/pair-influence/influence.json` | post hoc, measured | S |
| 216 | 67%, 79% | 0.667661, 0.786686 | shares of the leads held by the top pair, the top 3 pairs; of m23's own score; of B3-infraction's lead (top-10, rank-averaged; the 6 is a share times 100) | `results/h21/pair-influence/influence.json` | post hoc, measured | S |
| 217 | 15%, 6, 8% | 0.147422, 6.41617, 0.0841421 | shares of the leads held by the top pair, the top 3 pairs; of m23's own score; of B3-infraction's lead (top-10, rank-averaged; the 6 is a share times 100) | `results/h21/pair-influence/influence.json` | post hoc, measured | S |
| 218 | +0.008 | 0.00832375 | m23's lead on two-seed H27, negative without f2d-32 | `results/h21/pair-influence/influence.json` |  | S |
| 221 | 49%, 65%, 1.09, 1.36 | 0.491065, 0.645266, 1.0889, 1.36007 | refit without f2d-86: shares, retention, refit noise | `results/h21/pair-influence-refit/refit.json` | post hoc, measured | S |
| 221 | 0.073, 0.444 | text match | best top-10 match on PedestriansOnRoad without and with the pair | `results/h21/pair-influence-refit/report.md` | post hoc, measured | S |
| 223 | 0.064, 0.097 | 0.0636134, 0.0967723 | refit without f2d-86: shares, retention, refit noise | `results/h21/pair-influence-refit/refit.json` | post hoc, measured | S |
| 223 | 5, 36 | 5, 36 | single refit removals that reverse the lead | `results/h21/pair-influence-refit/refit.json` |  | S |
| 228 | 0.032, 0.053, 0.24 | 0.0315582, 0.0530892, 0.241145 | D30: change without the top 3 pairs, half-widths, f2d-86's effect on the ratio | `results/h21/h27-pair-influence/results.json` | post hoc, descriptive, measured | S |
| 229 | 0.099, 0.144, 0.81 | 0.0986273, 0.143683, 0.808591 | D30: change without the top 3 pairs, half-widths, f2d-86's effect on the ratio | `results/h21/h27-pair-influence/results.json` | post hoc, descriptive, measured | S |
| 230 | 0.098 | 0.0978851 | D30: change without the top 3 pairs, half-widths, f2d-86's effect on the ratio | `results/h21/h27-pair-influence/results.json` | post hoc, descriptive, measured | S |
| 231 | +0.031, +0.038, +0.34 | 0.0310384, 0.038404, 0.344476 | effect of removing f2d-85 (influence with the sign turned) | `results/h21/h27-pair-influence/results.json` |  | S |
| 232 | −0.098, +0.098 | -0.0978851, 0.0978851 | influence of f2d-86 quoted by the correction (first printed with the removal sign) | `results/h21/h27-pair-influence/results.json` |  | S |
| 233 | 2.78 | 2.77792 | ratio and lead with and without all five PedestriansOnRoad pairs | `results/h21/h27-pair-influence/results.json` |  | S |
| 234 | 1.48, +0.085, −0.004 | 1.48265, 0.0849549, -0.0039605 | ratio and lead with and without all five PedestriansOnRoad pairs | `results/h21/h27-pair-influence/results.json` |  | S |
| 235 | 17, 21%, 45, 47% | 17.0603, 0.205942, 45.0976, 0.474437 | top pair's share of the lead: three seeds, then H21b (17 and 45 are shares times 100) | `results/h21/h27-pair-influence/results.json` |  | S |
| 238 | +0.090, +0.043 | 0.0902793, 0.0432148 | PedestriansOnRoad's part of the lead | `results/h21/h27-three-seed-unit-size/results.json` | post hoc, descriptive, measured | S |
| 238 | +0.085, +0.057 | 0.0849549, 0.0569911 | the lead on both pools | `results/h21/h27-pair-influence/results.json` |  | S |
| 238 | 5 | text match | size cuts and the top-10 metric | `results/h21/h27-three-seed-unit-size/report.md` |  | S |
| 239 | −0.16, 0.24 | -0.164793, 0.237454 | D36: shares of axes of 5 routes or fewer; the unit's share of m23's score; the supplier's part; the 10-route cut | `results/h21/h27-three-seed-unit-size/results.json` | post hoc, descriptive, measured | S |
| 239 | −0.17 | text match | the superseded value quoted by the correction | `git:08705d11^:research/findings.md` |  | S |
| 240 | −0.165, −0.1648 | -0.164793, -0.164793 | D36: shares of axes of 5 routes or fewer; the unit's share of m23's score; the supplier's part; the 10-route cut | `results/h21/h27-three-seed-unit-size/results.json` | post hoc, descriptive, measured | S |
| 241 | 0.57, 0.29 | 0.565426, 0.285274 | D36: shares of axes of 5 routes or fewer; the unit's share of m23's score; the supplier's part; the 10-route cut | `results/h21/h27-three-seed-unit-size/results.json` | post hoc, descriptive, measured | S |
| 241 | 5 | text match | size cuts and the top-10 metric | `results/h21/h27-three-seed-unit-size/report.md` |  | S |
| 242 | 0.655, 0.663, 0.089, 9 | 0.654545, 0.662706, 0.0888889, 9 | D36: shares of axes of 5 routes or fewer; the unit's share of m23's score; the supplier's part; the 10-route cut | `results/h21/h27-three-seed-unit-size/results.json` | post hoc, descriptive, measured | S |
| 242 | 4 | 4 | the H21b axis size and the unit's top-10 | `results/h21/h27-three-seed-unit-size/results.json` |  | S |
| 243 | 0.325 | 0.325146 | D36: shares of axes of 5 routes or fewer; the unit's share of m23's score; the supplier's part; the 10-route cut | `results/h21/h27-three-seed-unit-size/results.json` | post hoc, descriptive, measured | S |
| 243 | 0.444 | 0.444444 | the H21b axis size and the unit's top-10 | `results/h21/h27-three-seed-unit-size/results.json` |  | S |
| 243 | 4, 10 | text match | size cuts and the top-10 metric | `results/h21/h27-three-seed-unit-size/report.md` |  | S |
| 244 | 1.58, 2.10 | 1.58385, 2.09569 | D36: shares of axes of 5 routes or fewer; the unit's share of m23's score; the supplier's part; the 10-route cut | `results/h21/h27-three-seed-unit-size/results.json` | post hoc, descriptive, measured | S |
| 244 | 10, 10 | text match | size cuts and the top-10 metric | `results/h21/h27-three-seed-unit-size/report.md` |  | S |
| 247 | 25, 100 | 25, 100 | scenario classes and pairs | `results/h21/resample-key/resample-key.json` |  | S |
| 248 | −0.061, −0.133, +0.010 | -0.0606246, -0.133347, 0.00951991 | m23 minus B3-infraction, two-seed H27, scenario key | `results/h21/resample-key/resample-key.json` | post hoc, measured | S |
| 249 | +0.057, +0.007, +0.103 | 0.0569911, 0.00696387, 0.10347 | route key: m23 minus B3-behaviour on H21b; the ratio drop | `results/h21/resample-key/resample-key.json` | post hoc, measured | S |
| 250 | 0, 0.837, 0.107, 1.229 | 0, 0.836672, 0.107185, 1.22869 | route key: m23 minus B3-behaviour on H21b; the ratio drop | `results/h21/resample-key/resample-key.json` | post hoc, measured | S |
| 254 | 10 | 10 | D27's pair-key separations, lost under the scenario key by metric | `results/h21/h27-three-seed-resample-key/results.json` | post hoc, descriptive, measured | S |
| 255 | 5, 5 | 5, 5 | D27's pair-key separations, lost under the scenario key by metric | `results/h21/h27-three-seed-resample-key/results.json` | post hoc, descriptive, measured | S |
| 255 | 10, 25 | text match | top-10 metric; scenario classes | `results/h21/h27-three-seed-resample-key/report.md` |  | S |
| 257 | +0.67, −0.67, +1.44 | 0.670619, -0.674826, 1.44082 | m23 three seeds minus H21b, scenario key | `results/h21/h27-three-seed-resample-key/results.json` |  | S |
| 257 | −0.68 | text match | the superseded value quoted by the correction | `git:08705d11^:research/findings.md` |  | S |
| 258 | −0.6748 | -0.674826 | m23 three seeds minus H21b, scenario key | `results/h21/h27-three-seed-resample-key/results.json` |  | S |
| 261 | +0.059, +0.002, +0.148 | 0.0593078, 0.00227016, 0.147941 | query-mean minus B3-behaviour, scenario key, bootstrap median | `results/h21/h27-three-seed-resample-key/results.json` |  | S |
| 263 | 300 | 300 | N; m23's score; null A draws at or above it; draws; null B tail; best of 300 median | `results/h21/best-of-n-null/null.json` | post hoc, measured | S |
| 264 | 0.288, 0, 20,000, 4.6% | 0.2884, 0, 20000, 0.04635 | N; m23's score; null A draws at or above it; draws; null B tail; best of 300 median | `results/h21/best-of-n-null/null.json` | post hoc, measured | S |
| 265 | 300, 0.346 | 300, 0.345938 | N; m23's score; null A draws at or above it; draws; null B tail; best of 300 median | `results/h21/best-of-n-null/null.json` | post hoc, measured | S |
| 267 | 325 | text match | tries counted by VARIANTS.md (recounted by check_counts.py) | `docs/research/comparison-table.md` |  | S |
| 268 | 52, 26 | 52, 26 | synthesis: tries, families, tries that pool a new source, all tries, Wall's axis and match | `results/h21/method-search-synthesis-20261214/tally.json` | post hoc, descriptive, tallies | S |
| 269 | 50, 52 | 50, 52 | synthesis: tries, families, tries that pool a new source, all tries, Wall's axis and match | `results/h21/method-search-synthesis-20261214/tally.json` | post hoc, descriptive, tallies | S |
| 270 | 12, 0.529 | 12, 0.529412 | synthesis: tries, families, tries that pool a new source, all tries, Wall's axis and match | `results/h21/method-search-synthesis-20261214/tally.json` | post hoc, descriptive, tallies | S |
| 270 | 10 | text match | top-10 metric | `results/h21/method-search-synthesis-20261214/report.md` |  | S |
| 271 | 10 | text match | top-10 metric | `results/h21/method-search-synthesis-20261214/report.md` |  | S |
| 271 | 0.432, 0.395, +0.037 | 0.431684, 0.394647, 0.037037 | j138 and m23 on top-10 | `results/h21/j138/report-j138.json` | descriptive | S |
| 272 | −0.001, +0.327 | -0.00125683, 0.327381 | j138 and m23 on top-10 | `results/h21/j138/report-j138.json` | descriptive | S |
| 273 | 10 | text match | top-10 metric | `results/h21/method-search-synthesis-20261214/report.md` |  | S |
| 273 | 46 | 46 | rows below m23 on the unit; its share of the deficit; three orders; median distance from point to lower end | `results/h21/method-search-synthesis-20261214/tally.json` | tallies; extrapolation labelled | S |
| 274 | 82% | 0.816605 | rows below m23 on the unit; its share of the deficit; three orders; median distance from point to lower end | `results/h21/method-search-synthesis-20261214/tally.json` | tallies; extrapolation labelled | S |
| 275 | 7, 4, 4 | text match | m15's group sizes and the pairs in the 4-route group | `results/h21/method-search-synthesis-20261214/report.md` |  | S |
| 276 | 88 | text match | m15's group sizes and the pairs in the 4-route group | `results/h21/method-search-synthesis-20261214/report.md` |  | S |
| 277 | 0.217, 0.266, 0.288 | 0.216865, 0.266281, 0.288304 | rows below m23 on the unit; its share of the deficit; three orders; median distance from point to lower end | `results/h21/method-search-synthesis-20261214/tally.json` | tallies; extrapolation labelled | S |
| 280 | 0.090, 0.134 | 0.0901445, 0.133626 | H21b floor by route and with copies merged | `results/h21/seed-repeat-inflation/seed-repeat.json` |  | S |
| 282 | 0.134 | 0.134049 | rows below m23 on the unit; its share of the deficit; three orders; median distance from point to lower end | `results/h21/method-search-synthesis-20261214/tally.json` | tallies; extrapolation labelled | S |
| 282 | 0.13 | 0.134049 | the same distance, 'about' | `results/h21/method-search-synthesis-20261214/tally.json` |  | S |
| 289 | 1, 4 | text match | PCA arms and the interval reading of m40 | `results/h21/pca-solver-sensitivity/report.md` |  | S |
| 290 | 1.271, 1.252 | 1.27063, 1.25245 | D38: two-seed H27 ratios of m23 and m15-source, stored and exact PCA; the paired difference | `results/h21/pca-solver-sensitivity/results.json` | post hoc, descriptive, measured | S |
| 290 | 0 | text match | PCA arms and the interval reading of m40 | `results/h21/pca-solver-sensitivity/report.md` |  | S |
| 291 | 1 | text match | PCA arms and the interval reading of m40 | `results/h21/pca-solver-sensitivity/report.md` |  | S |
| 292 | 1 | text match | PCA arms and the interval reading of m40 | `results/h21/pca-solver-sensitivity/report.md` |  | S |
| 293 | 1.589, 1.330, −0.260, −0.483, −0.004 | 1.58943, 1.32952, -0.259908, -0.482883, -0.00352816 | D38: two-seed H27 ratios of m23 and m15-source, stored and exact PCA; the paired difference | `results/h21/pca-solver-sensitivity/results.json` | post hoc, descriptive, measured | S |
| 297 | 0, 357 | 0, 357 | failing test-pool routes with no infraction; failing routes | `results/h21/test-pool-local-checks/results.json` | post hoc, descriptive, measured | S |
| 306 | 7503305962 | text match | comment id of the request to Chris (the comment itself is on GitHub, not opened) | `docs/JOURNAL.md` | recorded | S |

| Line | Statement | What was tested | Source | Mark |
|---:|---|---|---|---|
| 5 | every number below is copied from them | most entries here read a file the header does not name | `research/findings.md` | T |
| 10 | is the only row whose interval clears B3-behaviour on SimLingo, TF++, UniAD and pooled | caption bold in all four cells; B3-infraction, the only other row clear on UniAD, includes 0 on SimLingo | `docs/research/comparison-table.md` | S |
| 15 | The finalists fell furthest and ended below the floor | are m23 and m40 the two lowest shares | `results/h21/chance-floor/chance.json` | W |
| 20 | m23 stays on top in most folds | winner in 2 of 3 folds | `results/h21/selection-inflation/inflation.json` | S |
| 25 | m23 wins no fold and its ingredient m15-source wins all three | fold winners | `results/h21/h27-selection-inflation/results.json` | S |
| 26 | m23 wins all three folds | m23_wins on the reports' units | `results/h21/h27-selection-inflation/results.json` | S |
| 29 | the same on each seed | leading term per seed | `results/h21/h27-m15-vs-m23/results.json` | S |
| 30 | m23 puts it third instead of second | position of the shared axis | `results/h21/h27-m15-vs-m23/results.json` | S |
| 56 | three seeds add no clear rise over either seed-29 pair, and the infraction log shows no seed-29 rise | paired intervals that include 0 | `results/h21/h27-seed-pairs/results.json` | S |
| 67 | leaving out any other unit keeps it | sign of the rise per left-out unit | `results/h21/h27-three-seed-unit-decomp/results.json` | S |
| 73 | Two of 33 counts and labels differ | facts_equal is 31 of 33 | `results/h21/d27-repro/compare.json` | S |
| 90 | every BCa upper end is unstable | all rows of all pools | `results/h21/bca-floor/ratios.json` | S |
| 101 | every single-pool BCa upper end is unstable | all rows of both pools | `results/h21/h27-three-seed-bca/results.json` | S |
| 121 | with stored axes held fixed all three methods are calibrated on m23's gap | fixed-axes calls, raw ends | `results/h21/paired-gap-double-bootstrap/results.json` | S |
| 131 | with fixed axes only the percentile method is calibrated | fixed-axes calls, raw ends | `results/h21/d42-seed-streams/results.json` | S |
| 139 | at equal frame budget, failed less | the shared budget was planned; the dry run fell short of it | `docs/prereg-closed-loop.md` | L |
| 181 | the floor carries the cut in every cell on both pools | carrier per cell | `results/h21/h27-three-seed-seed-repeat/results.json` | S |
| 189 | reverse no ordering | cells_with_reversal is empty | `results/h21/metric-admission-sensitivity/sensitivity.json` | S |
| 194 | never clears its interval | the score drop's interval includes 0 in all 13 one-factor cells | `results/h21/metric-admission-sensitivity/sensitivity.json` | S |
| 203 | No row clears B3-behaviour at the base | base_clears is empty | `results/h21/h27-three-seed-metric-admission/results.json` | S |
| 204 | m23 19, all under A5, query-mean 11, all weighted | admission and weighting of the clearing cells | `results/h21/h27-three-seed-metric-admission/results.json` | S |
| 216 | no single removal reverses it | single_flips of the rank-averaged and top-10 lead | `results/h21/pair-influence/influence.json` | S |
| 229 | re-evaluated admission gives the same labels | labels in mode R | `results/h21/h27-pair-influence/results.json` | S |
| 252 | The ties and most floor-ratio verdicts hold under all three units | do all statements that tie under the pair key also tie under the route key (m23 against B3-behaviour on H21b does not) | `results/h21/resample-key/resample-key.json` | W |
| 256 | holds under all three units | class of every floor ratio and ratio difference by key | `results/h21/h27-three-seed-resample-key/results.json` | S |
| 258 | it holds in four of six PCA arms | arms where m40's interval is above 1 | `results/h21/pca-solver-sensitivity/results.json` | S |
| 260 | Row orderings on three seeds hold under the pair key only | are any of the 10 separations kept under the route key (stored: 10 kept, 0 lost) | `results/h21/h27-three-seed-resample-key/results.json` | W |
| 261 | separation, query-mean above B3-behaviour | new separations under the scenario key: 1, marginal | `results/h21/h27-three-seed-resample-key/results.json` | S |
| 270 | None has a point estimate above m23 on the rank-averaged | rows above m23 | `results/h21/method-search-synthesis-20261214/tally.json` | S |
| 276 | The six rows that match m23 on that unit all hold that group | do all six rows hold the 4-route group (stored: 5; j138 holds its routes inside a 5-route group and scores 0.556, above m23's 0.444) | `results/h21/method-search-synthesis-20261214/tally.json` | W |
| 291 | clears 1 under four arms (exact PCA included) and includes 1 under seeds 2 and 3 | the same arms | `results/h21/pca-solver-sensitivity/results.json` | S |
