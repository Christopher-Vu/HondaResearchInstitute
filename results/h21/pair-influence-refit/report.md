# Pair influence with refitting, and seed-copy drops, on H21b and H27 (report)

**Answer (a), H21b, locked rule: "persists".** When m23 is refit from the activations without `f2d-86`, it does not
rebuild a PedestriansOnRoad axis. The pair's removal costs m23's lead over B3-behaviour at least as much as it did
with the stored axes held fixed. The retention, refit loss over fixed loss, is 1.09 on the rank-averaged lead and 1.36 on
the top-10 lead. After refitting, `f2d-86` carries 49% and 65% of the lead, against 45% and 47% with fixed axes. Refit
m23's best PedestriansOnRoad axis without the pair is a 38-route axis with a top-10 match of 0.073, against 0.444 on
the full pool. All of this is measured.

**But both labels are tagged "within refit noise", and the lead itself does not survive refitting.** Refitting
regroups the routes even when the removed pair has no failing route. Over the 41 such pairs on H21b, the largest
change in the lead is 0.064 (rank-averaged) and 0.097 (top-10) (measured). Both are larger than `f2d-86`'s own effect
(0.028, 0.047) and larger than the whole lead (0.057, 0.072). Most of this movement comes from B3-behaviour
regrouping, not from m23. By refit influence, `f2d-86` ranks only 37th and 42nd of the 100 pairs. Removing one pair
and refitting reverses the lead's sign for 5 pairs (rank-averaged) and 36 pairs (top-10). With fixed axes, no single
removal reversed it. Removing the fixed-axis top 3 pairs together and refitting also reverses it (to −0.014 and
−0.074).

**Answer (b), H21b: no single seed's rollout carries the leverage.** Dropping the seed-24, seed-25 or seed-26 copy of
`f2d-86` gives the same result for every seed, in both modes (measured). With fixed axes the reading is "copies
together": one copy takes 25% (rank-averaged) or 23% (top-10) of what all three take, and two copies take 58% or 55%.
With refit axes the reading is "mixed": one copy takes 68% on rank-averaged ("any single copy") but −1% on top-10
("copies together"). On top-10, two copies take 86%.

**H27 (descriptive).** `f2d-86` does not hold up m23's lead on H27 (fixed change −0.001 and −0.006), so the label is
"no fixed leverage". Refitting there is noisier still: the noise yardstick is 0.069 and 0.091 against a lead of +0.008
(rank-averaged; top-10 has no lead).

This analysis is post hoc, exploratory and descriptive (standing backlog item 4). The protocol, with the decision
rule, was committed before any code or reduced-pool number (`protocol.md`, 0cc98d8). The code and outputs are in
0b383f0, the tests in 3dae609, and the independent check in fcbd855. Only the already-frozen rows m23, m40,
B3-behaviour and B3-infraction were refit, by their frozen recipes. No row was added or selected, and `VARIANTS.md` is
unchanged. H27 was read only through these rows; its locked reading stays `no_conclusion`. Nothing read `gaps/sealed/`
or UniAD data. H21b is the pool m23 was selected on (291 tries had read it), so every H21b number is in-sample.
Numbers are **measured** by `run.py` and recounted by `check.py` unless marked "recorded" or "post-run".

## How it was measured

A **pair** is a Fail2Drive scenario (the manifest `pair` with any `-sNN` seed suffix removed). On H21b each pair has
one slice route and one twin route per seed, for seeds 24, 25 and 26. Each of the 100 pairs was removed in turn, and
the pool was scored two ways:

- **Fixed:** the stored axes are restricted to the remaining routes, as in `results/h21/pair-influence/` (the earlier
  study).
