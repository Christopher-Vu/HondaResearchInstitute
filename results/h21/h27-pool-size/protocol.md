# Does the pool-size rise replicate on fresh seeds, and is H27's low m23 low at every size? (protocol)

**Post hoc, exploratory.** Written 2026-12-11 before `run.py` exists and before any sub-pool number below exists. A
rescore and refit of existing frozen rows on existing pools: no method is changed or tuned, `VARIANTS.md` is
unchanged, H27 is read only, and H27's locked decision stays `no_conclusion`. Trigger: standing backlog item 4.

## Questions

On H21b (SimLingo seeds 24-26, three seeds per pair), refit rows climb with pool size: from 34 to 100 pairs m23 goes
1.51 to 2.11 and query-mean 1.46 to 2.32, while img-mean-allseq (+0.01) and B3-infraction (+0.18) stay flat
(`../pool-size/report.md`, `../pool-size-img/report.md`). On the full pools, H27's m23 ratio (1.27) is below all three
two-seed H21b pools (1.64, 1.86, 2.00; `../two-seed-floor/report.md`).

- **(a)** Does that rise replicate on the fresh-seed pool H27 (seeds 27 + 28, two seeds per pair) for m23, m40,
  query-mean, img-mean-allseq, B3-behaviour and B3-infraction?
- **(b)** At matched pool size (34, 50, 67, 100 pairs) and matched structure (two seeds per pair), is H27's m23 below
  all three two-seed H21b pools at every size, or only at 100 pairs?

## What was already seen

The full-pool (100-pair) values of every pool below: H27 (`results/h27/report.md`, `read.json`), the three two-seed
pools (`../two-seed-floor/report.md`, `ratios.json`) and the three-seed pool with its 30 sub-pool draws
(`../pool-size/report.md`, `../pool-size-img/report.md`). Before writing this protocol I ran `pool-size/run.py`'s
`one_draw` once on the full H27 pool to time it (22 s): it reproduced all seven `read.json` ratios with gap 0.0. No
H27 or two-seed sub-pool number has been computed or seen. I have not opened `../floor-ratio-ci/h27-refit-draws.json`.

## Pools

Every pool holds the same 100 Fail2Drive pairs. A pair is the manifest `base_id` with its `-sNN` seed suffix stripped
(prereg A1); a pair brings all its routes from every seed the pool holds.

| Pool | Seeds | Inputs | Routes and manifest |
|---|---|---|---|
| h27 | 27, 28 (fresh) | `results/savio/f2d-h27/pooled` | `results/savio/f2d-h27/res` |
| no24 | 25, 26 | cut from `results/savio/f2d-h21b/pooled` | cut from `results/h21/h21b/routes.jsonl` with `results/h21/robust-h21b/manifest.json` |
| no25 | 24, 26 | as no24 | as no24 |
| no26 | 24, 25 | as no24 | as no24 |
| h21b3 | 24, 25, 26 | `results/savio/f2d-h21b/pooled` | `results/h21/h21b` (as `pool-size/run.py`) |

The two-seed pools are cut by seed with `results/h21/robust-h21b/pool_inputs.py subset`, unchanged, as
`../two-seed-floor/run.py` cut them. h21b3 is the reference pool of the original finding, rerun on the extended plan.

## Draws

- Sizes 34, 50 and 67 pairs, 20 draws each, plus the full pool (100 pairs) once: 61 draws per pool, 305 in all.
- Draws 0-9 of each size are exactly `pool-size/run.py`'s `draw_plan`: `numpy.random.default_rng(0)`, `rng.choice`
  over the sorted 100 pair names without replacement, ten draws of 34, then ten of 50, then ten of 67. Draws 10-19
  repeat that recipe with `default_rng(1)`. Names `n{size}-d{k}`, k = 0 to 19, and `n100-full`.
- **The same pair sets go to every pool.** Draw `n34-d3` is the same 34 pairs in h27, no24, no25, no26 and h21b3, so
  every comparison between pools at a size is paired by pair set.
- Each draw runs `pool-size/run.py`'s `one_draw`, imported unchanged: cut `cache.npz`, `cache-w50.npz` and
  `frames.npz` and the routes to the drawn pairs, refit every row with
  `docs/research/experiments/h27-fresh-seeds/axes.sh` unchanged, score with its `read.py` unchanged.

## Units, floor and ratio (all `read.py`'s, unchanged)

- **Units are admitted per draw**: `units_rule` on the draw's scored routes (a Fail2Drive type with at least 5 failing
  slice routes and a failure rate at least 1.5 times its base twins'), primary = admitted minus Wall.
