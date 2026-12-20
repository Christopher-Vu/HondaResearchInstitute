# Metric, unit-weighting and unit-admission sensitivity on H21b and H27 (report)

**Post hoc, exploratory, rescores only.** It follows `protocol.md` in this folder, which was committed (cc8f97a)
before `run.py` existed or any score here was computed. Stored axes only: no refit, `VARIANTS.md` unchanged, H27
still `no_conclusion`. Dev data only (SimLingo outcomes were read before any scoring). Every number below is
**measured** by `run.py` (`sensitivity.json`) unless marked "recorded".

## Answer

Under the locked rule, **the headline rankings are metric/admission sensitive on all three factors**: unit
admission, unit aggregation and metric all count as "sensitive". But **no ordering ever reverses**. In none of the
144 cells per pool is a pair separated in the opposite direction from the prereg cell, and no row that clears
B3-behaviour at the prereg cell falls below it. The sensitivity comes from separations near the edge that appear or
vanish. Two examples:

- On H21b, query-mean's lead over B3-behaviour (lower end +0.002 at the prereg cell) survives in only 10 of 144
  cells (6.9%).
- On H27, top-10 matching (with Jaccard or Dice) separates no pair at all.

The one stable headline is **B3-infraction above B3-behaviour**. It holds in 135 of 144 H21b cells (93.8%) and in 90
of 120 defined H27 cells (75.0%).

**The H21b-to-H27 drop of m23 keeps its direction; its size does not.** In all 13 one-factor cells defined on both
pools, m23's ratio to the random floor is lower on H27 than on H21b, and m23 falls more than B3-infraction (verdict
"drop robust"). But the size of the ratio drop runs from 0.19 to 1.02 (prereg 0.84). Neither drop is ever separated
from 0 by its pair-bootstrap interval:

- the score drop's interval excludes 0 in 0 of 120 cells;
- the drop beyond B3-infraction excludes 0 in 1 of 120 cells.

So the drop's direction is robust to these choices, but the drop is not shown under any of them.

## Locked verdicts (protocol, "Locked decision rule")

| Factor | One-factor cells defined | Cells with a change | Reversals | Verdict |
|---|---:|---:|---:|---|
| (a) unit admission | 5 (A4 only on H21b) | 5 | 0 | sensitive |
| (b) unit aggregation | 2 | 2 | 0 | sensitive |
| (c) metric and horizon | 7 | 7 | 0 | sensitive |
| **Overall** | | | | **metric/admission sensitive** |
| m23 drop (signs of ratio drop and drop beyond B3-infraction) | 13 on both pools | 0 | | **drop robust** |

A "change" means that, on either pool, the set of rows above B3-behaviour or the set of separated pairs differs from
the prereg cell, or that a drop sign differs. Every one-factor cell has at least one change, so each factor reaches
the "at least half" bar for "sensitive" without any reversal.

## Gates

- **Reproduction gate: passed (measured).** `run.py` asserts all of the following to 1e-9 before writing:
  - H21b: units, scores and floors against `score-seed0.json`, `chance.json` and `top10.json`.
  - H27: units, all six rows, the m23 interval and the floor against `read.json`.
  - Every row minus B3-behaviour, and all 15 row pairs, under J-RA10 and J-T10, against `top10.json`.
  - The A0 / W0 per-draw arrays against `score_views.pooled_row` on all 2,001 draws.
- **Independent check: passed (measured).** `check.py` imports neither `run.py` nor `score_views` nor `chance`. It
  recomputes the following and matches `run.py` everywhere (`check.json`):
  - unit admission for all six codes;
  - all 144 x 2 x 6 point scores (Python sets);
  - all floors, with the same best sizes;
  - every row-minus-B3-behaviour interval and both drop intervals in the 15 prereg and one-factor cells.

  Worst differences: points 1.1e-16, floors 5.6e-17, intervals 1.1e-16.

## Unit sets (measured)

