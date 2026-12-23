# H27b: fresh SimLingo seeds 30 and 31 — was seed 29 high, or were seeds 27 and 28 low?

**Locked by the commit that adds it, before any seed 30 or 31 route drives.** Dev only: Fail2Drive's routes are
public, so nothing here enters the sealed key. Written 2026-12-23 by Jerry's agent. Jerry approved the run and its
compute on 2026-12-23.

**H27's locked decision stays `no_conclusion`.** H27b is a new read with its own rule. m23 stays frozen, and no
method is added, tuned or chosen.

## Why

On fresh seeds, m23's ratio to the random-group floor is 1.27 on seeds 27 + 28, 2.79 on 27 + 29, 2.66 on 28 + 29 and
2.78 on all three (`results/h21/h27-seed-pairs/report.md`). With three seeds, "seed 29 is high" and "27 + 28 is low"
are the same observation, because 27 + 28 is the only pool without seed 29. Two more seeds give a second pool without
seed 29, which no method or person has seen.

## Already known when this was written

Every outcome of seeds 27 to 29, both H27 reads and all post hoc checks on them (D15 to D42). The rule below uses only
the bars that H27 fixed before any of that data existed.

## What runs

| Item | Value |
|---|---|
| Configs | `configs/rollout/f2d-h27-s30.yaml` and `-s31.yaml`: seed 29's config with only the seed changed, and the generated route and manifest files (ids `seed * 100000 + id`; checked equal to seed 29's ids shifted) |
| Routes | 400: all 100 Fail2Drive pairs under each seed |
| Drive, seed 30 | A5000, 2 routes per task, `--array=0-99%20`, `--time=0-04:00:00` (as seeds 28 and 29) |
| Drive, seed 31 | A40, 3 routes per task, `--array=0-66%20`, `--time=0-04:00:00` (as seed 27) |
| Scoring, caches | `scripts/step5_pilot.sbatch`, `cache_pool.py`, `frames_pool.py`, as H27 |
| Pool, refit, read | `h27-fresh-seeds/build_pool.py`, `axes.sh` and `read.py`, unchanged, from the Savio checkout that read seeds 27 to 29 (090f0fa plus the copied H27 files), so every pool is read by the same code |

Seeds 30 + 31 hold one A5000 seed and one A40 seed, the same GPU mix as 27 + 28.

## Primary reading, fixed now

**R = m23's refit ratio on the pool of seeds 30 + 31**, from `read.py`, with H27's bars and its limits for a small pool
(300 scored routes, 2 primary units).

| Result | Condition | Fixed sentence |
|---|---|---|
| `untested` | Fewer than 300 of 400 routes scored, or fewer than 2 primary units | "H27b is untested: the pool is too small to read." |
| `high` | R >= 1.7 | "A second fresh two-seed pool without seed 29 keeps m23's level, so the high fresh reading does not need seed 29." |
| `low` | R <= 1.2 | "A second fresh two-seed pool without seed 29 is near random groups, so m23's high fresh reading rests on seed 29." |
| `no_conclusion` | Otherwise | "The second fresh two-seed pool falls between the bars, so H27b does not say whether seed 29 was high or seeds 27 and 28 were low." |

`read.py` prints H27's own sentences. Only the table above counts for H27b.

## Descriptive readings, fixed now, no decision

1. **The other rows on 30 + 31:** m40, j09, query-mean, img-mean-allseq, B3-infraction and B3-behaviour, with `read.py`'s
   pair-bootstrap interval for each row minus B3-behaviour.
2. **Four seeds without seed 29** (27, 28, 30, 31) and **all five** (27 to 31), refit, all rows. A ratio grows with pool
   size, so these compare with each other and not with a two-seed pool.
3. **GPU type:** the A40 pair (27 + 31) and an A5000 pair (28 + 30), neither with seed 29, refit. Beside them, failing
   and lost routes per seed. Each GPU type has only two of these seeds, so a gap here cannot be pinned on the GPU.
4. **Fixed groups (as D29):** m23's axes fit once on all five seeds, scored on 27 + 28 and on 30 + 31 alone. This
   separates a pool's outcomes from the groups refit on it.
5. **Fixed units:** readings 1 to 4 for m23 on U4 (BadParking, CustomObstacles, FullyBlocked, PedestriansOnRoad).
6. **Pair-bootstrap interval of R**, by `results/h21/h27-seed-pairs/run.py`'s bootstrap (2,000 draws, seed 0). The rule
   uses the point only, as H27's did.

## Lost routes and stops

- A route that crashes at startup has no outcome and is reported as lost, as in H27. No route is rerun, because no H27
  seed was rerun.
- If one seed does not drive, the primary reading is `untested`.
- Any deviation is written here, with its time, before the read job's output is opened.

## What this cannot show

- Two seeds are a noisy pool. The three in-sample two-seed pools ranged from 1.64 to 2.00, and the fresh ones from 1.27
  to 2.79. One more pool cannot settle why.
- It says nothing about other models. SimLingo and the route set are the same.

## Cost

About 800 SU (estimate, from seed 29). Measured 2026-12-23 15:22 PT: 165,027 of the 200,000 SU in `ic_cdss170fall` are
used, program-wide.

## Predictions (guesses)

`high` 45%, `no_conclusion` 35%, `low` 15%, `untested` 5%.
