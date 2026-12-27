# D58: which units carry each row's margin over its own size-matched null (report)

**Post hoc, descriptive. Not a significance test.** Protocol `docs/research/experiments/d58-size-null-per-unit/protocol.md`
(953c276e), committed alone before `run.py` (895257b4), the test (42446bb0) and the results (9cb0266f). Every number below is a
point on a fixed set of routes, with no interval. **H21b is the dev pool that chose m23**, so its rows are not evidence. **This
is a look at H28's pool** (a new random stream and per-unit null medians and spreads that D54 and D55 did not store); a ledger
row is proposed below and not applied. Nothing here changes any locked word (H27 `no_conclusion`, H28 `not_shown`), any tagged
row, `VARIANTS.md` or the method count (325). Nothing read `gaps/sealed/` or any UniAD file. Wording corrected on 2026-12-27
after code audit r52 (`results/h21/code-audit-20261226-r52.md`); no number, word or carrier set changed.

## Answer

- **Q1, m23: on the locked two-seed pool, not the units that carry it on the dev pool.** On H21b's six primary units,
  PedestriansOnRoad holds 0.44
  of m23's margin and RightConstruction 0.31; CustomObstacles holds 0.05. The fixed word is *the named units do not carry it*
  (PedestriansOnRoad plus CustomObstacles 0.48, under 0.5). On H21b's three named units (secondary, the only cell with Wall),
  Wall holds 0.48 and PedestriansOnRoad 0.47, so *PedestriansOnRoad and the route-L8 units together carry it*, but of the two
  route-L8 units only Wall does: CustomObstacles holds 0.05. On H27's fresh two-seed pool *the named units do not carry it*:
  ConstructionPedestrian (0.46) and BadParking (0.36) carry m23's margin, PedestriansOnRoad holds -0.06 and CustomObstacles 0.10.
  On H27's three-seed pool (secondary) *PedestriansOnRoad carries m23's margin* (0.80). So on the
  three-seed pool, which adds seed 29, the unit is the one that leads on the dev pool.
- **Q2, the caption row on H28: *CustomObstacles holds a large part of the caption row's margin*** (0.36, against a large-part
  bound of 0.21 and a carry bound of 0.5). The carriers are CustomObstacles and PedestriansOnRoad (0.20). Of the difference
  between the caption row's and B3-behaviour's parts (+0.018; the committed d is +0.017), CustomObstacles' term is +0.031 (a
  per-unit difference of +0.219 over seven units), more than the whole, as D46 and D51 found for the lead (points, no word: the
  protocol fixes none for contrasts). On top-10 (secondary) it
  holds only 0.15 of the caption row's margin, and Animals and PedestriansOnRoad carry it.
- **Q3, the same units on all three pools?** *Different carriers* for m23, m40 and B3-behaviour. *A shared carrier* for
  B3-infraction (CustomObstacles is a carrier on H28, H21b and H27) and for j09 (Animals, on H21b and H27; both of j09's carrier
  sets are marked *(edge)*). The caption row, query-mean and img-mean-allseq are each on one pool only.
- **An observation, not one of the protocol's fixed readings:** both pairs of rows that the studies found at *about the same
  margin* also have the same carriers. On H27, m23 and B3-behaviour (D57) are both carried by ConstructionPedestrian and
  BadParking, though m23 is +0.063 higher on ConstructionPedestrian and -0.027 lower on PedestriansOnRoad. On H28, the caption
  row and B3-infraction (D55) are both carried by CustomObstacles and PedestriansOnRoad.

## Terms

- A **cell** is one pool with one unit set: H28 (P5, seven units), H21b (six primary units), H21b named (CustomObstacles,
  PedestriansOnRoad, Wall), H27 (two-seed, seven units) and H27 three-seed (five units).
- The **null** of a row gives its own groups random failing members from the same seed, and keeps each group's place, its route
  count on every seed and every overlap. It is each study's own rule, imported. A row's **margin** M_D is its real score minus
  its null's median, as the study committed it.
- The **unit part** of unit u is the row's real score on u minus the mean of u's null scores. The parts' mean, **A**, is the
  real row minus its null's mean. **S** is the null's mean minus its median (its skew) and **E** the change in the null median
  from D58's new random stream, so M_D = A + S + E exactly.
