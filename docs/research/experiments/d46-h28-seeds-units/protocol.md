# D46: does H28's caption lead rest on some seeds or on one unit? (protocol)

**Post hoc, descriptive.** Written 2026-12-24 05:30 PT, after H28's locked read, its check and its second round were known, and
before any D46 code or number exists. Standing backlog item 4. It is a rescore of stored groups, not a try: no method is chosen,
tuned or ranked, and the `VARIANTS.md` count does not change. **It cannot change H28's locked `not_shown`** (protocol 7c8b2b77,
result 6bbb8252), any locked secondary reading, any stored group or any bar. Dev data only; nothing reads `gaps/sealed/` or any
UniAD file. H28's files are not edited.

## Why

H28's primary pool (seeds 27 to 31) reads `not_shown`; of its two secondary pools, seeds 30 + 31 read `replicates` and seeds 27 to
29 do not. Nobody has measured how the lead moves seed by seed, or how it splits over units. Concern 320 asks if the caption level
rests on PedestriansOnRoad, as m23's does (D45); here that is asked of every unit, on the three fresh pools whose groups are local.

## Already known (read before this was written)

- `results/h28/read-*.json`: caption minus B3-behaviour is +0.021 [-0.027, 0.062] on 27 to 31 (963 routes, 7 units), +0.051
  [-0.061, 0.121] on 27 to 29 (589 routes, 5 units) and +0.056 [0.013, 0.111] on 30 + 31 (374 routes, 5 units). So the two
  secondary points are close; their intervals differ in width. The files also hold the lead with each unit left out, and each
  row's per-unit medians, which were printed and seen while this protocol was written.
- `results/h28/report.md`, `check.md`, round 2 (`round2/read-*.json`), the order-free scores, and D45 (m23 only).
- **Not known:** any per-seed or leave-one-seed-out lead, an additive split of the lead over units with intervals, the caption
  row's ratio to the random floor without each unit, and the lead on 27 to 29 or 30 + 31 with the five-seed groups.

## Pools, groups and rows

| Name | Routes | B3-behaviour groups | Caption groups (round 1; round 2 in `results/h28/round2/`) | Units |
|---|---|---|---|---|
| P5 | `results/savio/f2d-h27/res-s27-31all` | `results/savio/f2d-h27/axes-s27-31all` | `results/h28/axes-s27-31.json` | 7, from `read-s27-31.json` |
| P3 | `results/savio/f2d-h27/res3` | `results/h27/axes3` | `results/h28/axes-s27-29.json` | 5, from `read-s27-29.json` |
| P2 | `results/savio/f2d-h27/res-s30-31` | `results/savio/f2d-h27/axes-s30-31` | `results/h28/axes-s30-31.json` | 5, from `read-s30-31.json` |

Rows: the caption row (median over its 6 grouping runs in every draw, as locked) and B3-behaviour. Round 1 is the locked set of
descriptions and is the primary column everywhere. Round 2 is a second column in Questions 1 and 2 only.

**Shared rules, all unchanged from H28's `read.py`, whose functions are imported, not rewritten.** Failing routes without frames
(`results/h28/mapping.json`) are dropped. A *subset* of a pool is its routes whose manifest `seed` is in the subset. Groups and
units stay as on the named pool; nothing is refit or readmitted. A unit with no failing slice route in a subset scores 0 for both
rows there, as the scorer already does. Intervals: 2,000 draws, seed 0, resampling Fail2Drive pairs with any `-sNN` suffix
stripped (prereg A1, `score_views.pair_key`), so a drawn pair brings all its seeds' routes; 95% percentile ends. Random floor:
`method_free_floor`, 2,000 draws, seed 0, on the units in use.

## Questions

1. **Leave one seed out.** P5 without each of seeds 27 to 31, P3 without each of 27 to 29, and P2 without each of 30 and 31.
   For each: the lead, its interval, and its change from the pool's own lead.
2. **Single seeds.** Each of seeds 27 to 31 alone with P5's groups and units; each of 27 to 29 alone with P3's (P2's single seeds
   are Question 1's P2 rows). Also each unit's failing slice routes per seed.
3. **Units.** On P5, P3 and P2: (a) each unit's share of the lead, c_u = (caption's score on u in the median run, or the mean of
   the two middle runs for 6 runs, minus B3-behaviour's score on u) / units, per draw, so the shares add up to the lead exactly in
   every draw; point and interval of each share. (b) The lead with each unit left out (`read.py`'s own computation). (c) The
   caption and B3-behaviour ratios to the random floor with all units and with each unit left out, the floor recomputed on the
   units that remain, as in D45.
4. **Which seeds do the work.** For 27 to 29 and for 30 + 31, a ladder of three readings: (a) own groups and own units (the
   locked secondary read), (b) P5's groups with own units, (c) P5's groups with P5's units (P5 restricted to those seeds).

## Gate

The run stops, and nothing is reported, unless: the lead, its interval, every leave-one-unit-out lead and both ratios with all
units equal `read-*.json` within 1e-9 on all three pools; P5's round 2 lead equals `round2/read-s27-31.json` within 1e-9; the
split's shares add up to the scorer's lead in every draw within 1e-10.

## How each outcome is described (fixed now)

- **Interval words**, for any lead: *above 0* (lower end above 0), *below 0* (upper end below 0), *includes 0*. A ruler, not a test;
  no correction is made across the many intervals.
- **Question 1:** the seed whose removal raises the lead most is the *largest lift*; the one that lowers it most, the *largest
  drop*. A change of interval word is named.
- **Question 2:** each seed's point, interval and word, seeds ranked by point.
- **Question 3:** a unit is *for captions* if its share's interval is above 0, *against* if below 0, else *neither*. The *carrier*
  is the unit whose removal lowers the lead most, if any removal lowers it. For the level, D45's words: the caption ratio's carrier,
  and whether the ratio without it is at or above 1.7, at or below 1.2, or between (H27's bars as a ruler).
- **Question 4:** three fixed statements, each reported as holds or does not hold.
  - *S1, seed 29 pulls down the three-seed lead:* on P3, dropping seed 29 raises the lead more than dropping 27 or 28, and seed 29
    has the lowest single-seed lead of the three under P3's groups.
  - *S2, seeds 30 and 31 carry the five-seed lead:* on P5, dropping 30 and dropping 31 each lower the lead, and they are the two
    largest drops.
  - *S3, seed 29 pulls down the five-seed lead:* on P5, dropping seed 29 raises the lead more than dropping any other seed.

  For the ladder, the step ((a) to (b): groups; (b) to (c): units) with the larger change in the lead is named. Each statement
  describes arithmetic on fixed groups. It does not say why a seed or unit scores as it does: the seeds also differ in GPU type and
  in lost routes (seed 30 lost 8, seed 31 lost 18), and the groups were fit on the routes they score.

All rows, pools and questions are reported whatever they show.

## What this cannot show

- Leaving a seed or a unit out is not a valid score of the caption row; it shows dependence and nothing else.
- The pools overlap and share the same 100 pairs, so the five leave-one-seed-out readings are not five independent results.
- A single seed has about 190 routes and few failures per unit, so its intervals are wide.
- The test pools and the other models are not covered: their caption groups are not on this laptop.

## Cost and files

Laptop CPU only, estimated under 10 minutes (cap 40). Code `results/h21/d46-h28-seeds-units/run.py`, output `results.json`,
report `report.md`, test `test_run.py` for the share helper.
