# Does a method's rank on H21b predict its rank on H27? (report)

**Post hoc, exploratory, descriptive.** Protocol: `protocol.md` (426a433), committed before any H27 fit of a
searched row. Code: `run.py` (58a00d1). Outputs: `rank-transfer.json`, `h27-axes/`, `run.log` (ec09af8);
independent recount `check.py` (8a75ec2). Every number below is **measured** by that run unless marked otherwise.
These are rescores of logged rows, not tries: VARIANTS.md's count stays 271. H27's locked `no_conclusion` is
unchanged, and nothing here selects a method.

## Answer

- **By the protocol's rule: no conclusion, because the two scores disagree.** On the VARIANTS.md score (top-10
  best match on CustomObstacles, PedestriansOnRoad and Wall), Spearman's rho between H21b and H27 is **0.21,
  95% interval [−0.25, 0.59]**, which contains 0. On the floor ratio (rank-averaged best match on each pool's
  primary units over the random floor), rho is **0.78 [0.47, 0.92]**, wholly above 0.
- **An H21b lead shrinks more than the rest, on both scores** (the second part of the rule). The H21b top 5
  lose 0.091 more VARIANTS.md score than the other 19 rows [0.018, 0.158], and 0.30 more floor ratio
  [0.17, 0.45].
- In plain words: the broad order of methods (baselines, middling rows, strong rows) carries over from H21b to
  H27 when it is measured on many units. The order among the top rows on the three units the search was tuned on
  does not carry over, and whatever ranks first on H21b loses the most on H27. So an H21b lead on the VARIANTS.md
  score is weak evidence of an H27 lead.

## Candidate set and gates

24 rows: the 20 best H21b rows in VARIANTS.md, plus B3-behaviour, B3-infraction, query-mean and img-mean-allseq.
Caption was skipped (no caption axes exist locally for either pool). **No row was dropped.** Each of the 17 new
H27 fits took 1.0 to 6.3 s, except j36 at 25.4 s (limit 300 s). m23, m40 and j09 use their recorded H27 axes.

**All gates passed (measured):**
- H21b rescores equal the recorded `mean_best` of all 20 searched rows; the largest difference is 1.1e-16 (limit
  1e-6). Every rescore also rounds to its 3-decimal VARIANTS.md figure.
- Floors equal the recorded ones to 1e-9: H21b 0.090144, H27 0.098500.
- The rank-averaged scores of the seven rows already scored on both pools equal `top10-secondary/top10.json` to
  1e-9.
- route-L8 refit on H27 equals the recorded `results/h27/axes/route-L8.json`.
- A second run from scratch (H27 axes deleted and refit) gave identical axes, scores and statistics.

## Scores

| Row | VARIANTS.md score, H21b | H27 | Floor ratio, H21b | H27 |
|---|---:|---:|---:|---:|
| j51 | 0.432 | 0.269 | 1.76 | 1.25 |
| j53 | 0.432 | 0.269 | 1.76 | 1.21 |
| j68 | 0.432 | 0.436 | 2.51 | 2.00 |
| m23 | 0.395 | 0.238 | 2.11 | 1.27 |
| j66 | 0.358 | 0.324 | 2.09 | 1.44 |
| j46 | 0.347 | 0.233 | 1.24 | 1.18 |
| j42 | 0.330 | 0.440 | 1.94 | 1.52 |
| j38 | 0.327 | 0.224 | 1.54 | 1.52 |
| j44 | 0.316 | 0.437 | 2.02 | 1.50 |
| j50 | 0.316 | 0.280 | 1.66 | 1.23 |
| j18 | 0.315 | 0.244 | 1.62 | 1.21 |
| j19 | 0.315 | 0.244 | 1.44 | 1.16 |
| j48 | 0.311 | 0.274 | 1.64 | 1.20 |
| m40 | 0.310 | 0.299 | 1.86 | 1.38 |
| j32 | 0.310 | 0.233 | 1.45 | 1.10 |
| j62 | 0.309 | 0.251 | 1.70 | 1.15 |
| j58 | 0.308 | 0.252 | 1.26 | 1.15 |
| j31 | 0.306 | 0.234 | 1.42 | 1.08 |
| j09 | 0.298 | 0.415 | 1.48 | 1.62 |
| j36 | 0.295 | 0.277 | 1.43 | 1.19 |
| B3-infraction | 0.287 | 0.312 | 2.38 | 1.89 |
| query-mean | 0.281 | 0.315 | 2.32 | 1.70 |
| img-mean-allseq | 0.156 | 0.186 | 1.81 | 1.66 |
| B3-behaviour | 0.152 | 0.224 | 1.48 | 1.19 |

