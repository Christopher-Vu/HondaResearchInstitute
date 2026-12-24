# D46: does H28's caption lead rest on some seeds or on one unit? (report)

**Post hoc, descriptive.** Protocol `docs/research/experiments/d46-h28-seeds-units/protocol.md` (5d733478), committed alone before
`run.py` existed. Run 2026-12-24 PT: 14 seconds on the laptop; every number is in `results.json` and is measured. **H28 stays
`not_shown`** (+0.021 [-0.027, 0.062]); nothing here chooses, tunes or refits anything.

**Gate passed.** The lead, its interval, every leave-one-unit-out lead, both ratios and the floor equal `results/h28/read-*.json` on
all three pools (69 values, largest difference 0.0), and round 2 equals `round2/read-*.json` (0.0). The unit shares add up to the
scorer's lead in every draw (largest error 1e-16).

Lead = caption row minus B3-behaviour, with its 95% pair-bootstrap interval (2,000 draws, seed 0, pairs with `-sNN` stripped).
P5 = seeds 27 to 31, P3 = 27 to 29, P2 = 30 + 31, each with its own groups and units unless a row says otherwise.

## Answers

1. **No one seed carries the five-seed lead.** Leaving out one seed moves it by -0.016 (seed 28) to +0.006 (seed 27), and every
   interval still includes 0. Round 2 gives the same largest lift and drop.
2. **With the five-seed groups, seeds 28 and 29 lead most** (+0.041, +0.038), seeds 30 and 31 hardly at all (+0.004, +0.007),
   and seed 27 is below 0 at the point (-0.009). Every single-seed interval includes 0 in round 1.
3. **One unit, CustomObstacles, carries the lead on all three pools; PedestriansOnRoad does not.** Its share is +0.027 of P5's
   +0.021, and the lead is -0.010 without it. Its share's interval is above 0 on every pool, but on P5 and P3 the lower end
   (0.008, 0.006) is within the Monte Carlo band. The caption level does not rest on one unit as m23's does: the caption ratio
   to the random floor stays at 1.93 or more with any one unit left out, on every pool.
4. **Neither seed 29 nor seeds 30 + 31 does the work** (S1, S2 and S3 all do not hold). P2's `replicates` goes with P2's own
   groups and units: with the five-seed groups and units the same routes give +0.003 [-0.033, 0.047]. Inside P2, seed 31
   alone keeps an interval above 0 and seed 30 alone does not. This describes arithmetic on fixed groups, not a cause.

## 1. Leave one seed out

| Pool, lead | Without | Routes / failing | Lead | Change | Round 2 | Change |
|---|---|---|---|---:|---|---:|
| P5, +0.021 [-0.027, 0.062] | 27 | 764 / 254 | +0.026 [-0.020, 0.064] | +0.006 | +0.030 [-0.008, 0.072] | +0.007 |
| | 28 | 769 / 250 | +0.004 [-0.030, 0.049] | **-0.016** | +0.006 [-0.020, 0.050] | -0.016 |
| | 29 | 767 / 253 | +0.019 [-0.030, 0.063] | -0.002 | +0.018 [-0.022, 0.068] | -0.005 |
| | 30 | 771 / 252 | +0.020 [-0.067, 0.066] | -0.001 | +0.024 [-0.049, 0.071] | +0.002 |
| | 31 | 781 / 251 | +0.023 [-0.025, 0.072] | +0.003 | +0.028 [-0.011, 0.081] | +0.005 |
| P3, +0.051 [-0.061, 0.121] | 27 | 390 / 127 | +0.058 [-0.035, 0.129] | +0.007 | +0.052 [-0.040, 0.124] | +0.008 |
| | 28 | 395 / 123 | +0.036 [-0.028, 0.114] | **-0.015** | +0.027 [-0.017, 0.106] | -0.018 |
| | 29 | 393 / 126 | +0.047 [-0.066, 0.128] | -0.004 | +0.033 [-0.068, 0.114] | -0.012 |
| P2, +0.056 [0.013, 0.111] | 30 (seed 31 alone) | 182 / 64 | +0.070 [0.030, 0.138] | +0.013 | +0.062 [0.021, 0.139] | +0.016 |
| | 31 (seed 30 alone) | 192 / 63 | +0.036 [-0.037, 0.113] | **-0.020** | +0.018 [-0.057, 0.103] | -0.028 |

