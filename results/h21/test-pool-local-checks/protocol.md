# D40: r40's open items on the SimLingo test pool and TF++, as far as local data allow (protocol)

**Post hoc, descriptive.** Written 2026-12-20 by laptop worker 20261220-104809-9071 and committed alone, before
`run.py` exists and before any count below is computed. It changes no locked reading, no frozen method, no stored axis
and no recorded score, and it adds no method (no row in `VARIANTS.md`). Nothing reads `gaps/sealed/`. UniAD is out of
bounds: no UniAD file was looked for or read, and every UniAD item stays open. Standing backlog item 4.

## Why

Review r40 (`results/h21/review-20261220-r40.md`, "Open items for round 41") left two items that D38
(`results/h21/pca-solver-sensitivity/`) and code audit r32 (`results/h21/code-audit-20261220-r32.md`) could not
reach. (i) The test-pool, TF++ and UniAD m23 and m40 axes were built with m03's seeded randomized PCA and were never
rebuilt under exact PCA; D38 did that for the dev pools only. (ii) The short approach window (fewer than 50 frames
before the failure) and B3-infraction's "none" axis were counted on H21b and H27 only. This asks which of these the
local data can close.

## Step 0: what is local (read 2026-12-20, before this protocol)

`results/savio/` in this clone links `~/autoresearch-local/data/results/savio/`. Shapes read with `numpy.load`;
route counts from the `.jsonl` files.

| Path | Holds | Pool |
|---|---|---|
| `results/savio/f2d-test-simlingo/routes.jsonl` | 1,188 route records (id, scenario, town, `success`, `infractions` as counts per kind, `duration_game`, status, scores); 1,185 carry `success`, 357 of them false (D24, `results/h21/failure-type-null-testpool/report.md`) | **SimLingo test pool** (seeds 101 to 106) |
| `results/savio/f2d-test-simlingo/b4-split.json` | B4's level sizes and per-gap best levels (`rollouts_with_states` 1,185); no axes, no activations | SimLingo test pool |
| `configs/rollout/f2d-test-simlingo.manifest.json` | 1,200 entries: gap labels, roles, pairs (not sealed) | SimLingo test pool |
| `results/h21/rescore-final/simlingo/b3_infraction.json` | B3-infraction's 8 axes, rebuilt on 2026-11-28 from `routes.jsonl` with the frozen `b3_infractions.py` | SimLingo test pool |
| `configs/rollout/f2d-test-tfpp-s106.yaml`, `f2d-r2-tfpp-s107..112.yaml`, `f2d-tfpp-screen.yaml`, `f2d-tfpp-smoke.yaml` | rollout configs only; no outcome, frame or activation | TF++ |
| `results/savio/f2d-all/` | `cache.npz` (200 routes: `driving_queries` and `all_tokens` 200×3×24×896 f16, `vision_bridge` 200×3×896, `ego_speed` and `step` 200×100), `frames.npz` (200×4×50×896 f16, layers 5, 8, 10, 20, `n_frames`), `routes.jsonl` (200, 52 failing) | old one-seed H21, SimLingo **dev** (seed 24) |
| `results/savio/h24-h25/` | `f2d-features.npz` (the same 200 H21 routes: `act` 200×896, `kin` 200×4, `full` 200×26, 52 failing); `h1-features.npz` (738 routes, 278 failing) and `h1-routes.jsonl`; H24/H25 axes and reports | H21 dev and H1 (Bench2Drive camera-fault pilots), SimLingo |
| `results/savio/h26/` | `h3-features.npz` (435 routes, 180 failing), `h3-routes.jsonl`; H26 axes and report | H3 (Bench2Drive camera-fault pilots), SimLingo |
| `results/closed-loop/` | Lane T and Lane P closed-loop retraining summaries | Bench2Drive, not Fail2Drive's test pool |

No test-pool route id (8 digits, e.g. 10101075) appears in any local `.npz`; D24 searched every `.json`, `.jsonl`,
`.txt`, `.csv` and `.npz` under `~/autoresearch-local/data`, its `wip` and `~/Documents/HondaResearchInstitute` the
same way on 2026-12-14. The inputs the frozen build scripts read for the two pools are all absent here:

- SimLingo test pool (`batch4.sh`, `a2_rescore.sh`, `heldout.sh devrival`): `results/savio/f2d-test-simlingo/shards/`,
  `results/savio/f2d-dev/simlingo/{cache.npz,cache-w50.npz,frames.npz}`, `.../sprint/batch4/m23.json`,
  `.../sprint/batch4/pools/m40.json`.
- TF++ (`heldout.sh tfpp`): `results/savio/f2d-test-tfpp/{shards/,routes.jsonl}`,
  `results/savio/f2d-heldout/tfpp/{cache-w50.npz,m23.json,m40.json,b3_infraction.json}`.

So:

- **(i) exact PCA is out of scope for both pools.** No activation cache and no stored m23 or m40 axis list exists here
  for either, so nothing can be rebuilt or gated. No rebuild code is written for them (a rebuild with no input would be
  a stub). When the caches arrive, D38's `run.py` takes a new `POOLS` entry and runs unchanged; that is a later step
  with its own protocol.