- A unit's **share** is its part over the sum of the parts. The **carriers** are the units, largest share first, whose shares
  first add to 0.5. *(edge)* marks a share or a running sum within 0.01 of the bound it was read against.
- The **median split** is the brief's quantity: real score on u minus the median of u's null scores. Its mean is **B**, and
  **R** = M_D - B is what it leaves over.

## Gate (passed)

- **G0:** D54's, D55's, D56's and both of D57's gates, called unchanged, passed; no cell was dropped.
- **G1:** all 204 real row points and real per-unit rank-averaged scores equal the studies' committed ones (largest difference
  0.0); in every draw the row equals the mean of its unit scores within 1e-12.
- **G2:** for every cell, row and metric, |A + S - M_D| = |E| is at most 0.00035 (rank-averaged) and 0.00048 (top-10), and the
  null's mean is within 0.00037 of the committed one. Every per-unit null mean is within its bound of the committed one (largest
  0.00065, H21b m23 Animals, bound 0.00145). 258 values.

## The brief's median split does not add up (measured)

As the protocol expected, medians do not add. On the 15 primary rank-averaged row-cells R lies between -0.0075 and -0.0007, and
|R| > 0.001 in 13 of them (on top-10, -0.0147 to -0.0014, 15 of 15). So the brief's gate, applied to the median split, would
have failed for reasons that are not errors, and the words come from the mean split, as fixed in the protocol. The mean split's
shares had been read off the committed tables before the protocol was written (protocol, Already known), and the median split's
had not. Read from the median split, every answer to Q1, Q2 and Q3 is the same (code audit r52). The skew term S,
which no unit owns, is +0.0001 to +0.0029. **The median split names the same carriers in 13 of the 15 primary rank-averaged
row-cells** (15 of 15 on top-10). The two that differ, m40 and j09 on H21b, are two of the three primary carrier sets marked
*(edge)*; the third, j09 on H27, agrees.

## Tables, one per pool (rank-averaged, primary metric)

Each entry is the unit's share and, in brackets, its part. **Bold** marks a carrier. A share near 0 or below means the row's
score on that unit is about what random members of its shape give. Shares are not read where A < 0.01.

### H28 (P5, seeds 27 to 31; a look at H28's pool)

| unit | caption | B3-behaviour | B3-infraction |
|---|---:|---:|---:|
| Animals | +0.17 (+0.114) | **+0.22** (+0.116) | +0.24 (+0.159) |
| BadParking | +0.07 (+0.044) | +0.12 (+0.062) | +0.04 (+0.028) |
| CustomObstacles | **+0.36** (+0.242) | +0.04 (+0.023) | **+0.32** (+0.212) |
| FullyBlocked | +0.13 (+0.086) | -0.00 (-0.001) | +0.00 (+0.002) |
| PedestrianCrowd | +0.06 (+0.041) | **+0.25** (+0.133) | +0.08 (+0.056) |
| PedestriansOnRoad | **+0.20** (+0.130) | **+0.23** (+0.122) | **+0.26** (+0.169) |
| RightConstruction | +0.01 (+0.006) | +0.15 (+0.081) | +0.05 (+0.032) |
| margin M_D | +0.0948 | +0.0774 | +0.0944 |
| A, mean split | +0.0948 | +0.0765 | +0.0940 |
| S, skew | +0.0001 | +0.0009 | +0.0003 |
| E, stream | -0.0000 | -0.0000 | +0.0000 |
| B, median split | +0.0957 | +0.0798 | +0.0966 |
| R = M_D - B | -0.0009 | -0.0023 | -0.0023 |
| median split | agrees | agrees | agrees |
| top-10 carriers (secondary) | Animals 0.37, PedestriansOnRoad 0.25 | PedestriansOnRoad 0.30, Animals 0.28 | CustomObstacles 0.28, PedestriansOnRoad 0.25 |

B3-behaviour's Animals share (0.216) is *(edge)* against the large-part bound (0.214).

### H21b, primary units (dev pool that chose m23; not evidence)

