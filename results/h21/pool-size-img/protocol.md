# Does the img-mean view's floor ratio depend on pool size? (protocol)

**Post hoc, exploratory.** Written 2026-12-10 before `run.py` exists. It chooses no method and changes no locked
reading (H27 stays `no_conclusion`). Trigger: standing backlog item 4. `../pool-size/report.md` found that refit rows
(m23, m40, query-mean) score higher against random groups on bigger pools, while B3-infraction does not, but it left
out the img-mean view. Whether img-mean also rises with pool size decides whether its floor ratio can be compared
across pools of different size (SimLingo test pool, H21b, H27).

## Which img-mean row

- **Scored: `img-mean-allseq`**, SimLingo's whole-sequence layer-10 mean (m03 on `cache-w50.npz`, site `all_tokens`,
  layer 10), built by the amendment lines of `docs/research/experiments/h27-fresh-seeds/axes.sh`. This is the
  "reported beside it, labelled" reading in `docs/prereg-views.md`, not the tagged row.
- **Not scored: `img-mean`** as tagged in `docs/prereg-views.md` (mean over the 512 image tokens at LLM layer 10,
  `llm10`). Its input is the unpooled capture. The H21b pooled caches (`results/savio/f2d-h21b/pooled/cache.npz`,
  `cache-w50.npz`) hold only the sites `all_tokens`, `driving_queries` and `vision_bridge`, so the tagged row cannot be
  built on H21b locally. The answer below covers `img-mean-allseq` only.

## What was already seen

`pool-size/run.py` runs `axes.sh` in full, so `../pool-size/draws.json` already stores an img-mean-allseq ratio for
all 31 draws; `pool-size/report.md` did not report them. Before writing this protocol I saw two of those cells:
n34-d0 (1.26) and n100-full (1.81, also in `../top10-secondary/report.md`). I have not summarised the rest, and I do
not open `../floor-ratio-ci/refit-draws.json` (its 67-pair draws may carry the row).

## Procedure

- Pool: H21b, `results/savio/f2d-h21b/pooled` (inputs) and `results/h21/h21b` (routes, manifest). Pairs are the
  manifest `base_id` with the `-sNN` seed suffix stripped (prereg A1): 100 pairs.
- Draws: exactly `pool-size/run.py`'s plan, imported from it unchanged (`draw_plan`, `one_draw`): numpy seed 0, ten
  draws each of 34, 50 and 67 pairs, then the full pool (100 pairs) once; 31 draws. Each draw cuts the inputs to the
  drawn pairs, refits every row with `axes.sh` unchanged, and scores with `read.py` unchanged.
- Rows reported: img-mean-allseq (the question), with m23, query-mean and B3-infraction beside it for context.
- Per size: median and range over draws of each ratio; failing routes, units and floor as in pool-size.

## Gates (before any summary is read)

1. **Reproduction.** For every one of the 31 draws, the new m23 and query-mean ratios equal those in
   `../pool-size/draws.json` (tolerance 1e-9). If any differs, stop and report the gate failure only.
2. **Consistency.** The new img-mean-allseq ratios equal the ones already stored in `../pool-size/draws.json`. A
   mismatch is reported; the new values are used.

## How it will be read

The rise is the full-pool ratio minus the median ratio over the ten 34-pair draws. If img-mean-allseq's rise is above
0.5, its floor ratio is size-dependent and compares only at matched pool size; if it is below 0.3, it is not
size-dependent at this resolution; from 0.3 to 0.5, no conclusion. These are pool-size's bars, reused unchanged.

## Limits

- In-sample subsets of one dev pool (seeds 24-26); units are admitted per draw.
- The 100-pair point is one pool, not a median over draws, so the rise carries the noise of one draw.
- Not the tagged `img-mean` row (see above); whether that row behaves the same is untested here.
