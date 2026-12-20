# D30: pair influence on the three-seed H27 pool (report)

**Answer (locked rule): "spread", for both m23's lead over B3-behaviour and m23's floor ratio.** When the three most
influential pairs are removed together, m23's lead over B3-behaviour falls by 0.032 (rank-averaged) and 0.053 (top-10).
m23's floor ratio falls by 0.24. Each drop is well under the quantity's pair-bootstrap half-width (0.099, 0.144 and
0.81). No single removal reverses the lead. Re-evaluated unit admission gives the same three labels.

**The PedestriansOnRoad effect is spread over that unit's pairs, and the pairs pull in both directions.** The unit has
11 failing slice routes from five pairs (f2d-85 to f2d-89). Removing `f2d-86` lowers m23's ratio more than removing
any other pair does (by 0.098, which is 3.5% of the ratio). But it moves the lead by almost nothing (+0.0015
rank-averaged, −0.0024 top-10), because B3-behaviour loses about as much on the unit as m23 does. Removing `f2d-87`,
`f2d-88` or `f2d-89` lowers the ratio by about 0.04 each. `f2d-85` works the other way. Its 2 failing routes are not in
m23's 9-route PedestriansOnRoad axis. Without them that axis matches the unit exactly, so removing `f2d-85` raises the
lead more than removing any other pair does (+0.031 and +0.038) and raises the ratio by 0.34. Only when all five pairs
are removed together does the lead go to −0.004 (rank-averaged) and the ratio to 1.48. That is the unit as a whole,
which is what D27 found. No one or two pairs carry it.

