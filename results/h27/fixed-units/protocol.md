# H27 fixed-units rescore: units or seeds? (descriptive, post hoc)

Written 2026-12-11 after both H27 reads were known. Everything here is descriptive. The locked H27 decision stays
`no_conclusion`, and nothing below can change it.

## Question

m23's ratio to the random-group floor went from 1.27 on the two-seed fresh pool (seeds 27 + 28, `read.json`) to 2.78 on
the three-seed pool (27 + 28 + 29, `read3.json`). The two reads scored different primary units: 7 and 5. How much of the
change comes with the unit set, and how much with the pool?

## Design

Both pools, each scored on three fixed unit sets:
- **U7**, the two-seed read's primary units: Animals, BadParking, ConstructionPedestrian, ConstructionPermutations,
  CustomObstacles, FullyBlocked, PedestriansOnRoad.
- **U5**, the three-seed read's: BadParking, CustomObstacles, FullyBlocked, PedestriansOnRoad, RightConstruction.
- **U4**, the four units they share: BadParking, CustomObstacles, FullyBlocked, PedestriansOnRoad.

Each cell uses `read.py`'s own scoring, rows, 2,000 draws, seed 0, and a floor recomputed on that cell's pool and unit
set. The rows are read.py's 7 rows. Inputs:
- two-seed: `~/autoresearch-local/data/results/savio/f2d-h27/res` and `results/h27/axes`;
- three-seed: `.../f2d-h27/res3` and `results/h27/axes3` (copied from Savio job 42759542's outputs).

## Checks, before any reading

- Cell (two-seed, U7) must reproduce `read.json`'s ratios, and cell (three-seed, U5) must reproduce `read3.json`'s, to
  within 0.005. If either fails, the run is reported as broken and not read.

## What is read (descriptive)

- **Seed effect:** m23's ratio, two-seed against three-seed, on U4 (and on U7 and U5).
- **Unit effect:** m23's ratio on the three-seed pool, U7 against U5.
- The same for m40 and B3-infraction, as comparisons.

No bars and no decision. With one pool of each size, the answer is a description of these two pools only.
