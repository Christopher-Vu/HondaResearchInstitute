# H27: fresh SimLingo traffic seeds — do the search finalists keep their level on data no one has seen?

**Locked by the commit that adds it, before any route drives.** Dev only: Fail2Drive's routes are public, so nothing
here enters the sealed key. Written 2026-12-07 by Jerry's agent under Jerry's standing order to finish the study
(budget below); the question comes from the critic review of the NeurIPS-format mock paper.

## Why

The two finalists of the activation method search, m23 and m40, score about 2.4 times the random-group floor on
SimLingo and fall below it on the blind model, UniAD (0.65 and 0.88 times; `dashboard/src/data/transfer.json`). Two
explanations fit: the finalists were selected on SimLingo's pools and their SimLingo level is inflated, or the change
of model breaks them. Unsearched baselines also fell on UniAD, so the comparison so far cannot separate the two. A
within-pool check (`results/h21/selection-inflation/`) gave no conclusion. Fresh traffic seeds on the *same* model,
which no method or person has seen, separate them: the model does not change, the data is new.

## What runs

| Item | Value |
|---|---|
| Configs | `configs/rollout/f2d-h27-s27.yaml` and `-s28.yaml`: `f2d-h21b-s25.yaml` unchanged except `route.seed` (27, 28) and the generated route and manifest files (`adapters/simlingo/fail2drive_pairs.py ... --seeds 27` / `28`, ids `seed * 100000 + id`) |
| Routes | 400: all 100 Fail2Drive pairs under each of two seeds |
| Drive | `scripts/route_sample.sbatch`, 3 routes per A40, `--array=0-66%20`, `--time=0-04:00:00`, the same node exclusions and staged tars as H21b (jobs 41405003/6) |
| Scoring | `scripts/step5_pilot.sbatch` per seed, as H21b (jobs 41405007/8) |
| Caches | `cache_pool.py` and `frames_pool.py` (`docs/research/experiments/f2d-dev-simlingo/`) over both seeds, as H21b's `cpu.sbatch` job 41570198 |
| Rows | Refit, unsupervised, on the fresh pool's rows with `build_axes` of `results/h21/robust-h21b/commands.sh`, unchanged: m23, m40, j09, B3-behaviour, B3-infraction. No new method; no setting is tuned. |

## What is read, fixed before any result

- **Units:** `units_rule` (`results/h21/rescore-final/score_views.py`) on the fresh pool, primary set (Wall removed).
- **Score:** rank-averaged best match from `score_views.py`, mean over primary units.
- **Floor:** null 2 best-size mean (`method_free_floor` in `results/h21/chance-floor/chance.py`, 2,000 draws, seed 0)
  on the fresh pool's failing routes. **Ratio** = score / floor.
- **Primary reading: m23's ratio R on the fresh pool.** m23's in-sample ratio on H21b (rescore primary) is
  0.1900 / 0.0901 = 2.11 (`results/h21/chance-floor/report.md`, section B).

| Result | Condition | Fixed sentence |
|---|---|---|
| `untested` | Fewer than 300 of 400 routes scored, or fewer than 2 primary units admitted | "H27 is untested: the fresh pool is too small to read." |
| `held` | R >= 1.7 (80% of 2.11) | "On fresh SimLingo seeds the search finalist kept its level, so its fall on UniAD is not explained by selection on SimLingo's pools." |
| `fell` | R <= 1.2 | "On fresh SimLingo seeds the search finalist fell toward random groups, so selection on SimLingo's pools can explain its fall on UniAD." |
| `no_conclusion` | Otherwise | "On fresh SimLingo seeds the search finalist's level is between its in-sample level and random groups; H27 does not separate selection from the change of model." |

Reported beside it, descriptive only: the ratios of m40, j09, B3-behaviour and B3-infraction; m23 minus B3-behaviour
with a 2,000-draw pair-bootstrap interval (`score_views.py` conventions); routes lost; per-seed failing counts.

## What this cannot show

- Fresh seeds of SimLingo are new data, not a new model. `held` says selection on SimLingo's pools does not explain
  the fall; it does not say why UniAD differs.
- The rows are refit on the fresh rows, as in every earlier pool; a refit is part of each method.
- Two seeds of 100 pairs hold few failing routes per unit (H21b: 2 to 10 per seed), so R is noisy.

## Cost and deadline

