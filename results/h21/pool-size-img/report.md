# Pool-size dependence of the img-mean view (result)

**Post hoc, exploratory.** Protocol: `protocol.md` (91663b4), committed before `run.py` (1eef0cd) ran. Outputs:
`draws.json` (31 draws), `summary.json`, `run.log`; recount: `check.py`. Every number below is **measured** by that
run. It chooses no method and changes no locked reading.

## Answer

**By the protocol's rule, img-mean-allseq's floor ratio is not size-dependent at this resolution.** Its full-pool
ratio minus its median over the 34-pair draws is +0.01, under the 0.3 bar. On the same draws m23 rises by 0.60 and
query-mean by 0.86. This covers the whole-sequence layer-10 mean only, not the tagged `img-mean` row (see Limits).

| Pairs | Failing (median) | Units (median) | Floor (median) | img-mean-allseq | m23 | query-mean | B3-infraction |
|---:|---:|---:|---:|---|---|---|---|
| 34 | 59 | 2.5 | 0.143 | 1.79 (1.26-2.48) | 1.51 (0.83-2.71) | 1.46 (1.02-2.28) | 2.20 (1.51-3.66) |
| 50 | 85 | 5 | 0.122 | 1.99 (1.35-3.06) | 1.85 (1.71-1.98) | 1.84 (1.65-2.19) | 2.11 (1.73-3.03) |
| 67 | 115.5 | 5 | 0.107 | 2.07 (1.27-2.39) | 2.02 (1.33-2.57) | 2.06 (1.44-2.58) | 2.09 (1.98-2.33) |
| 100 | 174 | 6 | 0.090 | 1.81 | 2.11 | 2.32 | 2.38 |
| Rise, 34 to 100 | | | | **+0.01** | +0.60 | +0.86 | +0.18 |

Cells are the median over 10 draws, with the range in brackets; 100 pairs is the single full pool.

**Gates passed.** All 31 draws reproduce `../pool-size/draws.json`'s m23 and query-mean ratios exactly (largest
difference 0.0). The img-mean-allseq ratios also equal the values already stored there (largest difference 0.0), so
this run adds a summary, not new draws. `check.py` recounts the medians and rises from `draws.json` without `run.py`'s
code and agrees.

## What it means

- img-mean-allseq does not follow the refit activation rows. Its median does climb from 1.79 at 34 pairs to 2.07 at
  67 pairs (+0.28, still under 0.3), but the full pool falls back to 1.81. So its ratio on pools of different size is
  not shown to be biased upward by size, unlike m23 and query-mean.
- **For cross-pool comparison** (SimLingo test pool, H21b, H27): this does not license comparing img-mean-allseq ratios
  across sizes; it only removes the specific upward size effect found for the other refit rows. The draw-to-draw range
  at each size (about 1.2 wide at 34 and 50 pairs) is larger than any size trend.

## Limits

- **Not the tagged row.** `docs/prereg-views.md` tags SimLingo's `img-mean` as the mean over the 512 image tokens at
  layer 10 (`llm10`). That site comes from the unpooled capture and is not in H21b's pooled caches (sites present:
  `all_tokens`, `driving_queries`, `vision_bridge`), so it could not be tested locally. Findings' "img-mean 116%"
  concerns that row; whether it behaves like img-mean-allseq is untested.
- The 100-pair point is one pool, not a median, and the rise rests on it. Measured against the 67-pair median instead,
  the change would be −0.26 (a fall); the protocol fixed the 100-pair point. Neither reading is a rise over 0.5.
- In-sample subsets of one dev pool (seeds 24-26); units are admitted per draw.
- Before the protocol was written, two of the 31 img-mean-allseq cells had been seen (n34-d0 1.26, n100-full 1.81),
  because `pool-size/run.py` already stored the row (`protocol.md`, "What was already seen").