- **Floor**: the best-size random-group floor, `chance.method_free_floor(failing gaps, 2000, seed 0)`: for each size
  s in {1, 2, 3, 5, 8, 12, 16, 24, 32, 48, 64, 96, 128, n // 10} with 10·s at most the n failing routes, 2,000 sets of
  10 disjoint random groups of s failing routes are scored; the floor is the largest of the per-size means. It picks
  the size after seeing the scores, so it is generous.
- **Ratio**: a row's rank-averaged best-match score over the primary units, divided by the floor.
- A draw with **no primary unit** has no ratio. It is recorded with its route and failing counts and left out of that
  size's summary; the count left out is reported. A pool's cell at a size with more than 10 of 20 draws left out is
  **untested**.

Rows read: m23, m40, query-mean, img-mean-allseq, B3-behaviour, B3-infraction. j09 is stored, not read.

## Gates, checked before any summary is read

1. **H27 reproduction.** h27 `n100-full` equals `results/h27/read.json`: routes, failing and primary units exactly,
   all seven ratios within 1e-6.
2. **Two-seed reproduction.** Each two-seed pool's `n100-full` equals the point in `../two-seed-floor/ratios.json`:
   routes, failing and primary units exactly, floor and the five stored ratios (m23, m40, j09, B3-behaviour,
   B3-infraction) within 1e-6. query-mean and img-mean-allseq have no stored two-seed value and are not gated.
3. **Three-seed reproduction.** h21b3's draws d0-d9 at each size and `n100-full` equal `../pool-size/draws.json` in
   every stored ratio within 1e-9 (31 draws).

If any gate fails, the run stops and the report gives the gate failure only.

## Decision rules, fixed now

Per pool and row, the **summary at a size** is the median over that size's valid draws; at 100 pairs it is the single
full-pool value.

**(a) Rise.** rise = the 100-pair ratio minus the 34-pair median. Reading, with `pool-size`'s bars unchanged: above
0.5 `size_dependent`; below 0.3 `not_size_dependent`; from 0.3 to 0.5 `no_conclusion`. An untested 34-pair cell reads
`no_conclusion`.

Per pool, the **refit-specific verdict** is pool-size's own test:
- `replicates` if m23 reads `size_dependent` and B3-infraction reads `not_size_dependent`;
- `does_not_replicate` if m23 reads `not_size_dependent`;
- `no_conclusion` otherwise.

**Answer to (a)** is H27's verdict, read beside the three two-seed pools' verdicts:
- H27 `replicates`: the refit-specific rise replicates on fresh seeds.
- H27 `does_not_replicate`, and at least 2 of the 3 two-seed pools `replicates`: fresh seeds differ from matched
  two-seed dev pools.
- H27 `does_not_replicate`, and at most 1 of the 3 two-seed pools `replicates`: the rise is not seen at two seeds per
  pair, fresh or dev, so a failure to replicate on H27 is not specific to fresh seeds.
- H27 `no_conclusion`: no conclusion.

The other rows (m40, query-mean, img-mean-allseq, B3-behaviour) get the per-row reading only, descriptively, next to
h21b3's. h21b3's verdict on the 20-draw plan is reported as a check that the original reading survives more draws;
it does not enter the answer.

**(b) Lower at a size.** At size s, H27 is `lower` if H27's m23 summary is below the smallest of the three two-seed
pools' m23 summaries at s (at 100 pairs: the three full-pool points; gates 1-2 fix this as 1.27 against 1.64). If H27
or any two-seed cell at s is untested, s is `untested`.

**Answer to (b)**:
- `all_sizes` if `lower` at 34, 50, 67 and 100;
- `only_at_100` if `lower` at 100 and at none of the tested sizes among 34, 50 and 67;
- `partial` otherwise, naming the sizes where it holds; any untested size is named too.

**(b) Paired check, descriptive, fixed now.** At each s below 100, the count of the 20 draws in which H27's m23 is
below the mean of the three two-seed pools' m23 on the same pair set (draws where any of the four has no ratio are
dropped and counted). A size is flagged `fragile` if it reads `lower` but H27 is below the three-pool mean in at most
half of the usable draws, or reads not `lower` but H27 is below the three-pool mean in at least three quarters of
them. A flag does not change the answer; the report states it next to the answer.

**(b) Controls, descriptive, fixed now.** The same `lower` rule is applied to m40 and B3-infraction. If
B3-infraction (fixed rule, never fitted or searched) is also `lower` at s, H27's lower m23 at s is not m23-specific.

## Also reported

Per pool and size: median failing routes, primary units and floor; median, min and max of every read row; the
67-pair median minus the 34-pair median (a size trend that does not rest on one full pool, descriptive only).

## Limits, known now

- Sub-pools of one pool overlap heavily (34 to 67 of the same 100 pairs), so their spread understates fresh pools'.
  Medians over 20 draws, no intervals; nothing here is significant.
- The 100-pair point is one pool per seed set, and the rise rests on it.
- Units are admitted per draw, so small two-seed draws may score one or two units, and different ones per pool.
- H27's seed 28 drove on A5000s; the H21b seeds on A40s.
- Two-seed pools no25 and no26 hold seed 24, which m23 and m40 were frozen on; no24 does not. Whether seeds 25-26
  outcomes were read before the freeze is unverified (`results/h21/freeze-provenance.md`).
- SimLingo outcomes were read before scoring for every pool here.

## Outputs and command

`run.py`, `test_run.py`, `check.py` (recounts from the outputs without `run.py`'s code), `draws.json`,
`summary.json`, `run.log`, `report.md`.

    PYTHONPATH=src /opt/miniconda3/bin/python results/h21/h27-pool-size/run.py --work "$TMPDIR/h27-pool-size"
