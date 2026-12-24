# D47: what inside CustomObstacles carries H28's caption share? (protocol)

**Post hoc, descriptive.** Written 2026-12-24 PT, after H28's locked read, its check, its second round, code audit r37 and D46
were known, and before any D47 code or number exists. Standing backlog item 4. It is a rescore of stored groups, not a try: no
method is chosen, tuned or ranked, and the `VARIANTS.md` count does not change. **It cannot change H28's locked `not_shown`**
(protocol 7c8b2b77, result 6bbb8252), any locked secondary reading, D46's readings, any stored group or any bar. Dev data only;
nothing reads `gaps/sealed/` or any UniAD file. H28's and D46's files are not edited.

## Why

D46 (`results/h21/d46-h28-seeds-units/report.md`, protocol 5d733478) found that one unit, CustomObstacles, carries the caption
row's lead over B3-behaviour on all three fresh pools: on seeds 27 to 31 its share is +0.027 of the lead's +0.021, and the lead
is -0.010 without it. D47 asks what inside that unit carries the share: which groups, at which rank, from which pairs of routes,
whether the tie order of equal-size caption groups matters to it, and whether round 2's descriptions put the work in the same
groups.

## Already known (read before this was written)

- D46's report and `results.json`: each unit's share, point and interval, on P5, P3 and P2 in round 1 (CustomObstacles +0.027
  [0.008, 0.053], +0.033 [0.006, 0.071], +0.046 [0.015, 0.077]; caption on the unit 0.352, 0.333, 0.389; B3-behaviour 0.163,
  0.167, 0.158), the lead without each unit, and CustomObstacles' failing slice routes per seed on P5 (9, 9, 9, 10, 7; 44 routes
  from 10 pairs).
- `results/h28/report.md`: which run-0 groups hold the PedestriansOnRoad and Animals failures, and their ranks.
- Code audit r37 (`results/h21/code-audit-20261224-r37.md`, `score.json`): with equal-size caption groups put in reverse name
  order the leads are +0.016 [-0.029, 0.059], +0.047 [-0.065, 0.117] and +0.045 [0.005, 0.097]; 26 of 36 runs have a tie. Only
  leads were computed there, not unit shares.
- While reading file formats for this protocol I printed the names and sizes of round 1's ten groups in each of the six P5 runs
  (`results/h28/axes-s27-31.json`) and of B3-behaviour's ten P5 axes. No Jaccard, overlap with any unit, rank-averaged score or
  pair was computed or seen.
- **Not known:** which group matches CustomObstacles in any run, at which rank, how the unit's score splits over groups, how the
  share moves pair by pair, the share under the reverse tie order, and anything per unit in round 2 beyond the leads in
  `round2/read-*.json` (which hold the lead without each unit; they were not opened for this protocol).

## Pools, groups and rows

The same three locked pools as D46, with the same inputs and the same loading (D46's `run.py` and H28's `read.py` are imported,
not rewritten):

| Name | Routes | B3-behaviour groups | Caption groups, round 1 | Round 2 | Units |
|---|---|---|---|---|---|
| P5 | `results/savio/f2d-h27/res-s27-31all` | `results/savio/f2d-h27/axes-s27-31all` | `results/h28/axes-s27-31.json` | `results/h28/round2/axes-s27-31.json` | 7, from `read-s27-31.json` |
| P3 | `results/savio/f2d-h27/res3` | `results/h27/axes3` | `results/h28/axes-s27-29.json` | `round2/axes-s27-29.json` | 5, from `read-s27-29.json` |
| P2 | `results/savio/f2d-h27/res-s30-31` | `results/savio/f2d-h27/axes-s30-31` | `results/h28/axes-s30-31.json` | `round2/axes-s30-31.json` | 5, from `read-s30-31.json` |

Rows: the caption row (median over its 6 grouping runs in every draw, as locked) and B3-behaviour (one run). Round 1 is the locked
set of descriptions and is the primary column; round 2 is Question 4. Failing routes without frames are dropped (none are). Groups
and units stay as on the named pool; nothing is refit or readmitted.

**Draws.** Intervals use H27's pool draws: 2,000 draws, seed 0, resampling Fail2Drive pairs with any `-sNN` suffix stripped
(prereg A1), 95% percentile ends, as in D46. A pool with pairs removed (Question 2) gets its own 2,000 draws, seed 0, over the
pairs that remain. Everything in Questions 1 and the subset search of Question 2 is at the point (draw 0, every pair once) and has
no Monte Carlo error.

**The share** is D46's: c_u = (caption's score on unit u in the median run, or the mean of the two middle runs by their mean over
units when there are 6 runs, minus B3-behaviour's score on u) / number of units, per draw. The shares add up to the lead in every
draw. D46's `shares` and `median_run_unit_scores` compute it.

**Credit.** A row's rank-averaged score on a unit is (1/10) times the sum over k = 1..10 of the best Jaccard among the first k
distinct groups (a run with fewer than 10 keeps its best). At each k the best is held by the earliest group that reaches it. A
group's *credit* on the unit is its Jaccard times the number of k at which it holds the best, divided by 10. The credits of a run
add up to its score on the unit exactly. A group with credit 0 never holds the best.

## Questions

