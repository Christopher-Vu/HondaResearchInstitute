# D31: resampling unit on the three-seed H27 pool (protocol)

**Post hoc, exploratory, descriptive.** Written 2026-12-19 by laptop worker 20261219-193836-17155 and committed
before `run.py` exists and before any number in this folder is computed. It rescores stored axes: nothing is refit,
tuned or chosen, `VARIANTS.md` does not change, H27's locked reading stays `no_conclusion` (`results/h27/report.md`)
and m23 stays frozen. Dev data only; nothing reads `gaps/sealed/` or any UniAD file. Standing backlog item 4.

## Question

`results/h21/resample-key/` (protocol e678768) asked whether H21b's and two-seed H27's interval verdicts hold when the
bootstrap draws single routes or CARLA scenario classes instead of Fail2Drive pairs, and read "key-sensitive".
D27 (`results/h21/h27-three-seed-robust/`, protocol 40294856) then reran three two-seed checks on the three-seed H27
pool under the pair key only. This asks the resample-key question of D27's three-seed intervals: which of them keep
their verdict under the scenario key (coarser) and the route key (finer)?

## What was already seen before this protocol (disclosure)

- Both reports and stored results of `resample-key` and D27, including D27's separated pairs and the m23 three-seed
  minus H21b difference +0.67 [−0.21, +1.38] (pair key).
- `results/h27/report.md` (three-seed read) and `research/findings.md`.
- The cluster structure only, read from the manifests to write this file: on the three-seed pool every pair's slice
  routes carry one non-null `scenario`; there are 25 scenario classes holding 1 to 10 pairs; and the pair-to-scenario
  map equals H21b's (100 pairs each), so the scenario key gives both pools the same 25 sorted clusters. 589 scored
  routes on three seeds, 593 on H21b. No score, floor or interval under the route or scenario key on the three-seed
  pool has been computed.

## Inputs

| Pool | Routes and outcomes | Axes | Rows |
|---|---|---|---|
| H27, three seeds (27 to 29) | `results/savio/f2d-h27/res3/` (589 routes, 188 failing, 100 pairs) | `results/h27/axes3/` | the seven of `top10-secondary`: m23, m40, j09, query-mean, img-mean-allseq, B3-behaviour, B3-infraction |
| H21b (seeds 24 to 26), for the paired difference and a gate | `results/h21/h21b/` | `results/h21/h21b/axes/` | m23, m40, j09, B3-behaviour, B3-infraction |

- **Scored routes:** `score_views.load_model`. **Units:** each pool's primary units (`units_rule` admitted minus
  Wall), held fixed in every draw: the five of `read3.json` on three seeds, H21b's six. A unit whose failing slice
  routes are all absent from a draw scores 0 for every row and for the floor in that draw.
- **Metrics:** rank-averaged and top-10 best match, fixed mean over units (`score_views.pooled_row`, Jaccard weighted
  by draw counts).
- **Floor:** rank-averaged best-size null-2 floor, as in `floor-ratio-ci` and `resample-key`: draw 0 by
  `chance.method_free_floor(…, 2000, 0)`, draw b by `floor-ratio-ci`'s `weighted_floor` with
  `numpy.random.default_rng((1, b))`. Ratio = rank-averaged score / floor, per draw. No top-10 floor interval.

## The three keys

Imported unchanged from `results/h21/resample-key/run.py`: `cluster_labels`, `cluster_weights`, `slice_scenarios`.

| Key | Derivation | Three-seed H27 clusters | H21b clusters |
|---|---|---:|---:|
| route | route `id` | 589 | 593 |
| pair | `pair` with `-sNN` stripped (`score_views.pair_key`) | 100 | 100 |
| scenario | the `scenario` field of the pair's slice routes | 25 | 25 |