A "failing pair" is a seed-stripped pair with at least one failing generalisation route of that type. Each type has
at most 10 pairs (Animals, BadParking, CustomObstacles) or 5 (the rest).

| Code | H21b | H27 |
|---|---|---|
| A0 prereg (>= 5 failing routes, 1.5x ratio, minus Wall) | 6: Animals, BadParking, CustomObstacles, FullyBlocked, PedestriansOnRoad, RightConstruction | 7: Animals, BadParking, ConstructionPedestrian, ConstructionPermutations, CustomObstacles, FullyBlocked, PedestriansOnRoad |
| A1 (>= 4 failing pairs) | 5: A0 minus RightConstruction (3 failing pairs) | 7: same as A0 |
| A2 (>= 6) | 2: BadParking, CustomObstacles | 1: CustomObstacles |
| A3 (>= 8) | 1: CustomObstacles | 1: CustomObstacles |
| A4 (>= 10) | 1: CustomObstacles | 0: undefined |
| A5 fixed nine, Wall included | 9 | 9 |

From A2 upward, the "ranking" is the ranking on one or two units, mostly CustomObstacles. That is a different
question from the prereg's, and B3-infraction dominates it (ratio 3.24 on H21b and 3.20 on H27 on CustomObstacles
alone).

## One-factor cells (measured)

"Above B3-beh" lists rows whose 95% pair-bootstrap interval against B3-behaviour lies above 0. "Other separations"
lists the other separated pairs. "Beyond B3-inf" is (m23 - B3-infraction) on H21b minus the same on H27, with its
paired 95% interval. Cell codes: admission / weighting / metric. J is Jaccard and D is Dice (F1). RA10 and RA5 are
the rank average over the first 10 and the first 5 axes. T5 and T10 are the best match among the first 5 and the
first 10 axes.

| Cell | Units H21b / H27 | Above B3-beh, H21b | Above B3-beh, H27 | Other separations, H21b | Other separations, H27 | m23 ratio H21b to H27 | Beyond B3-inf [95%] | Change |
|---|---|---|---|---|---|---|---|---|
| A0/W0/J-RA10 | 6/7 | query-mean, B3-inf | B3-inf | none | B3-inf > m23 | 2.11 to 1.27 | +0.036 [-0.041, +0.136] | prereg |
| A1/W0/J-RA10 | 5/7 | B3-inf | B3-inf | none | B3-inf > m23 | 1.93 to 1.27 | +0.012 [-0.069, +0.120] | h21b C1, h21b C2 |
| A2/W0/J-RA10 | 2/1 | none | B3-inf | B3-inf > query-mean, B3-inf > img-mean-allseq | m23 > m40, img-mean-allseq > m40, B3-inf > m40, B3-inf > query-mean, B3-inf > img-mean-allseq | 1.81 to 1.52 | +0.128 [-0.049, +0.298] | h21b C1, h21b C2, h27 C2 |
| A3/W0/J-RA10 | 1/1 | B3-inf | B3-inf | B3-inf > m23, m40, query-mean, img-mean-allseq | m23 > m40, img-mean-allseq > m40, B3-inf > m40, query-mean, img-mean-allseq | 1.71 to 1.52 | +0.027 [-0.127, +0.111] | h21b C1, h21b C2, h27 C2 |
| A4/W0/J-RA10 | 1/0 (undefined) | B3-inf | undefined | B3-inf > m23, m40, query-mean, img-mean-allseq | undefined | 1.71 to - | - | h21b C1, h21b C2 |
| A5/W0/J-RA10 | 9/9 | m23, B3-inf | B3-inf | none | none | 2.05 to 1.52 | +0.019 [-0.041, +0.097] | h21b C1, h21b C2, h27 C2 |
| A0/W1/J-RA10 | 6/7 | B3-inf | B3-inf | none | B3-inf > m23, B3-inf > m40 | 1.92 to 1.34 | +0.016 [-0.068, +0.111] | h21b C1, h21b C2, h27 C2 |
| A0/W2/J-RA10 | 6/7 | B3-inf | B3-inf | none | B3-inf > m23, B3-inf > m40 | 1.95 to 1.28 | +0.022 [-0.065, +0.116] | h21b C1, h21b C2, h27 C2 |
| A0/W0/J-RA5 | 6/7 | B3-inf | B3-inf | B3-inf > img-mean-allseq | B3-inf > m23, B3-inf > query-mean | 2.09 to 1.26 | +0.036 [-0.028, +0.109] | h21b C1, h21b C2, h27 C2 |
| A0/W0/J-T5 | 6/7 | B3-inf | B3-inf | B3-inf > m40, B3-inf > img-mean-allseq | B3-inf > m23 | 2.22 to 1.20 | +0.040 [-0.051, +0.159] | h21b C1, h21b C2 |
| A0/W0/J-T10 | 6/7 | query-mean, B3-inf | none | none | none | 2.09 to 1.29 | +0.037 [-0.081, +0.186] | h27 C1, h27 C2 |
| A0/W0/D-RA10 | 6/7 | query-mean, B3-inf | B3-inf | none | B3-inf > m23, B3-inf > m40 | 1.88 to 1.23 | +0.055 [-0.039, +0.153] | h27 C2 |
| A0/W0/D-RA5 | 6/7 | B3-inf | B3-inf | B3-inf > img-mean-allseq | B3-inf > m23, query-mean, img-mean-allseq | 1.88 to 1.24 | +0.054 [-0.028, +0.129] | h21b C1, h21b C2, h27 C2 |
| A0/W0/D-T5 | 6/7 | B3-inf | B3-inf | B3-inf > m40, B3-inf > img-mean-allseq | B3-inf > m23, m40, query-mean | 1.97 to 1.17 | +0.061 [-0.057, +0.186] | h21b C1, h21b C2, h27 C2 |
| A0/W0/D-T10 | 6/7 | query-mean, img-mean-allseq, B3-inf | none | none | none | 1.83 to 1.22 | +0.053 [-0.081, +0.200] | h21b C1, h21b C2, h27 C1, h27 C2 |

