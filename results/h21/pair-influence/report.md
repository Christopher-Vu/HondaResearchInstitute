# Pair influence on H21b and H27 (report)

**Answer (H21b, locked rule): m23's lead over B3-behaviour is carried by a few pairs ("few-pair").** One pair,
`f2d-86`, carries 45% of the lead on the rank-averaged score and 47% on top-10. With the next one or two pairs
removed as well, the lead loses 57% to 79%. No single removal, and no removal of the top 3 pairs, turns the lead
negative. Re-evaluating unit admission gives the same band. m23's own score is not carried by one pair (`f2d-86` holds
15% of it), but its PedestriansOnRoad unit score is: `f2d-86` holds 62% to 65% of it. An unfitted lead of similar size
(B3-infraction minus B3-behaviour) is spread out: its top pair carries 6% to 8%.

**H27 (descriptive): "mixed".** m23's rank-averaged lead over B3-behaviour there is +0.008, and removing `f2d-32` alone
reverses it. On top-10 m23 is behind B3-behaviour (−0.036), so there is no lead to carry. `f2d-86` matters little for
m23 on H27.

Post hoc, exploratory, descriptive (standing backlog item 4). The protocol, with the decision rule, was committed
before any code (`protocol.md`, bee7d45). Code, tests and outputs are in f8fa7ce; the independent checker is in
ecd9817. This is a rescore of stored axes only: nothing was refit, no row was added, and `VARIANTS.md` is unchanged.
H27 was read only through its already-scored axes, and its locked reading stays `no_conclusion`. Nothing read
`gaps/sealed/` or UniAD data. H21b has been read by 291 tries, so every H21b number is in-sample. Every number below is
**measured** by `run.py` and recounted by `check.py`, unless marked "recorded".

## How it was measured

For each of the 100 pairs (the manifest pair with `-sNN` removed), all of the pair's routes were removed: slice and
twin, every seed. The unchanged scorer was then rerun on the smaller pool, with the stored axes restricted to the
routes that remain. A pair's influence is the score on the full pool minus the score without it, so a positive value
means the pair holds the score up. The top-k pairs are the k with the largest influence, removed together. The share
for k is the fraction of the full-pool value that this joint removal takes away. The decision bands use these shares:
single-pair if one pair takes 50% or more; few-pair if two or three pairs together take 50% or more; distributed
otherwise.

Unit admission was handled two ways. **Fixed (F, decision):** the full pool's units are kept. **Re-evaluated (R):** the
prereg unit rule is rerun on each smaller pool.

## Reproduction gate: passed (measured)

With no pair removed, the reduced-pool scorer reproduced every stored score to 1e-9 (`run.log`):

- 93 checks on H21b. These were the rank-averaged and top-10 row scores of m23, m40 and both B3 rows (`top10.json`), and
  their per-unit scores (`decomp.json`). They also covered j92's row and per-unit scores and the minus-m23 deltas
  (`rankavg-j92-vs-m23.json`), and m23 minus B3-behaviour.
- 74 checks on H27: the same against `top10.json`, `decomp.json` and `read.json`.
- The layout was as expected: 100 pairs on each pool, 593 and 393 scored routes, and 174 and 126 failing. The
  stripped `pair` equals the stripped `base_id` on every entry. The two H27 copies are byte-identical.

`check.py` recounted everything with plain Python sets: all 18,800 leave-one-out values in `lopo.csv`, every joint
top-k and bottom-k removal, share, band, sign flip and admission change, and both verdicts. It agreed to 1e-9. A
tamper test confirmed that it fails on an altered delta and on an altered top-k pair.

## The verdict quantities: m23 minus B3-behaviour (measured)

| Pool, metric | Full | Top pair, influence | Without top 1 / 2 / 3 | Share 1 / 2 / 3 | Band (F) | Band (R) |
|---|---|---|---|---|---|---|
| H21b, rank-averaged | +0.057 | `f2d-86`, +0.026 | +0.031 / +0.025 / +0.019 | 0.45 / 0.57 / 0.67 | few-pair | few-pair |
| H21b, top-10 | +0.072 | `f2d-86`, +0.034 | +0.038 / +0.027 / +0.016 | 0.47 / 0.63 / 0.79 | few-pair | few-pair |
| H27, rank-averaged | +0.008 | `f2d-32`, +0.016 | −0.007 / −0.002 / −0.008 | 1.87 / 1.18 / 1.91 | single-pair | single-pair |
| H27, top-10 | −0.036 | | | | no lead | no lead |

