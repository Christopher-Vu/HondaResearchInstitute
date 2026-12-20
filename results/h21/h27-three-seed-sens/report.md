# D29: the three-seed H27 reading under W, top-k and leaving one seed out (report)

**Post hoc, descriptive.** Protocol: `protocol.md` (3e2f5b93), committed before `run.py` existed and before any
Family 2 number was computed. Code, test and outputs: 782823d1 (`run.py`, `tests/test_h27_three_seed_sens.py`,
`results.json`, `run.log`). Every number is **measured** by that run unless it is marked "recorded". H27's locked
`no_conclusion` and m23's freeze are unchanged. No method was chosen, tuned, refit or added, and `VARIANTS.md` is
unchanged. Only stored axes of logged rows were scored. Dev data only; nothing read `gaps/sealed/` or any UniAD file.

The base is the three-seed reading (fresh SimLingo seeds 27 to 29, 589 routes, window W = 50 frames, axis budget
k = 10, `read3.json`). It has three parts. **R1:** m23 is above B3-behaviour at the point (+0.085). **R2:** that
difference has a 95% pair-bootstrap interval that includes 0 ([−0.041, +0.157]). **R3:** m23's ratio to the random
floor is at or above the held bar of 1.7 (2.78). The protocol calls the reading **stable** if every cell or fold keeps
all three parts.

## Answer

| Family | Cells or folds | Label | What breaks |
|---|---|---|---|
| 2, leave one seed out (fixed three-seed axes) | drop 27, drop 28, drop 29 | **stable** | nothing |
| 1, W and k, rescored here | W 50 at k 5, 10, 15 | **stable** | nothing |
| 1, with D17's W 20 cells (recorded, refit there) | all six cells | **not stable** | R3 at W 20 / k 5: m23's ratio is 1.44, 0.26 under 1.7 |

- **R1 and R2 hold everywhere.** In all six grid cells and all three folds, m23 is above B3-behaviour at the point
  (+0.006 to +0.126), and the 95% interval of the difference includes 0. So "m23 leads B3-behaviour at the point but
  is not separated from it" survives every choice tried.
- **R3 fails only where a refit is needed.** m23's ratio stays at or above 1.7 in every rescored cell and every fold
  (lowest 1.93, when seed 29 is dropped). It falls under 1.7 only at W 20 / k 5. That cell needs m23 refit on a
  20-frame window, so its number is D17's (measured there), not this run's.
- **The fold result rests on groups fit with all three seeds.** With the three-seed axes held fixed, seeds 27 + 28
  give m23 1.93. Refit on the same routes, D15 gave 1.27 (recorded). The units (7) and the floor (0.0985) are the
  same, so the whole difference is the groups. In a check run after the main run (below), m23's PedestriansOnRoad
  score on seeds 27 + 28 is 0.673 with the three-seed groups and 0.061 with the two-seed groups. So D15's "seed 29
  carries the rise" sits in the grouping that the fit builds when seed 29 is present. Given those groups, the
  outcomes of seeds 27 + 28 read like the three-seed pool.

## Gates: all passed (measured)

1. **The full pool reproduces D27 and `read3.json`.** Routes 589, failing routes 188, the 5 primary units, the
   floor's best size (18) and mean, and the five rows' scores, top-10 scores, ratios, differences from B3-behaviour
   and intervals all match within 1e-12. m23 and B3-behaviour round to D27's printed 0.234 / 0.149, 2.78 / 1.77 and
   +0.085 [−0.041, +0.157]. The test asserts this too.
2. **The W 50 cells reproduce D17.** At k = 5, 10 and 15, the floor's best size and mean, and every row's score,
   top-k score, ratio, difference and interval, equal `h27-window-topk/results.json` `pools.three` within 1e-12.
3. **The fold cuts equal D15's.** Routes, failing routes, pairs and primary units: 390 / 127 / 99 (drop 27),
   395 / 123 / 100 (drop 28), 393 / 126 / 100 (drop 29).

## Family 1: window W and top-k

Ratio to the random floor at the same k. The W 50 cells are rescored here from stored axes. The W 20 cells are
D17's (recorded). There, m23 and m40 were refit on a 20-frame window, and the other three rows keep their W 50 axes.
The m23 cell gives the point, then D17's bootstrap median and 95% interval (recorded, axes fixed, floor redrawn).