| unit | m23 | m40 | j09 | B3-behaviour | B3-infraction |
|---|---:|---:|---:|---:|---:|
| Animals | +0.00 (+0.000) | -0.00 (-0.001) | **+0.25** (+0.055) | +0.00 (+0.001) | **+0.34** (+0.243) |
| BadParking | +0.15 (+0.087) | +0.25 (+0.115) | **+0.25** (+0.055) | +0.37 (+0.094) | +0.07 (+0.049) |
| CustomObstacles | +0.05 (+0.026) | +0.02 (+0.009) | +0.10 (+0.022) | +0.06 (+0.016) | **+0.28** (+0.202) |
| FullyBlocked | +0.06 (+0.033) | +0.09 (+0.043) | +0.11 (+0.023) | -0.01 (-0.003) | +0.00 (+0.003) |
| PedestriansOnRoad | **+0.44** (+0.248) | +0.14 (+0.062) | +0.21 (+0.047) | -0.02 (-0.005) | +0.20 (+0.140) |
| RightConstruction | **+0.31** (+0.174) | **+0.50** (+0.228) | +0.08 (+0.017) | **+0.59** (+0.148) | +0.11 (+0.075) |
| margin M_D | +0.0960 | +0.0766 | +0.0369 | +0.0427 | +0.1192 |
| A, mean split | +0.0948 | +0.0757 | +0.0366 | +0.0417 | +0.1187 |
| S, skew | +0.0011 | +0.0011 | +0.0005 | +0.0011 | +0.0006 |
| E, stream | +0.0001 | -0.0002 | -0.0002 | -0.0001 | -0.0000 |
| B, median split | +0.1019 | +0.0835 | +0.0393 | +0.0474 | +0.1215 |
| R = M_D - B | -0.0059 | -0.0068 | -0.0024 | -0.0047 | -0.0023 |
| median split | agrees | differs | differs | agrees | agrees |
| top-10 carriers (secondary) | PedestriansOnRoad 0.45, RightConstruction 0.31 | PedestriansOnRoad 0.33, RightConstruction 0.33 | PedestriansOnRoad 0.52 | RightConstruction 0.48, BadParking 0.31 | Animals 0.34, CustomObstacles 0.25 |

m40's carrier set (RightConstruction 0.501) and its BadParking share (0.252), and j09's carrier set (BadParking 0.252, Animals
0.252), are *(edge)*.

### H21b, named units (secondary; read for Q1, the only cell with Wall)

| unit | m23 | m40 | j09 | B3-behaviour | B3-infraction |
|---|---:|---:|---:|---:|---:|
| CustomObstacles | +0.05 (+0.026) | +0.03 (+0.009) | +0.10 (+0.022) | (+0.016) | **+0.48** (+0.202) |
| PedestriansOnRoad | **+0.47** (+0.248) | +0.23 (+0.062) | +0.21 (+0.047) | (-0.005) | **+0.33** (+0.140) |
| Wall | **+0.48** (+0.256) | **+0.74** (+0.200) | **+0.69** (+0.151) | (+0.011) | +0.20 (+0.083) |
| margin M_D | +0.1795 | +0.0927 | +0.0738 | +0.0096 | +0.1424 |
| A, mean split | +0.1766 | +0.0902 | +0.0733 | +0.0073 | +0.1415 |
| S, skew | +0.0029 | +0.0025 | +0.0009 | +0.0023 | +0.0011 |
| E, stream | -0.0000 | -0.0000 | -0.0004 | +0.0001 | -0.0001 |
| B, median split | +0.1820 | +0.0951 | +0.0748 | +0.0111 | +0.1445 |
| R = M_D - B | -0.0025 | -0.0024 | -0.0010 | -0.0014 | -0.0021 |
| median split | agrees | agrees | agrees | not read | agrees |
| top-10 carriers (secondary) | Wall 0.52 | Wall 0.57 | Wall 0.63 | Wall 0.61 | CustomObstacles 0.46, PedestriansOnRoad 0.35 |

B3-behaviour's named margin (A = 0.0073) is under the 0.01 band: *margin too small to split*.

### H27, two-seed pool (seeds 27 and 28, primary)