Largest lift and largest drop: P5 seeds 27 and 28; P3 seeds 27 and 28; P2 seeds 30 and 31; the same in round 2. Only on P2 does a
removal change the interval word (dropping 31 takes it to *includes 0*).

## 2. Single seeds

| Seed | Routes / failing | Groups | Caption | B3-behaviour | Lead | Round 2 |
|---|---|---|---:|---:|---|---|
| 27 | 199 / 61 | P5 | 0.175 | 0.183 | -0.009 [-0.069, 0.076] | -0.015 [-0.061, 0.072] |
| 28 | 194 / 65 | P5 | 0.197 | 0.157 | +0.041 [-0.023, 0.109] | +0.047 [-0.014, 0.129] |
| 29 | 196 / 62 | P5 | 0.180 | 0.141 | +0.038 [-0.015, 0.103] | +0.046 [0.009, 0.113] |
| 30 | 192 / 63 | P5 | 0.168 | 0.164 | +0.004 [-0.044, 0.063] | +0.003 [-0.046, 0.071] |
| 31 | 182 / 64 | P5 | 0.184 | 0.177 | +0.007 [-0.048, 0.074] | +0.015 [-0.042, 0.088] |
| 27 | 199 / 61 | P3 | 0.217 | 0.207 | +0.010 [-0.076, 0.123] | -0.005 [-0.078, 0.101] |
| 28 | 194 / 65 | P3 | 0.212 | 0.149 | +0.062 [-0.029, 0.157] | +0.045 [-0.035, 0.137] |
| 29 | 196 / 62 | P3 | 0.218 | 0.152 | +0.066 [-0.000, 0.157] | +0.067 [0.023, 0.151] |

Ranked by the point, P5's groups: 28, 29, 31, 30, 27; P3's: 29, 28, 27; round 2 ranks them the same. Seed 29 under P3's groups has
a lower end of -0.0001. Seeds 30 and 31 under P2's groups are the last two rows of the table above.

Failing slice routes of each P5 unit, by seed, and the distinct pairs they come from over all five seeds:

| Unit | 27 | 28 | 29 | 30 | 31 | Pairs |
|---|---:|---:|---:|---:|---:|---:|
| Animals | 3 | 5 | 3 | 4 | 7 | 8 |
| BadParking | 4 | 5 | 3 | 3 | 6 | 8 |
| CustomObstacles | 9 | 9 | 9 | 10 | 7 | 10 |
| FullyBlocked | 3 | 4 | 3 | 4 | 3 | 4 |
| PedestrianCrowd | 2 | 1 | 1 | 1 | 1 | 2 |
| PedestriansOnRoad | 3 | 3 | 5 | 3 | 3 | 5 |
| RightConstruction | 2 | 2 | 2 | 1 | 1 | 3 |

## 3. Units

A unit's *share* is (caption's score on the unit in the median run, which for 6 runs is the mean of the two middle runs by their
mean over units, minus B3-behaviour's score on the unit) divided by the number of units, per draw. The shares add up to the lead
in every draw. "Caption on unit" below is that median-run score; `read.py`'s per-unit medians are taken unit by unit and do not
add up to the lead, so they differ (for example Animals on P5: 0.175 there, 0.196 here). "Without" is `read.py`'s own lead with
the unit left out (Question 3b; the same numbers as `read-*.json`). The ratio columns divide by a floor recomputed on the units
that remain.

**P5** (lead +0.021; caption ratio 2.44, B3-behaviour 2.13, floor 0.0687)