| Cell | Floor (best size) | m23 | m40 | j09 | B3-behaviour | B3-infraction |
|---|---|---|---:|---:|---:|---:|
| W 50 / k 5 | 0.0778 (37) | 2.25, med 2.06 [1.35, 2.65] | 1.63 | 1.39 | 1.36 | 1.82 |
| W 50 / k 10 (base) | 0.0844 (18) | 2.78, med 2.39 [1.51, 3.13] | 2.00 | 1.73 | 1.77 | 2.11 |
| W 50 / k 15 | 0.0881 (12) | 3.05, med 2.54 [1.60, 3.31] | 2.27 | 1.87 | 1.90 | 2.16 |
| W 20 / k 5 (recorded) | 0.0778 (37) | 1.44, med 1.35 [1.07, 1.65] | 2.24 | 1.39 | 1.36 | 1.82 |
| W 20 / k 10 (recorded) | 0.0844 (18) | 1.98, med 1.75 [1.19, 2.34] | 2.67 | 1.73 | 1.77 | 2.11 |
| W 20 / k 15 (recorded) | 0.0881 (12) | 2.29, med 1.96 [1.22, 2.67] | 2.84 | 1.87 | 1.90 | 2.16 |

m23 against B3-behaviour (rank-averaged score; 2,000 pair-bootstrap draws, seed 0):

| Cell | m23 − B3-behaviour [95%] | R1 | R2 | R3 (ratio − 1.7) |
|---|---|---|---|---|
| W 50 / k 5 | +0.069 [−0.018, +0.115] | above | includes | +0.548 |
| W 50 / k 10 | +0.085 [−0.041, +0.157] | above | includes | +1.078 |
| W 50 / k 15 | +0.102 [−0.023, +0.190] | above | includes | +1.352 |
| W 20 / k 5 (recorded) | +0.006 [−0.062, +0.038] | above | includes | **−0.260** |
| W 20 / k 10 (recorded) | +0.017 [−0.103, +0.088] | above | includes | +0.278 |
| W 20 / k 15 (recorded) | +0.035 [−0.080, +0.128] | above | includes | +0.589 |

- No row's interval against B3-behaviour clears 0 in any of the six cells.
- R3 is a point reading. m23's own ratio interval reaches under 1.7 in every cell (lower ends 1.07 to 1.60).
- At W 20, m23's lead over B3-behaviour shrinks to +0.006 to +0.035, against +0.069 to +0.102 at W 50.

## Family 2: leave one seed out

The axes are the stored three-seed axes (`results/h27/axes3/`), fit on all three seeds. Each fold drops one seed's
routes from scoring, and the dropped seed's routes leave every axis. W 50, k 10, and the fold's own primary units.

| Fold (seeds) | Routes / failing / pairs | Units | Floor (best size) | m23 | m40 | j09 | B3-behaviour | B3-infraction | m23, D15 refit (recorded) |
|---|---|---|---|---:|---:|---:|---:|---:|---:|
| all three (base) | 589 / 188 / 100 | 5 | 0.0844 (18) | 2.78 | 2.00 | 1.73 | 1.77 | 2.11 | 2.78 |
| drop 27 (28 + 29) | 390 / 127 / 99 | 4 | 0.1015 (12) | 2.68 | 1.93 | 1.57 | 1.43 | 1.82 | 2.66 |
| drop 28 (27 + 29) | 395 / 123 / 100 | 5 | 0.0991 (12) | 2.14 | 1.79 | 1.51 | 1.68 | 2.08 | 2.79 |
| drop 29 (27 + 28) | 393 / 126 / 100 | 7 | 0.0985 (12) | 1.93 | 1.29 | 1.65 | 1.35 | 1.88 | 1.27 |

| Fold | m23 − B3-behaviour [95%] | R1 | R2 | R3 (ratio − 1.7) |
|---|---|---|---|---|
| drop 27 | +0.126 [−0.017, +0.201] | above | includes | +0.979 |
| drop 28 | +0.046 [−0.033, +0.142] | above | includes | +0.443 |
| drop 29 | +0.057 [−0.037, +0.108] | above | includes | +0.231 |

