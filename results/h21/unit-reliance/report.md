# D45: how far does each SimLingo level rest on one unit? (report)

**Post hoc, descriptive.** Protocol `protocol.md` (2f6f0760), committed alone before `run.py` existed. Run 2026-12-24 PT: 78
seconds on the laptop; every number is in `results.json`. H27 stays `no_conclusion` and H27b stays `high`.

## Answer

**PedestriansOnRoad carries m23's level on every fresh pool that reads high, and most of its lead over chance on the test pool. It
matters much less on the dev pool.** So the caveat belongs to all of m23's SimLingo levels, not to H27b alone.

| Pool | Failing / scored | Units | Unit's failing routes (pairs) | m23 on the unit | m23 | m23 without it | B3-infraction | B3-behaviour | m40 |
|---|---|---|---|---|---|---|---|---|---|
| dev, 24 to 26 | 174 / 593 | 6 | 9 (4) | 0.33 | 2.11 | **1.78** | 2.38 → 2.33 | 1.48 → 1.60 | 1.86 → 1.90 |
| dev, 25 + 26 | 122 / 393 | 6 | 6 (4) | 0.30 | 2.00 | 1.76 | 2.18 → 2.20 | 1.44 → 1.57 | 1.95 → 1.93 |
| dev, 24 + 26 | 118 / 395 | 7 | 5 (3) | 0.29 | 1.64 | **1.39** | 2.00 → 1.99 | 1.17 → 1.26 | 1.65 → 1.40 |
| dev, 24 + 25 | 108 / 398 | 6 | 7 (4) | 0.24 | 1.86 | 1.78 | 2.08 → 1.97 | 1.51 → 1.60 | 1.90 → 2.01 |
| 27 + 28 (H27) | 126 / 393 | 7 | 6 (5) | 0.06 | 1.27 | 1.35 | 1.89 → 1.76 | 1.19 → 1.21 | 1.38 → 1.18 |
| 27 + 29 | 123 / 395 | 5 | 8 (5) | 0.64 | 2.79 | **1.89** | 2.08 → 1.81 | 1.19 → 1.20 | 1.59 → 1.63 |
| 28 + 29 | 127 / 390 | 4 | 8 (5) | 0.71 | 2.66 | **1.21** | 1.82 → 1.69 | 1.50 → 1.25 | 1.33 → 1.45 |
| 27 to 29 | 188 / 589 | 5 | 11 (5) | 0.66 | 2.78 | **1.50** | 2.11 → 1.88 | 1.77 → 1.58 | 2.00 → 1.87 |
| 30 + 31 (H27b) | 127 / 374 | 5 | 6 (5) | 0.60 | 2.18 | **1.20** | 2.05 → 1.96 | 1.71 → 1.61 | 2.17 → 1.19 |
| 27 + 31 | 125 / 381 | 6 | 6 (5) | 0.37 | 1.51 | **1.03** | 1.61 → 1.41 | 0.97 → 0.98 | 1.38 → 0.89 |
| 28 + 30 | 128 / 386 | 5 | 6 (4) | 0.81 | 2.51 | **1.08** | 1.91 → 1.85 | 1.77 → 1.59 | 1.63 → 1.34 |
| 27, 28, 30, 31 | 253 / 767 | 7 | 12 (5) | 0.75 | 2.84 | **1.58** | 2.37 → 2.23 | 2.11 → 2.06 | 1.75 → 1.67 |
| 27 to 31 | 315 / 963 | 7 | 17 (5) | 0.74 | 3.14 | **1.87** | 2.44 → 2.28 | 2.13 → 2.05 | 2.02 → 1.92 |
| 27 + 28, five-seed groups | 126 / 393 | 7 | 6 (5) | 0.75 | 2.11 | **1.16** | 1.88 → 1.75 | 1.37 → 1.23 | 0.98 → 0.92 |
| 30 + 31, five-seed groups | 127 / 374 | 5 | 6 (5) | 0.75 | 2.40 | **1.10** | 2.05 → 1.96 | 1.62 → 1.55 | 1.33 → 0.98 |

Bold: *carrier*, so leaving out no other unit lowers m23 more. Arrows: all units, then without PedestriansOnRoad.

## Readings

- **Carrier:** 12 of 15 readings. The exceptions are H27, and dev 25 + 26 and 24 + 25, where RightConstruction matters more (1.59, 1.55).
- **Even or not: not even.** Ten of the 13 refit pools read 1.7 or more. The unit is the carrier on eight of them, and on all
  seven fresh ones. The rule says that the paper must then state this for all pools at once.
- **Size.** Without the unit m23 falls by 0.09 to 0.33 on the dev pools and by 0.48 to 1.46 on the fresh pools, H27 excepted. The
  infraction log falls by at most about 0.27 (0.271 on 27 + 29; fact check F5).
- **Level without it.** Five of the ten stay at 1.7 or more: three dev pools (1.76 to 1.78), 27 + 29 (1.89) and all five seeds (1.87).
- **H27's no conclusion does not rest on this unit:** 1.27 with it, 1.35 without. m23 scores 0.06 there.
- **The gap between H27 and H27b does rest on it.** Without the unit the order turns around: 1.35 and 1.20.
- **"The low H27 reading goes with the refit groups" is the same fact.** The five-seed groups isolate the unit on 27 + 28 (0.75). Without
  the unit they give 1.16, below the refit groups' 1.35.
- **Not only m23.** m40 is carried by the unit on 30 + 31 (2.17 to 1.19), but not on most pools.

## The test pool: bounds only

m23's 2.40 would be between 1.26 and 1.58 without the unit, against a floor of 0.0610. m40's 2.47 would be between 1.33 and 1.65.
These come from recorded values (22 failing routes, checked here; best match 13/22, first reached at group 2 or 3), not from
the groups. Rounding of the scores (0.150, 0.154) can move each end by about 0.01.

## Deviations and slips

- The protocol says "the 13 pools above" and lists 15 readings: 13 refit pools and two with five-seed groups. All 15 ran.
- The gate stopped the first two runs on dev 25 + 26 (2.1848 against 2.1826 for the infraction log). My code cut dev seeds by route
  id, and seed 24's ids carry no seed. The cut now reads `base_id`. The gate was not changed.

## Limits

- Leaving a unit out is not a valid score, and no interval was computed. The pools overlap, so 12 of 15 is not 12 independent results.
- The unit has 5 to 17 failing routes all drawn from the same five pairs.
- Not covered: single seeds, `query-mean` and the other rows, TF++ and UniAD.