| Unit | Caption on unit | B3 on unit | Share | Word | Lead without | Caption ratio without | B3 ratio without |
|---|---:|---:|---|---|---|---:|---:|
| Animals | 0.196 | 0.192 | +0.001 [-0.016, 0.010] | neither | +0.027 [-0.029, 0.076] | 2.47 | 2.07 |
| BadParking | 0.124 | 0.136 | -0.002 [-0.021, 0.013] | neither | +0.026 [-0.032, 0.075] | 2.59 | 2.20 |
| CustomObstacles | 0.352 | 0.163 | +0.027 [0.008, 0.053] | for | **-0.010 [-0.068, 0.043]** | **2.09** | 2.24 |
| FullyBlocked | 0.159 | 0.062 | +0.014 [-0.044, 0.042] | neither | +0.002 [-0.034, 0.053] | 2.38 | 2.35 |
| PedestrianCrowd | 0.084 | 0.166 | -0.012 [-0.037, 0.000] | neither | +0.038 [-0.019, 0.085] | 2.48 | 1.96 |
| PedestriansOnRoad | 0.202 | 0.186 | +0.002 [-0.012, 0.014] | neither | +0.022 [-0.033, 0.070] | 2.36 | 2.05 |
| RightConstruction | 0.056 | 0.121 | -0.009 [-0.037, 0.017] | neither | +0.035 [-0.023, 0.073] | 2.59 | 2.10 |

**P3** (lead +0.051; caption ratio 2.38, B3-behaviour 1.77, floor 0.0844)

| Unit | Caption on unit | B3 on unit | Share | Word | Lead without | Caption ratio without | B3 ratio without |
|---|---:|---:|---|---|---|---:|---:|
| BadParking | 0.116 | 0.148 | -0.006 [-0.038, 0.022] | neither | +0.072 [-0.079, 0.150] | 2.65 | 1.79 |
| CustomObstacles | 0.333 | 0.167 | +0.033 [0.006, 0.071] | for | **+0.021 [-0.127, 0.113]** | **2.10** | 1.84 |
| FullyBlocked | 0.194 | 0.086 | +0.022 [-0.127, 0.064] | neither | +0.036 [-0.029, 0.120] | 2.36 | 1.94 |
| PedestriansOnRoad | 0.288 | 0.211 | +0.015 [-0.002, 0.037] | neither | +0.045 [-0.100, 0.128] | 2.11 | 1.58 |
| RightConstruction | 0.070 | 0.136 | -0.013 [-0.058, 0.025] | neither | +0.080 [-0.065, 0.148] | 2.62 | 1.72 |

**P2** (lead +0.056; caption ratio 2.27, B3-behaviour 1.71, floor 0.1009)

| Unit | Caption on unit | B3 on unit | Share | Word | Lead without | Caption ratio without | B3 ratio without |
|---|---:|---:|---|---|---|---:|---:|
| Animals | 0.287 | 0.329 | -0.008 [-0.040, 0.029] | neither | +0.082 [0.028, 0.147] | 2.17 | 1.34 |
| BadParking | 0.131 | 0.107 | +0.005 [-0.019, 0.031] | neither | +0.064 [0.019, 0.120] | 2.51 | 1.87 |
| CustomObstacles | 0.389 | 0.158 | +0.046 [0.015, 0.077] | for | **+0.012 [-0.031, 0.076]** | **1.93** | 1.81 |
| FullyBlocked | 0.142 | 0.076 | +0.013 [0.001, 0.047] | for | +0.054 [-0.002, 0.119] | 2.43 | 1.91 |
| PedestriansOnRoad | 0.194 | 0.191 | +0.001 [-0.026, 0.028] | neither | +0.070 [0.012, 0.143] | 2.28 | 1.61 |

Bold: the carrier, whose removal lowers the lead most; for the level, the unit whose removal lowers the caption ratio most.

- **Carrier of the lead:** CustomObstacles on all three pools. It has the most failing routes (44 over five seeds, from 10 pairs).
- **Carrier of the level:** also CustomObstacles; without it the caption ratio is 2.09, 2.10 and 1.93, all *at or above 1.7*. On P3,
  PedestriansOnRoad is within 0.01 of it (2.11).
- **Concern 320 on the fresh pools:** the caption level does not rest on PedestriansOnRoad. Without it the ratio is 2.36, 2.11 and
  2.28, and its share of the lead is +0.002, +0.015 and +0.001. For m23 on the same pools the unit took the ratio from 3.14 to 1.87,
  2.78 to 1.50 and 2.18 to 1.20 (D45, `results/h21/unit-reliance/report.md`). The test pools are not covered.
- **Against captions at the point:** PedestrianCrowd, RightConstruction and BadParking on P5; no share's interval is below 0.
- **P3's wide interval:** FullyBlocked's share has the widest interval on P3, [-0.127, 0.064], against [0.001, 0.047] on P2. It has 10
  failing routes on P3; over all five seeds its failing routes come from 4 pairs.

