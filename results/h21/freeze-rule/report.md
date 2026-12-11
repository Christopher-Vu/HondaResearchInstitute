# Which H21b score, and which margin over m23, should freeze a new method? (report)

**Post hoc, exploratory, descriptive.** Protocol: `protocol.md` (39c90c1), committed before `run.py` existed and
before any number here was computed. Code: `run.py` and `tests/test_freeze_rule.py` (da1492c). Outputs:
`freeze.json`, `run.log` (7547349). Independent recount: `check.py` (e1e17ab). Every number below is **measured**
by that run unless marked otherwise. The 24 rows' H27 scores were already known before the protocol, so this is
post hoc. It chooses no method, changes no locked reading (H27 stays `no_conclusion`), and is a rescore, so
VARIANTS.md's count stays 273.

## Answer

- **By the protocol's rule, the 24 rows do not decide the freeze score.** No candidate passes, because no rule
  froze any row. On every candidate score, none of the 23 rows has an H21b pair-clustered 95% interval against m23
  that lies wholly above 0. The highest lower ends are −0.004 (three-unit score), −0.29 (floor ratio), 0.000
  (three-unit without PedestriansOnRoad; j19's lower end is exactly 0, which is not above 0) and −0.004 (per-unit
  median). So the default rule and the leave-one-row-out fitted rule each freeze 0 rows on every candidate: 0 hits,
  0 false freezes. The fitted bar on all 23 rows is 0 for every candidate.
- **This means an interval-gated freeze against m23 would have frozen nothing that the searches have produced.**
  The H21b floor-ratio margin over m23 has a median interval width of 1.59 floor-ratio units across the 23 rows,
  and the largest lead seen is +0.40 (j68). With 100 pairs, H21b cannot separate any logged row from m23 on the
  primary metric.
- **Rank transfer (measured, row bootstrap, 2,000 draws, seed 0):**

  | Candidate | Spearman H21b to H27 |
  |---|---|
  | A. Three-unit score (VARIANTS.md, current practice) | 0.21 [−0.25, 0.59] |
  | B. Floor ratio (rank-averaged, primary units) | **0.78 [0.47, 0.92]** |
  | C. Three-unit score without PedestriansOnRoad | 0.54 [0.02, 0.87] |
  | D. Per-unit median margin (rank-averaged, primary units) | −0.69 [−0.89, −0.35] |

  A and B reproduce the stored rank-transfer values exactly. B and C have intervals wholly above 0; D's lies wholly
  below 0, so on these rows the per-unit median margin reverses order between pools. Why D reverses was not
  investigated.
- **Descriptive, not part of the reading: the point rule.** If the interval gate is dropped and a row is frozen when
  its H21b point margin over m23 is above the fitted bar, only the floor ratio freezes rows with no false freeze
  under leave-one-row-out: j68, B3-infraction and query-mean, all three with a positive H27 margin over m23. With 10
  of the 23 rows positive on H27, three random picks would all be positive with chance 0.068. The three-unit score
  freezes nothing under leave-one-row-out (its three point leaders, j51, j53 and j68, tie at +0.037, and j51 and j53
  fell below m23 on H27, so the fitted bar blocks all three). C freezes j38 and j62 (one false freeze, j62); D
  freezes j68, j44, j50 and query-mean (one false freeze, j50).
- **No line goes into `research/findings.md`**, because the reading rule gives no clear answer. What the numbers
  suggest, without the rule's backing: the floor ratio is the only candidate that both transfers rank and, on point
  margins, froze only rows that held up on H27; and any interval-gated freeze against m23 on H21b needs either a
  larger pool or a much larger lead than any search has produced.

## Correction to the protocol's disclosure

