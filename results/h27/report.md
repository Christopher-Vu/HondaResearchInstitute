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
