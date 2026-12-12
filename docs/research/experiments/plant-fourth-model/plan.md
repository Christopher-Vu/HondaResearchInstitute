# Plan: Finding 1 on a fourth model, PlanT 2.0 (draft, not locked)

Written 2026-12-11 at Jerry's request ("plan a second blind model for Finding 1"). Nothing here has run. It becomes a
protocol only when it is committed as one before any PlanT outcome is scored against Fail2Drive types.

## Question

Finding 1 says grouping frame captions ranks above grouping by behaviour on all three models, but only UniAD was
blind, on two units with 27 failing routes. Does the caption-over-behaviour ranking hold on a fourth model?

## Why PlanT 2.0 cannot be blind on Fail2Drive

- Chris's Lane P already drove base PlanT 2.0 on all 200 Fail2Drive routes, seeds 101-103: 554 rollouts, 518 valid,
  162 failing. Pass or fail per route was read, and every failure was captioned and grouped (`docs/STATUS.md:268-281`;
  `docs/prereg-closed-loop.md:89-101`).
- The Lane P targeted list names the failure types of 34 routes in its filenames
  (`results/closed-loop/eval/targeted-P.txt`).
- So a new PlanT run on these routes could be blind only to new seeds, not to the routes or their failure modes.

A truly blind fourth model is also out of budget. UniAD's first arrays alone cost about 17,800 SU
(`docs/WHAT_BROKE.md:265`). The study has about 1,330 SU of its 10,000 left (7,307 before H27, plus about 1,366 for H27,
counted as CPU-hours x 3.67).

## What is still possible: a type-blind, not blind, replication

Nobody has scored a grouping method against Fail2Drive's failure types on PlanT's pool. The Lane P rule kept type
labels unread (`docs/prereg-closed-loop.md:60`). So the scoring itself can be fixed in advance, though the outcomes
were seen.

- **Pool:** Lane P's discovery pool as frozen before grouping (seeds 101-103, 518 valid rollouts, 162 failing).
- **Rows:** caption (Finding 1's caption row) and B3-behaviour (the primary rival), with B3-infraction as a comparison.
  The activation rows (m23, m40, B7-pool, query-mean) are left out: PlanT reads object boxes, has no capture hook
  (`adapters/plant/plant_capture_agent.py:4`), and choosing a layer now would be a post hoc design decision.
  img-mean has no image site on PlanT.
- **Scoring:** the units rule, rank-averaged best-match score and pair bootstrap of `docs/prereg-views.md`, unchanged,
  read once.
- **Label:** "fourth model, outcomes seen, type scoring fixed before the read". It cannot be reported as blind.
- **Caption row check:** Lane P captioned the last 4 frames before each failure on the Batch API with its own grouping
  (consensus run 4). Before locking, confirm this is the same caption row as Finding 1, or rerun Finding 1's caption
  pipeline on the same frames (cost: a few dollars of API, estimate).

## Cost

- GPU: none. The drives are done.
- CPU: scoring runs in seconds (the H27 rescore took 4 s on the laptop).
- API: at most a few dollars if the caption row must be rebuilt (Lane P's captions cost about $1.77).

## Test (2026-12-11): blocked on data access

The test checked whether the pool's data can be reached. It cannot, from this side:
- the Lane P jobs (42451902-42451907) ran on Chris's Savio account, in `/global/scratch/users/christophervu/hri-tfpp`
  (`sacct` WorkDir);
- the frames folder named in `docs/STATUS.md:281`, `.runtime/caption-frames/plant/`, is not on this laptop;
- this side does not read Chris's scratch (`research/findings.md`, "This side cannot read Chris's scratch").

## Next step (needs Chris)

Ask Chris on issue 9 to share, read-only, the per-rollout outcomes (`results/savio/closed-loop-plant-f2d/s101-s103`),
the failing frames and the caption groups. Once they are shared, the plan above is locked as a protocol, committed,
and read once.
