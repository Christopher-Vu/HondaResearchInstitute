# Does m15-source's lead over m23 on H27 survive refitting the groupings on each resample? (result)

**Post hoc, descriptive.** Robustness analysis D25. Protocol: `protocol.md` (249a7cc), committed before `run.py`
existed or any number below was computed. Code and outputs: `run.py`, `test_run.py`, `results.json`, `run.log`, and
the independent recount `check.py` / `check.log` (53c8ded). Every number is **measured** by that run. The three
recipes were rerun with their stored settings; nothing was tuned and nothing was chosen. H27's locked reading stays
`no_conclusion`, and this selects no method.

## Answer

**By the protocol's fixed rule the answer is not clear, because one term's label changes between the two bootstrap
seeds. The lead and delay labels match D23's on both seeds.**

- **The lead is not shown, as in D23.** With m15-source, route-L8 and m23 refit on every resample, m15-source's lead
  over m23 is +0.027 [−0.103, +0.045]. The interval includes 0 and is 2.2 times as wide as D23's fixed-axes interval
  [−0.012, +0.056] on the same draws. The refit lead is above 0 in only 42% of draws (D23: 92%) and above the 0.02
  bar in 14% (D23: 68%) (descriptive).
- **The delay is shown, as in D23.** The delay term is +0.034 [+0.001, +0.078]. It lies wholly above 0 on both
  bootstrap seeds, but its lower bound is now close to 0 (D23: +0.014). Delay is the largest of the three terms in
  88% of draws (descriptive).
- **Route-L8 is the label that changes.** On bootstrap seed 0 route-L8 is −0.017 [−0.130, −0.0002], wholly below 0.
  On seed 1 the upper bound is exactly 0.000, which the rule labels "includes 0". Rule 3 therefore calls the answer
  not clear. Dropped axes give +0.010 [−0.039, +0.038], which includes 0 on both seeds.

In plain words: refitting the groupings does not rescue the lead, and it leaves the delay term just above 0. D23's
interval was too narrow, as D23 expected. Its labels for the lead and for delay still hold. The answer is formally
not clear only because route-L8's upper bound sits at 0, so `research/findings.md` is not changed.

## Row, rank-averaged best match: refit beside D23's fixed axes (bootstrap seed 0, the same 2,000 draws)

G is m15-source minus m23. The three terms sum to G in every draw. Draw 0 (the full pool) is the same in both.

| Quantity | Point | Refit 95% interval | Refit label | D23 fixed-axes interval | D23 label | Width ratio |
|---|---:|---|---|---|---|---:|
| m15-source | 0.2615 | [0.125, 0.331] | | [0.160, 0.341] | | |
| m23 | 0.2344 | [0.121, 0.377] | | [0.150, 0.309] | | |
| **G (lead)** | **+0.027** | **[−0.103, +0.045]** | **not shown** | [−0.012, +0.056] | not shown | 2.2 |
| Dropped | +0.010 | [−0.039, +0.038] | includes 0 | [−0.003, +0.036] | includes 0 | 2.0 |
| Delay | +0.034 | [+0.001, +0.078] | above 0 | [+0.014, +0.059] | above 0 | 1.7 |
| Route-L8 | −0.017 | [−0.130, −0.0002] | below 0 | [−0.056, −0.004] | below 0 | 2.5 |

Bootstrap seed 1 (refit): G [−0.102, +0.043] not shown; dropped [−0.038, +0.038]; delay [+0.002, +0.077] above 0;
route-L8 [−0.126, 0.000] includes 0. D23's fixed-axes labels on seed 1 are the same as on seed 0.

The refit interval is not centred on the point. On the same draw, the refit lead is below D23's fixed-axes lead by a
median of 0.035 (95% of draws between −0.106 and +0.016). So on most resamples, refitting gives m15-source a smaller
lead than holding the full-pool axes fixed. The point +0.027 lies near the top of the refit distribution. Why this
happens was not measured. One guess (unverified) is that the full-pool m15-source axis 2, which carries 55% of the
lead (D21), does not reform at the same rank on most resamples.

## Per unit, rank-averaged (descriptive, never read)

| Unit | G | Refit G interval | D23 G interval | Refit delay interval | Refit route-L8 interval |
|---|---:|---|---|---|---|
| BadParking | +0.035 | [−0.069, +0.100] | [−0.004, +0.117] | [0.000, +0.159] | [−0.213, 0.000] |
| CustomObstacles | +0.027 | [−0.018, +0.064] | [−0.008, +0.127] | [0.000, +0.104] | [−0.028, 0.000] |
| FullyBlocked | −0.054 | [−0.593, +0.007] | [−0.238, +0.006] | [0.000, +0.021] | [−0.602, 0.000] |
| PedestriansOnRoad | +0.075 | [−0.067, +0.191] | [+0.028, +0.098] | [0.000, +0.287] | [−0.008, 0.000] |
| RightConstruction | +0.053 | [−0.021, +0.102] | [−0.000, +0.127] | [0.000, +0.126] | [−0.014, 0.000] |

No unit's G interval lies wholly above 0 after refitting. PedestriansOnRoad, the only such unit in D23, now
includes 0. FullyBlocked has the longest lower tail: on some resamples the refit route-L8 finds an axis that
matches FullyBlocked much better than the full-pool one, and m23 takes it.

## Top-10 best match (descriptive, never read)

G +0.022 [−0.153, +0.092]; dropped +0.047 [0.000, +0.146]; delay 0 by construction; route-L8 −0.025 [−0.174, 0.000].
Under top-10 the lead is also not shown.

## Gates and checks (all passed)

- Draw 0 (all weights 1) refits m15-source, route-L8 and m23 to the stored `results/h27/axes3/` files exactly, on
  both bootstrap seeds.
- Draw 0 equals D21's `results.json` on every per-unit and row value, both metrics: largest difference 0.0.
- The caches' route ids and failing flags equal the pool's (589 routes, 100 pairs). The units equal D21's.
- The three terms sum to G in every draw and unit to 1e-12.
- Extra check (not in the protocol): the fixed-axes recount on the same draws equals D23's stored intervals and
  points, largest difference 0.0, so the two columns use the same resamples.
- `check.py` regenerates the pair weights, refits both recipes with sklearn PCA and scipy Ward called directly,
  replays the round robin and scores the point and the first 50 draws in plain Python loops. Its largest difference
  from `results.json` is 8.3e-17.
- `test_run.py` (3 passed): the refit with all weights 1 equals `cache_methods.py`'s own output; a route drawn twice
  is listed once, a dropped route is in no axis, and copies of a route never split at cuts 2 to 10; the terms sum to G.
- Run time: 77 s for 4,000 refit draws plus the fixed-axes recount on this laptop.

## Limits

- One model, one pool of 100 pairs. The units hold 6 to 27 failing routes, and one pair can move a unit.
- A pair drawn twice puts identical rows into the PCA and the Ward tree, and Ward merges the copies first. The
  refit never gave back the stored groupings restricted to the drawn routes (0% of draws for m15-source, route-L8
  and m23). Part of that change may come from the duplicate rows rather than from the pairs themselves (not
  measured). The interval is the interval of this procedure, not of fitting on fresh pairs.
- The not-clear answer turns on route-L8's upper bound at −0.0002 against 0.000. The label is at the boundary on
  both seeds.
- Nothing here makes either row the better method. m15-source was never selected on H27, and nothing here selects
  it.
