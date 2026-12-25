# D49: which units and seeds make H28's caption row tie B3-infraction and trail m23? (report)

**Post hoc, descriptive.** Protocol `docs/research/experiments/d49-h28-other-rivals/protocol.md`, committed alone in
fb468311 (2026-12-24 20:08 PT; SHA-256 of the file `7e7d21ee1f310e0343d9c1c4415016fce0d434d40bae243063aa991240bcf416`) before
any D49 code or number existed; `run.py` and its tests followed in e14aca26, the results in 2ffed6ba. Run on the laptop in
2.4 seconds; every number is in `results.json` and is measured. **H28 stays `not_shown`** (+0.021 [-0.027, 0.062]), and
D46's readings stand. B3-infraction and m23 were never H28's locked rival, so nothing here tests captions against them.
Nothing here chooses, tunes or refits anything.

P5 = seeds 27 to 31, P3 = 27 to 29, P2 = 30 + 31, each with its own groups and units, as H28 locked them. A *contrast* is the
caption row's score minus a rival's (rank-averaged best match). Intervals are 95% pair-bootstrap ends (2,000 draws, seed 0,
pairs with `-sNN` stripped, prereg A1). A unit's *share* of a contrast is (caption's score on the unit in its median run minus
the rival's) / units, so the shares add up to the contrast in every draw (D46's definition). A unit's *catch-up* is its
B3-behaviour share minus its B3-infraction share, that is (B3-infraction minus B3-behaviour on the unit) / units. The words
*above 0*, *below 0* and *includes 0* are a ruler, not a test; no correction is made across the many intervals.

## Gate: all checks pass

Every check ran before any new number was written or printed; G4 ran as the shares were formed (`run.log`).

| Check | What it compares | Values | Largest difference | Tolerance |
|---|---|---:|---:|---:|
| G1 | H28's three contrasts (point and both ends) and the four rows' scores, against `results/h28/read-*.json` | 39 | 0.0 | 1e-9 |
| G2 | D46's B3-behaviour shares (point, ends), caption and B3-behaviour on each unit, the lead without each unit, round 1 leave-one-seed-out leads | 166 | 0.0 | 1e-9 |
| G3a | Keep reading against the scorer reading, per unit and draw, all four rows, on each full pool | 12 | 0.0 | 1e-12 |
| G3b | B3-behaviour's leave-one-seed-out leads under the keep reading, against code audit r38's `score.json` (`keep.q1`) | 30 | 0.0 | 1e-9 |
| G4 | Shares add up to each contrast, and catch-ups to B3-infraction minus B3-behaviour, in every draw | 12 | 1.4e-16 | 1e-10 |

## Answers

**1. Units.** The tie with B3-infraction is not one unit's doing, and it sits where the lead over B3-behaviour sits. On every
pool, no unit's share of caption minus B3-infraction is above or below 0. CustomObstacles, which carries the lead over
B3-behaviour (D46), gives +0.001, -0.003 and +0.010 here. B3-infraction scores 0.346, 0.350 and 0.340 on it, close to the caption
row's 0.352, 0.333 and 0.389, where B3-behaviour scores 0.163, 0.167 and 0.158. So CustomObstacles is also where B3-infraction
catches up: its catch-up is +0.026 [0.012, 0.045] on P5, +0.037 [0.013, 0.064] on P3 and +0.036 [0.011, 0.064] on P2. It is above 0
and the largest of all units on every pool (T1 holds on all three). It is more than B3-infraction's whole lead over B3-behaviour
on all three pools (+0.021, +0.028 and +0.035).

PedestriansOnRoad is what puts m23 ahead. Its share of caption minus m23 is -0.077 [-0.116, -0.025] on P5, -0.075 [-0.138,
-0.003] on P3 and -0.081 [-0.123, -0.023] on P2. It is the lowest of all units on every pool and below 0 on each, though on P3
by an upper end within the Monte Carlo band (-0.0032), which is 0 or above in 3 of 11 other streams (code audit r42), and on P5
and P3 it is larger in size than the whole contrast (-0.048, -0.034). m23 scores 0.742, 0.663 and 0.598 on the unit; the caption
row scores 0.202, 0.288 and 0.194. The other units together lean to captions (+0.029, +0.041 and +0.090 against m23). The main
ones are CustomObstacles (+0.025, +0.034, +0.048; above 0 on P3 and P2) and, on P5 and P2, Animals (+0.017, +0.038, both above
0; m23 scores 0.079 and 0.100 there). T2 holds on all three pools, both halves.