- **Refit:** every row is rebuilt from the cache rows of the remaining routes by its frozen recipe. m23 is two sources
  pooled round-robin: layer-8 window activations (PCA to 32 dimensions) and layer-8 route activations (32). m40 uses
  layer-8 window activations (64) and layer-20 route activations (32). Each source standardises the activations over
  the pool's routes, fits PCA on them, and Ward-clusters the failing routes. B3-behaviour clusters speed and
  infraction features. B3-infraction groups failing routes by infraction type.

A pair's **influence** on a quantity is its full-pool value minus its value without the pair, so positive means the
pair holds the quantity up. The **retention** r is the refit influence divided by the fixed influence. The locked
labels are: persists if r ≥ 0.75, attenuated if 0.25 ≤ r < 0.75, and rebuilt if r < 0.25. The **noise yardstick** is
the largest absolute refit influence among pairs with no failing route. Such a pair moves no fixed score at all, so
anything it moves under refit is clustering instability. A label is tagged "within refit noise" when the refit
influence is no larger than this yardstick. Units are held at the full pool's admitted set (H21b: Animals, BadParking,
CustomObstacles, FullyBlocked, PedestriansOnRoad, RightConstruction).

## Reproduction gate: passed (measured)

- **Layout:** 100 pairs on each pool; 593 and 174 scored and failing routes on H21b, and 393 and 126 on H27. The cache
  ids and outcomes equal `routes.jsonl`. Every H21b route's seed from the `pair` suffix equals the manifest `seed`
  field and the id prefix. `f2d-86` has one slice and one twin per seed, and its three seed copies together are
  exactly the pair.
- **Axes:** refit on the full pool, all four sources, m23, m40 and both B3 rows equal the stored files axis by axis, in
  order, on both pools (8 of 8 each).
- **Scores:** the full-pool refit and fixed scores agree with each other and with `top10.json`, `decomp.json` and, on
  H27, `read.json` to 1e-9 (130 checks on H21b, 146 on H27).
- **Fixed mode** reproduces all 13,600 matching leave-one-out values in the earlier study's `lopo.csv`.

`check.py` imports nothing from `run.py`, `score_views`, `cache_methods`, `b3_behaviour` or `pool_axes`. It rebuilt
the four rows from the caches with numpy, scikit-learn and scipy. Its axes matched the stored files. It then recounted
every value in `lopo.csv` (27,200) and `seeds.csv` (1,344), and every top-k removal, share, band, sign flip, noise
yardstick, retention, label, mechanism value and verdict. It agreed to 1e-9. A tamper test altered one csv delta, one
label and one seed share; the check failed on all three.

## (a) Refit leverage on H21b (measured)

| Lead of m23 over B3-behaviour | Rank-averaged | Top-10 |
|---|---|---|
| Full pool | +0.057 | +0.072 |
| `f2d-86` influence, fixed / refit | +0.026 / +0.028 | +0.034 / +0.047 |
| Retention r, label | 1.09, persists (within noise) | 1.36, persists (within noise) |
| `f2d-86` rank by influence, fixed / refit | 1 / 37 | 1 / 42 |
| Noise yardstick (41 pairs with no failing route) | 0.064 | 0.097 |
| Fixed top 3 (`f2d-86`, `f2d-33`, `f2d-94`) refit together, lead without them | −0.014 | −0.074 |
| Refit top pair, its share of the lead | `f2d-92`, 1.12 | `f2d-19`, 1.40 |
| Single refit removals that reverse the lead (fixed: 0) | 5 | 36 |
| Band, fixed / refit | few-pair / single-pair | few-pair / single-pair |

- **The verdict for (a) is "persists" on both metrics**, so the locked reading is "persists". Both labels carry the
  "within refit noise" tag.
- **m23's own score** depends on `f2d-86` under refit too, and here the signal is above the noise. `f2d-86` is the top
  pair by refit influence on m23's rank-averaged score (+0.030) and top-10 score (+0.050). Both are above the noise
  yardstick for m23 alone (0.016 and 0.019). On the PedestriansOnRoad unit, m23's top-10 drops by 0.371 under refit
  against 0.278 fixed (r 1.34). No pair without failures moves that unit (yardstick 0).