The protocol said it was "already known that most rows beat m23 on H27". That was a misreading of the
rank-transfer-why intercept (+0.30 at an H21b margin of 0, while most rows sit below m23 on H21b). Measured: **10 of
the 23 judged rows** have a positive H27 primary margin over m23 (j68, j66, j42, j38, j44, m40, j09, B3-infraction,
query-mean, img-mean-allseq), and 1 of 23 (B3-infraction, +0.62 [+0.19, +1.22] floor-ratio units) clears m23 on H27
with its interval above 0. So a positive H27 margin over m23 is not a low bar for these rows. Nothing in the
protocol's rules depended on that sentence.

## Gate (passed, measured)

From draw 0 of the pair bootstrap, every row's VARIANTS.md score, rank-averaged primary mean and floor ratio on
both pools equal `rank-transfer.json`. The largest difference is 2.8e-17 (limit 1e-9). Both stored Spearman values
(0.2073 and 0.7771) are reproduced exactly. A second run wrote a byte-identical `freeze.json`. `check.py` rebuilt
every candidate's point margin on both pools from the per-unit scores in `../rank-transfer-why/why.json` (a
separate run), and recounted the four rhos, the base rate, and the default, leave-one-row-out and point-rule counts
and chances without numpy, scipy or `run.py`'s code. All match to 1e-9.

## Full counts (measured)

Leave-one-row-out, primary outcome (H27 rank-averaged primary margin over m23 above 0; base rate 10 of 23):

| Candidate | Max H21b lower end | Frozen (default / LOO) | Hits | False freezes | Point rule LOO: frozen, hits, false |
|---|---|---|---|---|---|
| A | −0.004 | 0 / 0 | 0 | 0 | 0, 0, 0 (bar 0.037) |
| B | −0.294 | 0 / 0 | 0 | 0 | 3, 3, 0 (bar 0) |
| C | 0.000 | 0 / 0 | 0 | 0 | 2, 1, 1 (bar 0.032) |
| D | −0.004 | 0 / 0 | 0 | 0 | 4, 3, 1 (bar 0.001) |

The secondary outcomes (own score on H27 above 0: base rates 17, 10, 1 and 9 of 23 for A to D; clear on H27: 1 of
23) also freeze 0 rows on every candidate, since freezing depends only on the H21b lower end. The default point rule
(bar 0, nothing fitted) freezes 3, 3, 6 and 5 rows, with 2, 0, 5 and 1 false freezes.

Median H21b interval width against m23 across the 23 rows: A 0.31, B 1.59, C 0.12, D 0.067 (each in its own units).
C's margins are mostly exactly 0, because Wall and CustomObstacles take the same value for most rows.

## Deviations

- **`nice` was refused** by the sandbox (`setpriority: Operation not permitted`); the run went at normal priority
  and took 2.9 s.
- The interval widths, the default point-rule counts and the list of rows positive on H27 were computed after the
  run from `freeze.json`; they are descriptive and do not enter the reading.

## Limits

- 24 rows, not independent: 17 of the 20 searched rows pool their axes with the same whole-route L8 view, and many
  share the L8 50-frame window input. Near-copies count as separate rows (j51 and j53 have identical H21b margins).
- The searched rows were selected on H21b, so their H21b margins are selected high; even so, none clears m23.
- The H27 outcomes were known before the protocol. The point-rule pattern (floor ratio 3 of 3) is a description of
  known rows and must be tested on rows never scored on H27.
- Margins are against m23 only, which fell furthest of the 24 on H27; another reference row would give other counts.
- Pools differ in seeds per pair (3 against 2), primary units (6 against 7) and GPUs. Only SimLingo is tested.

## Commands

```bash
export PATH=/opt/miniconda3/bin:$PATH
PYTHONPATH=src python -m pytest -q tests/test_freeze_rule.py tests/test_rank_transfer_why.py tests/test_rank_transfer.py
PYTHONPATH=src python scripts/check_sealed_imports.py
nice -n 10 env PYTHONPATH=src python results/h21/freeze-rule/run.py   # nice refused here; ran unprioritised
python results/h21/freeze-rule/check.py
```
