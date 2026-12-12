# H27 fixed-units rescore: the third seed is the larger share of m23's rise (descriptive)

Protocol: `protocol.md` (87800f5, committed before the run). Script: `run.py`. Output: `results.json`. Post hoc and
descriptive. **The locked H27 decision stays `no_conclusion`.**

## Answer

On the four units both reads share, m23's ratio to the random-group floor goes from **1.35** on the two-seed fresh pool
to **2.92** on the three-seed pool. With the units fixed, the third seed raises m23 by 0.96 to 1.57. With the pool fixed,
changing the units moves it by 0.08 to 0.20 on two seeds and by 0.55 to 0.69 on three. So the third seed is the larger
share of m23's rise from 1.27 to 2.78, the unit set also contributes, and the two interact. The infraction log moves
less on the same units (2.10 to 2.23).

Limits: one pool of each size, so seed 29 and pool size cannot be told apart; no intervals are computed.

## Checks

Both cells that repeat an earlier read match it exactly: two-seed U7 against `read.json` and three-seed U5 against
`read3.json`, largest gap 0.000 on every row.

## Ratios to the floor

Unit sets: U7 is the two-seed read's 7 primary units, U5 the three-seed read's 5, and U4 the 4 they share (BadParking,
CustomObstacles, FullyBlocked, PedestriansOnRoad).

| Pool | Units | Floor | m23 | m40 | j09 | query-mean | img-mean-allseq | B3-infraction | B3-behaviour |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| two-seed | U7 | 0.0985 | 1.27 | 1.38 | 1.62 | 1.70 | 1.66 | 1.89 | 1.19 |
| two-seed | U5 | 0.0950 | 1.47 | 1.93 | 1.70 | 2.37 | 1.24 | 1.98 | 1.43 |
| two-seed | U4 | 0.1000 | 1.35 | 1.67 | 1.70 | 2.10 | 1.24 | 2.10 | 1.34 |
| three-seed | U7 | 0.0854 | 2.23 | 1.55 | 1.80 | 1.92 | 1.98 | 2.01 | 1.54 |
| three-seed | U5 | 0.0844 | 2.78 | 2.00 | 1.73 | 2.75 | 1.24 | 2.11 | 1.77 |
| three-seed | U4 | 0.0890 | 2.92 | 2.08 | 1.74 | 2.56 | 1.26 | 2.23 | 1.72 |

## Reading

- **The seed effect is large for m23.** With the units fixed, the third seed raises m23 by 0.96 (U7), 1.31 (U5) and
  1.57 (U4).
- **The unit effect is smaller but not small, and it grows with the third seed.** With the pool fixed, m23 moves by
  +0.20 (U7 to U5) and +0.08 (U7 to U4) on two seeds, and by +0.55 and +0.69 on three. The two-seed comparison was not
  in the protocol's read list; it is added here as description.
- **Other rows move with the units too.** m40 rises 0.55 on two seeds from U7 to U5, and img-mean-allseq falls 0.42 to
  0.74 when Animals and the Construction units leave.
- **The infraction log moves less.** It stays between 1.89 and 2.23 in all six cells, while m23 ranges from 1.27 to 2.92.

So on these two pools m23's ratio moves much more with the pools than the infraction log's does. A hypothesis, not
tested here: this is the pool-size dependence the protocol's in-sample reference already shows for m23
(`docs/research/experiments/h27-fresh-seeds/protocol.md`), in which case neither H27 pool alone pins m23's level.
