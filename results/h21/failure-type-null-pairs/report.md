# Failure-type null by pair: does D20's reading hold when seed copies move together? (report)

**Post hoc, exploratory, descriptive.** Protocol `protocol.md` (16602de), committed before any number here existed.
Code `run.py` and `test_run.py` (b301bf9; 7 tests pass). Outputs `results.json`, `run.log` (17a2f52). A second run
gave a byte-identical `results.json` (sha256 `b682c798…`). Every number below is **measured** on the H21b pool
(SimLingo seeds 24-26, 593 scored routes, 174 failing, 100 pairs, 59 of them with a failing route) unless it is
marked otherwise. Stored axes only: no refit, no H27 file, no UniAD file, nothing under `gaps/sealed/`.

## Answer under the locked rule

Locked cell: prereg primary units (6, no Wall), priority crash-type pair strata, rank-averaged best match.

- **m23 reads "no reading".** When the three seed copies of a pair move together, chance alone scores higher: the
  plain null's mean rises from 0.095 (D20, per route) to 0.126, so m23's excess over chance falls from +0.095
  [+0.007, +0.172] to +0.064 [−0.022, +0.128]. It is at or below 0 in 8.3% of bootstrap draws, above the 2.5% bar,
  so the share of the excess that is crash type cannot be read at all. The point share kept is unchanged (R 0.79).
- **m23's lead over B3-behaviour: "lead not shown".** The raw lead's interval already includes 0 (+0.057
  [−0.004, +0.135]), as in D20. Conditioned on crash type with the pair null it is +0.027 [−0.034, +0.084].
- **Every row but B3-infraction reads "no reading"**, and B3-infraction reads "mixed" instead of D20's
  "type-explained". That second change is mostly the pair strata, not the pair move: see "B3-infraction" below.
- **Limit (a) is confirmed.** At unit weight the per-pair chance range for m23 is about twice as wide as the
  per-route one (standard deviation 0.019 against 0.008) and sits higher (table below).
- **Limit (b) changes no reading.** The new rule reads the 0.5 bar through `D = E_S − 0.5·E_U`, with no division.
  Applied to D20's per-route numbers it gives D20's five readings exactly, so every change above comes from the pair
  null.

No sentence goes to `research/findings.md`: the protocol allows one only if m23 reads "type-explained" or "beyond
type".

## D20 and D22 side by side (primary units, priority strata, rank-averaged)