1. **Groups inside CustomObstacles** (point, round 1, each pool). For B3-behaviour and for each of the 6 caption runs: the run's
   score on CustomObstacles; every group with credit above 0, with its rank, size, Jaccard with the unit's failing slice routes,
   credit, and how many of its routes are the unit's failing routes, other units' failing slice routes, and other routes; the
   *best-match group* (highest Jaccard among the first 10 distinct groups; earliest on ties); the *lead group* (largest credit;
   earliest on ties). The two caption runs in the middle at the point are named. The share is then split into (a) the credit of
   each group in those two runs (halved, divided by the units) minus each B3-behaviour axis's credit (divided by the units); and
   (b) a *match part* = (mean over the two middle runs of the best Jaccard, minus B3-behaviour's best Jaccard) / units, and an
   *order part* = share minus match part, which is what the caption row gains or loses by where its best group sits against
   B3-behaviour's.
2. **Pairs inside CustomObstacles** (round 1, each pool). The unit's pairs are the pairs (suffix stripped) with at least one
   failing CustomObstacles slice route in the pool. Removing a pair gives all its routes, in every seed, weight 0, as a draw that
   misses the pair; groups and units stay fixed. (a) For each pair alone: the unit's failing routes from it, the share's and the
   lead's points without it and their changes, and the lead's interval and word on the pool rebuilt without it. The *largest
   drop* and *largest lift* are named for the share and for the lead. (b) The *minimum count* k*: the smallest number of the unit's
   pairs whose joint removal makes the share's point at or below 0, found by trying every subset of the unit's pairs; with it, how
   many subsets of that size do so, and the range of the lead's point over them. Removing all the unit's pairs gives a share of 0
   by the scorer's rule (a unit with no failing route scores 0 for both rows), so k* always exists. (c) A greedy path as a second
   description: remove, one at a time, the pair whose removal lowers the share's point most (ties: first pair key in sorted
   order), until the share's point is at or below 0.
3. **Reverse tie order** (round 1, each pool). The caption groups are put in the order of r37's `flip_ties` (largest first,
   equal sizes in reverse name order; the groups are unchanged). Reported: CustomObstacles' share, point and interval, its change
   from the locked share, the lead and its word, and for each run whether its lead group on the unit changes rank.
4. **Round 2** (each pool). Questions 1, 2 and 3 again with round 2's groups (B3-behaviour is the same row). Then two fixed
   statements per pool, each reported as holds or does not hold:
   - *R1, CustomObstacles carries the round 2 lead too:* its removal lowers round 2's lead more than any other unit's removal
     does, and lowers it.
   - *R2, the same groups do the work:* over all 36 pairs of a round 1 run and a round 2 run, the median Jaccard between the two
     runs' lead groups on CustomObstacles (as route sets) is at least 0.5.

## Gate

The run stops, and nothing is reported, unless:

- G1: CustomObstacles' share, point and both interval ends, equals D46's `results.json` on P5, P3 and P2 within 1e-12;
- G2: for every run and for B3-behaviour, the credits add up to the scorer's own point score on the unit within 1e-12, and the
  mean of the two middle caption runs equals D46's `caption_on_unit` within 1e-12;
- G3: in Question 2 the row with nothing removed gives the share's point and `read-*.json`'s lead within 1e-12, and each
  single-pair removal gives the same share and lead points by weight 0 as on the rebuilt pool, within 1e-12;
- G4: the reverse-tie leads equal r37's `score.json` (`r1_ties_reversed`, stored to 6 decimals) within 1e-6;
- G5: round 2's leads equal `round2/read-*.json` within 1e-9, and its leads without each unit equal the same files within 1e-9.

## How each outcome is described (fixed now)

- **Interval words**, as in D46: *above 0*, *below 0*, *includes 0*. A ruler, not a test; no correction across the many intervals.
- **Question 1.** The lead group of each middle run and B3-behaviour's lead axis are named with rank, size and Jaccard. The share
  is described as *from a better match* if its match part is at least its order part, else *from an earlier match*; if the
  share's point is at or below 0 neither word applies. Statement *T1, one caption group per run:* in each of the two middle runs
  the lead group's credit is at least half the run's score on the unit (holds or does not hold).
- **Question 2.** The largest drop and lift are named with their pair and the unit's failing routes from it. A change of the
  lead's interval word is named. k* is described as *one or two pairs* if k* is at most 2, *spread over the unit's pairs* if k* is
  at least half the unit's pairs (rounded up), else *a few pairs*.
- **Question 3.** The change in the share's point and any change of its word or the lead's word are named, and the runs whose
  lead group changes rank.
- **Question 4.** R1 and R2 per pool, and every Question 1 to 3 number beside round 1's.

Group names are the grouper's own words and may name scene content; they are reported as written. The composition counts in
Question 1 use the manifest's unit labels, as the scorer does; no method step reads them. All rows, pools and questions are
reported whatever they show.

## What this cannot show

- Credit, a pair's removal or a tie order describes arithmetic on fixed groups. It does not say why a group matches a unit or
  why the describer wrote what it did, and every group was fit on the routes it scores.
- Removing a pair is not a valid score of the caption row; it shows dependence and nothing else. The subset search looks at every
  subset, so k* is a minimum over many tries and reads small by construction.
- The pools overlap and share the same 100 pairs, so the three pools are not independent results.
- The test pools and the other models are not covered: their caption groups are not on this laptop.

## Cost and files

Laptop CPU only, estimated under 5 minutes (cap 40). Code `results/h21/d47-customobstacles-share/run.py`, output `results.json`,
report `report.md`, test `test_run.py` for the credit helper.
