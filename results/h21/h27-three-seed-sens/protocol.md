# D29: does the three-seed H27 reading survive W, top-k and leaving one seed out? (protocol)

**Post hoc, descriptive.** Written 2026-12-19 by laptop worker 20261219-025805-18893 (standing backlog item 4,
robustness analysis D29), and committed before `run.py` exists and before any Family 2 number is computed. It changes
no locked reading: H27 stays `no_conclusion` (`results/h27/report.md`), m23 stays frozen, and nothing here chooses,
tunes, refits or adds a method (no row in `VARIANTS.md`). It uses only the stored axes of logged rows. Dev data only;
nothing reads `gaps/sealed/` or any UniAD file.

## Question

D27 (`results/h21/h27-three-seed-robust/`) reread three earlier checks on the three-seed H27 pool (fresh SimLingo
seeds 27 to 29) at the settings the locked read uses: approach window W = 50 frames, axis budget k = 10, and all three
seeds. This asks whether the three-seed reading of m23 holds when those choices move: W and k on D17's grid
(Family 1), and each seed left out in turn (Family 2).

## What was already seen before this protocol (disclosure)

- `results/h27/read3.json` and D27's report: the three-seed reading below.
- **D17's three-seed grid, in full.** While checking feasibility the author printed
  `results/h21/h27-window-topk/results.json` `pools.three`: every row's score, ratio, ratio interval and difference
  from B3-behaviour (point and interval) in all six cells. So **Family 1 adds no new number.** Its W 50 cells are
  rescored here as a reproduction, and its labels are fixed after its numbers were seen. Family 1 is a restatement
  of D17 under this protocol's rule, not a test.
- **D15's refit folds** (`results/h21/h27-seed-pairs/results.json`): routes, failing routes, pairs, primary units and
  the four rows' refit ratio points for seeds 27 + 28, 27 + 29 and 28 + 29 (m23 1.27, 2.79, 2.67). D15 computed no
  difference from B3-behaviour.
- **Not seen:** any score, ratio, floor or interval of any row on a two-seed subset with the three-seed axes held
  fixed (Family 2).

## Feasibility (checked before writing)

**Stored rows on the three-seed pool** (`results/h27/axes3/`, Savio job 42759542): m23, m40, j09, B3-behaviour,
B3-infraction, query-mean and img-mean-allseq, and the source lists m15-source, route-L8, m39-source and route-L20.
**No caption row is stored for H27**: no caption grouping exists for the H27 routes anywhere in the repo, so the
caption row is not included. Rows scored here: **m23, m40, j09, B3-behaviour and B3-infraction**. query-mean and
img-mean-allseq stay in D17's record and are not rescored.

**Family 1, D17's grid (W in {20, 50}, k in {5, 10, 15}).**

- **W 50, k 5, 10, 15: feasible without refitting.** At budget k, m23 and m40 are `pool_inputs.round_robin` over
  their stored source lists with the cap set to k (m15-source + route-L8; m39-source + route-L20). That interleaves
  stored lists and drops near-duplicates (Jaccard 0.8); it fits nothing. Every other row keeps its stored list,
  scored on its first k distinct axes, with its last best match carried to k when it has fewer.
- **W 20: not feasible.** m23 and m40 read the driving-queries window slot, so at W 20 their sources must be refit on
  a last-20 cache (D17 did that). That is a refit, so W 20 is **not rerun**. D17's W 20 numbers (measured there, with
  refit) are quoted as recorded and labelled separately. j09, B3-behaviour and B3-infraction do not read that slot;
  their W 20 values equal their W 50 values by D17's construction.

**Family 2, leave one seed out: feasible.** `score_views` keeps only the axis members that are in the scored pool
(`model_row_scores`), so the stored three-seed axes score on any subset of the routes without a refit. D15 refit each
subset; holding the axes fixed is new here.

## Base: the three-seed reading (W 50, k 10, seeds 27 to 29; `read3.json`)

| Part | Statement | Value on the base |
|---|---|---|
| R1 | m23 is above B3-behaviour at the point (rank-averaged score) | +0.085 |
| R2 | m23 minus B3-behaviour has a 95% pair-bootstrap interval that includes 0 (not separated either way) | [−0.041, +0.157] |
| R3 | m23's ratio to the random floor is at or above 1.7, the held bar that `read.py` applies to every pool | 2.78 |

**"The three-seed reading is stable"** means, decided now: in every cell (Family 1) and every fold (Family 2), m23
stays above B3-behaviour at the point (R1), stays not separated from it (R2), and its ratio stays at or above 1.7
(R3). Per family:

- **stable**: every cell or fold keeps R1, R2 and R3;
- **not stable**: at least one cell or fold breaks R1, R2 or R3, and the broken part is not *edge*. The report names
  the cell or fold, the part and the direction (for R2, whether the interval clears 0 above or below);
- **no reading**: nothing breaks, but at least one R2 interval is *edge*.

R2's edge band is D27's score band: an interval end within 0.002 of 0 (inclusive) is *edge* (`label` from
`h27-three-seed-robust/run.py`, imported). R1 and R3 are points read against fixed bars with no band, as D17 read
its cells; the distance to each bar is printed. A break by 0.001 is still a break.