| unit | m23 | m40 | j09 | B3-behaviour | B3-infraction | query-mean | img-mean-allseq |
|---|---:|---:|---:|---:|---:|---:|---:|
| Animals | -0.04 (-0.008) | -0.10 (-0.025) | **+0.17** (+0.069) | +0.03 (+0.005) | +0.21 (+0.130) | +0.07 (+0.034) | **+0.68** (+0.310) |
| BadParking | **+0.36** (+0.079) | +0.30 (+0.079) | +0.03 (+0.013) | **+0.43** (+0.075) | +0.04 (+0.025) | +0.06 (+0.030) | -0.00 (-0.002) |
| ConstructionPedestrian | **+0.46** (+0.100) | +0.24 (+0.063) | +0.15 (+0.064) | **+0.21** (+0.037) | +0.09 (+0.057) | +0.10 (+0.052) | +0.17 (+0.079) |
| ConstructionPermutations | -0.04 (-0.009) | -0.10 (-0.025) | +0.08 (+0.032) | -0.03 (-0.006) | +0.01 (+0.008) | -0.02 (-0.009) | -0.02 (-0.009) |
| CustomObstacles | +0.10 (+0.022) | +0.03 (+0.007) | +0.14 (+0.059) | +0.08 (+0.014) | **+0.36** (+0.222) | +0.03 (+0.015) | +0.17 (+0.076) |
| FullyBlocked | +0.22 (+0.047) | +0.05 (+0.014) | +0.09 (+0.038) | +0.20 (+0.035) | +0.02 (+0.015) | -0.04 (-0.018) | +0.00 (+0.002) |
| PedestriansOnRoad | -0.06 (-0.014) | **+0.57** (+0.151) | **+0.34** (+0.144) | +0.08 (+0.014) | **+0.26** (+0.160) | **+0.80** (+0.404) | +0.00 (+0.001) |
| margin M_D | +0.0316 | +0.0390 | +0.0603 | +0.0256 | +0.0888 | +0.0736 | +0.0662 |
| A, mean split | +0.0310 | +0.0376 | +0.0599 | +0.0248 | +0.0882 | +0.0725 | +0.0656 |
| S, skew | +0.0006 | +0.0013 | +0.0005 | +0.0009 | +0.0005 | +0.0012 | +0.0008 |
| E, stream | +0.0001 | +0.0001 | -0.0001 | -0.0000 | +0.0001 | -0.0000 | -0.0001 |
| B, median split | +0.0384 | +0.0397 | +0.0623 | +0.0331 | +0.0925 | +0.0798 | +0.0701 |
| R = M_D - B | -0.0068 | -0.0007 | -0.0021 | -0.0075 | -0.0036 | -0.0061 | -0.0038 |
| median split | agrees | agrees | agrees | agrees | agrees | agrees | agrees |
| top-10 carriers (secondary) | BadParking 0.45, ConstructionPedestrian 0.35 | PedestriansOnRoad 0.59 | PedestriansOnRoad 0.52 | PedestriansOnRoad 0.40, Animals 0.22 | CustomObstacles 0.32, PedestriansOnRoad 0.26 | PedestriansOnRoad 0.63 | Animals 0.63 |

j09's carrier set (0.510) is *(edge)*; so are m23's FullyBlocked (0.22), B3-behaviour's ConstructionPedestrian (0.213, just
under the large-part bound but still a carrier; on a second stream it is 0.217, *holds a large part*, code audit r52) and B3-infraction's Animals (0.21).

### H27, three-seed pool (seeds 27 to 29, secondary)