`obs` is the same in both (checked against D20's `results.json`: gap 0). D20's per-route nulls were recomputed in this
run with D20's code and seed and match its `results.json` exactly (gap 0 for N_U and N_S in every cell).

| Row | obs | N_U route → pair | E_U route [95%] | E_U pair [95%] | E_U ≤ 0 (route / pair) | R route / pair | D20 reading | D22 reading |
|---|---:|---|---|---|---|---|---|---|
| m23 | 0.190 | 0.095 → 0.126 | +0.095 [+0.007, +0.172] | +0.064 [−0.022, +0.128] | 1.5% / 8.3% | 0.79 / 0.79 | mixed | no reading |
| m40 | 0.168 | 0.092 → 0.127 | +0.076 [+0.000, +0.159] | +0.041 [−0.026, +0.121] | 2.4% / 16.1% | 0.77 / 0.77 | mixed | no reading |
| j09 | 0.133 | 0.097 → 0.116 | +0.036 [+0.013, +0.068] | +0.017 [−0.016, +0.037] | 0.05% / 24.0% | 0.57 / 0.52 | mixed | no reading |
| B3-behaviour | 0.133 | 0.092 → 0.099 | +0.041 [−0.012, +0.078] | +0.034 [−0.017, +0.072] | 9.2% / 13.0% | 0.41 / 0.67 | no reading | no reading |
| B3-infraction | 0.214 | 0.096 → 0.110 | +0.118 [+0.063, +0.149] | +0.104 [+0.047, +0.127] | 0% / 0% | 0.07 / 0.35 | type-explained | mixed |

The crash-type-kept null and the D-rule, same cell:

| Row | N_S route → pair | E_S route [95%] | E_S pair [95%] | D route [95%] | D pair [95%] | R pair, test-inversion interval |
|---|---|---|---|---|---|---|
| m23 | 0.115 → 0.140 | +0.075 [−0.005, +0.147] | +0.050 [−0.022, +0.109] | +0.027 [−0.009, +0.062] | +0.018 [−0.024, +0.050] | ≤ −1 to ≥ 2 |
| m40 | 0.110 → 0.136 | +0.058 [−0.003, +0.133] | +0.032 [−0.025, +0.097] | +0.021 [−0.004, +0.055] | +0.011 [−0.025, +0.049] | ≤ −1 to ≥ 2 |
| j09 | 0.112 → 0.124 | +0.021 [−0.000, +0.054] | +0.009 [−0.020, +0.030] | +0.003 [−0.008, +0.020] | +0.000 [−0.014, +0.013] | ≤ −1 to ≥ 2 |
| B3-behaviour | 0.116 → 0.110 | +0.017 [−0.017, +0.047] | +0.023 [−0.016, +0.059] | −0.004 [−0.017, +0.012] | +0.006 [−0.018, +0.028] | ≤ −1 to ≥ 2 |
| B3-infraction | 0.205 → 0.178 | +0.009 [−0.014, +0.025] | +0.036 [+0.007, +0.057] | −0.050 [−0.067, −0.029] | −0.016 [−0.032, +0.007] | 0.115 to 0.59 |

The test-inversion interval for R is the set of r for which the interval of `E_S − r·E_U` contains 0 (grid −1 to 2,
step 0.005). It replaces D20's ratio percentiles, which ran to −24.0 for m40. For D20's per-route m23 it gives
[−0.785, 0.895], close to D20's [−0.79, 0.90]: the lower end was wide because the data allow it, not only because of
the ratio. Under the pair null every row except B3-infraction has an R interval that covers the whole grid, which is
what "no reading" means here: the excess over chance is too uncertain to split.

## The chance range at unit weight (limit a)

Mean, standard deviation and 2.5th-97.5th percentiles of the 1,000 permuted scores, primary units, rank-averaged:

| Row | obs | route, plain | pair, plain | route, crash type kept | pair, crash type kept |
|---|---:|---|---|---|---|
| m23 | 0.190 | 0.095, sd 0.008 [0.082, 0.114] | 0.126, sd 0.019 [0.095, 0.164] | 0.115, sd 0.013 [0.094, 0.141] | 0.140, sd 0.017 [0.106, 0.175] |
| m40 | 0.168 | 0.092, sd 0.008 [0.080, 0.112] | 0.127, sd 0.020 [0.091, 0.168] | 0.110, sd 0.011 [0.093, 0.133] | 0.136, sd 0.016 [0.107, 0.169] |
| j09 | 0.133 | 0.097, sd 0.006 [0.087, 0.110] | 0.116, sd 0.010 [0.099, 0.138] | 0.112, sd 0.007 [0.100, 0.128] | 0.124, sd 0.010 [0.108, 0.144] |
| B3-behaviour | 0.133 | 0.092, sd 0.007 [0.081, 0.109] | 0.099, sd 0.011 [0.083, 0.126] | 0.116, sd 0.009 [0.101, 0.134] | 0.110, sd 0.011 [0.095, 0.132] |
| B3-infraction | 0.214 | 0.096, sd 0.008 [0.084, 0.112] | 0.110, sd 0.012 [0.090, 0.137] | 0.205, sd 0.006 [0.195, 0.219] | 0.178, sd 0.009 [0.162, 0.196] |

Moving whole pairs raises the chance mean and widens the range for the rows with many small, pair-shaped axes (m23,
m40), and much less for B3-behaviour. That fits the reason given in D20: the real axes hold seed copies together, and
a per-route shuffle breaks them apart, which a per-pair shuffle does not. At unit weight m23's observed 0.190 still
lies above the top of every one of these ranges, so on the fixed pool its score is not chance. What fails is the
pair bootstrap: over resampled pools the excess crosses 0 too often.

## Leads (primary units, priority strata, rank-averaged)

| Lead | Raw [95%] | Conditioned, route null (D20) | Conditioned, pair null |
|---|---|---|---|
| m23 − B3-behaviour | +0.057 [−0.004, +0.135] | +0.058 [−0.010, +0.132] | +0.027 [−0.034, +0.084] |
| m23 − B3-infraction | −0.024 [−0.093, +0.060] | +0.066 [−0.005, +0.139] | +0.014 [−0.050, +0.074] |
| m40 − B3-behaviour | +0.035 [−0.002, +0.102] | +0.041 [+0.001, +0.105] | +0.009 [−0.025, +0.061] |
| B3-infraction − B3-behaviour | **+0.081 [+0.036, +0.121]** | −0.008 [−0.033, +0.012] | +0.013 [−0.015, +0.042] |

Descriptive reading: under the pair null no lead's interval clears 0 after conditioning. The m40 lead that sat just
above 0 in D20 (+0.001 lower end) does not survive. The infraction log's raw lead over behaviour still disappears
when crash type is kept.

## B3-infraction under pair strata

B3-infraction groups routes by their own infraction counts, so a null that keeps each route's crash type keeps almost
all of its score (D20: R 0.07). The pair strata keep a pair's type, not each route's. In 17 of the 59 failing pairs
(65 of 174 failing routes) the copies crashed differently, and the union rule files the whole pair under its
highest-priority crash. Inside those pairs B3-infraction still separates the copies, and the pair null scores that as
excess beyond type: `N_S` falls from 0.205 to 0.178, and R rises to 0.35 [0.115, 0.59]. Under exact pair strata
(the union key set) B3-infraction reads "type-explained" again (D −0.037 [−0.051, −0.008]), but there 68 failing
routes never move. So the pair strata are a weaker crash-type control than D20's, and this was stated as a limit in
advance. It does not affect the locked reading, which fails earlier, at `E_U`.

## Other cells (descriptive)

| Cell | m23 reading, route → pair | m23 D pair [95%] | m23 − B3-behaviour, pair-conditioned | B3-infraction, pair |
|---|---|---|---|---|
| primary, exact, RA | mixed → no reading | +0.014 [−0.023, +0.042] | +0.043 [−0.020, +0.088] | type-explained |
| primary, priority, T10 | mixed → no reading | +0.029 [−0.032, +0.069] | +0.039 [−0.054, +0.117] | mixed |
| reports' units, priority, RA | beyond type → beyond type | +0.069 [+0.004, +0.129] | +0.142 [+0.015, +0.270] | mixed |
| reports' units, exact, RA | beyond type → beyond type | +0.073 [+0.016, +0.130] | +0.144 [+0.014, +0.267] | type-explained |
| reports' units, priority, T10 | beyond type → mixed | +0.106 [−0.001, +0.190] | +0.203 [+0.002, +0.370] | mixed |

On the reports' three units m23 still reads "beyond type" with RA under both pair strata. D20's caveats for that set
stand: it includes Wall, which the prereg primary set leaves out, and its lead leans on PedestriansOnRoad and the pair
`f2d-86` (`results/h21/pair-influence/report.md`).

## What this means

D20 found no sign that m23's H21b score is crash type in disguise, but could not show that it is more. With seed
copies kept together, the question cannot even be asked on the primary units: the chance level rises by about a
third of m23's excess, and the remaining excess is no longer clearly above 0 across resampled pairs. This is a
statement about how much the H21b pool can tell, not a new fact about m23: the pair bootstrap already treated pairs
as the unit, and the null now does the same. This is dev data that every earlier try has read, so it cannot select
a method.

## Limits

- Size matching: a pair only swaps with pairs whose failing block has the same size. Under priority strata 8 failing
  routes never move; under exact strata 68 do not.
- Union typing makes the pair crash-type null coarser than D20's per-route one (section above).
- The within-pair map is random, so a slice copy can land on a neighbourhood copy of the target pair, as copies were
  exchangeable in D20.
- numpy prints a RuntimeWarning (`invalid value encountered`) from D20's ratio code when a percentile is taken over
  draws set to `−inf`; it does not touch the D-rule.

## Commands

```bash
PYTHONPATH=src /opt/miniconda3/bin/python -m pytest -q results/h21/failure-type-null-pairs/test_run.py   # 7 passed
PYTHONPATH=src /opt/miniconda3/bin/python results/h21/failure-type-null-pairs/run.py > results/h21/failure-type-null-pairs/run.log 2>&1   # ~59 s
PYTHONPATH=src /opt/miniconda3/bin/python results/h21/failure-type-null-pairs/run.py   # rerun: results.json byte-identical
```
