# D38: do m23's and m40's scores depend on the PCA approximation? (protocol)

**Post hoc, descriptive.** Written 2026-12-20 by laptop worker 20261220-081041-3801d and committed alone, before
`run.py` exists and before any score of a changed axis list is computed. It changes no locked reading: H27 stays
`no_conclusion` (`results/h27/report.md`), the frozen m23 and m40, their stored axes and every recorded score stay as
they are, and nothing here chooses, tunes or adds a method (no row in `VARIANTS.md`). Dev data only; nothing reads
`gaps/sealed/` or any UniAD file. Standing backlog item 4.

## Why

Code audit r32 (`results/h21/code-audit-20261220-r32.md`; `docs/WHAT_BROKE.md`, 2026-12-20) found that m03, the
recipe behind m15-source, m23 and m40, calls `PCA(n_components, random_state=seed)` with sklearn's solver on "auto".
For these shapes that is the randomized solver (7 power iterations at 32 components, 4 at 64), seeded by
`random_state`, while the docstrings and the paper say "principal components". Under exact PCA or other PCA seeds the
axis lists change: m23 keeps 7 of its 10 stored axes on H27 two-seed under exact PCA, m40 9 of 10 on H27 three-seed,
and PCA seeds 1 to 4 keep 5 to 10. Nobody has scored the changed lists. This asks whether the scores, and the
readings made from them, move with the solver.

## What was already seen before this protocol (disclosure)

- r32's table of stored axes kept per arm (exact PCA and seeds 1 to 4; quoted above), and that exact PCA gives the
  stored axes for m23 and m40 on H21b and for m23 on H27 three-seed. So on those cells the exact arm's score equals the
  stored score by construction; the seed arms are still unknown there.
- Every recorded seed-0 score these gates use (below).
- **Not seen:** any score, ratio, interval or label of any changed axis list, on any pool.

## Arms

An arm changes only the PCA call inside m03, on every m03 source a row is built from (m15-source and route-L8 for
m23; m39-source and route-L20 for m40). Everything else is the frozen code, run unchanged
(`docs/research/experiments/f2d-dev-simlingo/cache_methods.py` and `pool_axes.py`, with the command lines of
`docs/research/experiments/h27-fresh-seeds/axes.sh`):

| Arm | PCA call | How |
|---|---|---|
| `seed0` (the frozen method) | randomized, `random_state=0` | the CLI unchanged; must reproduce the stored axes (gate G1) |
| `exact` | `svd_solver="full"` | the module's `PCA` name replaced by `partial(PCA, svd_solver="full")` before `main()` runs; no file edited |
| `seed1` to `seed4` | randomized, `random_state` 1 to 4 | the CLI unchanged with `--seed 1` to `4` (the flag only reaches the PCA in m03) |

## Rows and pools

- **Rows:** m23, m40 and m15-source (m23's window source, built in every arm anyway). B3-behaviour and B3-infraction
  have no PCA; their stored axes are the rivals in every arm. The floor does not depend on any method.
- **Pools**, as D27 reads them:

| Pool | Routes and outcomes | Activation inputs | Stored axes |
|---|---|---|---|
| H21b (seeds 24 to 26, in-sample) | `results/h21/h21b/` | `results/savio/f2d-h21b/pooled/` | `results/h21/h21b/axes/` |
| H27 two-seed (27, 28; the locked read) | `results/h27/` | `results/savio/f2d-h27/pooled/` | `results/h27/axes/` |
| H27 three-seed (27 to 29) | `results/savio/f2d-h27/res3/` | `results/savio/f2d-h27/pooled3/` | `results/h27/axes3/` |

Primary units by `units_rule`, Wall removed, as every H27 read. Resampling on Fail2Drive pairs with the `-sNN`
suffix stripped (`score_views.pair_key`, prereg A1).

## Metrics (all from the existing scorers, imported unchanged)

- **Rank-averaged score** and **top-10 score**: `score_views.pooled_row` on one pool of
  `score_views.build_pool(models, 2000, seed=0)`; draw 0 is the full pool.
- **Floor ratio** (rank-averaged): score divided by the floor. Point and pair-bootstrap interval exactly as
  `results/h21/floor-ratio-ci/run.py` `bootstrap` computes them (floor recomputed in every draw, null 2 weighted by
  pair counts, inner seed `default_rng((1, b))`; point floor `chance.method_free_floor(..., 2000, 0)`). The floors
  are computed once per pool by that function and shared by all arms, so arms differ only in their axes.
- **Top-10 ratio**: top-10 point over `chance.method_free_floor(..., metric="top10")`, a point as in D27 Part B
  (`top10_secondary.floors`).
- **Against B3-behaviour**: `score_views.contrast` per metric (point and 2.5th to 97.5th percentile over draws).
- **Exact minus seed 0** (descriptive): per draw, the exact arm's ratio minus the seed-0 arm's ratio, same weights and
  floors; point and interval.

## Gates (the run stops if one fails)

- **G1.** On all three pools, the `seed0` arm's m15-source, route-L8, m39-source, route-L20, m23 and m40 axis lists
  equal the stored files'.
- **G2.** The `seed0` arm's numbers equal the records to 1e-9: floor and m23 / m40 ratio summaries (point, median,
  interval) against `floor-ratio-ci/ratios.json` (`h21b`, `h27`) and `h27-seed-pairs/results.json`
  (`cells.primary.s27-28-29`); m23 / m40 top-10 scores and both metrics' intervals against B3-behaviour against
  `top10-secondary/top10.json` (`h21b`, `h27`) and `h27-three-seed-robust/results.json` (`B.three_seed`).