- **The noise sits mostly in B3-behaviour.** Its own score has a yardstick of 0.048 (rank-averaged) and 0.083
  (top-10), against m23's 0.016 and 0.019. B3-behaviour standardises its features over all routes, passing ones
  included, so removing a pair's passing routes can move its Ward tree. Refitting only m23 and m40, with B3 rows fixed,
  gives the same `f2d-86` influence (+0.028, +0.047): without `f2d-86`, the refit B3-behaviour scores the same as its
  fixed axes.
- **The ten pairs with the largest fixed influence (descriptive).** On rank-averaged, 8 persist and 2 are attenuated,
  all within noise. On top-10, 8 persist and 2 are rebuilt; only `f2d-26` is outside noise. Many retentions are far
  above 1 (up to 41), because a pair with a small fixed influence picks up the refit's regrouping.
- m40 without `f2d-86`: its rank-averaged score persists (r 0.93) and its top-10 score is attenuated (r 0.67).

**Mechanism (descriptive, fixed in advance).** On the full pool, m23's PedestriansOnRoad match is its 9th axis. That
axis has 4 routes: the three `f2d-86` slice routes and one `f2d-88` route (top-10 match 0.444). Without `f2d-86`, the
fixed axis shrinks to the one `f2d-88` route (0.167). The refit m23's best match is its 8th axis. It has 38 routes
from 10 pairs and holds 3 of the unit's 6 remaining failing routes (0.073). So **no equivalent axis is rebuilt.**
Without `f2d-86`, the refit lead is lower than the fixed lead by 0.002 (rank-averaged) and 0.012 (top-10). Split by
unit, PedestriansOnRoad gives the largest part of that difference (0.011 and 0.016). RightConstruction (+0.009,
rank-averaged) and BadParking (+0.003, top-10) partly offset it.

## (b) Seed copies of `f2d-86` on H21b (measured)

L3 is the lead's drop when all three copies go. Each cell is a drop as a share of L3. Each single-seed column is the
same for seeds 24, 25 and 26, and each two-seed column is the same for all three seed pairs.

| Mode, metric | L3 | One copy | Two copies | Sum of single shares | Label |
|---|---|---|---|---|---|
| Fixed, rank-averaged | +0.026 | 0.25 | 0.58 | 0.76 | copies together |
| Fixed, top-10 | +0.034 | 0.23 | 0.55 | 0.70 | copies together |
| Refit, rank-averaged | +0.028 | 0.68 | 1.01 | 2.03 | any single copy |
| Refit, top-10 | +0.047 | −0.01 | 0.86 | −0.02 | copies together |

