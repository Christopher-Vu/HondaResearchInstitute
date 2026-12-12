# Pair influence: leave-one-pair-out and pair leverage on H21b and H27 (protocol)

**Post hoc, exploratory, descriptive.** Written 2026-12-11 by laptop worker 20261211-175647-21388 and committed before
`run.py` exists and before any leave-out score is computed. This is standing backlog item 4 (robustness). It rescores
stored axes only: nothing is refit, no row is added, and `VARIANTS.md` is unchanged. H27 is read only through axes
that are already scored there; its locked reading stays `no_conclusion` (`results/h27/report.md`). Dev data only;
nothing reads `gaps/sealed/` or any UniAD file.

## Question

`results/h21/small-axis-displacement/report.md`, `results/h21/seed-repeat-inflation/report.md` and
`results/h21/j91/report.md` found that m23's PedestriansOnRoad score on H21b comes from one 4-route axis, and that 3
of those 4 routes are seed copies of one Fail2Drive pair, `f2d-86`. That unit has only 4 failing pairs. So how much of
each row's score, and of m23's lead over its rivals, is carried by the single most influential pair (`f2d-86` or any
other), or by the top 2 or 3 pairs?

## What was seen before this protocol (disclosure)

- The recorded full-pool numbers in `results/h21/top10-secondary/top10.json`, `results/h27/read.json`,
  `results/h21/h27-unit-decomp/decomp.json` (per-unit scores and the best axis's pairs) and
  `results/h21/j91/rankavg-j92-vs-m23.json`, and the reports listed under Question.
- While inspecting layout (step 1, no scoring): both pools hold 100 pair keys, `f2d-0` to `f2d-99`. H21b's manifest
  has 600 entries and 300 raw `pair` values, 200 of them carrying a `-sNN` seed suffix; after stripping, 100 pairs.
  593 routes have an outcome: 94 pairs have 6 routes, 5 have 5 and 1 has 4. H27's manifest has 400 entries, no
  suffix on `pair`, and the seed on `base_id`; 393 routes have an outcome: 94 pairs have 4, 5 have 3 and 1 has 2. On
  both pools the stripped `pair` equals the stripped `base_id` for every entry. `results/savio/f2d-h27/res/` and
  `results/h27/` hold byte-identical `manifest.json` and `routes.jsonl`.
- No leave-out score, delta or share had been computed.

## Inputs and row sets (fixed)

| Pool | Routes | Rows and axes |
|---|---|---|
| H21b, SimLingo seeds 24-26 | `results/h21/h21b/manifest.json`, `routes.jsonl` (593 scored, 174 failing) | m23, m40, B3_behaviour, B3_infraction: `results/h21/h21b/axes/{m23,m40,b3_behaviour,b3_infraction}.json`; j92: `results/h21/j91/axes/j92.json` |
| H27, SimLingo seeds 27-28 | `results/savio/f2d-h27/res/manifest.json`, `routes.jsonl` (393 scored, 126 failing) | m23, m40, B3_behaviour, B3_infraction: `results/h27/axes/{m23,m40,b3_behaviour,b3_infraction}.json` |

j92 has no H27 axes, and building them would be a refit, so it is H21b only. A scored route is a manifest entry whose
`routes.jsonl` record carries `success` (`score_views.load_model`).

**Pair key.** The manifest `pair` with any trailing `-sNN` removed (prereg A1, `score_views.pair_key`). Removing a
pair removes every scored route with that key: slice and twin, every seed.

**Units.** Each pool's prereg primary set: `units_rule` admitted minus Wall, computed on the full pool. H21b has 6
(Animals, BadParking, CustomObstacles, FullyBlocked, PedestriansOnRoad, RightConstruction); H27 has 7 (Animals,
BadParking, ConstructionPedestrian, ConstructionPermutations, CustomObstacles, FullyBlocked, PedestriansOnRoad).

## Scoring a reduced pool

`score(full \ S)` for a set of pairs S is the unchanged `score_views` scorer run on the pool without S's routes:

1. The scored pool is the full pool's scored routes whose pair key is not in S.
2. Each stored axis is restricted to routes in that pool, then the first 10 distinct axes are kept
   (`score_views.first_distinct`). So a removal that empties an axis or makes it equal to an earlier one follows the
   scorer's existing rule: an exact repeat is dropped and later stored axes move up.
3. Each unit's failing set is its failing slice routes in that pool (`Model.failing_slice`).
4. `score_views.run_unit_scores` with every route weight 1 (the same arithmetic as `pooled_row`'s draw 0) gives each
   unit's rank-averaged best match (RA) and top-10 best match (T10). A row's RA and T10 are the plain means over the
   unit list. `jaccard(empty, empty) = 0`, so a unit with no failing route left scores 0 for every row.

**Unit admission, two modes.**

- **Fixed (F, the decision mode).** The unit list is the full-pool primary set, whatever S is.
- **Re-evaluated (R).** `units_rule` is rerun on the reduced pool, and the unit list is its admitted set minus Wall.
  A removal can drop a unit (fewer than 5 failing slice routes, or the 1.5x slice-over-twin test fails) or admit a
  new one (the test can pass once a pair's twins are gone). Removing a pair with no failing route can change
  admission through the slice and twin counts. If the list is empty, the score is undefined and reported as null.
  Per-unit scores do not depend on admission, so R reports row scores and contrasts only. Every pair whose removal
  changes the admitted list is reported with the change.

## Quantities

Per pool and admission mode (per-unit quantities in F only):

- **Row scores:** RA and T10 for every row.
- **Per-unit scores:** RA and T10 for every row on every full-pool primary unit.
- **Contrasts:** m23 minus each rival, RA and T10. Rivals: m40, B3_behaviour, B3_infraction, and j92 on H21b.
- **Reference contrast (descriptive):** B3_infraction minus B3_behaviour, RA and T10. It is a lead between two
  unfitted rows, as a yardstick for how concentrated a lead is when no search selected it.

## Influence

- **Leave one pair out.** For every one of the 100 pairs p and every quantity Q:
  `delta_p = Q(full) - Q(full \ {p})`. A positive delta means p holds Q up: removing p lowers it. Under F, a pair
  with no failing route has delta exactly 0.
- **Top-k pairs.** For each quantity and mode, pairs are ordered by delta_p, largest first; ties go to the smaller
  pair number N in `f2d-N`. The top-k set is the first k, for k = 1, 2, 3. `Q_-k = Q(full \ top-k)` is scored by
  removing the k pairs together, not by summing their deltas.
- **Share carried.** When Q(full) > 0: `share_k = (Q(full) - Q_-k) / Q(full)`. A share above 1 means the removal
  reverses a lead. When Q(full) <= 0 the share is undefined.
- **Contrasts, both directions.** For each contrast, also the bottom-k set (most negative delta first, ties to the
  smaller N) and its joint removal, which shows how far removing pairs can raise the contrast. For a contrast that is
  negative on the full pool, this is the direction that could put m23 ahead.
- **Sign flips.** For each contrast, the number of single pairs whose removal changes its sign: Q(full) > 0 and
  Q(full \ {p}) <= 0, or Q(full) < 0 and Q(full \ {p}) >= 0. The same test is applied to each joint top-k and bottom-k
  removal.
- **Described per quantity:** the most influential pair and its delta, whether it is `f2d-86`, the number of pairs
  with a nonzero delta, and c1 = the top delta divided by the sum of positive deltas (descriptive only).

## Reproduction gate (before anything is written)

`run.py` asserts each of these and writes nothing if one fails. Numeric checks are to 1e-9.

1. **Layout.** On both pools, the stripped manifest `pair` equals the stripped `base_id` for every entry; every key
   matches `f2d-N`; there are 100 pairs; scored and failing routes are 593 and 174 (H21b) and 393 and 126 (H27). The
   two H27 copies (`results/savio/f2d-h27/res/` and `results/h27/`) are byte-identical.
2. **Units.** H21b's primary list equals `top10.json` (h21b); H27's equals `top10.json` (h27) and `read.json`
   `primary_units`.
3. **Full-pool scores**, computed by the reduced-pool path with S empty:
   - RA and T10 of m23, m40, B3_behaviour and B3_infraction equal `top10.json` on both pools; on H27, RA and T10 also
     equal `read.json`;
   - per-unit RA and T10 of those four rows equal `decomp.json` on both pools;
   - j92's RA, T10 and per-unit RA, and the per-unit RA of m23, B3_behaviour and B3_infraction, equal
     `rankavg-j92-vs-m23.json` (primary set);
   - m23 minus B3_behaviour (RA and T10, point) equals `top10.json` on both pools; j92, B3_behaviour and
     B3_infraction minus m23 (RA, point) equal `rankavg-j92-vs-m23.json`.

`check.py` then recounts, with plain Python sets and without importing `run.py` or `score_views`, the full-pool
scores, every leave-one-pair-out value in both modes, every joint top-k and bottom-k removal, every share, band and
verdict. It must agree with `run.py`'s outputs to 1e-9.

## Decision rule (locked before any number)

**Verdict quantities**, on each pool, fixed admission: V1 = m23 minus B3_behaviour, RA (the prereg's primary metric
and primary rival); V2 = the same, T10.

**Band** of a quantity with Q(full) > 0, from its shares:

- **single-pair:** share_1 >= 0.50 (removing one pair takes away half of it or more);
- **few-pair:** share_1 < 0.50 and max(share_2, share_3) >= 0.50;
- **distributed:** max(share_1, share_2, share_3) < 0.50.

A quantity with Q(full) <= 0 is "no lead".

**Pool verdict.** If V1 and V2 fall in the same band, the verdict is that band ("m23's lead over B3_behaviour is
carried by a single pair", "by two or three pairs", or "is distributed"). Otherwise it is "mixed", and the report
names which metric gave which band. If the same rule under re-evaluated admission gives a different band for V1 or
V2, the verdict is tagged "admission-sensitive" and the report says how.

**Scope.** The H21b verdict answers the question. The H27 verdict is descriptive: H27's full-pool V1 is small (+0.008,
recorded), and a small lead is carried by few pairs almost by construction. Bands for every other quantity (row
scores, per-unit scores, other contrasts, the reference contrast) are descriptive labels and do not enter the
verdict. No interval is computed; nothing is corrected for multiplicity.

**Findings.** Only a clear H21b verdict (not "mixed") is added to `research/findings.md`, as one source-tagged bullet
that carries the "admission-sensitive" tag if it applies.

## Outputs

`run.py`, `test_run.py` (the reduced-pool scorer, admission modes, top-k order and ties, shares and bands, on
synthetic data), `influence.json` (gate, units, admission changes, per-quantity summaries, verdicts), `lopo.csv`
(every delta: pool, mode, quantity, pair, full, without, delta), `run.log`, `check.py`, `check.log`, `report.md`
(answer first, numbers marked measured, limits).

## Limits known in advance

- H21b is the pool m23 was selected on, and 291 tries have read it (`VARIANTS.md`, after j99), so every H21b number
  is in-sample.
- Top-k sets come from ranking single-pair deltas. They are not the worst k-set found by search over all subsets, so
  share_2 and share_3 are lower bounds on what the worst 2 or 3 pairs could do.
- Leave-out holds the stored axes fixed. A method refit without the pair could group differently.
- The units are small (PedestriansOnRoad has 9 failing slice routes from 4 pairs on H21b), so per-unit leverage is
  large for every row by construction; the row comparison, not the size, is the readable part.
- No floor ratios: the random-group floor is not recomputed under leave-out, so nothing here speaks to ratios.
