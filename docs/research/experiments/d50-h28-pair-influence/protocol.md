# D50: does H28's caption lead rest on single Fail2Drive pairs? (protocol)

**Post hoc, descriptive.** Written 2026-12-24 by laptop worker 20261224-202403-11546 and committed alone, before `run.py` exists
and before any score of a reduced pool is computed. Standing backlog item 4. It rescores stored groups only: nothing is refit,
no row is added, chosen or tuned, and `VARIANTS.md` does not change. **It cannot change H28's locked `not_shown`** (protocol
7c8b2b77, result 6bbb8252), any locked secondary reading, any stored group or any bar. Dev data only; nothing reads
`gaps/sealed/` or any UniAD file. No file of H28, D46 or D48 is edited.

## Question

H28's locked read is caption minus B3-behaviour on the five-seed pool P5, +0.0208 [-0.0270, 0.0618], `not_shown`. D46 removed
seeds and units, and D47 looked at CustomObstacles. Nobody has removed pairs. How much of the point estimate +0.0208 rests on
single Fail2Drive pairs? This is the H27 check D30 (`results/h21/h27-pair-influence/`) applied to H28, with D30's method and
report format.

## Already known (read before this was written)

- `results/h28/read-s27-31.json`: every row's point score on P5, the seven primary units, caption minus B3-behaviour
  +0.020800 [-0.027037, 0.061781] and caption minus **B3-infraction -0.000169** [-0.038432, 0.036076]. So the B3-infraction
  contrast is already at or below zero on the full pool; see "Greedy set" below.
- `results/h28/report.md`, `check.md`, round 2; D46 (`results/h21/d46-h28-seeds-units/`): CustomObstacles carries the lead (share
  +0.027; -0.010 without the unit), no single seed does. D47's report. D48 (`results/h21/d48-h28-metric-interval/`): its BCa
  acceleration for this contrast on P5 is -0.015 (z0 -0.001). That acceleration is computed from the 100 leave-one-pair-out
  values under the "keep" reading below, but D48 stores only the acceleration, not the values.
- Code audit r37 (reverse tie order: +0.016) and code audit r38 (`results/h21/code-audit-20261224-r38.md`, the two readings).
- D30's report, protocol and labels on H27 (m23, not the caption row).
- **Not seen:** any leave-one-pair-out value, any greedy set and any reduced-pool score of any H28 row.

## Pool, rows and the scored quantity (H28's, unchanged)