**2. Seeds.** No single seed carries either contrast. Leaving one seed out moves caption minus B3-infraction by -0.013 to +0.013
and caption minus m23 by -0.025 to +0.029. No removal changes either contrast's interval word on any pool, under either reading.
B3-infraction's largest lift and drop are the same seeds as B3-behaviour's on every pool: 27 and 28 on P5 and P3, 30 and 31 on
P2. m23's are not on P5 (30 and 31) or on P3 (28 and 27, the reverse of B3-behaviour's); on P2 they are the same. So T3 holds for
B3-infraction on all three pools and for m23 on P2 only, under both readings. P2 has two seeds, so there T3 only asks whether
the direction agrees.

The two readings of a group on a seed subset give the same numbers for both new contrasts in every cell. The caption and
B3-infraction groups never differ between the readings. m23's groups differ in one run in one cell (P2 without seed 30), and its
score there is the same to the last digit. Only B3-behaviour's cells move, as code audit r38 found (6 cells, shown in italics).

**3. Units left out.** Caption minus B3-infraction moves little whichever unit goes: by at most 0.024, and no word changes.
Caption minus B3-behaviour, D46's lead, changes word on P2 only: above 0 in full, it includes 0 without CustomObstacles (+0.012
[-0.031, 0.076]) or without FullyBlocked (+0.054 [-0.002, 0.119], a lower end within the Monte Carlo band). Caption minus
B3-infraction's carrier for captions is FullyBlocked on all three pools (removal lowers it by 0.021, 0.024 and 0.012). Its
carrier for the rival is Animals on P5 (+0.011), RightConstruction on P3 (+0.012) and PedestriansOnRoad on P2 (+0.0115, ahead of
Animals' +0.0111 by 0.0005). Caption minus m23 moves most without PedestriansOnRoad, by +0.082, +0.085 and +0.103. It becomes
+0.034 [-0.016, 0.080] on P5, +0.051 [-0.008, 0.119] on P3 and +0.112 [0.040, 0.186] on P2, which is above 0. CustomObstacles is
its carrier for captions on all three pools (-0.040, -0.052, -0.059). Without it, caption minus m23 on P5 is -0.088 [-0.158,
-0.004], below 0 by an upper end within the Monte Carlo band.

**4. Which units move which contrast.** Across the three pools, three units do almost all the moving:

- **CustomObstacles** moves the B3-behaviour and m23 contrasts toward captions on every pool, as share and as carrier, except
  caption minus m23 on P5, where it is the carrier only (share +0.025 [-0.005, 0.054], includes 0). It moves caption minus
  B3-infraction on no pool, because B3-infraction matches captions there.
- **PedestriansOnRoad** moves the m23 contrast toward m23 on every pool, as share and as carrier (on P3 the share's word rests
  on that band end). It moves caption minus B3-infraction only on P2, as the carrier for the rival by a 0.0005 margin, with a
  share that includes 0. It moves caption minus B3-behaviour on no pool.
- **FullyBlocked** is the carrier for captions in caption minus B3-infraction on every pool, with a share that includes 0
  everywhere. It moves caption minus B3-behaviour on P2 only (share +0.013 [0.001, 0.047]) and caption minus m23 on no pool.

The rest are smaller. Animals moves the m23 contrast toward captions on P5 and P2 (P3 has no Animals unit). It is the carrier
for the rival in caption minus B3-infraction on P5 and in caption minus B3-behaviour on P2. PedestrianCrowd is the carrier for
the rival in caption minus B3-behaviour on P5 only. RightConstruction is the carrier for the rival in both B3 contrasts on P3.
BadParking moves no contrast on any pool. Each statement describes arithmetic on fixed groups. It does not say why a unit or
seed scores as it does: every group was fit on the routes it scores, and the seeds also differ in GPU type and in lost routes.

## Fixed statements

| Statement | P5 | P3 | P2 |
|---|---|---|---|
| T1: the B3-behaviour carrier (CustomObstacles on all three) has the largest catch-up | holds | holds | holds |
| T1, beside it: that unit's share of caption minus B3-infraction | +0.001 [-0.024, 0.026] includes 0 | -0.003 [-0.038, 0.037] includes 0 | +0.010 [-0.019, 0.041] includes 0 |
| T2a: PedestriansOnRoad is the carrier for m23 in caption minus m23 | holds | holds | holds |
| T2b: PedestriansOnRoad's share of caption minus m23 is the lowest | holds | holds | holds |
| T3, B3-infraction: same largest lift and drop as B3-behaviour (scorer; keep) | holds; holds | holds; holds | holds; holds |
| T3, m23: the same (scorer; keep) | does not (30 / 31 against 27 / 28); does not | does not (28 / 27 against 27 / 28); does not | holds; holds |

## Tables

Units are named without the `F2D_` prefix. "On unit" is the row's point score on that unit: the caption row's in its median run
(D46's `caption_on_unit`), each rival's in its one run. A *carrier for captions* is the unit whose removal lowers the contrast
most; a *carrier for the rival*, the one whose removal raises it most. A *largest lift* or *drop* is the seed whose removal raises
or lowers the contrast most. "Runs whose groups differ" counts, per row, the grouping runs (6 for the caption row, 1 for each
rival) whose groups differ between the two readings on that subset.

### P5: shares (Question 1; post hoc, descriptive, measured)

| Unit | Caption on unit | B3-beh. / B3-inf. / m23 on unit | Share, minus B3-behaviour | Share, minus B3-infraction | Share, minus m23 | Catch-up |
|---|---|---|---|---|---|---|
| Animals | 0.196 | 0.192 / 0.241 / 0.079 | +0.001 [-0.016, 0.010] includes 0 | -0.006 [-0.027, 0.007] includes 0 | +0.017 [0.005, 0.026] above 0 | +0.007 [0.000, 0.015] above 0 |
| BadParking | 0.124 | 0.136 / 0.107 / 0.137 | -0.002 [-0.021, 0.013] includes 0 | +0.002 [-0.005, 0.011] includes 0 | -0.002 [-0.015, 0.012] includes 0 | -0.004 [-0.017, 0.006] includes 0 |
| CustomObstacles | 0.352 | 0.163 / 0.346 / 0.175 | +0.027 [0.008, 0.053] above 0 | +0.001 [-0.024, 0.026] includes 0 | +0.025 [-0.005, 0.054] includes 0 | +0.026 [0.012, 0.045] above 0 |
| FullyBlocked | 0.159 | 0.062 / 0.071 / 0.098 | +0.014 [-0.044, 0.042] includes 0 | +0.012 [-0.011, 0.038] includes 0 | +0.009 [-0.019, 0.043] includes 0 | +0.001 [-0.032, 0.010] includes 0 |
| PedestrianCrowd | 0.084 | 0.166 / 0.093 / 0.101 | -0.012 [-0.037, 0.000] includes 0 | -0.001 [-0.012, 0.003] includes 0 | -0.002 [-0.023, 0.004] includes 0 | -0.010 [-0.026, 0.000] includes 0 |
| PedestriansOnRoad | 0.202 | 0.186 / 0.238 / 0.742 | +0.002 [-0.012, 0.014] includes 0 | -0.005 [-0.025, 0.009] includes 0 | -0.077 [-0.116, -0.025] below 0 | +0.007 [0.001, 0.017] above 0 |
| RightConstruction | 0.056 | 0.121 / 0.076 / 0.179 | -0.009 [-0.037, 0.016] includes 0 | -0.003 [-0.016, 0.014] includes 0 | -0.018 [-0.042, 0.004] includes 0 | -0.006 [-0.022, 0.004] includes 0 |
| **All units (the contrast)** | | | +0.021 [-0.027, 0.062] includes 0 | -0.000 [-0.038, 0.036] includes 0 | -0.048 [-0.108, 0.021] includes 0 | |

### P5: leave one unit out (Question 3; post hoc, descriptive, measured)

| Unit left out | Minus B3-behaviour (change) | Minus B3-infraction (change) | Minus m23 (change) |
|---|---|---|---|
| Animals | +0.027 [-0.029, 0.076] includes 0 (+0.006) | +0.010 [-0.035, 0.053] includes 0 (+0.011) | -0.073 [-0.143, 0.007] includes 0 (-0.025) |
| BadParking | +0.026 [-0.032, 0.075] includes 0 (+0.006) | -0.003 [-0.048, 0.039] includes 0 (-0.003) | -0.054 [-0.122, 0.024] includes 0 (-0.006) |
| CustomObstacles | -0.010 [-0.068, 0.043] includes 0 (-0.030) | -0.003 [-0.041, 0.038] includes 0 (-0.003) | -0.088 [-0.158, -0.004] below 0 (-0.040) |
| FullyBlocked | +0.002 [-0.034, 0.053] includes 0 (-0.019) | -0.021 [-0.060, 0.025] includes 0 (-0.021) | -0.072 [-0.137, 0.010] includes 0 (-0.024) |
| PedestrianCrowd | +0.038 [-0.019, 0.085] includes 0 (+0.017) | +0.001 [-0.041, 0.043] includes 0 (+0.002) | -0.054 [-0.120, 0.027] includes 0 (-0.005) |
| PedestriansOnRoad | +0.022 [-0.033, 0.070] includes 0 (+0.001) | +0.006 [-0.036, 0.047] includes 0 (+0.006) | +0.034 [-0.016, 0.080] includes 0 (+0.082) |
| RightConstruction | +0.035 [-0.023, 0.073] includes 0 (+0.014) | +0.003 [-0.042, 0.038] includes 0 (+0.003) | -0.036 [-0.104, 0.040] includes 0 (+0.013) |
| Carrier for captions / for the rival | CustomObstacles / PedestrianCrowd | FullyBlocked / Animals | CustomObstacles / PedestriansOnRoad |

### P5: leave one seed out (Question 2; post hoc, descriptive, measured). Scorer reading; keep reading in italics where it differs

| Seed left out | Routes | Minus B3-behaviour (change) | Minus B3-infraction (change) | Minus m23 (change) | Runs whose groups differ (caption, B3-b., B3-i., m23) |
|---|---|---|---|---|---|
| 27 | 764 | +0.026 [-0.020, 0.064] includes 0 (+0.006) | +0.009 [-0.029, 0.042] includes 0 (+0.009) | -0.050 [-0.105, 0.019] includes 0 (-0.002) | 0, 0, 0, 0 |
| 28 | 769 | +0.004 [-0.030, 0.049] includes 0 (-0.016); *keep +0.012 [-0.021, 0.056] includes 0 (-0.009)* | -0.009 [-0.045, 0.028] includes 0 (-0.009) | -0.043 [-0.106, 0.028] includes 0 (+0.006) | 0, 1, 0, 0 |
| 29 | 767 | +0.019 [-0.030, 0.063] includes 0 (-0.002); *keep +0.019 [-0.030, 0.063] includes 0 (-0.002)* | -0.002 [-0.041, 0.034] includes 0 (-0.002) | -0.048 [-0.110, 0.022] includes 0 (+0.000) | 0, 1, 0, 0 |
| 30 | 771 | +0.020 [-0.067, 0.066] includes 0 (-0.001) | +0.000 [-0.043, 0.041] includes 0 (+0.001) | -0.039 [-0.102, 0.032] includes 0 (+0.009) | 0, 0, 0, 0 |
| 31 | 781 | +0.023 [-0.025, 0.072] includes 0 (+0.003); *keep +0.024 [-0.024, 0.072] includes 0 (+0.003)* | +0.001 [-0.038, 0.042] includes 0 (+0.001) | -0.061 [-0.118, 0.012] includes 0 (-0.013) | 0, 1, 0, 0 |
| Largest lift / drop, scorer (keep) | | 27 / 28 (27 / 28) | 27 / 28 (27 / 28) | 30 / 31 (30 / 31) | |

### P5: side by side (Question 4; post hoc, descriptive, measured)

| Unit | Caption minus B3-behaviour: share word; role | Caption minus B3-infraction: share word; role | Caption minus m23: share word; role |
|---|---|---|---|
| Animals | +0.001 includes 0; moves nothing | -0.006 includes 0; carrier for the rival | +0.017 above 0; share for captions |
| BadParking | -0.002 includes 0; moves nothing | +0.002 includes 0; moves nothing | -0.002 includes 0; moves nothing |
| CustomObstacles | +0.027 above 0; share for captions, carrier for captions | +0.001 includes 0; moves nothing | +0.025 includes 0; carrier for captions |
| FullyBlocked | +0.014 includes 0; moves nothing | +0.012 includes 0; carrier for captions | +0.009 includes 0; moves nothing |
| PedestrianCrowd | -0.012 includes 0; carrier for the rival | -0.001 includes 0; moves nothing | -0.002 includes 0; moves nothing |
| PedestriansOnRoad | +0.002 includes 0; moves nothing | -0.005 includes 0; moves nothing | -0.077 below 0; share for the rival, carrier for the rival |
| RightConstruction | -0.009 includes 0; moves nothing | -0.003 includes 0; moves nothing | -0.018 includes 0; moves nothing |

### P3: shares (Question 1; post hoc, descriptive, measured)

| Unit | Caption on unit | B3-beh. / B3-inf. / m23 on unit | Share, minus B3-behaviour | Share, minus B3-infraction | Share, minus m23 | Catch-up |
|---|---|---|---|---|---|---|
| BadParking | 0.116 | 0.148 / 0.113 / 0.090 | -0.006 [-0.038, 0.022] includes 0 | +0.001 [-0.014, 0.017] includes 0 | +0.005 [-0.012, 0.023] includes 0 | -0.007 [-0.026, 0.012] includes 0 |
| CustomObstacles | 0.333 | 0.167 / 0.350 / 0.165 | +0.033 [0.006, 0.071] above 0 | -0.003 [-0.038, 0.037] includes 0 | +0.034 [0.007, 0.074] above 0 | +0.037 [0.013, 0.064] above 0 |
| FullyBlocked | 0.194 | 0.086 / 0.080 / 0.120 | +0.022 [-0.127, 0.064] includes 0 | +0.023 [-0.052, 0.060] includes 0 | +0.015 [-0.022, 0.055] includes 0 | -0.001 [-0.075, 0.013] includes 0 |
| PedestriansOnRoad | 0.288 | 0.211 / 0.252 / 0.663 | +0.015 [-0.002, 0.037] includes 0 | +0.007 [-0.013, 0.030] includes 0 | -0.075 [-0.138, -0.003] below 0 | +0.008 [-0.000, 0.021] includes 0 |
| RightConstruction | 0.070 | 0.136 / 0.094 / 0.134 | -0.013 [-0.058, 0.025] includes 0 | -0.005 [-0.029, 0.019] includes 0 | -0.013 [-0.038, 0.014] includes 0 | -0.008 [-0.030, 0.009] includes 0 |
| **All units (the contrast)** | | | +0.051 [-0.061, 0.121] includes 0 | +0.023 [-0.049, 0.083] includes 0 | -0.034 [-0.111, 0.053] includes 0 | |

### P3: leave one unit out (Question 3; post hoc, descriptive, measured)

| Unit left out | Minus B3-behaviour (change) | Minus B3-infraction (change) | Minus m23 (change) |
|---|---|---|---|
| BadParking | +0.072 [-0.079, 0.150] includes 0 (+0.021) | +0.027 [-0.061, 0.101] includes 0 (+0.005) | -0.049 [-0.145, 0.059] includes 0 (-0.015) |
| CustomObstacles | +0.021 [-0.127, 0.113] includes 0 (-0.030) | +0.032 [-0.048, 0.096] includes 0 (+0.009) | -0.085 [-0.180, 0.022] includes 0 (-0.052) |
| FullyBlocked | +0.036 [-0.029, 0.120] includes 0 (-0.015) | -0.001 [-0.062, 0.073] includes 0 (-0.024) | -0.062 [-0.148, 0.046] includes 0 (-0.028) |
| PedestriansOnRoad | +0.045 [-0.100, 0.128] includes 0 (-0.006) | +0.019 [-0.061, 0.090] includes 0 (-0.003) | +0.051 [-0.008, 0.119] includes 0 (+0.085) |
| RightConstruction | +0.080 [-0.065, 0.148] includes 0 (+0.029) | +0.034 [-0.051, 0.099] includes 0 (+0.012) | -0.026 [-0.122, 0.077] includes 0 (+0.008) |
| Carrier for captions / for the rival | CustomObstacles / RightConstruction | FullyBlocked / RightConstruction | CustomObstacles / PedestriansOnRoad |

### P3: leave one seed out (Question 2; post hoc, descriptive, measured). Scorer reading; keep reading in italics where it differs

| Seed left out | Routes | Minus B3-behaviour (change) | Minus B3-infraction (change) | Minus m23 (change) | Runs whose groups differ (caption, B3-b., B3-i., m23) |
|---|---|---|---|---|---|
| 27 | 390 | +0.058 [-0.035, 0.129] includes 0 (+0.007) | +0.035 [-0.022, 0.094] includes 0 (+0.013) | -0.039 [-0.097, 0.045] includes 0 (-0.005) | 0, 0, 0, 0 |
| 28 | 395 | +0.036 [-0.028, 0.114] includes 0 (-0.015); *keep +0.047 [-0.018, 0.124] includes 0 (-0.004)* | +0.017 [-0.050, 0.087] includes 0 (-0.006) | -0.020 [-0.120, 0.073] includes 0 (+0.014) | 0, 1, 0, 0 |
| 29 | 393 | +0.047 [-0.066, 0.128] includes 0 (-0.004) | +0.017 [-0.052, 0.083] includes 0 (-0.005) | -0.036 [-0.113, 0.064] includes 0 (-0.002) | 0, 0, 0, 0 |
| Largest lift / drop, scorer (keep) | | 27 / 28 (27 / 28) | 27 / 28 (27 / 28) | 28 / 27 (28 / 27) | |

### P3: side by side (Question 4; post hoc, descriptive, measured)

| Unit | Caption minus B3-behaviour: share word; role | Caption minus B3-infraction: share word; role | Caption minus m23: share word; role |
|---|---|---|---|
| BadParking | -0.006 includes 0; moves nothing | +0.001 includes 0; moves nothing | +0.005 includes 0; moves nothing |
| CustomObstacles | +0.033 above 0; share for captions, carrier for captions | -0.003 includes 0; moves nothing | +0.034 above 0; share for captions, carrier for captions |
| FullyBlocked | +0.022 includes 0; moves nothing | +0.023 includes 0; carrier for captions | +0.015 includes 0; moves nothing |
| PedestriansOnRoad | +0.015 includes 0; moves nothing | +0.007 includes 0; moves nothing | -0.075 below 0; share for the rival, carrier for the rival |
| RightConstruction | -0.013 includes 0; carrier for the rival | -0.005 includes 0; carrier for the rival | -0.013 includes 0; moves nothing |

### P2: shares (Question 1; post hoc, descriptive, measured)

| Unit | Caption on unit | B3-beh. / B3-inf. / m23 on unit | Share, minus B3-behaviour | Share, minus B3-infraction | Share, minus m23 | Catch-up |
|---|---|---|---|---|---|---|
| Animals | 0.287 | 0.329 / 0.305 / 0.100 | -0.008 [-0.040, 0.029] includes 0 | -0.004 [-0.034, 0.033] includes 0 | +0.038 [0.014, 0.069] above 0 | -0.005 [-0.018, 0.003] includes 0 |
| BadParking | 0.131 | 0.107 / 0.100 / 0.108 | +0.005 [-0.019, 0.031] includes 0 | +0.006 [-0.005, 0.026] includes 0 | +0.005 [-0.015, 0.032] includes 0 | -0.001 [-0.016, 0.010] includes 0 |
| CustomObstacles | 0.389 | 0.158 / 0.340 / 0.149 | +0.046 [0.015, 0.077] above 0 | +0.010 [-0.019, 0.041] includes 0 | +0.048 [0.019, 0.081] above 0 | +0.036 [0.011, 0.064] above 0 |
| FullyBlocked | 0.142 | 0.076 / 0.071 / 0.145 | +0.013 [0.001, 0.047] above 0 | +0.014 [-0.002, 0.045] includes 0 | -0.001 [-0.046, 0.034] includes 0 | -0.001 [-0.004, 0.011] includes 0 |
| PedestriansOnRoad | 0.194 | 0.191 / 0.218 / 0.598 | +0.001 [-0.026, 0.028] includes 0 | -0.005 [-0.036, 0.027] includes 0 | -0.081 [-0.123, -0.023] below 0 | +0.006 [-0.007, 0.024] includes 0 |
| **All units (the contrast)** | | | +0.056 [0.013, 0.111] above 0 | +0.022 [-0.022, 0.070] includes 0 | +0.009 [-0.061, 0.093] includes 0 | |

### P2: leave one unit out (Question 3; post hoc, descriptive, measured)

| Unit left out | Minus B3-behaviour (change) | Minus B3-infraction (change) | Minus m23 (change) |
|---|---|---|---|
| Animals | +0.082 [0.028, 0.147] above 0 (+0.026) | +0.033 [-0.025, 0.094] includes 0 (+0.011) | -0.035 [-0.115, 0.063] includes 0 (-0.044) |
| BadParking | +0.064 [0.019, 0.120] above 0 (+0.008) | +0.019 [-0.032, 0.076] includes 0 (-0.003) | +0.005 [-0.079, 0.102] includes 0 (-0.004) |
| CustomObstacles | +0.012 [-0.031, 0.076] includes 0 (-0.044) | +0.014 [-0.031, 0.075] includes 0 (-0.008) | -0.050 [-0.130, 0.055] includes 0 (-0.059) |
| FullyBlocked | +0.054 [-0.002, 0.119] includes 0 (-0.002) | +0.009 [-0.041, 0.065] includes 0 (-0.012) | +0.012 [-0.061, 0.110] includes 0 (+0.003) |
| PedestriansOnRoad | +0.070 [0.012, 0.143] above 0 (+0.013) | +0.033 [-0.022, 0.098] includes 0 (+0.012) | +0.112 [0.040, 0.186] above 0 (+0.103) |
| Carrier for captions / for the rival | CustomObstacles / Animals | FullyBlocked / PedestriansOnRoad | CustomObstacles / PedestriansOnRoad |

### P2: leave one seed out (Question 2; post hoc, descriptive, measured). Scorer reading; keep reading in italics where it differs

| Seed left out | Routes | Minus B3-behaviour (change) | Minus B3-infraction (change) | Minus m23 (change) | Runs whose groups differ (caption, B3-b., B3-i., m23) |
|---|---|---|---|---|---|
| 30 | 182 | +0.070 [0.030, 0.138] above 0 (+0.013); *keep +0.071 [0.031, 0.140] above 0 (+0.015)* | +0.029 [-0.004, 0.100] includes 0 (+0.008) | +0.037 [-0.050, 0.154] includes 0 (+0.029) | 0, 1, 0, 1 |
| 31 | 192 | +0.036 [-0.037, 0.113] includes 0 (-0.020); *keep +0.041 [-0.029, 0.116] includes 0 (-0.016)* | +0.009 [-0.044, 0.079] includes 0 (-0.013) | -0.017 [-0.101, 0.090] includes 0 (-0.025) | 0, 1, 0, 0 |
| Largest lift / drop, scorer (keep) | | 30 / 31 (30 / 31) | 30 / 31 (30 / 31) | 30 / 31 (30 / 31) | |

### P2: side by side (Question 4; post hoc, descriptive, measured)

| Unit | Caption minus B3-behaviour: share word; role | Caption minus B3-infraction: share word; role | Caption minus m23: share word; role |
|---|---|---|---|
| Animals | -0.008 includes 0; carrier for the rival | -0.004 includes 0; moves nothing | +0.038 above 0; share for captions |
| BadParking | +0.005 includes 0; moves nothing | +0.006 includes 0; moves nothing | +0.005 includes 0; moves nothing |
| CustomObstacles | +0.046 above 0; share for captions, carrier for captions | +0.010 includes 0; moves nothing | +0.048 above 0; share for captions, carrier for captions |
| FullyBlocked | +0.013 above 0; share for captions | +0.014 includes 0; carrier for captions | -0.001 includes 0; moves nothing |
| PedestriansOnRoad | +0.001 includes 0; moves nothing | -0.005 includes 0; carrier for the rival | -0.081 below 0; share for the rival, carrier for the rival |


## Interval ends near 0 (Monte Carlo band)

Every printed interval end within 0.008 of 0 is listed here. Its word could change under another random stream. All of it is
post hoc, descriptive and measured.

- **Words that rest on such an end.** P5: Animals' share of caption minus m23 (lower end 0.0055, above 0); Animals' catch-up
  (0.0003, above 0); PedestriansOnRoad's catch-up (0.0008, above 0); caption minus m23 without CustomObstacles (upper end
  -0.0040, below 0). P3: CustomObstacles' share of caption minus B3-behaviour (0.0061, known from D46) and of caption minus m23
  (0.0067), both above 0; PedestriansOnRoad's share of caption minus m23 (upper end -0.0032, below 0). P2: FullyBlocked's share
  of caption minus B3-behaviour (0.0012, above 0, known from D46).
- **Ends near 0 under "includes 0".** P5 shares: B3-infraction's Animals (upper 0.0073), BadParking (lower -0.0055) and
  PedestrianCrowd (upper 0.0026); m23's CustomObstacles (lower -0.0049), PedestrianCrowd (upper 0.0041) and RightConstruction
  (upper 0.0044); catch-ups of BadParking (upper 0.0056) and RightConstruction (upper 0.0037). P3: B3-behaviour's
  PedestriansOnRoad (lower -0.0023, known from D46); PedestriansOnRoad's catch-up (lower -0.0003). P2: B3-infraction's BadParking
  (lower -0.0053) and FullyBlocked (lower -0.0019); catch-ups of Animals (upper 0.0030), FullyBlocked (lower -0.0041) and
  PedestriansOnRoad (lower -0.0066); caption minus B3-infraction without seed 30 (lower -0.0043, both readings); P5 caption minus
  m23 without Animals (upper 0.0067); P2 caption minus B3-behaviour without FullyBlocked (lower -0.0018, known from D46).
- **Ends that are exactly 0.** PedestrianCrowd on P5: its share of caption minus B3-behaviour (upper end) and its catch-up (upper
  end). Both are exactly 0 in 12.75% of draws. Code audit r38 (W9) traced this: in those draws neither of the unit's two pairs
  is drawn, so it scores 0 for every row. These ends sit at 0 in any stream, and their word cannot change.

## What this cannot show

- Leaving a seed or a unit out is not a valid score of the caption row or of its rivals. It shows dependence and nothing else.
- B3-infraction and m23 were never H28's locked rival. Nothing here tests the caption row against them, and nothing here can
  change H28's `not_shown`.
- The pools overlap and share the same 100 pairs, so the three pools are not three independent results.
- Each share's interval is its own percentile range. Share intervals do not add up to the contrast's interval.
- Every group was fit on the routes it scores. A unit's share says where the arithmetic falls, not why a method finds a unit.
- The test pools and the other models are not covered: their caption groups are not on this laptop.

## Deviations and slips

- `nice` could not lower the run's priority inside the laptop's sandbox (`nice: setpriority: Operation not permitted`, first
  line of `run.log`). The run went at normal priority. It took 2.4 seconds of wall-clock time; the protocol estimated under 5 minutes.
- The protocol's header says it was committed at 20:10 PT; the commit is 20:08:51 PT. The file was not edited after the commit.
- G3a cannot fail for this code: on a full pool `keep_groups` is the scorer's own first-distinct rule by construction, and a
  test asserts that. The check that can fail is G3b, against code audit r38's separately written scorer. It matched exactly.
- After the first run, `run.py` gained the route count of each seed cell and the `--tables` printer, and the headings gained
  their labels. The rerun's `results.json` equals the first apart from those route counts and the run time (compared field by
  field). The tables below are printed by `run.py --tables` from `results.json`.
