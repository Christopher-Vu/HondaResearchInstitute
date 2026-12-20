# D36: m23 against B3-behaviour and B3-infraction, split by unit and by axis size (report)

**Post hoc, descriptive.** Protocol: `protocol.md` (05ab021b), committed before `run.py` existed and before any
number below was computed. Code: `run.py`. Outputs: `results.json` (every number), `run.log`. Every number below is
**measured** by that run unless marked "recorded". It rescores stored axes only: nothing is refit, no method is
chosen, tuned or added, `VARIANTS.md` is unchanged, and H27's locked `no_conclusion` stays. Nothing read
`gaps/sealed/` or any UniAD file. Intervals are 95% pair-bootstrap percentile intervals over 2,000 draws (pairs keyed
with the `-sNN` suffix stripped); they are descriptive.

Terms. A row's **unit score** is its best-match Jaccard with one unit's failing routes, averaged over ranks 1 to 10
(rank-averaged, the decision metric) or taken at rank 10 (top-10, descriptive). An axis's **supply** to a unit is
the part of that score credited to it: each rank's running best goes to the earliest axis that reaches it. Supplies
add up exactly to the unit score. **Small** means an axis of at most 5 routes.

## Answer

| Question (rank-averaged) | Three-seed H27 | H21b | Comparison |
|---|---|---|---|
| U_score: PedestriansOnRoad's share of m23's score | majority (0.565) | largest (0.285) | **differs** |
| U_gap(B3-behaviour): its share of m23 − B3-behaviour | majority (1.063 of +0.085) | majority (0.758 of +0.057) | agrees |
| A: m15-source small axes' share of m23's PedestriansOnRoad | minor (0, no such axis) | minor (0.273) | agrees |
| S(B3-behaviour): small axes' share of m23 − B3-behaviour | does not carry (−0.165) | does not carry (0.237) | agrees |
| U_gap and S for B3-infraction | gap +0.057 | gap −0.024 | no reading (sign differs) |

- **Question 4, by the locked rule: "differs: U_score".** PedestriansOnRoad carries most of m23's lead over
  B3-behaviour on both pools. But on three seeds it is also the majority of m23's own score (unit score 0.663,
  against 0.090 to 0.165 for the other four units), while on H21b it is only the largest of six units (0.325, then RightConstruction 0.248).
- **Question 3: small axes do not carry the B3-behaviour gap on either pool** (agrees). On three seeds m23 has no
  axis of 5 routes or fewer at all (sizes 179, 155, 9, 33, 32, 10, 137, 15, 16, 11), so its small-axis supply is 0
  and the small-axis part of the gap is B3-behaviour's own (−0.014).
- **"A agrees" is a label match with different content.** On three seeds the m15-source small class is empty: the
  axis that carries PedestriansOnRoad is m15-source's rank-2 axis of 9 routes (Jaccard 0.818, supply 0.655 of 0.663).
  On H21b the 4-route m15-source axis exists and supplies 0.089 of the unit's 0.325; the 7-route m15-source axis
  supplies 0.233. So the m15-source small axis does not carry m23's three-seed score; m15-source's next-smallest
  PedestriansOnRoad axis does.
- **The size reading depends on the cut and the metric** (descriptive). At a 10-route cut, small axes carry the
  B3-behaviour gap on both pools (1.584 and 2.096 of it). Under top-10, H21b's small axes carry the gap (1.022) and
  supply all of m23's PedestriansOnRoad match (0.444), so A reads majority and S reads "small carries" on H21b under
  top-10, and both comparisons read "differs".

## Gate: passed (measured)

`run.py` writes nothing unless all of these hold; they did (`run.log`):

1. Three-seed H27 (589 routes, 188 failing, 100 pairs; units BadParking, CustomObstacles, FullyBlocked,
   PedestriansOnRoad, RightConstruction): the units, the three rows' scores and per-unit scores under both metrics,
   and the three contrasts (m23 − B3-behaviour, m23 − B3-infraction, B3-behaviour − B3-infraction, delta and
   interval, both metrics) equal D27's `results.json` to 1e-9 (44 checks).
2. H21b (593 routes, 174 failing, 100 pairs; the same units plus Animals): the same against
   `top10-secondary/top10.json` and D27's `C.pools.h21b` (50 checks).
3. On every draw, each unit's supplies sum to the scorer's unit score, the per-unit gaps sum to the scorer's row
   difference, and small plus large (computed separately) sum to it, to 1e-12.
4. Re-pooling m15-source and route-L8 (round robin, drop at Jaccard ≥ 0.8, cap 10) gives m23's stored axes on both
   pools, and every m23 axis has an origin (none is in both sources).
5. Both pools have the same 100 stripped pair keys.

## 1. Where m23's score comes from (point, rank-averaged)

