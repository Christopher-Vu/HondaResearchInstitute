# D40: r40's open items on the SimLingo test pool and TF++, as far as local data allow (report)

**Post hoc, descriptive.** Protocol `protocol.md`, committed alone first (f9993b4b, 2026-12-20 10:52 PT); `run.py`,
tests and results after it (d4748a59, 10:53 PT). Laptop worker 20261220-104809-9071, branch
`lw/20261220-104809-9071`. Run: `run.py` (a few seconds of laptop CPU; log `run.log`, numbers `results.json`; a rerun
for this report gave a byte-identical `results.json`). Nothing is scored. No frozen method, stored axis or locked
result changes, and no method is added. Nothing reads `gaps/sealed/`. UniAD is out of bounds: no UniAD file was looked
for or read.

## Answer

- **The "none" axis is empty on the SimLingo test pool (measured).** The frozen `b3_infractions.py`, run on the test
  pool's outcome records, rebuilds the stored B3-infraction axes exactly, and its "no recorded infraction" axis has 0
  routes. A direct count over the records agrees: 0 of 357 failing routes have no infraction. The printed "(empty on
  SimLingo)" now rests on a check of the test pool, not only on the stored file.
- **Exact PCA stays unchecked on the test pool and TF++.** Neither pool's activation cache nor its stored m23 or m40
  axis list is on this laptop, so nothing could be rebuilt or gated.
- **The short window stays uncounted on the test pool and TF++.** The count needs each failing route's failure step
  and frame steps. For the test pool only the whole route's game time is local, and that cannot give the count. For
  TF++ no outcome record is local at all.

## Gates (all passed)

- **I0, inputs.** All 12 inputs that the frozen build scripts read for the test pool (6) and TF++ (6) are still
  absent, so the protocol's scope holds.
- **N1, coverage.** 1,185 scored test-pool routes, 357 failing, as the comparison table says.
- **N2, rebuild.** The rebuilt B3-infraction axis lists equal `rescore-final/simlingo/b3_infraction.json`'s, route set
  for route set and in order.
- **W1, dev calibration.** Routes with fewer than 50 frames in `frames.npz`: 26 on H21b, 18 on two-seed H27, 29 on
  three-seed H27, as code audit r32 found.

## Numbers (measured)

**The none axis, SimLingo test pool.** Eight axes, all real infraction types: vehicle collisions 172 routes, layout
collisions 133, pedestrian collisions 62, outside route lanes 56, scenario timeouts 41, route timeout 6, route
deviation 3, vehicle blocked 1. Failing routes with no infraction: 0 (axis members and direct count agree).

**The duration proxy.** A route whose whole game time is under 12.5 s (50 frames at 0.25 s) cannot hold 50 frames.

| Pool | Routes | Short window (exact) | Proxy flags | Shortest route | Shortest short-window route |
|---|---|---|---|---|---|
| H21b | 593 | 26 (all failing) | 0 | 13.45 s | 17.55 s |
| H27 two-seed | 393 | 18 (all failing) | 0 | 13.75 s | 17.90 s |
| H27 three-seed | 589 | 29 (all failing) | 0 | 13.75 s | 17.90 s |
| SimLingo test | 1,185 | open | 0 | 13.35 s | not known |

On the dev pools the proxy flags no route, though 4-5% of routes have a short window. So the proxy misses every real
case there: a short window comes from an early failure on a longer route, not from a short route. On the test pool the
proxy also flags 0 routes (the shortest failing route lasts 15.1 s). That gives a floor of 0, which says nothing. As
the protocol fixed in advance, the test pool's count stays open.

## What changes

- r40's printed "(empty on SimLingo)" in Table 1 is now checked on the test pool from the outcome records with the
  frozen code. Before, it rested on code audit r32's reading of the stored test-pool file. The sentence was right and
  stays right.
- Nothing else. No score, class, interval or stored file moves.

## r40's open items after D40

| Item | Pool | State | Why |
|---|---|---|---|
| (i) exact PCA for m23 and m40 | SimLingo test | open | No activation cache and no stored m23 or m40 list is local |
| (i) exact PCA for m23 and m40 | TF++ | open | Same |
| (i) exact PCA for m23 and m40 | UniAD | open | Out of bounds |
| (ii) "none" axis | SimLingo test | **closed**: empty, 0 of 357 | Outcome records are local |
| (ii) "none" axis | TF++ | open | No outcome record is local |
| (ii) "none" axis | UniAD | open | Out of bounds |
| (ii) short window | SimLingo test | open | No failure step or frame step is local; the duration proxy gives 0, a floor that bounds nothing |
| (ii) short window | TF++ | open | No outcome, frame or failure step is local |
| (ii) short window | UniAD | open | Out of bounds |

So the freeze scores 0.372 and 0.398, and every test-pool activation row, still rest on the seeded randomized PCA.
When the caches come from Savio, D38's `run.py` takes a new `POOLS` entry and runs unchanged; that needs its own
protocol.

## Mock paper: sentences to look at in review round 42 (not edited here)

- Table 1, B3-infraction, "(empty on SimLingo)": stays as printed. Its source comment (r40 fix (c), concern 247) says
  "the stored SimLingo test-pool file" and could also cite D40. Whether D40 counts as a printed post hoc check (38 to
  39, in four places) is the reviewer's call; D40 scores nothing, and the printed claim does not change.
- Section 3, "On 4--5% of dev-pool and H27 routes, fewer than 50 frames precede the failure": stays as printed. It
  names only the checked pools, and the test pool is still unchecked.
- Appendix E, "test-pool, TF++ and UniAD axes are unchecked": stays as printed.

No printed sentence must change.

(Note 2026-12-20, consistency r6: review r42 (bf22bafb, concern 259) decided that D40 is a source tag on Table 1, not
a printed post hoc check. The count is 39 because r42 printed D39, and since review r41 it is printed in five places,
not four. Note 2026-12-21, consistency r8: review r45 (3a5f83e8) printed D41, so the count is now 40 in the same
five places.)

## What this cannot show

- Anything on TF++ or UniAD.
- The test pool's exact-PCA axes and its short-window count.
- The test pool's B3-infraction file of record is Savio's `sprint/b3_infraction.json`, built from the shards' cache
  `meta`. This check rebuilds from `routes.jsonl`. `rescore-final` found the two inputs equal on H21 (200 of 200
  routes); that they also agree on the test pool is an inference (not verified).
- Post hoc: D24's and r32's statements and the dev window counts were known before the protocol.

## Commands

```bash
L=~/autoresearch-local; S=20261220-104809-9071; B=lw/$S; wt=$L/wt/$S
git clone -q --local $L/land $wt && cd $wt && git fetch -q $L/land $B:$B 2>/dev/null; git checkout -q $B
mkdir -p results/savio results/h21; for d in $L/data/results/savio/*; do [ -e results/savio/$(basename $d) ] || ln -s $d results/savio/$(basename $d); done; cp -Rn $L/data/results/h21/. results/h21/
PYTHONPATH=src /opt/miniconda3/bin/python results/h21/test-pool-local-checks/run.py
PYTHONPATH=src /opt/miniconda3/bin/python -m pytest -q tests/test_test_pool_local_checks.py
/opt/miniconda3/bin/python scripts/check_sealed_imports.py
```
