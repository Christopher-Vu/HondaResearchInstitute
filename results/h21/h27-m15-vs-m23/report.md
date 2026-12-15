# Why m15-source scores above m23 on the three-seed H27 pool (result)

**Post hoc, descriptive.** Robustness analysis D21. Protocol: `protocol.md` (911673e), committed before `run.py`
existed or any number below was computed. Code and outputs: `run.py`, `test_run.py`, `results.json`, `run.log`, and
the independent recount `check.py` / `check.log` (dc44f16). Every number is **measured** by that run. Only stored
axes were rescored (`results/h27/axes3/`): nothing was refit, no new method was scored, and nothing was chosen.
H27's locked reading stays `no_conclusion`.

## Answer

**By the protocol's fixed rule the answer is clear: the lead is "delay".** m15-source scores 0.262 on the full pool
and m23 0.234, a lead of +0.027. That is only 0.007 above the 0.02 bar. Of the lead:

- **+0.034 is delay.** m23 holds most of m15-source's useful axes, but its round robin puts each one later. m15-source's
  axis 2 becomes m23's axis 3, and axis 6 becomes axis 9. The rank-averaged metric rewards an early match, so the
  same axis scores less in m23.
- **+0.010 comes from dropped axes.** m23 skips m15-source's axis 3 as a near-duplicate and cuts axes 7 to 10 at
  the budget of 10.
- **−0.017 comes from route-L8.** Its axes win some matches back for m23.

The same term leads on every single seed (G +0.032, +0.028, +0.031 on seeds 27, 28 and 29). So D19's "m15-source
wins every fold" mostly reflects where m23's merge puts m15-source's own axes. It does not show that m15-source groups
the failures differently from m23.

**One unit carries 55% of the lead: PedestriansOnRoad.** Both rows hold the same 9-route axis. It is m15-source's
second axis and holds 9 of the unit's 11 failing routes (Jaccard 0.818). Those 9 routes are every failing copy of
pairs f2d-86 (3 seeds), f2d-87, f2d-88 and f2d-89 (2 each). The two failing f2d-85 routes are outside it. m23 puts
that axis third, after route-L8's first axis. It therefore counts from k = 3 instead of k = 2: one step of ten,
worth +0.081 on the unit and +0.015 on the row.

**On the top-10 best match the lead has a different source.** This is descriptive; the rule does not read it. The
lead is +0.022, and delay is zero by construction. Dropped axes give +0.047 and route-L8 gives −0.025. Under that
metric, the lead comes from m23's budget cutting m15-source's small late axes. Those axes are m15-source's best
match for BadParking (axis 10, 3 routes) and CustomObstacles (axis 8, 10 routes).

## Per unit, full pool (rank-averaged)

G is m15-source minus m23. The three terms sum to G. "Best" is the axis with the highest Jaccard with the unit's
failing routes. It shows the axis rank, its size, and how many of the unit's failing routes it holds.

| Unit | Failing | G | Dropped | Delay | Route-L8 | m15-source best | In m23? | m23 best |
|---|---:|---:|---:|---:|---:|---|---|---|
| BadParking | 12 | +0.035 | +0.032 | +0.007 | −0.003 | #10, 3 routes, holds 3 (J 0.250) | no (budget) | m15 #4 at position 5, 32 routes, holds 4 (0.100) |
| CustomObstacles | 27 | +0.027 | +0.041 | 0.000 | −0.014 | #8, 10 routes, holds 7 (0.233) | no (budget) | route-L8 #1 at position 2, 155 routes, holds 26 (0.167) |
| FullyBlocked | 10 | −0.054 | +0.003 | +0.003 | −0.060 | #3, 147 routes, holds 10 (0.068) | no (duplicate) | route-L8 #4 at position 6, 10 routes, holds 3 (0.176) |
| PedestriansOnRoad | 11 | +0.075 | 0.000 | +0.081 | −0.006 | #2, 9 routes, holds 9 (0.818) | yes, position 3 | the same axis |
| RightConstruction | 6 | +0.053 | −0.026 | +0.081 | −0.002 | #6, 16 routes, holds 5 (0.294) | yes, position 9 | the same axis |
| **Row (mean)** | | **+0.027** | **+0.010** | **+0.034** | **−0.017** | | | |

Readings by the rule: lead +0.027 > 0.02 (passes). The leading term is delay, at 126% of G, so it is named. Units:
PedestriansOnRoad's part (+0.015) is 55% of G, which reads "one unit". Seeds: delay leads on all three, so the
reading is "same on every seed". The answer is clear.

RightConstruction's negative dropped term is an artefact of the decomposition. Skipping m15-source's axis 3 moves
axis 6 up one place in the "kept" list. Only FullyBlocked favours m23: a 10-route route-L8 axis matches it better
than any m15-source axis.

## Per seed (rank-averaged, row)

| Pool | m15-source | m23 | G | Dropped | Delay | Route-L8 |
|---|---:|---:|---:|---:|---:|---:|
| Full (589 routes) | 0.2615 | 0.2344 | +0.027 | +0.010 | +0.034 | −0.017 |
| Seed 27 | 0.2566 | 0.2245 | +0.032 | +0.009 | +0.043 | −0.021 |
| Seed 28 | 0.2906 | 0.2625 | +0.028 | +0.007 | +0.036 | −0.016 |
| Seed 29 | 0.2615 | 0.2303 | +0.031 | +0.020 | +0.030 | −0.019 |

On every seed, the PedestriansOnRoad axis is the same m15-source axis 2 in both rows, at m23 position 3. On seed 29,
dropped axes come close to delay (+0.020 against +0.030), through CustomObstacles (+0.072 dropped).

## Gates and checks (all passed)

- Replaying `pool_axes.py`'s round robin on the stored m15-source and route-L8 axes gives the stored m23 exactly, in
  order. m23 is m15 #1, L8 #1, m15 #2, L8 #2, m15 #4, L8 #4, m15 #5, L8 #5, m15 #6, L8 #6.
- The primary units equal `read3.json`'s. m23's full-pool score equals `read3.json` (0.23441) to 1e-9.
- On each seed, m15-source's and m23's scores equal D19's held-out scores to 1e-9.
- Each row score equals `inflation.score`. The three terms sum to G for every unit, pool and metric to 1e-12.
- `check.py` recounts the full-pool unit and row terms in plain Python. Its largest difference is 4.5e-17.
- `test_run.py` checks the replay's labels (duplicate, budget) and the sum of the terms on toy inputs (2 passed).

## Against the prior guess in the protocol

The protocol guessed that small, late m15-source axes might matter, as on H21b (`small-axis-displacement`). That is
true for BadParking and CustomObstacles, and it is the whole story under top-10. It does not hold for the unit that
leads the rank-averaged gap. On H27, PedestriansOnRoad matches m15-source's second axis, which m23 keeps.

## Limits

- The lead is small: 0.027 against a bar of 0.02. A single route moved in or out of one best axis could change the
  reading. No interval was computed.
- Every axis was fit on the full three-seed pool, so the per-seed numbers are not held out.
- This explains where the lead sits in m23's construction, for one model and one pool. It does not make m15-source
  the better method. m15-source was never selected on H27, and nothing here selects it.
- The two metrics disagree on the source (delay for rank-averaged, dropped axes for top-10). The rule reads only the
  rank-averaged metric, the metric of the H27 read.
