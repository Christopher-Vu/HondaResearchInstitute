# Failure-type null: how much of each H21b row's score is the kind of crash? (report)

**Post hoc, exploratory, descriptive.** Protocol `protocol.md` (9ca4332), committed before any number here existed.
Code `run.py` and `test_run.py` (d9c9e13; 4 tests pass). Outputs `results.json`, `run.log` (52deba7). A second run
gave a byte-identical `results.json`. Every number below is **measured** on the H21b pool (SimLingo seeds 24-26, 593
scored routes, 174 failing, 100 pairs) unless it is marked otherwise. Stored axes only: no refit, no H27 file, no UniAD
file, nothing under `gaps/sealed/`.

## Answer under the locked rule

Locked cell: prereg primary units (6, no Wall), priority crash-type strata, rank-averaged best match.

- **m23 reads "mixed".** Most of its score above chance survives when the chance model keeps every failing route's
  crash type: the retained share R is 0.79 at the point estimate. But the pair-bootstrap interval of R is
  [−0.79, 0.90], so the rule can say neither "type-explained" nor "beyond type".
- **m23's lead over B3-behaviour: "lead not shown".** The raw lead's interval already includes 0
  (+0.057 [−0.004, +0.135]), so conditioning cannot rescue it. The conditioned lead is +0.058 [−0.010, +0.132].
- The other rows: m40 and j09 read "mixed", B3-infraction reads "type-explained" (R 0.07 [−0.18, 0.20]), and
  B3-behaviour reads "no reading", because its excess over plain chance is at or below 0 in 9.2% of bootstrap draws.
- The sanity expectation holds: B3-infraction, which groups routes by crash counts, keeps almost all of its score
  under the crash-type null.

No sentence goes to `research/findings.md`. The protocol allows one only if m23 reads "type-explained" or "beyond
type".

## What the question was

On H21b's primary units, the unsearched infraction log (B3-infraction, 0.214) scores above m23 (0.190). The Fail2Drive
units here are close to single crash types (table below). So a reviewer can ask whether the table rewards finding the
gap or only sorting routes by how they crashed. The test permutes route identities only inside crash-type strata. A
row whose axes are unions of crash types keeps its score under this null. A row that finds structure inside a crash
type loses part of its score.

- Strata: pedestrian 29, vehicle 84, layout 49, other 12. These are priority strata: a pedestrian collision outranks a
  vehicle collision, which outranks a layout collision. The second strata type is the exact set of infraction keys:
  18 strata, 6 of them holding one route.
- `N_U` is the mean score over 1,000 permutations among all failing routes. This is the chance-floor report's null 1;
  it matches `chance.json` within 0.0004 for all 10 row-and-unit-set cells, and the check bar was 0.005.
- `N_S` is the mean over 1,000 permutations inside strata.
- `E_U = obs − N_U`, `E_S = obs − N_S`, and `R = E_S / E_U`.
- Intervals come from 2,000 pair-bootstrap draws (stripped pair key, prereg A1), with both nulls recomputed under
  each draw's weights.

## Units are nearly single crash types (failing slice routes, priority strata)