**Compared with H21b: the three-seed lead is less concentrated.** The same half-width rule also reads "spread" on
H21b. This was known before the run (see the protocol's disclosure). Under the H21b study's share bands, H21b's lead was
"few-pair": `f2d-86` alone carried 45% and 47% of it. The three-seed lead is "distributed". Its top pair carries 17%
(`f2d-32`, FullyBlocked) and 21% (`f2d-90`, RightConstruction), and `f2d-86` ranks 18th and 90th of 100. `f2d-86` is the
top pair for m23's ratio on both pools. It carries 14% of the ratio on H21b and 3.5% on three seeds.

This analysis is post hoc and descriptive (standing backlog item 4). The protocol and its decision rule were committed
(039ea994) before `run.py` existed and before any number from a reduced pool was computed. Only stored axes were
rescored. Nothing was refit, chosen or added, and `VARIANTS.md` is unchanged. H27's locked reading stays
`no_conclusion`. Nothing read `gaps/sealed/` or any UniAD file. Every number below was **measured** by `run.py` and is
stored in `results.json` and `lopo.csv`, unless it is marked "recorded".

## How it was measured

A **pair** is a Fail2Drive scenario. Its key is the manifest `pair` with any `-sNN` seed suffix removed (prereg A1).
Each of the 100 pairs was removed in turn, taking all of its routes: the slice and twin routes for every seed. The
unchanged scorer of the H21b study (`results/h21/pair-influence/run.py`, imported) was then rerun on the smaller pool.
In that rerun, the stored axes are restricted to the remaining routes. The **floor** was recomputed on each smaller
pool with the call that produced read3.json's 0.0844: the best-size mean of random groups, over 2,000 draws with seed 0.
A pair's **influence** on a quantity is the full-pool value minus the value without the pair. A positive influence
means that the pair holds the quantity up. The **top-k** pairs are the k pairs with the largest influence, removed
together and scored once. Their joint **drop** is compared with the **half-width** h, which is half the width of the
quantity's recorded 95% pair-bootstrap interval. The labels are:

- "one pair" if the top pair alone drops the quantity by more than h;
- "two or three pairs" if the top 3 together do;
- "spread" otherwise.

Units were handled in two ways. **F** (the decision mode) keeps the full pool's five primary units. **R**
(descriptive) reruns the prereg admission rule on each smaller pool.

## Reproduction gate: passed (measured)

- **Three seeds (58 checks to 1e-9).** The full-pool path reproduced these from read3.json: the units, the floor
  (0.08438), the rank-averaged and top-10 scores and per-unit scores of m23, B3-behaviour and B3-infraction, their
  ratios, and m23's lead. It also reproduced the per-unit top-10 scores and the top-10 lead from D27's `results.json`.
- **H21b (6,009 checks).** The full-pool scores and leads match `top10-secondary/top10.json`, and m23's ratio matches
  `floor-ratio-ci/ratios.json`. All 6,000 leave-one-out values that the H21b study also computed (both modes) are
  reproduced from its `lopo.csv`.
- **Test.** `tests/test_h27_pair_influence.py` passed before the full run. At D27's printed precision it reproduces
  these numbers: m23 0.234, 0.311 and ratio 2.78; B3-behaviour 0.149, 0.202 and ratio 1.77; lead +0.085 and +0.109.
- Layout: each pool has 100 pairs. There are 589 scored and 188 failing routes on three seeds, and 593 and 174 on H21b.
  The stripped `pair` equals the stripped `base_id` on every entry.

## The verdict quantities (three seeds, mode F, measured)

| Quantity | Full | h | Top pair, influence | Joint drop, top 1 / 2 / 3 | Label | Share band (H21b rule) |
|---|---|---|---|---|---|---|
| V1, lead, rank-averaged | +0.085 | 0.099 | `f2d-32`, +0.015 | 0.015 / 0.026 / 0.032 | spread | distributed (0.17 / 0.30 / 0.37) |
| V2, lead, top-10 | +0.109 | 0.144 | `f2d-90`, +0.022 | 0.022 / 0.042 / 0.053 | spread | distributed (0.21 / 0.38 / 0.49) |
| V3, m23 ratio | 2.78 | 0.81 | `f2d-86`, +0.098 | 0.098 / 0.17 / 0.24 | spread | distributed (0.04 / 0.06 / 0.09) |

- **Locked verdicts.** Lead: "spread" (V1 and V2 agree). Ratio: "spread". Mode R gives "spread" for all three, so
  the result is not admission-sensitive.
- 60 of the 100 pairs have a failing route, and each of them moves each quantity. The other 40 move nothing in mode F.
- No single removal flips the lead's sign, and neither does the joint top-3 removal. The joint removal of the three
  pairs that most raise the lead (`f2d-85`, `f2d-9`, `f2d-94`) takes it to +0.138 rank-averaged. On top-10 the
  three are `f2d-85`, `f2d-11` and `f2d-20`, and they take it to +0.172.

**Top 5 pairs by influence, with the units of their failing slice routes** (failing = all failing routes of the pair
over three seeds; Animals and ConstructionPermutations are not primary units on three seeds):

| # | V1, lead rank-averaged | V2, lead top-10 | V3, m23 ratio |
|---|---|---|---|
| 1 | `f2d-32` +0.015, FullyBlocked (3 of 4 failing) | `f2d-90` +0.022, RightConstruction (2 of 2) | `f2d-86` +0.098, PedestriansOnRoad (3 of 3) |
| 2 | `f2d-90` +0.011, RightConstruction (2 of 2) | `f2d-32` +0.019, FullyBlocked (3 of 4) | `f2d-24` +0.071, CustomObstacles (3 of 5) |
| 3 | `f2d-3` +0.006, BadParking (2 of 4) | `f2d-83` +0.011, Animals (5 failing) | `f2d-32` +0.069, FullyBlocked (3 of 4) |
| 4 | `f2d-83` +0.006, Animals (5 failing) | `f2d-3` +0.009, BadParking (2 of 4) | `f2d-25` +0.061, CustomObstacles (3 of 5) |
| 5 | `f2d-30` +0.004, FullyBlocked (1 of 1) | `f2d-75` +0.008, Animals (3 failing) | `f2d-19` +0.059, ConstructionPermutations (6 failing) |

The top 10 per quantity are in `results.json` (`pools.h27x3.modes.F.verdict_quantities`). How `f2d-32` and `f2d-90`
move the lead: without either one, m23's score falls (by 0.008 rank-averaged each) and B3-behaviour's rises (by 0.006
and 0.003). Neither pair touches PedestriansOnRoad. A pair whose failing routes are outside the primary units (such as
`f2d-83`) still moves the scores, because the stored axes that held its routes become smaller.

## The PedestriansOnRoad pairs (three seeds, mode F, measured)

| Pair | Failing slice routes | V1, influence (rank) | V2 | V3 |
|---|---|---|---|---|
| `f2d-85` | 2 | −0.031 (100) | −0.038 (100) | −0.34 (100) |
| `f2d-86` | 3 | +0.0015 (18) | −0.0024 (90) | +0.098 (1) |
| `f2d-87` | 2 | +0.0004 (24) | −0.0022 (87) | +0.044 (13) |
| `f2d-88` | 2 | +0.0004 (25) | −0.0022 (88) | +0.044 (14) |
| `f2d-89` | 2 | +0.0004 (26) | −0.0022 (89) | +0.042 (15) |
| All five removed together | 11 | lead +0.085 → −0.004 | +0.109 → +0.018 | 2.78 → 1.48 |

- **`f2d-86` moves both rows.** Without it, m23's PedestriansOnRoad unit score falls from 0.663 to 0.606
  (rank-averaged) and from 0.818 to 0.750 (top-10). B3-behaviour's falls from 0.211 to 0.164 and from 0.357 to 0.280.
  So m23's overall score falls by 0.011, but the lead barely moves. The floor falls by only 0.001, so the ratio drops
  by 0.098. `f2d-87`, `f2d-88` and `f2d-89` each behave the same way, at about half the size.
- **`f2d-85` is the mirror case.** m23's best PedestriansOnRoad axis is the 9 failing routes of `f2d-86` to `f2d-89`
  (recorded, D27 Part C). `f2d-85`'s 2 failing routes are the 2 of the unit's 11 that this axis misses. Without them,
  m23's top-10 match on the unit goes from 0.818 to 1.000 and its rank-averaged match from 0.663 to 0.806, while
  B3-behaviour's falls slightly. This is the same pair that most raised the lead on H21b (recorded:
  `results/h21/pair-influence/report.md`).
