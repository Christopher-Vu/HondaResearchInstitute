# Why does m15-source score above m23 on the three-seed H27 pool? (protocol)

**Post hoc, descriptive.** Written 2026-12-14 by laptop worker 20261214-180000-d21 (robustness analysis D21,
backlog item 4, H27 side) and committed before `run.py` exists or any number it governs is computed. It rescores
stored axes only: nothing is refit, no method is scored that was not already stored, and nothing is chosen or tuned.
H27's locked reading stays `no_conclusion` (`results/h27/report.md`). Dev data only; nothing reads `gaps/sealed/` or
any UniAD file.

## Question

D19 (`results/h21/h27-selection-inflation/report.md`) found that on the three-seed H27 pool m15-source wins every
leave-one-seed-out fold and m23 wins none, and that m15-source is first on every held-out seed. m23 is built from
m15-source: `pool_axes.py` takes m15-source and route-L8 in turn (first axis of each, then the second of each, and
so on), skips an axis whose Jaccard with a kept one is 0.8 or more, and stops at 10. So m23 can only lose to its own
ingredient in three ways. This asks which one carries the lead, on which unit, and through which failing routes.
It tells a reader whether "m15-source beats m23 on H27" is a property of the grouping itself or of how m23 merges it.

## Data

- **Pool:** `results/savio/f2d-h27/res3/manifest.json` and `routes.jsonl` (589 routes, 188 failing), loaded by
  `score_views.load_model` as D19 does.
- **Axes:** `results/h27/axes3/m15-source.json`, `route-L8.json` and `m23.json`, as stored. No other file.
- **Units:** the three-seed read's primary units (`read3.json` `primary_units`): BadParking, CustomObstacles,
  FullyBlocked, PedestriansOnRoad, RightConstruction.
- **Metric:** the rank-averaged best match (mean over k = 1..10 of the best Jaccard among the first k axes; the
  H27 read's metric), per unit, then the unweighted mean over units. On a seed subset, routes, unit members and axes
  are restricted as in D19's `inflation.score`: an axis left empty is dropped, identical axes keep the first, and a
  unit with no failing route in the subset is dropped. The top-10 best match (the best Jaccard among all 10) is
  reported beside it, descriptively.

## Decomposition (fixed now)

Each axis of m23 is labelled with its source and its rank in that source by replaying the round robin on the two
stored source files. For one unit on one pool:

- S_src: m15-source's score.
- S_kept: the score of only those m15-source axes that are in m23, in m15-source's order (padded as the metric pads).
- S_slots: m23 with every route-L8 axis replaced by an empty axis, so each kept m15-source axis sits at its m23 rank.
- S_m23: m23's score.

The lead G = S_src − S_m23 splits exactly into three terms that sum to it:

- **Dropped** = S_src − S_kept: m15-source axes that m23 does not hold (skipped as near-duplicates or cut by the
  budget of 10). Each dropped axis is named as "duplicate" or "budget".
- **Delay** = S_kept − S_slots: the kept axes sit later in m23 than in m15-source, and the metric rewards early
  matches. Zero under top-10.
- **Route-L8** = S_slots − S_m23: what route-L8's axes add. It is 0 or negative, so it shrinks the lead.

The row's terms are the unit terms averaged over the units.

## Outputs per pool

Pools: the full three-seed pool (primary), and each single seed 27, 28 and 29 (D19's held-out sides).

- S_src, S_m23, G and the three terms, per unit and for the row, on both metrics.
- For each unit: m15-source's best axis (rank, size, failing unit routes it holds out of the unit's total), whether
  m23 holds it and at which rank, and m23's best axis with its source and source rank.
- For the leading unit on the full pool: its failing routes by seed and by pair (`-sNN` stripped), and which of them
  m15-source's best axis holds.

## Decision rule (fixed before any number)

Bar 0.02, as D19's (about one route moved in or out of a best axis, averaged over 5 units; a judgment).

1. **Lead.** If the full-pool G is 0.02 or less, the answer is "no lead to explain on the full pool" and nothing
   below is read as an answer.
2. **Mechanism.** The leading term is the largest of Dropped, Delay and Route-L8 on the full pool. The answer names
   it ("dropped axes", "delay") if it is at least 0.5 G; otherwise "mixed".
3. **Unit.** A unit's part of G is its unit G divided by 5. The answer names "one unit" if the largest part is at
   least 0.5 G; otherwise "spread".
4. **Seeds.** On each single seed with G > 0.02, record the leading term. "Same on every seed" if all such seeds
   share the full pool's leading term; otherwise "not the same". A seed with G ≤ 0.02 is listed and not counted.

The answer is **clear** if rule 1 passes and rule 2 names a mechanism. Only then is one sentence added to
`research/findings.md` item 2, beside D19's sentence. Top-10 numbers never enter a reading.

## Gates, before any output is written

- Replaying the round robin (`pool_axes.py`'s rule: Jaccard < 0.8, budget 10) on the stored m15-source and route-L8
  axes gives the stored m23 axes exactly, in order.
- The primary units equal `read3.json`'s, and m23's full-pool row score equals `read3.json`
  (`scores.rows.m23.rank_averaged`) to 1e-9.
- On each single seed, m15-source's and m23's row scores equal D19's held-out scores in
  `results/h21/h27-selection-inflation/results.json` to 1e-9.
- Each unit's per-unit scorer equals `score_views.rank_averaged_best_match`, the row mean equals
  `inflation.score`, and the three terms sum to G for every unit and pool to 1e-12.

`check.py` recounts the full-pool numbers in plain Python without importing `run.py`, `score_views` or `inflation`.

## What was seen before this file (disclosure)

- D19's fold scores, including m15-source and m23 on each held-out seed (for example seed 27: 0.257 and 0.224).
  m15-source's full-pool score and every per-unit score of m15-source on H27 have not been seen.
- The axis sizes of the three files, read to plan the replay: m15-source 179, 9, 147, 32, 137, 16, 16, 10, 13, 3;
  route-L8 155, 33, 145, 10, 15, 11, 7, 4, 3, 117; m23 179, 155, 9, 33, 32, 10, 137, 15, 16, 11. From the sizes,
  m23 appears to skip m15-source's third axis and to hold none of its last four. Which units those axes match was
  not looked at.
- `results/h21/h27-unit-decomp/` gives m23's per-unit scores on the two-seed pool (seeds 27 + 28), not this pool.
- On H21b, `results/h21/small-axis-displacement/` found m23's PedestriansOnRoad match came from a 4-route
  m15-source axis at rank 7. That suggests, before any H27 number, that small late m15-source axes may matter here
  too. It is a prior guess, stated so the reading can be checked against it.

## Known limits

- One model, one pool; per-seed units hold a few failing routes each, so single-seed terms swing.
- Every axis was fit on the full three-seed pool, so the single-seed numbers are not held out.
- The decomposition says where the lead sits in m23's construction. It does not say m15-source is the better
  method: it was never selected on H27, and nothing here selects it.