## 4. Which seeds do the work

| Seeds | (a) own groups, own units | (b) five-seed groups, own units | (c) five-seed groups and units | Groups step | Units step |
|---|---|---|---|---:|---:|
| 27 to 29 | +0.051 [-0.061, 0.121] | +0.043 [-0.073, 0.113] | +0.023 [-0.056, 0.080] | -0.008 | **-0.020** |
| 30 + 31 | +0.056 [0.013, 0.111] | +0.043 [-0.003, 0.091] | +0.003 [-0.033, 0.047] | -0.013 | **-0.040** |

P5 restricted to each set of seeds has the same routes and outcomes as that set's own pool, so the ladder changes only groups and
units. The larger step is the units step on both. On 30 + 31 it adds PedestrianCrowd and RightConstruction, which have 2 failing
routes each there; on 27 to 29 it adds Animals and PedestrianCrowd.

| Statement | Holds | Measured |
|---|---|---|
| S1, seed 29 pulls down the three-seed lead | no | dropping 29 lowers P3's lead by 0.004; seed 29 has the highest single-seed lead under P3's groups (+0.066) |
| S2, seeds 30 and 31 carry the five-seed lead | no | dropping 30 changes it by -0.001 and dropping 31 by +0.003; the largest drop is seed 28 (-0.016) |
| S3, seed 29 pulls down the five-seed lead | no | dropping 29 changes it by -0.002; the largest lift is seed 27 (+0.006) |

So, as a measured description: the two secondary pools have close points (+0.051 and +0.056), and their words differ through the
width of the interval. The five-seed lead is smaller than either. On the same routes, most of that fall comes with the units that
the five-seed pool adds, and less with the five-seed groups. These describe arithmetic on fixed groups. They do not say why: the seeds
also differ in GPU type and in lost routes, and every group was fit on the routes it scores.

## Monte Carlo

With 2,000 draws an interval end moves with the random stream. H28's two recounts, each with its own 600 draws, moved the three
locked ends by up to 0.008 (`results/h28/report.md`, `check.md`). These ends lie within 0.008 of 0, so their word could change
under another stream: P2's round 2 lead (0.002), seed 29 alone with P3's groups (-0.000), the shares of PedestrianCrowd on P5
(upper 0.000), PedestriansOnRoad on P3 (-0.002), FullyBlocked on P2 (0.001) and CustomObstacles on P5 and P3 (0.008, 0.006), P2's
lead without FullyBlocked (-0.002), ladder step (b) on 30 + 31 (-0.003), and P5 without seed 27 in round 2 (-0.008). No interval
here is corrected for the many that were computed.

## Deviations and slips

- Added beyond the protocol: the distinct pairs per unit (context for the per-seed table), and the round 2 leads of P3 and P2,
  which also equal `round2/read-*.json` (0.0). Neither changes a reading.
- The protocol estimated under 10 minutes; the run took 14 seconds.
- The first draft of one test had a wrong hand calculation (it took the wrong middle run for draw 0). The test was corrected; the
  helper was not changed, and the other four tests passed on the first run.

## What this cannot show

- Leaving out a seed or a unit is not a valid score of the caption row. It shows dependence and nothing else.
- The pools overlap and share the same 100 pairs, so the readings are not independent results.
- A single seed has about 190 routes and 1 to 10 failing routes per unit, so its intervals are wide.
- Each share's interval is its own percentile range; the share intervals do not add up to the lead's interval.
- The test pools and the other models are not covered: their caption groups are not on this laptop.

## Proposed line for `research/findings.md` (item 1; not edited here)

> Post hoc (D46, protocol 5d733478, measured, `results/h21/d46-h28-seeds-units/report.md`): no single seed carries the five-seed
> lead (leaving one out moves it by -0.016 to +0.006, every interval includes 0); one unit, CustomObstacles, does on all three
> fresh pools (share +0.027 of +0.021; -0.010 without it), PedestriansOnRoad does not (caption ratio 2.44, 2.36 without it), and
> the `replicates` on seeds 30 + 31 goes with that pool's own groups and units (+0.003 [-0.033, 0.047] with the five-seed ones).

It would raise the count of post hoc checks from 45 (`docs/mock-paper/neurips/main.tex`, Section 6, as of r50) to 46.
