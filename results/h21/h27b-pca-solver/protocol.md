# D44: does H27b's reading survive a converged PCA? (protocol)

**Post hoc, descriptive.** Written 2026-12-24 00:38 PT, after H27b was read (2.18, `high`) and before any refit on seeds 30 + 31.
It replaces no locked result, changes no stored axis and selects no method. H27b's decision stays the seed-0 value.

**Why.** m23's groups come from a randomized PCA that is not converged (code audit r32). R rests on one group of
PedestriansOnRoad routes (`results/h21/h27b-check-20261224/report.md`), so a solver change that breaks that group could move R.

**What.** D38's code (`results/h21/pca-solver-sensitivity/run.py`), unchanged, on the pool `s30-31`: arms seed0 (the frozen
method), exact (full SVD) and PCA seeds 1 to 4; rows m23, m40, m15-source. Same scoring, floor and 2,000 pair-bootstrap draws.

**Gates.** G1: the seed0 arm rebuilds every stored axis list. G2: its m23 and m40 ratios and intervals equal
`results/h27b/results.json` to 1e-9. A failed gate stops the run.

**Readings.**
- R1 (the answer): m23's class at the point in each arm, with H27b's bars (`high` at 1.7 or more, `low` at 1.2 or less, else
  `no_conclusion`). Solver-stable if all six arms read `high`; otherwise solver-sensitive, and the paper says so.
- R2: per arm, stored m23 axes kept, m23's PedestriansOnRoad score, and m23's ratio without that unit.
- The same numbers for m40 and m15-source, with no answer attached.

All arms are reported whatever they show.