- **(ii) TF++ is out of scope** for the window and the "none" axis too: no outcome record, frame or failure step is
  local.
- **(ii) the "none" axis on the SimLingo test pool is in scope**: `routes.jsonl` holds every route's outcome and
  infraction counts, which is all `b3_infractions.py` reads.
- **(ii) the short window on the SimLingo test pool cannot be counted.** The count needs each failing route's failure
  step (`harness.failure_time.failure_step`, from the shards' collision steps and infraction locations) and the
  captured frame steps. `routes.jsonl` holds neither; its only timing field is `duration_game`, the whole route's game
  time. `run.py` reports how far that field gets (below) and the item stays open.

## What was already seen before this protocol (disclosure)

- D24 and r32: every failing test-pool route has at least one infraction count above 0, and the stored and rebuilt
  test-pool B3-infraction files have no "none" axis. The rebuilt file's 8 axes were listed here (largest
  `collisions_vehicle`, 172 routes; no `no_recorded_infraction`). So the "none" count is expected to be 0; this
  re-measures it from the outcome records with the frozen code and a gate.
- On the three dev pools, the short-window counts from `frames.npz` (`n_frames` < 50): 26 of 593, 18 of 393, 29 of 589
  (r32's numbers, reproduced here); every such route is a failing one; the shortest whole-route `duration_game` among
  them is 17.6, 17.9 and 17.9 s, and no dev route lasts under 12.25 s. So on the dev pools a short window comes from an
  early failure on a longer route, not a short route.
- All six test-pool configs and the dev configs set `capture_every: 10`, so by config the test pool's frames have the
  dev pools' spacing (dev: 5 logged steps, 0.25 s, measured by r32). Not measured on the test pool.
- **Not seen:** the test pool's `duration_game` distribution, and any test-pool count this protocol reads.

## Checks

**I0, inputs (the run stops if it fails).** Every path listed above as absent is absent. If one is present, this
protocol's scope is wrong and a new protocol is written before anything else runs.

**None axis, SimLingo test pool.**
- Input: the records of `routes.jsonl` that carry `success`, as `rescore-final` built it: a small `.npz` holding
  `route_id` and `meta` (`success`, `infractions`), fed to the frozen `b3_infractions.py`, run unchanged in-process.
- **N1 (gate).** 1,185 scored routes and 357 failing (the comparison table's SimLingo coverage).
- **N2 (gate).** The built axis lists equal `rescore-final/simlingo/b3_infraction.json`'s, route set for route set and
  in order.
- **Count.** Failing routes with no infraction count above 0: the members of the `no_recorded_infraction` axis, and,
  independently, a direct count over the records (the two must agree; a disagreement stops the run).
- **Reading.** Count 0: "the 'none' axis is empty on the SimLingo test pool". Count above 0: "the 'none' axis has k
  routes on the SimLingo test pool", and r40's printed "(empty on SimLingo)" is wrong.

**Short window, SimLingo test pool (descriptive; no gate decides the reading).**
- **W1 (gate), dev calibration.** On H21b, two-seed H27 and three-seed H27, routes with `n_frames` < 50 in
  `frames.npz` number 26, 18 and 29 (r32).
- **The duration proxy.** A route whose whole game time is under 12.5 s (50 frames × 0.25 s) cannot hold 50 frames.
  Per dev pool: how many routes it flags, and how many of the W1 short-window routes it flags. On the test pool: the
  number of routes it flags and the shortest `duration_game`.
- **Reading, fixed now.** The test pool's short-window count stays **open** in every case: the proxy can only flag
  routes that are short as a whole, and on the dev pools every short window came from a longer route (disclosed
  above). If the proxy flags test-pool routes, the report gives that number as a floor on the count, not the count.

**Scoring.** Nothing is scored. No axis is rebuilt; the none-axis check rebuilds B3-infraction's test-pool axes only
to gate and count them, and N2 makes them equal to the file already scored. The result of record is unchanged.

## What this cannot show

- Item (i) on any pool outside the three dev pools: the test pool's and TF++'s exact-PCA axes stay unchecked, and so
  do the freeze scores 0.372 and 0.398 that rest on the test-pool axes.
- The none axis on TF++ and UniAD, and the short window on the test pool, TF++ and UniAD.
- The test-pool B3-infraction file of record is Savio's `sprint/b3_infraction.json`, built from the shards' cache
  `meta`, not from `routes.jsonl`. `rescore-final` found the two inputs equal on H21 (200 of 200 routes) and
  reproduced the table's 0.147 from `routes.jsonl`; that they agree on the test pool is an inference.
- Post hoc: D24's and r32's statements and the dev window counts were known first.

## Code and outputs

`run.py` in this folder, one command; it imports D38's `run.py` (for `load`, `run_main` and `axis_sets`) and loads the
frozen `b3_infractions.py`; it copies neither. New code: the input check, the outcome `.npz` builder, the none count,
the window counts and the duration proxy, tested in `tests/test_test_pool_local_checks.py`. No existing file changes.
Outputs: `run.py`, `results.json`, `run.log`, `report.md`.

    PYTHONPATH=src /opt/miniconda3/bin/python results/h21/test-pool-local-checks/run.py