What the three factors do:

1. **Admission (a).** Moving from failing routes to failing pairs (A1) costs H21b one unit, RightConstruction, which
   has 8 failing routes but only 3 failing pairs. That alone removes query-mean's lead over B3-behaviour. Stricter
   thresholds (A2 to A4) leave one or two units, where B3-infraction separates above most rows. Scoring all nine
   types (A5) makes m23 clear B3-behaviour on H21b. This happens in no other one-factor cell. On H27 under A5, the
   separation of B3-infraction over m23 is lost.
2. **Aggregation (b).** Weighting units by failing routes (W1) or failing pairs (W2) gives more weight to the large
   units (CustomObstacles: 28 failing routes on H21b). On H21b this drops query-mean's lead. On H27 it adds
   B3-infraction above m40. B3-infraction's own ratio rises to 2.57-2.60 on H21b and to 2.08-2.13 on H27.
3. **Metric (c).**
   - Top-10 matching, Jaccard or Dice, separates nothing on H27. This repeats `top10-secondary` (recorded) and now
     holds under Dice too.
   - Under D-T10, img-mean-allseq clears B3-behaviour on H21b.
   - Horizon 5 (RA5, T5) adds separations of B3-infraction over the image and query rows.
   - Dice with the rank average (D-RA10) is the closest to the prereg. It changes only H27's separated pairs
     (it adds B3-infraction > m40).

## Full grid, 144 cells (descriptive; enters no verdict, measured)

| | H21b (144 defined) | H27 (120 defined; A4 undefined) |
|---|---|---|
| B3-infraction above B3-behaviour | 135 (93.8%) | 90 (75.0%) |
| query-mean above B3-behaviour | 10 (6.9%) | 0 |
| m23 above B3-behaviour | 11 (7.6%) | 0 |
| img-mean-allseq above B3-behaviour | 1 (0.7%) | 3 (2.5%) |
| B3-infraction above m23 | (not separated at the prereg cell) | 80 (66.7%) |
| Same set of separated pairs as the prereg cell | 9 (6.3%) | 7 (5.8%) |
| Cells with any reversal | 0 | 0 |