| unit | m23 | m40 | j09 | B3-behaviour | B3-infraction | query-mean | img-mean-allseq |
|---|---:|---:|---:|---:|---:|---:|---:|
| BadParking | +0.01 (+0.007) | **+0.50** (+0.204) | +0.12 (+0.033) | +0.21 (+0.069) | +0.06 (+0.027) | +0.18 (+0.130) | -0.07 (-0.005) |
| CustomObstacles | +0.02 (+0.015) | +0.04 (+0.015) | +0.05 (+0.013) | +0.06 (+0.021) | **+0.47** (+0.207) | +0.05 (+0.037) | **+0.85** (+0.064) |
| FullyBlocked | +0.06 (+0.046) | +0.05 (+0.018) | +0.10 (+0.027) | +0.05 (+0.015) | +0.01 (+0.003) | -0.02 (-0.013) | -0.01 (-0.001) |
| PedestriansOnRoad | **+0.80** (+0.584) | +0.33 (+0.134) | **+0.55** (+0.152) | **+0.42** (+0.136) | **+0.39** (+0.172) | **+0.52** (+0.376) | +0.01 (+0.000) |
| RightConstruction | +0.11 (+0.077) | +0.09 (+0.037) | +0.19 (+0.052) | **+0.25** (+0.082) | +0.08 (+0.035) | +0.27 (+0.191) | +0.23 (+0.017) |
| margin M_D | +0.1468 | +0.0829 | +0.0560 | +0.0658 | +0.0895 | +0.1454 | +0.0163 |
| A, mean split | +0.1458 | +0.0816 | +0.0554 | +0.0645 | +0.0888 | +0.1443 | +0.0151 |
| S, skew | +0.0010 | +0.0014 | +0.0006 | +0.0016 | +0.0005 | +0.0011 | +0.0011 |
| E, stream | +0.0001 | -0.0001 | +0.0001 | -0.0002 | +0.0001 | -0.0000 | +0.0000 |
| B, median split | +0.1508 | +0.0865 | +0.0576 | +0.0688 | +0.0927 | +0.1502 | +0.0185 |
| R = M_D - B | -0.0040 | -0.0036 | -0.0016 | -0.0029 | -0.0033 | -0.0048 | -0.0023 |
| median split | agrees | differs | agrees | agrees | agrees | agrees | agrees |
| top-10 carriers (secondary) | PedestriansOnRoad 0.69 | RightConstruction 0.34, BadParking 0.28 | PedestriansOnRoad 0.76 | PedestriansOnRoad 0.51 (edge) | CustomObstacles 0.40, PedestriansOnRoad 0.38 | PedestriansOnRoad 0.62 | CustomObstacles 0.65 |

m40's carrier (BadParking 0.501) is *(edge)*.

## Per-unit contrasts (secondary, points)

The difference of unit parts for the pairs the studies compared. Its mean is the margin difference against null means; beside it
is the study's committed d (against null medians, each row on its own stream).

| contrast | mean | committed d | largest per-unit differences |
|---|---:|---:|---|
| H28 caption minus B3-behaviour | +0.0182 | +0.0174 | CustomObstacles +0.219, PedestrianCrowd -0.092, FullyBlocked +0.087, RightConstruction -0.074 |
| H28 caption minus B3-infraction | +0.0008 | +0.0004 | FullyBlocked +0.084, Animals -0.045, PedestriansOnRoad -0.040, CustomObstacles +0.030 |
| H21b m23 minus B3-behaviour, primary | +0.0531 | +0.0533 | PedestriansOnRoad +0.253, FullyBlocked +0.036, RightConstruction +0.027 |
| H21b m23 minus B3-behaviour, named | +0.1693 | +0.1699 | PedestriansOnRoad +0.253, Wall +0.244, CustomObstacles +0.011 |
| H27 m23 minus B3-behaviour | +0.0062 | +0.0060 | ConstructionPedestrian +0.063, PedestriansOnRoad -0.027, Animals -0.013, FullyBlocked +0.012 |
| H27 three-seed m23 minus B3-behaviour | +0.0813 | +0.0810 | PedestriansOnRoad +0.448, BadParking -0.062, FullyBlocked +0.031 |

## Predictions against outcomes

The guesses were close to read-offs, since the studies' committed per-unit null means give the mean split (protocol, "Already
known"). Every guess came true: G2 passed (90%); |R| > 0.001 in at least half the primary row-cells (65%; 13 of 15); the median
split agreed in at least three quarters (70%; 13 of 15); Q1 H21b primary *do not carry* (65%), not marked *(edge)* as guessed
(the named sum is 0.48, 0.018 under the bound); H21b named *together carry* with Wall and PedestriansOnRoad (85%); H27 *do not
carry* with ConstructionPedestrian and BadParking (90%); three-seed *PedestriansOnRoad carries* (90%); Q2 *large part* (85%);
Q3 m23 (85%), B3-behaviour (75%) and m40 (70%) *different carriers*, B3-infraction *a shared carrier*, CustomObstacles (70%),
and j09 *a shared carrier* (50%).

## What this cannot show