About 1,100 SU (estimate from H21b's measured 1,100 SU for two seeds). Study spend before this run: 7,307 of the
10,000 SU budget (measured 2026-12-07, `sacct -u imhaohao -S 2026-10-31T22:30` CPU time x 3.67 / 3600). Savio's
`savio3_reboot` reservation takes the savio3 GPU nodes from 2026-12-10 09:00 PT; tasks not started by then do not run,
and the `untested` rule applies to what has driven.

## Predictions (guesses)

`held` 45%, `fell` 20%, `no_conclusion` 25%, `untested` 10%.

## Addendum 2026-12-07, before any H27 route has an outcome: pipeline and its validation

The steps are `build_pool.py` (H21b's pool builder with only the four changes in its docstring), then `axes.sh`
(robust-h21b's `build_axes`, unchanged), then `read.py` (the readings above). The pipeline was validated on old data
only:
- On H21b seeds 25 and 26, `build_pool.py` reproduces the recorded H21b pool's rows exactly: driving queries, all
  tokens, vision bridge, the 50-frame window and the speed prefix all match.
- On the full recorded H21b pool, `read.py` gives m23 0.1900 and ratio 2.11, equal to the recorded values.

These runs read old in-sample data and are not part of H27's result.

## Amendment 2026-12-07, before any H27 route has an outcome: two descriptive rows

Two rows are added, for description only; the decision still rests on m23 alone. SimLingo's `query-mean` (m03 on the
50-frame window of driving queries at layer 10) and the whole-sequence layer-10 mean (`img-mean-allseq`), built with the
same commands as `f2d-unpooled/uniad_read.sh` lines 148-149. Why: the mock paper contrasts the finalists with the
window-mean views, and fresh seeds can show whether `query-mean` also keeps its level. SimLingo's pre-registered
`img-mean` (the 512 image tokens at layer 10) needs the unpooled capture, which H27 does not record, so it is not added.

## Addendum 2026-12-07, before any H27 route has an outcome: in-sample reference range (descriptive)

`read.py` was run unchanged on the H21b subsets that the robustness rescores had already refit
(`in-sample-reference.json`). This is old, in-sample data, and it changes no H27 decision. m23's ratio on the
two-seed pools is:

| Pool | m23 ratio | What `read.py` would read |
|---|---:|---|
| seeds 25 + 26 | 2.00 | held |
| seeds 24 + 26 | 1.64 | no conclusion |
| seeds 24 + 25 | 1.86 | held |

On single seeds the ratio is 1.09, 1.01 and 1.04, and those pools read untested. So:
- The 1.7 bar sits inside the in-sample spread of two-seed pools, and a fresh `no_conclusion` is not by itself evidence
  of selection.
- m23's ratio grows with pool size (one seed about 1.0, two seeds 1.6 to 2.0, three seeds 2.11), while B3-infraction's
  stays near 2 at every size. A ratio is comparable only between pools of similar size.

Fresh seeds 27 and 28 make a two-seed pool, so the two-seed rows above are the matching reference.

## Amendment 2026-12-07, before any H27 route has an outcome: a third fresh seed (descriptive)

The in-sample reference shows the ratio depends on pool size, and m23's in-sample 2.11 is a three-seed number. So
seed 29 is driven with the same recipe (`f2d-h27-s29.*`, job named `h27-s29`), queued after seed 28 starts.
- **The locked decision is unchanged.** It reads the pool of seeds 27 and 28 only, as above.
- If seed 29 drives before the reservation, a second, descriptive read on seeds 27 + 28 + 29 is reported beside it,
  against the in-sample three-seed 2.11. It has the same rows, script and floor.
- If seed 29 does not finish, it is reported as not run.

Cost: about 550 SU more (estimate), for a study total near 9,000 of the 10,000 budget.

## Amendment 2026-12-08 01:30 PT, before any H27 route has driven: A5000 fallback

The A40 queue moved seed 27's estimated start to 2026-12-09 06:45 PT. Any A40 task not started by 2026-12-10 05:00 PT
cannot run before the savio3 reservation.
- **Fallback.** Those tasks are cancelled, and their routes are driven on A5000s (`savio4_gpu`, reserved only from
  2026-12-17) with the same config, tars and `route_sample.sbatch`. Routes are passed by `ROUTE_IDS`, 2 per task,
  because A5000 nodes give 4 CPUs per GPU.
- **Scoring.** It reads both result folders.
- **Disclosure.** The GPU type is a deviation and is recorded beside the result. The readings do not change.
- **Lost routes.** If a seed still has fewer than 150 scored routes when a read is due, the `untested` rule applies
  as written.

## Amendment 2026-12-08 03:00 PT, before any H27 route has driven: seeds 28 and 29 move to A5000 now

Seed 27's A40 start estimate slipped to 2026-12-09 09:35 PT, which leaves seeds 28 and 29 almost no A40 time before
the reservation. So the fallback above is applied now for those two seeds, not at 04:00 on Dec 10.
- **Seeds 28 and 29.** They are driven on A5000s with the same config, tars and `route_sample.sbatch`, 2 routes per
  task (`--array=0-99%20`).
- **Seed 27.** It stays on A40s.
- **Readings.** The downstream scoring, cache and read jobs are resubmitted with the same commands and new
  dependencies. Every reading is unchanged.
- **Disclosure.** The GPU type per seed is recorded beside the result.
