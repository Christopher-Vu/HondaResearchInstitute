# Selection inflation on the fresh three-seed H27 pool (result)

**Post hoc, exploratory, descriptive.** Robustness analysis D19. Protocol: `protocol.md`, committed (09f98d9) before
`run.py` existed or any fold was computed. Code: `run.py` and `test_run.py` (c0f214f). Output: `results.json`,
`run.log`. Independent recount: `check.py`. Nothing here chooses or tunes a method, and H27's locked reading stays
`no_conclusion` (`results/h27/report.md`).

## Answer

**H27 agrees with H21b (measured, by the protocol's fixed rule).** On the H27 pool, picking the best of 9 stored
groupings again shows no consistent winner's-curse drop on a held-out seed. The primary row's folds are +0.012,
−0.025 and +0.006 (measured). The held-out-28 fold is below 0, so the rule's "agrees" condition holds. Because that
fold is also larger than 0.02 in size, the decision rule reads "no conclusion" (mixed signs), as on H21b. So the
H21b reading is not special to one pool.

The rest differs from H21b. **m23 wins no primary fold** (measured; on H21b it won 2 of 3). m15-source wins all three.
It is one of m23's two ingredient groupings: m23 pools m15-source with route-L8. m15-source is also the best
candidate on every held-out seed. This describes one pool. It does not select m15-source, and m15-source had no
full-pool score in the H27 read.

## Table (all numbers measured)

Selection inflation is the winner's shrinkage (its score on the two selection seeds minus its score on the held-out
seed) minus the median shrinkage over all candidates.

| Row | Candidates | Held-out seed | Winner | In | Out | Winner's held-out rank | Inflation |
|---|---:|---|---|---:|---:|---:|---:|
| **H27 primary** (5 units) | 9 | 27 | m15-source | 0.269 | 0.257 | 1 / 9 | +0.012 |
| | | 28 | m15-source | 0.255 | 0.291 | 1 / 9 | −0.025 |
| | | 29 | m15-source | 0.267 | 0.261 | 1 / 9 | +0.006 |
| | | mean | | | | | −0.002 |
| H27 reports' units (sensitivity 1) | 9 | 27 | m23 | 0.399 | 0.377 | 1 / 9 | +0.019 |
| | | 28 | m23 | 0.384 | 0.427 | 1 / 9 | −0.012 |
| | | 29 | m23 | 0.399 | 0.385 | 1 / 9 | +0.013 |
| | | mean | | | | | +0.007 |
| H21b, same 9 recipes (sensitivity 2) | 9 | 24 | query-mean | 0.233 | 0.176 | 2 / 9 | +0.052 |
| | | 25 | query-mean | 0.172 | 0.287 | 1 / 9 | −0.035 |
| | | 26 | query-mean | 0.224 | 0.181 | 1 / 9 | +0.013 |
| | | mean | | | | | +0.010 |
| H21b as recorded (content-distinct, `selection-inflation/inflation.json`) | 46 | 24 | m23 | 0.206 | 0.167 | 9 / 46 | +0.041 |
| | | 25 | m23 | 0.165 | 0.256 | 1 / 46 | −0.059 |
| | | 26 | m15-source | 0.203 | 0.170 | 3 / 46 | +0.010 |
| | | mean | | | | | −0.003 |

Readings by the protocol's rule (bar 0.02, fixed before any number):
- H27 primary: no conclusion (mixed signs). Agreement call: **agrees**.
- H27 reports' units: near 0 (every fold within 0.02). m23 wins all three folds and is first on every held-out seed.
- H21b on the same 9 recipes: no conclusion (mixed signs). A 9-candidate field alone does not change H21b's reading.

Baselines, never selected, on the primary units (in / out, held-out 27, 28, 29, measured): B3-infraction
0.166 / 0.230, 0.190 / 0.174, 0.188 / 0.164; B3-behaviour 0.143 / 0.222, 0.181 / 0.151, 0.159 / 0.161. Unlike on
H21b, the winner beats B3-infraction on every held-out seed of H27 (0.257, 0.291, 0.261 against 0.230, 0.174, 0.164).

## Gates and checks

- **Gates (passed).** On the full H27 pool, `run.py` reproduces the `read3.json` scores of m23 (0.2344), m40, j09,
  query-mean, img-mean-allseq and both B3 rows to 1e-9. On H21b it reproduces m23, m40, j09 and both B3 rows to
  5e-5, and query-mean and img-mean-allseq to 1e-9. `test_run.py` asserts the H27 gate, the candidate list, the
  reading and agreement rules, and that `run.fold` equals `inflation.fold` on H21b.
- **Feasibility.** The only stored groupings on the three-seed pool are the 11 files in `results/h27/axes3/`. A search
  of every JSON file under `results/` and `docs/` for seed-29 route ids found no others. Removing the 2 baselines
  leaves 9 candidates. All are content-distinct, and each holds failing routes of all three seeds.
- **Every unit was scored in every fold.** Each primary and reports' unit has failing slice routes on every seed
  subset, so no unit dropped out.
- **`check.py`** recounts every fold's winner, in and out scores and inflation, and the agreement call, without
  importing `run.py`, `inflation.py` or `score_views.py`. It matches to 1e-9.
- **A second recount** was written in the verifying session from the protocol alone and is not committed. It took
  seeds from the manifest's `seed` field rather than the `-sNN` suffix and used separate matrix code. It reproduced
  the pool counts (589 routes, 188 failing; 61, 65 and 62 by seed), the gates, the candidate set, and every fold
  value above to 4 decimals. It found no tie for the winner in any fold.

## Deviations from the protocol

None found. The tie rule was not exercised: every fold has a single top scorer on the selection seeds.

## Limits

- **One model, three seeds, 5 units.** Each unit holds a few failing routes per seed, so a single fold can swing.
  There are no intervals. This is descriptive only.
- **Small field.** There are 9 candidates against H21b's 46. Sensitivity 2 shows that the field size alone does not
  change H21b's reading, but a small field still gives a weaker winner's curse.
- **Not fully held out.** Every candidate was fit on all 589 routes, held-out seeds included, so inflation is a
  lower bound. Unlike on H21b, no recipe was designed, chosen or tuned on H27.
- **The 0.02 bar is a judgment.** The raw folds are reported, so a reader can apply another bar. The primary row has
  one negative fold, so the agreement call does not depend on the bar.
- **Seeds 28 and 29 drove on A5000 GPUs and seed 27 on A40s** (Savio job records, `sacct` AllocTRES, read
  2026-12-14; this line said seed 29 drove on A40s until then). So the fold whose held-out seed differs in GPU type
  from both fitting seeds is held-out 27 (+0.012), not the negative held-out-28 fold.
- **The recorded H21b rows were not rerun here.** They are read from `selection-inflation/inflation.json`.

## What it means

On two separate three-seed pools of the same model, picking the best of many groupings shows no consistent drop on
the held-out seed. So the H21b reading belongs to the method, as far as two pools can show. This still cannot
separate selection from the model change behind the finalists' fall on UniAD. It only fails, a second time, to find
selection inside SimLingo.

## Commands

```bash
PYTHONPATH=src /opt/miniconda3/bin/python results/h21/h27-selection-inflation/run.py \
    > results/h21/h27-selection-inflation/run.log
PYTHONPATH=src /opt/miniconda3/bin/python results/h21/h27-selection-inflation/check.py
PYTHONPATH=src /opt/miniconda3/bin/python -m pytest -q results/h21/h27-selection-inflation/test_run.py
```