| Pool | Unit | Score | Share | Main supplier: rank, size, origin, Jaccard, ranks held | Top-10 axis |
|---|---|---|---|---|---|
| H27 ×3 | BadParking | 0.090 | 0.077 | 5, 32, m15-source, 0.100, 5-10 | same |
| H27 ×3 | CustomObstacles | 0.165 | 0.141 | 2, 155, route-L8, 0.167, 2-10 | same |
| H27 ×3 | FullyBlocked | 0.120 | 0.102 | 6, 10, route-L8, 0.176, 6-10 | same |
| H27 ×3 | PedestriansOnRoad | 0.663 | 0.565 | 3, 9, m15-source, 0.818, 3-10 | same |
| H27 ×3 | RightConstruction | 0.134 | 0.115 | 5, 32, m15-source, 0.152, 5-8 | 9, 16, m15-source |
| H21b | Animals | 0.088 | 0.077 | 6, 116, route-L8, 0.103, 6-10 | same |
| H21b | BadParking | 0.174 | 0.153 | 2, 7, m15-source, 0.188, 2-10 | same |
| H21b | CustomObstacles | 0.189 | 0.166 | 6, 116, route-L8, 0.210, 6-10 | same |
| H21b | FullyBlocked | 0.116 | 0.102 | 5, 12, route-L8, 0.150, 5-10 | same |
| H21b | PedestriansOnRoad | 0.325 | 0.285 | 2, 7, m15-source, 0.333, 2-8 | 9, 4, m15-source |
| H21b | RightConstruction | 0.248 | 0.217 | 4, 8, m15-source, 0.333, 4-10 | same |

m23 scores 0.234 [0.150, 0.309] on three seeds and 0.190 [0.109, 0.285] on H21b. By origin and size, m15-source's
larger axes supply 76% of m23's three-seed score and 71% of its H21b score; m15-source's small axes supply 0% and 8%
(0.015 [0.000, 0.029]); route-L8 supplies the rest, all from axes above 5 routes. The rivals' per-unit tables are in
`results.json` (`pools.<pool>.rows`).

## 2. The gaps by unit (rank-averaged; share of the gap at the point)

| Unit | m23 − B3-behaviour, H27 ×3 | H21b | m23 − B3-infraction, H27 ×3 | H21b |
|---|---|---|---|---|
| Total | +0.085 [−0.041, +0.157] | +0.057 [−0.004, +0.135] | +0.057 [−0.030, +0.124] | −0.024 [−0.093, +0.060] |
| Animals | not a unit | +0.001 (0.01) | not a unit | −0.041 [−0.074, −0.014] (1.69) |
| BadParking | −0.012 [−0.038, +0.007] (−0.14) | −0.001 (−0.01) | −0.005 (−0.08) | +0.006 (−0.24) |
| CustomObstacles | −0.000 (−0.00) | +0.002 (0.03) | −0.037 [−0.068, −0.014] (−0.66) | −0.028 [−0.048, −0.011] (1.16) |
| FullyBlocked | +0.007 [−0.133, +0.043] (0.08) | +0.007 (0.12) | +0.008 (0.14) | +0.005 (−0.19) |
| PedestriansOnRoad | +0.090 [+0.022, +0.144] (1.06) | +0.043 [−0.000, +0.117] (0.76) | +0.082 [+0.011, +0.142] (1.45) | +0.018 [−0.028, +0.094] (−0.74) |
| RightConstruction | −0.000 (−0.00) | +0.005 (0.09) | +0.008 (0.14) | +0.017 (−0.68) |

Each unit term is the unit's score difference divided by the number of units, so the terms add up to the total.
Every interval is in `results.json`. On three seeds PedestriansOnRoad is the only unit whose term lies wholly above
0, against both rivals; CustomObstacles lies wholly below 0 against B3-infraction on both pools. Against
B3-infraction, the two pools' gaps have opposite signs (as recorded before the protocol), so
their shares do not compare: on H21b, B3-infraction's Animals and CustomObstacles lead outweighs m23's
PedestriansOnRoad lead; on three seeds Animals is not a unit.

## 3. The gaps by axis size (rank-averaged)

| Gap | Pool | Small (≤ 5 routes) | Large | Small share | ≤ 10-route share (descriptive) |
|---|---|---|---|---|---|
| m23 − B3-behaviour | H27 ×3 | −0.014 [−0.140, +0.000] | +0.099 [+0.018, +0.169] | −0.165 | 1.584 |
| m23 − B3-behaviour | H21b | +0.014 [−0.029, +0.029] | +0.043 [+0.003, +0.132] | 0.237 | 2.096 |
| m23 − B3-infraction | H27 ×3 | −0.006 [−0.060, +0.000] | +0.063 [−0.019, +0.130] | −0.106 | 2.519 |
| m23 − B3-infraction | H21b | +0.015 [+0.000, +0.029] | −0.039 [−0.095, +0.049] | −0.611 | −4.982 |