- **G3.** The locked cell (m23, H27 two-seed, `seed0`) reads `no_conclusion` at ratio 1.2706.

## Readings, fixed now

Per pool and row:

- **R1, the prereg class.** The H27 prereg's bars applied to the rank-averaged ratio point: `held` at 1.7 or above,
  `fell` at 1.2 or below, `no_conclusion` between, no band (as locked). **solver-stable** if all six arms give the
  `seed0` arm's class; **solver-sensitive** otherwise. Only m23 on H27 two-seed is a locked decision; the class on the
  other cells applies the same bars descriptively, as the H27 report does.
- **R2, interval labels**, each with D27's `label` rule (edge band 0.02 in ratio units, 0.002 in score units):
  ratio interval against 1; rank-averaged minus B3-behaviour against 0; top-10 minus B3-behaviour against 0; and the
  top-10 ratio point against 1 (*above* / *below*, *edge* within 0.02). Per kind: **stable** if every arm has the same
  label and none is *edge*; **sensitive** if two arms have different labels and neither is *edge*; **no reading**
  otherwise.
- **R3, size of the move** (descriptive, no label): the range of the ratio point over the six arms beside the width
  of the `seed0` interval, and the exact-minus-seed-0 interval.
- **Cross-check, not a gate:** stored axes kept per arm (a stored axis counts as kept if the arm's list holds the same
  route set), against r32's table. A mismatch is reported, not fixed.

**The headline** is R1 on the locked cell: "m23's locked H27 reading is solver-stable" or "solver-sensitive". Either
way the frozen method's locked result is not replaced: the frozen method is the seed-0 randomized PCA, and that is
what was locked and scored. A solver-sensitive reading says the locked class rests on the approximation, and the
report and findings line say so beside the locked result.

## What this cannot show

- Five extra arms are a small sample of the solver's spread; seeds 1 to 4 are not a distribution.
- Axes are fixed inside every interval (no refit per draw), as in every recorded interval on these pools.
- Post hoc: every seed-0 score and r32's axis table were known first.
- The SimLingo test pool, TF++ and UniAD axes were built the same way and are not checked (no local caches; UniAD is
  out of bounds).
- Descriptive intervals, no multiplicity correction; no claim rides on them.

## Code and outputs

`run.py` in this folder, one command; it imports `cache_methods.py`, `pool_axes.py`, `floor-ratio-ci/run.py`,
`top10-secondary/run.py` and `h27-three-seed-robust/run.py` (for `label`) and copies none of them. New code: the arm
switch, the gates, R1 to R3 and the cross-check, tested in `tests/test_pca_solver_sensitivity.py`. No existing file
changes. Outputs: `run.py`, `results.json`, `run.log`, `report.md`, and each arm's m15-source, m23 and m40 axis files
under `axes/<pool>/<arm>/`.

    PYTHONPATH=src /opt/miniconda3/bin/python results/h21/pca-solver-sensitivity/run.py
