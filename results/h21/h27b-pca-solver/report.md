# D44: H27b under a converged PCA (report)

**Post hoc, descriptive.** Protocol `protocol.md` (35ebec0d), committed before any refit. That commit also carries the H27b
recount's text corrections, by mistake. Run 2026-12-24 PT 00:40: `run.py`, 48 seconds on the laptop; numbers in `results.json`. H27b's locked
result is unchanged.

**Answer: solver-stable.** All six arms (the frozen seed 0, exact PCA, PCA seeds 1 to 4) give m23 the same ten groups, so its
ratio on seeds 30 + 31 is 2.180 [1.140, 2.302] and reads `high` in each.

| Row | Ratio, frozen | Exact PCA | Range over arms | Stored axes kept | Without PedestriansOnRoad |
|---|---|---|---|---|---|
| m23 | 2.180 [1.140, 2.302] | 2.180 | 2.180 | 10 of 10 in every arm | 1.20 |
| m15-source | 2.040 [1.000, 2.111] | 2.040 | 2.040 | 10 of 10 in every arm | 1.03 |
| m40 | 2.173 [0.836, 2.517] | 1.900 | 1.900 to 2.173 | 7 or 8 of 10 | 1.06 to 1.19 |

- **The solver does not explain the reliance on one unit.** m23 scores 0.598 on PedestriansOnRoad in every arm, and 1.20 times
  the floor without it. The recount has 1.21, from a different random-floor stream.
- m40's level on this pool depends on the solver, but it stays above 1.7.
- Gates: G1 (stored axes rebuilt) and G2 (m23 and m40 ratios equal `results/h27b/results.json`) passed.
- Not covered: the test pool, TF++ and UniAD.