Family 1 gets two labels: **rescored** (the three W 50 cells, computed here) and **with D17's W 20** (all six cells,
the W 20 ones from D17's record). Family 2 gets one label over its three folds on primary units. Every other number
(other rows, fixed-unit cells, comparisons with D15) is descriptive and enters no label.

## Family 1: W and k

- **Cells.** W 50 at k = 5, 10, 15, rescored. W 20 at k = 5, 10, 15, quoted from D17.
- **How.** D17's `budget_rows` (round-robin at cap k for m23 and m40) and `axis_budget` (score, floor and first-k
  distinct axes at budget k) from `results/h21/h27-window-topk/run.py`, imported and unchanged.
- **Per row:** rank-averaged score, top-k score, ratio to the floor at the same k (best-size mean of
  `chance.method_free_floor`, 2,000 draws, seed 0), and the difference from B3-behaviour with its 95% interval.
- **Ratio intervals** are not recomputed; D17's (axes fixed, floor recomputed per draw) are quoted beside the points.

## Family 2: leave one seed out

- **Folds.** Drop 27 (seeds 28 + 29), drop 28 (27 + 29), drop 29 (27 + 28). Plus the full pool as the base.
- **Cut.** The three-seed scored routes (`results/savio/f2d-h27/res3/`) whose seed is kept. A route's seed is the
  manifest `seed`, which `seed_of` from `h27-seed-pairs/run.py` (imported) checks against the base_id suffix and
  the route id. The fold's routes, failing routes and pairs must equal D15's records (393/126/100, 395/123/100,
  390/127/99).
- **Axes.** `results/h27/axes3/`, fixed: fit on all three seeds, so a fold drops the left-out seed's outcomes from
  scoring, not from fitting. Members from the dropped seed leave each axis. If two axes become equal they count once,
  and an axis with no member left counts as an empty axis (Jaccard 0), both by `score_views` unchanged.
- **Primary settings.** W 50, k 10, and the fold's own primary units (`units_rule` on the fold's routes, admitted
  minus Wall), as `read.py` defines them.
- **Secondary, descriptive: U5.** The base's five units (BadParking, CustomObstacles, FullyBlocked,
  PedestriansOnRoad, RightConstruction) held fixed in every fold, so the fold changes routes but not units. It gets the
  same per-fold R1 to R3 marks and enters no label.
- **Statistic.** Per row: rank-averaged and top-10 score, ratio to the fold's floor (best-size mean, 2,000 draws,
  seed 0, on the fold's failing routes and units). Difference from B3-behaviour: point and 95% percentile interval
  over **2,000 pair-bootstrap draws, seed 0** (`score_views.build_pool` on the fold; pair = manifest `pair` with any
  `-sNN` suffix stripped, `score_views.pair_key`, prereg A1; draw 0 is the full fold and gives the point; axes and
  units fixed inside the bootstrap). No ratio interval (no floor bootstrap) is computed for the folds.
- **Context, recorded:** D15's refit ratio point for m23, m40, B3-infraction and B3-behaviour on the same seeds.

## Gates (checked before any Family 2 number is read)

1. **The full pool reproduces D27 and `read3.json`.** The Family 2 scoring of all three seeds equals `read3.json` in
   routes (589), failing (188), primary units, floor best-size mean, and the five rows' rank-averaged score, top-10
   score, ratio, difference from B3-behaviour and its interval, each within 1e-12; m23 and B3-behaviour also round to
   D27's printed 0.234 / 0.149, 2.78 / 1.77 and +0.085 [−0.041, +0.157]. `tests/test_h27_three_seed_sens.py`
   asserts the same.
2. **Family 1's W 50 cells reproduce D17.** At k = 5, 10, 15 the five rows' score, top-k score, ratio, difference and
   interval, and the floor's best size and best-size mean equal `h27-window-topk/results.json` `pools.three`
   within 1e-12.
3. **Fold cuts equal D15's counts** (above).

If a gate fails, the run stops and the report gives the failure only.

## What this cannot show

- Post hoc. Family 1's numbers were all seen before this protocol; D15's refit folds were seen.
- W 20 rests on D17's refits, not on stored axes; W 100 cannot be computed (frames stop at 50).
- Fixed axes were fit with the left-out seed's routes, so a fold is not a held-out test of the grouping; it asks
  whether the reading rests on one seed's outcomes, given the groups.
- Folds admit their own units, so a primary-unit fold mixes seeds and units; U5 is the check.
- Intervals hold axes fixed and omit fit noise; three folds share seeds and are not independent; no multiplicity
  correction; one model (SimLingo). Seed 27 drove on A40s and seeds 28 and 29 on A5000s.

## Code and outputs

`run.py` (imports D17's, D15's and D27's `run.py` and the scorers; copies none of them), `results.json`, `run.log`,
`report.md`, and `tests/test_h27_three_seed_sens.py`.

    PYTHONPATH=src /opt/miniconda3/bin/python -m pytest -q tests/test_h27_three_seed_sens.py
    PYTHONPATH=src /opt/miniconda3/bin/python results/h21/h27-three-seed-sens/run.py
