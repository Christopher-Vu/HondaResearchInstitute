# Repairable failure mass, version 1 (round 2 plan v2 §2, CONFLICTS C53)

Computed 2026-12-12 with `docs/research/experiments/closed-loop-r2/rfm.py` before any plan-v2 arm is trained or
evaluated. Numbers: `rfm-v1.json`. The pool is N = 362 base-model failures (the r2all discovery pool: round-1 pool d,
generalisation routes seeds 107-112, base routes). The rater is claude-opus-5-5 at medium effort, blind: it sees each
failure's scene caption and an arm's scenarios as the simulator builds them, under shuffled anonymous ids.

| Arm | Scenarios | Budget split | RFM (measured) | Failures matched (coverage) |
|---|---|---|---|---|
| A1 generic | none | n/a | 0.000 | 0.000 |
| A2 discovered | 6 buildable scene groups (1, 2, 4, 6, 7, 9) | by group failure count | **0.396** | 0.506 |
| A3-llm (side) | round 1's LLM hazard list, 10 items | even | 0.362 | 0.588 |
| A3-pub | SafeBench's 8 NHTSA pre-crash types (`safebench/`) | even | 0.214 | 0.329 |
| A4-rand | 8 of 34 stock types, seeded draw | even | 0.103 (mean of 10,000 draws); own draw 0.160 | 0.106 (mean) |

- A2 leads A3-pub by 0.18, above the plan's 0.1 flag, so data generation is not held for the allocation question.
- A2 leads A3-llm by only 0.03: the LLM list covers more failures (0.588 vs 0.506) but spreads its budget evenly,
  so its largest matches (work zone, 68 failures; slower vehicle, 45) are capped at a tenth of the budget each.
- A3-pub's matches pile onto one item: Vehicle Passing (built as an in-lane obstacle passed in the oncoming lane)
  takes 81 failures on 1/8 of the budget. Its turning, left-turn and Lane Changing items match none.
- A2's own groups: 172 of the 248 failures in its 6 groups match their group's built scenario. The worst is group 4
  (vehicle cutting in or crossing): 9 of 39, because its spec builds one stock type. Groups 3, 5, 8 and 10 match
  nothing, as expected (not buildable).

Metric choices fixed in this version (any later version is logged beside it): each failure counts once, at its
best-ranked match within the arm; fidelity is the spec writer's rating, and 5 for a stock type drawn as itself
(A4-rand), which favours A4-rand, not A2; A4-rand draws 8 types, as many as A3-pub has; every arm's scenario text
omits the spec's reasoning, which mentions failures. A3-pub Lane Changing is built at fidelity 2: no kind places a
slow car in the car's lane, so the writer used slow bicycles at the lane edge.