2,000 draws per key and pool, `numpy.random.default_rng(0)` over the sorted clusters, a row of ones first as draw 0
(the full pool). The pair key is `score_views.build_pool(…, 2000, 0)` exactly (asserted). Percentile 95% interval
over draws 1 to 2,000; the point is draw 0; the bootstrap median is reported beside it.

**The paired difference across pools** (three-seed minus H21b, draw b minus draw b): under the pair and scenario keys
both pools hold the same sorted clusters, so draw b gives each cluster the same count in both (joint draws; asserted).
Under the route key the pools hold different routes, so the draws are independent, as in `resample-key`'s D5.

## Cells (all computed under each of the three keys)

| Family | Cells | Null | Count per key |
|---|---|---|---:|
| **A, against B3-behaviour** | each of the six other rows minus B3-behaviour, rank-averaged and top-10 (D27 Part B's `minus_B3_behaviour`) | 0 | 12 |
| **B, pairwise** | all 21 row pairs, in `top10-secondary`'s `itertools.combinations` order (A minus B), rank-averaged and top-10 | 0 | 42 |
| **C, floor** | C1-C4: three-seed floor ratio of m23, m40, B3-infraction, B3-behaviour; C5-C8: three-seed minus H21b floor ratio of the same rows (C5 is m23) | 1 for C1-C4, 0 for C5-C8 | 8 |

Family A is family B's 12 cells that involve B3-behaviour, oriented as row minus B3-behaviour (one flips sign:
B3-infraction). It is read on its own because D27 Part B3 reads it; it is not counted twice in the overall reading.
Also reported per key, outside every rule: the floor's own interval; bootstrap median minus point for every ratio
and for the floor (the known low bias of these percentile intervals); the largest share of draws in which a unit is
absent; the cluster sizes.

## Reproduction gates (`run.py` asserts all of it to 1e-9 before writing anything)

1. **D27, pair key, three seeds** (`results/h21/h27-three-seed-robust/results.json`):
   - Part A: the floor summary and the four rows' ratio summaries (point, median, interval) equal `A.three_seed`;
     H21b's equal `A.h21b`; each row's three-seed minus H21b summary equals `A.rows.<row>.three_minus_h21b`.
   - Part B: every row's score under both metrics and every `minus_B3_behaviour` (delta, interval) under both metrics
     equal `B.three_seed.rows`; all 21 pairs (delta, interval, `separated`) under both metrics equal
     `B.three_seed.pairs`; the units equal `B.three_seed.units`.
2. **resample-key, H21b, every key** (`results/h21/resample-key/resample-key.json`): under each of route, pair and
   scenario, H21b's cluster count, floor summary and the ratio summaries of m23, m40, j09, B3-behaviour and
   B3-infraction equal `by_key.h21b.<key>`, and H21b's m23 − B3-behaviour and m23 − B3-infraction (score) median and
   interval equal statements D1 and D2 under that key. This checks the route and scenario key construction end to end
   on a pool whose answer is recorded.
3. **Points are key-free:** every row's score under both metrics, every ratio and the floor at draw 0 are equal under
   all three keys, on both pools.
4. **Structure:** cluster counts 589 / 100 / 25 on three seeds; the pair-key weights equal `build_pool`; the two
   pools' pair-to-scenario maps are equal and both pools' sorted clusters are equal under the pair and scenario keys.

If any gate fails, nothing is written and the report says which.

## Locked classification rule

`resample-key`'s rule, applied by its own functions imported unchanged (`cell`, `compare_with_pair`, `reading`,
`interval_class`, `deciding_end`), each family compared within itself:

