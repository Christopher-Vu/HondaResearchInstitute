# Does a refit method's ratio to the random floor depend on pool size? (protocol)

**Post hoc, exploratory.** Written 2026-12-08 before any number below exists. Trigger: on H21b's seed subsets, m23's
ratio was about 1.0 on one seed, 1.64-2.00 on two and 2.11 on three, while B3-infraction stayed near 2
(`docs/research/experiments/h27-fresh-seeds/in-sample-reference.json`). Seeds differ in more than size, so this test
varies size alone: random subsets of Fail2Drive pairs from the same three-seed pool.

## Procedure
- Pool: H21b pooled inputs (`~/autoresearch-local/data/results/savio/f2d-h21b/pooled`, routes and manifest from
  `~/autoresearch-local/data/results/h21/h21b`).
- Sizes: 34, 50, 67 and 100 of the 100 pairs. A pair brings all its routes from every seed. Ten draws per size below
  100 (numpy seed 0), plus the full pool once.
- Each draw: the rows are cut to the drawn pairs. The rows are refit with `docs/research/experiments/h27-fresh-seeds/axes.sh`
  unchanged, then scored with `read.py` unchanged (its units, floor and ratio). `read.py`'s held/fell label is
  ignored here.
- Reported per size: the median and range over draws of the ratio for m23, m40, j09, B3-behaviour, B3-infraction and
  query-mean, plus failing routes, primary units and the floor.

## How it will be read
- m23's median ratio rises with size by more than 0.5 from 34 to 100 pairs, while B3-infraction's moves by less than
  0.3: the size effect is specific to refit rows, so ratios compare only at matched size.
- Both rise or both stay flat: the effect comes from the floor or the units, not from refitting.
- Otherwise: no conclusion.

## Limits
- These are in-sample subsets of the pool m23 was selected on.
- Units are admitted per draw, so small draws may hold fewer or different units.
