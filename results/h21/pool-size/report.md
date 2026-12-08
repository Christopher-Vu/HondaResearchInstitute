# Pool-size dependence of floor ratios (result)

**Post hoc, exploratory.** Protocol: `protocol.md`, committed (3f15a64) before `run.py` ran. Output: `draws.json`
(31 draws). The full-pool draw reproduces the recorded m23 ratio, 2.11 (sanity check).

## Answer

**By the protocol's rule, the size effect is specific to rows that are refit.** From 34 to 100 pairs, m23's median
ratio rises by 0.60, more than the 0.5 bar, while B3-infraction's moves by 0.18, under the 0.3 bar.

| Pairs | Failing (median) | Units (median) | Floor (median) | m23 | m40 | query-mean | B3-behaviour | B3-infraction |
|---:|---:|---:|---:|---|---|---|---|---|
| 34 | 59 | 2.5 | 0.143 | 1.51 (0.83-2.71) | 1.50 (0.73-2.72) | 1.46 (1.02-2.28) | 1.57 (1.26-2.91) | 2.20 (1.51-3.66) |
| 50 | 85 | 5 | 0.122 | 1.85 (1.71-1.98) | 1.83 (0.92-2.06) | 1.84 (1.65-2.19) | 1.65 (1.16-2.09) | 2.11 (1.73-3.03) |
| 67 | 115.5 | 5 | 0.107 | 2.02 (1.33-2.57) | 1.82 (1.47-2.57) | 2.06 (1.44-2.58) | 1.46 (1.07-2.30) | 2.09 (1.98-2.33) |
| 100 | 174 | 6 | 0.090 | 2.11 | 1.86 | 2.32 | 1.48 | 2.38 |

Cells are the median over 10 draws, with the range in brackets; 100 pairs is the single full pool.

## What it means

- The refit activation rows (m23, m40, query-mean) score higher against random groups on bigger pools. The
  infraction log, which is not fitted, stays near 2. So a refit row's ratio is comparable only between pools of
  similar size.
- **For H27:** a two-seed fresh pool holds about as many failing routes as the 67-pair draws. There, m23's in-sample
  ratio spans 1.33 to 2.57 around a median of 2.02, so the locked 1.7 bar sits inside the in-sample spread.
- **For the mock paper's Finding 2:** UniAD's pool is larger than SimLingo's, so this trend would, if anything, raise
  the finalists' ratio there. It does not explain their fall.

## Limits

- These are in-sample subsets of the pool m23 was selected on, and units are admitted per draw.
- The 100-pair point is one pool, not a median over draws.