| Item | Value |
|---|---|
| Pool | P5, seeds 27 to 31: `results/savio/f2d-h27/res-s27-31all/` (963 scored routes, 315 failing, 100 pairs), loaded as H28's `read.py` loads it, through D46's `load` (failing routes without frames dropped; none are) |
| Units | the seven primary units of `read-s27-31.json`, fixed (F2D_Animals, BadParking, CustomObstacles, FullyBlocked, PedestrianCrowd, PedestriansOnRoad, RightConstruction). No unit is readmitted or dropped after a removal; a unit left with no failing slice route scores 0 for every row, as the scorer does in a bootstrap draw |
| Caption row | round 1, the locked groups, `results/h28/axes-s27-31.json`: median over its 6 grouping runs of the run's mean over units |
| Rivals | B3-behaviour and B3-infraction, `results/savio/f2d-h27/axes-s27-31all/b3_behaviour.json`, `b3_infraction.json` |
| Metric | rank-averaged best match over k = 1..10 (`score_views.model_row_scores`, unchanged) |
| Quantities | **Q_b = caption minus B3-behaviour** (H28's primary number); Q_i = caption minus B3-infraction (descriptive) |
| Pair key | manifest `pair` with any `-sNN` stripped (prereg A1, `score_views.pair_key`). Removing a pair removes every scored route with that key: slice and twin, all five seeds |

Loading, units and scorer are imported (H28 `read.py` through D46's and D48's `run.py`), not rewritten.

## Which reading of "groups stay as on the pool"

Code audit r38 found that the phrase has two readings when routes leave the pool:

- **keep**: each row's first 10 distinct groups are taken on the full pool and stay in place; the removed pair's routes weigh 0.
  A group made only of that pair's routes stays in its rank and matches nothing. This is exactly how the locked bootstrap treats a
  pair that a draw does not pick, and how D48's jackknife builds its rows (`d48.leave_one_pair_out`).
- **restrict**: each group loses the removed routes first, then the first 10 distinct groups are taken, so an emptied group or one
  now equal to an earlier group is skipped and later groups move up. This is what a scorer fed the reduced pool does, and it is the
  reading of D30, the H21b pair study and D46.

**D50 uses `keep` as its reading**, because the brief asks that groups be kept as on the full pool and because it makes each
leave-one-pair-out value a point of the same function the locked interval resamples. **`restrict` is computed and printed beside
it in full** (both are cheap). The two readings give the same full-pool value. The plain reading says whether they agree.

## Analyses (both readings, both quantities)

1. **Leave one pair out.** For each of the 100 pairs p: Q(full minus p) and the shift `delta_p = Q(full) - Q(full minus p)`.
   Positive means p holds Q up. Also each row's own score without p, so a shift can be split into caption and rival. Reported: the
   five largest and five smallest shifts with their pairs and each pair's failing slice routes by unit; the minimum, median and
   maximum of Q(full minus p); how many pairs move Q at all (|delta| > 1e-12); and how many single removals take Q to zero or below.
2. **Greedy set.** Remove pairs one at a time; at each step remove the remaining pair whose removal (with those already removed)
   gives the lowest Q; stop at the first step where Q <= 0. Ties (equal to 12 decimals) go to the smaller N in `f2d-N`. Reported: the
   set, its size, and Q after each step. Greedy gives an upper bound on the smallest such set, not the true minimum.
   **For Q_i, whose full value is already <= 0, the set to reach zero or below is empty (size 0).** The mirror is reported instead:
   the greedy set whose removal turns Q_i above 0 (largest Q at each step, stop at the first Q > 0). This is disclosed as close to
   trivial: Q_i sits 0.0002 below 0.
3. **D30's labels, descriptive.** Pairs ranked by delta (largest first, same tie rule); the top 1, 2 and 3 removed together and
   scored once: `drop_k = Q(full) - Q(full minus top k)`. With h = half the width of the locked interval in `read-s27-31.json`
   (Q_b: 0.04441; Q_i: 0.03725): **one pair** if drop_1 > h; **two or three pairs** if drop_1 <= h and drop_3 > h; **spread** if
   drop_3 <= h. D30's share band, `share_k = drop_k / Q(full)`: single-pair if share_1 >= 0.5, few-pair if max(share_2, share_3)
   >= 0.5, distributed otherwise. A quantity with Q(full) <= 0 is labelled "no lead" under both rules, as in D30.
4. **CustomObstacles pairs, descriptive** (D46's carrier unit; D30 did the same for PedestriansOnRoad): every pair with at least
   one failing CustomObstacles slice route on P5, with its failing routes, its shift on Q_b and its rank among the 100, and the
   joint removal of all of them.

Nothing here computes an interval under removal or corrects for multiplicity.

## Gate (run.py writes nothing else if it fails)

- The full-pool recomputation of Q_b must equal `read-s27-31.json` `caption_minus.B3_behaviour.delta` (+0.020800) to **0.0001**;
  else the run stops and the report says so. The same check is applied to Q_i and to the three rows' rank-averaged scores
  (`rows[...]["rank_averaged"]`). The largest difference is printed.
- The keep and restrict readings give the same full-pool Q_b and Q_i (to 1e-12), and the keep reading's 100 leave-one-pair-out
  rows equal D48's jackknife weight rows.
- Layout: 100 pair keys, 963 scored and 315 failing routes.

## Test

`tests/test_d50_h28_pair_influence.py`: the gate passes, and for one dropped pair (the top pair under `keep`) the value is
recomputed by hand under both readings from `score_views.rank_averaged_best_match` on plain route sets (no weights, no scorer
arrays), to 1e-12.

## How the outcome is described (fixed now)

- **Rests on one pair** if some single removal takes Q_b to zero or below (greedy size 1); **rests on a few pairs** if the greedy
  size is 2 or 3; **spread** if it is 4 or more. This is a description of fixed-group arithmetic, not a test. The size is given
  beside the number of pairs with a failing route on P5.
- The two readings **agree** if they give the same greedy size class and the same top pair; otherwise the report names the
  difference. D50's reading is `keep`; a different `restrict` result is reported, not chosen.
- The report proposes, not applies, one line for `research/findings.md` and one for Appendix E of `docs/mock-paper/neurips/`,
  labelled post hoc and descriptive.

## Limits known in advance

- Post hoc: H28's read, D46, D48 and both code audits were known first.
- Groups are held fixed; refitting (D30's H21b refit study found it moves leads more than pairs do) is not run.
- A pair's five seed copies leave together, so one scenario cannot be told from five correlated drives.
- Greedy and top-k sets are searched step by step or ranked from single shifts; neither is the exact smallest set.
- The lead is smaller than h, so a removal that wipes it out can still be inside its sampling noise; h is a scale, not a test.
- SimLingo, one pool, one description round; the test pools and other models are not covered.

## Cost and files

Laptop CPU, under a minute (estimate). Code `results/h21/d50-h28-pair-influence/run.py`, outputs `results.json`, `lopo.csv`,
`run.log`, report `report.md`; test `tests/test_d50_h28_pair_influence.py`.

    PYTHONPATH=src /opt/miniconda3/bin/python results/h21/d50-h28-pair-influence/run.py > results/h21/d50-h28-pair-influence/run.log