**On the base's 5 units in every fold (U5, descriptive):** m23 is 2.49, 2.36 and 2.52 (drop 27, 28, 29), and its
difference from B3-behaviour is +0.097 [−0.020, +0.163], +0.056 [−0.020, +0.156] and +0.083 [−0.043, +0.159]. U5 is
also stable, so the fold reading does not depend on which units each fold admits.

- **One other row clears B3-behaviour in one fold.** B3-infraction minus B3-behaviour is +0.039 [+0.003, +0.087] when
  seed 28 is dropped, and its lower end sits on the edge band (+0.0019) when seed 29 is dropped. On the base, no row
  clears B3-behaviour (D27). So that part of D27's reading depends on the seeds. On U5 it does not clear in any fold.
- **Fixed and refit axes differ for every fitted row, in both directions.** m23 is 1.93 fixed against 1.27 refit
  when seed 29 is dropped, but 2.14 against 2.79 when seed 28 is dropped. m40 is 1.93 against 1.33 (drop 27), and
  B3-behaviour 1.68 against 1.19 (drop 28). B3-infraction, a fixed rule over infraction logs, is within 0.01 of D15
  in every fold.

## Deviations and additions

- **Check run after the main run (not in the protocol).** It was run after seeing the drop-29 fold, to explain the
  gap between 1.93 (fixed) and 1.27 (D15's refit). It scores m23's per-unit rank-averaged match on seeds 27 + 28 with
  the three-seed axes and with the two-seed axes. D15 records that its refit on 27 + 28 reproduces the two-seed
  axes. Per unit, three-seed axes against two-seed axes: PedestriansOnRoad 0.673 against 0.061, BadParking 0.074
  against 0.174, every other unit within 0.03. Mean 0.1902 against 0.1252. The PedestriansOnRoad term alone is more
  than the whole gap; BadParking works against it. The command is under "Commands". It enters no label.
- **The caption row is not included.** No caption grouping of the H27 routes is stored.
- **query-mean and img-mean-allseq are not rescored.** They are stored, but the task's rows are the five above. Both
  are in D17's three-seed record.
- **Family 1 adds no new number.** D17 had already measured all six cells on this pool, and the author saw them
  before writing the protocol. Family 1 rescores the W 50 column as a reproduction and adds the labels.
- **Rounding note, not a gate:** `results/h27/report.md` prints B3-behaviour's three-seed score as 0.150. The stored
  value is 0.14945, which rounds to 0.149, as D27 prints it.

## Limits

- Post hoc. Family 1's numbers were all seen before the protocol, and so were D15's refit fold ratios.
- The folds hold the three-seed axes fixed. Those axes were fit with the left-out seed's routes, so a fold is not a
  held-out test of the grouping. It asks whether the reading rests on one seed's outcomes, given the groups. With
  refitting (D15), dropping seed 29 takes m23 to 1.27 and R3 breaks.
- W 20 rests on D17's refits. W 100 cannot be computed (the stored frames stop at 50).
- R1 and R3 are point readings against fixed bars. R3's bar of 1.7 was set for the two-seed locked read, and
  `read.py` applies it to any pool. m23's ratio intervals reach under 1.7 in every W 50 cell.
- The intervals hold axes fixed and leave out fit noise. Fold ratios have no interval (no floor bootstrap). The three
  folds share seeds and are not independent. No multiplicity correction. One model (SimLingo). Seed 27 drove on
  A40s, and seeds 28 and 29 drove on A5000s.

## Commands

    PYTHONPATH=src /opt/miniconda3/bin/python -m pytest -q tests/test_h27_three_seed_sens.py
    PYTHONPATH=src /opt/miniconda3/bin/python results/h21/h27-three-seed-sens/run.py | tee results/h21/h27-three-seed-sens/run.log
    # the check run after the main run (Deviations):
    PYTHONPATH=src /opt/miniconda3/bin/python -c "
    import sys; sys.path.insert(0, 'results/h21/h27-three-seed-sens')
    import run as s
    from pathlib import Path
    f = s.fold_model(s.full_model(), 29); u = s.primary_units(f); pool = s.sv.build_pool({'h27': f}, 1, 0)
    for ax in (s.POOL['axes'], Path('results/h27/axes')):
        r = s.sv.pooled_row(pool, {'h27': ax / 'm23.json'}, {'h27': u})
        print(ax, float(r['rank_averaged'][0]), r['per_unit'])"