- **Removing all five pairs together** leaves the unit with no failing route. In mode F every row then scores 0 on
  it, so this joint removal measures the unit's whole contribution rather than any one pair. It moves the ratio by
  1.30, which is more than h. It moves the lead by 0.089 (rank-averaged) and 0.090 (top-10), which is less than h on
  both metrics. This joint removal is descriptive and is not part of the locked rule.

## Other quantities (three seeds, mode F, measured, descriptive)

- **m23's own score is spread.** Its top pair is `f2d-94` (RightConstruction), with a share of 5% (rank-averaged) and
  9% (top-10). `f2d-86` is second and third.
- **B3-behaviour's ratio** (1.77) has `f2d-94` as its top pair (+0.17, share 0.10). The **floor's** top pair is also
  `f2d-94` (+0.003 of 0.084).
- **m23 minus B3-infraction** is +0.057 (rank-averaged) and +0.095 (top-10). On the rank-averaged metric it is
  "distributed" under the share bands. On top-10 it is "few-pair", because its top 3 pairs (`f2d-90` first) take 53%.
  `f2d-85` raises it most.
- **The unfitted reference lead** (B3-infraction minus B3-behaviour) is small: +0.028 (rank-averaged) and +0.014
  (top-10). It is "distributed" on rank-averaged. On top-10 it is "few-pair", and the joint removal of its top 3 pairs
  reverses it.
- **Re-evaluated admission (R).** Removing any one of `f2d-75`, `f2d-77` or `f2d-82` (all Animals) re-admits Animals,
  where m23 scores below its average. These are the top R pairs for V1 to V3: one of them alone takes 0.032 off the
  lead (rank-averaged), 0.053 (top-10) and 0.35 off the ratio. All three labels stay "spread". Removing `f2d-90` or
  `f2d-94` drops RightConstruction. No removal drops PedestriansOnRoad.

## Three seeds against H21b (measured; H21b in-sample)