- On H21b the top 3 pairs are `f2d-86`, `f2d-33` and `f2d-94` on both metrics. They are one failing pair each from
  PedestriansOnRoad, FullyBlocked and RightConstruction, and each failed in its slice under all three seeds.
- **The locked verdict for H21b is few-pair.** V1 and V2 fall in the same band, and the R mode agrees, so it is not
  admission-sensitive. Under R the second pair changes to `f2d-13`. Removing it admits ConstructionPedestrian, and
  `f2d-86` plus `f2d-13` take 80% (rank-averaged) and 91% (top-10) of the lead. The top 3 under R take less (48% and
  45%), because `f2d-11` also changes admission.
- No single pair's removal flips the H21b lead's sign. The pair whose removal helps m23 most is `f2d-85`, the other
  3-seed PedestriansOnRoad pair. Without it the unit has 6 failing routes. m23's 4-route axis then matches 4 of them
  (top-10 0.444 to 0.667), and B3-behaviour's match falls. The lead rises to +0.080 rank-averaged.
- The H27 verdict is "mixed": its two metrics give "single-pair" and "no lead". This is descriptive, as the protocol
  fixed in advance. A lead of +0.008 is reversed by one pair almost by construction.

## m23's score and the PedestriansOnRoad unit (measured)

**Row scores (fixed admission).** On H21b `f2d-86` is the most influential pair for m23 on both metrics. Without it,
m23's rank-averaged score falls from 0.190 to 0.162 (share 0.15), and its top-10 score from 0.238 to 0.200 (0.16).
Removing the top 3 pairs takes 33% and 40%. Every row's own score is "distributed" on both pools. m23's shares are in
the same range as m40's, j92's and B3-behaviour's (top-1 share 0.12 to 0.22 on H21b). B3-infraction is lower (0.06 to
0.08). On H27 `f2d-86` ranks 11th for m23, and m23's top pair carries 7% (rank-averaged) and 12% (top-10).

**PedestriansOnRoad on H21b** has 9 failing slice routes from 4 pairs: `f2d-85` 3, `f2d-86` 3, `f2d-88` 2 and
`f2d-89` 1.

| Row | Top-10 unit score | Without `f2d-86` | Share 1 / 2 | Rank-averaged unit score | Share 1 / 2 |
|---|---|---|---|---|---|
| m23 | 0.444 | 0.167 | 0.63 / 0.83 | 0.325 | 0.65 / 0.88 |
| j92 | 0.444 | 0.167 | 0.63 / 0.83 | 0.176 | 0.49 / 0.65 |
| m40 | 0.333 | 0.037 | 0.89 / 0.89 | 0.138 | 0.73 / 0.73 |
| B3-infraction | 0.267 | 0.185 | 0.31 / 0.55 | 0.218 | 0.30 / 0.54 |
| B3-behaviour | 0.101 | 0.066 | 0.35 / 0.60 | 0.066 | 0.32 / 0.64 |

`f2d-86` is the top pair for every row on this unit. For the three searched rows (m23, j92, m40), one pair carries most
of it. For the two unfitted rows, it carries about a third. That gap is what turns the unit into a lead. It moves
m23's six-unit mean by 0.035 rank-averaged, against 0.004 for B3-behaviour.

The other units are small too, so a single pair moves them a lot for every row. On H21b RightConstruction has 3
failing pairs, and `f2d-94` carries 62% to 70% of every row's score there. On BadParking's top-10, `f2d-9` carries 47%
to 70% for four of the five rows; m40's does not move. CustomObstacles (10 pairs) is "distributed" for every row. The full per-unit
table is in `run.log` and `influence.json`.

## The other contrasts (measured, descriptive)

| Contrast, H21b | Full (RA / T10) | Top pair (RA; T10) | Share 1 (RA / T10) | Band (RA / T10) |
|---|---|---|---|---|
| m23 − m40 | +0.022 / +0.014 | `f2d-86`; `f2d-9` | 0.54 / 1.17 | single-pair / single-pair |
| m23 − j92 | +0.037 / +0.002 | `f2d-86`; `f2d-26` | 0.41 / 1.09 | few-pair / single-pair |
| m23 − B3-infraction | −0.024 / −0.020 | `f2d-86`; `f2d-86` | | no lead / no lead |
| B3-infraction − B3-behaviour (reference) | +0.081 / +0.092 | `f2d-79`; `f2d-26` | 0.08 / 0.06 | distributed / distributed |

