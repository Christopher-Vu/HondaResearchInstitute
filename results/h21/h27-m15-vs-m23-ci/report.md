# Is m15-source's lead over m23 on the three-seed H27 pool more than resampling noise? (result)

**Post hoc, descriptive.** Robustness analysis D23. Protocol: `protocol.md` (aade95c), committed before `run.py`
existed or any number below was computed. Code and outputs: `run.py`, `test_run.py`, `results.json`, `run.log`, and
the independent recount `check.py` / `check.log` (7051ac0). Every number is **measured** by that run. Only stored
axes were rescored (`results/h27/axes3/`): nothing was refit, no new method was scored, and nothing was chosen.
H27's locked reading stays `no_conclusion`, and this selects no method.

## Answer

**By the protocol's fixed rule the answer is clear: the lead is not shown, but the delay is.**

- **The lead is not shown.** m15-source leads m23 by +0.027, with a 95% pair-bootstrap interval of
  [−0.012, +0.056]. The interval includes 0, so resampling the 100 Fail2Drive pairs does not rule out that m23
  scores as well as m15-source. The lead is above 0 in 92% of draws and above the 0.02 bar in 68% (descriptive).
- **The delay is shown.** The delay term is +0.034 [+0.014, +0.059]. It lies wholly above 0. Placing m15-source's
  own axes later in m23 costs m23 score in nearly every resample, and delay is the largest of the three terms in
  87% of draws (descriptive).
- **The other two terms.** Dropped axes give +0.010 [−0.003, +0.036], which includes 0. Route-L8 gives −0.017
  [−0.056, −0.004], wholly below 0: route-L8's axes win back some matches for m23 in nearly every resample.

The labels are the same with a second bootstrap seed (G [−0.018, +0.058], delay [+0.014, +0.061]), so the reading
is clear by rule 3.

In plain words: D21's mechanism holds up, but the lead itself does not. The delay reliably pulls m23 down, yet
route-L8's contribution and the noise in the other units are large enough that m23 may score as well as m15-source
on another draw of the same pairs. "m15-source scores above m23 on H27" should therefore be read as a point
estimate, not a shown difference.

## Row, rank-averaged best match (bootstrap seed 0)

G is m15-source minus m23. The three terms sum to G in every draw.

| Quantity | Point | 95% interval | Label |
|---|---:|---|---|
| m15-source | 0.2615 | [0.160, 0.341] | |
| m23 | 0.2344 | [0.150, 0.309] | |
| **G (lead)** | **+0.027** | **[−0.012, +0.056]** | **not shown** |
| Dropped | +0.010 | [−0.003, +0.036] | includes 0 |
| Delay | +0.034 | [+0.014, +0.059] | above 0 |
| Route-L8 | −0.017 | [−0.056, −0.004] | below 0 |

## Per unit, rank-averaged (descriptive, never read)

| Unit | G | G interval | Delay | Delay interval |
|---|---:|---|---:|---|
| BadParking | +0.035 | [−0.004, +0.117] | +0.007 | [0.000, +0.037] |
| CustomObstacles | +0.027 | [−0.008, +0.127] | 0.000 | [0.000, +0.010] |
| FullyBlocked | −0.054 | [−0.238, +0.006] | +0.003 | [0.000, +0.009] |
| PedestriansOnRoad | +0.075 | [+0.028, +0.098] | +0.081 | [+0.031, +0.100] |
| RightConstruction | +0.053 | [−0.000, +0.127] | +0.081 | [0.000, +0.188] |

Only PedestriansOnRoad has a G interval wholly above 0. That is the unit where both rows hold the same 9-route axis
and m23 puts it third instead of second (D21). FullyBlocked, which favours m23, has the widest interval and pulls
the row's lower bound below 0.

## Top-10 best match (descriptive, never read)

G +0.022 [−0.060, +0.126]; dropped +0.047 [+0.009, +0.154]; delay 0 by construction; route-L8 −0.025
[−0.104, −0.002]. Under top-10 the lead is also not shown, and dropped axes are above 0.

## Gates and checks (all passed)

- Draw 0 (all weights 1) equals D21's `results.json` on every per-unit and row value, both metrics: largest
  difference 0.0.
- Restricting to the full pool is a no-op for both rows' views. The units equal D21's.
- The three terms sum to G in every draw and unit to 1e-12.
- `check.py` regenerates the pair weights and recounts the point and the first 50 draws in plain Python loops.
  Its largest difference from `results.json` is 1.0e-16. 100 pairs, 589 routes.
- `test_run.py` (3 passed): weights of 1 equal the unweighted scorer, a weight of 2 equals duplicating the route,
  the terms sum to G on random weights, and the labelling rule.

## Limits

- Axes are fit on this full pool and held fixed, so the interval covers route resampling only, not refitting the
  groupings. A refit interval is expected to be wider (not measured), which would not change "not shown".
- One model, one pool of 100 pairs. The units hold 6 to 27 failing routes, and one pair can move a unit.
- "Not shown" is not "no difference". The point lead is still +0.027, and the interval is mostly above 0.
- Nothing here makes either row the better method. m15-source was never selected on H27, and nothing here selects
  it.