Each row's own small-axis share of its score: m23 0.000 (three seeds) and 0.078 (H21b); B3-behaviour 0.094 and
0.010; B3-infraction 0.034 and 0.000. On three seeds B3-behaviour holds two 1-route axes, and one of them is a
failing FullyBlocked route (Jaccard 0.100 with the unit's 10 failing routes at the point). In draws that keep that
pair and few other FullyBlocked pairs, it matches the unit closely: in the 50 draws with B3-behaviour's highest
FullyBlocked score (0.71 and above), 97% of that score comes from axes of 5 routes or fewer (a side check run by
hand, not stored in `results.json`). That is the wide FullyBlocked interval in section 2.

Under top-10 (descriptive), the small share of m23 − B3-behaviour is −0.184 on three seeds
(−0.020 [−0.200, +0.000]) and 1.022 on H21b (+0.074 [−0.042, +0.146]).

## 4. m23's own carriers

- **PedestriansOnRoad supply by class, rank-averaged.** Three seeds: m15-source larger 0.656 [0.269, 0.800],
  route-L8 larger 0.007 [0.002, 0.015], both small classes 0. H21b: m15-source larger 0.236 [0.003, 0.772],
  m15-source small 0.089 [0.000, 0.175] (share 0.273), route-L8 larger 0.000 [0.000, 0.062].
- **The same under top-10.** Three seeds: m15-source larger 0.818 [0.333, 1.000], all else 0. H21b: m15-source small
  0.444 [0.000, 0.875], share 1.0.
- **m15-source small axes' supply to m23's row score.** Three seeds: 0 (none exists). H21b: 0.015 [0.000, 0.029]
  rank-averaged (share 0.078), 0.074 [0.000, 0.146] top-10 (share 0.311).

## 5. Leave-out (descriptive)

On three seeds there is no m15-source small axis, so nothing is removed and every number is unchanged. On H21b,
removing the 4-route axis (rank 9) changes m23 by −0.004 [−0.015, +0.000] rank-averaged (to 0.186) and by
−0.019 [−0.073, +0.000] top-10 (to 0.220), because the 7-route axis then holds PedestriansOnRoad at 0.333. m23 −
B3-behaviour becomes +0.053 [−0.005, +0.133] and +0.054 [−0.009, +0.154]; m23 − B3-infraction becomes −0.028
[−0.093, +0.055] and −0.038 [−0.110, +0.067]. Here supply and leave-out agree: the 4-route axis is credited with
little under rank-averaged, and little is lost without it.

## What this means

PedestriansOnRoad is where m23 beats B3-behaviour on both pools, and on three seeds it carries more than the whole
lead while the other units net slightly negative. What carries the unit differs between the pools. On H21b, m23's
rank-averaged PedestriansOnRoad score rests mostly on a 7-route m15-source axis, and the 4-route axis that the
earlier reports named matters only under top-10. On three seeds the carrier is one 9-route m15-source axis that
matches 9 of the 11 failing PedestriansOnRoad routes. So the earlier H21b observation "m23's PedestriansOnRoad match
is a 4-route axis" is a top-10 statement. Under the decision metric neither pool's lead comes from axes of 5 routes
or fewer, though at a 10-route cut both do.

## Limits

- Post hoc. Every input number named in the protocol was read first, and H21b is in-sample for m23.
- Axes are fixed in every draw, so refit noise is left out.
- Supply is an accounting split (the earliest axis to reach a rank's best gets the credit). The leave-out shows the
  credit and the loss agree for the one H21b axis tested; it was not tested for any other axis.
- PedestriansOnRoad has 11 failing routes on three seeds and 9 on H21b, so one axis moves the unit by large steps.
  Its gap term clears 0 on three seeds, but the whole gap does not on either pool.
- The 5-route cut is given, not derived. The 10-route cut flips S, and the top-10 metric flips A and S on H21b.
- The A label cannot tell "absent" from "present but minor". On three seeds it is absent.
- SimLingo only, two pools. B3-infraction's comparison has no reading because its gap changes sign.

## Files and commands

`protocol.md` (05ab021b), `run.py`, `results.json`, `run.log`, this report; test in
`tests/test_h27_three_seed_unit_size.py`.

```bash
export PYTHONPATH=src
/opt/miniconda3/bin/python -m pytest -q tests/test_h27_three_seed_unit_size.py          # 5 passed
/opt/miniconda3/bin/python results/h21/h27-three-seed-unit-size/run.py > results/h21/h27-three-seed-unit-size/run.log   # about 2 s
```