- **Fixed verdict: "copies together".** Refit verdict: **"mixed"** (rank-averaged "any single copy", top-10 "copies
  together"). Refitting only m23 and m40 gives the same numbers and labels.
- With fixed axes, the three copies act partly jointly. One copy takes a quarter of the three-copy drop, not a third,
  and the sum of single shares is below 1.
- **Why every seed gives the same number (post-run check, measured).** Refitting without the seed-24, seed-25 or
  seed-26 copy gives the same m23 and B3-behaviour axes up to which copy is missing. In terms of each route's pair and
  role, they are identical. The copies are not duplicate data: their activations and speed traces differ. They sit
  close enough that each copy's place in the grouping is interchangeable.
- m23's PedestriansOnRoad unit gives the same picture. Fixed, one copy takes 0.27 (rank-averaged) and 0.25 (top-10).
  Refit, one copy takes 0.75 and 0.19.

## H27 (descriptive, measured)

- The lead is +0.008 rank-averaged and −0.036 top-10. `f2d-86`'s fixed influence is −0.001 and −0.006, so the label
  is "no fixed leverage" on both. Its refit influence is −0.014 and −0.099. Removing it with refitting raises m23's
  lead, mostly because refit B3-behaviour loses 0.073 on top-10 without it.
- The noise yardstick is 0.069 and 0.091 (42 pairs with no failing route); m23's own score has the same yardstick.
  Among the ten pairs with the largest fixed influence, 5 persist, 4 are rebuilt and 1 is attenuated (rank-averaged).
  On top-10, 7 are rebuilt and 3 persist. Eight of each ten are within noise.
- Removing the fixed top pair `f2d-32` reversed the H27 rank-averaged lead with fixed axes. With refitting it does
  not reverse it (share −0.45). The refit top pair is `f2d-30` (share 4.6). Under refit, 9 single removals reverse the
  rank-averaged lead.

## Additions to the protocol

- **One more gate line.** `run.py` asserts that the three seed copies of `f2d-86` together are exactly the pair's
  routes. The protocol states this but did not list it as a gate.
- **Post-run numbers.** Some numbers here are post-run descriptions, not protocol quantities. These are the ranks 37
  and 42, the 5 and 36 reversals, the yardsticks of single rows, and the seed-symmetry structure check. All of them
  are read from `refit.json` and `lopo.csv`, except the structure check (command below).
- The previous worker hit a usage limit after committing the protocol. Its draft `run.py` was checked against the
  frozen recipes and used here with the added gate line.

## Limits

- **In-sample.** H21b is the pool m23 was selected on.
- **The noise yardstick is one pool's worst case, not an interval.** It shows that refit regrouping alone moves the
  lead by more than `f2d-86` does. It cannot separate a pair's own leverage from regrouping for any single pair. The
  "persists" verdict says no equivalent axis came back. It does not say the refit lead is stable; it is not.
- **One PCA seed and one clustering.** The frozen recipe uses PCA `random_state` 0. When the data shape changes, the
  randomised solver may change its path, which is part of the regrouping measured here. Variation across PCA seeds was
  not measured.
- **Units held fixed.** The earlier study found that on H27 removing `f2d-86` drops PedestriansOnRoad under
  re-evaluated admission; that mode was not run here.
- **Top-k is ranked, not searched.** Shares 2 and 3 are lower bounds on the worst 2 or 3 pairs.
- **Seed copies on H21b only, for `f2d-86` only.** H27 has two seeds per pair and is not part of (b).
- **No intervals, no floor ratios, no multiplicity correction.**

## Files and commands

`protocol.md` (locked, 0cc98d8, unchanged), `run.py`, `test_run.py`, `refit.json` (gate, per-pool summaries,
retention, top-10 tables, mechanism, seed-copy labels), `lopo.csv` (pool, mode, quantity, pair, full, without,
delta), `seeds.csv` (mode, quantity, seeds removed, full, without, drop), `run.log`, `check.py`, `check.log`.

```bash
export PATH=/opt/miniconda3/bin:$PATH PYTHONPATH=src
python -m pytest -q results/h21/pair-influence-refit/test_run.py                        # 18 passed
python results/h21/pair-influence-refit/run.py > results/h21/pair-influence-refit/run.log   # 31 s
python results/h21/pair-influence-refit/check.py > results/h21/pair-influence-refit/check.log  # 19 s, check passed
python scripts/check_sealed_imports.py
# post-run seed-symmetry structure check
python -c "import sys; sys.path.insert(0,'results/h21/pair-influence-refit'); import run; p=run.Pool('h21b'); \
role={r['id']:(run.pair_key(r),r['role']) for r in p.model.routes}; \
sig=lambda s:{k:[sorted(role[x] for x in a) for a in v] for k,v in p._refit(p.seed_routes('f2d-86',[s]))[1].items()}; \
a,b,c=(sig(s) for s in run.SEEDS); print({k:a[k]==b[k]==c[k] for k in a})"
# {'m23': True, 'm40': False, 'B3_behaviour': True, 'B3_infraction': True}
```
