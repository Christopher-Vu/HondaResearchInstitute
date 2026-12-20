# Selection inflation within SimLingo's development pool (result)

**Post hoc, exploratory.** Protocol: `protocol.md`, committed (39b0b30) before `inflation.py` ran. Output:
`inflation.json`. Run: `python results/h21/selection-inflation/inflation.py --data ~/autoresearch-local/data`.
The script first rescores m23, m40, j09, B3-behaviour and B3-infraction on the full H21b pool and asserts they equal
the recorded rescore-primary values (0.1900, 0.1680, 0.1332, 0.1330, 0.2142); it does.

## Answer

**No conclusion, by the protocol's rule: the folds disagree in sign.** Selection inflation (winner's shrinkage minus
the median candidate's shrinkage), rescore primary units, 53 candidates:

| Held-out seed | Winner on the other two | In | Out | Winner's rank on held-out | Inflation |
|---|---|---:|---:|---:|---:|
| 24 | m23 | 0.206 | 0.167 | 9 / 53 | +0.042 |
| 25 | m23 | 0.165 | 0.256 | 1 / 53 | −0.058 |
| 26 | m15-source | 0.203 | 0.170 | 3 / 53 | +0.008 |
| Mean | | | | | −0.003 |

Sensitivity rows give the same reading:
- Content-distinct candidates (46; route-L8 appears as 8 files holding 1 grouping): +0.041, −0.059, +0.010.
- The reports' units (CustomObstacles, Wall, PedestriansOnRoad): m23 wins every fold and ranks 1 of 53 on every
  held-out seed; inflation +0.052, −0.025, −0.025.

Descriptive (measured): on the primary units m23 is the best candidate on held-out seeds 25 and 26, and j29 on 24.
B3-infraction, never selected, scores 0.200 / 0.233 / 0.208 on the held-out seeds against the winner's 0.167 / 0.256
/ 0.170, so within SimLingo the winner does not clearly beat the infraction log either.

## Deviations from the protocol (disclosed after a critic review)
- The protocol merged byte-identical files only. The 8 route-L8 files differ in bytes but hold the same axes, so
  the primary pool counts one grouping 8 times. The content-distinct row above removes that; it moves each fold by
  at most 0.002.
- An axis left empty after restriction to a seed subset is dropped before `first_distinct`; the protocol did not say.
- Ties in held-out rank follow the candidates' discovery order, not file name; no tie affected a reported rank.

## What it means

Within SimLingo, picking the best of 53 groupings did not show a consistent winner's-curse drop on a held-out seed,
and m23 mostly stays on top. This does not show that selection played no part in the finalists' fall on UniAD: every
candidate, m23 included, was built while all three seeds were visible, so held-out scores are not clean, and the
protocol marks any inflation found here as a lower bound. The test cannot separate selection from the change of
model; it only fails to find selection inside one model.

## Review note, 2026-12-20 (mock-paper review r40)

"Every candidate, m23 included, was built while all three seeds were visible" (What it means, above) is too broad for
the two finalists. m23 and m40 were frozen at tag `f2d-freeze-1` (2026-11-16 23:03 PT); the dev pool's seeds 25 and 26
were first cached on 2026-11-19 (Savio job 41570198; `docs/JOURNAL.md`, 2026-11-19), so no score on those seeds entered
their selection, though the record cannot tell whether those outcomes were seen (`results/h21/freeze-provenance.md`).
Their axis files in this check are still fit on all 593 routes. Candidates built after 2026-11-19 did have all three
seeds in view. The mock paper uses this narrower reading (Appendix D). No number in this report changes.