- **Class** against the null v: "above" if the lower end > v, "below" if the upper end < v, else "includes".
- **Verdict change under key k:** the class under k differs from the class under the pair key (the reference, which
  is D27's recorded interval).
- **Marginal:** a verdict change is marginal when, under k or under the pair key, the end that decides the class lies
  within δ of v, with δ = 0.025 × the width of that cell's pair-key interval.
- **Direction change under k:** the bootstrap median under k lies strictly on the other side of v from the point.
- **Reading** of a set of cells under a set of keys: "robust to the resampling unit" if no cell changes verdict or
  direction; "key-sensitive" if at least one non-marginal verdict change or one direction change occurs; "no clear
  verdict" if every change is marginal.

Readings reported: for each family (A, B, C) under route alone, scenario alone and both; and **overall** over the 50
distinct cells of families B and C under both alternative keys. The overall reading is this study's answer.

**D27's separated pairs.** D27's `results.json` records 5 separated pairs under the rank-averaged metric and 5 under
top-10, 6 distinct pairs in all (the D27 report's table prints those 6 plus B3-infraction − B3-behaviour; its
B3-infraction − img-mean-allseq top-10 interval, lower end −0.001, is not separated). Gate 1 asserts these sets. For
each of these 10 cells and each alternative key the report gives "kept" (same class), "lost" (now includes v; with
its marginal flag) or "flipped" (opposite class), and lists any pair separated under an alternative key and not under
the pair key ("new"). The count kept under the scenario key, per metric, is the direct answer to "which survive".

**Two-seed beside three-seed (descriptive, no rule).** For the H27 cells that `resample-key` also computed on two
seeds (m23 − B3-behaviour and m23 − B3-infraction rank-averaged, the floor ratios of m23, m40, B3-behaviour and
B3-infraction, and the H21b-to-H27 m23 ratio change), the report prints the recorded two-seed class beside the
three-seed class under each key. The cross-pool change has opposite signs in the two studies (H21b minus two-seed
H27 there, three-seed H27 minus H21b here) and different matching (H21b against two seeds, not equal size); this is
stated beside it.

**Findings line.** `research/findings.md` gets one line only if the overall reading is a clear verdict ("robust" or
"key-sensitive"), as in `resample-key`. "No clear verdict" adds nothing there.

## Limits, known now

- **Post hoc.** D27's pair-key intervals and `resample-key`'s two-seed key-sensitivity were known first.
- **The route key ignores known dependence.** Seed copies of a pair, and a slice with its twin, fail together
  (`seed-repeat-inflation`), so route-key intervals are expected to be too narrow; they are reported because the task
  asks for them and are not evidence for a separation.
- **25 scenario clusters of 1 to 10 pairs is few.** Percentile cluster bootstraps with few unequal clusters tend to
  under-cover; units sit in one to a few scenarios, so a unit is absent from many draws and scores 0 for every row,
  which pulls contrasts toward 0 and the floor down. A scenario-key interval can therefore be narrower than the
  pair-key one without being more certain.
- **Ratio intervals are biased low** (a resampled pool holds fewer distinct failing routes, so its floor rises). No
  correction is applied; median minus point is reported per key.
- **Axes and units are held fixed,** so fit noise is left out (D27 did not refit either).
- **H21b is in-sample for m23 and m40.** No multiplicity correction; 50 cells under two alternative keys make at least
  one change likely by chance, which is why the family readings and the D27 survival counts are reported beside the
  overall reading. No claim rests on one interval.

## Code and outputs

- `run.py` in this folder, one command. It imports `resample-key/run.py` and `top10-secondary/run.py` and the
  scorers and copies none of them. New code: scoring seven rows and both metrics under a key, the gates, the cell
  families, the survival table.
- `tests/test_h27_three_seed_resample_key.py`: the cluster key construction on the real manifests (counts, equal
  scenario maps, pair weights equal `build_pool`, joint draws), the gate comparisons on hand numbers (a perturbed
  value fails), the family cell counts and the survival labels.
- `results.json` (every cell under every key, gates, readings), `run.log`, `report.md`.

```bash
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 PYTHONPATH=src
/opt/miniconda3/bin/python results/h21/h27-three-seed-resample-key/run.py > results/h21/h27-three-seed-resample-key/run.log
```
