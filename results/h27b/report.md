# H27b: two more fresh SimLingo seeds (30 and 31)

Protocol: `docs/research/experiments/h27b-seeds-30-31/protocol.md` (1027a01a), committed before any route ran. Measured.
Written 2026-12-23 PT 23:00. **Incomplete:** the bootstrap interval of R, the fixed-group and the fixed-unit readings
(`results.json`, from `run.py`) were still running when this was written.

## Decision

R, m23's refit ratio over the best-size random floor on seeds 30 + 31, is **2.18**. The bar for `high` was 1.7, with 374
scored routes (300 needed) and 5 primary units (2 needed). Result: **`high`**. The fixed sentence:

> A second fresh two-seed pool without seed 29 keeps m23's level, so the high fresh reading does not need seed 29.

The rule uses the point only. H27's own locked decision on seeds 27 + 28 stays `no_conclusion` (1.27).

## All refit pools (descriptive; score over the best-size random floor, `read-*.json`)

| Pool (seeds) | Scored / failing routes | Primary units | m23 | m40 | j09 | query-mean | img-mean-allseq | B3-infraction | B3-behaviour |
|---|---|---|---|---|---|---|---|---|---|
| **30 + 31 (decides)** | 374 / 127 | 5 | **2.18** | 2.17 | 1.48 | 1.76 | 1.23 | 2.05 | 1.71 |
| 27, 28, 30, 31 | 767 / 253 | 7 | 2.84 | 1.75 | 1.74 | 2.70 | 1.53 | 2.37 | 2.11 |
| 27 to 31 | 963 / 315 | 7 | 3.14 | 2.02 | 1.85 | 2.84 | 2.01 | 2.44 | 2.13 |
| 27 + 31 (A40) | 381 / 125 | 6 | 1.51 | 1.38 | 1.24 | 1.31 | 1.11 | 1.61 | 0.97 |
| 28 + 30 (A5000) | 386 / 128 | 5 | 2.51 | 1.63 | 1.62 | 2.75 | 1.98 | 1.91 | 1.77 |

Ratios grow with pool size, so compare two-seed pools with each other only.

- **m23 is not shown to beat behaviour on seeds 30 + 31:** +0.048 [-0.022, 0.110]. Only B3-infraction's interval clears
  B3-behaviour there: +0.035 [0.004, 0.072].
- **Two-seed pools vary widely:** m23 reads 1.51 on the A40 pair and 2.51 on the A5000 pair. Each GPU type has two of these
  seeds, so the gap cannot be pinned on the GPU.
- **Lost routes:** seed 30 lost 8 (192 scored, 63 failing), seed 31 lost 18 (182 scored, 64 failing). No route was rerun.
  Eight of seed 31's were CARLA dying at startup; three tasks hung before driving.
- This says nothing about other models.
