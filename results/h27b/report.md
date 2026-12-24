# H27b: two more fresh SimLingo seeds (30 and 31)

Protocol: `docs/research/experiments/h27b-seeds-30-31/protocol.md` (1027a01a), committed before any route ran. Measured.
First written 2026-12-23 23:00 PT; completed 2026-12-24 PT 00:22 with `results.json` (`run.py`, 2,000 pair-bootstrap draws, seed 0).

## Decision

R, m23's refit ratio over the best-size random floor on seeds 30 + 31, is **2.18**. The bar for `high` was 1.7, with 374
scored routes (300 needed) and 5 primary units (2 needed). Result: **`high`**. The fixed sentence:

> A second fresh two-seed pool without seed 29 keeps m23's level, so the high fresh reading does not need seed 29.

**One unit carries R.** PedestriansOnRoad (6 failing routes) scores 0.598 and the other four 0.100 to 0.149. Without it R is
1.21 (post hoc, `results/h21/h27b-check-20261224/report.md`). An independent recount from the stored routes and
groups gives the same counts and scores, and R 2.19. It did not refit the groups. The same unit carries every other fresh
pool that reads high (`results/h21/unit-reliance/report.md`; it gives 1.20 here, on the stored floor stream).

R's pair-bootstrap interval is [1.14, 2.30]. It covers both bars, so the sampling noise alone does not rule out a `low`
or `no_conclusion` pool. The rule uses the point only. H27's own locked decision on seeds 27 + 28 stays `no_conclusion` (1.27).

## All refit pools (descriptive; score over the best-size random floor, `read-*.json`)

| Pool (seeds) | Scored / failing routes | Primary units | m23 | m40 | j09 | query-mean | img-mean-allseq | B3-infraction | B3-behaviour |
|---|---|---|---|---|---|---|---|---|---|
| **30 + 31 (decides)** | 374 / 127 | 5 | **2.18** | 2.17 | 1.48 | 1.76 | 1.23 | 2.05 | 1.71 |
| 27, 28, 30, 31 | 767 / 253 | 7 | 2.84 | 1.75 | 1.74 | 2.69 | 1.53 | 2.37 | 2.11 |
| 27 to 31 | 963 / 315 | 7 | 3.14 | 2.02 | 1.85 | 2.84 | 2.01 | 2.44 | 2.13 |
| 27 + 31 (A40) | 381 / 125 | 6 | 1.51 | 1.38 | 1.24 | 1.31 | 1.11 | 1.61 | 0.97 |
| 28 + 30 (A5000) | 386 / 128 | 5 | 2.51 | 1.63 | 1.62 | 2.75 | 1.98 | 1.91 | 1.77 |

Ratios can grow with pool size, so compare two-seed pools with each other only.

- **m23 is not shown to beat behaviour on seeds 30 + 31:** +0.048 [-0.022, 0.110]. Only B3-infraction's interval clears
  B3-behaviour there: +0.035 [0.004, 0.072].
- **Two-seed pools vary widely:** m23 reads 1.51 on the A40 pair and 2.51 on the A5000 pair. Each GPU type has two of these
  seeds, so the gap cannot be pinned on the GPU.
- **Lost routes:** seed 30 lost 8 (192 scored, 63 failing), seed 31 lost 18 (182 scored, 64 failing); seeds 27 and 28 lost 1
  and 6. No route was rerun. At 19:33 PT on 2026-12-23 seed 31 had 10 crashes, 8 of them CARLA dying at startup, and three
  tasks that hung before driving (up to 9 routes). With the stored groups held fixed, R is 2.19 if every lost route had passed
  and 1.63 under the worst pass or fail pattern. That is not a full bound, since the groups cannot be refit (post hoc, `results/h21/h27b-check-20261224/report.md`).
- This says nothing about other models.

## Intervals, fixed units and fixed groups (descriptive)

Point and 95% pair-bootstrap interval, groups held fixed in each resample. U4 is BadParking, CustomObstacles, FullyBlocked
and PedestriansOnRoad. "Groups fixed" scores the axes fit once on all five seeds. Each resample holds fewer
distinct failing routes and repeats some, which raises the random floor, so most points sit in the upper half of their
intervals (one is just above its interval).

| Pool | m23, primary units | m23, U4 | B3-infraction, primary | B3-behaviour, primary |
|---|---|---|---|---|
| 30 + 31 (decides) | 2.18 [1.14, 2.30] | 2.52 [1.25, 2.76] | 2.05 [1.32, 2.08] | 1.71 [1.10, 1.73] |
| 27 + 28 (H27) | 1.27 [0.80, 1.41] | 1.35 [0.81, 1.63] | 1.89 [1.28, 2.05] | 1.19 [0.79, 1.68] |
| 27, 28, 30, 31 | 2.84 [1.69, 3.03] | 3.41 [1.79, 3.92] | 2.37 [1.70, 2.54] | 2.11 [1.43, 2.40] |
| 27 to 31 | 3.14 [1.89, 3.47] | 3.70 [1.96, 4.40] | 2.44 [1.77, 2.65] | 2.13 [1.43, 2.50] |
| 27 + 31 (A40) | 1.51 [0.75, 2.01] | 2.00 [0.93, 2.78] | 1.61 [1.10, 1.65] | 0.97 [0.59, 1.12] |
| 28 + 30 (A5000) | 2.51 [1.76, 2.49] | 2.92 [2.01, 3.01] | 1.91 [1.23, 2.01] | 1.77 [1.09, 1.99] |
| 27 + 28, groups fixed | 2.11 [1.15, 2.17] | 2.99 [1.43, 3.27] | 1.88 [1.28, 2.03] | 1.37 [0.87, 1.80] |
| 30 + 31, groups fixed | 2.40 [1.18, 2.55] | 2.81 [1.30, 3.08] | 2.05 [1.32, 2.08] | 1.62 [1.03, 1.67] |

- **m23's low reading on 27 + 28 goes with the groups refit on that pool.** With groups fit on all five seeds, m23 scores 2.11
  on seeds 27 + 28 and 2.40 on 30 + 31; refit on each pair alone, 1.27 and 2.18. The larger fit isolates 5 of the 6
  PedestriansOnRoad failures of 27 + 28 in one group, and the small fit does not. m40 moves the other way (1.38 refit, 0.98
  fixed). The five-seed fit scales features on all 963 routes and groups the 315 failing ones, the scored routes included, so
  this is not a held-out score.
- **The gap between the two pairs just clears 0:** the paired difference is +0.92 [0.04, 1.25] (post hoc,
  `results/h21/h27b-check-20261224/report.md`). Groups and units are held fixed in each resample, so the noise of
  refitting is left out.