- **m23 − m40 and m23 − j92.** These leads are small, and one or two pairs carry or reverse them. Removing `f2d-9`
  reverses m23's top-10 lead over m40. Five different single pairs each reverse its 0.002 top-10 lead over j92.
- **m23 − B3-infraction.** m23 is behind, and `f2d-86` is the pair that keeps the gap small: without it the gap widens
  from −0.024 to −0.048 (rank-averaged). Removing `f2d-85` alone puts m23 ahead on top-10 (+0.019). Removing `f2d-85`
  and `f2d-8` puts it ahead on rank-averaged (+0.008).
- **The reference lead between two unfitted rows** is about the same size as m23's lead over B3-behaviour, and it is
  distributed. Its top 3 pairs take 28% (rank-averaged) and 16% (top-10) of it. Under R it stays distributed.
- **H27.** m23 is behind m40 (−0.010 / −0.004) and B3-infraction (−0.061 / −0.057). Removing `f2d-86` alone puts m23
  ahead of m40 on both metrics. That is the mirror image of H21b. On H27, m40's best PedestriansOnRoad axis is
  `f2d-86`'s two seeds (recorded, `seed-repeat-inflation`), and `f2d-86` carries 88% of m40's top-10 there. m23's best
  match on that unit is only 0.061. The H27 reference lead is distributed on rank-averaged (top-1 share 0.10) and few-pair on top-10.

**Admission changes (R).** On H21b, removing `f2d-11` or `f2d-13` admits ConstructionPedestrian, and no single
removal drops a unit. On H27, seven single removals each drop one unit: `f2d-14` drops ConstructionPedestrian, `f2d-15`
drops ConstructionPermutations, and `f2d-76`, `f2d-79`, `f2d-80` and `f2d-84` each drop Animals. `f2d-86` drops
PedestriansOnRoad, which has 6 failing routes there and needs 5.

## Deviations from the protocol

- **Tie rule, made explicit.** The protocol says ties go to the smaller pair number. The code treats deltas that are
  equal to 12 decimals as ties, so that float noise cannot decide the order. A recount after the run showed this
  changed none of the 376 top-3 or bottom-3 sets (both directions, all quantities).
- **Empty unit list.** The protocol said an empty re-evaluated unit list would be reported as null. The code asserts
  that the list is never empty. The assertion never fired, so nothing was reported as null.

## Limits

- **In-sample.** H21b is the pool m23 was selected on. The search that produced m23 could have kept the axis that
  happens to hold `f2d-86`'s three seeds. These numbers say how concentrated the lead is, not why.
- **Top-k is ranked, not searched.** The top-k sets come from single-pair influences. Shares 2 and 3 are lower bounds
  on what the worst 2 or 3 pairs could do.
- **Axes held fixed.** A method refit without a pair could group the rest differently.
- **Small units.** Four of H21b's six units have 3 to 5 failing pairs, so single-pair leverage on a unit is large for
  every row. The comparison between rows is the readable part, not the size.
- **No intervals and no floor ratios.** Leave-out is a point analysis. The random-group floor was not recomputed, so
  nothing here speaks to ratios. Nothing is corrected for multiplicity.
- **Seed copies and pairs coincide.** `f2d-86` is three seed copies of one scenario. Removing the pair removes all
  three, so this report cannot separate "one scenario" from "three correlated drives" (see
  `results/h21/seed-repeat-inflation/report.md`).

## Files and commands

`protocol.md` (locked, unchanged since bee7d45), `run.py`, `test_run.py`, `influence.json` (gate,
units, failing pairs, every quantity's summary, verdicts), `lopo.csv` (every leave-one-out value), `run.log`,
`check.py`, `check.log`.

```bash
export PATH=/opt/miniconda3/bin:$PATH PYTHONPATH=src
python -m pytest -q results/h21/pair-influence/test_run.py                                  # 11 passed
python results/h21/pair-influence/run.py > results/h21/pair-influence/run.log               # 0.5 s
python results/h21/pair-influence/check.py > results/h21/pair-influence/check.log           # 0.3 s, check passed
python scripts/check_sealed_imports.py
```