| | Three seeds | H21b |
|---|---|---|
| Lead, rank-averaged: full, h | +0.085, 0.099 | +0.057, 0.070 |
| Top pair, its share of the lead | `f2d-32`, 0.17 | `f2d-86`, 0.45 (recorded, reproduced) |
| Top 3 joint drop, label | 0.032, spread | 0.038, spread |
| Share band | distributed | few-pair (recorded) |
| Lead, top-10: top pair, share; top 3 drop; band | `f2d-90`, 0.21; 0.053 (h 0.144); distributed | `f2d-86`, 0.47; 0.057 (h 0.094); few-pair |
| m23 ratio: full, h | 2.78, 0.81 | 2.11, 0.78 |
| Ratio: top pair, influence, share; top 3 drop | `f2d-86`, +0.098, 0.035; 0.24 | `f2d-86`, +0.29, 0.14; 0.63 |
| `f2d-86` rank on lead (rank-averaged / top-10) | 18 / 90 | 1 / 1 |
| Pair that most raises the lead | `f2d-85` (−0.031) | `f2d-85` (−0.022, recorded) |

- **Both pools read "spread" under the half-width rule.** On H21b the lead itself is barely above its own noise. Its
  top 3 pairs take 67% and 79% of it (recorded), but that is still less than one half-width.
- **What changed is where the lead sits.** On H21b one PedestriansOnRoad pair (`f2d-86`, three seed copies in a
  4-route axis) carried about half the lead. On three seeds the PedestriansOnRoad match is spread over four pairs, so
  removing any one of them costs m23 and B3-behaviour about the same. The lead's top pairs are then in FullyBlocked
  and RightConstruction, each with less than a quarter of it.
- The H21b ratio numbers are new. The H21b study did not compute floor ratios. The ratio there is also "spread". Its
  top two pairs, `f2d-86` and `f2d-94`, together take 0.54 of the 2.11.

## Deviations from the protocol

- **Two additions to the gate.** The protocol listed per-unit rank-averaged scores for the three-seed gate. The run
  also checks the per-unit top-10 scores against D27's `results.json`. The run also prints the PedestriansOnRoad pairs
  of H21b beside those of three seeds. Both additions are descriptive.
- **The gates run after the influence loop, not before it.** Nothing is written until every gate passes, so the
  protocol's "writes nothing if one fails" holds. A failure would only have cost run time.
- **Run time.** 17 minutes of wall time for 120 s of CPU time, because other workers kept the laptop's load near 20.
  246 distinct floors were computed.

## Limits

- **Post hoc.** D27, every H27 read and the H21b studies were known first. H21b's "spread" label was known before
  the run, from recorded numbers.
- **Axes held fixed.** The H21b refit study found that refitting moves the lead by more than any single pair does.
  Refitting was not run here.
- **Top-k is ranked, not searched.** Drops for 2 and 3 pairs are lower bounds on what the worst 2 or 3 pairs could do.
  The joint removal of all five PedestriansOnRoad pairs shows that a unit-sized set of pairs can move the ratio by
  more than h.
- **h is a sampling scale, not a test.** It comes from fixed-axes bootstraps whose medians sit below their points
  (D27). No interval was computed under removal, and nothing is corrected for multiplicity.
- **The floor is a Monte Carlo mean** (2,000 draws, seed 0). A removal changes the floor through both the failing
  pool and the random draw, and these two effects are not separated. The floor moved by at most 0.003 for any single
  pair.
- **A pair's seed copies are removed together.** So this cannot separate "one scenario" from "three correlated
  drives".
- **Rounding note (not a deviation).** `results/h27/report.md` prints B3-behaviour's three-seed score as 0.150. The
  measured value is 0.14945, which rounds to 0.149, as D27 prints it. The ratio 1.77 is unaffected.

## Files and commands

`protocol.md` (039ea994, unchanged), `run.py`, `results.json` (gate, half-widths, labels, top-10 lists,
PedestriansOnRoad pairs, every quantity's summary, the comparison), `lopo.csv` (pool, mode, quantity, pair, full,
without, delta: every leave-one-out value), `run.log`; test in `tests/test_h27_pair_influence.py`.

```bash
export OMP_NUM_THREADS=3 MKL_NUM_THREADS=3 OPENBLAS_NUM_THREADS=3 VECLIB_MAXIMUM_THREADS=3 PYTHONPATH=src
/opt/miniconda3/bin/python -m pytest -q tests/test_h27_pair_influence.py                     # 8 passed, before the run
/opt/miniconda3/bin/python results/h21/h27-pair-influence/run.py > results/h21/h27-pair-influence/run.log 2>&1   # 17 min wall
/opt/miniconda3/bin/python scripts/check_sealed_imports.py
```