| Unit | pedestrian | vehicle | layout | other |
|---|---:|---:|---:|---:|
| Animals | 12 | 0 | 0 | 0 |
| BadParking | 0 | 8 | 0 | 4 |
| CustomObstacles | 0 | 3 | 25 | 0 |
| FullyBlocked | 0 | 8 | 3 | 0 |
| PedestriansOnRoad | 8 | 1 | 0 | 0 |
| RightConstruction | 0 | 5 | 0 | 3 |
| Wall (reports' units only) | 0 | 2 | 12 | 0 |

Two units, Animals and PedestriansOnRoad, share the pedestrian stratum. Four units fall mostly in the vehicle
stratum. So crash type alone can tell some units apart but not all of them.

## Primary cell (primary units, priority strata, rank-averaged)

| Row | obs | N_U | N_S | E_U [95%] | E_S [95%] | R [95%] | Reading |
|---|---:|---:|---:|---|---|---|---|
| m23 | 0.190 | 0.095 | 0.115 | +0.095 [+0.007, +0.172] | +0.075 | 0.79 [−0.79, 0.90] | mixed |
| m40 | 0.168 | 0.092 | 0.110 | +0.076 | +0.058 | 0.77 [−24.0, 0.97] | mixed |
| j09 | 0.133 | 0.097 | 0.112 | +0.036 | +0.021 | 0.57 [−0.01, 0.83] | mixed |
| B3-behaviour | 0.133 | 0.092 | 0.116 | +0.041 [−0.012, +0.078] | +0.017 | 0.41, undefined | no reading |
| B3-infraction | 0.214 | 0.096 | 0.205 | +0.118 | +0.009 | 0.07 [−0.18, 0.20] | type-explained |

How often `E_U` is at or below 0 across the bootstrap draws: m23 1.5%, m40 2.4%, j09 0.05%, B3-behaviour 9.2%,
B3-infraction 0%. m23's and m40's R intervals reach far below 0 because a few draws have `E_U` near 0. The ratio is
unstable there, so the upper end of R is the more informative bound. For m23 that upper end, 0.90, says that at
least about a tenth of its excess is crash type.

## Leads, raw and conditioned on crash type (primary cell)

| Lead | Raw [95%] | Conditioned `E_S,A − E_S,B` [95%] |
|---|---|---|
| m23 − B3-behaviour | +0.057 [−0.004, +0.135] | +0.058 [−0.010, +0.132] |
| m23 − B3-infraction | −0.024 [−0.093, +0.060] | +0.066 [−0.005, +0.139] |
| m40 − B3-behaviour | +0.035 [−0.002, +0.102] | +0.041 [+0.001, +0.105] |
| B3-infraction − B3-behaviour | **+0.081 [+0.036, +0.121]** | −0.008 [−0.033, +0.012] |

Descriptive reading:

- **The infraction log's lead over behaviour is crash type.** Its interval is above 0 raw, and conditioning puts it at
  −0.008 with an interval around 0. Under exact strata it is +0.0002 [−0.001, +0.001].
- **B3-behaviour's own excess over chance is also mostly crash type.** Its features include one count per infraction
  type (`docs/paper/methods.tex`, Rivals). `E_S` is +0.017 under priority strata and −0.0002 under exact strata.
- **Against B3-infraction, conditioning turns m23's deficit into a lead.** The lead goes from −0.024 to +0.066, but
  its interval still includes 0 in this cell.
- **m40's conditioned lead over behaviour sits just above 0** (+0.001 lower end). That does not hold under exact
  strata (+0.046 [−0.001, +0.105]), so it is not a reading.

## Other cells (descriptive)

| Cell | m23 R [95%] | m23 − B3-behaviour, conditioned | m23 − B3-infraction, conditioned | B3-infraction R |
|---|---|---|---|---|
| primary, exact, RA | 0.68 [−0.60, 0.91] | +0.065 [−0.006, +0.130] | +0.065 [−0.006, +0.131] | 0.00 |
| primary, priority, T10 | 0.80 [−0.16, 0.90] | +0.084 [−0.003, +0.190] | +0.090 [+0.001, +0.194] | 0.10 [−0.25, 0.25] |
| primary, exact, T10 | 0.70 [−0.20, 0.92] | +0.094 [−0.002, +0.186] | +0.092 [−0.002, +0.188] | 0.00 |
| reports' units, priority, RA | 0.93 [0.70, 0.98] | +0.165 [+0.022, +0.324] | +0.157 [+0.003, +0.319] | 0.05 [−0.22, 0.24] |
| reports' units, exact, RA | 0.91 [0.72, 1.00] | +0.161 [+0.016, +0.310] | +0.161 [+0.017, +0.312] | 0.00 |
| reports' units, priority, T10 | 0.94 [0.77, 0.99] | +0.248 [+0.038, +0.448] | +0.248 [+0.021, +0.450] | 0.05 [−0.24, 0.22] |

On the reports' three units (CustomObstacles, PedestriansOnRoad and Wall), m23 would read "beyond type". But that set
includes Wall, which the prereg primary set leaves out, and it rests on PedestriansOnRoad, where m23's best axis is 4
routes and one pair, `f2d-86`, carries about half of m23's primary-set lead over B3-behaviour
(`results/h21/pair-influence/report.md`). On the primary set, every cell reads "mixed". m23's retained share varies
with the strata type: 0.79 under priority strata and 0.68 under exact strata at the point estimate. On the exact
strata B3-infraction's R is exactly 0, because each of its axes is a union of exact strata.

Axis purity, measured as the share of an axis's failing routes in its largest priority stratum and weighted by axis
size: m23 0.54, m40 0.55, j09 0.54, B3-behaviour 0.51, B3-infraction 0.86. m23's two largest axes (167 and 116
routes) are mixed. Its small axes (4 to 38 routes) have a purity of 0.5 to 1.0.

## What this means

Crash type explains essentially all of both rivals' scores above chance, including the infraction log's clear lead
over behaviour. For m23, most of the point estimate is not crash type (R 0.79). But the interval is too wide for the
locked rule, and m23's lead over behaviour was not shown before conditioning. So this check finds no sign that m23's
H21b score is crash type in disguise, and it does not show that m23 is more than crash type either. This is dev data
that every earlier try has read, so it cannot select a method.

## Limits and corrections

- **Protocol misstatement.** The protocol's disclosure says that 8 of the 18 key sets hold one route. The run counts
  6, and a recount of the tally printed before the protocol also gives 6. No rule uses that number.
- Permutation is per route. Seed copies of one pair usually share a crash type, so the stratified null keeps some of
  that dependence and the plain null breaks it. A per-pair permutation would give a wider null. The pair bootstrap
  covers pair resampling of the pool, not this.
- `−inf` and very negative lower ends of R come from bootstrap draws in which `E_U` is near or below 0 (at most 2.5%
  of draws, or the interval would be "undefined"). numpy warns once, when a percentile is taken over a draw at `−inf`.
- Crash type comes from the simulator's infraction log, which a fleet also records. "Type-explained" means "adds
  little over the infraction log", not "trivial".
- Units and strata are both small, between 8 and 28 failing routes per unit.

## Commands

```bash
PYTHONPATH=src /opt/miniconda3/bin/python -m pytest -q results/h21/failure-type-null/test_run.py   # 4 passed
PYTHONPATH=src /opt/miniconda3/bin/python results/h21/failure-type-null/run.py > results/h21/failure-type-null/run.log 2>&1   # ~29 s
PYTHONPATH=src /opt/miniconda3/bin/python results/h21/failure-type-null/run.py   # rerun: results.json byte-identical
```
