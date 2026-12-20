# D38: m23's and m40's scores under exact PCA and other PCA seeds (report)

**Post hoc, descriptive.** Protocol `protocol.md`, committed alone first (4b95a595). Laptop worker
20261220-081041-3801d, branch `lw/20261220-081041-3801d`, 2026-12-20. Run: `run.py` (6.5 minutes of laptop CPU;
log `run.log`, numbers `results.json`, each arm's axis files under `axes/<pool>/<arm>/`). Nothing replaces the locked
H27 result: the frozen method is the seed-0 randomized PCA, and its stored axes and scores are unchanged.

## Answer

**m23's locked H27 reading is solver-stable.** Under exact PCA and PCA seeds 1 to 4, m23's ratio to the random-group
floor on the two-seed H27 pool is 1.252 or 1.271 (the locked 1.2706 is the seed-0 value), so every arm reads
`no_conclusion`, as locked. The exact arm sits 0.05 above the `fell` bar of 1.2. Every other pool and row also keeps
its prereg class in all six arms (R1: 9 of 9 cells solver-stable). One interval reading moves: m40's three-seed ratio
interval clears 1 under seed 0, exact PCA and seeds 1 and 4, and includes 1 under seeds 2 and 3 (R2: sensitive).

## Gates (all passed)

- **G1.** On all three pools the seed-0 arm rebuilds m15-source, route-L8, m39-source, route-L20, m23 and m40 equal to
  the stored axis lists.
- **G2.** The seed-0 arm's floor and m23 / m40 ratio summaries equal `floor-ratio-ci/ratios.json` (H21b, two-seed H27)
  and `h27-seed-pairs/results.json` (three-seed) to 1e-9; their top-10 scores, top-10 floor and both metrics'
  intervals against B3-behaviour equal `top10-secondary/top10.json` and D27's `results.json`.
- **G3.** The locked cell reads `no_conclusion` at 1.2706.
- **Cross-check.** The stored axes kept per arm equal r32's table for m23 and m40 on every pool.

## Rank-averaged ratio to the floor, per arm (measured)

Point and 95% pair-bootstrap interval (2,000 draws, axes fixed, floor recomputed per draw). Arms that give the same
axis list give the same numbers; the brackets name them.

| Pool | Row | Arms and ratio [interval] | Class (all arms) |
|---|---|---|---|
| H21b | m23 | all six: 2.107 [1.064, 2.626] | held |
| H21b | m40 | seed0, exact, seed1, seed3: 1.864 [0.980, 2.482]; seed2: 1.813 [0.974, 2.409]; seed4: 1.722 [0.891, 2.344] | held |
| H21b | m15-source | all six: 2.095 [0.949, 2.579] | held |
| H27 two-seed | **m23 (locked)** | seed0, seed2, seed4: **1.271** [0.796, 1.407]; exact, seed1, seed3: **1.252** [0.792, 1.373] | **no_conclusion** |
| H27 two-seed | m40 | seed0, exact: 1.375 [0.717, 1.671]; seed1, seed4: 1.403 [0.741, 1.773]; seed2: 1.413 [0.712, 1.784]; seed3: 1.334 [0.718, 1.564] | no_conclusion |
| H27 two-seed | m15-source | seed0, seed2, seed4: 1.589 [0.899, 1.811]; exact, seed1, seed3: 1.330 [0.760, 1.511] | no_conclusion |
| H27 three-seed | m23 | all six: 2.778 [1.513, 3.130] | held |
| H27 three-seed | m40 | seed0, seed4: 1.995 [1.085, 2.936]; exact: 2.159 [1.029, 3.030]; seed1: 1.999 [1.086, 2.960]; seed2: 1.941 [0.830, 2.797]; seed3: 2.137 [0.949, 2.984] | held |
| H27 three-seed | m15-source | all six: 3.099 [1.680, 3.462] | held |

## What changes

- **m23 on two-seed H27.** Exact PCA (and seeds 1 and 3, which give the same list) drops the stored 98-, 28- and
  19-route axes and adds 115-, 11- and 3-route ones. The rank-averaged score moves from 0.1252 to 0.1234 (ratio
  1.271 to 1.252; exact minus seed 0: −0.018, interval [−0.194, +0.113]). The top-10 score moves more, from 0.1656 to
  0.2137 (top-10 ratio 1.289 to 1.664), and m23's top-10 lead over B3-behaviour changes sign, −0.036 [−0.144, +0.038]
  to +0.012 [−0.112, +0.106]; both intervals include 0, so its label does not change.
- **m15-source on two-seed H27** moves most: 1.589 to 1.330 under exact PCA, and the paired exact-minus-seed-0
  interval, −0.260 [−0.483, −0.004], excludes 0. Its class stays `no_conclusion` and every interval label stays the
  same. This pool is not where D21 and D23 compared m15-source with m23 (that was three-seed, where m15-source does
  not move).
- **m40 on three-seed H27** has five different axis lists over six arms. The ratio ranges from 1.941 to 2.159. The
  interval against the floor is *above* under seed 0, exact, seed 1 and seed 4, and *includes* 1 under seeds 2
  (lower end 0.830) and 3 (0.949): R2 reads **sensitive**. So D27's "m40 above the floor on three seeds" depends on the
  PCA seed; exact PCA keeps it (lower end 1.029, 0.009 outside the 0.02 edge band).
- **m40 on H21b** under seeds 2 and 4 scores lower (1.813, 1.722 against 1.864); the class and labels hold. Its
  rank-averaged interval against B3-behaviour is *edge* under four arms (seed 0's lower end is −0.002), so that label
  has **no reading**, as it already had at seed 0.

## What does not change

- Every prereg class (R1), in all nine pool-and-row cells.
- m23 on H21b and on three-seed H27, and m15-source on both, have one axis list across all six arms.
- Every R2 label except m40's three-seed ratio interval: 34 stable, 1 sensitive, 1 no reading of 36.
- The size of the solver's effect against resampling (R3): the widest range of ratio points over arms is 0.26
  (m15-source, two-seed H27); every seed-0 ratio interval is 0.61 to 1.85 wide.

## What this cannot show

- Five extra arms are a small sample of what the randomized solver can return; seeds 1 to 4 are not a distribution.
  On two-seed H27 the arms split into two lists for m23 (three arms each), so the stored list is one of at least two
  that the solver gives about equally often in this sample.
- Axes are fixed inside each interval (no refit per draw).
- Post hoc: every seed-0 score and r32's table of kept axes were known first.
- The SimLingo test pool, TF++ and UniAD axes were built the same way and are not checked here (no local caches;
  UniAD is out of bounds). The paper's 0.372 and 0.398 freeze scores rest on test-pool axes whose exact-PCA version is
  unknown.

## Commands

```bash
L=~/autoresearch-local; STAMP=20261220-081041-3801d; BRANCH=lw/$STAMP; wt=$L/wt/$STAMP
git clone -q --local $L/land $wt && cd $wt && git fetch -q $L/land $BRANCH:$BRANCH 2>/dev/null; git checkout -q $BRANCH
mkdir -p results/savio results/h21; for d in $L/data/results/savio/*; do [ -e results/savio/$(basename $d) ] || ln -s $d results/savio/$(basename $d); done; cp -Rn $L/data/results/h21/. results/h21/
PYTHONPATH=src /opt/miniconda3/bin/python -m pytest -q tests/test_pca_solver_sensitivity.py
PYTHONPATH=src /opt/miniconda3/bin/python results/h21/pca-solver-sensitivity/run.py > results/h21/pca-solver-sensitivity/run.log
python scripts/check_sealed_imports.py
```