Added 2026-12-20 (review r38, r37 open item): with repeated scorings of one unit set merged
(`results/h21/grid-shares-merged/counts.json`), B3-infraction above B3-behaviour is 95 of 104 distinct cells on H21b
(91.3%) and 42 of 56 on H27 (75.0%), query-mean above B3-behaviour on H21b is 10 of 104 (9.6%), and B3-infraction above
m23 on H27 is 37 of 56 (66.1%). The per-cell counts above are unchanged.

m23's ratio to the floor ranges from 1.42 to 2.29 on H21b and from 1.17 to 1.76 on H27. Its ratio drop is 0.38 at
the median of the 120 cells defined on both pools, and positive in 117 of them (97.5%). The three exceptions are the
A3 / D-T5 cells (all three weightings), where the drop is -0.001, a tie on the single unit CustomObstacles.

m23 falls more than B3-infraction in 114 of the 120 cells (95.0%). The 6 exceptions are 5 A1 / W1 cells and 1
A1 / W2 cell, between -0.012 and -0.003. In the A3 / D-T5 cells this difference is +0.00009. Only one cell has an
interval above 0: A2 / W0 / J-RA5 (+0.006 to +0.304), which scores 2 units on H21b and 1 on H27. No multiplicity
correction is applied.

## What this means

- The prereg's partial order on these two pools rests on two kinds of claim:
  - B3-infraction above B3-behaviour, which most cells keep;
  - a few separations at the edge of their intervals, which most cells do not keep.
- Reading H21b's "query-mean clears B3-behaviour" or H27's "B3-infraction above m23" as findings would be reading the
  prereg's choices, not the data.
- The m23 drop from H21b to H27 points the same way under every choice tested here. But its size depends on the
  choices: 0.19 to 1.02 in ratio across the one-factor cells. It never clears its interval, so this check adds no
  support to selection inflation and takes none away.

## Limits

- Dev data only, two SimLingo pools whose outcomes were read before scoring; 100 pairs each.
- About 150 cells, each with 20 intervals and no multiplicity correction. The verdicts count changes per cell, so
  any edge separation flipping by chance counts as a change. This is why "sensitive" here means "edge separations
  move", not "the ranking is wrong".
- **A5 is an interpretation.** The task's "all 9 Fail2Drive types including decoys" was read as the nine types named
  or admitted on either pool, Wall included (protocol). The manifests hold 17 types; the 8 others were not scored.
- **No caption row, and img-mean-allseq instead of img-mean.** caption has no local axes on either pool, and the
  tagged `llm10` img-mean row has none either. img-mean-allseq stands in for it.
- **Floors and admission are fixed points.** Floors are not recomputed inside bootstrap draws, so ratios carry no
  interval here. Unit admission is fixed at the full pool, as in every recorded interval.
- **H21b's query-mean and img-mean-allseq** are the refit axes that passed `top10-secondary`'s gate, not axes stored
  under `results/h21/h21b/axes/`.
- The H27 caveats still apply: the unit set changed, and seed 28 drove on A5000s (`results/h27/report.md`).

## Deviations from the protocol

- `full_grid` also lists the cells with any reversal (none). It is descriptive and enters no verdict.
- `run.log` holds `run.py`'s console output.

## Commands

```bash
export PATH=/opt/miniconda3/bin:$PATH PYTHONPATH=src
export OMP_NUM_THREADS=3 MKL_NUM_THREADS=3 OPENBLAS_NUM_THREADS=3 VECLIB_MAXIMUM_THREADS=3
python results/h21/metric-admission-sensitivity/run.py > results/h21/metric-admission-sensitivity/run.log
python results/h21/metric-admission-sensitivity/check.py
python -m pytest -q results/h21/metric-admission-sensitivity/test_run.py
python scripts/check_sealed_imports.py
```