## Statistics (2,000 bootstrap draws over rows, seed 0; no draw was undefined)

| | VARIANTS.md score | Floor ratio |
|---|---|---|
| Spearman rho, 24 rows | 0.21 [−0.25, 0.59] | 0.78 [0.47, 0.92] |
| Kendall tau-b, 24 rows | 0.12 [−0.20, 0.42] | 0.60 [0.33, 0.80] |
| Spearman, 20 searched rows only | 0.10 [−0.32, 0.51] | 0.67 [0.26, 0.89] |
| Mean drop, H21b top 5 | 0.102 | 0.62 |
| Mean drop, other 19 | 0.012 | 0.32 |
| Top 5 minus rest | 0.091 [0.018, 0.158] | 0.30 [0.17, 0.45] |
| H21b top 5 still in H27 top 5 | 2 of 5 (j66, j68) | 3 of 5 (B3-infraction, j68, query-mean) |
| Expected if H27's order were random; chance of at least that many | 1.04; 0.27 | 1.04; 0.042 |

The collapse of rows with identical H21b axes removed none (j51, j53 and j68 tie on the three named units but
differ in their other axes), so that sensitivity equals the main row up to bootstrap noise (rho 0.21 [−0.24,
0.58] and 0.78 [0.47, 0.93]). `check.py` recounted rho, tau, retention and both mean drops without scipy or
`run.py`'s code; all match to 1e-9.

Descriptive points (measured):
- The three tied H21b leaders split on H27. j68 holds (0.432 to 0.436), and j51 and j53 both fall to 0.269.
- Three rows that ranked low or middling on H21b rise to the H27 top on the VARIANTS.md score: j42 (0.330 to
  0.440), j44 (0.316 to 0.437) and j09 (0.298 to 0.415). Which units move them was not checked.
- On the floor ratio, every row except j09 falls from H21b to H27 (j09 1.48 to 1.62). The mean fall of the other
  19 rows is 0.32, so H27 is harder for every method, as `floor-ratio-ci` found.

## Why the two scores disagree (not tested)

The VARIANTS.md score uses three units, one of them (Wall) with 14 failing routes on H21b and 10 on H27, so one
route moves a unit's Jaccard by several hundredths. The floor ratio averages over 6 or 7 units and over the first
1 to 10 axes, which smooths it. Its correlation also gets help from the four added rows, which span a wide range;
the 20 searched rows alone still give 0.67 [0.26, 0.89]. Seventeen of the 20 searched rows also share the
whole-route L8 view, which ties their floor ratios together. Each of these is a plausible reason; none was tested.

## What failed and deviations from the protocol

- **`nice` was refused** by the sandbox (`setpriority: Operation not permitted`), so the run went at normal
  priority. It used 79 s of CPU with at most 3 BLAS threads and `LOKY_MAX_CPU_COUNT=4`.
- The reading-rule code returns "no conclusion" if both rho intervals lie wholly below 0. The protocol did not
  name that case, and it did not happen.
- `fits.json` records fit times, which change between runs; nothing else does.

## Limits

- The method bootstrap treats rows as independent. They are not: 17 of the 20 searched rows pool the same
  whole-route L8 view, and many share the L8 50-frame window input. So the intervals are too narrow.
- The 20 searched rows were chosen on H21b, which narrows their H21b range and pulls rho toward 0. Every H21b
  score of a searched row is in-sample.
- H21b and H27 differ in seeds per pair (3 against 2), in primary unit sets (6 against 7) and in GPUs (seed 28
  drove on A5000s). Only SimLingo is tested.
- Point scores only; no per-row uncertainty enters the rank correlation.

## Commands

```bash
PYTHONPATH=src /opt/miniconda3/bin/python -m pytest -q tests/test_rank_transfer.py
nice -n 10 env PYTHONPATH=src /opt/miniconda3/bin/python results/h21/rank-transfer/run.py   # nice refused here
/opt/miniconda3/bin/python results/h21/rank-transfer/check.py
```