- The first attempt at D49 was stopped by a usage limit before it committed anything. Its protocol draft was copied in,
  every figure in it was rechecked against the stored files, and four wording fixes were made before the commit (the header's
  provenance, the keep reading's exact definition, the rule for ends that are exactly 0, and what was printed before writing).
  No code or number from that attempt existed.

## Proposed line for `research/findings.md` (item 1; not edited here)

> Post hoc, descriptive (D49, protocol fb468311, measured, `results/h21/d49-h28-other-rivals/report.md`): the caption row ties B3-infraction
> on seeds 27 to 31 because B3-infraction matches it on CustomObstacles (0.346 against 0.352), the unit that carries its lead over
> B3-behaviour (catch-up +0.026 [0.012, 0.045], more than B3-infraction's whole +0.021 over B3-behaviour); no unit's share of
> the tie is above or below 0, and it includes 0 with any one seed or unit left out. It trails m23 because of PedestriansOnRoad (share -0.077
> [-0.116, -0.025] of -0.048; m23 scores 0.742 there); without that unit the caption row leads m23 at the point on all three
> fresh pools (+0.034 [-0.016, 0.080]; on seeds 30 + 31, +0.112 [0.040, 0.186]).

It would raise the count of post hoc checks by one (46 in `docs/mock-paper/neurips/main.tex` on this branch, with D46 counted;
D47's and D48's pending lines would each add one).

## Unverified

- The groups (`axes-*.json`, `b3_behaviour.json`, `b3_infraction.json`, `m23.json`) and the route outcomes are taken as stored.
  None was rebuilt here.
- No second random stream was run. Ends inside the Monte Carlo band are named above instead.
- No independent recount of the new numbers was made. The gate ties this code to H28's, D46's and code audit r38's stored
  numbers, and the shares add up to the scorer's contrasts in every draw.
- D45's m23 levels (3.14 to 1.87 without PedestriansOnRoad on P5) were read from `results/h21/unit-reliance/report.md`, not
  recounted.

## Reproduce

```bash
PYTHONPATH=src nice -n 10 /opt/miniconda3/bin/python results/h21/d49-h28-other-rivals/run.py > results/h21/d49-h28-other-rivals/run.log 2>&1
PYTHONPATH=src /opt/miniconda3/bin/python results/h21/d49-h28-other-rivals/run.py --tables    # the tables in this report
(cd results/h21/d49-h28-other-rivals && PYTHONPATH=../../../src /opt/miniconda3/bin/python -m pytest -q test_run.py)
```
