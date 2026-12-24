# D45: how far does each SimLingo level rest on one unit? (protocol)

**Post hoc, descriptive.** Written 2026-12-24 PT, in mock-paper review round 49, before `run.py` exists. It changes no locked
result, no stored group and no method. H27 stays `no_conclusion` and H27b stays `high`.

**Why.** The paper says that one unit, PedestriansOnRoad, carries H27b's 2.18. It prints m23's ratio on a dozen other SimLingo
pools and does not say what that unit does there.

**Already known** (committed, read before this was written). m23 with all units, then without PedestriansOnRoad: dev pool, three
seeds, 2.11 and 1.78; seeds 27 to 29, 2.78 and 1.50 (`h27-three-seed-unit-decomp`); 27 + 28, 1.27 and 1.36; 30 + 31, 2.18 and
1.21; 27 + 31, 1.51 and 1.03; 28 + 30, 2.51 and 1.08; four seeds, 2.84 and 1.58; five seeds, 3.15 and 1.88
(`h27b-check-20261224`). **Not known:** the three two-seed dev pools, 27 + 29, 28 + 29, the two pools scored with the five-seed
groups, and SimLingo's test pool.

**Part A, pools whose groups are on this laptop.** The 13 pools above. Rows: m23, m40, B3-infraction, B3-behaviour. Groups:
the stored ones; for 27 + 29 and 28 + 29, which have none stored, the refit of `h27-seed-pairs/run.py` (`build`), unchanged.
For each pool, row and primary unit: the ratio with that unit left out, with the floor recomputed on the units that remain
(2,000 draws, seed 0, `method_free_floor`). Also each row's score on each unit, and the unit's failing routes and distinct pairs.

**Part B, the test pool.** m23's groups there are not on this laptop, so its ratio without the unit cannot be computed. Bounds
only, from recorded values: the row's score 0.150 on seven units (`docs/research/comparison-table.md`); its best top-10
match on PedestriansOnRoad, 0.59 (13 of 22 routes), first reached at group 2 or 3 (`VARIANTS.md`, batch 4 and slot
check). So its rank-averaged score on that unit lies between 0.8 x 13/22 and 13/22. The floor without the unit comes from the
stored routes. m40 has the same recorded match, so the same bounds hold with its 0.154.

**Gate.** Every ratio with all units must equal the committed one within 0.002 (`read*.json`, `in-sample-reference.json`,
`h27-seed-pairs/results.json`, `h27b/results.json`); otherwise the run stops.

**Readings**, for m23 on each pool of Part A:
- *Carrier:* leaving out PedestriansOnRoad lowers the ratio, and by more than leaving out any other unit does.
- *Level without it:* at or above 1.7, at or below 1.2, or between. These are H27's bars used as a ruler; no test is made.
- *Even or not:* the text about H27b alone is fair only if PedestriansOnRoad is not the carrier on the other pools that read 1.7
  or more. If it is the carrier on most of them, the paper must say so for all pools at once.

All pools and rows are reported whatever they show. No interval is computed. Leaving a unit out is not a valid score: it shows
dependence on the unit and nothing else.
