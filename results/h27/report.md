# H27 result: fresh SimLingo seeds

Protocol: `docs/research/experiments/h27-fresh-seeds/protocol.md` (a101bb5, with amendments, every one committed
before any H27 route drove). The single read is Savio job 42759540 (log `read-job-42759540.log`), and its output is
`read.json`. `read.py`'s fixed sentence is quoted below.

## Locked decision: `no_conclusion`

> "On fresh SimLingo seeds the search finalist's level is between its in-sample level and random groups; H27 does not
> separate selection from the change of model."

m23's ratio to the random-group floor on the fresh pool is **1.27**. The protocol's bars are held at 1.7 or above
and fell at 1.2 or below.

## Pool

| Seed | GPU | Routes scored | Failing | Lost (startup crash, no outcome) |
|---|---|---:|---:|---:|
| 27 | A40 | 199 | 61 | 1 |
| 28 | A5000 | 194 | 65 | 6 |
| Both | | 393 | 126 | 7 of 400 |

- **Primary units.** `units_rule` admitted 7 units on this pool: Animals, BadParking, ConstructionPedestrian,
  ConstructionPermutations, CustomObstacles, FullyBlocked and PedestriansOnRoad. This is not H21b's set of 6, which
  has RightConstruction and lacks the two Construction units.
- **Floor.** The best-size random-group floor is 0.0985.

## All rows (descriptive except m23)

| Row | Score | Ratio to floor | Minus B3-behaviour [95% pair bootstrap] |
|---|---:|---:|---|
| m23 (decision row) | 0.125 | 1.27 | +0.008 [−0.075, 0.039] |
| m40 | 0.135 | 1.38 | +0.019 [−0.065, 0.076] |
| j09 | 0.159 | 1.62 | +0.042 [−0.042, 0.079] |
| query-mean | 0.167 | 1.70 | +0.050 [−0.040, 0.102] |
| img-mean-allseq | 0.163 | 1.66 | +0.047 [−0.038, 0.103] |
| B3-infraction | 0.186 | 1.89 | +0.069 [0.021, 0.105] |
| B3-behaviour | 0.117 | 1.19 | — |

## Against the references fixed before the data (descriptive)

- **m23's 1.27 is below every in-sample two-seed pool.** Those pools scored 2.00, 1.64 and 1.86
  (`in-sample-reference.json`). It is also below the lowest of ten in-sample draws of similar size: 67 pairs gave a
  median of 2.02 and a range of 1.33 to 2.57 (`results/h21/pool-size/report.md`).
- **m40 shows the same pattern.** Its fresh ratio is 1.38, against 1.86 on the full in-sample pool and a median of
  1.82 at 67 pairs.
- **The unsearched infraction log fell less.** It scores 1.89 fresh, just below its in-sample two-seed range of 2.00
  to 2.18.
- **query-mean scores 1.70**, against a median of 2.06 at 67 pairs.
- **B3-behaviour drops to 1.19.**

So on fresh data from the same model, the two search finalists fell further than the infraction log, which also
fell a little, and below their in-sample range. That direction would fit selection inflation. But the infraction
log also fell and the unit set and GPU type changed, so by the rule fixed in advance the read is no conclusion,
and these comparisons are descriptive. Three things limit them:
- the unit set changed;
- seed 28 drove on A5000s;
- two seeds are a small pool.

## Three-seed read (descriptive)

The protocol's 2026-12-07 amendment, committed before any H27 route had an outcome, adds seed 29 and a second read
on seeds 27 + 28 + 29. That read is descriptive. **The locked decision above stays `no_conclusion`.** `read.py`
prints its fixed "held" sentence for this pool only because it applies the same bars to whatever pool it reads.
The read is Savio job 42759542 (log `f2d-dev-cpu-42759542.out`), and its output is `read3.json`.

- **Pool.** Seed 29 scored 196 routes, 62 failing. The three seeds give 589 routes and 188 failing.
- **Primary units.** `units_rule` admitted 6 units. Wall is removed from the primary set by the protocol, so the
  read scores 5: BadParking, CustomObstacles, FullyBlocked,
  PedestriansOnRoad and RightConstruction. This differs from the two-seed read's 7: Animals and both Construction
  units drop out, and RightConstruction returns.
- **Floor.** The best-size random-group floor is 0.0844.

| Row | Score | Ratio to floor | In-sample three-seed ratio (H21b) | Minus B3-behaviour [95% pair bootstrap] |
|---|---:|---:|---:|---|
| m23 (decision row on two seeds) | 0.234 | 2.78 | 2.11 | +0.085 [−0.041, 0.157] |
| m40 | 0.168 | 2.00 | 1.86 | +0.019 [−0.090, 0.123] |
| j09 | 0.146 | 1.73 | — | −0.004 [−0.128, 0.044] |
| query-mean | 0.232 | 2.75 | — | +0.083 [−0.022, 0.148] |
| img-mean-allseq | 0.104 | 1.24 | — | −0.045 [−0.156, 0.010] |
| B3-infraction | 0.178 | 2.11 | 2.38 | +0.028 [−0.034, 0.077] |
| B3-behaviour | 0.150 | 1.77 | 1.48 | — |

The in-sample column is the full H21b pool (`results/h21/bca-floor/report.md`, H21b rows).

On three fresh seeds both finalists score above their in-sample three-seed ratios (m23 2.78 against 2.11, m40 2.00
against 1.86), and the infraction log scores below its own (2.11 against 2.38). B3-behaviour also rose (1.77 against
1.48). So the gaps to the in-sample ratios point the other way from the two-seed read, where the finalists fell
further than the infraction log, but all of these gaps are within noise. Two things limit the read:
- the scored units changed between the two-seed and three-seed reads. A post hoc rescore on fixed unit sets
  (`fixed-units/report.md`) puts the larger share of m23's rise on the third seed (1.35 to 2.92 on the four shared
  units), with the units also moving it by 0.08 to 0.69; one pool per size and no intervals, so seed and pool size are
  not separable;
- every interval against B3-behaviour includes 0.