- A share is a point. The routes are held fixed and no interval is formed, so a unit named here is not shown to carry a margin
  under route sampling. Carrier sets marked *(edge)* could change with a small change in the data.
- A unit part is a row's own level on that unit over random members of its own shape; it is not a lead over any rival, and the
  contrasts are points.
- The pools score different units, so "a shared carrier" can only name a unit both pools score. Wall is scored only on H21b's
  named units, so Q1's route-L8 question on H27 asks only about CustomObstacles.
- Relabelling within seed breaks seed-copy links (as in D54 to D57); most units are seed copies of a few pairs.
- H21b chose m23, partly on PedestriansOnRoad and Wall. H27's and H28's rows had all been read before this was planned.

## Proposed ledger row (look 24, not applied)

Following review r63's columns (`results/h21/review-20261226-r63.md`, "Ledger row for look 23"):

| Field | Look 24: D58's per-unit split on P5 |
|---|---|
| kind | planned, post hoc, protocol first |
| protocol | 953c276e, 2026-12-26 23:15:09 PT, committed alone |
| first number | 9cb0266f, 2026-12-26 23:21:42 PT (`results.json`, `run.log`). Before it, a 50-draw smoke run and the test's 40-draw null drew on H27's two-seed pool only (seed 0, nothing kept); on P5 the real per-unit scores were recomputed, equal to D54's and D55's, and the test scored one relabelled draw per row on generator seed 58 (not kept) |
| chosen after | D54 to D57, code audits r48 to r50, review r63 |
| reported | on generator seed 58 (new stream), per-unit null medians and SDs for the caption row, B3-behaviour and B3-infraction on P5; shares of each margin: caption CustomObstacles 0.365, PedestriansOnRoad 0.195; B3-behaviour PedestrianCrowd 0.248, PedestriansOnRoad 0.228, Animals 0.216; B3-infraction CustomObstacles 0.323, PedestriansOnRoad 0.257; median remainders -0.0009, -0.0023, -0.0023; per-unit difference caption minus B3-behaviour on CustomObstacles +0.219 (points) |
| locked cell | none; D58 forms no interval |
| above 0 for captions | no; under concern 415's rule a null's spread with routes fixed is not an interval on a contrast |
| P, N, L | not printed |

With this row the count would be 24 (H28's own three, its recount, D46 to D55 and D58, and nine code audits); under the narrower
rule that drops reruns whose only change is a new stream, D58 stays, since it also computes a new reading: 20. On the locked
cell 14 of 14 still include 0, and 16 of 24 put some interval above 0 for captions.

## Proposed line for `research/findings.md` (not applied)

- Per-unit split of the size-matched null margins (D58, post hoc, descriptive, protocol 953c276e, measured,
  `results/h21/d58-size-null-per-unit/report.md`; recounted by code audit r52, `results/h21/code-audit-20261226-r52.md`;
  points, no interval; a look at H28's pool): m23's margin over its own null rests on PedestriansOnRoad (0.44) and
  RightConstruction (0.31) on H21b's primary units, the dev pool, and on Wall (0.48) and PedestriansOnRoad (0.47) on its three
  named units. On H27's locked two-seed pool it rests on ConstructionPedestrian (0.46) and BadParking (0.36), with
  PedestriansOnRoad at -0.06 and CustomObstacles at 0.10; on the three-seed pool (secondary) PedestriansOnRoad carries it
  (0.80). CustomObstacles holds 0.36 of the caption row's H28 margin, a large part but not most. Of the rows scored on all
  three pools, only B3-infraction keeps a carrier (CustomObstacles) on each. The same answers follow from per-unit null
  medians.

## Commands

```bash
python scripts/check_sealed_imports.py
OMP_NUM_THREADS=2 PYTHONPATH=src /opt/miniconda3/bin/python -m pytest -q tests/test_d58_size_null_per_unit.py   # 4 passed
OMP_NUM_THREADS=2 PYTHONPATH=src nice -n 10 /opt/miniconda3/bin/python results/h21/d58-size-null-per-unit/run.py > results/h21/d58-size-null-per-unit/run.log 2>&1
```

The run took 141 seconds on the laptop (`run.log`; `nice` could not raise its priority value in the sandbox and printed so).
