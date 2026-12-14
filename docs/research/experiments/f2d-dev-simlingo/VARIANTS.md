# Fail2Drive dev search on SimLingo: every variant tried

Chris, 2026-11-12: iterate freely on SimLingo's Fail2Drive test pool, log every variant here as it is submitted,
report what we have at any point. The working target is (b): an activation method beats B3 (behavioural) on the
B4-unnamed gaps. TransFuser++'s test pool is the held-out confirmation, scored once after the method is frozen.
Budget 800 SU.

Pool: `results/savio/f2d-test-simlingo/` (1,188 scored routes). Gaps (pre-registered classification,
`docs/prereg-fail2drive.md`): PedestriansOnRoad, FullyBlocked, BadParking, all B4-unnamed (`b4-split.json`).
CustomObstacles (background, open post hoc decision) and Wall (ceiling) are scored beside them for reference.
Scores choose the best axis using the gap's failing set (as H22).

| id | date | change from H22 | job | SU | result |
|---|---|---|---|---|---|
| v1 | 2026-11-12 | none but the pool: H22's pipeline, layer 10, plain/centre/vision, 18 dictionaries; M1 floor 20 (H22) and 5 (as H23's direction) | 41303112 (41302236 cancelled: our venv lacked sklearn, and per-dictionary reloads were too slow) | | ~64 (plus ~18 for the cancelled run) | `not_ahead` (measured). M1 mean best 0.158 plain, 0.134 centre, 0.135 vision against B3 0.317; the floor changed nothing. B7 (activation statistics) beats B3 on FullyBlocked (0.458 plain vs 0.188) and BadParking (0.269 vision vs 0.188), near B3 on PedestriansOnRoad (0.545 centre vs 0.564). B2 scores 1.000 on PedestriansOnRoad: a route field names the type, so B2 is not a fair comparator here |
| v2 | 2026-11-14 | H24's error-aware Gaussian mixture on layer-10 activations (Jerry's code unchanged), on our pool's larger gaps (17 to 24 failing routes, against H21's 3 to 8); CPU export (`h24_export.sbatch`), mixture and scoring on a laptop, B3 from v1 | 41303096 (41302252 failed: no sklearn) | ~2 | `not_ahead` on every arm (measured): H24_act median delta -0.074; best per gap 0.25 / 0.13 / 0.15 on PedestriansOnRoad / FullyBlocked / BadParking |

## Discovery sprint (`docs/prd-discovery-sprint.md`), from 2026-11-14

Rows above v1 and v2 use the old scoring (best axis chosen with the key). From here every row is scored by the sprint
rule (§4 of the sprint PRD): each method ranks its own axes, its top 10 are scored, p values from the route bootstrap
against each rival. v1 and v2 are rescored under it before comparison.

### Checks before the loop (sprint PRD §5), 2026-11-14

1. **Cached per test pool** (measured, Savio): `results/savio/f2d-test-simlingo/shards` and `f2d-test-tfpp/shards`
   (2,400 files each side, a json and an npz per route). SimLingo's npz holds, per captured frame (every 5 steps,
   0.25 s at 20 Hz, up to 100 frames): `all_tokens` and `driving_queries` mean-pooled at **all 24 layers**, `vision_bridge`, the layer 10
   and 11 driving-query tokens, ego speed and position, and simulator distances (privileged, never a method input).
   The json holds status, infractions and first collision step. **No camera frames were saved on either pool**, so
   caption methods, the caption hybrid and image-embedding grouping (B5) are dropped for now (Chris, 2026-11-14).
   **Corrected 2026-11-18:** that holds for the shards only. Every SimLingo test route's run folder saved the model's
   own input every 10 steps (`capture/inputs/<step>.pt`, two 448 px camera tiles). Checked: all 1,188 scored routes,
   saved/expected frames min 0.97. TransFuser++ saved no images. See `../f2d-unpooled/protocol.md`.
   Steering and braking are not in the shards; whether B3-behaviour can get them is checked when it is built.
2. **Route markers:** every SimLingo and TF++ test config sets `debug_level: 0`, so no route or trigger markers were
   drawn. No marker check is needed.
3. **TransFuser++ unread:** no method or score has read `f2d-test-tfpp/shards`. Its `routes.jsonl` was read once, for
   the pre-registered gap classification only.
4. **Fast loop:** one CPU pass writes per-route summaries (route mean, approach-window mean, early-route mean, for
   every layer and site) to a single cache file, so a method reads about 0.6 GB instead of 44 GB. Dictionary methods
   train 2 or 3 dictionaries on dev; the full grid of 18 is for finalists only.

### Approved batch 1 (Chris, 2026-11-14: "lets approve the next 7 methods")

Approach window: the last 6 captured frames (about 1.5 s; frames are 5 steps apart, prereg A3) before the first
collision step, or before the route ends when there is none. Using the failure time uses the pass/fail outcome, which a fleet has; the failure type stays hidden.

| id | method | rivals compared |
|---|---|---|
| m01 | error-aware B7: B7's latents ranked by kappa times their enrichment in failing routes, axes from failing fire sets; layer 10, 2 dictionaries | B1, B3-behaviour, B4, B7, B7-pool |
| m02 | m01 on approach-window frames only | same |
| m03 | failing-route clustering of approach-window activations: PCA fitted on all routes, failing routes clustered (agglomerative and HDBSCAN), clusters ranked by size times cohesion; no dictionary | same |
| m04 | error-aware embedding (Domino-style): a pass/fail probe on window activations picks the components that separate failure, failing routes clustered in that subspace | same |
| m05 | layer and site sweep of the best of m01 to m04 over 24 layers of `all_tokens` and `driving_queries`, plus `vision_bridge` | same |
| m06 | best so far plus fleet-observable kinematics (the B3-behaviour features) as extra inputs | same |
| m07 | change before failure: window mean minus the route's own early mean, then m03's clustering | same |

| id | date | job | SU | score (top-10 mean best Jaccard) | p vs B3-behaviour / best rival | methods tried |
|---|---|---|---|---|---|---|
| v1 rescored | 2026-11-14 | 41325904 | <0.1 | M1 (capped and raw, `L10_k64_s0`) 0.077; M2 0.000 | vs B3-behaviour: M1 −0.016 [−0.105, 0.082], p 0.59 | 3 |
| m03 | 2026-11-14 | 41325929 | <0.1 | **0.180** (PedestriansOnRoad 0.242, FullyBlocked 0.132, BadParking 0.167) | **+0.087 [0.030, 0.152], p 0.0005** / vs best rival (B7-pool) −0.007 [−0.164, 0.114], p 0.47 | 6 |
| m04 | 2026-11-14 | 41325929 | (same job) | 0.120 (0.140 / 0.092 / 0.129) | +0.027 [−0.010, 0.093], p 0.099 / −0.067, p 0.81 | 6 |
| m07 | 2026-11-14 | 41325929 | (same job) | 0.134 (0.143 / 0.122 / 0.137) | +0.041 [−0.008, 0.148], p 0.048 / −0.053, p 0.63 | 6 |
| m06 (m03 + kinematics) | 2026-11-14 | 41325929 | (same job) | 0.145 (0.196 / 0.088 / 0.149) | +0.051 [−0.003, 0.115], p 0.035 / −0.043, p 0.64 | 6 |

Rivals under the sprint rule (measured, same pool): **B3-behaviour 0.093** (0.082 / 0.054 / 0.143); **B7-pool
`L10_k64_s0` 0.187** (0.200 / 0.333 / 0.028). All dev numbers. m03 to m07 use layer 10 of `driving_queries`, the
approach-window summary, PCA to 32 dimensions and Ward cuts 2, 3 and 5. The cache (job 41320891, 13 min on 4 CPUs,
about 1 SU) holds 1,185 routes, 357 failing. B3-behaviour ran in job 41325903.

| m05 | 2026-11-14 | 41325979 | <0.5 | m03 at 49 site and layer settings. Best: `driving_queries` L7 and L8 **0.253** (PedestriansOnRoad 0.59, FullyBlocked 0.07, BadParking 0.09); most even: L20 0.209 (0.31 / 0.14 / 0.18) and L5 0.189 (0.23 / 0.16 / 0.18); best on FullyBlocked: `all_tokens` L1 0.195 (0.14 / **0.35** / 0.10) | L8 vs B3-behaviour p 0.048; L20 p 0.002; L5 p 0.0005 (exploratory, 55 tried) | 55 |
| m01 | 2026-11-14 | 41325980 | ~0.7 | `L10_k64_s0` 0.187 (0.200 / 0.333 / 0.026), the same axes as B7-pool in effect: enrichment did not reorder the latents that matter; `L10_k32_s0` 0.109 | k64: +0.093 [−0.073, 0.236], p 0.16 | 59 |
| m02 | 2026-11-14 | 41325980 | (same job) | `L10_k64_s0` 0.010; `L10_k32_s0` 0.070. B7's firing statistics need whole routes; 6 frames are too few | k64: p 1.0 | 59 |

Batch 1 is finished and scored (measured, dev, 59 configurations tried). Different layers carry different gaps, so
batch 2 starts from combining layers.

### Approved batch 2 (Chris, 2026-11-14: "move onto the 2nd batch if it wont hog gpu space"), all on CPU

| id | date | job | SU | score (top-10 mean best Jaccard; PedestriansOnRoad / FullyBlocked / BadParking) | p vs B3-behaviour / delta and p vs best rival | methods tried |
|---|---|---|---|---|---|---|
| m08 | 2026-11-14 | 41326946 | <0.1 | `driving_queries` L5+L8+L20 concatenated: **0.306** (0.59 / 0.15 / 0.18); L1+L5+L8+L20: 0.157 (0.15 / 0.13 / 0.19) | L5+8+20: p 0.004 / **+0.119, p 0.13** | 71 |
| m09 | 2026-11-14 | 41326946 | (same job) | axes pooled round-robin from m03 at L8, L20, L5 and `all_tokens` L1: 0.212 (0.38 / 0.07 / 0.18) | p 0.022 / +0.025, p 0.36 | 71 |
| m10 | 2026-11-14 | 41326946 | (same job) | m03 L8 and B7-pool pooled: 0.203 (0.38 / 0.13 / 0.09) | p 0.031 / +0.016, p 0.39 | 71 |
| m12 | 2026-11-14 | 41326946 | (same job) | clustering in place of Ward. L10: average 0.132, complete 0.163, spectral 0.151. L8: average **0.301** (0.59 / 0.05 / 0.26), complete 0.236 (0.27 / 0.21 / 0.22, the most even so far), spectral 0.146 | L8 average: p 0.035 / +0.114, p 0.17; L8 complete: p 0.073 / +0.049, p 0.28 | 71 |
| m13 | 2026-11-14 | 41326946 | (same job) | Ward cuts at L10: 4+6 0.180; 10 0.200 (0.27 / 0.14 / 0.18) | cuts 10: p <0.001 / +0.013, p 0.21 | 71 |
| m11 | 2026-11-14 | 41326947 | ~1.6 (three cache passes) | approach window of 3, 10 or 20 frames (6 before). L10: 3 → 0.183, 10 → 0.246, 20 → **0.310** (0.59 / 0.10 / 0.24). L8: 3 → 0.163, 10 → 0.295, 20 → 0.304 (0.59 / 0.09 / 0.23). Longer windows help | w20 L10: p 0.0005 / +0.123, p 0.13; w20 L8: p 0.0005 / +0.117, p 0.12 | 77 |
| m14 | 2026-11-14 | 41326948 | ~0.6 | a top-64 dictionary trained on 6-frame window frames, then B7-pool and the error-aware ranking: **0.000** for both. B7's statistics fail on 6-frame episodes, as m02 did | p 1.0 | 79 |

Batch 2 finished (measured, dev, 79 configurations tried). Leads: m11 w20 L10 0.310, m08 L5+8+20 0.306, m12 L8
average linkage 0.301. Every lead's margin comes from PedestriansOnRoad (0.59); no method is ahead of B7-pool on
FullyBlocked (0.333). `chance_B1` in reports before 2026-11-15 drew from all routes and read too low (Jerry's agent);
deltas and p values never used it.

### Approved batch 3 (Chris, 2026-11-15: "go on batch 3"), all on CPU

Every row is also compared with **B3-infraction** (m21, below), a proposed second fleet rival. Window `wN` is the last N
captured frames before the failure step.

| id | date | job | SU | score (PedestriansOnRoad / FullyBlocked / BadParking) | p vs B3-behaviour / delta and p vs B3-infraction / vs best rival | methods tried |
|---|---|---|---|---|---|---|
| m21 | 2026-11-15 | 41370706 | <0.1 | **B3-infraction** (rival): one axis per infraction type, failing routes only, largest first: **0.192** (0.35 / 0.06 / 0.16). Twice B3-behaviour's 0.093, level with B7-pool's 0.187 | — | 80 |
| m15 | 2026-11-15 | 41370706, 41370707 | ~1.2 (two cache passes) | L10: w30 0.282, w50 0.272; **L8 w50 0.312** (0.59 / 0.17 / 0.17), w30 0.265. Whole route: L10 0.126, L8 0.227 (0.08 / **0.35** / 0.25) | L8 w50: p 0.014 / +0.119, p 0.14 / p 0.19 | 86 |
| m16 | 2026-11-15 | 41370706, 41370707, 41371173 | <0.1 | L5+8+20: w10 0.247, w20 **0.304** (0.59 / 0.09 / 0.23), w30 0.280, w50 0.259 | w20: p <0.001 / +0.111, p 0.15 / p 0.15 | 90 |
| m17 | 2026-11-15 | 41370706 | (same job) | on w20: Ward cuts 10 0.310 (same as m11 w20); average linkage 0.061, complete 0.078, L5+8+20 average 0.061. Average linkage helped at w6 L8 (m12) and hurts at w20 | cuts 10: p <0.001 / +0.118, p 0.069 / p 0.11 | 94 |
| m18 | 2026-11-15 | 41370706, 41370708 | ~0.4 | for FullyBlocked, on w20: `all_tokens` L0 0.278 (0.59 / 0.13 / 0.11), L1–L3 and `vision_bridge` 0.254 each; B7-pool on w20 0.063 and w50 0.101 (0.07 / 0.20 / 0.03). Nothing beats B7-pool's 0.333 on FullyBlocked except the whole-route L8 summary (m15, 0.35) | `all_tokens` L0: p 0.028 / +0.086, p 0.22 | 101 |
| m19 | 2026-11-15 | 41370706 | (same job) | three layers chosen by pass/fail probe AUROC: `driving_queries` L10, L22, L23 → 0.277; `all_tokens` L14, L15, L17 → 0.254. The AUROCs are ~0.99 because a passing route's window ends at the route's end and a failing route's at the failure, so the probe reads window position, not anything useful; the layer choice is uninformative | 0.277: p 0.010 / +0.084, p 0.19 | 103 |
| m20 | 2026-11-15 | 41370706 | (same job) | pooled round-robin: m11 w20 L10 with `all_tokens` L1 0.310 (unchanged from m11); with B7-pool 0.289 (0.59 / 0.13 / 0.14) | first: p <0.001 / +0.118, p 0.093 | 104 |

Batch 3 finished (measured, dev, 104 configurations tried). The leads stand at about 0.31 (m15 L8 w50 0.312, m11 w20
L10 0.310, m16 w20 0.304). **Against B3-infraction, the stronger fleet rival, every lead is ahead by about +0.11 to
+0.12, p 0.07 to 0.15: not separated on dev.** All of it is PedestriansOnRoad: the leads' pedestrian axis is 13
routes, every one from the gap (Jaccard 0.591, 13 of the gap's 22). A failure-timing check rules out the obvious
artefact: grouping failures by how early they happened scores Jaccard 0.05 or less on every gap (diagnostic,
scoring side). In the first batch 3 report two earlier leads shared names with new runs and one overwrote the other;
m16 w20 was rescored on its own (41371173).


### Jerry's explore loop (`j` methods), H21 pool (2026-11-15)

Second SimLingo dev pool: Jerry's H21 run, all 100 Fail2Drive pairs, seed 24, 200 routes, 52 failing. One layer
only (`driving_queries` L10, approach-window mean, from `results/savio/h24-h25/f2d-features.npz`), so every
fractional layer lands on it. Gaps F2D_CustomObstacles (8 failing), F2D_Wall (5), F2D_PedestriansOnRoad (3); decoys as
batch 1. Its categories were already read by H22 to H25. It can rank and kill methods; on its own it cannot make a
candidate. Cache and kin-only B3-behaviour stand-in from `h21_cache.py`. Rivals: B3-behaviour (kin only), m03 at L10
(Chris's m08 reduced to the one layer available). Rows are written before the scores are read.

| id | date | pool | settings | score (top-10 mean best Jaccard; CustomObstacles / Wall / PedestriansOnRoad) | p vs B3-kin / vs best rival | methods tried (all pools) |
|---|---|---|---|---|---|---|
| j01 | 2026-11-15 | H21 | unwhitened PCA 32, Ward 2/3/5, commit `b8a3e5a` | 0.231 (0.31 / 0.27 / 0.11); chance 0.077 | -0.095 [-0.204, +0.067], p 0.84 / -0.095, p 0.89 | 75 |
| j02 | 2026-11-15 | H21 | cPCA, pre-dims 32, dims 8, alpha picked 0.1, Ward 2/3/5 | 0.297 (0.30 / 0.36 / 0.22); chance 0.079 | -0.029 [-0.136, +0.102], p 0.65 / -0.029, p 0.71 | 75 |
| j03 | 2026-11-15 | H21 | m03 embedding, Ward 8/12/16, size band (5, 6): 2 axes only | 0.108 (0.18 / 0.00 / 0.14); chance 0.028 | -0.217 [-0.413, -0.047], p 0.99 / -0.217, p 0.99 | 75 |
| j04 | 2026-11-15 | H21 | passing-covariance whitening, pre-dims 32, dims 8, ridge 0.02, Ward 2/3/5 | 0.193 (0.24 / 0.14 / 0.20); chance 0.090 | -0.132 [-0.270, +0.043], p 0.92 / -0.132, p 0.97 | 75 |

Rivals on H21 under the sprint rule (measured): **B3-behaviour (kin only) 0.326** (0.46 / 0.33 / 0.18); m03 L10 0.242 (0.23 / 0.17 / 0.33). 4 `j` methods scored on H21; 75 tried in total. No `j` method leads. One route in a 3-route gap moves its Jaccard by about 0.1: j01 and j02 differ by 0 to 5 routes on 8 of their 10 axes and score 0.231 against 0.297. Report `results/h21/report-round5.json`.

B1 drawn from failing routes only, as `src/baselines/random_baseline.py` defines it, is 0.17 to 0.18 for every 10-axis method on H21, not the 0.03 to 0.09 in the chance column above (measured; see `docs/WHAT_BROKE.md`, 2026-11-15). Only B3-kin and j02 are clearly above it.

| id | date | pool | settings | score (top-10 mean best Jaccard; CustomObstacles / Wall / PedestriansOnRoad) | p vs B3-kin / vs best rival | methods tried (all pools) |
|---|---|---|---|---|---|---|
| j05 | 2026-11-15 | H21 | unwhitened PCA 32 on all routes, minus the mean of the 10 nearest passing routes, Ward 2/3/5, commit `675c706` | 0.183 (0.23 / 0.17 / 0.14); chance 0.073, failing-only 0.187 | -0.143 [-0.278, -0.005], p 0.98 / -0.143, p 1.00 | 76 |
| j06 | 2026-11-15 | H21 | j01 after removing the OLS prediction of the activations from the 4 standardised `kin` columns (fit on all routes, no failure label); unwhitened PCA 32, Ward 2/3/5, commit `fa37c30` | 0.246 (0.36 / 0.25 / 0.13); chance 0.082, failing-only 0.181 | -0.079 [-0.194, +0.061], p 0.84 / -0.079, p 0.90 | 77 |
| j07 | 2026-11-15 | H21 | failing routes Ward-cut into 2 strata on standardised `kin` (the B3-kin cut-2 groups, 39 / 13), then j01's unwhitened PCA 32 (all routes) Ward-clustered within each stratum at cuts 2 and 3; 10 axes, stratum 1 first, commit `3046624` | 0.241 (0.31 / 0.27 / 0.14); chance 0.083, failing-only 0.192 | -0.084 [-0.214, +0.143], p 0.72 / -0.084, p 0.75 | 78 |

On H21's one layer (L10), every activation method so far, `j` or m03, scores between failing-only chance (0.18) and 0.30, and the four-number kin rival scores 0.326 (measured, 6 `j` methods scored on H21, 77 tried in total; j06 removes the speed-linear part first and still scores 0.246). L10 was a middling layer on Chris's pool too (m05 sweep), so H21 at L10 is a weak test of an activation method.

j07 (stratify on kin, then cluster activations within each stratum) scores 0.241, the same per category as j01 within noise (0.31 / 0.27 / 0.14 against 0.31 / 0.27 / 0.11), and below B3-kin (measured, 7 `j` methods scored on H21, 78 tried in total). Linear (j06) and hard nonlinear (j07) conditioning on speed both leave L10 activation clusters at 0.24 to 0.25, about 0.05 above failing-only chance.

### Jerry's explore loop (`j` methods), Chris's sprint pool (2026-11-16)

Chris's SimLingo sprint cache (`cache.npz`, 6-frame window, 1185 routes), gaps PedestriansOnRoad, FullyBlocked,
BadParking, decoys as batch 1, scored with `sprint_score.py` under amendment a1 against B3-behaviour, B7-pool, m08 and
B3-infraction. Run by `~/autoresearch/queue/queue.sh` from commit `db3b0a0`, each method at its file's defaults
(`driving_queries`, layers at fractions 5/23, 8/23, 20/23 of depth = L5, L8, L20, window summary). j06 and j07 run
only if the kin diagnostic's max R² is at least 0.25; otherwise they are not tried here. Rows are written before the
scores are read.

| id | date | pool | settings | score (PedestriansOnRoad / FullyBlocked / BadParking) | p vs B3-behaviour / B7-pool / m08 / B3-infraction | methods tried |
|---|---|---|---|---|---|---|
| j04 | 2026-11-16 | sprint | passing-covariance whitening, pre-dims 32, dims 8, ridge default, Ward 2/3/5 | 0.194 (0.24 / 0.16 / 0.18); failing-only chance 0.081 | +0.101, p <0.001 / not scored / -0.112, p 0.91 / +0.002, p 0.50 | 112 |
| j02 | 2026-11-16 | sprint | cPCA, pre-dims 32, dims 8, alpha by eigengap, Ward 2/3/5 | 0.198 (0.27 / 0.15 / 0.17); chance 0.081 | +0.105, p <0.001 / not scored / -0.108, p 0.87 / +0.006, p 0.43 | 113 |
| j03 | 2026-11-16 | sprint | m03 embedding at L5, L8, L20 and `all_tokens` L1, Ward 8/12/16, size band, ranked by cohesion, round-robin | 0.052 (0.03 / 0.00 / 0.13); chance 0.078 | -0.041, p 0.82 / not scored / -0.255, p 0.99 / -0.141, p 0.99 | 114 |
| j05 | 2026-11-16 | sprint | unwhitened PCA 32, minus mean of 10 nearest passing routes, Ward 2/3/5 | **0.284** (0.45 / **0.23** / 0.16); chance 0.078 | +0.191 [+0.062, +0.318], p <0.001 / not scored / -0.022 [-0.192, +0.102], p 0.59 / +0.091 [-0.051, +0.232], p 0.12 | 115 |
| j06 | 2026-11-16 | sprint | gate passed (max kin R² 0.269 at L5): OLS residual on behaviour features, then j01 | 0.165 (0.30 / 0.08 / 0.12); chance 0.083 | +0.072, p 0.015 / not scored / -0.141, p 0.95 / -0.027, p 0.59 | 116 |
| j07 | 2026-11-16 | sprint | gate passed (max kin R² 0.269 at L5): 2 behaviour strata, then j01 within each, cuts 2/3 | 0.196 (0.32 / 0.11 / 0.16); chance 0.083; strata 263 / 94 | +0.102, p <0.001 / not scored / -0.111, p 0.86 / +0.003, p 0.28 | 117 |

Scored 2026-11-16 (measured, dev, 117 tried in total: 104 Chris + 13 `j` tries across both pools). The B7-pool directives
directory was not in the copy, so B7-pool is not a rival in these reports (Chris's B7-pool: 0.187, FullyBlocked
0.333). The rebuilt rivals match Chris's numbers: B3-behaviour 0.093, m08 0.306, B3-infraction 0.192. **No `j` method
leads m08.** j05 is closest (0.284, -0.022 vs m08, p 0.59). Its FullyBlocked best (0.234) is above m08's (0.149)
and m15 L8 w50's (0.17), below `all_tokens` L1 (m05, 0.35) and B7-pool (0.333); it gives up PedestriansOnRoad (0.45
against 0.59). Its result reproduces exactly on a second run. Report and log:
`results/savio/f2d-dev/simlingo/sprint/queue/`, `queue.log`.

j11 (row written before scoring): j05 with each failing route's residual scaled to unit length before Ward, so
clusters form on the direction a failure leaves its local passing neighbours, not on how far. Reason: on the sprint
pool j05 is the closest `j` method to m08, and residual length mixes scene density with failure kind. Same defaults
as j05 (k 10, pre-dims 32, L5+8+20 window; L10 on H21). One change from j05, no other setting tried.

| id | date | pool | settings | score | p vs rivals | methods tried |
|---|---|---|---|---|---|---|
| j11 | 2026-11-16 | sprint | j05 residuals scaled to unit length, Ward 2/3/5, commit `3a0a57f` | 0.187 (0.31 / 0.14 / 0.11); chance 0.082 | B3-behaviour +0.093, p 0.002 / m08 -0.120, p 0.91 / B3-infraction -0.006, p 0.47 | 118 |
| j11 | 2026-11-16 | H21 | same, L10 (CustomObstacles / Wall / PedestriansOnRoad) | 0.261 (0.46 / 0.23 / 0.09); failing-only chance 0.184 | B3-kin -0.064, p 0.73 / m03 L10 +0.019, p 0.30 | 119 |

j11 is worse than j05 on the sprint pool (0.187 against 0.284) and better on H21 (0.261 against 0.183), below the
best rival on both (measured, dev, 119 tried in total). Residual length carries signal on the sprint pool; j11 is
dropped. Grok's j11 and an independent reimplementation (own kNN via scikit-learn) give the same 10 route sets on both
pools.

j12 (rows written before scoring; density/mixture lane): a background model of passing routes only. One unwhitened
PCA 32 on all routes (as j05). A Gaussian mixture (full covariance, `reg_covar` 1e-3 times the mean passing score
variance, 5 inits, seed 0) is fit on passing routes' scores alone, with the component count picked by BIC over 1 to 6
on those passing routes; no failure kind is read. Each failing route's residual is its score minus the
responsibility-weighted mean of the components, not whitened (j04's global whitening and j11's unit length both lost
to j05's raw residual, so residual size is kept). Ward 2/3/5. Reason: tests whether j05's gain comes from a local
background (10 nearest passing routes) or from any background-mode subtraction; if BIC picks 1 component, j12 is a
translation of j01 and Ward gives j01's axes. Same layers as j05 (L5+8+20 window; L10 on H21). One setting, no sweep.

| id | date | pool | settings | score | p vs rivals | methods tried |
|---|---|---|---|---|---|---|
| j12 | 2026-11-16 | sprint | passing-only GMM (BIC 1-6, picked K 5) responsibility-mean residual, PCA 32, Ward 2/3/5, commit `bd3db40` | 0.182 (0.17 / 0.21 / 0.16); failing-only chance 0.081 | B3-behaviour +0.089, p <0.001 / m08 -0.125, p 0.89 / B3-infraction -0.011, p 0.54 | 120 |
| j12 | 2026-11-16 | H21 | same, L10 (picked K 3) (CustomObstacles / Wall / PedestriansOnRoad) | 0.209 (0.29 / 0.25 / 0.09); failing-only chance 0.189 | B3-kin -0.117, p 0.85 / m03 L10 -0.033, p 0.42 | 121 |

j12 is below the best rival on both pools (measured, dev, 121 tried in total: 104 Chris + 17 `j`). On the sprint pool
it keeps j05's FullyBlocked (0.21 against 0.23) but loses PedestriansOnRoad (0.17 against 0.45): a few global
background modes do not do what j05's 10 nearest passing routes do, so j05's gain needs a local background. j12 is
dropped. Grok's j12 and Gemini's independent reimplementation (own PCA and mixture code) give the same K and the same
10 ordered route sets on both pools. A no-try check: j05's axes at k 5 and 20 match its k 10 axes with mean best-match
Jaccard 0.87 / 0.86 (sprint) and 0.94 / 0.89 (H21) (measured, route ids only), so k 10 is not a fragile choice.

j13 (rows written before scoring; density lane, builds on j05): local tangent residual. Same unwhitened PCA 32 on all
routes and the same 10 nearest passing routes per failing route as j05 (k 10, Euclidean in score space). j05's residual
(score minus the neighbours' mean) then has its projection on the top 2 principal directions of those 10 neighbours
(centred on their own mean, SVD) removed, so what is left is the deviation off the local passing manifold rather than
along it. Not whitened, not normalised (residual size kept, as j11 and j12 showed it matters). Ward 2/3/5. Reason:
j12 showed j05's gain needs a local background; local tangent-space methods (Zhang and Zha 2004, LTSA, SIAM J. Sci.
Comput. 26:313-338, verified via Crossref) model the passing neighbourhood as a low-dimensional tangent plane, and
movement along that plane is ordinary scene variation. Kill rule fixed now: dropped if its sprint PedestriansOnRoad is
below j05's 0.45. Same layers as j05 (L5+8+20 window; L10 on H21). One setting (2 directions), no sweep.

| id | date | pool | settings | score | p vs rivals | methods tried |
|---|---|---|---|---|---|---|
| j13 | 2026-11-16 | sprint | j05 residual minus its projection on the top 2 local PCs of its 10 nearest passing routes, PCA 32, Ward 2/3/5, commit `8984004` | 0.218 (0.27 / 0.21 / 0.17); failing-only chance 0.080 | B3-behaviour +0.125, p 0.001 / m08 -0.088, p 0.84 / B3-infraction +0.026, p 0.44 | 122 |
| j13 | 2026-11-16 | H21 | same, L10 (CustomObstacles / Wall / PedestriansOnRoad) | 0.207 (0.24 / 0.18 / 0.20); failing-only chance 0.177 | B3-kin -0.119, p 0.92 / m03 L10 -0.035, p 0.62 | 123 |

j13 is below the best rival on both pools (measured, dev, 123 tried in total: 104 Chris + 19 `j`), and its fixed kill
rule fires: sprint PedestriansOnRoad 0.27 against j05's 0.45. Dropped. The tangent step removes on average 29% of the
residual length (10% of its squared length) on the sprint pool and 36% (15%) on H21 (measured), yet it moves the
sprint cut-3 and cut-5 splits (per-axis Jaccard with j05's axes 0.0 to 0.71 on four of the ten) and costs most of
j05's PedestriansOnRoad. Reading: j05's PedestriansOnRoad gain rests on a Ward split that a small change to the
residual undoes, not on a robust direction. Grok's j13, Gemini's independent reimplementation (scikit-learn
neighbours, its own PCA) and a rerun by the orchestrator give the same 10 ordered route sets on both pools.


j14 (row written before scoring; density/matching lane, builds on j05): matched-control residual. Same layers and
scaling as j05 (L5+8+20, each layer divided by its root-mean-square). Two unwhitened PCA 32 fits on all routes: one on
the approach-window summary (the score space, as j05) and one on the early-route summary (the route's first 6 frames,
before the approach window). Each failing route's 10 nearest passing routes are found in the early-route space, and
their mean window score is subtracted from the failing route's window score. Not whitened, not normalised. Ward
2/3/5. Reason: j05 picks neighbours by the window itself, which already holds the failure, so its neighbours partly
match the failure and subtract some of it; matching on context measured before the failure, as matching estimators
pick controls on pre-treatment covariates (Abadie and Imbens 2006, Econometrica 74:235-267, verified via Crossref),
should remove the scene and keep the failure. Sprint pool only: H21's cache has no early slot (NaN). Kill rule fixed
now: dropped if its sprint score is below j05's 0.284. One setting (k 10), no sweep.

| id | date | pool | settings | score | p vs rivals | methods tried |
|---|---|---|---|---|---|---|
| j14 | 2026-11-16 | sprint | window PCA 32 score minus mean window score of the 10 nearest passing routes in early-route PCA 32, Ward 2/3/5, commit `3f53e08` | 0.133 (0.14 / 0.11 / 0.15); failing-only chance 0.080 | B3-behaviour +0.040, p 0.058 / m08 -0.173, p 0.96 / B3-infraction -0.059, p 0.88 | 124 |

j14 is below every activation rival and its fixed kill rule fires (0.133 against j05's 0.284; measured, dev, 124 tried
in total: 104 Chris + 20 `j`). Dropped. The early-route neighbours share 0.87 of 10 with j05's window neighbours on
average, and subtracting them barely shrinks the residual (mean length 14.9, against 15.3 for the plain distance to
the passing mean and 8.5 for j05; measured). The first 6 frames of a route say little about its approach window, so
j14 is close to plain unwhitened PCA. j05's gain needs neighbours matched on the window itself. Grok's j14 and the
orchestrator's independent reimplementation (scikit-learn neighbours, scipy Ward) give the same 10 ordered route sets.

No-try check (label-free, route ids only, no gap read): refitting on 20 random 80% subsets of the passing routes
(failing routes kept), j05's original top-10 axes are recovered with mean best-match Jaccard 0.90 (share of
axis-resamples at 0.8 or more: 0.89), against m08's 0.78 (0.64) and m11's 0.85 (0.76) (measured, sprint pool; Grok's run and the orchestrator's
independent recompute agree to three decimals for j05 and m08). On H21: j05 0.91 (0.83), m03 L10 0.78 (0.56)
(measured, Grok's run). m08's cut-5 groups move most (mean 0.36 to 0.64 on four axes). So j05's axes are stable to the passing background;
j13's reading above (a fragile Ward split) holds only for changes to the residual itself, not to the background
sample.

j15 (rows written before scoring; density lane, builds on j05): density clusters on j05's residuals in place of Ward.
Same embedding as j05 (unwhitened PCA 32 on all routes, each failing route minus the mean of its 10 nearest passing
routes; L5+8+20 window, L10 on H21). On the failing residuals only: HDBSCAN's hierarchy (Campello, Moulavi and Sander
2013, PAKDD, LNCS 7819:160-172, doi 10.1007/978-3-642-37456-2_14, verified via Crossref) with min_samples 5 (core
distance to the 5th nearest point counting itself) and min_cluster_size 5, Euclidean; single linkage on mutual
reachability, condensed tree, stability of each cluster = sum over its points of (lambda at which the point or its
child cluster leaves) minus (lambda at the cluster's birth). Axes: every non-root cluster of the condensed tree, ranked
by stability (larger size, then lower cluster id, breaks ties), top 10, members = all points of the cluster at its
birth. No Ward, so no repeated axes. Reason: Ward 2/3/5 repeats axes (7 distinct of j05's 10) and forces fixed cut
counts; stability is a label-free own-order ranking under a1. Not Chris's lane: his clustering work is on m08/m11
embeddings; m03 used HDBSCAN on plain PCA ranked by size times cohesion, not on a residual and not by stability. Kill
rule fixed now: dropped if its sprint score is below j05's 0.284. One setting, no sweep.

| id | date | pool | settings | score | p vs rivals | methods tried |
|---|---|---|---|---|---|---|
| j15 | 2026-11-16 | sprint | j05 residual, HDBSCAN condensed tree (min_samples 5, min_cluster_size 5), all clusters ranked by stability, top 10 | 0.063 (0.06 / 0.06 / 0.07); failing-only chance 0.071 | B3-behaviour -0.030, p 0.96 / m08 -0.243, p 1.00 / B3-infraction -0.129, p 1.00 | 125 |
| j15 | 2026-11-16 | H21 | same, L10 (CustomObstacles / Wall / PedestriansOnRoad) | no axes: the tree never splits into two clusters of 5 or more on 52 failing routes; the scorer refuses an empty method (0 by construction) | not scored | 126 |

j15 is below chance and every rival on the sprint pool, and empty on H21 (measured, dev, 126 tried in total: 104 Chris
+ 22 `j`). Its fixed kill rule fires; dropped. The stability ranking picks near-root clusters that single linkage builds
by peeling points off one at a time (316, 339, 295 and 278 of 357 routes) and a few 6-route clusters; nothing at the
20 to 100 route scale where the gaps are. Grok's j15 (own Prim tree and condense walk) and the orchestrator's
independent version (scikit-learn's internal single-linkage and condense code, own stability) find the same 44
clusters with the same stabilities; nine of the ten axes are identical and the tenth differs by one route that sits on
a three-way tie in mutual reachability (both choices valid). Both score 0.063.

No-try check (label-free beyond pass/fail, route ids only; 126 tried in total, unchanged): is j05's residual length a
usable filter? Each passing route's residual against its 10 nearest *other* passing routes (leave-one-out, j05's PCA 32
space) gives a passing reference. Measured: sprint pool, passing median 1.92, 90th percentile 4.18, failing median 8.11,
so 94.4% of failing routes (337 of 357) lie above the passing 90th percentile; H21 (L10), passing 90th percentile 4.62,
failing median 7.62, 100% (52 of 52) above it. The planned j16 (keep only failing routes above the passing 90th
percentile, then j05's Ward) was set to run only if that share fell between 20% and 80%. It does not, so the filter
would drop almost nothing: j16 is not run and costs no try. Reading: almost every failing route sits far from its
passing neighbours, consistent with m19's note that failing windows are told apart from passing ones by where they end,
so residual size marks "failing", not which failure. Script `/tmp/ar-r75/diag.py`; it asserts its failing residual
lengths equal j05's embedding.

j09 and j10 (rows written before scoring; temporal lane, the first `j` methods on the frame sequence rather than a
window mean). The H21 per-frame file `results/savio/f2d-all/frames.npz` landed 2026-11-16 (Savio job 41402579, Jerry's
H21 shards, `frames_pool.py`: `driving_queries`, layers 5/8/10/20, last 50 frames before failure, 200 routes, 52
failing). Both at their defaults, no sweep: layer 8, every valid frame scaled by one root-mean-square, unwhitened PCA 16,
one diagonal Gaussian HMM fit on all routes with S chosen by BIC from {4, 6, 8}. j09 embeds each failing route by the
Hellinger map of its state occupancy and transitions (`j09_hmm.py`); j10 by the emission-mean Fisher score
(Jaakkola and Haussler 1998; `j10_hmmfisher.py`, `080120a`). Both Ward 2/3/5, top 10 in the method's own order.
No-try diagnostic first (`frames_diag.py`, frames file only, label-free beyond pass/fail; measured): BIC picks S 8 (the
top of the grid), largest state share 0.22, longest expected dwell 34 frames, |Spearman rho| of each embedding's
length and first PC against stop length 0.15 to 0.28 (flag at 0.5), so neither is flagged as a stop-length detector.
Rule fixed now: each is carried to the sprint pool when Chris's `frames.npz` lands unless its H21 score is below
failing-only chance; H21 alone cannot make a candidate. Scored with `frames_queue.sh` (POOL h21), rivals B3-kin and
m03 L10.

| id | date | pool | settings | score (top-10 mean best Jaccard; CustomObstacles / Wall / PedestriansOnRoad) | p vs B3-kin / vs m03 L10 / vs m08 L5+8+20 | methods tried (all pools) |
|---|---|---|---|---|---|---|
| j09 | 2026-11-16 | H21 | HMM over the last 50 frames, L8, PCA 16, S 8 by BIC, Hellinger occupancy + transitions, Ward 2/3/5 | **0.331** (0.31 / 0.40 / 0.29); failing-only chance 0.185 | +0.006 [-0.110, +0.148], p 0.45 / +0.089, p 0.17 / +0.110 [-0.174, +0.332], p 0.15 | 127 |
| j10 | 2026-11-16 | H21 | j09's model, emission-mean Fisher score, Ward 2/3/5 | 0.133 (0.18 / 0.14 / 0.08); failing-only chance 0.189 | p 1.00 / p 0.96 / not scored | 128 |

Rivals on H21 now include Chris's m08 at its own layers (L5+8+20, 6-frame window), built from the multi-layer H21 cache
`results/savio/f2d-all/cache.npz` (same Savio job) with `cache_methods.py --method m03 --layer 5 8 20 --name m08`:
0.221 (0.29 / 0.18 / 0.20), below m03 at L10 (0.242) on this pool (measured). j09 is the first `j` method above every
H21 rival, but against B3-kin it is a tie (+0.006, interval spans zero); measured, dev, one seed, 128 tried in total
(104 Chris + 24 `j`). H21 alone cannot make a candidate. j10 is below failing-only chance; its rule drops it. j09 is
carried to the sprint pool as soon as Chris's `frames.npz` exists. No-try check (label-free, route ids only): refitting
j09 with KMeans seeds 1 to 10 gives S 8 every time and recovers the seed-0 axes with mean best-match Jaccard 0.94
(share of axes at 0.8 or more 0.89); seed 0 is in the highest-likelihood basin, shared with seeds 1, 5, 8 and 10. Only
the 10th axis (6 routes) moves much (mean 0.70). Script `/tmp/ar-r89/seedstab.py`; it asserts seed 0 rebuilds the
stored axes. Reports in `results/h21/sprint/frames/` (`j09-report-m08.json` adds the m08 rival; its p values differ from
the queue report's by up to 0.008 from bootstrap draws).
Independent check: a Grok worker wrote j09 again from a written specification without opening `j09_hmm.py`
(`/tmp/ar-j09/grok/j09g.py`, own log-space forward-backward and EM). Rerun by the orchestrator, it gives the same ten
ordered axes and the same BIC values to about 1e-9.
Overlap check (method outputs only, no gap names): mean best-match Jaccard of j09's ten axes against B3-kin's is 0.58,
against m03 L10's 0.43 and against m08's 0.36 (measured). j09's groups sit closer to the behaviour rival's than to the
activation leads', so part of what it reads on H21 is likely how the car moved. The diagnostic's stop-length check
(|rho| 0.15 to 0.28) did not flag this; B3-kin also uses speed and stationary share.
Kin-variance check (no try; reads only `kin`, pass/fail and each method's stored axes): share of the four
standardised kin columns' variance over the 52 failing routes that each method's 5-group Ward cut explains (eta squared;
permuted-label null mean 0.08, 95th percentile 0.15 to 0.16). Measured: B3-kin 0.82, j05 0.65, j09 0.60, m08 0.44,
m03 L10 0.33. j09's ten axes hold 7 distinct groups (the 10-route group repeats three times, the 18-route group
twice, as Ward 2/3/5 nests); the repeated 10-route group is the stopped one (mean speed z -1.34, stationary share z
+1.31) and the 18-route group the fast one (speed z +0.94). So most of j09's split on H21 is a speed split, which fits
its tie with B3-kin. j06 (kin removed before clustering) scored lower on H21 (0.246), so removing behaviour is not the
obvious fix; the open test is whether j09 still beats B3-behaviour on Chris's pool, where B3-behaviour is weak (0.093).
Script `/tmp/ar-r90/kinsplit.py`.

### Replication on H21 (shared plan track C, 2026-11-16)

Every current lead rescored unchanged, at the settings it led with on Chris's sprint pool, on the H21 multi-layer cache
(`results/savio/f2d-all/cache.npz`, Savio job 41402579: 200 routes, 52 failing, 24 layers, 6-frame window). Nothing is
tuned to H21. The 6-frame cache cannot give the 20- and 50-frame windows, so those are rebuilt from the H21 per-frame
file (`results/savio/f2d-all/frames.npz`, last 50 frames before failure, layers 5/8/10/20) as the mean of the last
W frames; rebuilt at W = 6 it matches the cache's own window slot to float16 rounding (max abs difference 0.016 on a
mean magnitude of 0.23, measured), so W = 20 and 50 are the same slice `cache_pool.py --window W` would take. Methods run
by `cache_methods.py` and `j05_knnresid.py` unchanged; script `/tmp/ar-r95/derive.py`. Gaps CustomObstacles / Wall /
PedestriansOnRoad, decoys as batch 1, rivals B3-kin (primary), m03 L10 and m08. H21 limits: one seed, small
categories, categories already read by H22 to H25; it can rank and kill, not make a candidate. Each row counts as a
try. Rows written before the scores are read, except m08, whose score was read in round 89 as a rival without a try.

| id | date | pool | settings | score (CustomObstacles / Wall / PedestriansOnRoad) | p vs B3-kin / m03 L10 / m08 | methods tried |
|---|---|---|---|---|---|---|
| m08 | 2026-11-16 | H21 | m03 on `driving_queries` L5+8+20, 6-frame window, PCA 32, Ward 2/3/5 (scored round 89, counted now) | 0.221 (0.29 / 0.18 / 0.20); failing-only chance 0.181 | -0.104, p 0.84 / -0.021, p 0.47 / — | 129 |
| m15 | 2026-11-16 | H21 | m03 on L8, 50-frame window (rebuilt from frames), PCA 32, Ward 2/3/5 | 0.210 (0.18 / 0.11 / 0.33); failing-only chance 0.185 | -0.116, p 0.86 / -0.032, p 0.99 / -0.012, p 0.61 | 130 |
| m11 | 2026-11-16 | H21 | m03 on L10, 20-frame window (rebuilt from frames), PCA 32, Ward 2/3/5 | 0.247 (0.25 / 0.16 / 0.33); failing-only chance 0.181 | -0.079, p 0.79 / +0.005, p 0.48 / +0.025, p 0.55 | 131 |
| m12 | 2026-11-16 | H21 | m03 on L8, 6-frame window, PCA 32, average linkage 2/3/5 | 0.203 (0.17 / 0.11 / 0.33); failing-only chance 0.163 | -0.122, p 0.88 / -0.039, p 1.00 / -0.018, p 0.62 | 132 |
| m16 | 2026-11-16 | H21 | m03 on L5+8+20, 20-frame window (rebuilt from frames), PCA 32, Ward 2/3/5 | 0.222 (0.21 / 0.13 / 0.33); failing-only chance 0.183 | -0.103, p 0.84 / -0.020, p 0.90 / +0.001, p 0.59 | 133 |
| j05 | 2026-11-16 | H21 | j05 at its file defaults (L5+8+20, 6-frame window, PCA 32, k 10, Ward 2/3/5) | 0.202 (0.25 / 0.16 / 0.20); failing-only chance 0.183 | -0.123, p 0.88 / -0.040, p 0.56 / -0.019, p 0.84 | 134 |

Scored 2026-11-16 by the orchestrator (measured, dev, H21 pool; 134 tried in total: 104 Chris + 30 `j`-loop tries, 19
of them on H21). **No lead replicates on H21.** All six score 0.20 to 0.25, within 0.02 to 0.07 of failing-only chance
(0.16 to 0.19), and all sit 0.08 to 0.12 below the four-number behaviour rival B3-kin (0.326; p 0.79 to 0.88, so not
separable either way with 3 to 8 failures per category). The order among them is not the sprint pool's: m11 (L10 w20)
is highest at 0.247, m15 (the sprint's best single layer, L8 w50) 0.210, m12 0.203. Longer windows do not help on H21
(m16 w20 0.222 against m08 w6 0.221). j09 (0.331, HMM over frames) remains the only method level with B3-kin here.
A structural reading (method outputs only): for the five m leads, Ward or average cut 2 on H21 splits 47 to 51 of
the 52 failing routes from 1 to 5, and later cuts mostly peel off 1 to 4 more, so most of their top 10 is either
near-whole-pool or near-singleton and scores close to failing-only chance by construction. j05 splits more evenly
(35 / 17) and still scores 0.202. Reports `results/h21/sprint/repl/`.

### A2 rescore on H21 (Chris's request in `a2_rescore.sh`, 2026-11-16)

Every method logged on H21 is rerun under amendment A2 (prereg §8) at its recorded settings, and so are its rivals:
B3-kin (`h21_cache.py`, now using `cache_methods.axes_from`) and m03 L10. B3-infraction (`b3_infractions.py` on
`results/savio/f2d-all/cache.npz`) is the reported rival. A rescore is not a try, so the total stays 159 (104 + 25 Chris
batch 4 rows + 30 `j`-loop). Reproduction check: for every method clustered through `axes_from`, the distinct A1 axes are
exactly the first axes of the A2 list. j03 and j07 have their own cut loops, and their A2 axes equal their A1 axes.
j15 still gives no axes. The check passed for all 19 methods, including the HMM methods j09 and j10. The worker ran
the reruns (Codex, `results/h21/a2/`). I reran the scorer for j09, m11 and m08 and the rivals, with identical results.
Measured, dev, H21 pool; limits as above (one seed, 3 to 8 failures per category, categories already read).

| id | A1 | **A2** (CustomObstacles / Wall / PedestriansOnRoad) | failing-only chance | A2 Δ, p vs B3-kin / m03 L10 / B3-infraction |
|---|---|---|---|---|
| j09 | 0.331 | **0.331** (0.31 / 0.40 / 0.29) | 0.176 | +0.006, p 0.46 / +0.080, p 0.18 / +0.023, p 0.29 |
| j02 | 0.297 | 0.297 (0.30 / 0.36 / 0.22) | 0.176 | -0.029, p 0.65 / +0.046, p 0.22 / -0.011, p 0.40 |
| m11 | 0.247 | 0.281 (0.29 / 0.22 / 0.33) | 0.178 | -0.045, p 0.73 / +0.030, p 0.08 / -0.027, p 0.65 |
| m08 | 0.221 | 0.272 (0.30 / 0.19 / 0.33) | 0.177 | -0.054, p 0.67 / +0.021, p 0.12 / -0.036, p 0.58 |
| j11 | 0.261 | 0.261 (0.46 / 0.23 / 0.09) | 0.187 | -0.064, p 0.79 / +0.010, p 0.33 / -0.047, p 0.61 |
| j06 | 0.246 | 0.252 (0.36 / 0.25 / 0.14) | 0.183 | -0.073, p 0.77 / +0.001, p 0.33 / -0.056, p 0.59 |
| j13 | 0.207 | 0.244 (0.30 / 0.23 / 0.20) | 0.180 | -0.082, p 0.88 / -0.007, p 0.39 / -0.064, p 0.77 |
| j07 | 0.241 | 0.241 (0.31 / 0.27 / 0.14) | 0.174 | -0.084, p 0.77 / -0.010, p 0.36 / -0.067, p 0.65 |
| j05 (repl., L5+8+20) | 0.202 | 0.236 (0.29 / 0.22 / 0.20) | 0.182 | -0.089, p 0.85 / -0.015, p 0.46 / -0.072, p 0.78 |
| j01 | 0.231 | 0.231 (0.31 / 0.27 / 0.11) | 0.174 | -0.095, p 0.84 / -0.021, p 0.36 / -0.078, p 0.67 |
| j05 (L10) | 0.183 | 0.222 (0.27 / 0.25 / 0.14) | 0.175 | -0.104, p 0.94 / -0.029, p 0.50 / -0.086, p 0.85 |
| m16 | 0.222 | 0.222 (0.21 / 0.13 / 0.33) | 0.184 | -0.103, p 0.85 / -0.029, p 0.95 / -0.086, p 0.79 |
| m15 | 0.210 | 0.217 (0.20 / 0.12 / 0.33) | 0.171 | -0.109, p 0.87 / -0.034, p 0.98 / -0.091, p 0.80 |
| m12 | 0.203 | 0.214 (0.19 / 0.12 / 0.33) | 0.151 | -0.111, p 0.87 / -0.037, p 1.00 / -0.094, p 0.81 |
| j12 | 0.209 | 0.209 (0.29 / 0.25 / 0.09) | 0.178 | -0.117, p 0.91 / -0.042, p 0.44 / -0.099, p 0.79 |
| j04 | 0.193 | 0.193 (0.24 / 0.14 / 0.20) | 0.174 | -0.132, p 0.93 / -0.058, p 0.65 / -0.115, p 0.87 |
| j10 | 0.133 | 0.137 (0.19 / 0.14 / 0.08) | 0.178 | -0.188, p 1.00 / -0.114, p 0.97 / -0.171, p 1.00 |
| j03 | 0.108 | 0.108 (0.18 / 0.00 / 0.14) | 0.097 | -0.217, p 1.00 / -0.143, p 0.92 / -0.200, p 0.99 |
| j15 | no axes | 0 (no axes) | — | — |

Rivals under A2 (measured): **B3-kin 0.326** (0.46 / 0.33 / 0.18), unchanged from A1. **B3-infraction 0.308**
(0.36 / 0.23 / 0.33). m03 L10 0.251 (A1 0.242). 159 tried in total. A2 raises the multi-cut m leads by 0.03 to 0.05
(m11 0.247 to 0.281, m08 0.221 to 0.272), because under A1 they had only 7 distinct axes in their top 10. It does not
change the H21 conclusion. No lead from the sprint pool reaches B3-kin or B3-infraction on H21. j09 is level with
B3-kin (+0.006, p 0.46) and with B3-infraction (+0.023, p 0.29); it is not separable from either. Reports
`results/h21/a2/report-<id>.json`.


### Amendment A2 (2026-11-16): distinct axes, B3-infraction reported

`docs/prereg-fail2drive.md` §8, `CONFLICTS.md` C40, tag `f2d-sprint-a2`.
- Repeated axes no longer use up the top 10.
- Cut-based clustering continues past its last cut until it has 10 distinct axes.
- B3-infraction is compared with every method, but has no pass bar and is not part of the best rival.
- Every logged method is rescored on this pool by `a2_rescore.sh`, from its own recorded settings. Rescores are not
  tries.
- The H21 rows need H21's caches, which only Jerry's account can read; issue 9 asks Jerry's side to rescore them.

Rescored 2026-11-16 by jobs 41406567 (m) and 41406568 (j), about 0.1 SU, all CPU. Measured, dev, 134 tried in total;
rescores are not tries.

**Rivals under A2.**

| rival | A1 | A2 | PedestriansOnRoad / FullyBlocked / BadParking | distinct axes |
|---|---:|---:|---|---:|
| B3-behaviour | 0.093 | **0.189** | 0.37 / 0.06 / 0.14 | 10 |
| B7-pool | 0.187 | 0.187 | 0.20 / 0.33 / 0.03 | 10 |
| B3-infraction | 0.192 | 0.192 | 0.35 / 0.06 / 0.16 | 8 (8 infraction types) |

- **B3-behaviour doubles.** Its A1 top 10 repeated groups. With distinct axes it finds a 0.37 pedestrian group, so the
  primary rival is now level with B7-pool and B3-infraction.
- **Most leads rise a little.** The biggest gains:
  - m12 (L8, average linkage, w6): 0.301 to **0.370** (0.59 / 0.26 / 0.26).
  - m16 at w30: 0.280 to 0.332.
  - The m05 sweep at L7: 0.253 to 0.303.
  - j06: 0.165 to 0.297.
- **Every lead's margin over B3-behaviour is now about +0.11 to +0.18, at p 0.06 to 0.13.** No dev lead is separated
  from the primary rival. Under A1, the leads were at p ≤ 0.01 against a rival that was penalised by its own
  repeats.

One row per method file. `dir` is under `results/savio/f2d-dev/simlingo/sprint/a2/`. Each comparison column gives the
delta and one-sided p. j rows' A1 scores are from the j section above. batch3-fix's row is the same run as batch3's
m16 w20 row, so it is left out.

| dir | method | A1 | A2 | per gap | distinct axes | vs B3-behaviour | vs B7-pool | vs B3-infraction |
| batch2 | method_m03_layer_8_cluster_average | 0.301 | 0.370 | 0.59 / 0.26 / 0.26 | 10 | +0.181, p 0.081 | +0.183, p 0.035 | +0.178, p 0.087 |
| batch3-w30 | method_m03_layer_5_8_20 | 0.280 | 0.332 | 0.59 / 0.12 / 0.29 | 10 | +0.143, p 0.059 | +0.145, p 0.067 | +0.139, p 0.067 |
| batch2 | method_m03_layer_5_8_20 | 0.306 | 0.325 | 0.59 / 0.20 / 0.18 | 10 | +0.136, p 0.069 | +0.138, p 0.070 | +0.132, p 0.077 |
| batch3-w50 | method_m03_layer_5_8_20 | 0.259 | 0.321 | 0.59 / 0.09 / 0.28 | 10 | +0.132, p 0.093 | +0.134, p 0.082 | +0.129, p 0.100 |
| batch3 | m20-w20L10+B7 | 0.289 | 0.321 | 0.59 / 0.13 / 0.24 | 10 | +0.132, p 0.059 | +0.134, p 0.069 | +0.128, p 0.080 |
| batch3-w30 | method_m03_layer_8 | 0.265 | 0.317 | 0.59 / 0.11 / 0.25 | 10 | +0.128, p 0.104 | +0.130, p 0.098 | +0.125, p 0.116 |
| batch2-w20 | method_m03_layer_8 | 0.304 | 0.316 | 0.59 / 0.11 / 0.25 | 10 | +0.127, p 0.078 | +0.129, p 0.088 | +0.123, p 0.085 |
| batch3-w50 | method_m03_layer_8 | 0.312 | 0.312 | 0.59 / 0.17 / 0.17 | 10 | +0.123, p 0.091 | +0.124, p 0.086 | +0.119, p 0.101 |
| batch2-w20 | method_m03 | 0.310 | 0.310 | 0.59 / 0.10 / 0.24 | 10 | +0.121, p 0.099 | +0.123, p 0.117 | +0.118, p 0.117 |
| batch3 | m20-w20L10+atL1 | 0.310 | 0.310 | 0.59 / 0.10 / 0.24 | 10 | +0.121, p 0.074 | +0.123, p 0.088 | +0.118, p 0.096 |
| batch3 | method_m03_cuts_10 | 0.310 | 0.310 | 0.59 / 0.10 / 0.24 | 10 | +0.121, p 0.056 | +0.123, p 0.062 | +0.118, p 0.075 |
| batch3-w50 | method_m03 | 0.272 | 0.308 | 0.59 / 0.08 / 0.25 | 10 | +0.119, p 0.130 | +0.121, p 0.092 | +0.115, p 0.130 |
| batch3-w30 | method_m03 | 0.282 | 0.306 | 0.59 / 0.09 / 0.24 | 10 | +0.117, p 0.090 | +0.118, p 0.089 | +0.113, p 0.106 |
| batch3 | method_m03_layer_5_8_20 | 0.306 | 0.304 | 0.59 / 0.09 / 0.23 | 10 | +0.115, p 0.074 | +0.117, p 0.074 | +0.111, p 0.092 |
| m05 | method_m03_site_driving_queries_layer_7 | 0.253 | 0.303 | 0.59 / 0.07 / 0.25 | 10 | +0.114, p 0.172 | +0.115, p 0.149 | +0.110, p 0.171 |
| j | j06-driving_queries-L5+8+20-window | 0.165 | 0.297 | 0.65 / 0.08 / 0.16 | 10 | +0.108, p 0.088 | +0.110, p 0.089 | +0.104, p 0.100 |
| batch2-w10 | method_m03_layer_8 | 0.295 | 0.295 | 0.59 / 0.14 / 0.16 | 10 | +0.106, p 0.143 | +0.108, p 0.131 | +0.103, p 0.170 |
| j | j05-driving_queries-L5+8+20-window | 0.284 | 0.284 | 0.45 / 0.23 / 0.16 | 10 | +0.095, p 0.062 | +0.097, p 0.076 | +0.091, p 0.070 |
| batch3 | method_m03_auto-layers_3 | 0.277 | 0.282 | 0.59 / 0.12 / 0.13 | 10 | +0.093, p 0.158 | +0.095, p 0.145 | +0.090, p 0.172 |
| batch3 | method_m03_site_all_tokens_auto-layers_3 | 0.254 | 0.278 | 0.59 / 0.13 / 0.11 | 10 | +0.089, p 0.198 | +0.091, p 0.113 | +0.086, p 0.214 |
| batch3 | method_m03_site_all_tokens_layer_0 | 0.278 | 0.278 | 0.59 / 0.13 / 0.11 | 10 | +0.089, p 0.214 | +0.091, p 0.120 | +0.086, p 0.225 |
| batch3 | method_m03_site_all_tokens_layer_1 | 0.254 | 0.278 | 0.59 / 0.13 / 0.11 | 10 | +0.089, p 0.201 | +0.091, p 0.114 | +0.086, p 0.213 |
| batch3 | method_m03_site_all_tokens_layer_2 | 0.254 | 0.278 | 0.59 / 0.13 / 0.11 | 10 | +0.089, p 0.201 | +0.091, p 0.114 | +0.086, p 0.214 |
| batch3 | method_m03_site_all_tokens_layer_3 | 0.254 | 0.278 | 0.59 / 0.13 / 0.11 | 10 | +0.089, p 0.196 | +0.091, p 0.112 | +0.086, p 0.205 |
| batch3 | method_m03_site_vision_bridge | 0.254 | 0.278 | 0.59 / 0.13 / 0.11 | 10 | +0.089, p 0.204 | +0.091, p 0.117 | +0.086, p 0.217 |
| m05 | method_m03_site_driving_queries_layer_8 | 0.253 | 0.275 | 0.59 / 0.14 / 0.09 | 10 | +0.086, p 0.194 | +0.087, p 0.175 | +0.082, p 0.222 |
| batch3 | method_m03_layer_5_8_20_cluster_average | 0.061 | 0.269 | 0.68 / 0.05 / 0.07 | 10 | +0.080, p 0.217 | +0.081, p 0.162 | +0.076, p 0.233 |
| m05 | method_m03_site_driving_queries_layer_11 | 0.224 | 0.266 | 0.59 / 0.11 / 0.09 | 10 | +0.077, p 0.230 | +0.079, p 0.192 | +0.073, p 0.255 |
| batch3-w10 | method_m03_layer_5_8_20 | 0.247 | 0.263 | 0.59 / 0.08 / 0.11 | 10 | +0.074, p 0.238 | +0.076, p 0.186 | +0.070, p 0.260 |
| batch2-w10 | method_m03 | 0.246 | 0.253 | 0.59 / 0.07 / 0.10 | 10 | +0.064, p 0.300 | +0.066, p 0.238 | +0.060, p 0.322 |
| batch3 | method_m03_cluster_average | 0.061 | 0.240 | 0.59 / 0.05 / 0.07 | 10 | +0.051, p 0.378 | +0.053, p 0.286 | +0.047, p 0.386 |
| batch2 | method_m03_layer_8_cluster_complete | 0.236 | 0.236 | 0.27 / 0.21 / 0.22 | 10 | +0.047, p 0.386 | +0.049, p 0.224 | +0.044, p 0.382 |
| j | j13-driving_queries-L5+8+20-window | 0.218 | 0.236 | 0.27 / 0.21 / 0.23 | 10 | +0.047, p 0.232 | +0.049, p 0.154 | +0.044, p 0.252 |
| m05 | method_m03_site_all_tokens_layer_1 | 0.195 | 0.228 | 0.20 / 0.35 / 0.13 | 10 | +0.039, p 0.406 | +0.041, p 0.236 | +0.036, p 0.409 |
| batch3 | method_m03_summary_route_layer_8 | 0.227 | 0.227 | 0.08 / 0.35 / 0.25 | 10 | +0.038, p 0.420 | +0.040, p 0.289 | +0.035, p 0.422 |
| m05 | method_m03_site_driving_queries_layer_5 | 0.189 | 0.225 | 0.26 / 0.18 / 0.24 | 10 | +0.036, p 0.292 | +0.038, p 0.295 | +0.033, p 0.282 |
| batch2 | m09 | 0.212 | 0.212 | 0.38 / 0.07 / 0.18 | 10 | +0.023, p 0.414 | +0.025, p 0.372 | +0.019, p 0.433 |
| m05 | method_m03_site_driving_queries_layer_9 | 0.195 | 0.209 | 0.25 / 0.22 / 0.16 | 10 | +0.021, p 0.350 | +0.022, p 0.350 | +0.017, p 0.355 |
| m05 | method_m03_site_driving_queries_layer_20 | 0.209 | 0.209 | 0.31 / 0.14 / 0.18 | 10 | +0.020, p 0.371 | +0.022, p 0.357 | +0.017, p 0.370 |
| m05 | method_m03_site_driving_queries_layer_2 | 0.201 | 0.204 | 0.27 / 0.17 / 0.16 | 10 | +0.015, p 0.517 | +0.017, p 0.364 | +0.012, p 0.523 |
| m05 | method_m03_site_all_tokens_layer_15 | 0.102 | 0.203 | 0.15 / 0.35 / 0.11 | 10 | +0.014, p 0.476 | +0.016, p 0.321 | +0.010, p 0.474 |
| batch2 | m10 | 0.203 | 0.203 | 0.38 / 0.13 / 0.09 | 10 | +0.014, p 0.470 | +0.016, p 0.392 | +0.010, p 0.499 |
| m05 | method_m03_site_driving_queries_layer_3 | 0.129 | 0.202 | 0.18 / 0.18 / 0.25 | 10 | +0.013, p 0.496 | +0.015, p 0.415 | +0.010, p 0.482 |
| batch2 | method_m03_cuts_10 | 0.200 | 0.200 | 0.27 / 0.15 / 0.18 | 10 | +0.011, p 0.315 | +0.013, p 0.209 | +0.007, p 0.335 |
| batch2 | method_m03_cuts_4_6 | 0.180 | 0.200 | 0.27 / 0.15 / 0.18 | 10 | +0.011, p 0.401 | +0.013, p 0.315 | +0.007, p 0.425 |
| m05 | method_m03_site_all_tokens_layer_23 | 0.106 | 0.200 | 0.14 / 0.35 / 0.10 | 10 | +0.011, p 0.466 | +0.013, p 0.295 | +0.007, p 0.485 |
| j | j02-driving_queries-L5+8+20-window | 0.198 | 0.198 | 0.27 / 0.15 / 0.17 | 10 | +0.009, p 0.398 | +0.011, p 0.381 | +0.006, p 0.422 |
| m05 | method_m03_site_all_tokens_layer_11 | 0.078 | 0.198 | 0.14 / 0.35 / 0.10 | 10 | +0.009, p 0.488 | +0.011, p 0.338 | +0.005, p 0.498 |
| batch2 | method_m03_layer_1_5_8_20 | 0.157 | 0.198 | 0.27 / 0.13 / 0.19 | 10 | +0.009, p 0.478 | +0.010, p 0.359 | +0.005, p 0.494 |
| m05 | method_m03_site_driving_queries_layer_1 | 0.141 | 0.196 | 0.27 / 0.07 / 0.25 | 10 | +0.008, p 0.501 | +0.009, p 0.403 | +0.004, p 0.507 |
| j | j07-driving_queries-L5+8+20-window | 0.196 | 0.196 | 0.32 / 0.11 / 0.16 | 8 | +0.007, p 0.281 | +0.008, p 0.294 | +0.003, p 0.301 |
| j | j04-driving_queries-L5+8+20-window | 0.194 | 0.194 | 0.24 / 0.16 / 0.18 | 10 | +0.005, p 0.416 | +0.007, p 0.384 | +0.002, p 0.429 |
| m05 | method_m03_site_all_tokens_layer_16 | 0.176 | 0.191 | 0.12 / 0.35 / 0.10 | 10 | +0.002, p 0.459 | +0.004, p 0.284 | -0.002, p 0.459 |
| m05 | method_m03_site_vision_bridge | 0.171 | 0.190 | 0.09 / 0.35 / 0.13 | 10 | +0.001, p 0.499 | +0.002, p 0.388 | -0.003, p 0.513 |
| m05 | method_m03_site_all_tokens_layer_21 | 0.181 | 0.189 | 0.11 / 0.35 / 0.10 | 10 | +0.001, p 0.528 | +0.002, p 0.393 | -0.003, p 0.536 |
| m05 | method_m03_site_all_tokens_layer_18 | 0.175 | 0.189 | 0.10 / 0.35 / 0.11 | 10 | +0.000, p 0.504 | +0.002, p 0.349 | -0.003, p 0.511 |
| m05 | method_m03_site_all_tokens_layer_7 | 0.079 | 0.189 | 0.11 / 0.35 / 0.10 | 10 | +0.000, p 0.505 | +0.002, p 0.364 | -0.003, p 0.514 |
| m05 | method_m03_site_all_tokens_layer_9 | 0.080 | 0.189 | 0.11 / 0.35 / 0.10 | 10 | -0.000, p 0.504 | +0.002, p 0.361 | -0.004, p 0.514 |
| m05 | method_m03_site_all_tokens_layer_19 | 0.094 | 0.189 | 0.12 / 0.35 / 0.09 | 10 | -0.000, p 0.533 | +0.002, p 0.422 | -0.004, p 0.541 |
| b7 | m01-L10_k64_s0 | 0.187 | 0.187 | 0.20 / 0.33 / 0.03 | 10 | -0.002, p 0.580 | -0.001, p 1.000 | -0.006, p 0.605 |
| j | j11-driving_queries-L5+8+20-window | 0.187 | 0.187 | 0.31 / 0.14 / 0.11 | 10 | -0.002, p 0.442 | -0.001, p 0.400 | -0.006, p 0.461 |
| batch2 | method_m03_cluster_average | 0.132 | 0.186 | 0.27 / 0.05 / 0.23 | 10 | -0.003, p 0.600 | -0.001, p 0.528 | -0.006, p 0.618 |
| m05 | method_m03_site_all_tokens_layer_0 | 0.081 | 0.185 | 0.10 / 0.35 / 0.10 | 10 | -0.004, p 0.508 | -0.002, p 0.384 | -0.007, p 0.518 |
| m05 | method_m03_site_all_tokens_layer_6 | 0.080 | 0.185 | 0.10 / 0.35 / 0.10 | 10 | -0.004, p 0.515 | -0.002, p 0.395 | -0.007, p 0.524 |
| batch2-w3 | method_m03 | 0.183 | 0.183 | 0.23 / 0.14 / 0.18 | 10 | -0.005, p 0.613 | -0.004, p 0.495 | -0.009, p 0.614 |
| m05 | method_m03_site_driving_queries_layer_17 | 0.183 | 0.183 | 0.24 / 0.14 / 0.16 | 10 | -0.006, p 0.622 | -0.004, p 0.471 | -0.010, p 0.620 |
| m05 | method_m03_site_all_tokens_layer_14 | 0.169 | 0.183 | 0.09 / 0.35 / 0.11 | 10 | -0.006, p 0.547 | -0.005, p 0.433 | -0.010, p 0.552 |
| m05 | method_m03_site_all_tokens_layer_22 | 0.081 | 0.182 | 0.10 / 0.35 / 0.09 | 10 | -0.007, p 0.516 | -0.005, p 0.385 | -0.010, p 0.521 |
| j | j12-driving_queries-L5+8+20-window | 0.182 | 0.182 | 0.17 / 0.21 / 0.16 | 10 | -0.007, p 0.439 | -0.005, p 0.393 | -0.011, p 0.466 |
| batch1 | m07 | 0.134 | 0.181 | 0.23 / 0.16 / 0.16 | 10 | -0.008, p 0.517 | -0.006, p 0.404 | -0.011, p 0.537 |
| batch1 | m03 | 0.180 | 0.180 | 0.24 / 0.13 / 0.17 | 10 | -0.008, p 0.622 | -0.007, p 0.464 | -0.012, p 0.629 |
| m05 | method_m03_site_driving_queries_layer_10 | 0.180 | 0.180 | 0.24 / 0.13 / 0.17 | 10 | -0.008, p 0.625 | -0.007, p 0.499 | -0.012, p 0.637 |
| m05 | method_m03_site_all_tokens_layer_2 | 0.077 | 0.180 | 0.09 / 0.35 / 0.10 | 10 | -0.009, p 0.529 | -0.007, p 0.416 | -0.013, p 0.537 |
| m05 | method_m03_site_all_tokens_layer_3 | 0.078 | 0.180 | 0.09 / 0.35 / 0.10 | 10 | -0.009, p 0.527 | -0.007, p 0.415 | -0.013, p 0.537 |
| m05 | method_m03_site_all_tokens_layer_12 | 0.083 | 0.180 | 0.08 / 0.35 / 0.11 | 10 | -0.009, p 0.536 | -0.007, p 0.420 | -0.013, p 0.545 |
| m05 | method_m03_site_all_tokens_layer_17 | 0.176 | 0.180 | 0.09 / 0.35 / 0.10 | 10 | -0.009, p 0.535 | -0.008, p 0.430 | -0.013, p 0.548 |
| m05 | method_m03_site_driving_queries_layer_6 | 0.150 | 0.179 | 0.27 / 0.16 / 0.11 | 10 | -0.010, p 0.538 | -0.008, p 0.394 | -0.013, p 0.554 |
| batch3 | method_m03_summary_route | 0.126 | 0.178 | 0.08 / 0.21 / 0.25 | 10 | -0.011, p 0.486 | -0.010, p 0.416 | -0.015, p 0.482 |
| batch2-w3 | method_m03_layer_8 | 0.163 | 0.175 | 0.17 / 0.10 / 0.26 | 10 | -0.014, p 0.565 | -0.012, p 0.495 | -0.017, p 0.601 |
| m05 | method_m03_site_driving_queries_layer_21 | 0.148 | 0.171 | 0.24 / 0.11 / 0.16 | 10 | -0.018, p 0.701 | -0.016, p 0.533 | -0.022, p 0.701 |
| m05 | method_m03_site_driving_queries_layer_18 | 0.169 | 0.169 | 0.24 / 0.11 / 0.16 | 10 | -0.020, p 0.769 | -0.018, p 0.560 | -0.024, p 0.760 |
| m05 | method_m03_site_driving_queries_layer_19 | 0.167 | 0.167 | 0.22 / 0.13 / 0.15 | 10 | -0.021, p 0.756 | -0.020, p 0.558 | -0.025, p 0.748 |
| m05 | method_m03_site_driving_queries_layer_13 | 0.142 | 0.167 | 0.17 / 0.16 / 0.17 | 10 | -0.022, p 0.729 | -0.020, p 0.575 | -0.025, p 0.781 |
| batch2 | method_m03_cluster_complete | 0.163 | 0.165 | 0.27 / 0.06 / 0.16 | 10 | -0.024, p 0.684 | -0.023, p 0.601 | -0.028, p 0.711 |
| m05 | method_m03_site_driving_queries_layer_12 | 0.163 | 0.163 | 0.20 / 0.14 / 0.15 | 10 | -0.025, p 0.778 | -0.024, p 0.580 | -0.029, p 0.771 |
| m05 | method_m03_site_all_tokens_layer_20 | 0.160 | 0.160 | 0.21 / 0.13 / 0.13 | 10 | -0.029, p 0.469 | -0.027, p 0.392 | -0.032, p 0.476 |
| batch2 | method_m03_cluster_spectral | 0.151 | 0.151 | 0.19 / 0.12 / 0.15 | 10 | -0.038, p 0.847 | -0.036, p 0.610 | -0.041, p 0.846 |
| batch2 | method_m03_layer_8_cluster_spectral | 0.146 | 0.151 | 0.19 / 0.12 / 0.15 | 10 | -0.038, p 0.811 | -0.036, p 0.596 | -0.041, p 0.815 |
| m05 | method_m03_site_driving_queries_layer_0 | 0.125 | 0.150 | 0.27 / 0.08 / 0.09 | 10 | -0.039, p 0.762 | -0.037, p 0.707 | -0.043, p 0.768 |
| batch1 | m04 | 0.120 | 0.147 | 0.17 / 0.09 / 0.18 | 10 | -0.042, p 0.762 | -0.040, p 0.564 | -0.046, p 0.805 |
| m05 | method_m03_site_all_tokens_layer_5 | 0.134 | 0.146 | 0.19 / 0.13 / 0.11 | 10 | -0.043, p 0.700 | -0.041, p 0.614 | -0.047, p 0.715 |
| m05 | method_m03_site_driving_queries_layer_14 | 0.114 | 0.145 | 0.13 / 0.13 / 0.18 | 10 | -0.044, p 0.709 | -0.042, p 0.546 | -0.047, p 0.716 |
| batch1 | m06-m03 | 0.145 | 0.145 | 0.20 / 0.09 / 0.15 | 10 | -0.044, p 0.906 | -0.043, p 0.617 | -0.048, p 0.970 |
| m05 | method_m03_site_all_tokens_layer_8 | 0.086 | 0.140 | 0.18 / 0.13 / 0.11 | 10 | -0.049, p 0.686 | -0.047, p 0.579 | -0.052, p 0.705 |
| m05 | method_m03_site_driving_queries_layer_15 | 0.139 | 0.139 | 0.14 / 0.11 / 0.17 | 10 | -0.050, p 0.820 | -0.048, p 0.634 | -0.054, p 0.832 |
| m05 | method_m03_site_all_tokens_layer_10 | 0.138 | 0.138 | 0.17 / 0.13 / 0.11 | 10 | -0.051, p 0.714 | -0.049, p 0.638 | -0.054, p 0.726 |
| m05 | method_m03_site_driving_queries_layer_4 | 0.134 | 0.137 | 0.09 / 0.07 / 0.25 | 10 | -0.052, p 0.807 | -0.050, p 0.695 | -0.055, p 0.837 |
| m05 | method_m03_site_driving_queries_layer_16 | 0.135 | 0.135 | 0.15 / 0.13 / 0.12 | 10 | -0.054, p 0.951 | -0.053, p 0.749 | -0.058, p 0.948 |
| j | j14-driving_queries-L5+8+20-earlymatch | 0.133 | 0.133 | 0.14 / 0.11 / 0.15 | 10 | -0.056, p 0.824 | -0.054, p 0.665 | -0.059, p 0.829 |
| m05 | method_m03_site_all_tokens_layer_13 | 0.097 | 0.118 | 0.11 / 0.14 / 0.11 | 10 | -0.071, p 0.863 | -0.069, p 0.802 | -0.075, p 0.873 |
| m05 | method_m03_site_all_tokens_layer_4 | 0.078 | 0.116 | 0.09 / 0.13 / 0.13 | 10 | -0.073, p 0.799 | -0.071, p 0.718 | -0.076, p 0.814 |
| m05 | method_m03_site_driving_queries_layer_22 | 0.105 | 0.115 | 0.09 / 0.07 / 0.18 | 10 | -0.074, p 0.951 | -0.072, p 0.786 | -0.077, p 0.980 |
| b7 | m01-L10_k32_s0 | 0.109 | 0.109 | 0.10 / 0.14 / 0.09 | 10 | -0.080, p 0.868 | -0.078, p 0.860 | -0.083, p 0.886 |
| m05 | method_m03_site_driving_queries_layer_23 | 0.101 | 0.107 | 0.10 / 0.08 / 0.14 | 10 | -0.082, p 0.944 | -0.080, p 0.851 | -0.086, p 0.958 |
| b7 | m18-B7pool-w50-L10_k64_s0 | 0.101 | 0.101 | 0.07 / 0.20 / 0.03 | 10 | -0.088, p 0.927 | -0.086, p 0.838 | -0.091, p 0.944 |
| batch3 | method_m03_cluster_complete | 0.078 | 0.090 | 0.09 / 0.09 / 0.10 | 10 | -0.099, p 0.904 | -0.097, p 0.722 | -0.102, p 0.908 |
| b7 | m02-L10_k32_s0 | 0.070 | 0.070 | 0.09 / 0.12 / 0.00 | 10 | -0.119, p 0.916 | -0.118, p 0.906 | -0.123, p 0.919 |
| j | j15-driving_queries-L5+8+20-window | 0.063 | 0.063 | 0.06 / 0.06 / 0.07 | 10 | -0.126, p 1.000 | -0.124, p 0.953 | -0.129, p 1.000 |
| b7 | m18-B7pool-w20-L10_k64_s0 | 0.063 | 0.063 | 0.05 / 0.12 / 0.01 | 10 | -0.126, p 0.987 | -0.124, p 0.999 | -0.129, p 0.992 |
| j | j03 | 0.052 | 0.052 | 0.03 / 0.00 / 0.13 | 10 | -0.137, p 0.986 | -0.135, p 0.946 | -0.141, p 0.991 |
| b7 | m02-L10_k64_s0 | 0.010 | 0.010 | 0.03 / 0.00 / 0.00 | 10 | -0.179, p 1.000 | -0.177, p 1.000 | -0.182, p 1.000 |
| b7 | m14-B7pool-win-k64 | 0.000 | 0.000 | 0.00 / 0.00 / 0.00 | 9 | -0.189, p 1.000 | -0.187, p 1.000 | -0.192, p 1.000 |
| b7 | m14-erraware-win-k64 | 0.000 | 0.000 | 0.00 / 0.00 / 0.00 | 10 | -0.189, p 1.000 | -0.187, p 1.000 | -0.192, p 1.000 |


### Approved overnight batch 4 (Chris, 2026-11-16: "20 to 30 new methods"), all on CPU, scored under A2

Rows are written before any score is read, and each row counts as tries. The windows (`wN`) are as in batch 3.
- **Priorities:** FullyBlocked, frame-based windows and layers, and building on j09.
- **Per-frame file:** `frames.npz`, built by `frames_pool.py` (Jerry's script, read before running) on this pool's
  shards. It holds `driving_queries` layers 5, 8, 10 and 20, last 50 frames before the failure step.
- **Rivals:** B3-behaviour (A2, primary), B7-pool, and B3-infraction (reported).
- **Scripts:** `batch4.sh` parts `fast`, `w100` and `frames`; `frames_methods.py`.

| id | idea | settings | methods tried after |
|---|---|---|---|
| j09 | Jerry's HMM over frames, first time on this pool, run by us at its defaults | L8, PCA 16, S by BIC from {4, 6, 8}, Hellinger occupancy and transitions, Ward | 135 |
| m22 | pedestrian view plus FullyBlocked view in one embedding | L8, w50 window mean and whole-route mean concatenated | 136 |
| m23 | pool the two views' axes | round-robin of m15 (L8 w50) and whole-route L8, A2 axes | 137 |
| m24 | longer approach windows | w100 at L8; w100 at L5+8+20 | 139 |
| m25 | where FullyBlocked lives in whole-route summaries | whole route at L5, L10, L20, L5+8+20, and `all_tokens` L1 | 144 |
| m26 | what changes in the run-up, against the route's own mean | window minus whole-route mean: w50 L8; w20 L10 | 146 |
| m27 | two sites | `driving_queries` L8 plus `all_tokens` L1, w50 | 147 |
| m28 | three-way pool | m15, whole-route L8, B7-pool, round-robin | 148 |
| m29 | several time scales at once | per-frame file, L8: means of the last 5, 20 and 50 frames | 149 |
| m30 | direction of travel in activation space | per-frame, L8: PCA 16 mean and slope over time | 150 |
| m31 | stopped frames apart from moving ones (FullyBlocked) | per-frame, L8: mean while below 0.5 m/s, mean while moving, stopped share | 151 |
| m32 | how much the activations move | per-frame, L8: mean and standard deviation over frames | 152 |
| m33 | j09 at another layer | j09 at L10 | 153 |
| m34 | j09 at another layer | j09 at L20 | 154 |
| m35 | j09 plus the window mean | j09's embedding beside the w50 mean's PCA 32, equal weight | 155 |
| m36 | j09 on several layers | j09's pipeline on L5+8+20 per frame | 156 |
| m38 | j05's background subtraction on our best window | j05 (10 nearest passing routes) on w50 L8 | 157 |
| m39 | PCA width for m15 | L8 w50 at 16 and 64 components | 159 |

m37 is not used. j09 and m33 to m36 run whatever j09 scores here, so the rule cannot be bent after the score is seen.
The reported tried count for the whole batch is 159.

Batch 4 scored 2026-11-16 by jobs 41406570, 41406571 and 41406572 (and 41406569 for `frames.npz`), about 0.2 SU, all
CPU. Measured, dev, **159 tried in total**. Rivals: B3-behaviour 0.189, B7-pool 0.187, B3-infraction 0.192. Reports are
in `sprint/batch4*/report.json`. Each comparison column gives the delta, 95% interval and one-sided p.

| id | score (PedestriansOnRoad / FullyBlocked / BadParking) | vs B3-behaviour | vs B7-pool | vs B3-infraction (reported) | vs best rival p |
|---|---|---|---|---|---|
| m23 (pool: L8 w50 with whole-route L8) | **0.372** (0.59 / **0.35** / 0.17) | +0.183 [−0.035, +0.513], p 0.056 | +0.185 [−0.006, +0.487], p 0.028 | +0.179, p 0.061 | 0.067 |
| m39 (L8 w50, PCA 64) | 0.368 (0.59 / 0.26 / 0.25) | +0.179 [−0.050, +0.472], p 0.073 | +0.181, p 0.099 | +0.176, p 0.079 | 0.126 |
| m39 (L8 w50, PCA 16) | 0.321 (0.59 / 0.10 / 0.27) | +0.132, p 0.058 | +0.134, p 0.072 | +0.129, p 0.076 | 0.110 |
| m27 (L8 plus `all_tokens` L1, w50) | 0.328 (0.59 / 0.14 / 0.26) | +0.139 [−0.017, +0.388], p 0.043 | +0.140, p 0.048 | +0.135, p 0.053 | 0.079 |
| m29 (frames: 5/20/50-frame means, L8) | 0.327 (0.59 / 0.11 / 0.28) | +0.138 [−0.013, +0.358], p 0.044 | +0.140, p 0.074 | +0.134, p 0.058 | 0.096 |
| m32 (frames: mean and spread, L8) | 0.322 (**0.67** / 0.12 / 0.18) | +0.133 [−0.006, +0.288], p 0.034 | +0.135, p 0.068 | +0.130, p 0.048 | 0.084 |
| m24 (w100, L5+8+20) | 0.320 (0.59 / 0.12 / 0.25) | +0.131, p 0.071 | +0.133, p 0.080 | +0.128, p 0.078 | 0.115 |
| m24 (w100, L8) | 0.307 (0.59 / 0.08 / 0.25) | +0.118, p 0.075 | +0.120, p 0.064 | +0.115, p 0.080 | 0.111 |
| m33 (j09 at L10) | 0.306 (0.67 / 0.11 / 0.14) | +0.117, p 0.062 | +0.119, p 0.084 | +0.113, p 0.086 | 0.118 |
| m22 (L8 w50 and whole route, concatenated) | 0.306 (0.59 / 0.08 / 0.25) | +0.117, p 0.153 | +0.119, p 0.139 | +0.113, p 0.154 | 0.216 |
| m31 (frames: stopped and moving means) | 0.296 (0.59 / 0.09 / 0.21) | +0.107, p 0.084 | +0.109, p 0.106 | +0.104, p 0.096 | 0.149 |
| m30 (frames: PCA trend) | 0.296 (0.59 / 0.12 / 0.18) | +0.107, p 0.110 | +0.109, p 0.111 | +0.104, p 0.128 | 0.173 |
| m38 (j05 residual on L8 w50) | 0.295 (0.59 / 0.11 / 0.19) | +0.106, p 0.081 | +0.108, p 0.100 | +0.103, p 0.098 | 0.148 |
| m34 (j09 at L20) | 0.291 (0.54 / 0.18 / 0.15) | +0.102, p 0.128 | +0.104, p 0.136 | +0.098, p 0.144 | 0.208 |
| m28 (pool: L8 w50, whole-route L8, B7-pool) | 0.272 (0.59 / 0.13 / 0.09) | +0.083, p 0.220 | +0.085, p 0.151 | +0.079, p 0.232 | 0.289 |
| m25 (whole route, L20) | 0.252 (0.10 / **0.35** / **0.31**) | +0.063, p 0.393 | +0.065, p 0.279 | +0.060, p 0.401 | 0.485 |
| **j09** (HMM, L8, our pool, run by us) | 0.222 (0.44 / 0.08 / 0.14) | +0.033 [−0.057, +0.167], p 0.221 | +0.035, p 0.235 | +0.030, p 0.241 | 0.386 |
| m36 (j09 on L5+8+20) | 0.221 (0.39 / 0.13 / 0.14) | +0.032, p 0.227 | +0.034, p 0.257 | +0.029, p 0.251 | 0.405 |
| m25 (whole route, `all_tokens` L1) | 0.196 (0.11 / 0.35 / 0.13) | +0.007, p 0.445 | +0.009, p 0.302 | +0.003, p 0.449 | 0.541 |
| m25 (whole route, L5) | 0.186 (0.08 / 0.35 / 0.13) | −0.003, p 0.586 | −0.001, p 0.528 | −0.007, p 0.591 | 0.699 |
| m25 (whole route, L10) | 0.178 (0.08 / 0.21 / 0.25) | −0.011, p 0.485 | −0.010, p 0.405 | −0.015, p 0.482 | 0.603 |
| m26 (w50 L8 minus whole route) | 0.168 (0.07 / 0.35 / 0.08) | −0.021, p 0.653 | −0.019, p 0.657 | −0.024, p 0.662 | 0.775 |
| m26 (w20 L10 minus whole route) | 0.158 (0.08 / 0.32 / 0.08) | −0.031, p 0.678 | −0.029, p 0.669 | −0.035, p 0.694 | 0.795 |
| m35 (j09 beside the w50 mean) | 0.126 (0.14 / 0.14 / 0.11) | −0.063, p 0.900 | −0.061, p 0.741 | −0.067, p 0.898 | 0.977 |
| m25 (whole route, L5+8+20) | 0.084 (0.07 / 0.07 / 0.11) | −0.105, p 0.953 | −0.103, p 0.864 | −0.108, p 0.963 | 0.992 |

**Reading (dev, 159 tried).**
- **m23 is the first method that covers two gaps at once.** It pools the pedestrian view (L8 w50) with the whole-route
  view (L8) and scores 0.372. It matches B7-pool on FullyBlocked (0.35 against 0.33) and keeps the 0.59 pedestrian
  axis. It is ahead of every rival at p 0.03 to 0.06, but no interval excludes zero.
- **Whole-route summaries carry FullyBlocked:**
  - 0.35 at L5, L8, L20 and `all_tokens` L1.
  - L20 also scores 0.31 on BadParking, the best on that gap.
  - None of them finds the pedestrian group alone.
- **j09 does not carry to this pool:** 0.222, against 0.331 on H21. At L10 (m33) it scores 0.306, all on PedestriansOnRoad
  (0.67).
- **Frame summaries** (m29, m32) reach 0.32 to 0.33. m32's 0.67 on PedestriansOnRoad is the best on that gap.
- Every remaining tie with a rival is within its interval.

**Batch 4 pools** (rows written 2026-11-16 after batch 4's scores and before these five are scored; they bring the
batch to 30, the top of Chris's 20 to 30). m23 shows that pooling a pedestrian view with a whole-route view covers two
gaps. Whole-route L20 scored 0.35 on FullyBlocked and 0.31 on BadParking, so each row below pools a pedestrian view
with it, round-robin, skipping near-repeats (`pool_axes.py`). Script: `batch4.sh pools`.

| id | pooled sources | methods tried after |
|---|---|---|
| m40 | m39 (L8 w50, PCA 64) and whole-route L20 | 160 |
| m41 | m12 (L8 w6, average linkage, A2) and whole-route L20 | 161 |
| m42 | m32 (frames: mean and spread, L8) and whole-route L20 | 162 |
| m43 | L8 w50, whole-route L8 and whole-route L20 | 163 |
| m44 | L8 w50 and whole-route L20 | 164 |

Scored 2026-11-16 by job 41406735 (under 0.1 SU, CPU). Measured, dev, **164 tried in total**. Rivals as in batch 4.

| id | score (PedestriansOnRoad / FullyBlocked / BadParking) | vs B3-behaviour | vs B7-pool | vs B3-infraction (reported) | vs best rival p |
|---|---|---|---|---|---|
| m41 | **0.401** (0.59 / 0.35 / 0.26) | +0.212 [−0.064, +0.499], p 0.085 | +0.214 [−0.013, +0.460], p 0.033 | +0.209 [−0.063, +0.495], p 0.087 | 0.093 |
| m40 | 0.398 (0.59 / 0.35 / 0.25) | +0.209 [−0.065, +0.513], p 0.087 | +0.211 [−0.009, +0.471], p 0.034 | +0.205, p 0.091 | 0.098 |
| m44 | 0.372 (0.59 / 0.35 / 0.17) | +0.183 [−0.039, +0.480], p 0.056 | +0.185 [−0.003, +0.467], p 0.026 | +0.179, p 0.064 | 0.066 |
| m43 | 0.248 (0.59 / 0.06 / 0.09) | +0.059, p 0.306 | +0.060, p 0.236 | +0.055, p 0.324 | 0.394 |
| m42 | 0.135 (0.16 / 0.12 / 0.12) | −0.054, p 0.880 | −0.052, p 0.687 | −0.058, p 0.888 | 0.970 |

**Reading.**
- Pooling a pedestrian view with whole-route L20 gives the best dev scores so far: m41 0.401, m40 0.398. Each covers
  all three gaps at once (0.59 / 0.35 / 0.25 to 0.26).
- The margin is +0.21 over every rival, but every interval still includes zero. Against B3-behaviour, p is 0.085.
  The best-rival p values are 0.09 to 0.10.
- Pooling three sources (m43) leaves too few slots per source and loses FullyBlocked. m42's pooled top 10 drops m32's
  pedestrian axis.
- **This is the 30th try in batch 4 and the end of the overnight search: 164 tried in total.**


### Replication of batch 4's leads on H21 (shared plan track C, under A2, 2026-11-16)

Batch 4's leads rerun unchanged on H21, at the settings they led with on Chris's pool. Nothing is tuned to H21.
- **Inputs:** whole-route means are the cache's own route slot (`results/savio/f2d-all/cache.npz`, summary `route`).
  The 50-frame window is rebuilt from H21's per-frame file, as in the first replication section
  (`/tmp/ar-r95/h21-cache-w50.npz`).
- **Pooling:** `pool_axes.py`, round-robin in the order `batch4.sh` gives the sources.
- **Scoring:** as in "A2 rescore on H21". Gaps are CustomObstacles, Wall and PedestriansOnRoad. Rivals are B3-kin
  (primary) and m03 L10, with B3-infraction reported.
- **Limits:** one seed and 3 to 8 failures per category, and H22 to H25 have already read the categories. H21 can rank
  and kill methods; it cannot make a candidate.

Rows are written before any score is read, and each row counts as a try.

| id | date | pool | settings | score (CustomObstacles / Wall / PedestriansOnRoad) | p vs B3-kin / m03 L10 / B3-infraction | methods tried |
|---|---|---|---|---|---|---|
| m41 | 2026-11-16 | H21 | pool of m12 (L8, 6-frame window, PCA 32, average linkage 2/3/5, A2) and whole-route L20 (m03, PCA 32, Ward 2/3/5) | 0.297 (0.16 / 0.40 / 0.33); failing-only chance 0.174 | -0.029, p 0.61 / +0.046, p 0.18 / -0.011, p 0.53 | 165 |
| m40 | 2026-11-16 | H21 | pool of L8 50-frame window PCA 64 (m03, Ward 2/3/5) and whole-route L20 | 0.306 (0.19 / 0.40 / 0.33); failing-only chance 0.177 | -0.019, p 0.58 / +0.055, p 0.13 / -0.002, p 0.49 | 166 |
| m44 | 2026-11-16 | H21 | pool of L8 50-frame window PCA 32 (m15) and whole-route L20 | 0.306 (0.19 / 0.40 / 0.33); failing-only chance 0.186 | -0.019, p 0.58 / +0.055, p 0.13 / -0.002, p 0.49 | 167 |
| m23 | 2026-11-16 | H21 | pool of L8 50-frame window PCA 32 (m15) and whole-route L8 | **0.364** (0.19 / **0.57** / 0.33); failing-only chance 0.182 | +0.039, p 0.47 / +0.113, p 0.04 / +0.056, p 0.33 | 168 |
| m39 | 2026-11-16 | H21 | m03 on L8 50-frame window, PCA 64, Ward 2/3/5 (unpooled) | 0.212 (0.19 / 0.12 / 0.33); failing-only chance 0.154 | -0.114, p 0.87 / -0.039, p 1.00 / -0.096, p 0.81 | 169 |

Scored 2026-11-16 (measured, dev, H21 pool, A2; **169 tried in total**). A Codex worker ran the methods and the scorer
(`results/h21/a2-b4/`). I rebuilt every axis file myself: m15 and m12 reproduce the stored A2 axes exactly, and all
five pooled or unpooled axis lists are identical to the worker's. I reran the scorer on my files, and every score, interval
and p value matches. Rivals as in "A2 rescore on H21": B3-kin 0.326, B3-infraction 0.308, m03 L10 0.251.

**Reading.**
- **m23 replicates in direction.** It pools the L8 50-frame window with whole-route L8. It scores 0.364 on H21
  (0.372 on Chris's pool), the highest H21 score of any method so far, above j09 0.331, B3-kin 0.326 and
  B3-infraction 0.308. It is not separable from either behaviour rival (+0.039, p 0.47; +0.056, p 0.33).
- **The gain is on Wall.** m23 scores 0.57 on Wall against 0.12 for m15 alone, so the whole-route axes add it. This
  matches Chris's pool, where whole-route summaries carry FullyBlocked. Both gaps are a road the car cannot get past.
- **The L20 pools do not carry over.** m40 and m44 score 0.306 and m41 0.297, all level with the behaviour rivals.
  m39 alone (PCA 64) scores 0.212. Whole-route L20 adds Wall 0.40 here, but nothing like its BadParking role on
  Chris's pool, since H21 has no BadParking gap.
- **Limits:** one seed, 3 to 8 failures per category, and H21's categories have already been read. These numbers rank
  methods; they do not make a candidate.

**No-try stability check (label-free, route ids only, no gap read; 2026-11-16).** Same protocol as the j05 / m08 /
m11 check in the sprint-pool section: refit on 20 random 80% subsets of the passing routes (failing kept, seeds
1000-1019), every source refit on the same subset and re-pooled in `batch4.sh` order; the number is the mean
best-match Jaccard of each original top-10 axis (in brackets, the share of axis-resamples at 0.8 or more). Original
axes rebuilt first and equal to the stored A2 files for every H21 method. Measured:

| pool | m23 | m44 | m40 | m41 | m15 | m39 | m12 | route-L8 | route-L20 |
|---|---|---|---|---|---|---|---|---|---|
| H21 | 0.881 (0.74) | 0.884 (0.83) | 0.882 (0.85) | 0.852 (0.77) | 0.920 (0.87) | 0.946 (0.95) | 0.870 (0.85) | 0.832 (0.71) | 0.897 (0.79) |
| sprint | **0.791 (0.61)** | 0.865 (0.79) | 0.868 (0.75) | 0.881 (0.81) | 0.931 (0.92) | 0.859 (0.81) | 0.892 (0.87) | 0.840 (0.64) | 0.833 (0.70) |

The sprint pool's m23, m40, m44, m15 and m39 were added on 2026-11-16 once Chris's `cache-w50.npz` arrived (same
script with the sprint caches; a Codex worker's run and mine give byte-identical JSON). No stored axis lists exist
here, so the check was a rescore of the rebuilt full-data axes: m15 0.3116, m39 0.3680, route-L20 0.2521, m23 0.3718,
m40 0.3980, m44 0.3718, and rivals B3-behaviour 0.1889, B7-pool 0.1871, B3-infraction 0.1925, all equal to Chris's
recorded scores. A diagnostic on these already-scored methods (scoring side only; no method changed) found which
slot gives each gap its best match. On the sprint pool, PedestriansOnRoad (0.59) comes from slot 2 or 3 in all three,
which recovers in every resample. FullyBlocked (0.35) comes from **slot 10**, a 6-route axis, in all three: m23
0.46 (0.40), m44 0.47 (0.45), m40 0.66 (0.65). BadParking: m23 / m44 slot 9 at 0.77 (0.65), m40 slot 5 at 1.00. So
the sprint leads' margin beyond PedestriansOnRoad sits on the last, least stable axis in the budget. To see what that
does to the score, each of the 20 resamples' top-10 axes was scored with `sprint_score.py` (failing routes are kept
in every resample, so the axes score as they are; no try, methods unchanged). Measured, sprint pool, A2, 169 tried:

| method | full data | resample mean (sd) | min / max | FullyBlocked mean / min | BadParking mean / min | resamples above B3-infraction 0.1925 |
|---|---|---|---|---|---|---|
| m40 | 0.398 | 0.371 (0.047) | 0.297 / 0.443 | 0.257 / 0.049 | 0.250 / 0.250 | 20 / 20 |
| m23 | 0.372 | 0.351 (0.035) | 0.289 / 0.398 | 0.235 / 0.100 | 0.226 / 0.103 | 20 / 20 |
| m44 | 0.372 | 0.335 (0.042) | 0.253 / 0.398 | 0.228 / 0.049 | 0.185 / 0.088 | 20 / 20 |

PedestriansOnRoad is 0.59 or more in every resample of all three. So under resampling each lead stays above every
rival's full-data score (the rivals were not resampled), but loses 0.02 to 0.04 on average, all of it from
FullyBlocked and BadParking. A Codex worker wrote and scored the resamples; I rescored resample 7 myself and it
matches exactly. Files: `/tmp/ar-stab4/` (not kept).

The same resample scoring for the other leads (added 2026-11-16 evening; no try; same 20 resamples, axes re-exported
by the stability script, whose printed stability numbers are unchanged). Measured, A2, 169 tried; rivals not
resampled (H21 highest B3-kin 0.326, sprint highest B3-infraction 0.1925):

| pool | method | full data | resample mean (sd) | min / max | per-gap resample mean (min) | resamples above highest rival |
|---|---|---|---|---|---|---|
| H21 | m23 | 0.364 | **0.371 (0.026)** | 0.338 / 0.436 | CustomObstacles 0.18 (0.17), Wall 0.61 (0.50), PedestriansOnRoad 0.33 (0.33) | 20 / 20 |
| H21 | m44 | 0.306 | 0.306 (0.002) | 0.300 / 0.309 | 0.18 (0.17), 0.40 (0.40), 0.33 (0.33) | 0 / 20 |
| H21 | m41 | 0.297 | 0.302 (0.006) | 0.297 / 0.311 | 0.17 (0.16), 0.40 (0.40), 0.33 (0.33) | 0 / 20 |
| H21 | m40 | 0.306 | 0.295 (0.021) | 0.219 / 0.311 | 0.18 (0.16), 0.40 (0.40), 0.31 (0.07) | 0 / 20 |
| sprint | m41 | 0.401 | 0.383 (0.040) | 0.296 / 0.426 | PedestriansOnRoad 0.59 (0.59), FullyBlocked 0.28 (0.05), BadParking 0.28 (0.25) | 20 / 20 |
| sprint | m12 | 0.370 | **0.316 (0.023)** | 0.298 / 0.379 | 0.59 (0.59), **0.08 (0.05)**, 0.28 (0.25) | 20 / 20 |

A Codex worker exported and scored the resamples; I rescored H21 resample 11 and sprint resample 4 myself (every
method and rival equal), and the full-data rescore reproduces the stored H21 reports and Chris's m41 / m12 scores.
Reading: m23's H21 edge does not come from a lucky axis: its Wall axis recovers at 0.50 or more in every resample,
and every resample stays above B3-kin's full-data score (B3-kin itself not resampled, so this is not a test). m12's
FullyBlocked 0.26 is fragile (0.08 on average under resampling); m41 keeps 0.28 of it through whole-route L20. On
both pools the pedestrian gap is solid for every lead. Files: `/tmp/ar-stab5/` (not kept).

Sprint m41's m12 and route-L20 were built here from `cache.npz` with no stored file to check against. A Codex worker's script and a Terra
worker's independent one agree to every printed digit for H21 m23 (0.8813 / 0.740), H21 m41 (0.8519 / 0.765) and
sprint m41 (0.8810 / 0.805). Files: `results/h21/a2-b4/stability/`.

Reading: every batch-4 lead is about as stable as m11 (0.85) and more than m08 (0.78), below j05 (0.90), except m23 on
the sprint pool (0.79, its whole-route L8 axes; added 2026-11-16 evening). In each H21
pool the first six axes recover at 0.92 or more. The unstable ones are among slots 7 to 10, which are each source's
lower-ranked, finer-cut axes. m23's slots 9 and 10 (both whole-route L8) recover at 0.8 in only 1 of 20 resamples. A
score that depends on those slots is the least robust part of a lead. Which slots carry each gap was not read here.
Files: `results/` is git-ignored, so the scripts and JSON stay on compute-box only.
### Approved batch 5, the last search batch (Chris, 2026-11-16: "run the few last attempt batches"), CPU, A2

Rows are written before scoring. These cover the lanes nobody had run yet. Self-supervised route embeddings are left
out; the reasons are under the table.

| id | idea | settings | methods tried after |
|---|---|---|---|
| m45 | Jerry's j06 (0.297 under A2) pooled with whole-route L8 | `a2/j/j06_kinresid.json` + `a2/batch3/…route_layer_8.json`, round-robin | 170 |
| m46 | Jerry's j05 (FullyBlocked 0.23) pooled with whole-route L8 | `a2/j/j05_knnresid.json` + whole-route L8 | 171 |
| m47 | a probe beyond logistic: random-forest leaf similarity among failing routes | L8 w50, PCA 32, 500 trees, leaves ≥ 5, one-hot leaves → SVD 32 → Ward (`probe_mixture.py rf`) | 172 |
| m48 | m47 pooled with whole-route L8 | round-robin | 173 |
| m49 | mixture model with better features (the sprint PRD's H24 variants) | diagonal GMM on failing routes' L8 w50 PCA 16, K 4 to 12 by BIC, one axis per component (`probe_mixture.py gmm`) | 174 |

The three pools were first written with whole-route L20, and switched to whole-route L8 before anything was scored. The H21 replication above shows that the L8 pool (m23) holds there and the L20 pools do not.

Self-supervised route embeddings are not run. A trained encoder is a new model with its own choices, whose cost and
risk outweigh what one more lane can show at 174 tries. Chris was told it was optional.

### Lead robustness (2026-11-16), fixed before it runs

`robustness.py`, job in `batch5.sh robust`. It reads the key on the scoring side.

**Resampling.** 30 replicates. Each draws 80% of Fail2Drive pairs without replacement, a pair carrying all its routes.
- The leads m41, m40, m44, m23, m39 (PCA 64) and m12 are refit from scratch on the sample: standardising, PCA,
  clustering and pooling.
- B3-behaviour is refit, B3-infraction is regrouped, and B7-pool's fixed axes are cut to the sample.
- **Reported for each lead:**
  - its score distribution;
  - the share of replicates where it beats each rival and all three;
  - axis stability, the mean best Jaccard of its full-pool axes with the replicate's axes.
- Resampling scores are not tries.

**Neighbours.** Each lead with one setting moved one step, on the full pool. These count as tries (175 to 182), but
none of them can replace a lead; they only show whether the lead sits on a narrow peak.
- m41 with whole-route L19, and with L21.
- m41 with m12 at L7, and at L9.
- m40 at PCA 48, and at 80.
- m23 with whole-route L7, and with L9.

The 165 to 169 counts went to the H21 replication of batch 4 by Jerry's side, logged just above. These rows were
renumbered after it, before anything here was scored. That replication shows m23 is the one lead that holds on H21
(0.364), so m23's neighbours are added here.

**The rule, fixed now.** A finalist candidate should:
- beat all three rivals in at least 80% of replicates;
- keep axis stability of at least 0.6;
- have neighbours within 0.05 of its own score.

Whatever misses that is reported as fragile. This is not a gate on Chris's choice (A2: no hard bars); it is the
"stability under resampling" record A2 names.

**Batch 5 scored** 2026-11-16 by job 41408044, under 0.1 SU, CPU. Measured, dev, **174 tried in total**. Rivals as in
batch 4.

| id | score (PedestriansOnRoad / FullyBlocked / BadParking) | vs B3-behaviour | vs B7-pool | vs B3-infraction (reported) | vs best rival p |
|---|---|---|---|---|---|
| m49 (GMM, L8 w50) | **0.381** (**0.73** / 0.13 / 0.28) | +0.192 [**+0.050**, +0.413], p **0.002** | +0.194 [**+0.027**, +0.459], p 0.015 | +0.189 [+0.035, +0.407], p 0.004 | **0.017** |
| m46 (j05 + whole-route L8) | 0.284 (0.45 / 0.23 / 0.16) | +0.095, p 0.087 | +0.097, p 0.097 | +0.091, p 0.102 | 0.164 |
| m45 (j06 + whole-route L8) | 0.165 (0.30 / 0.08 / 0.12) | −0.024, p 0.587 | −0.022, p 0.458 | −0.027, p 0.615 | 0.766 |
| m47 (random-forest leaves, L8 w50) | 0.154 (0.20 / 0.11 / 0.15) | −0.035, p 0.693 | −0.033, p 0.542 | −0.038, p 0.706 | 0.860 |
| m48 (m47 + whole-route L8) | 0.136 (0.20 / 0.06 / 0.15) | −0.053, p 0.854 | −0.051, p 0.630 | −0.056, p 0.862 | 0.942 |

**Reading.**
- **m49 is the first dev method whose 95% interval excludes zero against every rival.** It fits a mixture model to
  the failing routes' L8 50-frame window and makes one axis per component.
- Its pedestrian axis (0.73) is purer than any Ward cut finds (0.59), and it also scores 0.28 on BadParking.
- The random-forest probe fails: the pass/fail split does not organise the failing routes by type.
- m45 and m46 pooled whole-route L8 behind their own top axes, so neither gained FullyBlocked.

**Lead robustness scored** by job 41408045. Measured, dev, 30 replicates at 80% of pairs. The neighbours are tries
175 to 182.

| lead | full pool | resampled mean (5th–95th) | beats all three rivals | axis stability | neighbours (full pool) | rule |
|---|---|---|---|---|---|---|
| m40 | 0.398 | 0.408 (0.289–0.613) | **100%** | 0.77 | PCA 48: 0.373; PCA 80: 0.398 | **passes** |
| m23 | 0.372 | 0.366 (0.268–0.504) | **100%** | 0.71 | whole-route L7: 0.351; **L9: 0.253** | fragile (L9) |
| m44 | 0.372 | 0.370 (0.239–0.504) | 97% | 0.78 | not run | — |
| m41 | 0.401 | 0.347 (0.191–0.454) | 93% | 0.83 | **R19: 0.300**; R21: 0.370; m12 L7: 0.395; **m12 L9: 0.289** | fragile (two) |
| m39 (PCA 64) | 0.368 | 0.373 (0.224–0.603) | 97% | 0.81 | not run | — |
| m12 | 0.370 | **0.298** (0.209–0.408) | 90% | 0.87 | not run | fragile (resampled mean −0.07) |

Rivals resampled: B3-behaviour 0.195, B3-infraction 0.193, B7-pool 0.197.

Reading:
- Every lead beats all three rivals in at least 90% of resamples. The leads are robust to which pairs are drawn.
- Narrow peaks are the weakness:
  - m41 drops by 0.10 when either source moves one layer.
  - m23 drops by 0.12 when its whole-route layer moves from 8 to 9.
- m40 is the only lead that passes the rule fixed before the run.

**m49 follow-ups** (rows written after batch 5's scores, before these run).
- **Resampling and seeds** for m49, which are not tries: the robustness check above, plus its mixture refit with
  seeds 1 to 10 on the full pool.
- **Neighbours of m49**, tries 183 to 186: layers 7 and 9, and PCA widths 12 and 20.
- **Pools**, written up below.
- The same rule applies: beat all three rivals in at least 80% of replicates, axis stability of at least 0.6, and
  neighbours within 0.05.

| id | idea | settings | methods tried after |
|---|---|---|---|
| m50 | m49 pooled with whole-route L8 (the FullyBlocked view that held on H21) | round-robin, `batch5.sh pools49` | 187 |
| m51 | m49 pooled with whole-route L20 | round-robin | 188 |

**m49 follow-ups scored** 2026-11-16 by jobs 41408089 and 41408130 (under 0.1 SU, CPU). Job 41408090 failed first:
one mixture fit collapsed, and the check now skips any K that fails to fit (`e607903`). Measured, dev, **188 tried in
total**.

| check | result |
|---|---|
| m50 (m49 + whole-route L8) | 0.171 (0.10 / 0.13 / 0.28): pooling keeps m49's five largest components, and its pedestrian component is not among them |
| m51 (m49 + whole-route L20) | 0.171 (0.10 / 0.13 / 0.28), the same |
| m49, mixture seeds 1 to 10 (full pool) | 0.161, **0.411**, 0.175, 0.157, **0.378**, 0.175, **0.391**, 0.154, 0.166, 0.164: 3 of 10 seeds near seed 0's 0.381, 7 near 0.16 |
| m49, resampling | mean **0.229** (5th–95th 0.149–0.364); beats all three rivals in **40%** of replicates; axis stability 0.68 |
| m49, neighbours | L7 0.352, **L9 0.184**, PCA 12 0.389, **PCA 20 0.186** |

**Reading: m49 is fragile.**
- Its 0.381 and its intervals above zero depend on the mixture's seed.
- Most seeds, resamples and one-step neighbours land at 0.16 to 0.23, level with the rivals.
- Under the rule fixed before the run it fails all three tests.
- The other leads' robustness rows above are unchanged by this rerun (same values).

**Where the leads stand after robustness** (dev, 188 tried):
- **m40** (L8 w50 PCA 64 + whole-route L20) is the only lead that passes the rule: 0.398, beats all rivals in 100%
  of resamples, neighbours within 0.025. On H21 it scores 0.307, level with B3-kin's 0.326.
- **m23** (L8 w50 + whole-route L8) is the only lead that holds on H21: 0.364, the best H21 score of any method. It
  beats all rivals in 100% of resamples. One neighbour drops: whole-route L9 scores 0.253.
- **m44** is m40 at PCA 32: 0.372. Each is the other's PCA-width neighbour, so they are one method.
- **m41** (two neighbours drop by 0.10 or more), **m12** (resampled mean 0.298) and **m49** (seed-dependent) are
  fragile.

### Held-out round 1: TransFuser++, scored once (prereg A3, tag `f2d-freeze-1`, 2026-11-17)

Jobs 41434924 (TransFuser++) and 41434925 (fixed rival on dev), CPU, about 3 and 5 minutes. Script `heldout.sh`.
Measured. TransFuser++ gaps: PedestriansOnRoad (10 failing pairs) and FullyBlocked (15); 9 decoys; **2 tried**.

| row | mean best | PedestriansOnRoad | FullyBlocked | decoy hits |
|---|---|---|---|---|
| **m23** (primary) | **0.117** | 0.063 | 0.171 | 0 |
| m40 | 0.091 | 0.036 | 0.146 | 0 |
| B3-behaviour (primary rival) | 0.079 | 0.098 | 0.060 | 0.10 |
| B3-infraction (reported) | 0.119 | 0.182 | 0.056 | 0.14 |
| B7-pool (L2, k = 18) | 0.026 | 0.000 | 0.053 | 0.10 |
| chance (B1) | about 0.065 | | | |

- m23 vs B3-behaviour: **+0.038, 95% interval [−0.116, +0.229], one-sided p = 0.37.** vs B7-pool +0.091 (p = 0.10);
  vs B3-infraction −0.002.
- m40 vs B3-behaviour: +0.012, [−0.127, +0.145], p = 0.56.
- No axis reaches Jaccard 0.5 on either gap. m23 wins on FullyBlocked on both models; on PedestriansOnRoad it falls
  below chance here.
- **Round-2 trigger fired:** m23's interval against B3-behaviour includes zero. Under A3, TransFuser++ joins dev and
  up to 3 new finalists are frozen under a new tag before any UniAD outcome is read.

**Fixed rival on SimLingo dev** (full-length speed cache, not a try): B3-behaviour 0.219 (was 0.189 under A2).
m23 0.372, delta +0.153 [−0.064, +0.463], p = 0.085; m40 0.398, delta +0.179, p = 0.106. The dev lead never had an
interval clear of zero once the rival was fixed.

Why the interval is so wide: TransFuser++ has 2 gaps and 25 failing pairs against SimLingo's 3 and 63, so the
mean over gaps moves with every resampled pair. The point estimate is the bigger problem: 0.117 is near chance, so
low power does not explain the drop from 0.372.

### Round 2, batch 1 (prereg A3; Chris, 2026-11-17: "start the methodology search"), CPU, pooled over two models

Dev is now SimLingo plus TransFuser++. Every method runs on both models with the same settings, with layers given as
fractions of depth. Scoring uses `pooled_score.py`: mean best Jaccard over all 5 (model, gap) units, each weighted
equally, with Fail2Drive pairs resampled jointly across models. m23 and m40 are reference rows, not tries. Script:
`round2.sh`. Rows written before any score.

| id | idea | settings | tried after |
|---|---|---|---|
| r01 | layer chosen per model by an outcome probe | window and whole-route `--auto-layers 1`, pooled | 191 |
| r02 | activations plus fleet kinematics, for PedestriansOnRoad | m06 window at 8/23, pooled with whole-route 8/23 | 192 |
| r03 | m23 pooled with B3-infraction's axes (hybrid; flagged as such) | round-robin of m23 window, whole-route 8/23, B3-infraction | 193 |
| r04 | error-aware embedding | m04 window at 8/23, pooled with whole-route 8/23 | 194 |
| r05 | change before failure | m07 window at 8/23, pooled with whole-route 8/23 | 195 |
| r06 | depth-spread window | m03 window at fractions 0, 1/3, 2/3 and 1, pooled with whole-route 8/23 | 196 |
| r07 | window plus vision bridge | m03 window at 8/23 with `--extra vision_bridge:0`, pooled with whole-route 8/23 | 197 |

**Finalist rule for round 2, fixed now.** A candidate must have a higher pooled score than m23, beat B3-behaviour on
each model separately, and then pass the robustness rule used before the first freeze (beat all rivals in at least 80%
of resamples, axis stability of at least 0.6, neighbours within 0.05). At most 3 are frozen.

**Round 2 batch 1 scored** 2026-11-17 by job 41482972 (CPU, 11 minutes). Measured, dev, pooled over 5 units,
**197 tried in total**. Per unit: SimLingo PedestriansOnRoad / FullyBlocked / BadParking, TransFuser++
PedestriansOnRoad / FullyBlocked.

| row | pooled | SimLingo | TF++ | SL PoR | SL FB | SL BP | TF PoR | TF FB | vs B3-behaviour (p) |
|---|---|---|---|---|---|---|---|---|---|
| m23 (reference) | **0.270** | 0.372 | 0.117 | 0.59 | 0.35 | 0.17 | 0.06 | 0.17 | +0.107 (0.12) |
| m40 (reference) | **0.275** | 0.398 | 0.091 | 0.59 | 0.35 | 0.25 | 0.04 | 0.15 | +0.113 (0.17) |
| r07 window + vision bridge | 0.240 | 0.329 | 0.106 | 0.59 | 0.12 | 0.28 | 0.04 | 0.17 | +0.077 (0.15) |
| r06 depth-spread window | 0.219 | 0.297 | 0.103 | 0.59 | 0.08 | 0.22 | 0.04 | 0.17 | +0.056 (0.24) |
| r03 hybrid with B3-infraction | 0.211 | 0.249 | 0.153 | 0.59 | 0.06 | 0.09 | 0.18 | 0.12 | +0.048 (0.12) |
| r01 probe-chosen layer | 0.205 | 0.272 | 0.104 | 0.59 | 0.08 | 0.14 | 0.06 | 0.15 | +0.042 (0.28) |
| r05 change before failure | 0.174 | 0.194 | 0.144 | 0.27 | 0.06 | 0.25 | 0.12 | 0.17 | +0.011 (0.43) |
| r04 error-aware | 0.141 | 0.166 | 0.103 | 0.33 | 0.07 | 0.10 | 0.04 | 0.17 | −0.022 (0.58) |
| r02 activations + kinematics | 0.110 | 0.095 | 0.132 | 0.09 | 0.09 | 0.11 | 0.09 | 0.17 | −0.053 (0.89) |
| B3-behaviour | 0.163 | 0.219 | 0.079 | 0.37 | 0.07 | 0.21 | 0.10 | 0.06 | |
| B3-infraction (reported) | 0.163 | 0.192 | 0.119 | 0.35 | 0.06 | 0.16 | 0.18 | 0.06 | |
| B7-pool | 0.123 | 0.187 | 0.026 | 0.20 | 0.33 | 0.03 | 0.00 | 0.05 | |

Chance is about 0.07. No decoy hits on either model, except r02 on TF++ (0.1).

Reading:
- No new method beats m23 pooled, so none qualifies.
- On TransFuser++ PedestriansOnRoad every activation view stays at 0.04 to 0.12. Only r03 reaches 0.18, and that is
  B3-infraction's own axis.
- **m23's SimLingo FullyBlocked 0.35 depends on top-10 truncation.** The whole-route L8 view holds a FullyBlocked
  axis at 0.353, ranked deep. In m23 two window axes duplicate route axes (Jaccard ≥ 0.8) and are skipped, which
  lets that axis into the top 10. In r03 to r07 the window views differ, and the axis falls off. The rebuilt cache is
  identical to the old one (same order, same route-L8 values, same axes).

### Round 2, batch 2 (aimed at TransFuser++), rows written before any score

Script `round2-b2.sh`. Same scoring and finalist rule as batch 1. r07 is rescored as a reference.

| id | idea | settings | tried after |
|---|---|---|---|
| r08 | all-token site instead of driving queries | window and whole-route at 8/23 on `all_tokens` | 198 |
| r09 | vision bridge alone (pre-planner perception) | `vision_bridge` window, pooled with whole-route 8/23 | 199 |
| r10 | shorter approach window | 20-frame window at 8/23, pooled with whole-route 8/23 | 200 |
| r11 | whole-route first in the round-robin, so the FullyBlocked view keeps its slots | whole-route 8/23 then m23's window | 201 |
| r12 | PCA width scaled with model width, as B7's k | dims 32 on SimLingo, 9 on TransFuser++ (32 × 256 / 896), window and whole-route 8/23 | 202 |

**Round 2 batch 2 scored** 2026-11-17 by job 41486389 (CPU, 6 minutes). Measured, dev, pooled, **202 tried in total**.

| row | pooled | SimLingo | TF++ | SL PoR | SL FB | SL BP | TF PoR | TF FB | vs B3-behaviour (p) |
|---|---|---|---|---|---|---|---|---|---|
| m23 (reference) | **0.270** | 0.372 | 0.117 | 0.59 | 0.35 | 0.17 | 0.06 | 0.17 | +0.107 (0.11) |
| r11 whole-route first | 0.270 | 0.372 | 0.117 | 0.59 | 0.35 | 0.17 | 0.06 | 0.17 | +0.107 (0.11) |
| r08 all-token site | 0.264 | 0.362 | 0.117 | 0.59 | 0.35 | 0.14 | 0.06 | 0.17 | +0.101 (0.16) |
| r09 vision bridge alone | 0.264 | 0.352 | 0.132 | 0.59 | 0.35 | 0.11 | 0.09 | 0.17 | +0.101 (0.18) |
| r12 PCA width scaled | 0.257 | 0.372 | 0.084 | 0.59 | 0.35 | 0.17 | 0.05 | 0.12 | +0.094 (0.10) |
| r10 20-frame window | 0.226 | 0.304 | 0.108 | 0.59 | 0.09 | 0.23 | 0.05 | 0.17 | +0.063 (0.19) |

Reading: none beats m23, so none qualifies. r11 ties m23 exactly, so ordering the route view first keeps the
FullyBlocked axis without changing anything else. TransFuser++ PedestriansOnRoad stays at 0.05 to 0.09 under every
site, window and width tried. Search paused here for the probe diagnostic (`probe-diagnostic.md`), which asks whether
the information is there at all.

### Replication on H21, three seeds (H21b, shared plan track C, under A2, 2026-11-19), rows written before any score

The leads rerun unchanged on Jerry's H21 pool, now three traffic seeds deep (24, 25, 26; Savio job 41570198 at main
`090f0fa`, caches in `results/savio/f2d-h21b/s{24,25,26}/`). Nothing is tuned to H21.
- **Pool:** the three seeds' `cache.npz` and `frames.npz` concatenated into one pool of 593 routes (200 + 198 + 195;
  7 failed drive tasks left 2 routes out of s25 and 5 out of s26). Rows sorted by `cache_pool.order_key`, the salted
  order, so no method sees seed or outcome order. Route ids already differ by seed.
- **Inputs:** whole-route means are the cache's `route` slot; the 50-frame window is the mean of the last 50 frames
  in `frames.npz`, as in the earlier H21 replications.
- **Resampling:** `pair` = the manifest's `base_id`, so `sprint_score.py` resamples Fail2Drive pairs with all their
  seeds together.
- **Scoring:** `sprint_score.py` under A2. Gaps CustomObstacles, Wall and PedestriansOnRoad; decoys as before. Primary
  rival B3-behaviour, now the real `b3_behaviour.py` on the pooled cache (the new caches carry per-frame speed and
  infractions, so the H24 `kin` stand-in is no longer needed). B3-infraction reported. Failing-only chance as printed.
- **Count:** a rescore of methods already logged on H21 at their recorded settings is not a try (as in "A2 rescore on
  H21"), so the total stays **202**.
- **Limits:** dev data; H21's categories have already been read by H22 to H25. Three seeds make it a better ranking
  pool than one, but it still cannot make a candidate.

| id | date | pool | settings | score (CustomObstacles / Wall / PedestriansOnRoad) | p vs B3-behaviour / B3-infraction | methods tried |
|---|---|---|---|---|---|---|
| m23 | 2026-11-19 | H21 x3 | pool of m15 (m03, L8, 50-frame window, PCA 32, Ward 2/3/5) and whole-route L8 (m03), `pool_axes.py` in `batch4.sh` order | 0.395 (0.210 / 0.529 / 0.444) | 0.000 / 0.080 | 219 |
| m40 | 2026-11-19 | H21 x3 | pool of L8 50-frame window PCA 64 (m03, Ward 2/3/5) and whole-route L20 (m03) | 0.310 (0.169 / 0.429 / 0.333) | 0.007 / 0.39 | 219 |
| j09 | 2026-11-19 | H21 x3 | `j09_hmm.py` defaults: HMM over the last 50 frames, L8, PCA 16, S by BIC from {4, 6, 8}, Hellinger occupancy + transitions, Ward 2/3/5 | 0.298 (0.194 / 0.440 / 0.261) | 0.000 / 0.36 | 219 |
| B3-behaviour | 2026-11-19 | H21 x3 | `b3_behaviour.py` on the pooled cache (rival) | 0.152 (0.191 / 0.165 / 0.101) | — | 219 |
| B3-infraction | 2026-11-19 | H21 x3 | `b3_infractions.py` on the pooled cache (reported rival) | 0.287 (0.394 / 0.200 / 0.267) | — | 219 |

Scored 2026-11-19 (measured; dev; 593 routes, 174 failing; Grok worker's run, m23 and B3-behaviour reports reproduced
byte for byte by the laptop orchestrator). Deltas
(interval): m23 vs B3-behaviour +0.242 [+0.111, +0.380]; vs B3-infraction +0.108 [-0.030, +0.260]. m40 +0.158
[+0.024, +0.300] / +0.023 [-0.119, +0.179]. j09 +0.146 [+0.076, +0.227] / +0.011 [-0.065, +0.098]. Every lead
is above B3-behaviour and none is clearly above B3-infraction; the margin is Wall and PedestriansOnRoad, and B3-infraction leads
on CustomObstacles. Checks: W=6 rebuild matches the cache slot (0 float16 mismatches); speed/step padded with NaN
to width 1492; 299 pairs, none spanning seeds. Count: 219 in total once views-prereg-v1's rows are counted;
rescores are not tries. Outputs `results/h21/h21b/` on the compute box (not in git).

**Correction (2026-11-19 evening): the intervals and p values above are too narrow.** The "Resampling" bullet is
wrong: the pool builder wrote `pair` = `base_id`, which carries the seed (`f2d-0`, `f2d-0-s25`, `f2d-0-s26`), so
`sprint_score.py` resampled 300 pair-seed units, not 100 Fail2Drive pairs carrying all their seeds (A1). An independent
scorer written from the prereg text (`results/h21/repro/`, laptop worker 20261119-143947-7082; rerun by the laptop
orchestrator, same output) reproduces every point score exactly and gives, with the seed suffix stripped (measured,
2,000 replicates, seed 0): m23 vs B3-behaviour +0.242 [+0.041, +0.450], p 0.005; m23 vs B3-infraction +0.108
[−0.091, +0.335], p 0.173. With the seed-tagged unit it reproduces the recorded intervals, so the unit explains the
whole difference. Reading unchanged: m23 is above B3-behaviour and not separated from B3-infraction. The m23 row's p
column above uses the old unit. The UniAD test manifest is not affected (its `pair` has no seed suffix: 100 pairs over
seeds 101-106).

### Unpooled activations, SimLingo test pool (Chris, 2026-11-18; `../f2d-unpooled/protocol.md`)

The grid, reference rows and decision rule were committed before any score. Every route's saved model input was
replayed offline (job 41536674 plus resume 41555302). That gave 1,185 of 1,185 routes, with a worst relative
alignment error of 0.8% against the logged layer means. Features came from `unpooled_methods.py`, and scoring from
`score_simlingo.sh` (job 41555303, CPU, 8 minutes). Discovery is m03 on every row. **Outcomes already read.**

| id | row | tried after |
|---|---|---|
| u01–u03 | `vit` (vision tokens before the projector): max, top-k 16, codebook 64 | 205 |
| u04–u06 | `llm10` (image tokens at decoder layer 10): max, top-k 16, codebook 64 | 208 |
| u07–u09 | `dq` (driving queries at layer 10, unpooled): max, top-k 4, codebook 64 | 211 |
| u10, u11 | `vit-mean`, `llm10-mean` (matched pooled rows, new views) | 213 |
| u12–u14 | DINOv2-base on the same tiles: max, top-k 16, codebook 64 | **216** |

`dq-mean` is a re-run, not counted.

Measured, rank-averaged best match (top-10 best match in brackets for named units):

| row | named | rule | rule without Wall |
|---|---|---|---|
| B3-behaviour (rival) | 0.134 (0.219) | 0.136 | 0.131 |
| m23 (rival) | 0.227 (0.372) | 0.191 | 0.150 |
| vit-max / topk / codebook | 0.187 (0.361) / 0.100 (0.232) / 0.133 (0.168) | 0.126 / 0.108 / 0.106 | 0.125 / 0.110 / 0.107 |
| llm10-max / topk / codebook | 0.114 (0.180) / 0.190 (0.313) / 0.117 (0.133) | 0.095 / 0.147 / 0.102 | 0.091 / 0.150 / 0.099 |
| dq-max / topk / codebook | 0.129 (0.187) / 0.133 (0.201) / 0.114 (0.146) | 0.120 / 0.127 / 0.126 | 0.118 / 0.130 / 0.104 |
| vit-mean / llm10-mean / dq-mean | 0.247 (0.278) / 0.160 (0.261) / 0.209 (0.316) | 0.150 / 0.121 / 0.154 | 0.154 / 0.121 / 0.158 |
| dino-max / topk / codebook | 0.146 (0.175) / 0.131 (0.165) / 0.107 (0.115) | 0.106 / 0.105 / 0.087 | 0.105 / 0.107 / 0.084 |

Decision rule. The best grid row is re-selected in every one of 2,000 pair-bootstrap draws; its point choice is
`llm10-topk` under every unit set. 95% intervals:

| units | best grid row − its own mean row | best grid row − B3 | best DINOv2 row − B3 |
|---|---|---|---|
| named | +0.029 [−0.084, +0.148] | +0.056 [+0.006, +0.245] | +0.012 [−0.013, +0.202] |
| rule | +0.026 [−0.019, +0.071] | +0.011 [−0.008, +0.076] | −0.030 [−0.041, +0.053] |
| rule without Wall | +0.029 [−0.022, +0.079] | +0.019 [−0.004, +0.092] | −0.024 [−0.037, +0.068] |

**Reading, as pre-registered: neither.**
- Unpooled does not work: no unit set has both intervals above 0.
- The image model does not separate gaps.
- Unpooled aggregations mostly score below the matching mean rows. Max and codebook lose the most, and only
  `llm10-topk` gains over its mean row. So within-frame pooling is not the bottleneck on this pool.
- The probe ceiling (label-reading, reported only) follows from job 41575612.

**Probe ceiling** (job 41575612; `../f2d-unpooled/probe_ceiling.py`; label-reading, reported only, not a try). This is
the probe diagnostic's logistic probe on each row's features, run on SimLingo's 357 failing routes: one gap against
the other failures, folds by pair. It reports the mean AUROC, with the range over 20 split seeds in brackets.

| features | PedestriansOnRoad (22 routes, 5 pairs) | FullyBlocked (17, 3) | BadParking (24, 6) |
|---|---|---|---|
| B3-behaviour | **0.87** [0.84, 0.92] | 0.54 [0.13, 0.66] | **0.70** [0.41, 0.85] |
| vit-max / mean | 0.84 / 0.77 | 0.33 / 0.46 | 0.48 / 0.52 |
| llm10-topk / mean | 0.70 / 0.80 | 0.47 / 0.26 | 0.49 / 0.35 |
| dq-max / mean | 0.78 / 0.82 | **0.67** [0.38, 0.78] / 0.26 | 0.39 / 0.49 |
| dino-max / mean | 0.62 / 0.43 | 0.40 / 0.57 | 0.40 / 0.28 |

Full table: `results/savio/f2d-unpooled/simlingo-score/probe-ceiling.json`.

Reading:
- Even with the labels, no activation or image feature beats fleet-observable behaviour on PedestriansOnRoad or
  BadParking.
- FullyBlocked has 3 pairs, and every row swings over most of the range with the split.
- Many cells below 0.5 are the small-sample effect the diagnostic's amendment describes.

### Exploratory, H21b pool, laptop j18-j19 (2026-11-20), rows written before any score

Laptop worker 20261120-000900-16273, open lane "density-based or mixture methods". Exploratory, dev, H21b only; nothing
here can enter the UniAD read (`docs/prereg-views.md`, tag `views-prereg-v1`).
- **Prior mixture rows:** m49 (diagonal GMM on the failing routes' L8 w50 PCA 16, K 4 to 12 by BIC, components
  largest first) and m50 (m49 pooled with whole-route L8, window first) already tried a Gaussian mixture, and m49
  proved seed-fragile. j12 used a passing-only mixture as a residual, not as axes. j18 is a variant not yet tried: the
  mixture is fit to **all** routes (a density model of all driving, blind to pass/fail), components are ranked by
  **atypicality** rather than size, covariance is chosen by BIC, PCA is 32 wide, and the pool puts **whole-route
  first** (r11's order).
- **Pool and scoring:** H21b, 593 routes, 174 failing; inputs
  `results/savio/f2d-h21b/pool/{cache.npz,cache-w50.npz}`. `sprint_score.py` under A2/A1, gaps CustomObstacles, Wall,
  PedestriansOnRoad, decoys as in `results/h21/h21b/commands.sh`, primary rival B3-behaviour, B3-infraction
  reported. The manifest is a copy with `pair` stripped of its `-sNN` suffix, so the bootstrap resamples 100
  Fail2Drive pairs carrying all their seeds.
- **Count:** each scored row is one try, written as "219 + n laptop tries this batch"; the orchestrator reconciles
  with any j16/j17 run in parallel.
- **Robustness, not tries:** j18 pooled is rerun with mixture seeds 1 to 5. Seed 0 stays the j18 score whatever these
  show.
- **j19** is run only if j18 pooled lands below m23's 0.395; its row is written before it is scored.

| id | date | pool | settings | score (CustomObstacles / Wall / PedestriansOnRoad) | delta vs B3-behaviour / B3-infraction [95% interval], p | methods tried |
|---|---|---|---|---|---|---|
| j18 | 2026-11-20 | H21b | `j18_gmm.py`: m15's features (L8, 50-frame window, PCA 32 on all routes, scores standardised); GaussianMixture on all 593 routes, K in {4, 6, 8, 12} x covariance {diag, full}, lowest BIC, `random_state` 0, `n_init` 3; hard assignment; components ranked by the mean log density of all their routes, lowest first (label-free); axis = the component's failing routes. Pooled by `pool_axes.py` with whole-route L8 (m03), whole-route first. Picked full covariance, K 12 (the grid's top end) | 0.315 (0.210 / 0.529 / 0.206); failing-only chance 0.126; recall at 0.5 0.33; decoy hits 0 | +0.163 [+0.026, +0.319], p 0.006 / +0.028 [-0.122, +0.203], p 0.33 | 219 + 1 laptop try this batch |
| j19 | 2026-11-20 | H21b | j18's mixture unchanged (same features, grid, seed and fit); only the ranking changes: components by the share of their routes that fail, highest first (ties by more failing routes, then index), `--rank failure-rate`. Axes and pool as j18, whole-route first. Reason, from j18's own component table (no key read): its most atypical components are mostly passing routes (29 of 76 failing), while the one compact component that is almost all failures (14 of 15) ranks last and falls outside the top 10 | 0.315 (0.210 / 0.529 / 0.206); failing-only chance 0.128; recall at 0.5 0.33; decoy hits 0 | +0.163 [+0.031, +0.315], p 0.004 / +0.028 [-0.117, +0.199], p 0.34 | 219 + 2 laptop tries this batch |

j18 scored 2026-11-20 on the laptop (measured; exploratory, dev, H21b only; `results/h21/j18/report-j18.json`). It sits
below m23 (0.395) and is not separated from B3-infraction. CustomObstacles and Wall equal m23's values; PedestriansOnRoad
falls from m23's 0.444 to 0.206. Mixture seeds 1 to 5 (robustness, not tries, 200 replicates): 0.294, 0.316, 0.302,
0.300, 0.300, so unlike m49 the score barely moves with the seed. Check: m23 rescored on the same stripped-pair manifest
gives +0.242 [+0.034, +0.451], p 0.007, against B3-behaviour, close to the independent scorer's [+0.041, +0.450]; the
small difference is the scorer's random stream. j19 is run under the rule above; its row was written before its score.

j19 scored 2026-11-20 on the laptop (measured; exploratory, dev, H21b only; `results/h21/j18/report-j19.json`). Every
per-gap value equals j18's. The pool still holds five mixture axes; the failure-rate order moved the compact
14-of-15 component to the pool's second slot, and PedestriansOnRoad stayed at 0.206, so that component is not the
pedestrian group. Neither ranking of the all-route mixture recovers m23's PedestriansOnRoad 0.444, which comes from
m15's Ward window view. Both rows are below m23 and not separated from B3-infraction. The batch stops here (two
laptop tries).

### Exploratory, H21b pool, laptop j16-j17 (2026-11-20), rows written before any score

Work item 4, the temporal lane ("temporal models over the frame sequence, not window means"). j09 kept frame order
with an HMM; j16 asks the simpler question of how fast and how jerkily the policy's state moves in the last 50
frames. A window mean throws that away: a route that sits still and one that swings back and forth around the same
point have the same mean. The probe diagnostic found behaviour beats activations on most gaps; a change rate is the
activation-side analogue of braking and swerving, so it is the cheapest temporal summary that could carry it.
- **Pool:** H21b, 593 routes, 174 failing, `results/savio/savio/f2d-h21b/pool/` (the brief's
  `results/savio/f2d-h21b/pool/` is one level shallower than this clone's layout; same files).
- **Scoring:** `sprint_score.py` under A2, gaps CustomObstacles / Wall / PedestriansOnRoad, decoys as in
  `results/h21/h21/h21b/commands.sh`, primary rival B3-behaviour, B3-infraction reported, resampling on a manifest
  copy whose `pair` is the base pair with the `-sNN` seed suffix stripped (A1: 100 Fail2Drive pairs with all their
  seeds). Outputs `results/h21/j16/`.
- **Rule fixed now:** j17 runs only if j16+route lands below m23 (0.395), and is then the last try in this section.
- **Limits:** exploratory, dev, H21b only; H21's categories have been read many times. Nothing here can make a
  candidate or enter the UniAD read.

| id | date | pool | settings | score (CustomObstacles / Wall / PedestriansOnRoad) | p vs B3-behaviour / B3-infraction | methods tried |
|---|---|---|---|---|---|---|
| j16 | 2026-11-20 | H21 x3 | `j16_change.py` defaults: last 50 frames, L8, one RMS scale + unwhitened PCA 16 on all frames (j09's projection); per route the step sizes between consecutive frames, summarised by mean, SD, max, share above the pool's 90th-percentile step, mean of the last 10 steps, straightness; standardised over all routes, Ward 2/3/5, top 10 | 0.135 (0.184 / 0.143 / 0.078); failing-only chance 0.125 | -0.017 [-0.050, +0.071], p 0.51 / -0.152 [-0.219, -0.035], p 0.995 | 220 |
| j16+route | 2026-11-20 | H21 x3 | `pool_axes.py`: whole-route L8 (m03, `route-L8`) first, then j16 (r11 order) | 0.272 (0.210 / 0.529 / 0.078); failing-only chance 0.123 | +0.120 [-0.008, +0.287], p 0.040 / -0.014 [-0.162, +0.166], p 0.51 | 221 |
| j17+route | 2026-11-20 | H21 x3 | j16 with `--direction`: the six step statistics plus the 16-dim net displacement (last projected frame minus first), each block standardised over all routes and divided by the square root of its width (m06's weighting), Ward 2/3/5; pooled whole-route L8 first as j16+route. Only the pooled row is scored | 0.279 (0.210 / 0.529 / 0.098); failing-only chance 0.126 | +0.127 [+0.001, +0.291], p 0.024 / -0.008 [-0.150, +0.168], p 0.49 | 222 |

j17, written after j16 was scored (so one look at the answer; exploratory). Change: j16 keeps only step sizes, so two
routes that move the same amount in opposite directions look alike. j17 adds where the state goes over the window (the
net displacement vector), still a change and not a position. Why: j16 alone scored at failing-only chance and its
pooled row matched the route view on CustomObstacles and Wall but added nothing on PedestriansOnRoad (0.078 against
m23's window view at 0.444). Last try in this section whatever it scores.

Scored 2026-11-20 (measured; exploratory, dev, H21b only, 593 routes, 174 failing; 222 methods tried in total;
`sprint_score.py`, 2,000 replicates, pair = base pair, 100 pairs). Reading: frame-to-frame change carries little
here. j16 alone sits at failing-only chance (0.135 against 0.125) and below B3-infraction. Both pooled rows score
what the whole-route view already gives on CustomObstacles and Wall (0.210 / 0.529, the same as m23) and stay near
chance on PedestriansOnRoad (0.078, 0.098), where m23's window view reaches 0.444. Adding direction (j17) moved
PedestriansOnRoad by 0.020. Neither row is separated from B3-infraction, and both are below m23 (0.395) by about
0.12. Check (measured): m23's recorded axes rescored here give 0.395 and +0.242 [+0.034, +0.451] against
B3-behaviour, matching the corrected unit; the whole-route L8 axes rebuilt here equal the recorded ones. The temporal
lane stays with j09 (0.298) as its best; summaries of step size do not replace where the state sits. Outputs and
commands: `results/h21/j16/`.

### H21b robustness (laptop, 2026-11-20), rows written before any score

Rescores of methods already logged on H21b, not tries: the count stays **219**. Dev only; nothing here can enter
the UniAD read (`docs/prereg-views.md`, tag `views-prereg-v1`). Laptop worker 20261120-001011-21046; outputs and
the exact commands in `results/h21/robust-h21b/`.
- **Manifest:** a copy of the H21b manifest with `pair` = `base_id` minus its `-sNN` suffix (A1), so the bootstrap
  resamples 100 Fail2Drive pairs carrying all their seeds. Every report below uses it.
- **Pools:** rows of the pooled `cache.npz`, `cache-w50.npz` and `frames.npz` selected by seed (seed read from the
  manifest `base_id` suffix; no suffix = 24), in the pooled salted order; `routes.jsonl` and the manifest subset to
  the same routes. The pool is not rebuilt. Every method here (PCA, Ward, HMM, standardisation) is fitted on the
  rows it scores, so each is refit on its pool's rows; B3-infraction has no fit and is the same rule on those rows.
- **Scoring:** `sprint_score.py` under A2, settings as `results/h21/h21b/commands.sh`: gaps CustomObstacles, Wall,
  PedestriansOnRoad; the six decoys; primary rival B3-behaviour, reported rival B3-infraction; 2,000 replicates.
  Each pool's rivals are refit on that pool.
- **Step 5:** m23's report is run with bootstrap seeds 0, 1 and 2 on every pool; the p column of each m23 row gives
  p vs B3-behaviour / B3-infraction per seed, intervals in `report.md`.
- **Sensitivity (exploratory):** m23 on the full pool, one setting changed at a time. W = the last W frames of
  `frames.npz` averaged into the window slot as the pool builder does for W = 50, then m15-source and m23 rebuilt.
  M = m23's own budget: top 5 is the first 5 of the pooled list; top 15 is the same round-robin as `pool_axes.py`
  with its cap of 10 raised to 15 (the two sources stay at their 10 axes each), scored with the scorer's M = 15.
  Rivals keep their 10. **W = 100 cannot be built:** `frames.npz` stores at most 50 frames per route (`n_frames`
  21 to 50), so a last-100 slice is the W = 50 window; the row is recorded and not run.

| id | date | pool | settings | score (CustomObstacles / Wall / PedestriansOnRoad) | p vs B3-behaviour / B3-infraction | methods tried |
|---|---|---|---|---|---|---|
| m23 | 2026-11-20 | H21 x3 | step 2: reproduce on the corrected manifest; point score must equal 0.395 exactly; bootstrap seeds 0, 1, 2 | 0.395 (0.210 / 0.529 / 0.444) | 0.007 / 0.173; 0.007 / 0.172; 0.007 / 0.182 (bootstrap seeds 0; 1; 2) | 219 |
| B3-behaviour | 2026-11-20 | H21 x3 | step 2: reproduce; must equal 0.152 exactly | 0.152 (0.191 / 0.165 / 0.101) | — | 219 |
| B3-infraction | 2026-11-20 | H21 x3 | step 2: reproduce; must equal 0.287 exactly | 0.287 (0.394 / 0.200 / 0.267) | — | 219 |
| m40 | 2026-11-20 | H21 x3 | corrected manifest (for the step 3-4 comparison) | 0.310 (0.169 / 0.429 / 0.333) | 0.072 / 0.457 | 219 |
| j09 | 2026-11-20 | H21 x3 | corrected manifest (for the step 3-4 comparison) | 0.298 (0.194 / 0.440 / 0.261) | 0.003 / 0.346 | 219 |
| m23 | 2026-11-20 | H21 s24 | as H21b m23, refit on the pool's rows; bootstrap seeds 0, 1, 2 (step 5) | 0.364 (0.188 / 0.571 / 0.333) | 0.387 / 0.333; 0.374 / 0.335; 0.382 / 0.342 (bootstrap seeds 0; 1; 2) | 219 |
| m40 | 2026-11-20 | H21 s24 | as H21b m40, refit on the pool's rows | 0.306 (0.186 / 0.400 / 0.333) | 0.524 / 0.485 | 219 |
| j09 | 2026-11-20 | H21 s24 | as H21b j09, refit on the pool's rows | 0.331 (0.308 / 0.400 / 0.286) | 0.329 / 0.294 | 219 |
| B3-behaviour | 2026-11-20 | H21 s24 | `b3_behaviour.py` refit on the pool's rows (rival) | 0.318 (0.300 / 0.278 / 0.375) | — | 219 |
| B3-infraction | 2026-11-20 | H21 s24 | `b3_infractions.py` on the pool's rows (reported rival) | 0.308 (0.364 / 0.227 / 0.333) | — | 219 |
| m23 | 2026-11-20 | H21 s25 | as H21b m23, refit on the pool's rows; bootstrap seeds 0, 1, 2 (step 5) | 0.349 (0.213 / 0.333 / 0.500) | 0.443 / 0.443; 0.451 / 0.438; 0.461 / 0.458 (bootstrap seeds 0; 1; 2) | 219 |
| m40 | 2026-11-20 | H21 s25 | as H21b m40, refit on the pool's rows | 0.295 (0.185 / 0.200 / 0.500) | 0.533 / 0.535 | 219 |
| j09 | 2026-11-20 | H21 s25 | as H21b j09, refit on the pool's rows | 0.420 (0.176 / 0.333 / 0.750) | 0.176 / 0.180 | 219 |
| B3-behaviour | 2026-11-20 | H21 s25 | `b3_behaviour.py` refit on the pool's rows (rival) | 0.327 (0.231 / 0.417 / 0.333) | — | 219 |
| B3-infraction | 2026-11-20 | H21 s25 | `b3_infractions.py` on the pool's rows (reported rival) | 0.337 (0.400 / 0.278 / 0.333) | — | 219 |
| m23 | 2026-11-20 | H21 s26 | as H21b m23, refit on the pool's rows; bootstrap seeds 0, 1, 2 (step 5) | 0.330 (0.156 / 0.500 / 0.333) | 0.028 / 0.126; 0.032 / 0.137; 0.032 / 0.141 (bootstrap seeds 0; 1; 2) | 219 |
| m40 | 2026-11-20 | H21 s26 | as H21b m40, refit on the pool's rows | 0.385 (0.156 / 0.500 / 0.500) | 0.072 / 0.169 | 219 |
| j09 | 2026-11-20 | H21 s26 | as H21b j09, refit on the pool's rows | 0.197 (0.174 / 0.250 / 0.167) | 0.015 / 0.443 | 219 |
| B3-behaviour | 2026-11-20 | H21 s26 | `b3_behaviour.py` refit on the pool's rows (rival) | 0.124 (0.222 / 0.111 / 0.040) | — | 219 |
| B3-infraction | 2026-11-20 | H21 s26 | `b3_infractions.py` on the pool's rows (reported rival) | 0.216 (0.417 / 0.120 / 0.111) | — | 219 |
| m23 | 2026-11-20 | H21 s25+s26 | as H21b m23, refit on the pool's rows; bootstrap seeds 0, 1, 2 (step 5) | 0.352 (0.191 / 0.364 / 0.500) | 0.035 / 0.250; 0.036 / 0.249; 0.035 / 0.261 (bootstrap seeds 0; 1; 2) | 219 |
| m40 | 2026-11-20 | H21 s25+s26 | as H21b m40, refit on the pool's rows | 0.356 (0.169 / 0.400 / 0.500) | 0.038 / 0.242 | 219 |
| j09 | 2026-11-20 | H21 s25+s26 | as H21b j09, refit on the pool's rows | 0.246 (0.145 / 0.259 / 0.333) | 0.050 / 0.572 | 219 |
| B3-behaviour | 2026-11-20 | H21 s25+s26 | `b3_behaviour.py` refit on the pool's rows (rival) | 0.162 (0.207 / 0.196 / 0.083) | — | 219 |
| B3-infraction | 2026-11-20 | H21 s25+s26 | `b3_infractions.py` on the pool's rows (reported rival) | 0.278 (0.409 / 0.186 / 0.238) | — | 219 |
| m23 | 2026-11-20 | H21 s24+s26 | as H21b m23, refit on the pool's rows; bootstrap seeds 0, 1, 2 (step 5) | 0.348 (0.182 / 0.462 / 0.400) | 0.005 / 0.223; 0.009 / 0.224; 0.007 / 0.236 (bootstrap seeds 0; 1; 2) | 219 |
| m40 | 2026-11-20 | H21 s24+s26 | as H21b m40, refit on the pool's rows | 0.308 (0.161 / 0.364 / 0.400) | 0.071 / 0.429 | 219 |
| j09 | 2026-11-20 | H21 s24+s26 | as H21b j09, refit on the pool's rows | 0.275 (0.256 / 0.368 / 0.200) | 0.000 / 0.367 | 219 |
| B3-behaviour | 2026-11-20 | H21 s24+s26 | `b3_behaviour.py` refit on the pool's rows (rival) | 0.126 (0.191 / 0.125 / 0.062) | — | 219 |
| B3-infraction | 2026-11-20 | H21 s24+s26 | `b3_infractions.py` on the pool's rows (reported rival) | 0.261 (0.391 / 0.170 / 0.222) | — | 219 |
| m23 | 2026-11-20 | H21 s24+s25 | as H21b m23, refit on the pool's rows; bootstrap seeds 0, 1, 2 (step 5) | 0.447 (0.184 / 0.727 / 0.429) | 0.010 / 0.086; 0.013 / 0.099; 0.011 / 0.083 (bootstrap seeds 0; 1; 2) | 219 |
| m40 | 2026-11-20 | H21 s24+s25 | as H21b m40, refit on the pool's rows | 0.259 (0.176 / 0.400 / 0.200) | 0.383 / 0.650 | 219 |
| j09 | 2026-11-20 | H21 s24+s25 | as H21b j09, refit on the pool's rows | 0.330 (0.294 / 0.364 / 0.333) | 0.098 / 0.426 | 219 |
| B3-behaviour | 2026-11-20 | H21 s24+s25 | `b3_behaviour.py` refit on the pool's rows (rival) | 0.250 (0.242 / 0.156 / 0.350) | — | 219 |
| B3-infraction | 2026-11-20 | H21 s24+s25 | `b3_infractions.py` on the pool's rows (reported rival) | 0.321 (0.381 / 0.250 / 0.333) | — | 219 |
| m23 W20 | 2026-11-20 | H21 x3 | exploratory: window = last 20 frames, M = 10 | 0.308 (0.210 / 0.529 / 0.185) | 0.019 / 0.388 | 219 |
| m23 W100 | 2026-11-20 | H21 x3 | exploratory: window = last 100 frames, M = 10 (not computable, see above) | not run: `frames.npz` stores at most 50 frames | — | 219 |
| m23 M5 | 2026-11-20 | H21 x3 | exploratory: W = 50, top 5 | 0.343 (0.168 / 0.529 / 0.333) | 0.021 / 0.301 | 219 |
| m23 M15 | 2026-11-20 | H21 x3 | exploratory: W = 50, top 15 | 0.395 (0.210 / 0.529 / 0.444) | 0.003 / 0.160 | 219 |

Scored 2026-11-20 (measured; dev; `results/h21/robust-h21b/report.md`). Step 2 reproduces the recorded run exactly:
all nine axis files are equal, and m23 0.39464674758792406, B3-behaviour 0.15227800692172758 and B3-infraction
0.2868686868686869 match to the last digit. On point scores, m23 is above both rivals in every single seed and every
leave-one-out pool. Its smallest margins are in s25: +0.022 over B3-behaviour and +0.012 over B3-infraction. The 95%
interval of m23 − B3-behaviour is above 0 only on the full pool, s24+s26 and s24+s25, at all three bootstrap seeds.
It includes 0 in every single seed and in s25+s26. The interval of m23 − B3-infraction includes 0 everywhere. m23 is
not first everywhere: j09 is higher in s25, and m40 is higher in s26 and in s25+s26. Sensitivity (exploratory):
W = 20 gives 0.308, top 5 gives 0.343, and top 15 gives 0.395 (14 distinct axes, unchanged). The rows were refit per
pool, not rebuilt from the per-seed caches. Count unchanged: 219.

### Tried count after the 2026-11-20 laptop batches (reconciled by the orchestrator)

The j16-j17 and j18-j19 batches ran in parallel and each counted from 219. Reconciled: j16, j16+route and j17+route
are 3 tries, j18 and j19 are 2, so **224 methods tried in total** (exploratory, dev, H21b only). The H21b robustness
rows are rescores and add nothing.

### Exploratory, H21b pool, laptop j24-j25 (2026-11-20), rows written before any score

Laptop worker 20261120-055958-30070, work item 4, the temporal lane ("temporal models over the frame sequence, not
window means"). Exploratory, dev, H21b only; nothing here can enter the UniAD read (`docs/prereg-views.md`, tag
`views-prereg-v1`), and nothing here is significant, confirmed or a finding.
- **How j24 differs from earlier temporal rows.** j24 is a predictive model. It fits one linear model of how the
  policy's state moves from frame to frame, then describes each route by what that model failed to predict. j16/j17
  summarised step sizes and net displacement (how far the state moves, 0.272 / 0.279 pooled; lane stopped). j09 fits
  an HMM and describes a route by which regimes it occupies. m30 fits a straight-line trend per route. j06 removes a
  prediction from kinematics across routes, not over time. No row has used a residual against learned dynamics.
- **Idea.** A failure the policy's own dynamics did not expect should show as a direction the autoregression cannot
  predict, and routes with the same gap should share that direction.
- **Pool:** H21b, 593 routes, 174 failing, `results/savio/f2d-h21b/pool/frames.npz` (L8, last 50 frames) and
  `cache.npz` (whole-route L8 for m03). The method reads only cache arrays and the pass/fail flag as m03 reads it;
  never `routes.jsonl`, the manifest or route types. Rows keep the salted order.
- **Scoring:** `sprint_score.py` under A2/A1, gaps CustomObstacles / Wall / PedestriansOnRoad, decoys as in
  `results/h21/j18/commands.sh`, primary rival B3-behaviour, B3-infraction reported, manifest
  `results/h21/j18/manifest-pair-fixed.json` (pair without the `-sNN` suffix, 100 pairs). Outputs `results/h21/j24/`.
- **Count:** only the pooled row is scored and it is one try, "224 + 1 laptop try this batch"; j25 would be "224 + 2".
- **Robustness, not tries:** j24 pooled rerun with ridge alpha 0.3 and 3.0 (0.3x and 3x), 200 replicates. Alpha 1.0
  stays the j24 score whatever these show.
- **Rule fixed now:** j25 runs only if j24 pooled lands below m23 (0.395). Its row is written before it is scored, with
  a reason from j24's own outputs (no key read), and it is the last try in this section.

| id | date | pool | settings | score (CustomObstacles / Wall / PedestriansOnRoad) | p vs B3-behaviour / B3-infraction | methods tried |
|---|---|---|---|---|---|---|
| j24 | 2026-11-20 | H21 x3 | `j24_ar.py` defaults: `frames.npz` L8, last 50 frames (21 to 50 valid), one RMS scale + unwhitened PCA 16 on all frames (j09's projection); one ridge VAR(2) (sklearn `Ridge`, alpha 1.0, unpenalised intercept) fit on every route's frames, no labels; per route the residual at each frame from the third on; features = mean residual vector over the last 10 frames (16-d) and residual norm mean, max, last-10 mean minus first-10 mean (3-d); each block standardised over all routes and divided by sqrt(width) (m06); Ward on failing routes, cuts 2/3/5 (`axes_from`). Cluster order (label-free): coarse cut first, largest first within a cut, as j09/j16. Pooled by `pool_axes.py` with whole-route L8 (m03), whole-route first. Only the pooled row is scored | 0.269 (0.210 / 0.529 / 0.068); failing-only chance 0.122; recall at 0.5 0.33; decoy hits 0 | +0.117 [−0.003, +0.287], p 0.029 / −0.018 [−0.157, +0.167], p 0.50 | 224 + 1 |
| j25 | 2026-11-20 | H21 x3 | j24 with `--direction-only`: same projection and the same ridge VAR(2) (alpha 1.0); the norm block is dropped; the feature is each route's mean residual vector over its last 10 frames in j09's unwhitened PCA space, with no per-dimension scaling and no centring (zero stays "as predicted"), scaled to unit length, so Ward (cuts 2/3/5, `axes_from` order) groups failing routes by the direction of surprise and not its size. Pooled with whole-route L8 first as j24. Only the pooled row is scored | 0.272 (0.210 / 0.529 / 0.077); failing-only chance 0.123; recall at 0.5 0.33; decoy hits 0 | +0.120 [−0.009, +0.283], p 0.035 / −0.015 [−0.165, +0.165], p 0.52 | 224 + 2 |

j24 scored 2026-11-20 on the laptop (measured; exploratory, dev, H21b only; `results/h21/j24/report-j24.json`). It sits
below m23 (0.395) and is not separated from B3-infraction. Ridge alpha 0.3 and 3.0 (robustness, not tries, 200
replicates) gave the same axes and the same 0.269.

j25, written after j24 was scored (one look at the answer; exploratory). Reason, from j24's own features and no key
read: on j24's failing routes, the first Ward split (89 / 85 routes) is carried by the 3-dim norm block (between-split
share of that block's variance 0.459, measured) and almost not by the 16-dim direction block (0.010). So j24 grouped
failing routes by how much surprise they carry, and the idea it was meant to test, a shared direction of surprise, was
never what the tree split on. j25 keeps only the direction. Per-dimension scaling and centring were rejected while
writing its unit test, before any j25 score: on a toy, scaling every dimension to the same size lifts the noise
dimensions to the size of the signal, and centring turns a small surprise along a direction into a negative value
along it. Last try in this section whatever it scores.

j25 scored 2026-11-20 on the laptop (measured; exploratory, dev, H21b only; `results/h21/j24/report-j25.json`).
Keeping only the direction of surprise moved PedestriansOnRoad from 0.068 to 0.077. CustomObstacles and Wall stay at
m23's values, and five of the ten pooled axes come from the whole-route view; no per-axis attribution was run. Both
rows are about 0.12 below m23 and neither is separated from B3-infraction. The VAR(2) predicts the projected frames
well (one-step R² 0.896, in-sample, measured), and its residual size rises over failing routes' last frames (2.39 to
3.29) while staying flat on passing ones (2.24 to 2.45). So the surprise is about failing, not about which gap. The
temporal lane keeps j09 (0.298) as its best on H21b. The batch stops here: 224 + 2 laptop tries. Outputs and commands:
`results/h21/j24/`.

### Exploratory, H21b pool, laptop j22-j23 (2026-11-20), rows written before any score

Laptop worker 20261120-055955-27931, work item 4, open lane "dictionary methods on long windows with new statistics".
Exploratory, dev, H21b only; nothing here can enter the UniAD read (`docs/prereg-views.md`, tag `views-prereg-v1`).
- **Prior dictionary rows:** v1 and B7/B7-pool read dictionary latents with B7's activation statistics; m01 ranked
  B7's latents by enrichment; m14 trained a top-64 dictionary on 6-frame windows and read it with B7-pool and the
  error-aware ranking (0.000, B7's statistics fail on short episodes). No row has trained a dictionary on single
  frames of the 50-frame window and read it with a within-route temporal statistic. j22 does not use B7's statistics
  or B7-pool.
- **Pool and scoring:** H21b, 593 routes, 174 failing; inputs `results/savio/f2d-h21b/pool/{frames.npz,cache.npz}`.
  `sprint_score.py` under A2/A1 as `results/h21/j18/commands.sh`: gaps CustomObstacles, Wall, PedestriansOnRoad;
  the six decoys; primary rival B3-behaviour, B3-infraction reported; 2,000 replicates; manifest copy with `pair`
  stripped of its `-sNN` suffix (100 Fail2Drive pairs). Outputs `results/h21/j22/`.
- **Count:** only the pooled row is scored; each scored row is one try, written "224 + n laptop tries this batch".
- **Robustness, not tries:** j22 pooled rerun with dictionary seeds 1 to 3 at 200 replicates. Seed 0 stays the j22
  score whatever these show.
- **Rule fixed now:** j23 runs only if j22 pooled lands below m23 (0.395); its row is written before its score, with
  a reason from j22's own outputs (no key read), and it is the last try in this section.
- **Label-free fit check before this row (no score read):** at alpha 1.0 the codes use 3.48 atoms per frame on
  average over 29,279 valid frames; no frame has an empty code and every atom is used. CPU time 12 s.

| id | date | pool | settings | score (CustomObstacles / Wall / PedestriansOnRoad) | delta vs B3-behaviour / B3-infraction [95% interval], p | methods tried |
|---|---|---|---|---|---|---|
| j22 | 2026-11-20 | H21b | `j22_dict.py` defaults: `frames.npz` `driving_queries` L8, every valid frame of every route (right-aligned, 21 to 50 per route); units standardised over all frames, PCA 32 fit on all frames, scores divided by their global RMS; `MiniBatchDictionaryLearning` 64 atoms, alpha 1.0, batch 256, 20 epochs, `random_state` 0, codes by lasso_lars at alpha 1.0; per route and atom the mean absolute code over the last 10 valid frames minus over the earlier valid frames (frames 1-40 of a full window), and the share of the last 10 frames where the atom is active; 128 columns standardised over all routes; Ward on the failing routes, cuts 2/3/5 (A2 continuation), ranked by cut then size, largest first (label-free, as m15); top 10. Pooled by `pool_axes.py` with whole-route L8 (m03), whole-route first. Only the pooled row is scored | 0.286 (0.210 / 0.529 / 0.120); failing-only chance 0.125; recall at 0.5 0.33; decoy hits 0 | +0.134 [+0.006, +0.297], p 0.019 / −0.000 [−0.146, +0.172], p 0.46 | 224 + 1 laptop try this batch |
| j23 | 2026-11-20 | H21b | j22 unchanged (same frames, PCA, dictionary, seed 0, codes) except `--columns change`: only the 64 late-minus-early mean-absolute-code columns, the 64 late active-share columns dropped; standardised over all routes, Ward 2/3/5, top 10; pooled with whole-route L8, whole-route first. Reason, from j22's own outputs with no key read: j22's failing-route cuts sort routes by speed over the last 10 frames (cut 2: mean late speed 16.7 in the 40-route group against 7.1 in the 134-route group); the leading principal component of the share block correlates with late speed at r 0.53, of the change block at r 0.17. A late active share is a level, as a window mean is, and here it mostly encodes how fast the car is going, which B3-behaviour already reads. Last try in this section whatever it scores | 0.269 (0.210 / 0.529 / 0.068); failing-only chance 0.122; recall at 0.5 0.33; decoy hit rate 0.1 | +0.117 [−0.015, +0.283], p 0.047 / −0.018 [−0.167, +0.165], p 0.54 | 224 + 2 laptop tries this batch |

j22 scored 2026-11-20 on the laptop (measured; exploratory, dev, H21b only; `results/h21/j22/report-j22.json`). It sits below m23 (0.395) and level with B3-infraction (−0.000, p 0.46). CustomObstacles and Wall equal m23's values, which the shared whole-route source probably carries (no per-axis attribution run, unverified); PedestriansOnRoad is 0.120 against m23's 0.444. Dictionary seeds 1 to 3 (robustness, not tries, 200 replicates): 0.304, 0.289, 0.301, so seeds 0 to 3 span 0.286 to 0.304; against B3-infraction p is 0.42 to 0.48 for every seed. j23 is run under the rule above; its row was written before its score.

j23 scored 2026-11-20 on the laptop (measured; exploratory, dev, H21b only; `results/h21/j22/report-j23.json`). Dropping the share columns lowered the score: PedestriansOnRoad fell from j22's 0.120 to 0.068, near failing-only chance, and one pooled axis now hits a decoy. CustomObstacles and Wall stay at the whole-route view's values. The j23 source splits the failing routes very unevenly (its first cut is 149 against 25), so the change columns alone give mostly large groups. Both rows are below m23 (0.395) and level with B3-infraction. Reading: a per-frame dictionary read by late-versus-early statistics adds nothing over the whole-route view here; m23's window view (PedestriansOnRoad 0.444) stays the best second source. The section stops here (two laptop tries, 224 + 2). Outputs and commands: `results/h21/j22/`.

**Tried count after the j22-j25 batches (reconciled 2026-11-20 06:40).** The two laptop batches ran in parallel and
each wrote its tries as "224 + n". In landing order: j24 = 225, j25 = 226, j22 = 227, j23 = 228. **228 methods tried
in total** (exploratory, dev, H21b only). Robustness reruns (j24 ridge alpha, j22 dictionary seeds) add nothing.

### Exploratory, H21b pool, laptop j20-j21 (2026-11-20), rows written before any score

Laptop worker 20261120-055952-26854, work item 4, open lane "contrastive or self-supervised embeddings of routes".
Batch 5 left this lane out (reasons above); j20 runs it at a laptop scale. Exploratory, dev, H21b only; nothing here
can enter the UniAD read (`docs/prereg-views.md`, tag `views-prereg-v1`).
- **Not a repeat:** j16/j17 summarise frame-to-frame change and j18/j19 fit a mixture to all routes. j20 learns its
  own route embedding from the frame sequence with a contrastive loss that never sees pass/fail or route types.
- **Inputs:** only `results/savio/f2d-h21b/pool/frames.npz` (route ids, `frames` at layer 8, `meta.success` for the
  clustering step as m03 reads it), in its salted row order. No manifest, no `routes.jsonl`, no route types.
- **Scoring:** `sprint_score.py` under A2/A1, gaps CustomObstacles / Wall / PedestriansOnRoad, decoys as in
  `results/h21/j18/commands.sh`, primary rival B3-behaviour, B3-infraction reported, on
  `results/h21/j18/manifest-pair-fixed.json` (pair without the `-sNN` suffix, 100 Fail2Drive pairs). Only the pooled
  row is scored. Outputs `results/h21/j20/`.
- **Count:** each scored row is one try, written "224 + n laptop tries this batch"; the orchestrator reconciles with
  the j22-j25 batches running in parallel.
- **Robustness, not tries:** j20 pooled is rerun with training seeds 1 to 3 at 200 replicates. Seed 0 stays the j20
  score whatever these show.
- **Rule fixed now:** j21 runs only if j20 pooled lands below m23 (0.395). Its row is written before its score, with a
  reason taken from j20's own outputs (no key read), and it is the last try in this section.

| id | date | pool | settings | score (CustomObstacles / Wall / PedestriansOnRoad) | delta vs B3-behaviour / B3-infraction [95% interval], p | methods tried |
|---|---|---|---|---|---|---|
| j20 | 2026-11-20 | H21b | `j20_ssl.py` defaults. Input: `frames.npz` layer 8, the last 50 frames (left NaN padding masked); each column standardised over every valid frame of every route, PCA 64 fit on all valid frames (`random_state` 0), scores standardised. Encoder: Conv1d(64, 64, 5) → GELU → Conv1d(64, 64, 5) → GELU → mean over valid frames → Linear(64, 32), output scaled to unit length. Training: SimCLR NT-Xent, temperature 0.1; two views per route, each a random contiguous sub-window of length uniform in [ceil(n/2), n] of its n valid frames plus Gaussian noise SD 0.1; the other routes in the batch are negatives; Adam lr 1e-3, weight decay 1e-4, batch 128, 100 epochs, all 593 routes, no labels; torch and numpy seed 0, CPU, one thread, deterministic algorithms. Embedding: each route's full window, no crop or noise. Axes: Ward on the failing routes' unit-length embeddings via `cache_methods.axes_from`, cuts 2, 3, 5, continued under A2 to 10 distinct axes; ranking label-free: cut order, largest cluster first within a cut. Pooled by `pool_axes.py` with whole-route L8 (m03, `route-L8`), whole-route first. Trained 140 s, NT-Xent 2.71 → 0.145 | 0.291 (0.243 / 0.529 / 0.100); failing-only chance 0.121; recall at 0.5 0.33; decoy hits 0 | +0.139 [+0.016, +0.296], p 0.011 / +0.004 [-0.139, +0.177], p 0.45 | 224 + 1 laptop try this batch |
| j21 | 2026-11-20 | H21b | j20 with one change: NT-Xent temperature 0.5 instead of 0.1 (`--temperature 0.5`); input, encoder, views, optimiser, 100 epochs, seed 0, clustering, ranking and pool (whole-route L8 first) as j20. Reason, from j20's own outputs (no key read): its Ward tree on the failing routes splits evenly (110 / 64 at cut 2; no top-10 axis under 12 routes), where m15 and whole-route L8 split off small tight groups (167 / 7, 166 / 8); its axes agree only loosely across training seeds (best-match Jaccard 0.10 to 0.73); and its embedding is only partly a linear function of the route's mean input (5-fold ridge R² 0.39 to 0.48 over seeds 0 to 3). A low temperature pushes routes to spread evenly over the sphere, which flattens compact groups; a higher one keeps more of the density structure. Trained 150 s, NT-Xent 4.71 → 3.62 | 0.280 (0.198 / 0.529 / 0.111); failing-only chance 0.120; recall at 0.5 0.33; decoy hits 0 | +0.127 [-0.006, +0.290], p 0.037 / -0.007 [-0.159, +0.180], p 0.51 | 224 + 2 laptop tries this batch |

j20 scored 2026-11-20 on the laptop (measured; exploratory, dev, H21b only; `results/h21/j20/report-j20.json`). It sits below m23 (0.395) and is not separated from B3-infraction. Wall equals m23's 0.529, CustomObstacles is 0.243 against m23's 0.210, and PedestriansOnRoad falls from m23's 0.444 to 0.100. Training seeds 1 to 3 (robustness, not tries, 200 replicates): 0.287, 0.274, 0.269, so seeds 0 to 3 span 0.269 to 0.291. j21 scored 0.280 (measured), below j20: the higher temperature made the Ward tree less even (137 / 37 at cut 2, two axes under 10 routes) but did not bring back the pedestrian group. Neither contrastive embedding recovers m23's PedestriansOnRoad, which comes from m15's Ward window view. The batch stops here (two laptop tries). Details: `results/h21/j20/report.md`.

**Tried count after j20-j21 (reconciled 2026-11-20 15:55).** j20 and j21 were written as "224 + n" in parallel with
j22-j25 and landed after them: j20 = 229, j21 = 230. **230 methods tried in total** (exploratory, dev, H21b only).
The j20 training-seed reruns add nothing.

### Diagnostic: which source supplies the best axis in pooled j rows (2026-11-20)

This is a diagnostic, not a try, so 230 tried stands (exploratory, dev, H21b only; `results/h21/attribution/report.md`). In m23 and every
pooled j row (j16+route to j25), Wall's best axis is whole-route L8's axis #4 (12 routes, 0.529, measured), and
CustomObstacles' best axis is whole-route L8's axis #5 (116 routes, 0.210, measured) except in j20 and j21. j20's own
axis beats it (0.243, measured), and j21's view displaced that axis under `pool_axes.py`'s Jaccard 0.8 skip, so its
CustomObstacles fell to 0.198 (measured). Otherwise only PedestriansOnRoad moves, so a view pooled this way beats m23's
0.395 only if it exceeds m15's 0.444 on PedestriansOnRoad (best so far 0.206, measured) or beats 0.210 or 0.529 itself.

### Exploratory, H21b pool, laptop j26-j27 (2026-11-20), rows written before any score

Laptop worker 20261120-155431-29349, work item 4, open lane "probes beyond logistic". Exploratory, dev, H21b only;
nothing here can enter the UniAD read (`docs/prereg-views.md`, tag `views-prereg-v1`), and nothing here is
significant, confirmed or a finding.
- **Idea.** InfEmbed (Wang et al., NeurIPS 2023) and Domino cluster per-example explanations, not raw features.
  Routes that fail for the same reason should need the same input directions to be called failing, even when their
  raw activations differ. j26 clusters failing routes by the attribution of a nonlinear pass/fail probe.
- **How j26 differs from the prior probe rows.** m04 fits one in-sample logistic probe and clusters every failing
  route in the same fixed subspace (top-|coefficient| components scaled by the coefficient), so routes are still
  compared by their raw values there. m47 embeds routes by random-forest leaf co-membership from a forest that saw
  every route, and failed (0.154). m19 used probe AUROC to pick layers and found the probe reads window position.
  j26 is cross-fitted (no route is explained by a probe that saw it), nonlinear, explains each route locally
  (gradient times input differs per route), and removes position directions before the probe is fit. Chris's probe
  diagnostic (Outcome 1: activations plus behaviour never beat behaviour alone) is about supervised gap probes; j26
  uses only pass/fail and does not test that question.
- **m19 position confound, how j26 handles it.** The cache arrays allow no window whose position is the same for both
  outcomes and that also covers the failure: `frames.npz` and the `cache-w50.npz` window both end at the failure or
  the route end, the whole-route summary runs past the failure on failing routes, and the early window (first 50
  frames) is at the same place for everyone but holds pass/fail AUROC of only 0.679 with a logistic probe (measured,
  label-free). So j26 removes position. Each window frame gets log(step since start) and log(1 + steps to the
  route's end) from the cache's `step` array (window located by `meta.failure_step`, the rule `cache_pool.py` used;
  frame counts and per-frame speeds match `frames.npz` exactly on all 593 routes, measured). Each route takes their
  window mean. Each position is a separate target within each outcome (steps-to-end is constant on passing routes and
  dropped, so three targets). Directions of the PCA 32 window features that predict a target (ridge alpha 1, 5 folds
  over the salted order) are removed one at a time until no target has cross-fitted R² above 0.05 (cap 16).
- **Position check, run before this row (label-free, pass/fail only, no score read;
  `results/h21/j26/position-check.json`).** 13 directions removed (measured). Among failing routes, log window-end
  step is predicted from the probe's inputs at cross-fitted R² 0.786 before removal and 0.126 after (RidgeCV); a
  boosted-tree regressor still gets 0.588 after, so nonlinear position information remains (unverified how much the
  probe uses it). Pass/fail out-of-fold AUROC of the MLP probe: 0.931 before, 0.929 after; window-end step alone
  gives 0.733. Share of log failure-step variance explained by the failing-route clusters at cuts 2/3/5: m15's raw
  window clusters 0.142 / 0.148 / 0.276; j26 without removal 0.052 / 0.070 / 0.224; j26 0.008 / 0.044 / 0.057.
- **One deviation from the suggested design, decided on a toy before any score.** Attribution columns are not
  standardised before Ward. On a toy with two failure reasons and a large two-valued nuisance input
  (`tests/test_j26_attr.py`), Ward on raw inputs gives adjusted Rand index ≈ 0 with the reasons, on attributions
  0.88 / 0.96 / 0.94 (toy seeds 0/1/2), on standardised attributions 0.86 / 0.83 / 0.28: standardising lifts inputs
  the probe ignores to the size of those it uses (the same pitfall j25 found). No shap package is installed, so
  attribution is input gradient times input for an MLP.
- **Pool and scoring:** H21b, 593 routes, 174 failing; inputs `results/savio/f2d-h21b/pool/{frames.npz,cache.npz}`.
  The method reads only cache arrays and the pass/fail flag (and `failure_step` to place the window, as
  `cache_pool.py` and B3-behaviour do); never `routes.jsonl`, the manifest or route types; rows keep the salted order.
  `sprint_score.py` under A2/A1 as `results/h21/j24/commands.sh`: gaps CustomObstacles, Wall, PedestriansOnRoad; the
  six decoys; primary rival B3-behaviour, B3-infraction reported; 2,000 replicates; manifest
  `results/h21/j18/manifest-pair-fixed.json` (pair without `-sNN`, 100 pairs). Outputs `results/h21/j26/`.
- **Count:** only the pooled row is scored; each scored row is one try, "230 + n laptop tries this batch".
- **Robustness, not tries:** j26 pooled rerun with probe seeds 1, 2, 3 at 200 replicates. Seed 0 stays the j26 score.
- **Rule fixed now:** j27 runs only if j26 pooled lands below m23 (0.395); its row is written before its score, with a
  reason from j26's own outputs (no key read), and it is the last try in this section.

| id | date | pool | settings | score (CustomObstacles / Wall / PedestriansOnRoad) | delta vs B3-behaviour / B3-infraction [95% interval], p | methods tried |
|---|---|---|---|---|---|---|
| j26 | 2026-11-20 | H21b | `j26_attr.py` defaults, probe seed 0. `frames.npz` `driving_queries` L8, mean over each route's valid frames (21 to 50, the last before the failure or the route end), standardised over all routes, PCA 32 fit on all routes (`random_state` 0, m15's input). Position removal as above (13 directions, 19 inputs left). Probe: MLP 19 → 64 → 64 → 1, GELU, AdamW lr 3e-3, weight decay 1e-2, full batch, 300 epochs, BCE with positive weight passing/failing; inputs standardised with the training fold's mean and SD; 5 contiguous folds over the salted row order (`KFold`, no shuffle), never by pair or route type; torch seed 100 × seed + fold, one thread, deterministic algorithms. Attribution per held-out route: gradient of the logit times the fold-standardised input, divided by the RMS of that fold's held-out attributions; not standardised per column. Ward on the 174 failing routes' attributions, cuts 2/3/5 with A2 continuation (`axes_from`); ranking label-free: cut order, largest first within a cut (as m15). Top 10, pooled by `pool_axes.py` with whole-route L8 (m03, `route-L8`), whole-route first. Out-of-fold pass/fail AUROC 0.929 (measured, label-free). Only the pooled row is scored | 0.280 (0.232 / 0.529 / 0.079); failing-only chance 0.124; recall at 0.5 0.33; decoy hits 0 | +0.128 [+0.011, +0.298], p 0.014 / −0.007 [−0.144, +0.187], p 0.45 | 230 + 1 laptop try this batch |
| j27 | 2026-11-20 | H21b | j26 with one change, `--ensemble 10`: in each of the 5 folds, 10 MLP probes (torch seeds 1000 × k + fold, k = 0 to 9, so k = 0 is j26's probe) are trained on the same training fold; each held-out route's attribution and logit are the means over the 10, then divided by the fold's attribution RMS as in j26. Input, position removal (13 directions), probe settings, folds, Ward 2/3/5, ranking and pool (whole-route L8 first) as j26. Reason, from j26's own outputs with no key read (`results/h21/j26/j27-reason.json`): j26's source axes move with the probe seed. Mean best-match Jaccard between the seed 0 to 3 source axes is only 0.57 to 0.69, and the first Ward split is 25 / 149, 52 / 122, 58 / 116 and 72 / 102 for seeds 0 to 3 (measured). One MLP's local gradient is noisy, so part of what Ward splits on is that seed's noise; averaging over probes keeps what the probes share. Last try in this section whatever it scores | 0.269 (0.210 / 0.529 / 0.068); failing-only chance 0.124; recall at 0.5 0.33; decoy hits 0 | +0.117 [−0.011, +0.280], p 0.046 / −0.018 [−0.167, +0.161], p 0.53 | 230 + 2 laptop tries this batch |

j26 scored 2026-11-20 on the laptop (measured; exploratory, dev, H21b only; `results/h21/j26/report-j26.json`). It
sits below m23 (0.395) and level with B3-infraction (−0.007, p 0.45). Wall equals m23's 0.529, CustomObstacles is
0.232 against m23's 0.210, and PedestriansOnRoad is 0.079 against m23's 0.444. Probe seeds 1 to 3 (robustness, not
tries, 200 replicates): 0.273, 0.313, 0.269, so seeds 0 to 3 span 0.269 to 0.313; PedestriansOnRoad spans 0.068 to
0.188. j27 is run under the rule above; its row was written after j26's score and before j27's.

j27 scored 2026-11-20 on the laptop (measured; exploratory, dev, H21b only; `results/h21/j26/report-j27.json`).
Averaging 10 probes per fold did not help: 0.269, with PedestriansOnRoad at 0.068 (near failing-only chance) and
CustomObstacles and Wall at m23's values. Its first split is 69 / 105, and its source axes match the single-probe
sources only as well as those match each other (mean best-match Jaccard 0.55 to 0.67, measured), so averaging gave a
different tree, not one the single probes converge on. Whether two 10-probe ensembles agree with each other was not
run (unverified). Reading: once window position is removed, what a pass/fail probe uses does not separate these gaps
on this pool; the pass/fail signal survives removal (AUROC 0.929) but is shared across failure types. The section
stops here (two laptop tries, 230 + 2 = 232 methods tried, exploratory, dev, H21b only). Outputs and commands:
`results/h21/j26/`.

### Exploratory, H21b pool, laptop j28-j39 (2026-12-01), search reopened at Jerry's direction

C42's stop is reopened in part (`CONFLICTS.md`). Two families, each recipe committed before its score. Full rows,
diagnostics and commands: `results/h21/j28/report.md` (j28 to j33) and
`results/h21/20261201-004543-22863/report.md` (j34, j36, j38, j39; j35 and j37 were not run). Measured on the
laptop; exploratory, dev, H21b only. Rivals on the same pool: m23 0.395, B3-infraction 0.287, B3-behaviour 0.152
(top-10). Brackets are 95% pair-bootstrap intervals.

| id | mechanism | top-10 (CustomObstacles / Wall / PedestriansOnRoad) | minus B3-behaviour | minus m23 | methods tried |
|---|---|---|---|---|---|
| j28 | co-association over 200 k-means runs on two views, then Ward | 0.212 (0.243 / 0.268 / 0.125) | +0.060 [+0.010, +0.197] | −0.182 [−0.357, +0.053] | 232 + 1 |
| j29 | j28, groups ranked by cohesion | 0.149 (0.214 / 0.167 / 0.067) | −0.003 [−0.090, +0.190] | −0.245 [−0.443, +0.031] | 232 + 2 |
| j30 | image-window residual after matching to passing routes that drove alike | 0.288 (0.228 / 0.529 / 0.106) | +0.136 [+0.018, +0.310] | −0.107 [−0.274, +0.032] | 232 + 3 |
| j31 | j30, matches drawn from failing routes | 0.306 (0.269 / 0.529 / 0.120) | +0.154 [+0.037, +0.321] | −0.088 [−0.261, +0.065] | 232 + 4 |
| j32 | directions shared by image and planner windows (CCA) | 0.310 (0.244 / 0.529 / 0.156) | +0.158 [+0.028, +0.318] | −0.085 [−0.241, +0.061] | 232 + 5 |
| j33 | j32 with behaviour removed first | 0.282 (0.243 / 0.529 / 0.075) | +0.130 [+0.013, +0.300] | −0.112 [−0.293, +0.048] | 232 + 6 |
| j34 | consensus clustering, 300 perturbed runs | 0.157 (0.140 / 0.275 / 0.056) | +0.005 [−0.053, +0.094] | −0.238 [−0.457, −0.017] | 232 + 7 |
| j36 | mixture of pass/fail experts, pooled with whole-route L8 | 0.295 (0.258 / 0.529 / 0.099) | +0.143 [+0.016, +0.303] | −0.099 [−0.283, +0.033] | 232 + 8 |
| j38 | group, then verify on the other summary | 0.327 (0.387 / 0.429 / 0.167) | +0.175 [−0.005, +0.385] | −0.067 [−0.279, +0.146] | 232 + 9 |
| j39 | j38, verified on the early-route summary | 0.161 (0.387 / 0.000 / 0.097) | +0.009 [−0.075, +0.136] | −0.233 [−0.476, +0.029] | 232 + 10 |

Reading: none of the ten ranks above m23, and none is shown to rank below it except j34. PedestriansOnRoad stays at
0.167 or below on every row, against m23's 0.444. j38's CustomObstacles axis (0.387) is the best of any activation
row on this pool (m23 0.210, B3-infraction 0.394); whether it holds under pair resampling was not checked. The local
cache has no per-token image features and captions cover only seed 24's 52 failing routes, so a spatial readout and
a caption fusion were not possible here. The section stops here (232 + 10 = 242 methods tried).


### Exploratory, H21b pool, laptop j40+ (2026-12-08), rows written before any score

Laptop worker 20261208-143903-32478. One activation-grouping family not yet in this log, at most 5 tries. Exploratory,
dev, H21b only; nothing here can enter the UniAD read, and H27 is not read.
- **Family choice.** The brief named three families in order. All three already appear: dictionary learning (v1,
  m01, m14, j22), density clustering with HDBSCAN (m03's plan, j15) and spectral clustering on a k-nearest-neighbour
  graph (m12, `SpectralClustering(affinity="nearest_neighbors")`). Non-negative matrix factorisation (NMF) and
  grouping routes by their dominant atom (one atom per route, a partition) appear nowhere: j22 read dictionary codes
  with Ward, and B7 / m01 read overlapping fire sets of sparse autoencoder latents. So this section runs NMF with
  dominant-atom grouping, the only untried part of the first family.
- **Pool and scoring:** H21b, 593 routes, 174 failing, `results/savio/f2d-h21b/pool/cache-w50.npz` (and `cache.npz`
  for whole-route L8). `sprint_score.py` under A2/A1 as `results/h21/j28/commands.sh`: gaps CustomObstacles, Wall,
  PedestriansOnRoad; the six decoys; 2,000 replicates, bootstrap seed 0; manifest
  `results/h21/j18/manifest-pair-fixed.json` (pair without `-sNN`, 100 pairs); rivals B3-behaviour (primary) and m23,
  B3-infraction reported. Rank-averaged from `results/h21/rescore-final/score_views.py`. Outputs `results/h21/j40/`.
- **Rules fixed now.** Lead = a top-10 point score above m23's 0.395; a lead is frozen in `results/h21/j40/protocol.md`
  and not scored on H27 here. A try after j40 runs only if no earlier try is a lead, changes one thing, and takes its
  reason from the earlier tries' own label-free outputs (no key read); its row is committed before its score.

| id | date | pool | mechanism | score (CustomObstacles / Wall / PedestriansOnRoad) | minus B3-behaviour / minus m23 [95%] | methods tried |
|---|---|---|---|---|---|---|
| j40 | 2026-12-08 | H21b | `j40_nmf.py` defaults: m15's input (`driving_queries` L8, 50-frame window mean, standardised, PCA 32 on all routes, scores standardised), each score split into positive and negative parts (64 non-negative columns); sklearn NMF (`nndsvda`, `random_state` 0, max_iter 5000, tol 1e-6) on all 593 routes for K = 2, 3, 5, continued 6, 7, ... to 10 distinct axes (A2); atoms scaled to unit length, a route's dominant atom = its largest rescaled loading; axis = the failing routes with that dominant atom, K order, largest first. Pooled by `pool_axes.py` with whole-route L8 first (r11 order, as the j rows). Label-free output before scoring: source sizes 143, 31, 113, 41, 20, 79, 34, 33, 23, 5; pooled 166, 8, 31, 113, 12, 41, 116, 20, 38, 79 | 0.269 (0.210 / 0.529 / 0.068); rank-averaged 0.201; failing-only chance 0.124; recall at 0.5 0.33; decoy hits 0 | top-10: +0.117 [−0.009, +0.280], p 0.038 / −0.125 [−0.315, +0.012], p 0.929; rank-averaged: +0.085 [+0.007, +0.187] / −0.087 [−0.227, +0.011] | 242 + 1 |
| j41 | 2026-12-08 | H21b | `j40_nmf.py --ks 10`: j40 with one change, a single NMF with K = 10 atoms (the axis budget), so each atom is one axis; input, signed parts, NMF settings, dominant-atom rule, largest-first order and pool (whole-route L8 first) as j40. Reason, from j40's own outputs with no key read (`results/h21/j40/diag/j40-diagnostic.json`): at K 2 to 6 every dominant-atom group of failing routes has at least 5 routes and most have 20 or more, while m15's Ward window view (m23's window source) lists groups of 7, 8, 4 and 3 routes; those have no counterpart in j40 (best-match Jaccard 0.12 to 0.27). At larger K the failing groups shrink to that scale (K 8: 8 to 33; K 12: 5 to 39) and the atoms fit better (relative reconstruction error 0.65 at K 2, 0.52 at K 8, 0.46 at K 12). Label-free output before scoring: NMF hit its 5000-iteration cap at K 10 (sklearn ConvergenceWarning); source sizes 35, 29, 23, 22, 15, 14, 13, 9, 8, 6; pooled 166, 35, 8, 29, 23, 12, 22, 116, 15, 38 | 0.269 (0.210 / 0.529 / 0.068); rank-averaged 0.196; failing-only chance 0.126; recall at 0.5 0.33; decoy hits 0 | top-10: +0.117 [−0.005, +0.278], p 0.033 / −0.125 [−0.314, +0.014], p 0.948; rank-averaged: +0.080 [+0.012, +0.166] / −0.092 [−0.236, +0.016] | 242 + 2 |

Scored 2026-12-08 on the laptop (measured; exploratory, dev, H21b only; `results/h21/j40/report.md`). **No lead.** Both rows score 0.269 with the same per-gap values: CustomObstacles and Wall are the whole-route L8 view's (0.210, 0.529), and PedestriansOnRoad is 0.068 against m23's 0.444, near failing-only chance. Both are below m23 (intervals include 0) and level with B3-infraction (−0.018). After j41's score, a label-free check (`diag/j41-diagnostic.json`) shows K 10 did bring atoms closer to m15's small window groups (best match 0.57 for the 8-route group, 0.50 for the 4-route group, 0.91 for the 20-route group), and the gap scores still did not move. Reading: grouping routes by the dominant NMF atom of the window view adds nothing over the whole-route view on this pool. The section stops at two tries (242 + 2 = 244 methods tried). A third change would have to steer the atoms toward m15's groups, which j34's reading already called fitting to m23's axes.


### Exploratory, H21b pool, laptop j42+ (2026-12-08), change-point windows, rows written before any score

Laptop worker 20261208-172430-21669. One family, at most 5 tries. Exploratory, dev, H21b only; nothing here can
enter the UniAD read.
- **Family choice.** No row in this log places a route's window at a change point. The nearest rows keep the fixed
  window and change what is read from it: m07 and r05 (window minus the route's early mean), m26 (window minus the
  whole-route mean), m29 (several fixed lengths), m30 (slope over time) and j16-j17 (step-size statistics). So
  change-point windows are untried and this section runs them.
- **Recipe.** `j42_changepoint.py`: per route, the valid frames of `driving_queries` L8 from
  `results/savio/f2d-h21b/pool/frames.npz` (the last 50 frames at most), projected as j09/j16 (one RMS scale,
  unwhitened PCA 16 on all frames). The change point is the one split that maximises the multivariate mean-shift
  statistic t (T - t) / T * |mean before - mean after|^2. The window is centred on it. The window mean of raw L8 then
  goes through m03 exactly as m15 (m23's window source), and is pooled with whole-route L8 in m23's order (window
  source first). With a 50-frame window the script gives m15-source's axes exactly (checked, label-free).
- **Pool and scoring** as `results/h21/j40/commands.sh`: `sprint_score.py`, gaps CustomObstacles, Wall,
  PedestriansOnRoad, the six decoys, 2,000 replicates, manifest `results/h21/j18/manifest-pair-fixed.json` (pair
  without `-sNN`), rivals B3-behaviour (primary) and m23, B3-infraction reported, rank-averaged by `score_views.py`.
  Outputs `results/h21/j42/`.
- **Rules fixed now.** Lead = a top-10 point score above m23's 0.395. A lead is frozen in a committed
  `results/h21/j42/protocol.md` and then scored once on the H27 fresh pool; that held-out number is the only one that
  counts, and nothing is tuned on H27. A try after j42 runs only if no earlier try is a lead, changes one thing, and
  takes its reason from earlier label-free outputs or the scores already read; its row is committed before its score.

| id | date | pool | mechanism | score (CustomObstacles / Wall / PedestriansOnRoad) | minus B3-behaviour / minus m23 [95%] | methods tried |
|---|---|---|---|---|---|---|
| j42 | 2026-12-08 | H21b | `j42_changepoint.py` defaults: mean-shift split on the L8 PCA-16 trajectory, at least 5 frames each side; 20-frame window centred on the split (shifted to fit; m11 found 20 frames the best short window); m03 on the window mean (standardise, PCA 32, Ward 2/3/5 to 10 distinct axes); pooled window source first, then whole-route L8 (m23's order). Label-free output before scoring: the split lies a median 23 frames before the end (quartiles 11 and 33); source sizes 165, 9, 159, 6, 139, 20, 3, 3, 123, 16, best-match Jaccard to m15's axes 0.46 to 1.00; pooled 165, 9, 8, 6, 12, 116, 20, 38, 3, 5 | 0.330 (0.210 / 0.529 / 0.250); rank-averaged 0.244; failing-only chance 0.124; recall at 0.5 0.33; decoy hits 0 | top-10: +0.178 [+0.012, +0.394], p 0.016 / −0.065 [−0.162, +0.022], p 0.887; rank-averaged: +0.129 [+0.018, +0.276] / −0.044 [−0.097, +0.014] | 244 + 1 |
| j43 | 2026-12-08 | H21b | `j42_changepoint.py --place after`: j42 with one change, the window is the whole segment from the split to the last valid frame instead of 20 frames centred on the split; split, m03 and pool as j42. Reason: the split is where two segments with different means meet, so a window centred on it averages both regimes by construction; the segment after it is the one the route ends in. j42 scored no lead and lost PedestriansOnRoad (0.250 against m23's 0.444) while its axes stayed close to m15's (best match 0.46 to 1.00), so a window that mixes regimes looks like a blurred m15. Label-free output before scoring: segment length = frames from split to end, median 23 (quartiles 11 and 33); source sizes 169, 5, 127, 42, 114, 36, 13, 6, 109, 5, best-match Jaccard to m15's axes 0.27 to 0.94; pooled 169, 5, 8, 127, 42, 12, 116, 38, 13, 5 | 0.283 (0.210 / 0.529 / 0.109); rank-averaged 0.195; failing-only chance 0.122; recall at 0.5 0.33; decoy hits 0 | top-10: +0.130 [+0.002, +0.307], p 0.021 / −0.112 [−0.285, +0.051], p 0.787; rank-averaged: +0.079 [+0.011, +0.165] / −0.094 [−0.219, +0.003] | 244 + 2 |
| j44 | 2026-12-08 | H21b | `j42_changepoint.py --detector local`: j42 with one change, the detector. The window frame is where the mean of the 5 frames from it differs most from the mean of the 5 frames before it (the sharpest local jump), not the split of the whole sequence with the largest level shift; 20-frame centred window, m03 and pool as j42. Reason: j43 moved the window further from m15's (the post-split segment) and fell further (PedestriansOnRoad 0.109, against j42's 0.250), so the window's placement, not its span, is what is left to test; the whole-sequence statistic weights each split by t (T - t) / T, which favours splits near the middle of the sequence, so a short event near the end can lose to a slow drift. The brief named both detectors. Label-free output before scoring: the jump lies a median 24 frames before the end (10th to 90th percentile 5 to 44); it is the same frame as j42's split on 34% of routes and within 5 frames on 65%; source sizes 166, 8, 146, 20, 118, 28, 15, 5, 12, 3, best-match Jaccard to m15's axes 0.39 to 1.00; pooled 166, 8, 8, 20, 12, 118, 116, 28, 38, 15 | 0.316 (0.210 / 0.529 / 0.208); rank-averaged 0.233; failing-only chance 0.126; recall at 0.5 0.33; decoy hits 0 | top-10: +0.164 [+0.020, +0.335], p 0.009 / −0.079 [−0.238, +0.036], p 0.869; rank-averaged: +0.117 [+0.023, +0.231] / −0.055 [−0.168, +0.021] | 244 + 3 |

Scored 2026-12-08 on the laptop (measured; exploratory, dev, H21b only; `results/h21/j42/report.md`). **No lead.**
All three rows are below m23's 0.395 (intervals include 0) and above B3-behaviour. CustomObstacles and Wall stay at
the whole-route L8 view's values (0.210, 0.529) in every row; only PedestriansOnRoad moves, and it falls each time the
window leaves m15's fixed 50 frames: 0.250 (j42, 20 frames centred on the split), 0.208 (j44, centred on the local
jump), 0.109 (j43, the segment after the split), against m23's 0.444. Reading: on this pool the pedestrian axis
comes from the whole 50-frame run-up, not from the frames around where the activations shift. The section stops at
three tries (244 + 3 = 247 methods tried): the moves left in the family (a wider window, more segments) bring the
window back toward m15's, which would be fitting to m23. Nothing is frozen and H27 was not read.


### Exploratory, H21b pool, laptop j45+ (2026-12-08), sparse subspace clustering, rows written before any score

Laptop worker 20261208-225137-10787. One family, at most 5 tries. Exploratory, dev, H21b only; nothing here can
enter the UniAD read.
- **Family choice.** No row in this log groups routes by the subspace they lie on. Every grouping so far is by
  distance or density (Ward, average and complete linkage, k-means co-association j28 / j34, HDBSCAN j15, Gaussian
  mixtures m49 / j18 / j12, HMM states j09), by parts (NMF j40-j41, dictionaries j22, B7), or by a learned embedding
  (j20, j26). The nearest rows:
  - **m12 spectral** also runs spectral clustering, but its graph links routes that are near each other
    (k-nearest-neighbour affinity). Here a route links to the routes that rebuild it as a sparse linear combination,
    which can be far away along a shared direction.
  - **j13** fits a local subspace (the top 2 principal directions of 10 passing neighbours), but only to subtract it
    from a residual. Nothing is grouped by subspace.
  - **j40-j41 NMF** writes each route as a non-negative mix of a few shared atoms fitted to all routes. Here there
    are no atoms: the failing routes themselves are the dictionary, with signed weights, and the grouping comes from
    the graph of who uses whom, not the largest atom.
- **Recipe.** `j45_ssc.py` (sparse subspace clustering, Elhamifar and Vidal 2013, IEEE TPAMI 35:2765-2781; citation
  not yet checked against the ledger). m15's input exactly (L8, 50-frame window mean, standardise, PCA 32 on all
  routes, scores standardised). Each failing route, scaled to unit length, is written as a Lasso combination of the
  other failing routes. Coefficient columns are scaled by their largest value, the affinity is |C| + |C|^T, and
  spectral clustering on it gives k = 2, 3, 5, then 6, 7, ... to 10 distinct axes (A2). Pooled window source first,
  then whole-route L8 (m23's order), so each try is m23 with its window grouping replaced. Plumbing check: Ward on the
  same input gives m15-source's axes exactly (label-free, printed True).
- **Pool and scoring** as `results/h21/j42/commands.sh`: `sprint_score.py`, gaps CustomObstacles, Wall,
  PedestriansOnRoad, the six decoys, 2,000 replicates, manifest `results/h21/j18/manifest-pair-fixed.json` (pair
  without `-sNN`), rivals B3-behaviour (primary) and m23, B3-infraction reported, rank-averaged by `score_views.py`.
  Outputs `results/h21/j45/`.
- **Rules fixed now.** Lead = a top-10 point score above m23's 0.395 with the pair-clustered interval of the
  difference from m23 above zero. A lead is frozen in a committed `results/h21/j45/protocol.md` and then scored once
  on the H27 fresh pool; that number is the only one that counts, and nothing is tuned on H27. A try after j45 runs
  only if no earlier try is a lead, changes one thing, and takes its reason from earlier label-free outputs or the
  scores already read; its row is committed before its score.

| id | date | pool | mechanism | score (CustomObstacles / Wall / PedestriansOnRoad) | minus B3-behaviour / minus m23 [95%] | methods tried |
|---|---|---|---|---|---|---|
| j45 | 2026-12-08 | H21b | `j45_ssc.py` defaults: m15's input; failing routes at unit length; Lasso self-expression (no intercept, penalty 1/20 of each route's all-zero value, Elhamifar and Vidal's 20); affinity \|C\| + \|C\|^T after column max scaling; spectral clustering (precomputed, `random_state` 0) at k = 2, 3, 5 continued to 10 distinct axes, largest first within a k; pooled window source first, then whole-route L8. Label-free output before scoring: median 14 nonzero weights per route (`nonzero_per_route` in the source file); source sizes 168, 6, 164, 4, 137, 23, 4, 147, 10, 3, best-match Jaccard to m15's axes 0.05 to 0.93 (m15's 7-route axis is matched at 0.43, its 3-route axis at 0.02); pooled 168, 6, 8, 4, 12, 116, 23, 38, 4, 5 | 0.281 (0.210 / 0.529 / 0.103); rank-averaged 0.201; failing-only chance 0.119; recall at 0.5 0.33; decoy hit rate 0.1 | top-10: +0.129 [−0.016, +0.287], p 0.047 / −0.114 [−0.316, +0.044], p 0.828; rank-averaged: +0.085 [−0.002, +0.186] / −0.088 [−0.234, +0.024] | 247 + 1 |
| j46 | 2026-12-08 | H21b | `j45_ssc.py --unwhitened`: j45 with one change, the PCA 32 scores are not standardised before the routes are scaled to unit length (unwhitened, as j01 and j09's projection); self-expression, ratio 20, affinity, spectral schedule and pool (window source first, then whole-route L8) as j45. Reason, from j45's score and a label-free check run after it (`results/h21/j45/diag/graph-diag.json`, activations and pass/fail only): 9 principal components hold 80% of the window variance and 20 hold 90%, but m15's input gives all 32 components unit variance. That lifts low-variance directions to the size of the main ones, so a route is rebuilt from a median 14 others (j45) where the unwhitened units need 7 (raw 896 standardised units: 7; unwhitened PCA 32: 7, residual 0.135 against 0.154). A subspace method needs few, same-subspace neighbours; j45's denser graph split 168 / 6 and lost m15's pedestrian-scale groups (PedestriansOnRoad 0.103). The same scaling pitfall was found in j25 and j26. Label-free output before scoring: source sizes 137, 37, 131, 6, 117, 30, 18, 3, 122, 7, best-match Jaccard to m15's axes 0.05 to 0.79 and to j45's 0.05 to 1.00; pooled 137, 166, 37, 8, 6, 12, 117, 18, 5, 3 | 0.347 (0.179 / 0.529 / 0.333); rank-averaged 0.195; failing-only chance 0.121; recall at 0.5 0.33; decoy hits 0 | top-10: +0.195 [+0.038, +0.446], p 0.005 / −0.048 [−0.128, +0.096], p 0.733; rank-averaged: +0.080 [+0.019, +0.168] / −0.093 [−0.217, +0.027] | 247 + 2 |
| j47 | 2026-12-08 | H21b | `j45_ssc.py --unwhitened --ratio 10`: j46 with one change, the Lasso penalty at 1/10 of each route's all-zero value instead of 1/20, so each route is rebuilt from fewer others; input (unwhitened PCA 32), affinity, spectral schedule and pool as j46. Reason, from the two scores already read: going from j45 to j46 halved the median weights per route (14 to 7) and PedestriansOnRoad rose from 0.103 to 0.333, so this tests one more step in the same direction. Ratio 5 was checked label-free first and rejected: it leaves a median of 2 weights per route (max 10), the floor for a subspace of dimension 2 and close to a nearest-neighbour graph, which is m12's method. At ratio 10 the median is 4 (max 16), the graph is still one connected component, and the median rebuild residual is 0.177 (0.135 at ratio 20). Label-free output before scoring: source sizes 168, 6, 141, 27, 108, 51, 7, 2, 105, 42, best-match Jaccard to m15's axes 0.02 to 0.93 and to j46's 0.02 to 1.00; pooled 168, 6, 8, 27, 12, 108, 116, 51, 38, 7 | 0.269 (0.210 / 0.529 / 0.068); rank-averaged 0.203; failing-only chance 0.122; recall at 0.5 0.33; decoy hits 0 | top-10: +0.117 [+0.019, +0.287], p 0.011 / −0.125 [−0.300, +0.058], p 0.858; rank-averaged: +0.087 [+0.017, +0.195] / −0.085 [−0.222, +0.037] | 247 + 3 |

Scored 2026-12-08 on the laptop (measured; exploratory, dev, H21b only; `results/h21/j45/report.md`). **No lead.**
All three rows are below m23's 0.395, and every interval of the difference from m23 includes 0. All three are above
B3-behaviour on the point score and level with B3-infraction. Wall stays at the whole-route L8 view's 0.529 in every
row. PedestriansOnRoad is 0.103 (j45), 0.333 (j46) and 0.068 (j47), against m23's 0.444. Unwhitening the input (j46)
gave the best row, but one step further in sparsity (j47) gave back all of the gain, so j46 sits on a narrow peak.
j46's CustomObstacles fell to 0.179 because its 137-route first axis overlaps whole-route L8's 116-route axis at
Jaccard 0.82, so `pool_axes.py` skipped that axis. The section stops at three tries (247 + 3 = 250 methods tried):
the moves left (other penalty ratios, pooling order) would tune one knob around j46 by its score. Nothing is frozen
and H27 was not read.


### Exploratory, H21b pool, laptop j48+ (2026-12-09), archetypal analysis, rows written before any score

Laptop worker 20261209-001551-29742. One family, at most 5 tries. Exploratory, dev, H21b only; nothing here can
enter the UniAD read, and H27 is not read here.
- **Family choice.** No row in this log describes the failing set by its extreme points (`grep -i` for archetyp,
  convex, extrem and corner found nothing on 2026-12-09). Every grouping so far puts its groups at centres (Ward,
  k-means, Gaussian mixtures, HDBSCAN), at shared parts (NMF j40-j41, dictionaries j22, B7) or at shared subspaces
  (sparse subspace clustering j45-j47). Archetypal analysis (Cutler and Breiman 1994, Technometrics 36:338-347;
  citation not yet checked against the ledger) writes each failing route as a convex mix of k archetypes, and each
  archetype as a convex mix of failing routes, so the archetypes sit on the corners of the failing set. The nearest
  rows differ as follows:
  - **j40-j41 NMF** also groups routes by their largest weight, but its atoms are fitted to all routes, are only
    non-negative (not convex mixes of routes) and need the signed scores split in two.
  - **j45-j47 SSC** also builds from the failing routes themselves, but with sparse signed weights, and it groups by
    who rebuilds whom, not by a shared corner.
- **Recipe.** `j48_archetypes.py`: m15's input exactly (L8, 50-frame window mean, standardised, PCA 32 on all
  routes, scores standardised), failing routes only. The fit alternates convex least squares (non-negative least
  squares with a heavily weighted sum-to-one row): all mixing weights, then each archetype in turn, from a
  FurthestSum start (Mørup and Hansen 2012, Neurocomputing 80:54-63; citation not yet checked), so it has no random
  seed. A route joins its dominant archetype (largest weight). k = 2, 3, 5, continued to 10 distinct axes (A2,
  `cache_methods.axes_from_partitions`). Pooled window source first, then whole-route L8 (m23's order), so each try
  is m23 with its window grouping replaced. Tests: `tests/test_j48_archetypes.py` (on a toy triangle the fit finds
  the three corners and groups points by their nearest corner).
- **Pool and scoring** exactly as `results/h21/j45/commands.sh`: `sprint_score.py`, gaps CustomObstacles, Wall,
  PedestriansOnRoad, the six decoys, 2,000 replicates, manifest `results/h21/j18/manifest-pair-fixed.json` (pair
  without `-sNN`), rivals B3-behaviour (primary) and m23, B3-infraction reported, rank-averaged by `score_views.py`.
  Outputs `results/h21/j48/`.
- **Rules fixed now.** Lead = a top-10 point score above m23's 0.395 with the pair-clustered interval of the
  difference from m23 above zero. A lead is frozen in a committed `results/h21/j48/protocol.md` and the section
  stops; the orchestrator scores it once on H27. A try after j48 runs only if no earlier try is a lead, changes one
  thing, and takes its reason from earlier label-free outputs or the scores already read; its row is committed
  before its score.

| id | date | pool | mechanism | score (CustomObstacles / Wall / PedestriansOnRoad) | minus B3-behaviour / minus m23 [95%] | methods tried |
|---|---|---|---|---|---|---|
| j48 | 2026-12-09 | H21b | `j48_archetypes.py` defaults: m15's input (standardised PCA 32 scores), failing routes only; archetypal analysis at k = 2, 3, 5 (continued to 10 distinct axes, A2), each route to its dominant archetype, largest group first within a k; pooled window source first, then whole-route L8. Label-free output before scoring: relative residual (share of the failing set's variance left) 0.959, 0.922, 0.832 at k 2, 3, 5; median largest weight per route 0.71, 0.59, 0.39 (at k 5 the typical route is a mix, not near one corner); source sizes 152, 22, 140, 20, 14, 105, 41, 13, 10, 5, best-match Jaccard to m15's axes 0.21 to 0.91 (m15's 7-route axis matched at 0.33, its 4-route axis at 0.31, its 3-route axis at 0.60); pooled 152, 22, 8, 154, 12, 14, 116, 105, 38, 41 | 0.311 (0.210 / 0.529 / 0.192); rank-averaged 0.242; failing-only chance 0.122; recall at 0.5 0.33; decoy hits 0 | top-10: +0.158 [+0.020, +0.324], p 0.009 / −0.084 [−0.239, +0.026], p 0.882; rank-averaged: +0.126 [+0.029, +0.234] / −0.047 [−0.165, +0.027] | 250 + 1 |
| j49 | 2026-12-09 | H21b | `j48_archetypes.py --unwhitened`: j48 with one change, the PCA 32 scores are not standardised (unwhitened), so each component keeps its own variance; failing routes only, archetypal fit, dominant-archetype groups, k schedule and pool (window source first, then whole-route L8) as j48. Reason, from j48's own label-free fit and a label-free check after its score (activations and pass/fail only): 9 of the 32 components hold 85% of the window variance, but standardising gives all 32 the same variance, so the failing set becomes a round cloud with no strong corners. j48's archetypes then leave 83% of the failing set's variance unexplained at k 5, and the typical route's largest weight is 0.39, so a dominant-archetype group is mostly routes that are mixes. On the unwhitened scores the same fit leaves 35% at k 5 and the typical route's largest weight is 0.76, so the routes do sit near corners, which is the model archetypal analysis assumes. (j46 found the same scaling problem for subspace clustering.) Label-free output before scoring: relative residual 0.702, 0.601, 0.350 at k 2, 3, 5; median largest weight 0.77, 0.65, 0.76; source sizes 112, 62, 77, 63, 34, 94, 36, 25, 13, 6, best-match Jaccard to m15's axes 0.32 to 0.75 and to j48's 0.15 to 0.71 (m15's 7-route axis matched at 0.44, its 4-route axis at 0.67, its 3-route axis at 0.12); pooled 112, 166, 62, 8, 77, 63, 12, 34, 116, 94 | 0.282 (0.210 / 0.529 / 0.108); rank-averaged 0.182; failing-only chance 0.124; recall at 0.5 0.33; decoy hits 0 | top-10: +0.130 [+0.004, +0.289], p 0.023 / −0.112 [−0.294, +0.008], p 0.946; rank-averaged: +0.066 [+0.011, +0.137] / −0.106 [−0.239, −0.007] | 250 + 2 |
| j50 | 2026-12-09 | H21b | `j48_archetypes.py --corner 0.5`: j48 with one change (j48, not j49, because j49's better-fitting archetypes scored lower), the grouping rule. A route joins its dominant archetype's axis only if its largest weight is at least 0.5, so each axis holds the routes that are mostly one archetype and mixed routes join no axis; input (whitened, as m15), fit, k schedule and pool as j48. `cache_methods.axes_from_partitions` now skips a negative label (no caller produced one before; j48's axes are reproduced exactly). Reason, from j48's label-free fit (`results/h21/j48/diag/corner-diag.json`): at k 5 the typical route's largest weight is 0.39 and only 25% of routes reach 0.5, so j48's dominant-archetype groups are mostly mixed routes and do not test the family's idea that failure types sit at the corners. 0.5 is the smallest weight that is a majority of a route's mix; no other threshold was looked at. Label-free output before scoring: fit as j48; source sizes 152, 22, 124, 13, 4, 21, 10, 5, 4, 3, best-match Jaccard to m15's axes 0.10 to 1.00 and to j48's 0.20 to 1.00 (m15's 7-route axis matched at 0.50, its 8-route axis at 0.80, its 4-route axis at 0.80, its 3-route axis at 1.00); pooled 152, 22, 8, 154, 13, 12, 4, 116, 21, 38 | 0.316 (0.225 / 0.529 / 0.192); rank-averaged 0.227; failing-only chance 0.120; recall at 0.5 0.33; decoy hits 0 | top-10: +0.163 [+0.028, +0.346], p 0.006 / −0.079 [−0.202, +0.053], p 0.807; rank-averaged: +0.111 [+0.026, +0.217] / −0.061 [−0.172, +0.015] | 250 + 3 |

Scored 2026-12-09 on the laptop (measured; exploratory, dev, H21b only; `results/h21/j48/report.md`). **No lead.**
All three rows are below m23's 0.395, and every interval of the difference from m23 includes 0. All three are above
B3-behaviour (intervals above 0) and level with B3-infraction. Wall stays at the whole-route L8 view's 0.529 in every
row. PedestriansOnRoad is 0.192 (j48), 0.108 (j49) and 0.192 (j50), against m23's 0.444. The unwhitened input
(j49) fits the archetype model best (35% of the variance left at k 5, against 83%) and scores lowest, so a better
fit of the failing set's corners did not give better axes. Keeping only near-corner routes (j50) changed only
CustomObstacles (0.210 to 0.225). j50's row was committed 11 seconds after its score, not before; the row text was
written first and is unchanged (`docs/WHAT_BROKE.md`, 2026-12-09). The section stops at three of the five allowed
tries (250 + 3 = 253 methods tried): the family's two label-free levers, input scale and the corner rule, are
tested, and the moves left (another weight threshold, other k, pooling order) would tune a knob by its score.
Nothing is frozen, there is no `protocol.md`, and H27 was not read.


### Exploratory, H21b pool, laptop j51+ (2026-12-09), distances between frame distributions, rows written before any score

Laptop worker 20261209-035826-7718. One family, at most 5 tries. Exploratory, dev, H21b only; nothing here can enter
the UniAD read, and H27 is not read here.
- **Family choice.** No row in this log compares routes as distributions (`grep -i` for wasserstein, optimal
  transport, transport, distribution distance, MMD, energy distance, two-sample and kernel found nothing on
  2026-12-09). Every row summarises a route by a mean (or by one window, or by HMM occupancy, j09), then groups those
  points. Here a failing route is the cloud of its frames, and two routes are as far apart as their clouds are. The
  nearest rows differ as follows:
  - **m32** adds each route's standard deviation over frames to its mean. That keeps one spread number per
    dimension, not the shape of the cloud, and it still groups points by Ward.
  - **j09** reads the frame sequence through HMM states fitted to all routes. Here there is no fitted model, only a
    distance between the frame sets.
- **Recipe.** `j51_swd.py`: m15's PCA (L8 50-frame window mean from `cache-w50.npz`, standardised over all routes, PCA
  32 fitted on all routes, scores standardised), applied to every valid frame of the same route in
  `results/savio/f2d-h21b/pool/frames.npz` (last 50 frames at most, 21 to 50). Each cloud's mean is then the route's
  m15 point (largest gap 0.002, from float16 storage), and Ward on those points gives m15-source's axes exactly
  (plumbing check, label-free, printed True). Distance: sliced 2-Wasserstein, the root mean over 200 random unit
  directions (numpy seed 0) of the exact squared 2-Wasserstein distance between the two projected frame sets (each
  frame equal weight). Average linkage on the failing routes' distance matrix at k = 2, 3, 5, continued to 10
  distinct axes (A2, `cache_methods.axes_from_partitions`), largest first within a k. Pooled window source first,
  then whole-route L8 (m23's order), so each try is m23 with its window grouping replaced. Tests:
  `tests/test_j51_swd.py` (exact one-dimensional values for unequal frame counts; a translated cloud gives the
  projected shift; clouds with one mean and two spreads split into the two spreads).
- **Pool and scoring** exactly as `results/h21/j48/commands.sh`: `sprint_score.py`, gaps CustomObstacles, Wall,
  PedestriansOnRoad, the six decoys, 2,000 replicates, manifest `results/h21/j18/manifest-pair-fixed.json` (pair
  without `-sNN`), rivals B3-behaviour (primary) and m23, B3-infraction reported, rank-averaged by `score_views.py`.
  Outputs `results/h21/j51/`.
- **Rules fixed now.** Lead = a row whose rank-averaged difference from m23 has its 95% pair-bootstrap interval above
  zero. A lead is frozen in a committed `results/h21/j51/protocol.md` (exact command, inputs and the decision rule for
  its one held-out H27 score) and the section stops; this worker does not score H27. A try after j51 runs only if no
  earlier try is a lead, changes one thing, and takes its reason from label-free output (activations and pass/fail
  only) or the scores already read; its row is committed before its score.

| id | date | pool | mechanism | score (CustomObstacles / Wall / PedestriansOnRoad) | minus B3-behaviour / minus m23 [95%] | methods tried |
|---|---|---|---|---|---|---|
| j51 | 2026-12-09 | H21b | `j51_swd.py` defaults: m15's PCA on every frame, sliced 2-Wasserstein over 200 directions (seed 0), average linkage at k = 2, 3, 5 continued to 10 distinct axes; pooled window source first, then whole-route L8. Label-free output before scoring: median distance 1.75; Spearman correlation between the pairwise distances and the distances between the clouds' means 0.97, so the distance mostly ranks pairs as m15's points do; source sizes 172, 2, 169, 3, 163, 5, 1, 160, 3, 4 (average linkage peels a few routes off one large group at each cut), best-match Jaccard to m15's axes 0.01 to 1.00; pooled 172, 2, 8, 3, 12, 116, 5, 38, 1, 5 | 0.432 (0.210 / 0.529 / 0.556); rank-averaged 0.263; failing-only chance 0.122; recall at 0.5 0.67; decoy hits 0 | top-10: +0.279 [+0.067, +0.503], p 0.002 / +0.037 [−0.003, +0.327], p 0.386; rank-averaged: +0.148 [+0.040, +0.260] / −0.025 [−0.127, +0.126] | 253 + 1 |
| j52 | 2026-12-09 | H21b | `j51_swd.py --centre`: j51 with one change, each frame cloud has its own mean subtracted before the sliced distance, so two routes are compared only by the shape and spread of their frames, not by where they sit; PCA, 200 directions (seed 0), average linkage schedule and pool (window source first, then whole-route L8) as j51. Reason, from j51's label-free output and a label-free control run after j51's score (`results/h21/j51/diag/meandist*.json`, activations and pass/fail only, not scored, not a try): j51's distances rank pairs as the distances between the clouds' means do (Spearman 0.97), and average linkage on the mean distance alone gives 9 of j51's 10 pooled axes exactly (the tenth shares 4 of its 5 routes). So j51 is in effect m15's points under average linkage, and the part of the cloud that a mean cannot see was not tested. Centring removes the mean, which is m15's whole input. Label-free output before scoring: median distance 0.80; Spearman with the mean distance 0.53; source sizes 149, 25, 145, 4, 143, 1, 1, 141, 2, 140, best-match Jaccard to m15's axes 0.01 to 0.87 and to j51's 0.01 to 0.88; pooled 149, 25, 8, 4, 12, 116, 1, 38, 1, 5 | 0.269 (0.210 / 0.529 / 0.068); rank-averaged 0.200; failing-only chance 0.120; recall at 0.5 0.33; decoy hits 0 | top-10: +0.117 [−0.008, +0.277], p 0.034 / −0.125 [−0.315, +0.000], p 0.974; rank-averaged: +0.085 [+0.008, +0.183] / −0.088 [−0.230, +0.006] | 253 + 2 |

Scored 2026-12-09 on the laptop (measured; exploratory, dev, H21b only; `results/h21/j51/report.md`). **No lead** under
this section's rule: neither row's rank-averaged difference from m23 has its interval above zero (j51 −0.025
[−0.127, +0.126]; j52 −0.088 [−0.230, +0.006]). j51's top-10 score, 0.432, is above m23's 0.395 (PedestriansOnRoad 0.556
against 0.444); a search of this log's score cells finds no other full-pool H21b row above 0.395, but its interval of the difference includes zero, and its
rank-averaged score is below m23's. The label-free control shows the gain does not come from the family: average
linkage on the distance between the clouds' means, which is m15's points, gives 9 of j51's 10 pooled axes. Average
linkage on m15's points was not scored, because scoring it would be one more try aimed at j51's top-10 number. j52
keeps only what a mean cannot see, the shape and spread of the frame cloud, and its PedestriansOnRoad falls to 0.068,
near failing-only chance. Wall stays at the whole-route L8 view's 0.529 in both rows. The section stops at two of the
five allowed tries (253 + 2 = 255 methods tried). The moves left are Ward on the sliced distance, which on these
distances would move back toward m23's Ward on m15, or a weighted mix of mean and shape, whose weight could only be
chosen by its score. Nothing is frozen, there is no `protocol.md`, and H27 was not read.


### Exploratory, H21b pool, laptop j53+ (2026-12-09), DTW frame trajectories, rows written before any score

Laptop worker 20261209-055901-14829. One family, at most 5 tries. Exploratory, dev, H21b only; nothing here can enter
the UniAD read, and H27 is not read here.
- **Family choice.** No row in this log compares routes by dynamic time warping (DTW) (`grep -i` for dtw, dynamic time
  and warp found nothing on 2026-12-09). j51-j52 compared routes as unordered frame clouds; DTW keeps the order of the
  frames and lets two routes' timelines stretch against each other. The nearest rows differ as follows:
  - **j51-j52** use the same frames and projection, but a frame cloud has no order, so a route that ends in what
    another route starts with can look the same.
  - **j09** reads the order through HMM states fitted to all routes; j16-j17 read step-size statistics. Here no model
    is fitted and no summary is taken: the distance is between the two whole sequences.
- **Recipe.** `j53_dtw.py`: each failing route is the sequence of its valid frames in
  `results/savio/f2d-h21b/pool/frames.npz` (`driving_queries` L8, last 50 frames at most, 21 to 50, 0.25 s apart),
  projected with m15's PCA exactly as `j51_swd.py` (`m15_frame_clouds`, imported). **PCA 32, not 16**: m15's own PCA
  is 32 standardised components, so with 32 a sequence's mean is the route's m15 point (j51's plumbing check), the
  label-free mean-distance diagnostic is then against m15's geometry exactly, and the only change from j51 is the
  distance; PCA 16 would change the projection as well. DTW (numpy, no new dependency): Euclidean frame cost; a
  Sakoe-Chiba band on time rescaled to [0, 1] per sequence, half-width 5 frames of the longer sequence (1.25 s, 10% of
  50 frames; set before any score, not tuned); the path with the smallest summed cost (ties to the shorter path),
  normalised by its number of steps. Average linkage on the failing routes' matrix at k = 2, 3, 5, continued to 10
  distinct axes (A2), largest first within a k; pooled window source first, then whole-route L8 (m23's order, as j51).
  Tests: `tests/test_j53_dtw.py` (identical sequences give 0; a held-edge ramp shifted 3 frames gives 0 inside the
  5-frame band and a positive distance when shifted 8; two hand-computed unequal-length cases, 1/3 and 5/2).
- **Pool and scoring** exactly as `results/h21/j51/commands.sh`: `sprint_score.py`, gaps CustomObstacles, Wall,
  PedestriansOnRoad, the six decoys, 2,000 replicates, manifest `results/h21/j18/manifest-pair-fixed.json` (pair
  without `-sNN`), rivals B3-behaviour (primary) and m23, B3-infraction reported, rank-averaged by `score_views.py`.
  Outputs `results/h21/j53/`.
- **Rules fixed now.** Lead = a row whose rank-averaged difference from m23 has its 95% pair-bootstrap interval above
  zero. A lead is frozen in a committed `results/h21/j53/protocol.md` (exact command, inputs and the decision rule for
  its one held-out H27 score) and the section stops; this worker does not score H27. A try after j53 runs only if no
  earlier try is a lead, changes one thing, and takes its reason from label-free output (activations and pass/fail
  only) or the scores already read; its row is committed before its score.

| id | date | pool | mechanism | score (CustomObstacles / Wall / PedestriansOnRoad) | minus B3-behaviour / minus m23 [95%] | methods tried |
|---|---|---|---|---|---|---|
| j53 | 2026-12-09 | H21b | `j53_dtw.py` defaults: m15's PCA 32 on every frame, DTW with Euclidean frame cost, Sakoe-Chiba half-width 5 frames, normalised by path length, average linkage at k = 2, 3, 5 continued to 10 distinct axes; pooled window source first, then whole-route L8. Label-free output before scoring: median distance 13.49; Spearman correlation between the DTW distances and the distances between the sequences' means 0.70 (below 0.9, so DTW does not rank pairs as m15's points do, unlike j51's 0.97); source sizes 172, 2, 169, 3, 161, 5, 3, 159, 2, 158 (average linkage again peels a few routes off one large group at each cut), best-match Jaccard to m15's axes 0.02 to 1.00 and to j51's 0.01 to 1.00; pooled 172, 2, 8, 3, 12, 116, 5, 38, 3, 5, and 9 of the 10 pooled axes are j51's exactly (the tenth, 3 routes, matches j51's at 0.03) | 0.432 (0.210 / 0.529 / 0.556); rank-averaged 0.263; failing-only chance 0.119; recall at 0.5 0.67; decoy hits 0 | top-10: +0.279 [+0.067, +0.503], p 0.002 / +0.037 [−0.003, +0.327], p 0.386; rank-averaged: +0.148 [+0.040, +0.260] / −0.025 [−0.127, +0.126] | 255 + 1 |
| j54 | 2026-12-09 | H21b | `j53_dtw.py --linkage ward`: j53 with one change, Ward linkage (m15's and so m23's linkage, run on the DTW matrix as if it were Euclidean) instead of average linkage; PCA 32, DTW, band 5 frames, k schedule and pool (window source first, then whole-route L8) as j53. Reason, from j53's score and a label-free check after it (`results/h21/j53/diag/j53-diag.json`, activations and pass/fail only): j53 scored exactly as j51, because 9 of its 10 pooled axes are j51's, yet its distances are not j51's (Spearman 0.73 with j51's sliced distance, 0.70 with the mean distance), and the frames' deviations from their route mean are smooth in time (median lag-1 autocorrelation 0.74), so the order DTW reads is structure, not noise. What hides the difference is the linkage: average linkage only peels 2- to 5-route groups of routes with near-equal frame scatter (scatter ranks such as 0.02, 0.02, 0.03 and 0.97, 0.98, 1.00) off one large group at every cut. Ward makes j54 m23 with only its window distance changed, from the distance between m15's points to DTW. Plumbing check (label-free): Ward on the distance between the sequences' means gives m15-source's axes exactly (printed True). Label-free output before scoring: source sizes 152, 22, 99, 53, 64, 40, 35, 13, 32, 8, best-match Jaccard to m15's axes 0.11 to 1.00 (m15's 8-route axis matched at 1.00, its 7-route axis at 0.22, its 4-route axis at 0.12, its 3-route axis at 0.09) and to j53's 0.05 to 0.86; pooled 152, 22, 8, 99, 154, 53, 12, 64, 116, 40 (best match to m23's axes 0.24 to 1.00) | 0.284 (0.210 / 0.529 / 0.114); rank-averaged 0.178; failing-only chance 0.127; recall at 0.5 0.33; decoy hits 0 | top-10: +0.132 [−0.002, +0.299], p 0.029 / −0.110 [−0.279, +0.010], p 0.941; rank-averaged: +0.063 [+0.004, +0.131] / −0.110 [−0.242, −0.005] | 255 + 2 |
| j55 | 2026-12-09 | H21b | `j53_dtw.py --linkage ward --centre`: j54 with one change, each failing route's sequence has its own mean subtracted before DTW, so two routes are compared only by how they move over time, not by where they sit; PCA 32, DTW, band 5 frames, Ward, k schedule and pool as j54. Reason, from j54's score and j53's label-free check: with only the window distance changed from m15's mean distance to DTW, PedestriansOnRoad fell from m23's 0.444 to 0.114 and the rank-averaged score fell below m23 (−0.110 [−0.242, −0.005]). j53's DTW mixes two parts of about equal size, the gap between the routes' means (median 8.83) and each route's motion around its own mean (median RMS 7.56, `results/h21/j53/diag/j53-diag.json`). The mean part is m15's input, so j54 says the motion part, added to it, hurts. Centring keeps only the motion part and asks whether it carries failure type on its own, which is the family's own question (j52 asked it for unordered clouds and got 0.068). Label-free output before scoring: median distance 9.57; Spearman with the mean distance −0.38 (it reads something m15's points do not, and partly the opposite); source sizes 136, 38, 122, 14, 45, 44, 33, 21, 12, 33, best-match Jaccard to m15's axes 0.12 to 0.74 (m15's 7-route axis matched at 0.16, its 8-route axis at 0.18, its 4-route axis at 0.09, its 3-route axis at 0.07) and to j54's 0.17 to 0.91; pooled 136, 166, 38, 8, 14, 12, 45, 116, 44, 38 (best match to m23's axes 0.12 to 1.00) | 0.281 (0.210 / 0.529 / 0.104); rank-averaged 0.190; failing-only chance 0.127; recall at 0.5 0.33; decoy hit rate 0.1 | top-10: +0.129 [+0.013, +0.303], p 0.011 / −0.113 [−0.273, +0.031], p 0.862; rank-averaged: +0.074 [+0.013, +0.164] / −0.099 [−0.236, +0.015] | 255 + 3 |

Scored 2026-12-09 on the laptop (measured; exploratory, dev, H21b only; `results/h21/j53/report.md`). **No lead** under
this section's rule: no row's rank-averaged difference from m23 has its interval above zero (j53 −0.025
[−0.127, +0.126]; j54 −0.110 [−0.242, −0.005], below m23; j55 −0.099 [−0.236, +0.015]). j53 scores exactly as j51
(top-10 0.432), because average linkage gives 9 of j51's 10 pooled axes, although its distances are not j51's
(Spearman 0.73 with j51's, 0.70 with the mean distance). Under Ward (j54), which makes the row m23 with only its window
distance changed to DTW, PedestriansOnRoad falls to 0.114 against m23's 0.444. With each trajectory centred (j55),
DTW reads only how a route moves (Spearman −0.38 with the mean distance), and PedestriansOnRoad is 0.104, near
failing-only chance (0.127). Wall and CustomObstacles stay at the whole-route L8 view's 0.529 and 0.210 in all three
rows. Reading: on this input the frame order that DTW adds does not carry failure type, alone or added to the mean.
The section stops at three of the five allowed tries (255 + 3 = 258 methods tried). The moves left (band width,
temporal smoothing, unwhitened input, a weight between mean and motion) would tune a knob by its score. Nothing is
frozen, there is no `protocol.md`, and H27 was not read.


### Exploratory, H21b pool, laptop j56+ (2026-12-09), linear frame dynamics (DMD), rows written before any score

Laptop worker 20261209-090155-24721. One family, at most 5 tries. Exploratory, dev, H21b only; nothing here can enter
the UniAD read, and H27 is not read here.
- **Family choice.** No row in this log describes a route by its own linear dynamics (`grep -i` for dmd, koopman and
  dynamic mode found nothing on 2026-12-09). j52 and j55 compared the motion part of the frames point by point and
  were near chance. Dynamic mode decomposition (DMD) asks a different question: not where the frames go, but which
  linear rule moves one frame to the next. The nearest rows differ as follows:
  - **j24-j25** fit one VAR(2) shared by all routes and describe a route by what that shared model failed to predict.
    Here each route gets its own operator, and the operator itself is the feature.
  - **j55** compares centred trajectories by DTW, frame against frame. Two routes that follow the same rule from
    different starting states have different trajectories but the same operator.
  - **m30, j16-j17** read a trend, step sizes and net displacement, not a map from one frame to the next.
- **Recipe.** `j56_dmd.py`: each failing route is the sequence of its valid frames in
  `results/savio/f2d-h21b/pool/frames.npz` (`driving_queries` L8, last 50 frames at most, 21 to 50), projected with
  m15's PCA 32 exactly as `j51_swd.m15_frame_clouds` (as j53). Exact DMD (Tu et al. 2014, J. Comput. Dyn. 1:391-421;
  citation not yet checked against the ledger) with an intercept: the frames before and after each step are centred on
  their own means, so the operator A does not change when the whole route is moved and carries none of m15's
  location. The snapshot matrix is truncated to rank r = 8 and A is lifted back to the shared PCA 32 basis
  (A = U Atilde U^T, 32 x 32 of rank 8), so all routes' operators live in one basis. **Why r = 8, fixed before any
  score** (label-free, activations only): the shortest failing route has 21 frames, so 20 steps; a 32 x 32 operator
  cannot be fit from that, and 8 keeps 20 / 8 = 2.5 or more equations per unknown in each row (49 / 8 ≈ 6 at the median
  50 frames). On the failing routes the first 8 singular directions of the centred snapshots hold a median 95% of the
  motion energy (10th percentile 93%; r 4: 84%, r 16: 99%), and the condition number s1 / s8 is at most 31.
  **Feature and distance:** the operator A itself (1,024 numbers), compared by the Frobenius distance, which is
  Euclidean, so Ward linkage (m15's and m23's) is exact here, unlike j54-j55's Ward on DTW. A carries the eigenvalues
  and the directions they act in; sorted moduli alone would drop which directions rotate or decay. Ward at k = 2, 3, 5,
  continued to 10 distinct axes (A2), largest first within a k; pooled window source first, then whole-route L8 (m23's
  order, as j53). Tests: `tests/test_j56_dmd.py` (a sequence driven by a known 8 x 8 operator plus an offset, embedded
  in 32 dimensions, gives that operator back exactly; a rotation gives moduli 1 and angles ±0.4; a decaying rotation
  gives moduli 0.8; moving the whole sequence leaves A unchanged).
- **Pool and scoring** exactly as `results/h21/j53/commands.sh`: `sprint_score.py`, gaps CustomObstacles, Wall,
  PedestriansOnRoad, the six decoys, 2,000 replicates, manifest `results/h21/j18/manifest-pair-fixed.json` (pair
  without `-sNN`), rivals B3-behaviour (primary) and m23, B3-infraction reported, rank-averaged by `score_views.py`.
  Outputs `results/h21/j56/`. The tried count starts at 258.
- **Rules fixed now.** Lead = a row whose rank-averaged difference from m23 has its 95% pair-bootstrap interval above
  zero. A lead is frozen in a committed `results/h21/j56/protocol.md` (exact command, inputs and the decision rule for
  its one held-out H27 score) and the section stops; this worker does not score H27. A try after j56 runs only if no
  earlier try is a lead, changes one thing, and takes its reason from label-free output (activations and pass/fail
  only) or the scores already read; its row is committed before its score. If j56 (motion only) is near chance, a
  later try may add the DMD feature to m15's point (concatenated, each block standardised), with that reason.

| id | date | pool | mechanism | score (CustomObstacles / Wall / PedestriansOnRoad) | minus B3-behaviour / minus m23 [95%] | methods tried |
|---|---|---|---|---|---|---|
| j56 | 2026-12-09 | H21b | `j56_dmd.py` defaults: m15's PCA 32 on every frame; per failing route exact DMD with intercept, rank 8, operator lifted to the shared basis; feature A (Frobenius distance), Ward at k = 2, 3, 5 continued to 10 distinct axes; pooled window source first, then whole-route L8. Label-free output before scoring: Spearman correlation between the operator distances and the distances between route means 0.70 (below 0.9, so the family does not collapse to m15's points, although A is blind to location by construction); 0% of routes ill-conditioned (s1 / s8 above 100; median 5.2, max 30.9); median one-step relative fit error 0.51 (the rank-8 linear rule leaves about a quarter of the next frame's centred energy unexplained); median eigenvalue moduli, largest first, 0.95, 0.93, 0.87, 0.82, 0.74, 0.66, 0.52, 0.23, and 26% of routes have a largest modulus above 1; source sizes 172, 2, 147, 25, 107, 40, 24, 1, 69, 38, best-match Jaccard to m15's axes 0.01 to 0.95 (m15's 7-route axis matched at 0.11, its 8-route axis at 0.33, its 4-route axis at 0.04, its 3-route axis at 0.12) and to j55's 0.02 to 0.77; pooled 172, 2, 8, 25, 12, 107, 116, 40, 38, 5 (best match to m23's axes 0.02 to 1.00) | 0.269 (0.210 / 0.529 / 0.068); rank-averaged 0.198; failing-only chance 0.120; recall at 0.5 0.33; decoy hit rate 0.1 | top-10: +0.117 [−0.016, +0.279], p 0.048 / −0.125 [−0.314, +0.004], p 0.931; rank-averaged: +0.082 [−0.001, +0.181] / −0.090 [−0.233, +0.001] | 258 + 1 |
| j57 | 2026-12-09 | H21b | `j56_dmd.py --with-point`: j56 with one change, the feature is m15's point (the route's PCA 32 score, m23's window input) beside the operator A, each block centred and scaled to unit total variance over the failing routes (`equal_blocks`), so the two blocks carry equal weight and each keeps its own geometry; the weight is fixed by that rule, not chosen by a score. DMD fit, rank 8, Ward, k schedule and pool (window source first, then whole-route L8) as j56. Reason, from j56's score: motion alone is near chance on PedestriansOnRoad (0.068 against failing-only chance 0.120), as j52 (0.068) and j55 (0.104) were; this is the briefed fallback, which asks whether the operator adds to m15's location rather than replaces it. Label-free output before scoring: Spearman correlation between the joined distances and the distances between route means 0.95, above the 0.9 collapse line. This is not because one block swamps the other: the point block carries 48% of the variance of the joined squared pair distances, and the operator distances spread nearly as widely (90th / 10th percentile 1.61, against 2.05 for m15's). It is because the two blocks agree: their squared pair distances correlate 0.52, and the operator distance alone already ranks pairs partly as the mean distance does (0.70, j56). So the joined distance mostly ranks pairs as m15's points do, and a j57 score near m23's would be m15's doing. Source sizes 136, 38, 34, 4, 116, 27, 20, 7, 4, 3, best-match Jaccard to m15's axes 0.10 to 1.00 (m15's 7-route axis matched at 1.00, its 8-route axis at 0.30, its 4-route and 3-route axes at 1.00) and to j56's 0.04 to 0.93; pooled 136, 166, 38, 8, 4, 12, 116, 27, 38, 20 (best match to m23's axes 0.03 to 1.00) | 0.278 (0.210 / 0.529 / 0.093); rank-averaged 0.194; failing-only chance 0.126; recall at 0.5 0.33; decoy hits 0 | top-10: +0.125 [−0.006, +0.288], p 0.038 / −0.117 [−0.288, +0.000], p 0.979; rank-averaged: +0.078 [+0.005, +0.165] / −0.094 [−0.215, −0.004] | 258 + 2 |
| j58 | 2026-12-09 | H21b | `j56_dmd.py --feature moduli`: j56 with one change, the feature is the operator's 8 eigenvalue moduli sorted largest first (Euclidean distance, so Ward stays exact) instead of A itself; no m15 point (j57's change is not carried over); DMD fit, rank 8, Ward, k schedule and pool as j56. Reason, from j57's score and a label-free check after it (activations and pass/fail only, not scored, not a try): adding A to m15's point lost PedestriansOnRoad (0.093 against m23's 0.444) and ranks below m23 (rank-averaged −0.094 [−0.215, −0.004]), so A, as built, works against m15's location. Yet A is blind to location by construction and still ranks pairs 0.70 as the mean distance does. The check traces that to A's directions, not its rule: the projector onto each route's 8 motion directions alone ranks pairs 0.51 as the mean distance does, while the sorted moduli, which carry no basis, rank them 0.27 as the mean distance does and 0.25 as A does. So j56 mixed where a route moves with how it moves, and the family's own question, which rule (how fast each mode grows or decays), has not been asked alone. Label-free output before scoring: Spearman with the mean distance 0.27; median distance 0.47; fit diagnostics as j56; source sizes 111, 63, 88, 23, 49, 39, 35, 28, 43, 6, best-match Jaccard to m15's axes 0.17 to 0.60 (m15's 7-route axis matched at 0.18, its 8-route axis at 0.08, its 4-route axis at 0.17, its 3-route axis at 0.29) and to j56's 0.20 to 0.65; pooled 111, 166, 63, 8, 88, 23, 12, 49, 116, 39 (best match to m23's axes 0.17 to 1.00) | 0.308 (0.210 / 0.529 / 0.185); rank-averaged 0.188; failing-only chance 0.124; recall at 0.5 0.33; decoy hits 0 | top-10: +0.156 [+0.023, +0.318], p 0.011 / −0.086 [−0.243, +0.031], p 0.901; rank-averaged: +0.072 [+0.015, +0.151] / −0.101 [−0.227, −0.004] | 258 + 3 |

Scored 2026-12-09 on the laptop (measured; exploratory, dev, H21b only; `results/h21/j56/report.md`). **No lead** under
this section's rule: no row's rank-averaged difference from m23 has its interval above zero (j56 −0.090
[−0.233, +0.001]; j57 −0.094 [−0.215, −0.004] and j58 −0.101 [−0.227, −0.004], both below m23). All three are above
B3-behaviour on the point score and level with B3-infraction. Wall and CustomObstacles stay at the whole-route L8
view's 0.529 and 0.210 in every row; only PedestriansOnRoad moves: 0.068 (j56, the operator), 0.093 (j57, the operator
beside m15's point) and 0.185 (j58, the sorted eigenvalue moduli), against m23's 0.444. Reading: on this input a
route's own linear frame-to-frame rule does not carry failure type. The full operator is at chance and, added to m15's
point, pulls m23's window groups away from the pedestrian axis. Its basis-free spectrum does better on PedestriansOnRoad than
the earlier motion-only rows j52 (0.068), j55 (0.104), j16 (0.078) and j25 (0.077), but it is still far below m23. The one-step fit leaves about a quarter
of the next frame's centred energy unexplained (median relative error 0.51), so much of each route's motion is not
linear at rank 8. The section stops at three of the five allowed tries (258 + 3 = 261 methods tried). The moves left
(another rank, eigenvalue angles beside the moduli, the moduli beside m15's point) would each choose a knob or a
feature by its score. Nothing is frozen, there is no `protocol.md`, and H27 was not read.

### Exploratory, H21b pool, laptop j59+ (2026-12-09), persistent homology of frame clouds, rows written before any score

Laptop worker 20261209-101616-17680. One family, at most 5 tries. Exploratory, dev, H21b only; nothing here can enter
the UniAD read, and H27 is not read here.
- **Family choice.** No row in this log describes a route by the topology of its frames (`grep -i` for topolog,
  persisten, homolog, ripser and betti found nothing on 2026-12-09). Persistent homology asks how a route's frame cloud
  is connected as a distance scale grows: when its clumps and branches merge (0-dimensional bars, H0) and which loops
  open and close (1-dimensional bars, H1). The nearest rows differ as follows:
  - **j52** (centred sliced Wasserstein) compares how two clouds' frames spread along random directions. Persistence
    reads only distances inside one cloud, so it sees gaps, clumps and loops that a spread along a line does not.
  - **j56-j58** read the linear rule from one frame to the next. Persistence ignores order and reads the set the path
    covers.
- **Recipe.** `j59_topo.py`: each failing route is the cloud of its valid frames in
  `results/savio/f2d-h21b/pool/frames.npz` (`driving_queries` L8, last W = 50 frames at most, 21 to 50), projected with
  m15's PCA 32 exactly as `j51_swd.m15_frame_clouds` (as j53 and j56). Vietoris-Rips persistence in dimensions 0 and 1
  with Euclidean frame distances. No persistence library is installed (ripser, gudhi, giotto-tda, persim and dionysus
  checked on 2026-12-09; installing needs the network), so this is a small numpy version: H0 from Kruskal's union-find,
  H1 by Z/2 reduction of the triangle boundary matrix (the standard algorithm; Edelsbrunner, Letscher and Zomorodian
  2002; citation not yet checked against the ledger), triangles only up to the enclosing radius, where the complex is a
  cone and every loop has died (asserted). Each diagram becomes a persistence landscape (Bubenik 2015, JMLR 16:77-102;
  not yet checked against the ledger): 5 layers sampled at 50 radii from 0 to the largest finite death over all failing
  routes, per dimension. The H0 and H1 blocks are each centred and scaled to unit total variance (j56's
  `equal_blocks`), so loops and branches carry equal weight. The distance is Euclidean, so Ward (m15's and m23's
  linkage) is exact. Ward at k = 2, 3, 5, continued to 10 distinct axes (A2), largest first within a k; pooled window
  source first, then whole-route L8 (m23's order, as j56). Layers 5 and grid 50 were fixed before any output was seen
  and are not changed by a score. Tests: `tests/test_j59_topo.py` (12 points on a circle give one long loop from the
  neighbour chord 2 sin(π/12) to √3; H1 bars agree with brute-force Z/2 Betti numbers at every radius on random clouds;
  H0 deaths are single-linkage heights, with a repeated frame; a landscape of one bar is a tent).
- **Pool and scoring** exactly as `results/h21/j56/commands.sh`: `sprint_score.py`, gaps CustomObstacles, Wall,
  PedestriansOnRoad, the six decoys, 2,000 replicates, manifest `results/h21/j18/manifest-pair-fixed.json` (pair
  without `-sNN`), rivals B3-behaviour (primary) and m23, B3-infraction reported, rank-averaged by `score_views.py`.
  Outputs `results/h21/j59/`. The tried count starts at 261.
- **Rules fixed now.** Lead = a row whose rank-averaged difference from m23 has its 95% pair-bootstrap interval above
  zero. A lead is frozen in a committed `results/h21/j59/heldout-protocol.md` (exact command, inputs and the decision
  rule for its one held-out H27 score) and the section stops; this worker does not score H27. A try after j59 runs
  only if no earlier try is a lead, changes one thing, and takes its reason from label-free output (activations and
  pass/fail only) or the scores already read; its row is committed before its score. A try whose distance ranks pairs
  above 0.9 (Spearman) as the distance between route means does collapses to m15 and is stopped, not scored.

| id | date | pool | mechanism | score (CustomObstacles / Wall / PedestriansOnRoad) | minus B3-behaviour / minus m23 [95%] | methods tried |
|---|---|---|---|---|---|---|
| j59 | 2026-12-09 | H21b | `j59_topo.py` defaults: m15's PCA 32 on every frame; per failing route Vietoris-Rips persistence in dimensions 0 and 1; H0 and H1 landscapes (5 layers, 50 radii), equal block weight; Ward at k = 2, 3, 5 continued to 10 distinct axes; pooled window source first, then whole-route L8. Label-free output before scoring: Spearman correlation between the landscape distances and the distances between route means 0.06 (far below 0.9, so no collapse to m15's points; persistence reads only distances inside a cloud, so it is blind to location by construction), and 0.35 with the difference in cloud spread (root mean square distance from the cloud's mean; median 7.56), so cloud size is part of the distance but does not dominate it; median 9 H1 bars per route, 1% of routes have none; the longest loop lives a median 1.15, small against the median largest H0 death of 7.98, so the loops are small next to the gaps between clumps; source sizes 113, 61, 40, 21, 100, 20, 13, 1, 86, 14, best-match Jaccard to m15's axes 0.01 to 0.61 (m15's 7-route axis matched at 0.18, its 8-route axis at 0.31, its 4-route axis at 0.05, its 3-route axis at 0.23), to j52's 0.01 to 0.55 and to j58's 0.03 to 0.56; pooled 113, 166, 61, 8, 40, 21, 12, 116, 38, 13 (best match to m23's axes 0.15 to 1.00) | 0.269 (0.210 / 0.529 / 0.068); rank-averaged 0.180; failing-only chance 0.125; recall at 0.5 0.33; decoy hits 0 | top-10: +0.117 [−0.017, +0.278], p 0.052 / −0.125 [−0.314, +0.004], p 0.939; rank-averaged: +0.065 [+0.006, +0.132] / −0.108 [−0.248, −0.001] | 261 + 1 |
| j60 | 2026-12-09 | H21b | `j59_topo.py --with-point`: j59 with one change, the feature is m15's point (the route's PCA 32 score, m23's window input) beside j59's H0 and H1 landscapes, each of the two blocks centred and scaled to unit total variance (`equal_blocks`, as j57), so location and topology carry equal weight; the weight is fixed by that rule, not chosen by a score. Persistence, landscapes (5 layers, 50 radii), Ward, k schedule and pool (window source first, then whole-route L8) as j59. Reason, from j59's score: topology alone is at chance on PedestriansOnRoad (0.068 against failing-only chance 0.125), as every location-blind row before it (j52 0.068, j55 0.104, j56 0.068); m15's location is what carries m23's PedestriansOnRoad axis, so the only way this family can beat m23 is by adding to that location, which this try asks. j57 asked the same of the DMD operator and lost, but its joined distance had collapsed onto the mean distance (0.95) because its operator already ranked pairs 0.70 as the mean distance does; j59's topology ranks them 0.06, so here the two blocks bring different information. Label-free output before scoring: Spearman correlation between the joined distances and the distances between route means 0.61 (below 0.9, no collapse) and with j59's topology distances 0.76; with the difference in cloud spread 0.51; source sizes 140, 34, 127, 13, 87, 40, 12, 1, 24, 16, best-match Jaccard to m15's axes 0.01 to 0.88 (m15's 7-route axis matched at 0.21, its 8-route axis at 0.24, its 4-route axis at 0.12, its 3-route axis at 0.09) and to j59's 0.17 to 1.00; pooled 140, 34, 8, 154, 13, 12, 87, 116, 40, 38 (best match to m23's axes 0.11 to 1.00) | 0.290 (0.210 / 0.529 / 0.132); rank-averaged 0.206; failing-only chance 0.124; recall at 0.5 0.33; decoy hits 0 | top-10: +0.138 [+0.008, +0.306], p 0.015 / −0.104 [−0.272, +0.015], p 0.901; rank-averaged: +0.091 [+0.013, +0.183] / −0.082 [−0.201, +0.000] | 261 + 2 |
| j61 | 2026-12-09 | H21b | `j59_topo.py --with-point --loops-only`: j60 with one change, the H0 landscape block is dropped, so the feature is m15's point beside the H1 (loop) landscapes only, the two blocks at equal weight (`equal_blocks`); persistence, landscapes, Ward, k schedule and pool as j60. Reason, from j60's score and a label-free check after it (`results/h21/j59/diag/j59-diag.json`, activations and pass/fail only, not scored, not a try): j60 lifted PedestriansOnRoad from j59's 0.068 to 0.132 but stayed below m23 (rank-averaged −0.082 [−0.201, +0.000]). In j59's distance the two blocks weigh the same (H1 carries 50% of the squared pair distance) and read different things (their pair distances rank 0.08 alike). The H0 block ranks pairs 0.52 as the difference in cloud spread does, and spread is what the centred-cloud row j52 read, at chance (0.068); the H1 block does not read spread (−0.05). So in j60 half the topology weight went to a size reading that has failed before, and whether loops add to m15's location was not asked alone. Label-free output before scoring: Spearman correlation between the joined distances and the distances between route means 0.47 (below 0.9, no collapse), with the loop-block distances 0.52, with the difference in cloud spread 0.33; source sizes 154, 20, 19, 1, 143, 11, 10, 9, 136, 7, best-match Jaccard to m15's axes 0.01 to 1.00 (m15's 7-route axis matched at 1.00, its 8-route axis at 0.06, its 4-route axis at 0.57, its 3-route axis at 0.43) and to j60's 0.09 to 1.00; pooled 154, 20, 8, 154, 1, 12, 116, 11, 38, 10 (best match to m23's axes 0.01 to 1.00) | 0.269 (0.210 / 0.529 / 0.068); rank-averaged 0.187; failing-only chance 0.121; recall at 0.5 0.33; decoy hits 0 | top-10: +0.117 [−0.021, +0.278], p 0.057 / −0.125 [−0.315, +0.010], p 0.933; rank-averaged: +0.071 [−0.000, +0.156] / −0.101 [−0.244, −0.002] | 261 + 3 |

Scored 2026-12-09 on the laptop (measured; exploratory, dev, H21b only; `results/h21/j59/report.md`). **No lead** under
this section's rule: no row's rank-averaged difference from m23 has its interval above zero (j59 −0.108
[−0.248, −0.001] and j61 −0.101 [−0.244, −0.002], both below m23; j60 −0.082 [−0.201, +0.000]). All three are above
B3-behaviour on the point score and level with B3-infraction. Wall and CustomObstacles stay at the whole-route L8
view's 0.529 and 0.210 in every row; only PedestriansOnRoad moves: 0.068 (j59, topology alone, at failing-only chance
0.125), 0.132 (j60, topology beside m15's point) and 0.068 (j61, loops beside m15's point), against m23's 0.444.
Reading: on this input the topology of a route's frame cloud does not carry failure type. Alone it is at chance, as
every location-blind row before it (j52, j55, j56). Beside m15's point it pulls m23's window groups off the pedestrian
axis, as the DMD operator did in j57. j61's source contains m15's 7-route axis exactly, but as its tenth group, so
pooling (round-robin with whole-route L8, stopping at 10 axes) leaves it out; whether that axis is the one behind m23's 0.444 was not checked. The loops are short-lived next to the cloud's size (median longest loop
1.15 against a median largest H0 death of 7.98 and a cloud spread of 7.56), so most H1 bars sit near the frame-noise
scale. The section stops at three of the five allowed tries (261 + 3 = 264 methods tried). The moves left (a
time-delay embedding to make the order of frames count, clouds scaled to unit spread, the loop block alone without
the point, other landscape sizes) would each choose a knob by its score after three rows that were all far below m23
on PedestriansOnRoad. Nothing is frozen, there is no `heldout-protocol.md`, and H27 was not read.

### Exploratory, H21b pool, laptop j62+ (2026-12-09), path signatures of frame trajectories, rows written before any score

Laptop worker 20261209-142750-25572. One family, at most 5 tries. Exploratory, dev, H21b only; nothing here can enter
the UniAD read, and H27 is not read here.
- **Family choice.** No row in this log describes a route by the signature of its frame path (`grep -i` for
  signature, lead-lag and iisig found nothing on 2026-12-09), and j59's report names a version that uses the order
  of frames as not run. The truncated path signature (Lyons 1998; Chevyrev and Kormilitzin 2016, arXiv:1603.03788;
  neither yet checked against the citation ledger) lists the iterated integrals of the path through activation
  space. Level 1 is the total increment. Level 2 holds the ordered products of increments, and its antisymmetric part
  is the signed area swept between each pair of coordinates, which changes when frames are reordered. Level 3 holds
  ordered triples. The nearest rows differ as follows:
  - **j53-j55** (DTW) align two sequences frame by frame. The signature compares paths without alignment and reads
    the order of moves as areas.
  - **j56-j58** (DMD) fit one linear rule from frame to frame. The signature assumes no rule.
  - **j59-j61** (persistence) read the frames as an unordered set.
- **Recipe.** `j62_sig.py`: each failing route is the sequence of its valid frames in
  `results/savio/f2d-h21b/pool/frames.npz` (`driving_queries` L8, last W = 50 frames at most), projected with m15's
  PCA 32 exactly as `j51_swd.m15_frame_clouds` (as j53, j56 and j59), cut to the first d = 6 whitened components. The
  path gets a time channel (0 to 1 over the route's frames) and a basepoint (the origin before the first frame), so
  7 channels. No signature library is installed (iisignature, esig and signatory checked on 2026-12-09; installing
  needs the network), so levels 1 to 3 are computed in numpy by Chen's identity (the signature of a concatenation is
  the tensor product of the pieces' signatures; a linear piece with increment h has signature exp(h)). Each level is
  a block, centred and scaled to unit total variance (j56's `equal_blocks`), so levels 1, 2 and 3 carry equal weight.
  The distance is Euclidean, so Ward (m15's and m23's linkage) is exact. Ward at k = 2, 3, 5, continued to 10
  distinct axes (A2), largest first within a k; pooled window source first, then whole-route L8 (m23's order, as
  j59). d = 6, the time scale, the basepoint, level 3 and equal level weights were fixed before any output was seen
  and are not changed by a score. Tests: `tests/test_j62_sig.py` (level-2 antisymmetric part equals the shoelace
  signed area; a unit square has area 1; the signature of a concatenation equals the tensor product; splitting a
  segment changes nothing; level 3 matches a fine Riemann sum; the log-signature of one segment is its increment and
  of two segments has level 2 equal to half their bracket; the lead-lag area is half the quadratic variation).
- **Label-free checks** printed by the script before scoring: Spearman correlation of the pair distances with the
  distances between route means (m15's points; above 0.9 means it collapses to m15 and is not scored), and with the
  same feature computed after shuffling each route's frame order (seed 0; near 1 would mean the order is not read);
  the share of level 2's variance in its antisymmetric (area) part. `match.py` gives source sizes and best-match
  Jaccard to m15's and m23's axes.
- **Pool and scoring** exactly as `results/h21/j59/commands.sh`: `sprint_score.py`, gaps CustomObstacles, Wall,
  PedestriansOnRoad, the six decoys, 2,000 replicates, manifest `results/h21/j18/manifest-pair-fixed.json` (pair
  without `-sNN`), rivals B3-behaviour (primary) and m23, B3-infraction reported, rank-averaged by `score_views.py`.
  Outputs `results/h21/j62/`. The tried count starts at 264.
- **Rules fixed now.** Lead = a row whose rank-averaged difference from m23 has its 95% pair-bootstrap interval above
  zero. A lead is frozen in a committed `results/h21/j62/heldout-protocol.md` and the section stops; this worker does
  not score H27. A try after j62 runs only if no earlier try is a lead, changes one thing, and takes its reason from
  label-free output or the scores already read; its row is committed before its score. Stop early when two tries sit
  at or below m23 with intervals including or below zero and no label-free sign of a different grouping.

| id | date | pool | mechanism | score (CustomObstacles / Wall / PedestriansOnRoad) | minus B3-behaviour / minus m23 [95%] | methods tried |
|---|---|---|---|---|---|---|
| j62 | 2026-12-09 | H21b | `j62_sig.py` defaults: m15's PCA 32 on every frame, first 6 whitened components; time channel (0 to 1) and basepoint; signature levels 1 to 3 by Chen's identity, each level an equal-weight block; Ward at k = 2, 3, 5 continued to 10 distinct axes; pooled window source first, then whole-route L8. Label-free output before scoring: Spearman correlation between the signature distances and the distances between route means 0.06 (far below 0.9, no collapse; per level 0.22, −0.01 and −0.10), and with the distances between the means of the 6 kept components 0.26; with the same feature after shuffling each route's frame order 0.57, so the order of frames moves the distance a lot; the antisymmetric (area) part carries 80% of level 2's variance; source sizes 127, 47, 122, 5, 51, 46, 25, 32, 15, 35, best-match Jaccard to m15's axes 0.04 to 0.71 (m15's 7-route axis matched at 0.20, its 8-route axis at 0.16, its 4-route axis at 0.11, its 3-route axis at 0.09), to j59's 0.05 to 0.60 and to j58's 0.06 to 0.56; pooled 127, 166, 47, 8, 5, 12, 51, 116, 46, 38 (best match to m23's axes 0.04 to 1.00) | 0.309 (0.274 / 0.529 / 0.122); rank-averaged 0.196; failing-only chance 0.122; recall at 0.5 0.33; decoy hit rate 0.1 | top-10: +0.156 [+0.029, +0.308], p 0.003 / −0.086 [−0.264, +0.048], p 0.788; rank-averaged: +0.081 [+0.021, +0.166] / −0.092 [−0.224, +0.012] | 264 + 1 |
| j63 | 2026-12-09 | H21b | `j62_sig.py --log`: j62 with one change, each route's truncated log-signature (the tensor logarithm, log(1 + x) = x − x²/2 + x³/3, at levels 1 to 3) replaces its signature; path (first 6 whitened components of m15's PCA 32, time channel, basepoint), equal-weight level blocks, Ward, k schedule and pool as j62. Reason, from j62's label-free output and score: by the shuffle identity, the symmetric part of signature level 2 is fixed by level 1 (it is half the increment's outer product; 20% of j62's level-2 variance), and level 3 likewise repeats products of lower levels, so j62's equal level weights partly re-count the endpoint. The log-signature keeps only what each level adds: level 2 becomes the signed areas alone, level 3 the order of moves among triples. j62 lifted CustomObstacles above the whole-route view (0.274 against 0.210) but sat at chance on PedestriansOnRoad (0.122) and below m23 (rank-averaged −0.092 [−0.224, +0.012]); this try asks whether the order-only part groups routes better once the re-counted part is gone. Label-free output before scoring: Spearman correlation between the log-signature distances and the distances between route means 0.03 (far below 0.9, no collapse; per level 0.22, −0.09 and −0.12), with the distances between the means of the 6 kept components 0.22; with the same feature after shuffling each route's frame order 0.60; level 2 is all area (share 1.00, as it must be); source sizes 169, 5, 148, 21, 122, 15, 11, 84, 38, 74, best-match Jaccard to m15's axes 0.04 to 0.93 (m15's 7-route axis matched at 0.09, its 8-route axis at 0.07, its 4-route axis at 0.05, its 3-route axis at 0.04), to j62's 0.24 to 1.00 (its 5-route group is j62's exactly) and to j59's 0.05 to 0.64; pooled 169, 5, 8, 21, 12, 122, 116, 15, 38, 11 (best match to m23's axes 0.04 to 1.00) | 0.270 (0.210 / 0.529 / 0.071); rank-averaged 0.200; failing-only chance 0.124; recall at 0.5 0.33; decoy hit rate 0.1 | top-10: +0.118 [−0.011, +0.285], p 0.036 / −0.124 [−0.313, +0.033], p 0.850; rank-averaged: +0.084 [+0.004, +0.189] / −0.088 [−0.234, +0.026] | 264 + 2 |
| j64 | 2026-12-09 | H21b | `j62_sig.py --log --with-point`: j63 with one change, the feature is m15's point (the route's PCA 32 score, m23's window input) beside j63's log-signature, the two blocks centred and scaled to unit total variance (`equal_blocks`, as j57 and j60), so location and order carry equal weight; the weight is fixed by that rule, not chosen by a score. Path, log-signature, Ward, k schedule and pool as j63. Reason, from j62's and j63's scores and a label-free check after j63's (`results/h21/j62/diag/j62-j63-diag.json`, activations and pass/fail only, not scored, not a try): both rows are blind to location (Spearman with the distances between route means 0.06 and 0.03) and at or near chance on PedestriansOnRoad (0.122 and 0.071), as every location-blind row before them (j52, j55, j56, j59); m15's location is what carries m23's pedestrian axis, so the only way this family can beat m23 is by adding order to location. The check shows the signature reads something else than size: its distance ranks pairs −0.05 as the difference in quadratic variation does, −0.03 as path length does and 0.23 as the spread of the 6 kept components does, the frames are smooth in time (median lag-1 autocorrelation 0.80), and time-reversing every route changes the distance (Spearman 0.80 with the reversed feature). A lead-lag try was set aside: it adds each coordinate's quadratic variation as an area, which is a roughness size the signature does not read now and which j52's spread reading (0.068) suggests is not where failure type is. Label-free output before scoring: Spearman correlation between the joined distances and the distances between route means 0.71 (below 0.9, no collapse), with j63's log-signature distances 0.64; with the same joined feature after shuffling each route's frame order 0.77; source sizes 169, 5, 130, 39, 86, 44, 31, 8, 26, 5, best-match Jaccard to m15's axes 0.04 to 1.00 (m15's 8-route axis matched at 1.00, its 7-route axis at 0.50, its 4-route axis at 0.12, its 3-route axis at 0.55), to j63's 0.07 to 1.00 and to j60's 0.06 to 0.89; pooled 169, 5, 8, 130, 39, 12, 86, 116, 44, 31 (best match to m23's axes 0.04 to 1.00); the source's group that equals m15's 8-route axis is its eighth, so pooling leaves it out | 0.294 (0.210 / 0.529 / 0.143); rank-averaged 0.197; failing-only chance 0.123; recall at 0.5 0.33; decoy hit rate 0.1 | top-10: +0.142 [+0.010, +0.308], p 0.013 / −0.101 [−0.270, +0.017], p 0.914; rank-averaged: +0.081 [+0.010, +0.166] / −0.092 [−0.220, −0.004] | 264 + 3 |

Scored 2026-12-09 on the laptop (measured; exploratory, dev, H21b only; `results/h21/j62/report.md`). **No lead** under
this section's rule: no row's rank-averaged difference from m23 has its interval above zero (j62 −0.092
[−0.224, +0.012], j63 −0.088 [−0.234, +0.026], j64 −0.092 [−0.220, −0.004], the last below m23). All three are above
B3-behaviour on the rank-averaged score and level with B3-infraction. Wall stays at the whole-route L8 view's 0.529 in
every row. PedestriansOnRoad is 0.122 (j62, signature), 0.071 (j63, log-signature) and 0.143 (j64, log-signature
beside m15's point), against m23's 0.444 and failing-only chance near 0.123. CustomObstacles moved once, to 0.274 in
j62 (0.210 otherwise). Reading: on this input the order of frames, as the signature reads it, does not carry failure
type. The signature distance is blind to location (Spearman 0.03 to 0.06 with the distance between route means), and it
does read order (time reversal and shuffling change it; Spearman 0.80 and 0.60 for j63). Beside m15's point it pulls
m23's window groups off the pedestrian axis, as the DMD operator (j57) and topology (j60) did. j64's source holds
m15's 8-route axis exactly, as its eighth group, so pooling leaves it out. The section stops at three of the five
allowed tries (264 + 3 = 267 methods tried) under its stop rule: j63 and j64 both sit below m23, and j64's
label-free check shows its grouping moving back towards m15's (best match 1.00 and 0.93 to m15's axes) rather than to
a new one. The moves left (lead-lag, other d, other level weights) would each choose a knob by its score. Nothing is
frozen, there is no `heldout-protocol.md`, and H27 was not read.

### Exploratory, H21b pool, laptop j65+ (2026-12-09), biclustering of failing routes and components, rows written before any score

Laptop worker 20261209-154513-7885. One family, at most 5 tries. Exploratory, dev, H21b only; nothing here can enter
the UniAD read, and H27 is not read here.
- **Family choice.** Every family so far groups routes on a distance over the whole vector (Ward on route means
  m15/m23, DTW j53, DMD j56, topology j59, signatures j62-j64); `grep -i` for bicluster, co-cluster, plaid and Cheng
  found nothing on 2026-12-09. A bicluster is a block of routes together with the subset of components on which they
  are alike, so two routes in one block may differ on every other component. The nearest rows differ as follows:
  - **j40-j41** (NMF on the same sign-split input) give each route its dominant atom, a soft profile over all 64
    columns. Co-clustering cuts the columns too, so each route block is defined by its own column block only.
  - **j45-j47** (sparse subspace clustering) group routes lying in a shared low-dimensional subspace, which need not
    be aligned with the components.
- **Recipe.** `j65_bicluster.py`: each failing route is m15's point (window mean of `driving_queries` L8, standardised,
  PCA 32 on all routes, scores standardised; `j59_topo.failing_clouds`). Spectral co-clustering (Dhillon 2001,
  sklearn `SpectralCoclustering`, `random_state` 0; not yet checked against the citation ledger) needs a non-negative
  matrix, so each score is split into its positive and negative parts (64 columns, as j40): a column is one component
  in one direction. Co-clustering at k cuts routes and columns into k paired blocks. Each route is in exactly one
  block at each k; an axis is a block's routes. k = 2, 3, 5, continued to 10 distinct axes (A2), largest first within
  a k; pooled window source first, then whole-route L8 (m23's order, as j59 and j62). Co-clustering scales each route
  by its total mass, so it reads a route's profile over the columns, not its size. Tests: `tests/test_j65_bicluster.py`
  (planted 15-route, 3-component block recovered with all its routes and components in 10 of 10 draws, at most 2 noise
  routes joining; sign split; co-membership distance; determinism under a seed).
- **Label-free checks** printed by the script before scoring: the co-membership distance between two routes is the
  number of the source's axes that hold exactly one of them; its Spearman correlation with the distance between route
  means (m15's points; above 0.9 means it collapses to m15 and is not scored), beside the same quantity for Ward on the
  same points (m15's own source, the yardstick); the column-block sizes. `match.py` gives source sizes and best-match
  Jaccard to m15's and m23's axes.
- **Pool and scoring** exactly as `results/h21/j62/commands.sh`: `sprint_score.py`, gaps CustomObstacles, Wall,
  PedestriansOnRoad, the six decoys, 2,000 replicates, manifest `results/h21/j18/manifest-pair-fixed.json` (pair
  without `-sNN`), rivals B3-behaviour (primary) and m23, B3-infraction reported, rank-averaged by `score_views.py`.
  Outputs `results/h21/j65/`. The tried count starts at 267 (other workers may be adding rows in parallel; the
  orchestrator reconciles the count).
- **Rules fixed now.** Lead = a row whose rank-averaged difference from m23 has its 95% pair-bootstrap interval above
  zero. A lead is frozen in a committed `results/h21/j65/heldout-protocol.md` and the section stops; this worker does
  not score H27. A try after j65 runs only if no earlier try is a lead, changes one thing, and takes its reason from
  label-free output or the scores already read; its row is committed before its score. Stop early when two tries sit
  at or below m23 with intervals including or below zero and no label-free sign of a different grouping.

| id | date | pool | mechanism | score (CustomObstacles / Wall / PedestriansOnRoad) | minus B3-behaviour / minus m23 [95%] | methods tried |
|---|---|---|---|---|---|---|
| j65 | 2026-12-09 | H21b | `j65_bicluster.py` defaults: m15's point split into positive and negative parts (174 failing routes x 64 non-negative columns); spectral co-clustering at k = 2, 3, 5 continued to 10 distinct axes, a route's axis its block; pooled window source first, then whole-route L8. Label-free output before scoring: Spearman correlation between the co-membership distance and the distance between route means 0.17, against 0.59 for Ward on the same points (m15's own source), so no collapse; Spearman with Ward's co-membership distance 0.52; every route is in one block at each k; column-block sizes at k = 2: 55 and 9 (the 9: +2, +3, +5, +6, +18, −0, −4, −7, −8), at k = 3: 46, 10 and 8, at k = 5: 15, 6, 6, 30 and 7; source sizes 166, 8, 144, 22, 86, 40, 21, 19, 48, 48, best-match Jaccard to m15's axes 0.16 to 1.00 (m15's 8-route axis matched at 1.00, its 20-route axis at 0.95, its 7-route axis at 0.08, its 4-route axis at 0.06, its 3-route axis at 0.06), to j40's 0.24 to 0.86; pooled 166, 8, 8, 22, 12, 86, 116, 40, 38, 5; m23's axes matched in the pool at 0.91, 0.25, 1.00, 1.00, 1.00, 1.00, 0.91, 1.00, 0.05, 1.00 (its 7-route axis at 0.25 and its 4-route axis at 0.05 are the ones missing) | 0.273 (0.210 / 0.529 / 0.080); rank-averaged 0.201; failing-only chance 0.123; recall at 0.5 0.33; decoy hit rate 0 | top-10: +0.121 [+0.009, +0.284], p 0.015 / −0.122 [−0.292, +0.030], p 0.890; rank-averaged: +0.085 [+0.008, +0.187] / −0.087 [−0.228, +0.010] | 267 + 1 |
| j66 | 2026-12-09 | H21b | Reason (label-free, from j65): m23's 7-route and 4-route axes are missing from j65's pool; these are m15's outlying Ward groups, routes with about twice the median norm of m15's points (median 12.1 and 11.9 against 5.6, measured), extreme on several components in mixed signs, and co-clustering scales each route by its mass, so it cannot see size. One change: the algorithm. `j65_bicluster.py --method plaid` on the same sign-split matrix minus its grand mean (constant background; no route effect removed, so size is kept): plaid layers (Lazzeroni and Owen 2002, binary least squares as Turner et al. 2005; not yet checked against the citation ledger), each a block of routes and columns with one constant excess mu > 0; a route or column joins if its mean over the other side exceeds mu / 2 and stays only if the layer fits at least 70% of its block sum of squares (release 0.7, biclust's default), checked at each update; one start per route (the start from the leading singular pair gave a diffuse 37 x 19 block that the release rule emptied, so no layer on H21b or its shuffles; fixed before any score); a layer is kept while its importance (routes x columns x mu²) beats a layer fitted on each of 3 shuffles of the residual, up to 10; an axis is one layer's routes, in fitting order, so a route may be in several axes or none. Pooled window source first, then whole-route L8. Tests: planted 7-route block on +3, +11, −20 recovered first in 10 of 10 draws; two overlapping planted blocks recovered as two layers sharing routes in 5 of 5. Label-free output before scoring: all 10 layers pass the shuffle test; layer sizes 3, 3, 8, 2, 3, 4, 3, 3, 3, 3 routes on 10, 5, 8, 11, 14, 7, 10, 7, 8, 10 columns (mu 2.80 to 1.70); 139 of 174 failing routes in no layer, none in two; Spearman of co-membership distance with route-mean distance 0.70 (Ward yardstick 0.59), with Ward's co-membership 0.61; best-match Jaccard to m15's axes 0.03 to 1.00 (m15's 8-route and 3-route axes at 1.00, its 4-route at 0.75, its 7-route at 0.43, its 167-, 159-, 139-, 120-route axes at 0.03 to 0.05, its 20-route at 0.20), to j65's 0.04 to 1.00; pooled 3, 166, 3, 8, 8, 2, 12, 3, 116, 4; m23's axes matched in the pool at 0.95, 0.43, 1.00, 1.00, 1.00, 1.00, 0.20, 0.23, 0.75, 0.62 (its 7-route and 4-route axes up from j65's 0.25 and 0.05; its 20-route and 38-route axes now missing) | 0.358 (0.210 / 0.529 / 0.333); rank-averaged 0.249; failing-only chance 0.119; recall at 0.5 0.33; decoy hit rate 0 | top-10: +0.205 [−0.003, +0.436], p 0.027 / −0.037 [−0.146, +0.000], p 0.984; rank-averaged: +0.133 [−0.006, +0.345] / −0.039 [−0.132, +0.069] | 267 + 2 |

**Stopped after j66 (2 of 5 tries; 267 + 2 = 269 methods tried).** No lead: neither row's rank-averaged difference
from m23 has its interval above zero (j65 −0.087 [−0.228, +0.010], j66 −0.039 [−0.132, +0.069], measured). The stop
rule holds: both sit below m23 with intervals including zero, and j66's label-free output shows the plaid layers
converging back onto m15's own small groups (its 8- and 3-route axes at 1.00, its 4-route at 0.75), so its pool holds
5 of m23's 10 axes at 0.95 or more, and its other 5 axes are layers of 2 to 4 routes, two of them partial matches to
m23's 4- and 7-route axes (0.75 and 0.43). It equals m23 on CustomObstacles and Wall and is lower on
PedestriansOnRoad (0.333 against 0.444). The moves left (a minimum layer
size, another release threshold, another k list) would each choose a knob after reading these scores. Nothing is
frozen, there is no `heldout-protocol.md`, and H27 was not read. Report: `results/h21/j65/report.md`.

### Exploratory, H21b pool, laptop j67+ (2026-12-09), community detection on a mutual nearest-neighbour graph, rows written before any score

Laptop worker 20261209-192924-17486. One family, at most 5 tries. Exploratory, dev, H21b only; nothing here can enter
the UniAD read, and H27 is not read here.
- **Family choice.** The brief's first family, local residuals against matched passing routes (each failing route minus
  the mean of its k nearest passing routes on m15's point, then grouped), was already run: j05 (minus the mean of the
  10 nearest passing routes, PCA 32, Ward), j11 (the same residual at unit length), j13 (minus a local tangent
  projection), j14 (neighbours matched on early-route context), j30 (matched on driving) and m38 (j05 on w50 L8, our
  window). So this section runs the brief's fallback. `grep -i` for leiden, louvain and community found no row on
  2026-12-09. The nearest rows: m12 and m03's spectral variant cut a k-nearest-neighbour graph with spectral
  clustering at a fixed k; j45-j47 cut a self-expression graph the same way. Community detection picks the number of
  groups itself by modularity (the share of edges inside groups minus the share expected by chance), so small dense
  groups can stand beside large ones, and a route with no mutual neighbour is in no group.
- **Recipe.** `j67_community.py`: each failing route is m15's point (window mean of `driving_queries` L8, standardised,
  PCA 32 on all routes, scores standardised; `j59_topo.failing_clouds`). Two failing routes are linked when each is
  among the other's k = 10 nearest (Euclidean, unweighted). Louvain (Blondel et al. 2008, networkx 3.6.1
  `louvain_communities`, seed 0; not yet checked against the citation ledger). Leiden (Traag et al. 2019) is not
  installed (no leidenalg or igraph; networkx's `leiden_communities` only dispatches to backends that are absent), so
  the defect Leiden fixes, a Louvain community that is internally disconnected, is handled by splitting each community
  into its connected parts. One-route parts are not axes. Axes: communities at resolution gamma = 1, then 2, 4, 8, ...
  (finer as gamma grows), largest first within a gamma, distinct ones only, until 10 (A2's coarse-to-fine schedule
  with gamma in place of k). Pooled window source first, then whole-route L8 (m23's order, as j59, j62 and j65).
  k = 10, unweighted edges, the gamma schedule and the split rule were fixed before any H21b output was seen. Tests:
  `tests/test_j67_community.py` (mutual links on a hand-made line; disconnected parts split and single nodes dropped;
  on 10 planted draws no community mixes two planted groups and an 8-point group is found whole; axes distinct and
  deterministic under a seed).
- **Label-free checks** printed by the script before scoring: edges, median degree, isolated routes, connected
  component sizes, the gamma 1 community sizes and modularity, the median adjusted Rand index (agreement of two
  partitions, 1 = identical) of the gamma 1 partition between Louvain seed 0 and seeds 1-9; j65's co-membership
  distance and its Spearman correlation with the distance between route means (m15's points; above 0.9 means it
  collapses to m15 and is not scored), beside Ward's yardstick on the same points. `match.py` gives source sizes and
  best-match Jaccard to m15's and m23's axes.
- **Pool and scoring** exactly as `results/h21/j65/commands.sh`: `sprint_score.py`, gaps CustomObstacles, Wall,
  PedestriansOnRoad, the six decoys, 2,000 replicates, manifest `results/h21/j18/manifest-pair-fixed.json` (pair
  without `-sNN`), rivals B3-behaviour (primary) and m23, B3-infraction reported, rank-averaged by `score_views.py`.
  Outputs `results/h21/j67/`. The tried count starts at 269 (other workers may be adding rows in parallel; the
  orchestrator reconciles the count).
- **Rules fixed now.** Lead = a row whose rank-averaged difference from m23 has its 95% pair-bootstrap interval above
  zero. A lead is frozen in a committed `results/h21/j67/heldout-protocol.md` and the section stops; this worker does
  not score H27. A try after j67 runs only if no earlier try is a lead, changes one thing, and takes its reason from
  label-free output or the scores already read; its row is committed before its score. Stop early when two tries sit
  at or below m23 with intervals including or below zero and no label-free sign of a different grouping.

| id | date | pool | mechanism | score (CustomObstacles / Wall / PedestriansOnRoad) | minus B3-behaviour / minus m23 [95%] | methods tried |
|---|---|---|---|---|---|---|
| j67 | 2026-12-09 | H21b | `j67_community.py` defaults: m15's points for the 174 failing routes; unweighted mutual 10-nearest-neighbour graph; Louvain (networkx, seed 0), each community split into connected parts, one-route parts dropped; communities at gamma = 1, 2, 4, ... largest first within a gamma, to 10 distinct axes (all 10 come from gamma 1); pooled window source first, then whole-route L8. Label-free output before scoring: 496 edges, median degree 6, 1 isolated route, connected components 135, 8, 7, 6, 5, 3, 3, 2, 2, 2, 1; gamma 1 gives 20 parts (20, 19, 17, 12, 12, 12, 11, 10, 8, 8, then 8, 7, 6, 6, 5, 3, 3, 2, 2, 2), modularity 0.818, median adjusted Rand index over Louvain seeds 1-9 0.970 (stable); 45 of 174 failing routes in no axis (median norm of routes in no gamma 1 part 10.6 against 5.6 for all failing routes); Spearman of co-membership distance with route-mean distance −0.34 over all pairs (two routes in no axis count as together) and 0.37 over pairs both in some axis (Ward yardstick 0.59), with Ward's co-membership −0.15, so no collapse; source sizes 20, 19, 17, 12, 12, 12, 11, 10, 8, 8, best-match Jaccard to m15's axes 0.07 to 0.60 (m15's 7-, 8-, 4- and 3-route axes at 0.00; `diag.py`: the same four sit among all 20 gamma 1 parts at 0.50, 1.00, 0.80, 1.00, but rank 11th and later by size, so the size order cut them); pooled 20, 166, 19, 8, 17, 12, 12, 12, 116, 12; m23's axes matched in the pool at 0.95, 0.25, 1.00, 0.07, 1.00, 1.00, 0.60, 0.41, 0.03, 0.62 (its 7-route, second 8-route and 4-route axes missing) | 0.290 (0.210 / 0.529 / 0.130); rank-averaged 0.188; failing-only chance 0.122; recall at 0.5 0.33; decoy hit rate 0 | top-10: +0.138 [+0.018, +0.311], p 0.009 / −0.105 [−0.301, +0.095], p 0.731; rank-averaged: +0.072 [+0.026, +0.163] / −0.101 [−0.253, +0.062] | 269 + 1 |
| j68 | 2026-12-09 | H21b | `j67_community.py --order conductance`: j67 with one change, within a gamma the most self-contained part comes first (lowest conductance, the edges leaving a part over its edge volume; 0 for a whole connected component), then the largest; graph, Louvain, split rule and pool as j67. Reason, from j67's label-free output (`diag.py`) and score: the pool takes only the source's first 5 axes, and by size these were all parts of the 135-route core component, while m15's 8- and 3-route outlying groups sat whole among the gamma 1 parts (Jaccard 1.00, its 4-route at 0.80, its 7-route at 0.50) at rank 11 or later; j67 then lost PedestriansOnRoad (0.130 against m23's 0.444). Conductance is the community method's own measure of separation, so this asks whether its most separate parts carry failure type. Label-free output before scoring: source sizes 8, 7, 6, 5, 3, 3, 2, 2, 2, 6 (the first 9 have conductance 0, whole components of the graph); 130 of 174 failing routes in no axis; Spearman of co-membership distance with route-mean distance 0.57, 0.46 over pairs both in some axis (Ward yardstick 0.59), with Ward's co-membership 0.34; best-match Jaccard to m15's axes 0.02 to 1.00 (m15's 8- and 3-route axes at 1.00, its 4-route at 0.80, its 7-route at 0.50), to j67's 0.00 (no axis shared); pooled 8, 166, 7, 8, 6, 5, 12, 3, 116, 3; m23's axes matched in the pool at 0.95, 0.50, 1.00, 1.00, 1.00, 1.00, 0.12, 0.23, 0.80, 0.62 (close to j66's 0.95, 0.43, 1.00, 1.00, 1.00, 1.00, 0.20, 0.23, 0.75, 0.62, so a label-free sign that it converges back onto m15's own small groups) | 0.432 (0.210 / 0.529 / 0.556); rank-averaged 0.238; failing-only chance 0.118; recall at 0.5 0.67; decoy hit rate 0.1 | top-10: +0.279 [+0.054, +0.503], p 0.004 / +0.037 [−0.033, +0.327], p 0.371; rank-averaged: +0.122 [+0.020, +0.229] / −0.051 [−0.143, +0.089] | 269 + 2 |

**Stopped after j68 (2 of 5 tries; 269 + 2 = 271 methods tried).** No lead: neither row's rank-averaged difference
from m23 has its interval above zero (j67 −0.101 [−0.253, +0.062], j68 −0.051 [−0.143, +0.089], measured). The stop
rule holds: both sit below m23 on the rank-averaged score with intervals including zero. The one grouping unlike m15's
(j67's communities inside the 135-route core component, best-match Jaccard to m15's axes 0.07 to 0.60) lost the
pedestrian match (0.130). j68's pool was flagged before its score as converging back onto m15's small outlying groups
(m23's axes matched at 0.95, 0.50, 1.00, 1.00, 1.00, 1.00, 0.12, 0.23, 0.80, 0.62, as j66). Its top-10 PedestriansOnRoad
0.556 is above m23's 0.444 and its top-10 difference from m23 is +0.037 [−0.033, +0.327], but its rank-averaged score is
below m23's (0.238 against 0.288), so the top-10 gain is not chased: the moves left (another k, weighted or
shared-neighbour edges, a different gamma list, mixing the two orders) would each pick a knob after reading these
scores. Nothing is frozen, there is no `heldout-protocol.md`, and H27 was not read. Report: `results/h21/j67/report.md`.

### Exploratory, H21b pool, laptop j69+ (2026-12-09), independent component analysis, rows written before any score

Laptop worker 20261210-000142-25342. One family, at most 5 tries. Exploratory, dev, H21b only; nothing here can enter
the UniAD read, and H27 is not read here.
- **Family choice.** Every family so far groups failing routes by a distance (Ward, trajectories, topology,
  signatures, communities) or into blocks of components (biclustering j65-j66, NMF j40-j41). `grep -i` for ICA,
  independent component, FastICA, kurtosis, negentropy and non-Gaussian found no row on 2026-12-10. Independent
  component analysis (ICA) asks a different question: along which directions in activation space are the failing
  routes far from Gaussian? On a direction with a heavy tail (high excess kurtosis) most routes sit near zero and a
  few sit far out, and a failure mode shared by a minority of routes should show up as one. The nearest rows: j48-j50
  (archetypal analysis) describe the failing set by its extreme points, but as convex corners of the whole cloud, not
  as directions; m47 (random-forest leaves) is the fallback family, already run once.
- **Recipe.** `j69_ica.py`: each failing route is m15's point (window mean of `driving_queries` L8, standardised, PCA
  32 on all routes, scores standardised; `j59_topo.failing_clouds`). FastICA (Hyvarinen 1999, sklearn 1.9.0, logcosh
  contrast, unit-variance whitening, `random_state` 0, at most 2,000 iterations; not yet checked against the citation
  ledger) is fitted on the 174 failing routes with 32 components. Each source is turned so its longer tail is positive
  (the sign of its skewness), and each route gets a robust z score on it: (source − median) / (1.4826 × median
  absolute deviation). A component's axis is the routes with robust z above 2. Components are taken in order of
  excess kurtosis, highest first; an axis of fewer than 2 routes or equal to one already kept is skipped, until 10
  axes. A route can be in several axes or none. Pooled window source first, then whole-route L8 (m23's order, as j59,
  j62, j65 and j67): j69 is m23 with one change, its source. The brief's first suggested try scored the source alone;
  this section pools from the first try because m23 itself is pooled and every family since j59 scored its first try
  pooled, so a source-alone row would compare unlike with unlike. The recipe (32 components, logcosh, the robust z
  above 2 rule, kurtosis order) was committed in `b82350e` before any H21b output was seen. Tests:
  `tests/test_j69_ica.py` (robust z and the tail side; a planted 10-point minority pushed along a direction mixing 8
  dimensions is the first axis, whole, with at most 6 others, in 10 of 10 draws; axes distinct and deterministic).
- **Label-free checks** printed by the script before scoring: whether FastICA converged, every component's excess
  kurtosis, axis sizes, routes in no axis and in two or more, the median norm of axis members against all failing
  routes, the stability of the axes over FastICA seeds 1-9 (best-match Jaccard of each seed 0 axis to that seed's
  axes, median), and j65's co-membership checks (Spearman of co-membership distance with the distance between route
  means; above 0.9 means it collapses to m15 and is not scored) beside Ward's yardstick. `match.py` gives best-match
  Jaccard to m15's and m23's axes.
- **Pool and scoring** exactly as `results/h21/j67/commands.sh`: `sprint_score.py`, gaps CustomObstacles, Wall,
  PedestriansOnRoad, the six decoys, 2,000 replicates, manifest `results/h21/j18/manifest-pair-fixed.json` (pair
  without `-sNN`), rivals B3-behaviour (primary) and m23, B3-infraction reported, rank-averaged by `score_views.py`.
  Outputs `results/h21/j69/`. The tried count starts at 271 (other workers may be adding rows in parallel; the
  orchestrator reconciles the count).
- **Rules fixed now.** Lead = a row whose rank-averaged difference from m23 has its 95% pair-bootstrap interval above
  zero. A lead is frozen in a committed `results/h21/j69/heldout-protocol.md` and the section stops; this worker does
  not score H27. A try after j69 runs only if no earlier try is a lead, changes one thing, and takes its reason from
  label-free output or the scores already read; its row is committed before its score. Stop early when two tries sit
  at or below m23 with intervals including or below zero and no label-free sign of a different grouping.

| id | date | pool | mechanism | score (CustomObstacles / Wall / PedestriansOnRoad) | minus B3-behaviour / minus m23 [95%] | methods tried |
|---|---|---|---|---|---|---|
| j69 | 2026-12-10 | H21b | `j69_ica.py` defaults: m15's points for the 174 failing routes; FastICA, 32 components, logcosh, seed 0; each source turned to its longer tail; axis = routes beyond robust z 2; components by excess kurtosis, highest first, to 10 distinct axes; pooled window source first, then whole-route L8. Label-free output before scoring: FastICA converged; excess kurtosis of the 32 components 54.9, 46.3, 46.0, 40.8, 35.0, 32.2, 28.9, 28.7, 24.3, 20.4, then 20.0 down to 2.5 (every component heavy-tailed); source sizes 11, 15, 11, 16, 15, 14, 10, 13, 11, 15; 78 of 174 failing routes in no axis, 25 in two or more (axes overlap by 0 to 3 routes); median norm of axis members 6.34 against 5.58 for all failing routes; stability over FastICA seeds 1-9: median best-match Jaccard 0.89, per axis 0.92, 1.00, 1.00, 0.81, 0.87, 0.81, 0.90, 1.00, 0.75, 0.08 (the 10th axis is not stable); Spearman of co-membership distance with route-mean distance 0.34, 0.18 over pairs both in some axis (Ward yardstick 0.59), with Ward's co-membership 0.09, so no collapse; best-match Jaccard to m15's axes 0.08 to 0.38, and of m15's axes to the source 0.06 to 0.38 (a grouping unlike m15's; the union of the axes holds all of m15's 7-, 4- and 3-route groups and 3 of its 8-route group, but split across axes); pooled 11, 166, 15, 8, 11, 16, 12, 15, 116, 14; m23's axes matched in the pool at 0.95, 0.29, 1.00, 0.07, 1.00, 1.00, 0.12, 0.23, 0.27, 0.62 (its 7-route, second 8-route, 20-route, 38-route and 4-route axes missing) | 0.358 (0.210 / 0.529 / 0.333); rank-averaged 0.186; failing-only chance 0.127; recall at 0.5 0.33; decoy hit rate 0 | top-10: +0.205 [+0.037, +0.375], p 0.004 / −0.037 [−0.200, +0.063], p 0.724; rank-averaged: +0.071 [+0.004, +0.151] / −0.102 [−0.231, −0.012] | 271 + 1 |
| j70 | 2026-12-10 | H21b | `j69_ica.py --components 16`: j69 with one change, 16 independent components instead of 32 (FastICA whitens onto the failing routes' 16 largest-variance directions first). Reason, from j69's label-free output (`tails.py`) and score: at 32 components every component is heavy-tailed (lowest excess kurtosis 2.5) and each kept axis is 3 to 5 far routes (robust z above 6) with 6 to 12 nearer ones; with as many components as PCA dimensions, ICA can give each handful of far routes its own low-variance direction. Its rank-averaged score sits below m23 (−0.102 [−0.231, −0.012]). With 16, directions that only a few far routes use are dropped before the rotation. `tails.py` was also run at 16 and 8 components before this row (label-free): at 16 the top 10 axes hold 3 to 9 far routes each. Label-free output before scoring: FastICA converged; excess kurtosis 42.9, 41.9, 33.3, 20.4, 18.2, 16.1, 12.3, 10.4, 9.8, 9.6, 6.7, 6.0, 3.7, 3.1, 1.7, 1.7; source sizes 12, 12, 10, 13, 13, 12, 17, 15, 11, 14; 84 of 174 failing routes in no axis, 29 in two or more; median norm of axis members 7.73 against 5.58; stability over FastICA seeds 1-9: median best-match Jaccard 1.00, per axis 0.87 to 1.00 (more stable than j69); Spearman of co-membership distance with route-mean distance 0.62, 0.28 over pairs both in some axis (Ward yardstick 0.59), with Ward's co-membership 0.43, so closer to m15 than j69 (0.34, 0.09) but below the 0.9 collapse line; best-match Jaccard to m15's axes 0.09 to 0.70 (m15's 20-route axis at 0.70, its 8-route at 0.47), to j69's 0.08 to 0.69; the union of the axes holds all of m15's 7-, 8-, 4- and 3-route groups, split across axes; pooled 12, 166, 12, 8, 10, 13, 12, 13, 116, 12; m23's axes matched in the pool at 0.95, 0.31, 1.00, 0.07, 1.00, 1.00, 0.12, 0.24, 0.40, 0.62 | 0.400 (0.210 / 0.529 / 0.462); rank-averaged 0.237; failing-only chance 0.124; recall at 0.5 0.33; decoy hit rate 0 | top-10: +0.248 [+0.056, +0.462], p 0.001 / +0.006 [−0.136, +0.143], p 0.424; rank-averaged: +0.121 [+0.024, +0.230] / −0.052 [−0.166, +0.042] | 271 + 2 |

**Stopped after j70 (2 of 5 tries; 271 + 2 = 273 methods tried).** No lead: neither row's rank-averaged difference
from m23 has its interval above zero (j69 −0.102 [−0.231, −0.012], wholly below zero; j70 −0.052 [−0.166, +0.042],
measured). The stop rule holds. The one grouping unlike m15's (j69: co-membership Spearman 0.09 with Ward's, best-match
Jaccard to m15's axes 0.08 to 0.38) scored below m23 with its interval below zero. j70 scored higher, and its label-free
output had already moved back toward m15 (Spearman with route-mean distance 0.62 against Ward's 0.59, with Ward's
co-membership 0.43, m15's 20-route axis matched at 0.70, all of m15's small outlying groups inside its axes). Its
top-10 equals m23's (0.400 against 0.395, +0.006 [−0.136, +0.143]) and its PedestriansOnRoad is 0.462 against 0.444,
but its rank-averaged score is lower (0.237 against 0.288), as j68's was (0.238). The moves left (8 components, ICA
fitted on all routes, two-sided tails, another threshold) would each pick a knob after reading these scores. Nothing
is frozen, there is no `heldout-protocol.md`, and H27 was not read. Report: `results/h21/j69/report.md`.

### Exploratory, H21b pool, laptop j71+ (2026-12-10), temporal motifs, rows written before any score

Laptop worker 20261210-002840-32281. One family, at most 5 tries. Exploratory, dev, H21b only; nothing here can enter
the UniAD read, and H27 is not read here.
- **Family choice.** Every family so far summarises a route as one point (window mean) or compares whole trajectories
  (DTW j53-j55, signatures j62-j64, frame clouds j51-j52). None looks for a short stretch of frames that recurs across
  several failing routes. `grep -i` for motif, shapelet, matrix profile, subsequence and sliding window found no row on
  2026-12-10, so this section runs temporal motifs, not the fallback (affinity propagation). The nearest rows: j42-j44
  place one window per route at a change point and then take its mean; m14 trained a dictionary on 6-frame windows.
  Here the window is compared as a shape across routes, and a route can match a motif anywhere in its run-up.
- **Recipe.** `j71_motifs.py`: each route is the sequence of its valid frames of `driving_queries` L8 in
  `results/savio/f2d-h21b/pool/frames.npz` (21 to 50 frames, 0.25 s apart), scaled by one root-mean-square and
  projected with unwhitened PCA 16 fitted on every valid frame of all 593 routes (`j09_hmm.scale_and_project`, as j16
  and j42). Each route is cut into windows of 10 frames, stride 2, the last ending at the route's last valid frame.
  Each window is z-normalised: every dimension minus its window mean, then the whole window divided by its
  root-mean-square (one scale for all 16 dimensions, so quiet dimensions are not blown up, the j45-j46 pitfall). A
  route's distance to a window is the Euclidean distance to that route's nearest window. For a failing route's window
  w, d_fail(w) is the 3rd smallest of these over the other failing routes and d_pass(w) the 3rd smallest over the
  passing routes. Radius r = the median of d_fail over all failing windows, one value for the whole run. A window's
  axis is its own route plus every other failing route within r. Windows are ranked by the contrast d_pass / d_fail,
  highest first (a label-using contrast, as m-rows that read pass/fail); a window becomes a motif unless it lies
  within r of a kept motif window (the same motif), its axis has fewer than 2 routes, or its axis has Jaccard 0.8 or
  more with a kept one (pool_axes.py's rule); the first 10 motifs are the axes. Pooled source first, then whole-route
  L8 (m23's order, as j59, j62, j65, j67 and j69, which pooled from its first try): each try is m23 with one change,
  its source. Window 10, stride 2, k = 3, PCA 16, the median radius and the contrast order were fixed before any H21b
  output was seen. Tests: `tests/test_j71_motifs.py` (window placement and z-normalisation; route distances; a
  10-frame shape planted in 6 of 20 failing random-walk routes is the first axis in 10 of 10 draws, all 6 carriers at
  stride 1, at least 4 at stride 2, with up to 8 of the 14 other failing routes joining under the median radius;
  axes failing-only, distinct and deterministic).
- **Label-free checks** printed by the script before scoring: window counts, the radius, motif count without the cap
  of 10, axis sizes, routes in no axis and in two or more, each motif's frames from its end to the route's last frame,
  stability (best-match Jaccard of the axes to those from stride 1, and to those from 5 random 80% subsamples of the
  routes, restricted to the kept routes), and j65's co-membership checks (Spearman of co-membership distance with the
  distance between m15's route points; above 0.9 means it collapses to m15 and is not scored) beside Ward's
  yardstick. `match.py` gives best-match Jaccard to m15's and m23's axes.
- **Pool and scoring** exactly as `results/h21/j69/commands.sh`: `sprint_score.py`, gaps CustomObstacles, Wall,
  PedestriansOnRoad, the six decoys, 2,000 replicates, manifest `results/h21/j18/manifest-pair-fixed.json` (pair
  without `-sNN`), rivals B3-behaviour (primary) and m23, B3-infraction reported, rank-averaged by `score_views.py`.
  Outputs `results/h21/j71/`. The tried count starts at 273 (other workers may be adding rows in parallel; the
  orchestrator reconciles the count).
- **Rules fixed now.** Lead = a row whose rank-averaged difference from m23 has its 95% pair-bootstrap interval above
  zero (results/h21/rank-transfer/report.md: an H21b top-10 lead shrinks most on H27). A lead is frozen in a committed
  `results/h21/j71/heldout-protocol.md` and the section stops; this worker does not score H27. A try after j71 runs
  only if no earlier try is a lead, changes one thing, and takes its reason from label-free output or the scores
  already read; its row is committed before its score. Stop early when two tries sit at or below m23 with intervals
  including or below zero and no label-free sign of a different grouping.

| id | date | pool | mechanism | score (CustomObstacles / Wall / PedestriansOnRoad) | minus B3-behaviour / minus m23 [95%] | methods tried |
|---|---|---|---|---|---|---|
| j71 | 2026-12-10 | H21b | `j71_motifs.py` defaults: L8 frames, one RMS scale, unwhitened PCA 16 on all frames; 10-frame windows, stride 2, z-normalised; d_fail and d_pass at the 3rd nearest route; radius = median d_fail; motifs by d_pass / d_fail, highest first, to 10 axes; pooled source first, then whole-route L8. Label-free output before scoring: 3,461 failing and 8,799 passing windows; radius 9.78 (median d_pass 9.44); 655 motifs without the cap; contrast of the 10 kept 2.77 down to 1.53; source sizes 37, 32, 6, 8, 42, 14, 11, 4, 9, 10, spanning 22, 17, 3, 6, 16, 10, 7, 1, 6, 8 distinct pairs (`pairs.py`; motif 8 is 4 seeds-and-variants of one pair); motif windows end 40, 38, 38, 36, 22, 14, 36, 0, 30, 32 frames before the route's last frame (most sit early in the run-up); motifs 1, 2 and 7 are overlapping windows of one route (frames 40, 38, 36 from the end; axes overlap at Jaccard 0.53, 0.23, 0.34), as the recipe has no exclusion zone in time; 88 of 174 failing routes in no axis, 47 in two or more; stability: best-match Jaccard to the stride 1 axes median 0.58 (per axis 0.95, 0.97, 0.67, 0.42, 0.76, 0.35, 0.53, 0.00, 0.64, 0.47), to 5 random 80% route subsamples median 0.75 (motifs 3 and 8 below 0.2); Spearman of co-membership distance with route-mean distance −0.23, 0.01 over pairs both in some axis (Ward yardstick 0.59), with Ward's co-membership −0.07, so no collapse and a grouping unlike m15's; best-match Jaccard to m15's axes 0.03 to 0.44, of m15's axes to the source 0.00 to 0.44 (m15's 7-, 8-, 4- and 3-route axes at 0.00); pooled 37, 166, 32, 8, 6, 8, 12, 42, 116, 14; m23's axes matched in the pool at 0.95, 0.25, 1.00, 0.07, 1.00, 1.00, 0.44, 0.51, 0.03, 0.62 | 0.270 (0.210 / 0.529 / 0.070); rank-averaged 0.169; failing-only chance 0.126; recall at 0.5 0.33; decoy hit rate 0.1 | top-10: +0.117 [−0.021, +0.278], p 0.057 / −0.125 [−0.314, +0.004], p 0.959; rank-averaged: +0.053 [−0.004, +0.128] / −0.120 [−0.267, −0.002] | 273 + 1 |
| j72 | 2026-12-10 | H21b | `j71_motifs.py --exclusion`: j71 with one change, a window that overlaps a kept motif window in time on the same route is skipped (the trivial-match exclusion zone of matrix-profile motif search). Reason, from j71's label-free output: its motifs 1, 2 and 7 are overlapping windows of one route (40, 38 and 36 frames from the end). **Not scored.** Label-free output: source sizes 37, 30, 6, 8, 42, 14, 4, 12, 10, 4; best-match Jaccard to j71's source 1.00, 0.88, 1.00, 1.00, 1.00, 1.00, 1.00, 0.77, 1.00, 0.00; pooled 37, 166, 30, 8, 6, 8, 12, 42, 116, 14, matched to j71's pool at 1.00 for 9 axes and 0.88 for one. A score would repeat j71's, so the exclusion zone is kept in the recipe from here on and the try count does not move | not scored | not scored | 273 + 1 |
| j73 | 2026-12-10 | H21b | `j71_motifs.py --exclusion --length 20`: j72 with one change, 20-frame windows (5 s) instead of 10; stride 2, k 3, median radius, contrast order and pool as j71. Reason, from j71's score and j71-j72's label-free output: the time exclusion zone did not change the pool, so the motifs themselves are what to change; j71 lost PedestriansOnRoad (0.070 against m23's 0.444) and its two largest, most stable motifs sit 38 to 40 frames before the end, in the first 2.5 s of the record; a 10-frame z-normalised window is matched at a radius where passing routes sit about as close as failing ones (median d_pass 9.44, d_fail 9.78), so a longer shape may separate routes better; m11 found 20 frames the best short window. Label-free output before scoring: 2,591 failing and 6,704 passing windows; radius 16.16 (median d_pass 16.30); 200 motifs without the cap; contrast 2.10 down to 1.44; source sizes 32, 21, 13, 5, 19, 14, 31, 14, 18, 11, spanning 19, 10, 8, 2, 8, 8, 15, 8, 9, 6 distinct pairs; motif windows end 30, 28, 8, 0, 12, 22, 16, 24, 2, 10 frames before the last frame (later in the run-up than j71's); 85 of 174 failing routes in no axis, 44 in two or more; stability: to stride 1 median 0.73, to 80% route subsamples median 0.61 (motifs 4, 8 and 10 below 0.2); Spearman of co-membership distance with route-mean distance −0.21, 0.31 over pairs both in some axis (Ward yardstick 0.59), with Ward's co-membership 0.05, so no collapse; best-match Jaccard to m15's axes 0.04 to 0.56, of m15's axes to the source 0.00 to 0.56 (its 7-, 8-, 4- and 3-route axes at 0.00 to 0.02); to j71's source 0.21 to 0.80; pooled 32, 166, 21, 8, 13, 5, 12, 19, 116, 14, matched to j71's pool at 0.77, 1.00, 0.50, 1.00, 0.28, 0.04, 1.00, 0.39, 1.00, 0.30; m23's axes matched in the pool at 0.95, 0.25, 1.00, 0.07, 1.00, 1.00, 0.56, 0.40, 0.03, 0.62 | 0.265 (0.210 / 0.529 / 0.054); rank-averaged 0.165; failing-only chance 0.126; recall at 0.5 0.33; decoy hit rate 0.1 | top-10: +0.112 [−0.022, +0.275], p 0.062 / −0.130 [−0.316, +0.001], p 0.971; rank-averaged: +0.050 [−0.005, +0.128] / −0.123 [−0.264, −0.002] | 273 + 2 |

**Stopped after j73 (2 of 5 scored tries; 273 + 2 = 275 methods tried).** No lead: neither row's rank-averaged
difference from m23 has its interval above zero (j71 −0.120 [−0.267, −0.002], j73 −0.123 [−0.264, −0.002], both
wholly below zero, measured). The stop rule holds. The label-free output gives no sign of a grouping the two tries
have not already covered: both are unlike m15's (co-membership Spearman with Ward's −0.07 and 0.05), and they differ
from each other (j73's source matched to j71's at 0.21 to 0.80), yet they score almost the same (top-10 0.270 and
0.265, rank-averaged 0.169 and 0.165). Both keep Wall and CustomObstacles at m23's values (0.529, 0.210) and lose
PedestriansOnRoad (0.070 and 0.054 against m23's 0.444). Neither source holds any of m15's 7-, 8-, 4- or 3-route
groups (best-match Jaccard 0.00 to 0.02). The candidates left (pure recurrence order without the passing contrast, a
tighter radius, motif axes alone without pooling) would each pick a knob after reading these scores. Nothing is
frozen, there is no `heldout-protocol.md`, and H27 was not read. Report: `results/h21/j71/report.md`.

### Exploratory, H21b pool, laptop j74+ (2026-12-10), CP tensor decomposition, rows written before any score

Laptop worker 20261210-074110-28928. One family, at most 5 tries. Exploratory, dev, H21b only; nothing here can enter
the UniAD read, and H27 is not read here.
- **Family choice.** No row so far factors the routes x frames x components tensor jointly: NMF (j40) and
  biclustering (j65) work on route summaries, DMD (j56) and motifs (j71) on one route's dynamics. A CP (PARAFAC,
  canonical polyadic) decomposition writes the tensor as a sum of rank-one terms, each a route loading times a time
  profile times a component profile. The failing routes with large loadings on one term share that time course along
  those components, which a window mean can blur.
- **Recipe.** `src/discovery/j74_cp.py`: each route is its valid `driving_queries` L8 frames from
  `results/savio/f2d-h21b/pool/frames.npz`, one RMS scale and unwhitened PCA 16 fitted on every valid frame of all 593
  routes (`j09_hmm.scale_and_project`, as j16, j42 and j71), then linearly resampled to 20 evenly spaced points from
  its first to its last valid frame (routes have 21 to 50 frames, so no route is stretched). The 174 failing routes
  make a 174 x 20 x 16 tensor, centred over routes (the mean failing trajectory removed). CP is fitted by alternating
  least squares (ALS) in numpy (tensorly is not installed; no new dependency) at rank 10 from an SVD start, stopping
  when the fit changes by less than 1e-10 or at 2,000 iterations. Terms are taken by weight, largest first. Each
  route loading is turned so its longer tail is positive and the axis is the routes beyond robust z 2 on it (j69's
  rule); an axis of fewer than 2 routes or equal to a kept one is skipped, so a rank-10 fit gives at most 10 axes.
  Pooled source first, then whole-route L8 (m23's order, as j59 to j71): each try is m23 with one change, its
  source. Rank 10, 20 frames, route centring, the SVD start and the robust z 2 rule were committed in `bf57ed5`
  before any H21b output was seen. Tests: `tests/test_j74_cp.py` (resampling; an exact rank-3 tensor is recovered at
  fit above 0.999; a time-by-component pattern planted in 8 of 60 noise routes is the first axis, all 8 carriers and
  at most 2 others, in 5 of 5 draws; axes distinct and deterministic).
- **Label-free checks** printed by the script before scoring: fit (1 minus relative residual norm), iterations,
  term weights, the frame where each time profile peaks and the largest entry of each component profile, the
  largest absolute Tucker congruence between two terms (near 1 means two terms nearly cancel, a degenerate fit), axis
  sizes, routes in no axis and in two or more, stability (best-match Jaccard of the axes to those from 5 random ALS
  starts and from 5 random 80% subsamples of the failing routes), and j65's co-membership checks against m15's points
  beside Ward's yardstick. `match.py` gives best-match Jaccard to m15's and m23's axes.
- **Pool and scoring** exactly as `results/h21/j71/commands.sh`: `sprint_score.py`, gaps CustomObstacles, Wall,
  PedestriansOnRoad, the six decoys, 2,000 replicates, manifest `results/h21/j18/manifest-pair-fixed.json` (pair
  without `-sNN`), rivals B3-behaviour (primary) and m23, B3-infraction reported, rank-averaged by `score_views.py`.
  Also reported, descriptive only: the floor-ratio margin over m23 (freeze-rule candidate B, from
  `results/h21/freeze-rule/run.py`, by `results/h21/j74/floor.py`). Outputs `results/h21/j74/`. The tried count
  starts at 275 (other workers may be adding rows in parallel; the orchestrator reconciles the count).
- **Rules fixed now.** Lead = a row whose rank-averaged difference from m23 has its 95% pair-bootstrap interval above
  zero. A lead is frozen in a committed `results/h21/j74/heldout-protocol.md` and the section stops; this worker does
  not score H27. A try after j74 runs only if no earlier try is a lead, changes one thing, and takes its reason from
  label-free output or the scores already read; its row is committed before its score. Stop early when two tries sit
  at or below m23 with intervals including or below zero and no label-free sign of a different grouping.

| id | date | pool | mechanism | score (CustomObstacles / Wall / PedestriansOnRoad) | minus B3-behaviour / minus m23 [95%] | methods tried |
|---|---|---|---|---|---|---|
| j74 | 2026-12-10 | H21b | `j74_cp.py` defaults: L8 frames, one RMS scale, unwhitened PCA 16 on all frames, resampled to 20 frames; failing routes only, centred over routes; CP-ALS rank 10, SVD start; axis = routes beyond robust z 2 on the longer tail of each route loading, terms by weight; pooled source first, then whole-route L8. Label-free output before scoring: fit 0.503; ALS ran to the 2,000-iteration cap without meeting the 1e-10 tolerance; weights 1452, 1275, 965, 860, 611, 521, 513, 366, 207, 117; time profiles peak at frames 2, 11, 14, 1, 7, 5, 2, 15, 17, 18 of 20; every component profile peaks on PCA component 0 or 1; largest Tucker congruence 0.917 (two terms close to cancelling, a sign of a near-degenerate fit); 9 of 10 terms give an axis, sizes 7, 15, 14, 7, 4, 12, 5, 5, 23; 122 of 174 failing routes in no axis, 17 in two or more; stability: 5 random ALS starts reach fits 0.502 to 0.503, best-match Jaccard median 0.35 (per axis 0.75, 0.56, 0.59, 0.35, 0.13, 0.67, 0.14, 0.11, 0.17), 80% route subsamples median 0.43 (per axis 0.75, 0.80, 0.73, 0.29, 0.11, 0.82, 0.28, 0.33, 0.15), so axes 5, 7, 8 and 9 are not stable; Spearman of co-membership distance with route-mean distance 0.08, 0.26 over pairs both in some axis (Ward yardstick 0.59), with Ward's co-membership 0.11, so no collapse and a grouping unlike m15's; best-match Jaccard to m15's axes 0.04 to 0.50, of m15's axes to the source 0.00 to 0.50; pooled 7, 166, 15, 8, 7, 12, 4, 116, 38, 5; m23's axes matched in the pool at 0.95, 0.25, 1.00, 0.50, 1.00, 1.00, 0.49, 1.00, 0.29, 0.62 | 0.313 (0.210 / 0.529 / 0.200); rank-averaged 0.209; failing-only chance 0.125; recall at 0.5 0.33; decoy hit rate 0.1; floor ratio 2.316 against m23's 2.107 (descriptive) | top-10: +0.161 [+0.018, +0.326], p 0.013 / −0.081 [−0.222, +0.000], p 0.998; rank-averaged: +0.094 [+0.008, +0.193] / −0.079 [−0.189, −0.018]; floor-ratio margin over m23 +0.209 [−0.712, +1.267] (descriptive) | 275 + 1 |
| j75 | 2026-12-10 | H21b | `j74_cp.py --scale`: j74 with one change, each of the 16 PCA components divided by its root-mean-square in the centred tensor, so every component has the same weight in the fit. Reason, from j74's label-free output and score: every j74 component profile peaks on PCA component 0 or 1, so the component mode of the unwhitened tensor carries little beyond the two largest directions and the decomposition is close to routes x frames on two dimensions; j74 lost PedestriansOnRoad (0.200 against m23's 0.444), and a pattern in quieter components cannot show at that scale. The known risk is j45-j46's: scaling blows up quiet, noisy directions. Label-free output before scoring: fit 0.325; ALS again ran to the 2,000-iteration cap; weights 350, 331, 287, 261, 252, 249, 232, 178, 132, 72 (flatter than j74's); time profiles peak at frames 4, 10, 1, 7, 10, 8, 10, 10, 6, 15; component profiles peak on components 7, 14, 7, 2, 6, 7, 14, 12, 7, 10 (no longer the first two); largest Tucker congruence 0.944 (more degenerate than j74); 8 of 10 terms give an axis, sizes 2, 6, 2, 9, 6, 8, 20, 8; 130 of 174 failing routes in no axis, 13 in two or more; stability: random-start fits 0.325, best-match Jaccard median 0.35 (per axis 0.40, 0.00, 0.00, 0.78, 0.31, 0.88, 0.38, 0.27), 80% subsamples median 0.29 (per axis 0.10, 0.35, 0.00, 0.64, 0.24, 0.54, 0.44, 0.27), less stable than j74; Spearman of co-membership distance with route-mean distance 0.36, −0.06 over pairs both in some axis (Ward yardstick 0.59), with Ward's co-membership 0.24, so no collapse; best-match Jaccard to m15's axes 0.02 to 0.56, of m15's axes to the source 0.00 to 0.56; pooled 2, 166, 6, 8, 2, 9, 12, 6, 116, 8; m23's axes matched in the pool at 0.95, 0.25, 1.00, 0.56, 1.00, 1.00, 0.12, 0.23, 0.03, 0.62 (its 20-route and 38-route axes missing) | 0.266 (0.210 / 0.529 / 0.059); rank-averaged 0.167; failing-only chance 0.121; recall at 0.5 0.33; decoy hit rate 0.3; floor ratio 1.693 against m23's 2.107 (descriptive) | top-10: +0.114 [−0.024, +0.284], p 0.059 / −0.129 [−0.315, +0.056], p 0.906; rank-averaged: +0.052 [−0.014, +0.148] / −0.121 [−0.263, +0.013]; floor-ratio margin over m23 −0.415 [−1.263, +0.704] (descriptive) | 275 + 2 |

**Stopped after j75 (2 of 5 tries; 275 + 2 = 277 methods tried).** No lead: neither row's rank-averaged difference
from m23 has its interval above zero (j74 −0.079 [−0.189, −0.018], wholly below zero; j75 −0.121 [−0.263, +0.013],
measured). The stop rule holds. Both groupings are unlike m15's (co-membership Spearman with Ward's 0.11 and 0.24) and
partly unlike each other (j75's source matched to j74's at 0.00 to 0.88), and both keep Wall and CustomObstacles at
m23's values and lose PedestriansOnRoad (0.200 and 0.059 against 0.444). The label-free output points at the fit, not
at a new grouping: at rank 10 both ALS runs hit the 2,000-iteration cap with two terms close to cancelling (largest
Tucker congruence 0.917 and 0.944), and half the axes are unstable across random starts and subsamples (medians 0.35
and 0.43; 0.35 and 0.29). The descriptive floor-ratio margin over m23 is +0.209 [−0.712, +1.267] for j74 and −0.415
[−1.263, +0.704] for j75; neither interval excludes zero. The moves left (a lower rank to remove the near-degenerate
pair, a non-negative or orthogonality-constrained CP, right-aligned frames instead of resampling) would each pick a
knob after reading these scores. Nothing is frozen, there is no `heldout-protocol.md`, and H27 was not read. Report:
`results/h21/j74/report.md`.

### Exploratory, H21b pool, laptop j76+ (2026-12-10), slow feature analysis, rows written before any score

Laptop worker 20261210-165627-13961. One family, at most 5 tries. Exploratory, dev, H21b only; nothing here can enter
the UniAD read, and H27 is not read here.
- **Family choice.** No row so far uses slow feature analysis (SFA): `grep -i "slow feature"` found nothing on
  2026-12-10. The temporal families before it model linear dynamics (DMD j56), recurring windows (motifs j71), change
  points (j42), path signatures (j62), warped distances (DTW j53) and a routes x frames x components tensor (CP j74).
  Linear SFA asks a different question: which directions in activation space change most slowly from frame to frame.
  A slow feature has unit variance over all frames but small frame-to-frame change, so a route's level on it is a
  state the route holds, which a window mean mixes with fast noise.
- **Recipe.** `src/discovery/j76_sfa.py`: each route is its valid `driving_queries` L8 frames from
  `results/savio/f2d-h21b/pool/frames.npz`, one RMS scale and unwhitened PCA 16 fitted on every valid frame of all 593
  routes (`j09_hmm.scale_and_project`, as j16, j42, j71 and j74). The frames are centred and whitened on every valid
  frame of all 593 routes; the slow features are the eigenvectors of the covariance of consecutive-frame differences
  (within each route) with the smallest eigenvalues, slowest first (numpy only; label-free). A failing route's summary
  is its mean on the 5 slowest features over its last 10 valid frames (2.5 s). The 174 failing routes' summaries are
  grouped by Ward with m15's cut schedule (`cache_methods.axes_from_partitions`: cuts 2, 3, 5, then more until 10
  axes), so the source is m15 with its input swapped for slow-feature levels. Pooled source first, then whole-route L8
  (m23's order, as j59 to j74): each try is m23 with one change, its source. 5 features, 10 late frames, the late-mean
  summary and Ward were committed in `3a9ea23` before any H21b output was seen. Tests: `tests/test_j76_sfa.py` (the
  features are white and slowest first; a slow drift planted in 8 of 60 white-noise routes is the slowest feature,
  pattern cosine above 0.9, and the 8 carriers are exactly one of the first 4 axes, in 5 of 5 draws; summaries, the
  drift option and determinism).
- **Label-free checks** printed by the script before scoring: the slowness of all 16 features (mean squared frame
  difference per unit variance; white noise sits at 2), the PCA component that carries most of each slow feature, the
  Spearman of each slow feature with frames before the end over all frames (a feature that only tracks the clock),
  axis sizes, stability (best-match Jaccard of the axes to those from 5 random 80% subsamples of all routes, SFA
  refitted and PCA kept, on the kept failing routes), and j65's co-membership checks against m15's points beside
  Ward's yardstick. `match.py` gives best-match Jaccard to m15's and m23's axes.
- **Pool and scoring** exactly as `results/h21/j74/commands.sh`: `sprint_score.py`, gaps CustomObstacles, Wall,
  PedestriansOnRoad, the six decoys, 2,000 replicates, manifest `results/h21/j18/manifest-pair-fixed.json` (pair
  without `-sNN`), rivals B3-behaviour (primary) and m23, B3-infraction reported, rank-averaged by `score_views.py`.
  Also reported, descriptive only: the floor-ratio margin over m23 (freeze-rule candidate B, by `floor.py`). Outputs
  `results/h21/j76/`. The tried count starts at 277 (other workers may be adding rows in parallel; the orchestrator
  reconciles the count).
- **Rules fixed now.** Lead = a row whose rank-averaged difference from m23 has its 95% pair-bootstrap interval above
  zero. A lead is frozen in a committed `results/h21/j76/heldout-protocol.md` and the section stops; this worker does
  not score H27. A try after j76 runs only if no earlier try is a lead, changes one thing, and takes its reason from
  label-free output or the scores already read; its row is committed before its score. Stop early when two tries sit
  at or below m23 with intervals including or below zero and no label-free sign of a different grouping. The per-unit
  median margin is not used to pick anything (`results/h21/median-reversal/report.md`).

| id | date | pool | mechanism | score (CustomObstacles / Wall / PedestriansOnRoad) | minus B3-behaviour / minus m23 [95%] | methods tried |
|---|---|---|---|---|---|---|
| j76 | 2026-12-10 | H21b | `j76_sfa.py` defaults: L8 frames, one RMS scale, unwhitened PCA 16 on all frames; whitening and linear SFA on all frames of all 593 routes; failing route summary = mean on the 5 slowest features over its last 10 valid frames; Ward, m15's cut schedule; pooled source first, then whole-route L8. Label-free output before scoring: slowness of the 16 features 0.017, 0.027, 0.041, 0.058, 0.076, 0.082, 0.106, 0.125, 0.138, 0.145, 0.199, 0.222, 0.249, 0.485, 0.888, 1.323 (all below white noise's 2; the 5 kept are 0.017 to 0.076); the 5 slow features sit mostly on PCA components 0, 1, 0, 0, 0; Spearman with frames before the end −0.01, 0.02, −0.13, 0.12, −0.03 (none tracks the clock); source sizes 135, 39, 76, 59, 51, 44, 25, 15, 26, 13 (Ward's nested cuts, so every failing route is in two or more axes); stability over 80% route subsamples median 0.91 (per axis 0.99, 0.97, 0.97, 0.94, 0.76, 0.97, 0.64, 0.88, 0.87, 0.37); Spearman of co-membership distance with route-mean distance 0.04 (Ward yardstick 0.59), with Ward's co-membership 0.18, so no collapse and a grouping unlike m15's; best-match Jaccard to m15's axes 0.10 to 0.77, of m15's axes to the source 0.12 to 0.77 (m15's 7-, 8-, 4- and 3-route axes at 0.12 to 0.32); pooled 135, 166, 39, 8, 76, 59, 12, 51, 116, 44; m23's axes matched in the pool at 0.95, 0.25, 1.00, 0.11, 1.00, 1.00, 0.47, 0.48, 0.05, 0.62 (its m15 axes of 7, 8 and 4 routes missing) | 0.300 (0.295 / 0.529 / 0.076); rank-averaged 0.186; failing-only chance 0.124; recall at 0.5 0.33; decoy hit rate 0.0; floor ratio 1.354 against m23's 2.107 (descriptive) | top-10: +0.148 [+0.027, +0.306], p 0.004 / −0.094 [−0.269, +0.048], p 0.817; rank-averaged: +0.070 [+0.020, +0.144] / −0.103 [−0.236, +0.013]; floor-ratio margin over m23 −0.753 [−1.529, +0.080] (descriptive) | 277 + 1 |
| j77 | 2026-12-10 | H21b | `j76_sfa.py --features 13`: j76 with one change, the summary uses the 13 slowest features instead of 5. Reason, from j76's label-free output: the slowness spectrum has no gap after feature 5 (0.076, then 0.082, 0.106, 0.125), so 5 was an arbitrary cut; its first clear gap is after feature 13 (0.249, then 0.485, 0.888, 1.323), and j76's 5 features sit mostly on PCA component 0, so the late level was close to a position on the two largest directions (the j74 pattern). The known risk is j45-j46's and j75's: whitened quiet directions carry noise. Label-free output before scoring: features 6 to 13 sit mostly on PCA components 3, 6, 5, 7, 4, 15, 10, 7 (no longer the first two); Spearman with frames before the end −0.13 to +0.13 for all 13 (none tracks the clock); source sizes 138, 36, 120, 18, 53, 41, 26, 19, 17, 43; stability over 80% route subsamples median 0.82 (per axis 0.96, 0.85, 0.91, 0.76, 0.70, 0.49, 0.86, 1.00, 0.71, 0.62), below j76's 0.91; Spearman of co-membership distance with route-mean distance −0.01 (Ward yardstick 0.59), with Ward's co-membership 0.15, so no collapse; best-match Jaccard to m15's axes 0.12 to 0.75, of m15's axes to the source 0.12 to 0.75 (m15's 7-, 8-, 4- and 3-route axes at 0.27, 0.44, 0.15, 0.12); to j76's source 0.34 to 0.96; pooled 138, 166, 36, 8, 18, 12, 53, 116, 41, 38, matched to j76's pool at 0.13 to 1.00; m23's axes matched in the pool at 0.95, 0.25, 1.00, 0.44, 1.00, 1.00, 0.49, 1.00, 0.03, 0.62 (its m15 axes of 7, 8 and 4 routes still missing) | 0.275 (0.227 / 0.529 / 0.068); rank-averaged 0.184; failing-only chance 0.125; recall at 0.5 0.33; decoy hit rate 0.0; floor ratio 1.425 against m23's 2.107 (descriptive) | top-10: +0.123 [+0.006, +0.287], p 0.017 / −0.120 [−0.302, +0.031], p 0.864; rank-averaged: +0.068 [+0.012, +0.156] / −0.104 [−0.239, +0.007]; floor-ratio margin over m23 −0.682 [−1.435, +0.066] (descriptive) | 277 + 2 |

**Stopped after j77 (2 of 5 tries; 277 + 2 = 279 methods tried).** No lead: neither row's rank-averaged difference
from m23 has its interval above zero (j76 −0.103 [−0.236, +0.013], j77 −0.104 [−0.239, +0.007], measured). The stop
rule holds. Both groupings are unlike m15's (co-membership Spearman with Ward's 0.18 and 0.15) and partly unlike each
other (j77's source matched to j76's at 0.34 to 0.96), yet they score almost the same (rank-averaged 0.186 and 0.184),
as j71-j73 and j74-j75 did. Both keep Wall at m23's 0.529, both lose PedestriansOnRoad (0.076 and 0.068 against
0.444), and neither source holds m15's 7-, 8- and 4-route axes, which m23 carries into its top 10. j76 raised
CustomObstacles to 0.295 (m23 0.210); j77 kept 0.227. The descriptive floor-ratio margins over m23 are −0.753
[−1.529, +0.080] and −0.682 [−1.435, +0.066], both negative at the point, neither interval excluding zero. The move
left untried (the drift summary, last frame minus first, which the script has as `--summary drift`) would pick a knob
after reading two scores that the label-free output does not separate. Nothing is frozen, there is no
`heldout-protocol.md`, and H27 was not read. Report: `results/h21/j76/report.md`.

### Exploratory, H21b pool, laptop j78+ (2026-12-10), self-tuning diffusion maps, rows written before any score

Laptop worker 20261210-221409-32571. One family, at most 5 tries (j78 to j82; a parallel worker uses j83 onward).
Exploratory, dev, H21b only; nothing here can enter the UniAD read, and H27 is not read here.
- **Family choice.** No row so far uses diffusion maps or a self-tuning kernel: `grep -i` for diffusion, self-tuning
  and local scale found nothing on 2026-12-10. The nearest rows cut a graph spectrally (m12 and m03's spectral variant,
  a k-nearest-neighbour graph; j45 a self-expression graph; j65 co-clustering) or detect communities (j67); none
  embeds the routes in diffusion coordinates and none adapts its kernel width to local density. The idea: Ward on
  Euclidean points (m15) uses one distance scale everywhere, so a small, tight group of failing routes next to a large,
  diffuse cloud is merged into the cloud before the cuts reach it. A self-tuning Gaussian kernel (Zelnik-Manor and
  Perona 2004; with Coifman and Lafon's 2006 diffusion maps, neither yet checked against the citation ledger) gives
  each route its own scale, so the random walk stays inside such a group and the diffusion distance puts it far from
  the cloud.
- **Recipe.** `src/discovery/j78_diffusion.py`: each route is its valid `driving_queries` L8 frames from
  `results/savio/f2d-h21b/pool/frames.npz`, one RMS scale and unwhitened PCA 16 fitted on every valid frame of all 593
  routes (`j09_hmm.scale_and_project`, as j71, j74 and j76). A route's point is the mean of all its valid frames (up
  to 50, m15's window). The window was fixed at m15's from rows already read, before any j78 output: m23 W20 and j76's
  last 10 frames both lost PedestriansOnRoad, so holding m15's window makes the try test the geometry, not the window.
  The kernel is built on the 174 failing routes only (Ward in m15 groups only failing routes): sigma_i = Euclidean
  distance to the k-th nearest failing route, k = 7 (Zelnik-Manor and Perona's value),
  W_ij = exp(−‖x_i − x_j‖² / (sigma_i sigma_j)), W_ii = 1. The walk P = D⁻¹W; its right eigenvectors phi_m come from the
  symmetric D^−1/2 W D^−1/2 with the stationary vector deflated, scaled to unit norm under the stationary distribution.
  Diffusion coordinates Psi_t = lambda_m^t phi_m for the 10 largest nontrivial eigenvalues (10 coordinates separate up
  to 11 groups, enough for the cuts that fill a 10-axis budget), diffusion time t = 1 (Euclidean distance on Psi_t is
  the diffusion distance at one step, truncated to 10 coordinates). Ward groups the failing routes on Psi_t with m15's
  cut schedule (`j76_sfa.ward_axes`: cuts 2, 3, 5, then more until 10 axes). Pooled source first, then whole-route L8
  (m23's order, as j59 to j76): each try is m23 with one change, its source. The mean of all valid frames, the
  failing-only kernel, k = 7, t = 1 and 10 coordinates were committed in `6a75b61` before any H21b output was seen.
  numpy and scipy only; no dependency added. Tests: `tests/test_j78_diffusion.py` (the scale is each route's 7th
  neighbour distance; the coordinates are the walk's right eigenvectors without the trivial one; two components split
  on the first coordinate; an 8-route group of sd 0.05 inside the edge of one of three diffuse clouds of 50, sd 1, is
  exactly one of the first 3 axes in 5 of 5 draws, while plain Ward on the same points never reaches Jaccard 0.6 with
  it; axes failing-only, distinct and deterministic).
- **Label-free checks** printed by the script before scoring: the local scales (quantiles), the walk's 15 leading
  nontrivial eigenvalues, the Spearman of diffusion distance with Euclidean distance between the points (near 1 means
  the geometry adds nothing), best-match Jaccard to plain Ward on the same points, axis sizes, stability (best-match
  Jaccard of the axes to those from 5 random 80% subsamples of the failing routes, kernel and walk refitted, PCA kept),
  and j65's co-membership checks against m15's points beside Ward's yardstick. `match.py` gives best-match Jaccard to
  m15's and m23's axes.
- **Pool and scoring** exactly as `results/h21/j76/commands.sh`: `sprint_score.py`, gaps CustomObstacles, Wall,
  PedestriansOnRoad, the six decoys, 2,000 replicates, manifest `results/h21/j18/manifest-pair-fixed.json` (pair
  without `-sNN`), rivals B3-behaviour (primary) and m23, B3-infraction reported, rank-averaged by `score_views.py`.
  Also reported, descriptive only: the floor-ratio margin over m23 (freeze-rule candidate B, by `floor.py`). Outputs
  `results/h21/j78/`. The tried count starts at 279 (another worker adds rows from j83 in parallel; the orchestrator
  reconciles the count).
- **Rules fixed now.** Lead = a row whose rank-averaged difference from m23 has its 95% pair-bootstrap interval above
  zero. A lead is frozen in a committed `results/h21/j78/heldout-protocol.md` and the section stops; this worker does
  not score H27. A try after j78 runs only if no earlier try is a lead, changes one thing, and takes its reason from
  label-free output or the scores already read; its row is committed before its score. Stop early when two tries sit
  at or below m23 with intervals including or below zero and no label-free sign of a different grouping. The per-unit
  median margin is not used to pick anything (`results/h21/median-reversal/report.md`).

| id | date | pool | mechanism | score (CustomObstacles / Wall / PedestriansOnRoad) | minus B3-behaviour / minus m23 [95%] | methods tried |
|---|---|---|---|---|---|---|
| j78 | 2026-12-10 | H21b | `j78_diffusion.py` defaults: L8 frames, one RMS scale, unwhitened PCA 16 on all frames; a route's point is the mean of all its valid frames; self-tuning kernel on the 174 failing routes, k = 7; walk P = D⁻¹W; diffusion coordinates for the 10 largest nontrivial eigenvalues at t = 1; Ward, m15's cut schedule; pooled source first, then whole-route L8. Label-free output before scoring: local scales from 1.51 to 7.80 (quartiles 2.64, 3.26, 4.22), a 5-fold range; nontrivial eigenvalues 0.953, 0.920, 0.848, 0.829, 0.703, 0.621, 0.573, 0.551, 0.466, 0.453, then 0.434 to 0.358 (no sharp gap; the 10th kept is 0.453); Spearman of diffusion distance with Euclidean distance between the points 0.75; source best-match Jaccard to plain Ward on the same points 0.44 to 0.82; source sizes 166, 8, 155, 11, 90, 38, 27, 74, 16, 23; stability over 80% subsamples of the failing routes median 0.89 (per axis 0.77, 0.70, 0.70, 0.89, 0.80, 0.91, 1.00, 1.00, 0.90, 0.65); Spearman of co-membership distance with route-mean distance 0.48 (Ward yardstick 0.59), with Ward's co-membership 0.55, so closer to m15 than j76 (0.18) but no collapse (below 0.9); best-match Jaccard to m15's axes 0.23 to 1.00, of m15's axes to the source 0.11 to 1.00: m15's 8-route axis is the source's second axis exactly (1.00), its 7-, 4- and 3-route axes at 0.18, 0.11 and 0.13, its 20-route axis at 0.55; pooled 166, 8, 8, 11, 12, 90, 116, 38, 38, 27; m23's axes matched in the pool at 0.91, 0.25, 1.00, 1.00, 1.00, 1.00, 0.55, 1.00, 0.11, 0.62 (its m15 axes of 7 and 4 routes missing, its m15 8-route axis present) | 0.286 (0.210 / 0.529 / 0.119); rank-averaged 0.203; failing-only chance 0.121; recall at 0.5 0.33; decoy hit rate 0.0; floor ratio 1.730 against m23's 2.107 (descriptive) | top-10: +0.134 [+0.023, +0.299], p 0.008 / −0.108 [−0.273, +0.041], p 0.862; rank-averaged: +0.088 [+0.005, +0.190] / −0.085 [−0.220, +0.007]; floor-ratio margin over m23 −0.377 [−1.114, +0.227] (descriptive) | 279 + 1 |
| j79 | 2026-12-10 | H21b | `j78_diffusion.py --k 3`: j78 with one change, each route's scale is the distance to its 3rd nearest failing route instead of its 7th; points, walk, 10 coordinates, t = 1, Ward schedule and pool as j78. Reason, from j78's label-free output: with k = 7 every member of a group smaller than 8 routes has a scale that reaches outside the group, so the kernel cannot isolate it; j78's source holds m15's 8-route axis exactly (1.00) but not its 7-, 4- and 3-route axes (0.18, 0.11, 0.13), as that size bound predicts. k = 3 lets a group of 4 or more be isolated. The known risk: scales from 3 neighbours are noisier. Label-free output before scoring: local scales from 0.55 to 5.05 (quartiles 1.88, 2.37, 3.16), a 9-fold range against j78's 5-fold; nontrivial eigenvalues 0.979, 0.977, 0.976, 0.971, 0.965, 0.946, 0.927, 0.884, 0.875, 0.820, then 0.804 to 0.701 (many near-isolated groups); Spearman of diffusion distance with Euclidean distance 0.49 (j78 0.75); source best-match Jaccard to plain Ward on the same points 0.09 to 0.72; source sizes 170, 4, 164, 6, 154, 6, 4, 146, 8, 135 (Ward on these coordinates peels small groups off one large group at each cut, like average linkage in j51 and j53); stability over 80% subsamples median 0.975 (per axis 1.00, 1.00, 1.00, 1.00, 0.94, 1.00, 0.05, 0.93, 1.00, 0.94; one 4-route axis unstable); Spearman of co-membership distance with route-mean distance 0.05 (Ward yardstick 0.59), with Ward's co-membership 0.26, so no collapse and further from m15 than j78 (0.55); best-match Jaccard to m15's axes 0.03 to 1.00, of m15's axes to the source 0.02 to 1.00: m15's 8-route axis is again exact (the source's 9th axis), its 7-, 4- and 3-route axes at 0.05, 0.03 and 0.02, so the new small groups are not m15's; to j78's source 0.05 to 1.00; pooled 170, 4, 8, 6, 12, 116, 6, 38, 4, 5; m23's axes matched in the pool at 0.94, 0.25, 1.00, 0.08, 1.00, 1.00, 0.49, 1.00, 0.03, 1.00 (its m15 axes of 7, 8 and 4 routes missing) | 0.269 (0.210 / 0.529 / 0.068); rank-averaged 0.198; failing-only chance 0.121; recall at 0.5 0.33; decoy hit rate 0.3; floor ratio 1.414 against m23's 2.107 (descriptive) | top-10: +0.117 [−0.022, +0.278], p 0.059 / −0.125 [−0.316, +0.000], p 0.977; rank-averaged: +0.083 [−0.004, +0.183] / −0.090 [−0.235, +0.004]; floor-ratio margin over m23 −0.694 [−1.579, +0.183] (descriptive) | 279 + 2 |

**Stopped after j79 (2 of 5 tries; 279 + 2 = 281 methods tried).** No lead: neither row's rank-averaged difference from
m23 has its interval above zero (j78 −0.085 [−0.220, +0.007], j79 −0.090 [−0.235, +0.004], measured). The stop rule
holds. The two kernels group the failing routes differently (co-membership Spearman with Ward's 0.55 and 0.26; j79's
source matched to j78's at 0.05 to 1.00), yet the rows score almost the same (rank-averaged 0.203 and 0.198), as
j71-j73, j74-j75 and j76-j77 did. Both keep CustomObstacles and Wall at m23's 0.210 and 0.529 and lose
PedestriansOnRoad (0.119 and 0.068 against 0.444). The self-tuning kernel does what it was built for, in the label-free
output: at k = 3 it isolates four new groups of 4 to 6 routes, but m15's 7-, 4- and 3-route groups match nothing in it
(best match 0.05, 0.03, 0.02), and neither pool holds m15's 7- and 4-route axes, which m23 carries into its top 10. The
descriptive floor-ratio margins over m23 are −0.377 [−1.114, +0.227] and −0.694 [−1.579, +0.183], both negative at the
point, neither interval excluding zero. The moves left (k between 3 and 7, a longer diffusion time, Coifman and
Lafon's density normalisation alpha = 1, a last-frames window) would each pick a knob after two near-identical scores
that the label-free output does not separate. Nothing is frozen, there is no `heldout-protocol.md`, and H27 was not
read. Report: `results/h21/j78/report.md`.

### Exploratory, H21b pool, laptop j83+ (2026-12-10), log-Euclidean SPD frame covariance, rows written before any score

Laptop worker 20261210-221431-14772. One family, at most 5 tries (j83 to j87; a parallel worker uses j78 onward).
Exploratory, dev, H21b only; nothing here can enter the UniAD read, and H27 is not read here.
- **Family choice.** No row so far groups routes by their frame covariance or uses log-Euclidean (Riemannian SPD)
  geometry: `grep -i` for covarian, log-Euclid, Riemann and SPD found only covariance used for whitening (j04),
  mixtures (j18) and SFA's difference covariance (j76) on 2026-12-10. Every window-mean or late-mean summary (m15,
  j76) keeps a route's first moment and throws away which activation components co-vary over its frames. Here a route
  is its frame covariance, a symmetric positive definite (SPD) matrix. The matrix logarithm maps SPD matrices to a flat
  (tangent) space in which Euclidean distance is the log-Euclidean distance, so Ward can group them.
- **Recipe.** `src/discovery/j83_spd.py`: each route is its valid `driving_queries` L8 frames from
  `results/savio/f2d-h21b/pool/frames.npz`, one RMS scale and unwhitened PCA 16 fitted on every valid frame of all 593
  routes (`j09_hmm.scale_and_project`, as j71, j74 and j76). Its covariance is taken over its **last 20 valid frames**
  (5 s; every route has at least 21) about that window's own mean, so the route's position (m15's input) does not
  enter and every covariance rests on the same number of frames. Sigma_r = Cov_r + eps I with **one eps for every
  route: 0.1 times the mean eigenvalue of the average route covariance over all 593 routes** (label-free). log(Sigma_r)
  = V diag(log lambda) V^T by `np.linalg.eigh`; the tangent coordinates are its upper triangle (136 entries) with
  off-diagonal entries times sqrt(2), so their Euclidean distance is the Frobenius distance of the logs. Ward groups
  the 174 failing routes' coordinates with m15's cut schedule (`cache_methods.axes_from_partitions`). Pooled source
  first, then whole-route L8 (m23's order, as j59 to j76): each try is m23 with one change, its source. Window 20,
  shrink 0.1 and Ward were committed in `f17afec` before any H21b output was seen. Tests: `tests/test_j83_spd.py`
  (the eigh logarithm equals `scipy.linalg.logm` and the tangent distance equals the Frobenius distance of the logs;
  the covariance uses the last window about its own mean and eps is shared; 8 of 60 zero-mean routes with components 0
  and 1 correlated at 0.9, same mean and variances as the white routes, give an axis among the first 4 holding all 8
  and at most 2 others, in 5 of 5 draws; axes failing-only, deterministic and distinct).
- **Label-free checks** printed by the script before scoring: eps, the share of route eigenvalues below eps, the
  median condition number of Sigma_r, the share of the failing routes' tangent variance on the identity direction
  (overall log-scale) and on off-diagonal entries, the Spearman of log-Euclidean distance with the distance between
  m15's points, axis sizes, stability (best-match Jaccard to the axes from 5 random 80% subsamples of all routes, eps
  refitted, PCA kept, on the kept failing routes) and j65's co-membership checks against m15's points beside Ward's
  yardstick. `match.py` gives best-match Jaccard to m15's and m23's axes.
- **Pool and scoring** exactly as `results/h21/j76/commands.sh`: `sprint_score.py`, gaps CustomObstacles, Wall,
  PedestriansOnRoad, the six decoys, 2,000 replicates, manifest `results/h21/j18/manifest-pair-fixed.json` (pair
  without `-sNN`), rivals B3-behaviour (primary) and m23, B3-infraction reported, rank-averaged by `score_views.py`.
  Also reported, descriptive only: the floor-ratio margin over m23 (freeze-rule candidate B, by `floor.py`). Outputs
  `results/h21/j83/`. The tried count starts at 281 (reconciled after j78-j79).
- **Rules fixed now.** Lead = a row whose rank-averaged difference from m23 has its 95% pair-bootstrap interval above
  zero. A lead is frozen in a committed `results/h21/j83/heldout-protocol.md` and the section stops; this worker does
  not score H27. A try after j83 runs only if no earlier try is a lead, changes one thing, and takes its reason from
  label-free output or the scores already read; its row is committed before its score. Stop early when two tries sit
  at or below m23 with intervals including or below zero and no label-free sign of a different grouping. The per-unit
  median margin is not used to pick anything (`results/h21/median-reversal/report.md`).

| id | date | pool | mechanism | score (CustomObstacles / Wall / PedestriansOnRoad) | minus B3-behaviour / minus m23 [95%] | methods tried |
|---|---|---|---|---|---|---|
| j83 | 2026-12-10 | H21b | `j83_spd.py` defaults: L8 frames, one RMS scale, unwhitened PCA 16 on all frames; each route's covariance over its last 20 valid frames about their mean, plus eps I with eps = 0.1 times the mean eigenvalue of the average route covariance; matrix log by eigh, upper triangle with off-diagonals times sqrt(2); Ward on the failing routes, m15's cut schedule; pooled source first, then whole-route L8. Label-free output before scoring: eps 0.123; 66.8% of route covariance eigenvalues sit below eps (so eps floors two thirds of each route's spectrum and the log mostly reads its top few directions); median condition number of Sigma_r 122.6; of the failing routes' tangent variance 0.08 lies on the identity direction (overall scale) and 0.79 on off-diagonal entries (co-variation between components; 120 of the 136 coordinates); Spearman of log-Euclidean distance with the distance between m15's points 0.086; source sizes 115, 59, 71, 44, 45, 38, 26, 21, 29, 15 (Ward's nested cuts, so every failing route is in two or more axes); stability over 80% route subsamples median 1.00 (per axis 1.00, 1.00, 0.97, 0.94, 0.95, 0.97, 1.00, 0.94, 0.95, 0.60); Spearman of co-membership distance with route-mean distance 0.13 (Ward yardstick 0.59), with Ward's co-membership 0.16, so no collapse and a grouping unlike m15's; best-match Jaccard to m15's axes 0.17 to 0.71, of m15's axes to the source 0.10 to 0.71 (m15's 7-, 8-, 4- and 3-route axes at 0.24, 0.18, 0.14, 0.10); pooled 115, 166, 59, 8, 71, 44, 12, 45, 116, 38; m23's axes matched in the pool at 0.95, 0.25, 1.00, 0.18, 1.00, 1.00, 0.34, 0.49, 0.09, 0.62 (its m15 axes of 7, 8 and 4 routes missing) | 0.281 (0.210 / 0.529 / 0.104); rank-averaged 0.183; failing-only chance 0.123; recall at 0.5 0.33; decoy hit rate 0.0; floor ratio 1.432 against m23's 2.107 (descriptive) | top-10: +0.129 [+0.004, +0.294], p 0.018 / −0.113 [−0.290, +0.013], p 0.939; rank-averaged: +0.067 [+0.012, +0.141] / −0.105 [−0.229, −0.005]; floor-ratio margin over m23 −0.675 [−1.418, +0.118] (descriptive) | 281 + 1 |
| j84 | 2026-12-10 | H21b | `j83_spd.py --shrink 0.01`: j83 with one change, eps a tenth of j83's. Reason, from j83's label-free output: eps floored 66.8% of the route covariance eigenvalues, so the log mostly read each route's top few directions (the j74 and j76 pattern). Label-free output: eps 0.012; 39.2% of eigenvalues below eps; median condition number 1177.5; tangent variance share 0.11 on the identity direction and 0.77 off the diagonal; Spearman of log-Euclidean distance with m15's point distance 0.216; source sizes 114, 60, 73, 41, 47, 40, 26, 20, 29, 12; stability over 80% subsamples median 0.90; co-membership Spearman with Ward's 0.18; m15's 7-, 8-, 4- and 3-route axes matched at 0.24, 0.20, 0.14, 0.10; **source matched to j83's at 0.80 to 1.00 and pool to j83's pool at 0.93 to 1.00**, so the grouping is j83's and eps does not drive it | not scored: its score would re-read j83's grouping. Label-free only, so it does not add to the count | not scored | 281 + 1 |
| j85 | 2026-12-10 | H21b | `j83_spd.py --window 0`: j83 with one change, each covariance over all the route's valid frames (21 to 50) instead of its last 20; eps rule, shrink 0.1, log map, Ward and pool as j83. Reason, from a label-free check of j83's covariances (`results/h21/j83/diag.py`, activations and pass/fail only): on the 160 failing routes with at least 40 valid frames, a covariance from frames −40 to −21 and one from −20 to −1 give pairwise log-Euclidean distances with Spearman 0.35 only; a route's early-to-late distance is a median 0.78 of the median distance between routes (10% to 90%: 0.41 to 1.07), and Ward axes from the two windows match at 0.22 to 0.80. So 20 frames in 16 dimensions read the 5 s window as much as the route. 95.6% of routes have all 50 valid frames (minimum 21), and over all valid frames the frame count has Spearman −0.17 with log det and −0.02 with the first principal direction of the tangent points, so the whole run adds frames with little length confound. Label-free output before scoring: eps 0.196; 60.2% of eigenvalues below eps; median condition number 82.2; tangent variance share 0.13 on the identity direction and 0.73 off the diagonal; Spearman of log-Euclidean distance with m15's point distance 0.233; source sizes 113, 61, 68, 45, 35, 35, 33, 10, 47, 14; stability over 80% subsamples median 0.84 (per axis 0.99, 0.98, 0.92, 0.82, 0.60, 0.86, 0.88, 0.78, 0.80, 0.47); Spearman of co-membership distance with route-mean distance 0.13 (Ward yardstick 0.59), with Ward's co-membership 0.13, so no collapse; best-match Jaccard to m15's axes 0.07 to 0.64, of m15's axes to the source 0.09 to 0.64 (m15's 7-, 8-, 4- and 3-route axes at 0.20, 0.23, 0.11, 0.09); source matched to j83's at 0.17 to 0.97 (a partly different grouping); pooled 113, 166, 61, 8, 68, 45, 12, 35, 116, 35, matched to j83's pool at 0.60 to 1.00; m23's axes matched in the pool at 0.95, 0.25, 1.00, 0.23, 1.00, 1.00, 0.33, 0.50, 0.11, 0.62 (its m15 axes of 7, 8 and 4 routes still missing) | 0.291 (0.215 / 0.529 / 0.128); rank-averaged 0.189; failing-only chance 0.123; recall at 0.5 0.33; decoy hit rate 0.0; floor ratio 1.340 against m23's 2.107 (descriptive) | top-10: +0.139 [+0.007, +0.307], p 0.015 / −0.104 [−0.269, +0.020], p 0.917; rank-averaged: +0.074 [+0.013, +0.148] / −0.099 [−0.224, −0.001]; floor-ratio margin over m23 −0.767 [−1.483, +0.055] (descriptive) | 281 + 2 |

**Stopped after j85 (2 scored tries and 1 label-free only, of 5; 281 + 2 = 283 methods tried).** No lead: both scored
rows' rank-averaged differences from m23 have intervals wholly below zero (j83 −0.105 [−0.229, −0.005], j85 −0.099
[−0.224, −0.001], measured). The stop rule holds. Both groupings are unlike m15's (co-membership Spearman with Ward's
0.16 and 0.13; log-Euclidean distance against m15's point distance 0.09 and 0.23) and partly unlike each other (j85's
source matched to j83's at 0.17 to 0.97), yet they score almost the same (rank-averaged 0.183 and 0.189), as j71-j73,
j74-j75 and j76-j77 did. Both keep Wall at m23's 0.529 and CustomObstacles near its 0.210 (0.210, 0.215), both lose
PedestriansOnRoad (0.104 and 0.128 against 0.444), and neither source holds m15's 7-, 8- and 4-route axes, which m23
carries into its top 10. j84 (eps a tenth of j83's) was run label-free only: its grouping is j83's (0.80 to 1.00), so
it was not scored and is not counted. The descriptive floor-ratio margins over m23 are −0.675 [−1.418, +0.118] and
−0.767 [−1.483, +0.055], negative at the point, neither interval excluding zero. The moves left (correlation instead
of covariance, a whitened basis, another eps or PCA width) would each pick a knob after reading two scores that the
label-free output does not separate. Nothing is frozen, there is no `heldout-protocol.md`, and H27 was not read.
Report: `results/h21/j83/report.md`.

### Exploratory, H21b pool, laptop j86+ (2026-12-11), Grassmannian frame subspaces, rows written before any score

Laptop worker 20261211-025845-23357. One family, at most 5 tries (j86 to j90; a parallel worker uses j91 onward).
Exploratory, dev, H21b only; nothing here can enter the UniAD read, and H27 is not read here.
- **Family choice.** No scored row groups routes by the subspace their frames span: `grep -i` for Grassmann,
  principal angle, projector and subspace found j45-j47's sparse subspace clustering (route means lying on shared
  low-dimensional subspaces, not each route's own frames), j58's label-free check (a projector onto each route's 8 DMD
  motion directions, never scored) and j83-j85's covariances on 2026-12-11. A window mean (m15) keeps where a route
  sits; a covariance (j83) keeps how much it moves along each direction, and 60-67% of its eigenvalues sat below eps.
  Here a route is only which directions it moves along: its top-q frame subspace, a point on the Grassmannian
  Gr(q, 16). The projector P = U Uᵀ does not depend on the basis, and Euclidean distance between its upper triangles
  (off-diagonals times sqrt(2)) is ‖P_i − P_j‖_F = sqrt(2) · d_proj, d_proj the root sum of squared sines of the
  principal angles. So it ignores frame order, route length, the route's mean and its overall variance scale.
- **Recipe.** `src/discovery/j86_grassmann.py`: each route is its valid `driving_queries` L8 frames from
  `results/savio/f2d-h21b/pool/frames.npz`, one RMS scale and unwhitened PCA 16 fitted on every valid frame of all 593
  routes (`j09_hmm.scale_and_project`, as j76, j78 and j83). Each failing route's **valid frames (all of them, 21 to
  50)** are centred about their own mean; U_r is the top **q = 3** right singular vectors (`np.linalg.svd`). The
  coordinates are the 136 upper-triangle entries of U_r U_rᵀ, off-diagonals times sqrt(2) (`j83_spd.tangent`). Ward
  groups the 174 failing routes' coordinates with m15's cut schedule (`j76_sfa.ward_axes`). Pooled source first, then
  whole-route L8 (m23's order, as j59 to j83): each try is m23 with one change, its source. q = 3 and all valid frames
  were committed in `d9969e5` before any H21b output was seen. numpy and scipy only; no dependency added. Tests:
  `tests/test_j86_grassmann.py` (coordinate distance equals ‖P_i − P_j‖_F and sqrt(2) times the root sum of squared
  sines of `scipy.linalg.subspace_angles`; the point ignores frame order, offset and scale; 8 of 60 routes whose
  frames share one 3-dimensional subspace in 8 dimensions, every route centred to zero mean and scaled to the same
  total variance, are exactly an axis among the first 2 in 5 of 5 draws (29 of 30 draws checked once, measured; the
  other draw adds one route); axes failing-only, deterministic and distinct).
- **Label-free checks** printed by the script before scoring: each route's variance share in its top q directions; the
  ratio of its q-th to (q+1)-th squared singular value (near 1: an ill-defined subspace); the eigenvalues of the failing
  routes' mean projector (near 1 for q directions: every route spans the same subspace) and the PCA component carrying
  each; quantiles of d_proj (0 to sqrt(3)); the Spearman of projector distance with m15's point distance, with j83's
  log-Euclidean distance (last 20 frames) and with j85's (all frames); a half split (each failing route's first and
  second half of frames: median distance between its two halves over the median distance between routes, and the
  Spearman of the halves' pairwise distances); axis sizes; stability over 5 random 80% subsamples of all routes (PCA
  kept; each route's point does not depend on the others, so this tests Ward's sensitivity to which routes are present)
  and over 5 draws keeping a random 80% of each route's frames (frame noise); j65's co-membership checks against m15's
  points beside Ward's yardstick. `match.py` gives best-match Jaccard to m15's and m23's axes.
- **Pool and scoring** exactly as `results/h21/j83/commands.sh`: `sprint_score.py`, gaps CustomObstacles, Wall,
  PedestriansOnRoad, the six decoys, 2,000 replicates, manifest `results/h21/j18/manifest-pair-fixed.json` (pair
  without `-sNN`), rivals B3-behaviour (primary) and m23, B3-infraction reported, rank-averaged by `score_views.py`.
  Also reported, descriptive only: the floor-ratio margin over m23 (freeze-rule candidate B, by `floor.py`). Outputs
  `results/h21/j86/`. The tried count starts at 283 (another worker adds rows from j91 in parallel; the orchestrator
  reconciles the count).
- **Rules fixed now.** Lead = a row whose rank-averaged difference from m23 has its 95% pair-bootstrap interval above
  zero. A lead is frozen in a committed `results/h21/j86/heldout-protocol.md` and the section stops; this worker does
  not score H27. A try after j86 runs only if no earlier try is a lead, changes one thing, and takes its reason from
  label-free output or the scores already read; its row is committed before its score. Stop early when two tries sit
  at or below m23 with intervals including or below zero and no label-free sign of a different grouping. The per-unit
  median margin is not used to pick anything (`results/h21/median-reversal/report.md`).

| id | date | pool | mechanism | score (CustomObstacles / Wall / PedestriansOnRoad) | minus B3-behaviour / minus m23 [95%] | methods tried |
|---|---|---|---|---|---|---|
| j86 | 2026-12-11 | H21b | `j86_grassmann.py` defaults: L8 frames, one RMS scale, unwhitened PCA 16 on all frames; each failing route's top-3 right singular vectors of all its valid frames about their mean; projector upper triangle with off-diagonals times sqrt(2); Ward, m15's cut schedule; pooled source first, then whole-route L8. Label-free output before scoring: top-3 variance share per route 0.82, 0.86, 0.89, 0.93, 0.97 (10%, 25%, 50%, 75%, 90%); ratio of the 3rd to the 4th squared singular value 1.23, 1.49, 1.92, 2.63, 3.40, and 6.3% of routes below 1.2 (ill-defined third direction); mean projector eigenvalues 0.67, 0.47, 0.41, 0.30, 0.23, 0.19 (the subspaces are spread, not shared), its top 3 directions mostly on PCA components 0, 1, 1; d_proj 1.10, 1.25, 1.40, 1.52, 1.60 (of at most 1.73); Spearman of projector distance with m15's point distance 0.39, with j83's log-Euclidean distance 0.47, with j85's 0.74 (so the geometry is closest to j85's); half split: the median distance between a route's two halves is 0.89 of the median distance between routes, and the two halves' pairwise distances have Spearman 0.42, so a route's subspace is only partly its own (j83's 20-frame time split gave 0.35); source sizes 117, 57, 59, 58, 41, 39, 19, 16, 28, 11 (Ward's nested cuts, so every failing route is in two or more axes); stability over 80% route subsamples median 0.92 (per axis 0.99, 0.98, 0.96, 0.94, 0.97, 0.64, 0.57, 1.00, 0.47, 0.42), over 80% frame subsamples median 0.84 (per axis 0.96, 0.92, 0.88, 0.88, 0.79, 0.72, 0.90, 0.82, 0.50, 0.21); Spearman of co-membership distance with route-mean distance −0.09 (Ward yardstick 0.59), with Ward's co-membership −0.02, so no collapse and a grouping unlike m15's; best-match Jaccard to m15's axes 0.09 to 0.66, of m15's axes to the source 0.05 to 0.66 (m15's 7-, 8-, 4- and 3-route axes at 0.12, 0.14, 0.07, 0.05; its 20-route axis at 0.50); pooled 117, 166, 57, 8, 59, 58, 12, 41, 116, 39; m23's axes matched in the pool at 0.95, 0.25, 1.00, 0.14, 1.00, 1.00, 0.35, 0.53, 0.07, 0.62 (its m15 axes of 7, 8 and 4 routes missing) | 0.285 (0.229 / 0.529 / 0.097); rank-averaged 0.187; failing-only chance 0.123; recall at 0.5 0.33; decoy hit rate 0.0; floor ratio 1.307 against m23's 2.107 (descriptive) | top-10: +0.133 [+0.015, +0.297], p 0.011 / −0.110 [−0.284, +0.025], p 0.889; rank-averaged: +0.071 [+0.013, +0.141] / −0.101 [−0.233, −0.0003]; floor-ratio margin over m23 −0.800 [−1.527, +0.030] (descriptive) | 283 + 1 |
| j87 | 2026-12-11 | H21b | `j86_grassmann.py --window 20`: j86 with one change, each failing route's subspace is taken over its last 20 valid frames (5 s; every route has at least 21) instead of all of them; q = 3, projector coordinates, Ward and pool as j86. Reason, from j86's label-free output and a label-free check after it (`results/h21/j86/diag.py`, activations and pass/fail only): the first and second halves of a route's frames span subspaces whose distance is 0.89 of the median distance between routes (half-split Spearman 0.42), so the whole-run subspace mixes phases of the run; the check found no q or basis that makes the subspace more a property of the route (half-split Spearman 0.29 at q = 1, 0.41 to 0.44 at q = 2 to 6, 0.35 at q = 3 after whitening on all frames), so q and the basis stay. The last 20 frames are the phase that ends in the failure, and every route then rests on the same number of frames. The known risk is j83's: 20 frames in 16 dimensions are noisy, and j83 to j85 changed the window without changing the score. Label-free output before scoring: top-3 variance share 0.88, 0.90, 0.93, 0.96, 0.97; ratio of the 3rd to the 4th squared singular value median 1.93, 5.7% of routes below 1.2; mean projector eigenvalues 0.58, 0.47, 0.34, 0.33, 0.25, 0.19, its top 3 directions mostly on PCA components 2, 0, 1; d_proj 1.18, 1.32, 1.45, 1.55, 1.61; Spearman of projector distance with m15's point distance 0.27, with j83's log-Euclidean distance 0.61, with j85's 0.58; half split inside the 20-frame window (10 frames against 10, so not comparable with j86's) 0.92 of the median distance between routes, Spearman 0.34; source sizes 116, 58, 73, 43, 47, 32, 26, 26, 29, 14; stability over 80% route subsamples median 0.92 (per axis 0.98, 0.96, 0.97, 0.90, 0.95, 0.84, 0.88, 1.00, 0.58, 0.39), over 80% frame subsamples median 0.86; Spearman of co-membership distance with route-mean distance 0.13 (Ward yardstick 0.59), with Ward's co-membership 0.17, so no collapse; best-match Jaccard to m15's axes 0.21 to 0.66, of m15's axes to the source 0.14 to 0.66 (m15's 7-, 8-, 4- and 3-route axes at 0.17, 0.29, 0.14, 0.21); source matched to j86's at 0.24 to 0.94 (its first two axes at 0.94 and 0.89, the rest 0.24 to 0.75: a partly different grouping); pooled 116, 166, 58, 8, 73, 43, 12, 47, 116, 32, matched to j86's pool at 0.42 to 1.00; m23's axes matched in the pool at 0.95, 0.25, 1.00, 0.19, 1.00, 1.00, 0.34, 0.50, 0.09, 0.62 (its m15 axes of 7, 8 and 4 routes still missing) | 0.282 (0.210 / 0.529 / 0.106); rank-averaged 0.182; failing-only chance 0.121; recall at 0.5 0.33; decoy hit rate 0.0; floor ratio 1.399 against m23's 2.107 (descriptive) | top-10: +0.130 [+0.006, +0.294], p 0.015 / −0.113 [−0.289, +0.012], p 0.940; rank-averaged: +0.066 [+0.012, +0.139] / −0.106 [−0.229, −0.007]; floor-ratio margin over m23 −0.708 [−1.450, +0.078] (descriptive) | 283 + 2 |

**Stopped after j87 (2 of 5 tries; 283 + 2 = 285 methods tried).** No lead: both rows' rank-averaged differences
from m23 have intervals wholly below zero (j86 −0.101 [−0.233, −0.0003], j87 −0.106 [−0.229, −0.007], measured). The
stop rule holds. Both groupings are unlike m15's (co-membership Spearman with Ward's −0.02 and 0.17; projector
distance against m15's point distance 0.39 and 0.27) and partly unlike each other (j87's source matched to j86's at
0.24 to 0.94), yet they score almost the same (rank-averaged 0.187 and 0.182), as j71-j73, j74-j75, j76-j77, j78-j79
and j83-j85 did. Both keep Wall at m23's 0.529 and CustomObstacles near its 0.210 (0.229, 0.210), both lose
PedestriansOnRoad (0.097 and 0.106 against 0.444), and neither source holds m15's 7-, 8- and 4-route axes, which m23
carries into its top 10. The label-free output gives no sign of a different grouping left to try: a route's
subspace is only partly its own (its two halves sit 0.89 of the between-route distance apart), and no q from 1 to 6
and no whitened basis makes it more so (`results/h21/j86/diag-q.txt`). The descriptive floor-ratio margins over m23
are −0.800 [−1.527, +0.030] and −0.708 [−1.450, +0.078], negative at the point, neither interval excluding zero. The
moves left (another q, a whitened basis, a point on the Grassmannian joined with m15's point) would each pick a knob
after reading two scores that the label-free output does not separate. Nothing is frozen, there is no
`heldout-protocol.md`, and H27 was not read. Report: `results/h21/j86/report.md`.

### Exploratory, H21b pool, laptop j91+ (2026-12-11), affinity propagation exemplar clustering, rows written before any score

Laptop worker 20261211-025855-2236. One family, at most 5 tries (j91 to j95; a parallel worker used j86–j87; count reconciled below to start at 285). Exploratory, dev, H21b only; nothing here can enter the UniAD read, and H27 is not
read here.
- **Family choice.** Every family from j40 to j85 changed the representation and kept Ward's tree (or its cut
  schedule). Affinity propagation (Frey and Dueck 2007, not yet checked against the citation ledger) has no tree:
  responsibility and availability messages pass between every pair of failing routes until a set of exemplars, each a
  real failing route, is stable, and every other route joins its most similar exemplar. One number, the preference
  (each route's self-similarity), sets how many exemplars there are. `grep -i` for affinity propagation, exemplar and
  Frey found only j71's mention of it as an unused fallback on 2026-12-11.
- **Recipe.** `src/discovery/j91_affinity.py`. The input is m15's exact Ward input, by m15's own code path
  (`cache_methods`, method m03): the 50-frame window mean of `driving_queries` L8 in
  `results/savio/f2d-h21b/pool/cache-w50.npz`, standardised, PCA 32 fitted on all 593 routes, scores standardised. So
  the only change from m15 is the grouping, and each try is m23 with one change, its source. Similarity
  S_ij = −‖x_i − x_j‖² among the 174 failing routes. The preference runs through the quantiles 0.01, 0.05, 0.15, 0.30,
  0.50, 0.70, 0.85 of the off-diagonal S, coarse to fine; damping 0.9, at most 1,000 iterations, `random_state` 0
  (sklearn `AffinityPropagation`, precomputed similarity; no dependency added). A level that does not converge is
  skipped and reported. Within a level groups go largest first; a group already listed, or one holding every failing
  route, adds no axis; the first 10 are kept. Pooled source first, then whole-route L8 (m23's order, as j59 to j85).
  **One deviation from the brief:** a level counts as converged when its exemplars hold for 100 iterations, not 30. On
  the planted test, damping 0.9 with 30 quiet iterations stopped on a plateau of lower net similarity (Frey and
  Dueck's objective) and merged a 5-route group into a cloud about 9.4 units away in 10, 7 and 3 of 10 draws at
  quantiles 0.01, 0.30 and 0.50; 100 and 200 reached the same higher net similarity and kept the group in 10 of 10. The input, the quantiles, damping and
  100 were committed in `0392134` before any H21b output was seen. Tests: `tests/test_j91_affinity.py` (5 pass: a
  tight 5-route group, sd 0.05, beside two clouds of 60, sd 1, is exactly one of the first 3 axes with its own exemplar
  in 5 of 5 draws; 30 quiet iterations at damping 0.9 stop on a worse plateau; net similarity is each route's
  similarity to its exemplar plus the preferences; preferences run coarse to fine and non-converged levels are
  skipped; axes failing-only, deterministic and distinct).
- **Label-free checks** printed by the script before scoring: per level the preference, convergence, iterations,
  exemplar count, net similarity and group sizes; axis sizes; stability (best-match Jaccard to the axes from 5 random
  80% subsamples of the failing routes, preferences refitted); best-match Jaccard both ways to m15's axes (Ward on the
  same points; reproduces `m15-source.json` exactly, checked by `match.py`); j65's co-membership checks against m15's
  points beside Ward's yardstick. `match.py` gives best-match Jaccard to m23's axes.
- **Pool and scoring** exactly as `results/h21/j78/commands.sh`: `sprint_score.py`, gaps CustomObstacles, Wall,
  PedestriansOnRoad, the six decoys, 2,000 replicates, manifest `results/h21/j18/manifest-pair-fixed.json` (pair
  without `-sNN`), rivals B3-behaviour (primary) and m23, B3-infraction reported, rank-averaged by `score_views.py`.
  Also reported, descriptive only: the floor-ratio margin over m23 (freeze-rule candidate B, by `floor.py`). Outputs
  `results/h21/j91/`. The tried count starts at 285 (reconciled after parallel j86–j87).
- **Rules fixed now.** Lead = a row whose rank-averaged difference from m23 has its 95% pair-bootstrap interval above
  zero. A lead is frozen in a committed `results/h21/j91/heldout-protocol.md` and the section stops; this worker does
  not score H27. A try after j91 runs only if no earlier try is a lead, changes one thing, and takes its reason from
  label-free output or the scores already read; its row is committed before its score. Stop early when two tries sit
  at or below m23 with intervals including or below zero and no label-free sign of a different grouping. The per-unit
  median margin is not used to pick anything (`results/h21/median-reversal/report.md`).

| id | date | pool | mechanism | score (CustomObstacles / Wall / PedestriansOnRoad) | minus B3-behaviour / minus m23 [95%] | methods tried |
|---|---|---|---|---|---|---|
| j91 | 2026-12-11 | H21b | `j91_affinity.py` defaults: m15's points (L8 50-frame window mean, standardised, PCA 32, scores standardised); affinity propagation on the 174 failing routes, S = −squared distance, preference at quantiles 0.01 to 0.85 of the off-diagonal S, damping 0.9, convergence after 100 quiet iterations; groups coarse to fine, largest first, distinct, first 10; pooled source first, then whole-route L8. Label-free output before scoring: every level converged (172 to 428 iterations); preferences −241.1, −193.9, −139.9, −104.4, −77.9, −55.7, −43.6 give 14, 17, 22, 27, 33, 37 and 43 exemplars, so **the coarsest level already has 14 groups and fills the whole 10-axis source** (the sweep never reaches a 2-, 3- or 5-group level like Ward's first cuts, and levels 2 to 7 add nothing); source sizes 63, 33, 19, 11, 10, 8, 8, 4, 4, 3, one flat partition (no route in two axes; 11 failing routes, the level's groups of 3, 3, 3 and 2, in none); stability over 80% subsamples median 0.70 (per axis 0.67, 0.73, 0.15, 0.31, 0.89, 0.20, 1.00, 1.00, 0.04, 0.20); Spearman of co-membership distance with route-mean distance 0.08 (covered pairs 0.33; Ward yardstick 0.59), with Ward's (m15's) co-membership 0.23, so no collapse; best-match Jaccard to m15's axes 0.09 to 1.00; m15's axes in the source: 167 → 0.38, 7 → 0.57, 159 → 0.40, 8 → 1.00, 139 → 0.45, 20 → 0.50, 4 → 1.00, 3 → 0.00, 120 → 0.46, 19 → 0.21, so **m15's 8- and 4-route groups are exactly the source's 7th and 8th axes**; pooled 63, 166, 33, 8, 19, 11, 12, 10, 116, 8 (source axes 1 to 6 and whole-route L8 axes 1, 2, 4, 5), so those two exact groups do not reach the pool; m23's axes matched in the pool at 0.95, 0.25, 1.00, 0.07, 1.00, 1.00, 0.50, 0.29, 0.03, 0.62 (its m15 axes of 7, 8 and 4 routes missing). With 30 or 200 quiet iterations the source is identical (`j91-convergence-check.txt`) | 0.279 (0.230 / 0.529 / 0.077); rank-averaged 0.207; failing-only chance 0.126; recall at 0.5 0.33; decoy hit rate 0.0; floor ratio 1.348 against m23's 2.107 (descriptive) | top-10: +0.126 [+0.001, +0.287], p 0.022 / −0.116 [−0.296, +0.037], p 0.807; rank-averaged: +0.092 [+0.022, +0.170] / −0.081 [−0.235, +0.044]; floor-ratio margin over m23 −0.759 [−1.555, +0.234] (descriptive) | 285 + 1 |
| j92 | 2026-12-11 | H21b | `j91_affinity.py --min-multiples 2.0 1.9 1.8 1.7 1.6 1.5 1.4 1.3 1.2 1.1 1.0`: j91 with one change, the preference schedule. Before j91's quantile levels come 11 levels at 2.0 down to 1.0 times the smallest off-diagonal S (one grid, fixed before this output; a level with one exemplar adds no axis); points, damping, convergence, ordering and pool as j91. Reason, from j91's label-free output and a label-free scout after its score (`j92-scout.txt`): the recipe meant to run coarse to fine, but even the 0.01 quantile gave 14 exemplars, so all 10 axes came from one flat level and 6 of 7 levels added nothing; on the same points, 1.0 to 1.7 times min S gives 8 down to 2 exemplars and 1.8 times or less gives 1. Label-free output before scoring: every level converged (138 to 428 iterations); 2.0 to 1.8 times min S give 1 exemplar, 1.7 and 1.6 give 2 (118, 56), 1.5 gives 4 (109, 53, 8, 4), 1.4 gives 5 (+3), 1.3 and 1.2 give 6 (95, 51, 13, 8, 4, 3), 1.1 gives 7, 1.0 gives 8, then j91's 14 to 43; **the tight 8-, 4- and 3-route groups stay separate exemplars from 4 groups on**, while the large groups regroup at each level; source sizes 118, 56, 109, 53, 8, 4, 107, 52, 3, 95, all from levels 1.7 to 1.3 (every failing route in two or more axes); stability over 80% subsamples median 0.85 (per axis 0.83, 0.73, 0.85, 0.78, 1.00, 1.00, 0.84, 0.76, 1.00, 0.86; j91 0.70); Spearman of co-membership distance with route-mean distance 0.12 (Ward yardstick 0.59), with Ward's (m15's) co-membership 0.16, so no collapse; best-match Jaccard to m15's axes 0.33 to 1.00; m15's axes in the source: 167 → 0.65, 7 → 0.57, 159 → 0.67, 8 → 1.00, 139 → 0.68, 20 → 0.22, 4 → 1.00, 3 → 1.00, 120 → 0.59, 19 → 0.16; source to j91's source 0.00 to 1.00; pooled 118, 166, 56, 8, 12, 8, 116, 4, 38, 5; **m23's axes matched in the pool at 0.95, 0.57, 1.00, 1.00, 1.00, 1.00, 0.49, 1.00, 1.00, 1.00**, so the pool is m23 with m15's 7- and 20-route axes replaced by AP's 118- and 56-route coarse groups (pool to j91's pool 0.03 to 1.00). Because 8 of its 10 axes are m23's, this try mostly re-reads m23; it asks whether AP's coarse split can stand in for m15's 7- and 20-route axes | 0.395 (0.210 / 0.529 / 0.444), m23's top-10 exactly; rank-averaged 0.246; failing-only chance 0.120; recall at 0.5 0.33; decoy hit rate 0.0; floor ratio 1.692 against m23's 2.107 (descriptive) | top-10: +0.242 [+0.043, +0.451], p 0.004 / +0.000 [−0.012, +0.014], p 0.638; rank-averaged: +0.131 [+0.036, +0.232] / −0.042 [−0.148, +0.026]; floor-ratio margin over m23 −0.415 [−0.881, +0.080] (descriptive) | 285 + 2 |

**Stopped after j92 (2 of 5 tries; 285 + 2 = 287 methods tried, reconciled after parallel j86–j87).** No lead: neither row's rank-averaged difference from
m23 has its interval above zero (j91 −0.081 [−0.235, +0.044], j92 −0.042 [−0.148, +0.026], measured). The stop rule
holds. j91, a flat 14-exemplar partition, kept CustomObstacles (0.230) and Wall but lost PedestriansOnRoad (0.077
against 0.444), like j71 to j85; its pool lacked m15's 7-, 8- and 4-route axes, though its source held the 8- and 4-route
groups exactly at positions 7 and 8. j92 ran the sweep truly coarse to fine: affinity propagation keeps the tight 8-, 4-
and 3-route groups as separate exemplars from 4 groups on, so they enter the pool, and j92's top-10 equals m23's on all
three units (0.395; difference +0.000 [−0.012, +0.014]). Its rank-averaged score is still lower, all on
PedestriansOnRoad (per unit, rank-averaged: CustomObstacles 0.202 against m23's 0.189, Wall 0.361 against 0.351,
PedestriansOnRoad 0.176 against 0.325). Post hoc and descriptive, at the point estimate (`results/h21/j91/position.py`,
`position.txt`): PedestriansOnRoad's failing slice has 9 routes. m23's top-10 for it (0.444) is m15's 4-route group, all
four inside the slice, at pool position 9; its rank-averaged score (0.325) comes mostly from m15's 7-route group at
position 2 (Jaccard 0.333). j92 holds the 4-route group (position 8) but not the 7-route group (best match 0.57), so its
running best stays at 0.066 or less until position 8. j91 and j78 hold neither and reach 0.077 and 0.119. So on H21b
this unit's score rests on two of m15's small groups, of 4 and 7 routes, which fits the j76 reading. The moves left are an
order rule that puts tight groups first, or a grid that also keeps m15's 7-route group (each would be chosen because the
scores showed which groups carry the unit), and other damping or quantile grids (the label-free output does not single
one out), so each would fit the score. Nothing is frozen, there is no `heldout-protocol.md`, and H27 was not read.
Report: `results/h21/j91/report.md`.

### Exploratory, H21b pool, laptop j93+ (2026-12-11), isolation-tree mass dissimilarity, rows written before any score

Laptop worker 20261211-082814-12764, resumed from the saved partial branch of worker 20261211-065817-32187 (recipe
commit `18cf762`, cherry-picked as `f14dc57`). One family, at most 5 tries (j93 to j97; a parallel worker uses j98 to
j102). Exploratory, dev, H21b only; nothing here can enter the UniAD read, and H27 is not read here.
- **Family choice.** Every family from j40 to j92 measured how close two failing routes are by a distance in some
  representation. A mass-based dissimilarity (Ting et al. 2016, built on Liu, Ting and Zhou's 2008 isolation trees;
  neither yet checked against the citation ledger) measures it by how many routes lie between them instead: two routes
  in a tight group far from the rest share a low tree node holding few routes, so they are close; two routes the same
  distance apart inside a dense region share a node holding many, so they are further apart. No earlier row in this
  file uses isolation trees or a mass-based dissimilarity (`grep -i` for isolation and mass dissimilarity, 2026-12-11).
- **Recipe.** `src/discovery/j93_isolation.py`. The input is m15's exact Ward input, by m15's own code path
  (`j91_affinity.m15_points`: `cache_methods` method m03, the 50-frame window mean of `driving_queries` L8 in
  `results/savio/f2d-h21b/pool/cache-w50.npz`, standardised, PCA 32 fitted on all 593 routes, scores standardised). So
  the only change from m15 is the grouping, and each try is m23 with one change, its source. 500 isolation trees, each
  grown on a random subsample of psi = min(64, failing routes) of the 174 failing routes, splitting on a random
  non-constant coordinate at a uniform random threshold until one route or depth ceil(log2 psi); every failing route
  is passed down every tree. D_mass(i, j) is the fraction of all failing routes reaching the lowest node holding both,
  averaged over the trees, zero diagonal. Average linkage (sklearn `AgglomerativeClustering`, precomputed) groups the
  failing routes on D_mass at m15's cut schedule (cuts 2, 3, 5, then 6, 7, ... until 10 distinct axes, largest first
  within a cut, a group already listed adds no axis), `random_state` 0. Pooled source first, then whole-route L8
  (m23's order, as j59 to j92). numpy, scipy and sklearn only; no dependency added. 500 trees, psi 64 and the seed were
  committed in `18cf762` before any H21b output. Tests: `tests/test_j93_isolation.py` (3 pass: a tight 5-route group
  far from the rest, beside a dense cloud of 60 whose first 5 routes copy its exact shape and a diffuse cloud of 60,
  is exactly an axis in 5 of 5 draws; D_mass is symmetric, in (0, 1], and lower inside the isolated group than between
  the same-shaped routes inside the dense cloud; axes failing-only, deterministic, distinct and in cut order).
- **Label-free checks** printed before scoring: quantiles of the off-diagonal D_mass and of each route's mean D_mass;
  the Spearman of D_mass with the distance between m15's points; axis sizes; stability (best-match Jaccard to the axes
  from 5 random 80% subsamples of the failing routes, forest and clustering refitted); best-match Jaccard both ways to
  Ward on the same points (which must reproduce `m15-source.json` exactly: `--m15` gate); j65's co-membership checks
  against m15's points beside Ward's yardstick; `match.py` to m23's axes. Added by this worker, label-free:
  `results/h21/j93/partitions.py` (group sizes at cuts 2 to 12, so a run of near-singleton groups shows) and a
  forest-seed check (the source refitted at `--random-state` 1 and 2).
- **Pool and scoring** exactly as `results/h21/j91/commands.sh`: `sprint_score.py`, gaps CustomObstacles, Wall,
  PedestriansOnRoad, the six decoys, 2,000 replicates, manifest `results/h21/j18/manifest-pair-fixed.json` (pair
  without `-sNN`), rivals B3-behaviour (primary) and m23, B3-infraction reported, rank-averaged by `score_views.py`.
  Also reported, descriptive only: the floor-ratio margin over m23 (freeze-rule candidate B, by `floor.py`). Outputs
  `results/h21/j93/`. The tried count starts at 287 (the parallel worker's j98+ rows are reconciled below).
- **Rules fixed now.** Lead = a row whose rank-averaged difference from m23 has its 95% pair-bootstrap interval above
  zero. A lead is frozen in a committed `results/h21/j93/heldout-protocol.md` and the section stops; this worker does
  not score H27. A try after j93 runs only if no earlier try is a lead, changes one thing, and takes its reason from
  label-free output or the scores already read; its row is committed before its score. Stop early when two tries sit
  at or below m23 with intervals including or below zero and no label-free sign of a different grouping. The per-unit
  median margin is not used to pick anything (`results/h21/median-reversal/report.md`).

| id | date | pool | mechanism | score (CustomObstacles / Wall / PedestriansOnRoad) | minus B3-behaviour / minus m23 [95%] | methods tried |
|---|---|---|---|---|---|---|
| j93 | 2026-12-11 | H21b | `j93_isolation.py` defaults: m15's points (L8 50-frame window mean, standardised, PCA 32, scores standardised); 500 isolation trees, psi 64, on the 174 failing routes; D_mass = mass of the lowest shared node, averaged; average linkage on D_mass at m15's cut schedule; pooled source first, then whole-route L8. Label-free output before scoring: Ward on the same points reproduces `m15-source.json` exactly (gate passed); off-diagonal D_mass 0.108, 0.619, 0.661, 0.701, 0.737, 0.764, 0.842 (0, 10, 25, 50, 75, 90, 100%); route-mean D_mass 0.658, 0.668, 0.684, 0.726, 0.755 (0, 10, 50, 90, 100%), a narrow spread; **Spearman of D_mass with m15's point distance 0.82**, so mass mostly re-ranks m15's distances; source sizes 139, 35, 21, 14, 131, 5, 3, 124, 7, 17 (cuts 2, 2, 3, 3, 5, 5, 5, 6, 6, 7; every failing route in two or more axes); near-singleton check (`j93-partitions.txt`): no group of 1 or 2 routes at any cut from 2 to 12, so average linkage on D_mass does not peel outliers (cut 4's 8-route group splits into the 5 and 3 at cut 5); stability over 80% subsamples median 0.82 (per axis 0.96, 0.87, 0.75, 0.82, 0.96, 0.33, 0.06, 0.92, 0.08, 0.83: the 5-, 3- and 7-route axes are unstable); forest-seed check (`j93-forest-seed-check.txt`): refitted at seeds 1 and 2 the large axes return at 0.80 to 1.00 but **the 5-, 3- and 7-route axes match only 0.06 to 0.29**, so the small groups are set by the forest's random draw, not by the data; Spearman of co-membership distance with route-mean distance 0.74 (Ward yardstick 0.59; collapse would be above 0.9), with Ward's (m15's) co-membership 0.46, so no collapse; best-match Jaccard to m15's axes 0.03 to 0.87; m15's axes in the source: 167 → 0.83, 7 → 0.33, 159 → 0.87, 8 → 0.57, 139 → 0.75, 20 → 0.16, 4 → 0.19, 3 → 0.18, 120 → 0.81, 19 → 0.44; pooled 139, 166, 35, 8, 21, 14, 12, 116, 5, 38; m23's axes matched in the pool at 0.95, 0.33, 1.00, 0.57, 1.00, 1.00, 0.49, 1.00, 0.19, 0.62 (its m15 axes of 7, 8 and 4 routes missing). Label-free run 2.8 s wall-clock | 0.313 (0.210 / 0.529 / 0.200); rank-averaged 0.202 (per unit 0.180 / 0.272 / 0.154, m23 0.189 / 0.351 / 0.325); failing-only chance 0.123; recall at 0.5 0.33; decoy hit rate 0.0; floor ratio 1.664 against m23's 2.107 (descriptive) | top-10: +0.161 [+0.025, +0.333], p 0.006 / −0.081 [−0.250, +0.036], p 0.885; rank-averaged: +0.086 [+0.019, +0.174] / −0.086 [−0.195, −0.001]; floor-ratio margin over m23 −0.443 [−1.093, +0.285] (descriptive) | 287 + 1 |
| j94 | 2026-12-11 | H21b | `j93_isolation.py --trees 5000`: j93 with one change, 5,000 isolation trees instead of 500; points, psi 64, seed 0, average linkage, cut schedule and pool as j93. Reason, from j93's label-free forest-seed check only: refitted at forest seeds 1 and 2, j93's 5-, 3- and 7-route axes came back at 0.06 to 0.29, so its small groups were set by the forest's random draw, not by the data; more trees shrink that Monte Carlo noise in D_mass. 5,000 (ten times) was fixed before this output; no other tree count was run. Known exposure: this worker had read j91's post hoc reading that m15's 4- and 7-route groups carry PedestriansOnRoad; the change was chosen from the seed check, not to recover them, but the row is not blind to that reading. Label-free output before scoring: Ward reproduces `m15-source.json` exactly (gate passed); off-diagonal D_mass 0.114, 0.621, 0.661, 0.701, 0.736, 0.762, 0.843; route-mean D_mass 0.657, 0.668, 0.683, 0.727, 0.753; Spearman of D_mass with m15's point distance 0.84 (j93 0.82); source sizes 134, 40, 36, 4, 20, 12, 4, 94, 40, 12 (cuts 2, 2, 3, 3, 5, 5, 5, 6, 6, 7); near-singleton check (`j94-partitions.txt`): no group of 1 or 2 routes at any cut from 2 to 12; stability over 80% subsamples median 0.94 (per axis 1.00, 0.94, 0.94, 1.00, 1.00, 1.00, 1.00, 0.79, 0.29, 0.60; j93 0.82); forest-seed check (`j94-forest-seed-check.txt`): the source's axes in the source refitted at seed 1 at 1.00, 0.95, 0.85, 1.00, 1.00, 0.86, 0.50, 0.70, 0.30, 1.00 and at seed 2 at 1.00 (seven axes), 0.84, 0.55, 1.00, so **the 4-, 4-, 12- and 20-route axes now return at 0.50 to 1.00** (j93's small axes 0.06 to 0.29); the 94- and second 40-route axes (cut 6) stay partly seed-dependent; Spearman of co-membership distance with route-mean distance 0.71 (Ward yardstick 0.59), with Ward's (m15's) co-membership 0.57, so no collapse; best-match Jaccard to m15's axes 0.10 to 1.00; m15's axes in the source: 167 → 0.80, 7 → 0.57, 159 → 0.84, 8 → 0.67, 139 → 0.72, 20 → 0.50, 4 → 1.00, 3 → 0.25, 120 → 0.81, 19 → 0.56, so **m15's 4-route group is exactly a source axis**; source to j93's source 0.19 to 0.98 (the small axes differ); pooled 134, 166, 40, 8, 4, 12, 20, 116, 12, 38, pool to j93's pool 0.19 to 1.00; m23's axes matched in the pool at 0.95, 0.57, 1.00, 0.67, 1.00, 1.00, 0.49, 1.00, 1.00, 0.62 (its m15 4-route axis present, its 7- and 8-route axes at 0.57 and 0.67). Label-free run 15.4 s wall-clock; the seed-1 refit took about 16 minutes under a load average near 6 from other jobs | 0.395 (0.210 / 0.529 / 0.444), m23's top-10 exactly; rank-averaged 0.264 (per unit 0.181 / 0.313 / 0.298, m23 0.189 / 0.351 / 0.325); failing-only chance 0.124; recall at 0.5 0.33; decoy hit rate 0.0; floor ratio 1.835 against m23's 2.107 (descriptive) | top-10: +0.242 [+0.044, +0.459], p 0.003 / +0.000 [−0.014, +0.033], p 0.752; rank-averaged: +0.148 [+0.030, +0.278] / −0.025 [−0.083, +0.024]; floor-ratio margin over m23 −0.273 [−0.750, +0.201] (descriptive) | 287 + 2 |

**Stopped after j94 (2 of 5 tries; 287 + 2 = 289 methods tried; reconciled with parallel j98–j99 below).** No lead: neither row's rank-averaged difference from m23 has its interval above zero (j93 −0.086 [−0.195, −0.001], wholly below zero; j94 −0.025 [−0.083, +0.024], measured). The stop rule holds. j93's 500-tree forest left its small groups to the forest's random draw (seed check 0.06 to 0.29) and lost PedestriansOnRoad (top-10 0.200 against 0.444). j94's 5,000 trees fixed most of that (seed check 0.30 to 1.00, stability 0.94), its source then held m15's 4-route group exactly, and its top-10 equals m23's on all three units (0.395; difference +0.000 [−0.014, +0.033]). Its rank-averaged score is still lower on every unit (0.181 / 0.313 / 0.298 against m23's 0.189 / 0.351 / 0.325). Post hoc and descriptive, at the point estimate (`results/h21/j93/position.txt`): j94 lacks m15's 7-route group (best match 0.57), which gives m23 0.333 on PedestriansOnRoad at position 2, and its source pushes the 12-route whole-route L8 axis that carries Wall (0.529) from m23's position 5 to position 6 (j93: 7). The label-free output gives no sign of a different grouping left to try: D_mass ranks pairs much as m15's distance does (Spearman 0.82 and 0.84), so mass mostly re-ranks m15's geometry, and no group of 1 or 2 routes appears at any cut. The moves left (more trees again, for the two cut-6 axes still partly seed-dependent; another psi; Ward instead of average linkage on D_mass) would each pick a knob after reading two scores that the label-free output does not single out. Nothing is frozen, there is no `heldout-protocol.md`, and H27 was not read. Report: `results/h21/j93/report.md`.

### Exploratory, H21b pool, laptop j98+ (2026-12-11), OPTICS xi reachability clustering, rows written before any score

Laptop worker 20261211-082818-9010, resumed from the saved branch of worker 20261211-065842-32745 (its recipe commit `9378881`, cherry-picked here as `fd9263e`). One family, at most 5 tries (j98 to j102; parallel with j93–j94 above, count reconciled below to start at 289). Exploratory, dev, H21b only; nothing here can enter the UniAD read, and H27 is not read here.
- **Family choice.** Ward (m15) builds one tree that minimises within-group variance over the whole pool. j15's HDBSCAN kept the most stable clusters of a single-linkage condensed tree and gave no axes on H21. j91 and j92's affinity propagation swept one global preference. OPTICS (Ankerst et al. 1999, not yet checked against the citation ledger) walks the failing routes in a reachability order: each next route is the one closest to the routes already walked, and a route's reachability is at least its core distance (the distance to its 4th nearest neighbour, itself included). A dense group is a valley in the reachability plot. The xi method cuts a cluster from a steep drop (reachability falls by a factor of at least 1 − xi) to a matching steep rise, at every depth. So the clusters are nested intervals of the ordering, each at its own local density, with no global cut. `grep -i` for OPTICS, Ankerst and reachability found only j15's mutual reachability on 2026-12-11.
- **Recipe.** `src/discovery/j98_optics.py`. The input is m15's exact Ward input, by j91's `m15_points` (`cache_methods`, method m03): the 50-frame window mean of `driving_queries` L8 in `results/savio/f2d-h21b/pool/cache-w50.npz`, standardised, PCA 32 fitted on all 593 routes, scores standardised. So the only change from m15 is the grouping, and each try is m23 with one change, its source. sklearn `OPTICS` (min_samples 4, min_cluster_size 3, Euclidean) is fitted once on the 174 failing routes. For xi in 0.05, 0.03, 0.01, in that order, every interval of the xi cluster hierarchy (end inclusive) is one candidate group. Within an xi, groups go largest first, ties by mean internal reachability (lowest first), then by the smallest route id. A group already listed, or one holding every failing route, adds no axis; the first 10 are kept. Pooled source first, then whole-route L8 (m23's order, as j59 to j92). min_samples, min_cluster_size, the xi schedule and the ordering were committed in `9378881` before any H21b output was seen. One fix after the first H21b run and before any score: the nesting-depth diagnostic was a numpy integer and stopped the JSON write (`9a6d851`); the grouping is unchanged. No dependency added. Tests: `tests/test_j98_optics.py` (5 pass: a tight 5-route group, sd 0.05, beside groups of 15 at sd 0.3 and 50 at sd 1.5, is one of the xi 0.05 hierarchy's clusters and an axis in 5 of 5 draws; intervals map to ordering slices with the end included, as sklearn's leaf labels do; groups go largest first, then denser, then smallest id; later xi values only append distinct groups; axes failing-only, deterministic and distinct).
- **Label-free checks** printed by the script before scoring: Ward on the same points must reproduce `m15-source.json` exactly (the script stops otherwise); quantiles (0, 10, 25, 50, 75, 90, 100%) of reachability and core distance beside the median pairwise distance; per xi the number of hierarchy clusters, their sizes, the nesting depth, the number of leaf clusters and the leaf-label noise; axis sizes; stability over 5 random 80% subsamples of the failing routes (OPTICS refitted); best-match Jaccard both ways to m15's axes; j65's co-membership checks against m15's points beside Ward's yardstick. `match.py` gives best-match Jaccard to m23's axes.
- **Pool and scoring** exactly as `results/h21/j91/commands.sh`: `sprint_score.py`, gaps CustomObstacles, Wall, PedestriansOnRoad, the six decoys, 2,000 replicates, manifest `results/h21/j18/manifest-pair-fixed.json` (pair without `-sNN`), rivals B3-behaviour (primary) and m23, B3-infraction reported, rank-averaged by `score_views.py`. Also reported, descriptive only: the floor-ratio margin over m23 (freeze-rule candidate B, by `floor.py`). Outputs `results/h21/j98/`. The tried count starts at 289 (reconciled after parallel j93–j94).
- **Rules fixed now.** Lead = a row whose rank-averaged difference from m23 has its 95% pair-bootstrap interval above zero. A lead is frozen in a committed `results/h21/j98/heldout-protocol.md` and the section stops; this worker does not score H27. A try after j98 runs only if no earlier try is a lead, changes one thing, and takes its reason from label-free output or the scores already read; its row is committed before its score. Stop early when two tries sit at or below m23 with intervals including or below zero and no label-free sign of a different grouping. The per-unit median margin is not used to pick anything (`results/h21/median-reversal/report.md`).

| id | date | pool | mechanism | score (CustomObstacles / Wall / PedestriansOnRoad) | minus B3-behaviour / minus m23 [95%] | methods tried |
|---|---|---|---|---|---|---|
| j98 | 2026-12-11 | H21b | `j98_optics.py` defaults: m15's points (L8 50-frame window mean, standardised, PCA 32, scores standardised); OPTICS on the 174 failing routes, min_samples 4, min_cluster_size 3; xi 0.05, then 0.03, then 0.01; every hierarchy interval a candidate, largest first, then denser, then smallest id, distinct, first 10; pooled source first, then whole-route L8. Label-free output before scoring: Ward on the same points reproduces `m15-source.json` (checked); reachability 0.97, 2.90, 3.35, 4.24, 5.21, 7.99, 12.68 and core distance 0.97, 2.67, 3.53, 4.41, 5.40, 8.45, 13.00 (0, 10, 25, 50, 75, 90, 100%) beside a median pairwise distance of 8.83, one route (the start) at infinite reachability, so the 90th-percentile reachability is under the median pairwise distance and there are a few dense valleys inside one broad spread; xi 0.05 gives 23 hierarchy clusters, nesting depth 6, sizes 174, 171, 136, 24, 16, 15, 10, 9, 8, 7, 7, 6, 6, 5, 5, 5, 4 (six times), 3, with 15 leaf clusters and 97 of 174 routes in no leaf; xi 0.03 gives 29 clusters, depth 9, 18 leaves, 66 leaf noise; xi 0.01 gives 35 clusters, depth 12, 18 leaves, 63 leaf noise; **xi 0.05 alone has 22 distinct groups, so it fills the whole source and xi 0.03 and 0.01 add nothing**; source sizes 171, 136, 24, 16, 15, 10, 9, 8, 7, 7 (nested intervals: 144 routes in two or more axes, 3 in none); stability over 80% subsamples median 0.99 (per axis 0.90, 0.98, 0.82, 1.00, 1.00, 0.88, 1.00, 1.00, 0.55, 1.00; j91 0.70, j92 0.85); Spearman of co-membership distance with route-mean distance 0.18 (covered pairs 0.15; Ward yardstick 0.59), with Ward's (m15's) co-membership 0.28, so no collapse; best-match Jaccard of the source to m15's axes 0.98, 0.86, 0.20, 0.13, 0.12, 0.50, 0.07, 1.00, 0.06, 0.35; m15's axes in the source: 167 → 0.98, 7 → 0.02, 159 → 0.93, 8 → 1.00, 139 → 0.81, 20 → 0.50, 4 → 0.02, 3 → 0.00, 120 → 0.75, 19 → 0.11, so **m15's 8-route group is exactly the source's 8th axis, while its 7-, 4- and 3-route groups are absent**; pooled 171, 136, 8, 24, 16, 12, 15, 116, 10, 38 (source axes 1 to 6 and whole-route L8 axes 2, 4, 5, 6; L8's 166- and 154-route axes skipped as 0.8-or-more matches of source axes), so the exact 8-route group does not reach the pool; pool to m23's axes 0.98, 0.81, 1.00, 0.20, 0.24, 1.00, 0.12, 1.00, 0.50, 1.00; m23's axes matched in the pool at 0.98, 0.25, 1.00, 0.07, 1.00, 1.00, 0.50, 1.00, 0.03, 0.62 (its m15 axes of 7, 8 and 4 routes missing, its 20-route axis at 0.50). 1.4 s wall-clock (measured) | 0.269 (0.210 / 0.529 / 0.068); rank-averaged 0.194 (per unit 0.182 / 0.347 / 0.054, m23 0.189 / 0.351 / 0.325); failing-only chance 0.125; recall at 0.5 0.33; decoy hit rate 0.0; floor ratio 1.155 against m23's 2.107 (descriptive) | top-10: +0.117 [+0.019, +0.282], p 0.008 / −0.125 [−0.302, +0.047], p 0.883; rank-averaged: +0.079 [+0.026, +0.166] / −0.094 [−0.230, +0.027]; floor-ratio margin over m23 −0.952 [−1.794, −0.175] (descriptive) | 289 + 1 |
| j99 | 2026-12-11 | H21b | `j98_optics.py --order density`: j98 with one change, the order within an xi level. Groups go lowest mean internal reachability first (densest), then larger, then smallest id, instead of largest first; points, OPTICS settings, xi schedule, distinctness, first 10 and pool as j98. Reason, from j98's label-free output and a label-free scout after its score (`results/h21/j98/j99-scout.txt`, activations and pass/fail only): xi 0.05 alone has 22 distinct groups, and the size order keeps its 10 largest, so OPTICS's own output, the density of each valley, was only a tie-break, and all 12 groups of 7 routes or fewer, the densest included (mean internal reachability 1.72, 1.83 and 2.05 for 4, 5 and 9 routes, against 3.90 and 4.61 for the 136- and 171-route containers), never reached the source. The scout also shows that this order does not bring back m15's small groups. m15's 4-route group is in the hierarchy exactly but is its least dense group (6.83; entry reachability 8.74), its 8-route group sits at 3.32, and its 7-route group is in no level (best 0.57 even at xi 0.01). So this try asks whether OPTICS's dense cores, a grouping unlike m15's, carry the gap types. An order by entry reachability (separation) would bring back m15's 4- and 8-route groups, which the scores already read show carry PedestriansOnRoad, so it would fit the score and is not run. Label-free output before scoring: Ward reproduces `m15-source.json` (checked); reachability, levels and hierarchy as j98; xi 0.05 still fills the whole source; source sizes 4, 5, 9, 3, 10, 16, 4, 6, 7, 15 (118 failing routes in no axis, 23 in two or more); stability over 80% subsamples median 0.94 (per axis 0.57, 0.00, 1.00, 0.43, 0.88, 1.00, 0.00, 1.00, 0.55, 1.00: the 5-route and second 4-route groups do not survive subsampling); Spearman of co-membership distance with route-mean distance −0.22 (covered pairs 0.46; Ward yardstick 0.59), with Ward's (m15's) co-membership 0.0001, so no collapse and a grouping unlike m15's; best-match Jaccard of the source to m15's axes 0.20, 0.04, 0.07, 0.15, 0.50, 0.13, 0.50, 0.05, 0.06, 0.12; m15's axes in the source: 167 → 0.10, 7 → 0.00, 159 → 0.10, 8 → 0.50, 139 → 0.12, 20 → 0.50, 4 → 0.00, 3 → 0.00, 120 → 0.13, 19 → 0.00; source to j98's source 0.40, 0.04, 1.00, 0.30, 1.00, 1.00, 0.50, 0.04, 1.00, 1.00 (five shared groups, of 9, 10, 16, 7 and 15 routes); pooled 4, 166, 5, 8, 9, 3, 12, 10, 116, 16 (source axes 1 to 6 and whole-route L8 axes 1, 2, 4, 5; L8's 154-route axis skipped as a 0.8-or-more match of its 166-route axis); pool to m23's axes 0.20, 0.95, 0.04, 1.00, 0.08, 0.15, 1.00, 0.50, 1.00, 0.24; m23's axes matched in the pool at 0.95, 0.25, 1.00, 0.07, 1.00, 1.00, 0.50, 0.26, 0.03, 0.62 (its m15 axes of 167, 7, 8, 20 and 4 routes missing or partial; its L8 axes present); pool to j98's pool 0.40, 0.97, 0.04, 1.00, 0.56, 0.30, 1.00, 1.00, 1.00, 1.00. 1.4 s wall-clock (measured) | 0.265 (0.210 / 0.529 / 0.054); rank-averaged 0.154 (per unit 0.160 / 0.254 / 0.049, m23 0.189 / 0.351 / 0.325); failing-only chance 0.121; recall at 0.5 0.33; decoy hit rate 0.2 (2 of 10 axes have half or more of their routes in one decoy type's failing slice; j98 0.0); floor ratio 1.019 against m23's 2.107 (descriptive) | top-10: +0.112 [−0.014, +0.271], p 0.041 / −0.130 [−0.314, +0.000], p 0.977; rank-averaged: +0.039 [−0.015, +0.106] / −0.134 [−0.279, −0.027]; floor-ratio margin over m23 −1.088 [−1.989, −0.367] (descriptive) | 289 + 2 |

**Stopped after j99 (2 of 5 tries; 289 + 2 = 291 methods tried, reconciled after parallel j93–j94).** No lead: neither row's rank-averaged difference from m23 has its interval above zero (j98 −0.094 [−0.230, +0.027], j99 −0.134 [−0.279, −0.027], measured). The stop rule holds. j98 (size order) kept OPTICS's large nested containers, which re-read m15's 167-, 159-, 139- and 120-route axes (0.75 to 0.98), and its source held m15's 8-route group exactly at position 8, outside the pool. It kept CustomObstacles (0.210) and Wall (0.529) at m23's top-10 level and lost PedestriansOnRoad (0.068 against 0.444), as j71 to j92 did. j99 (density order) put OPTICS's densest valleys first, a grouping unrelated to m15's (co-membership Spearman with Ward's 0.0001). It scored lower on every named unit at the rank-averaged level (0.160 / 0.254 / 0.049 against j98's 0.182 / 0.347 / 0.054), its interval against m23 is wholly below zero, its interval against B3-behaviour now includes zero (+0.039 [−0.015, +0.106]), and 2 of its 10 axes sit mostly in decoy types. So the dense cores do not carry the gap types on H21b. The label-free output gives no sign of a further grouping: m15's 7-route group is in no level of the hierarchy (best 0.57 at xi 0.01), so no order of these groups can hold it, and m15's 4-route group is present only as the hierarchy's least dense group. The moves left are an order by entry reachability, which would bring back m15's 4- and 8-route groups because the scores showed they carry PedestriansOnRoad (so it fits the score, and at best it re-reads j92, whose top-10 equals m23's and whose rank-averaged score is still lower), and other min_samples, min_cluster_size or xi values, which the label-free output does not single out. The descriptive floor-ratio margins over m23 are −0.952 [−1.794, −0.175] and −1.088 [−1.989, −0.367], both wholly below zero. Nothing is frozen, there is no `heldout-protocol.md`, and H27 was not read. Report: `results/h21/j98/report.md`.

### Exploratory, H21b pool, laptop j103+ (2026-12-11), multi-scale Haar wavelet energy of frame trajectories, rows written before any score

Laptop worker 20261211-174713-22733. One family, at most 5 tries (j103 to j107; a parallel worker uses j108 to j112). Exploratory, dev, H21b only; nothing here can enter the UniAD read, and H27 is not read here.
- **Family choice.** Earlier families summarised a failing route's frames by means, covariances (j83), subspaces (j86), linear dynamics (DMD j56), slow features (j76), signatures (j62) and motifs (j71), but none by time scale. A wavelet energy profile asks how much a route's activations move at each time scale, apart from where they sit. If failure shows at one scale (fast jitter before a crash, or a slow drift), routes that fail the same way should share a profile. `grep -i` for wavelet, Haar and multi-scale found nothing in this file, `docs/`, `src/` or `research/` on 2026-12-11.
- **Recipe.** `src/discovery/j103_wavelet.py`. Each route is its valid `driving_queries` L8 frames from `results/savio/f2d-h21b/pool/frames.npz`, one RMS scale and unwhitened PCA 16 fitted on every valid frame of all 593 routes (`j09_hmm.scale_and_project`, as j16, j42, j71, j74 and j76). Each of the 16 component trajectories goes through a maximal-overlap (undecimated) Haar wavelet transform with 4 levels, at scales of 2, 4, 8 and 16 frames (0.5, 1, 2 and 4 s at 4 Hz). At level j, every frame with 2^j frames up to it gives one detail coefficient: the sum of the last 2^(j−1) frames minus the sum of the 2^(j−1) before, over √2^j, so white noise has the same energy at every level. Only coefficients that lie wholly inside the route are kept. A route's level energy is its mean squared detail coefficient per level and component (the wavelet variance; Percival and Walden 2000, not yet checked against the citation ledger). Its profile is the log of these 4 × 16 energies, each standardised over all 593 routes. The 174 failing routes' profiles are grouped by Ward with m15's cut schedule (`cache_methods.axes_from_partitions`: cuts 2, 3, 5, then more until 10 axes). Pooled source first, then whole-route L8 (m23's order, as j59 to j99), so each try is m23 with one change, its source. numpy and scipy only (pywt is not installed); no dependency added. The levels, transform, log, standardisation and Ward were committed in `28aeace` before any H21b output was seen. One change came before that commit and before any H21b output: a decimated Haar transform was replaced by the undecimated one, because on 50 frames the decimated transform leaves only 3 coefficients at the 16-frame scale (1 for a 21-frame route), and in the planted test that sampling noise, not the planted scale, set Ward's first split. Tests: `tests/test_j103_wavelet.py` (6 pass: white noise has energy 1 at every level; a square wave peaks at its own level at every phase; the energy equals a direct window sum; a sine along a random direction, planted in 8 of 60 white-noise routes of 21 to 50 frames at the middle of one level's band with amplitude 4, is exactly one of the first 4 axes in 5 of 5 draws at each of the 4 levels, and its profile gap is largest at its own level; at amplitude 2 Ward isolates the 8 in only 0 to 3 of 5 draws, so a scale effect must be strong to become an axis; axes failing-only, deterministic and distinct; the cut-5 correlation ratio and the failing-minus-passing difference point at the planted level).
- **Label-free checks** printed by the script before scoring: Ward on m15's own points must reproduce `m15-source.json` exactly (the script stops otherwise); failing routes with fewer than 50 frames; each level's share of the detail energy over all routes; per level, the median over components of the standardised failing-minus-passing difference in log energy (pass/fail only, as every method reads); per level, the share of profile variance that lies between Ward's cut-5 groups (correlation ratio); Ward's group sizes at cuts 2 to 12 (a run of near-singletons would show); the Spearman of profile distance with m15's point distance; axis sizes; routes with fewer than 50 frames per axis; stability over 5 random 80% subsamples of the failing routes (Ward refitted); best-match Jaccard both ways to m15's axes; j65's co-membership checks against m15's points beside Ward's yardstick. `match.py` gives best-match Jaccard to m23's axes.
- **Pool and scoring** exactly as `results/h21/j98/commands.sh`: `sprint_score.py`, gaps CustomObstacles, Wall, PedestriansOnRoad, the six decoys, 2,000 replicates, manifest `results/h21/j18/manifest-pair-fixed.json` (pair without `-sNN`), rivals B3-behaviour (primary) and m23, B3-infraction reported, rank-averaged by `score_views.py`. Also reported, descriptive only: the floor-ratio margin over m23 (freeze-rule candidate B, by `floor.py`). Outputs `results/h21/j103/`. The tried count starts at 291 (the parallel worker's j108+ rows are reconciled below to start at 293).
- **Rules fixed now.** Lead = a row whose rank-averaged difference from m23 has its 95% pair-bootstrap interval above zero. A lead is frozen in a committed `results/h21/j103/heldout-protocol.md` and the section stops; this worker does not score H27. A try after j103 runs only if no earlier try is a lead, changes one thing, and takes its reason from label-free output or the scores already read; its row is committed before its score. Stop early when two tries sit at or below m23 with intervals including or below zero and no label-free sign of a different grouping. The per-unit median margin is not used to pick anything (`results/h21/median-reversal/report.md`).

| id | date | pool | mechanism | score (CustomObstacles / Wall / PedestriansOnRoad) | minus B3-behaviour / minus m23 [95%] | methods tried |
|---|---|---|---|---|---|---|
| j103 | 2026-12-11 | H21b | `j103_wavelet.py` defaults: L8 frames, one RMS scale, unwhitened PCA 16 on all frames; undecimated Haar transform, 4 levels (2, 4, 8, 16 frames), boundary-free coefficients; profile = log mean squared detail coefficient per level and component (64 features), standardised over all 593 routes; Ward on the 174 failing routes, m15's cut schedule; pooled source first, then whole-route L8. Label-free output before scoring: Ward on m15's points reproduces `m15-source.json` (gate passed); 26 of 174 failing routes have fewer than 50 frames (21 to 49); detail energy over all routes sits 0.042, 0.086, 0.219, 0.654 at 2, 4, 8, 16 frames, so most movement is slow; failing minus passing, median over components, −0.251, −0.222, −0.062, +0.040 pooled sd at 2, 4, 8, 16 frames, so failing routes move a little less at fast scales and the same at slow ones; the share of profile variance between Ward's cut-5 groups is 0.802, 0.812, 0.744, 0.655 per level, high at every level, so the grouping follows an energy level shared across scales more than one scale; Ward's group sizes at cuts 2 to 12 never fall below 3 (smallest 4, 5 at cut 9; 3 at cut 12), so no near-singletons; Spearman of profile distance with m15's point distance 0.69; source sizes 149, 25, 15, 10, 90, 35, 24, 67, 23, 46 (cuts 2, 2, 3, 3, 5, 5, 5, 6, 6, 7; every failing route in two or more axes); routes with fewer than 50 frames per axis 26, 0, 0, 0, 14, 11, 1, 14, 0, 14 (all 26 in the 149-route axis; 11 of the 35-route axis); stability over 80% subsamples median 0.83 (per axis 1.00, 1.00, 1.00, 1.00, 0.62, 0.50, 0.82, 0.53, 0.79, 0.58); Spearman of co-membership distance with route-mean distance 0.45 (Ward yardstick 0.59), with Ward's (m15's) co-membership 0.31, so no collapse and a grouping partly unlike m15's; best-match Jaccard of the source to m15's axes 0.86, 0.52, 0.70, 0.38, 0.57, 0.27, 0.17, 0.55, 0.79, 0.37; m15's axes in the source: 167 → 0.85, 7 → 0.21, 159 → 0.86, 8 → 0.38, 139 → 0.73, 20 → 0.79, 4 → 0.17, 3 → 0.30, 120 → 0.78, 19 → 0.70, so m15's 7-, 8-, 4- and 3-route groups are absent; pooled 149, 25, 8, 15, 10, 12, 90, 116, 35, 38 (source axes 1 to 6 and whole-route L8 axes 2, 4, 5, 6; L8's 166- and 154-route axes skipped as 0.8-or-more matches of source axes); pool to m23's axes 0.85, 0.18, 1.00, 0.12, 0.38, 1.00, 0.54, 1.00, 0.30, 1.00; m23's axes matched in the pool at 0.85, 0.25, 1.00, 0.38, 1.00, 1.00, 0.49, 1.00, 0.03, 0.62 (its m15 axes of 7, 8 and 4 routes missing). Label-free run 4 min wall-clock, 3 s CPU (measured; reading `frames.npz` under a load average near 11 from other jobs) | 0.269 (0.210 / 0.529 / 0.068); rank-averaged 0.182 (per unit 0.173 / 0.312 / 0.061, m23 0.189 / 0.351 / 0.325); failing-only chance 0.125; recall at 0.5 0.33; decoy hit rate 0.0; floor ratio 1.811 against m23's 2.107 (descriptive) | top-10: +0.117 [−0.018, +0.281], p 0.053 / −0.125 [−0.310, +0.010], p 0.949; rank-averaged: +0.066 [−0.003, +0.151] / −0.107 [−0.247, −0.004]; floor-ratio margin over m23 −0.296 [−1.063, +0.454] (descriptive) | 291 + 1 |
| j104 | 2026-12-11 | H21b | `j103_wavelet.py --shape`: j103 with one change, each route's mean log energy over the 4 levels is taken off per component before standardising, so the profile keeps how a route's energy spreads across scales and drops how much it moves; frames, PCA, transform, levels, Ward, cut schedule and pool as j103. Reason, from j103's label-free output and a label-free scout after its score (`results/h21/j103/j104-scout.txt`, activations and pass/fail only): j103's share of profile variance between Ward's cut-5 groups was high at every level (0.66 to 0.81), and in the scout the log energies of one component at two levels have a median Spearman of 0.50 to 0.88 over failing routes, the per-component mean over levels carries 0.892 of the profile's variance, and the first principal component alone 0.756. So j103 grouped routes by one overall energy level, not by time scale, which is the family's question. Tested first on planted data (`e968771`, before this output): with half the routes 3 times louder, the plain profile isolates 8 planted carriers in 0 of 20 draws and the shape profile in 17 of 20. Label-free output before scoring: Ward on m15's points reproduces `m15-source.json` (gate passed); energy shares and the failing-minus-passing difference as j103 (they do not depend on the option); the share of profile variance between Ward's cut-5 groups is now 0.488, 0.241, 0.425, 0.324 per level (j103 0.802, 0.812, 0.744, 0.655), so no single level dominates and the 4-frame scale separates least; Ward's group sizes at cuts 2 to 12 include a 3-route group from cut 6 and a 2-route group at cut 12; Spearman of profile distance with m15's point distance 0.34 (j103 0.69); source sizes 138, 36, 89, 49, 41, 27, 21, 18, 3, 30 (cuts 2, 2, 3, 3, 5, 5, 5, 6, 6, 7; 138 routes in two or more axes); routes with fewer than 50 frames per axis 26, 0, 21, 5, 8, 13, 0, 0, 0, 5 (all 26 in the 138-route axis, 13 of the 27-route axis); stability over 80% subsamples median 0.79 (per axis 0.68, 0.72, 0.67, 0.89, 0.56, 0.79, 0.93, 0.89, 0.11, 0.73: the 3-route axis does not survive); Spearman of co-membership distance with route-mean distance 0.19 (Ward yardstick 0.59), with Ward's (m15's) co-membership 0.18, so no collapse and a grouping unlike m15's; best-match Jaccard of the source to m15's axes 0.79, 0.25, 0.51, 0.30, 0.24, 0.23, 0.48, 0.37, 0.16, 0.43; m15's axes in the source: 167 → 0.79, 7 → 0.10, 159 → 0.75, 8 → 0.13, 139 → 0.63, 20 → 0.43, 4 → 0.11, 3 → 0.07, 120 → 0.53, 19 → 0.48, so m15's 7-, 8-, 4- and 3-route groups are absent; source to j103's source 0.20 to 0.67; pooled 138, 166, 36, 8, 89, 49, 12, 41, 116, 27 (source axes 1 to 6 and whole-route L8 axes 1, 2, 4, 5; L8's 154-route axis skipped as a 0.8-or-more match of its 166-route axis, its 38-route axis not reached); pool to j103's pool 0.30 to 1.00; pool to m23's axes 0.79, 0.95, 0.29, 1.00, 0.51, 0.32, 1.00, 0.22, 1.00, 0.18; m23's axes matched in the pool at 0.95, 0.25, 1.00, 0.07, 1.00, 1.00, 0.30, 0.32, 0.11, 0.62 (its m15 axes of 7, 8 and 4 routes missing, its 20-route m15 axis at 0.30 and its 38-route L8 axis at 0.32). Label-free run 61 s wall-clock, 4 s CPU (measured) | 0.295 (0.231 / 0.529 / 0.125); rank-averaged 0.201 (per unit 0.212 / 0.281 / 0.108, m23 0.189 / 0.351 / 0.325); failing-only chance 0.121; recall at 0.5 0.33; decoy hit rate 0.0; floor ratio 1.383 against m23's 2.107 (descriptive) | top-10: +0.143 [+0.026, +0.306], p 0.005 / −0.100 [−0.248, +0.047], p 0.848; rank-averaged: +0.085 [+0.022, +0.163] / −0.088 [−0.218, +0.017]; floor-ratio margin over m23 −0.725 [−1.460, +0.081] (descriptive) | 291 + 2 |

**Stopped after j104 (2 of 5 tries; 291 + 2 = 293 methods tried; reconciled with parallel j108–j109 below).** No lead: neither row's rank-averaged difference from m23 has its interval above zero (j103 −0.107 [−0.247, −0.004], wholly below zero; j104 −0.088 [−0.218, +0.017], measured). The stop rule holds. j103's profile followed one overall energy level (first principal component 0.756 of its variance), so it grouped routes by how much they move; it kept Wall at m23's top-10 level (0.529) and lost PedestriansOnRoad (0.068 against 0.444). j104 took that level off and grouped by how energy spreads across scales, a grouping unlike m15's (co-membership Spearman with Ward's 0.18) and unlike j103's (0.20 to 0.67). It scored a little higher (rank-averaged 0.201 against 0.182) and is above m23 on CustomObstacles at the rank-averaged level (0.212 against 0.189, descriptive), but lower on Wall (0.281 against 0.351) and far lower on PedestriansOnRoad (0.108 against 0.325). Neither source holds m15's 7-, 8- and 4-route groups, which m23 carries into its top 10. The label-free output gives no sign of a further grouping: in j104 no single level dominates the split (between-group share 0.24 to 0.49 per level), and failing routes differ from passing ones by at most a quarter of a pooled standard deviation at any level (−0.251 at 2 frames). The move left, a profile from one level only, would pick one of four scales after two scores, from a difference that small, so it would fit the score and is not run. The descriptive floor-ratio margins over m23 are −0.296 [−1.063, +0.454] and −0.725 [−1.460, +0.081], both negative at the point, neither interval excluding zero. Nothing is frozen, there is no `heldout-protocol.md`, and H27 was not read. Report: `results/h21/j103/report.md`.

### Exploratory, H21b pool, laptop j108+ (2026-12-11), topic model over quantised frames, rows written before any score

Laptop worker 20261211-174715-13731. One family, at most 5 tries (j108 to j112; parallel with j103–j104 above, count reconciled below to start at 293). Exploratory, dev, H21b only; nothing here can enter the UniAD read, and H27 is not read here.
- **Family choice.** Every family so far summarises a route as a point, a trajectory or a distance to other routes. A topic model asks whether failure is a mix of recurring discrete states instead: each frame becomes one codeword, a route becomes a bag of codeword counts, and latent Dirichlet allocation (LDA; Blei, Ng and Jordan 2003, not yet checked against the citation ledger) models each bag as a mix of topics, each topic a distribution over codewords. The nearest earlier rows are u01 to u14, which used a k-means codebook of 64 over the tokens inside each frame as a histogram feature for m03 on the SimLingo test pool; none quantised frames over time or fitted a topic model (`grep -i` for Dirichlet, topic model and codebook, 2026-12-11).
- **Recipe.** `src/discovery/j108_topics.py`. Each valid frame of each failing route (`results/savio/f2d-h21b/pool/frames.npz`, `driving_queries` L8, 21 to 50 frames per route) is put in m15's space by j51's `m15_frame_clouds`: m15's projection, fitted on the route window means of `cache-w50.npz`, applied to the frame (standardised PCA 32 scores; a route's window mean maps to its m15 point). k-means (`n_init` 4) on every frame of the 174 failing routes gives the codebook. Its size is chosen without labels from 32, 64 and 128: the size whose frame assignments agree most across k-means seeds 0, 1 and 2 (mean pairwise adjusted Rand index; ties to the smaller), and the codebook used is seed 0 at that size. Each failing route is the count of its frames per codeword. sklearn `LatentDirichletAllocation` (batch, 200 iterations, default priors 1/k, seed 0) is fitted once per cut k on the m15 schedule (2, 3, 5, then 6, 7, ... until 10 distinct axes, `cache_methods.axes_from_partitions`). A route's group at cut k is its dominant topic; largest first within a cut; a group already listed adds no axis. Pooled source first, then whole-route L8 (m23's order, as j59 to j99). The codebook rule, LDA settings and grouping were committed in `3ce0a89` before any H21b output. No dependency added. Tests: `tests/test_j108_topics.py` (4 pass: codes are the nearest codewords and counts sum to each route's length; on 8 well-separated planted states the size rule picks 8 over 16 and 32; two groups with the same mean frame but different states, plus a third, are recovered exactly by the dominant topic at k 3 in 3 of 3 draws; axes distinct, deterministic, at most 10 and in cut order, with cut 2 a partition of the failing routes).
- **Label-free checks** printed by the script before scoring: Ward on m15's points must reproduce `m15-source.json` exactly (the script stops otherwise); the seed agreement per codebook size; codeword use (frames and failing routes per codeword, codewords held by one route, the share of a codeword's frames in its main route, run length in frames, distinct codewords per route); the Spearman of the Hellinger distance between routes' codeword histograms with the distance between their m15 points; per cut 2 to 12 the dominant-topic group sizes (the near-singleton check) and the median largest topic weight (near 1 means each route is one topic, not a mix); axis sizes; stability over 5 random 80% subsamples of the failing routes (codebook and LDA refitted at the chosen size); best-match Jaccard both ways to m15's axes; j65's co-membership checks against m15's points beside Ward's yardstick. `match.py` gives best-match Jaccard to m23's axes.
- **Pool and scoring** exactly as `results/h21/j98/commands.sh`: `sprint_score.py`, gaps CustomObstacles, Wall, PedestriansOnRoad, the six decoys, 2,000 replicates, manifest `results/h21/j18/manifest-pair-fixed.json` (pair without `-sNN`), rivals B3-behaviour (primary) and m23, B3-infraction reported, rank-averaged by `score_views.py`. Also reported, descriptive only: the floor-ratio margin over m23 (freeze-rule candidate B, by `floor.py`). Outputs `results/h21/j108/`. The tried count starts at 293 (reconciled after parallel j103–j104).
- **Rules fixed now.** Lead = a row whose rank-averaged difference from m23 has its 95% pair-bootstrap interval above zero. A lead is frozen in a committed `results/h21/j108/heldout-protocol.md` and the section stops; this worker does not score H27. A try after j108 runs only if no earlier try is a lead, changes one thing, and takes its reason from label-free output or the scores already read; its row is committed before its score. Stop early when two tries sit at or below m23 with intervals including or below zero and no label-free sign of a different grouping. The per-unit median margin is not used to pick anything (`results/h21/median-reversal/report.md`).

| id | date | pool | mechanism | score (CustomObstacles / Wall / PedestriansOnRoad) | minus B3-behaviour / minus m23 [95%] | methods tried |
|---|---|---|---|---|---|---|
| j108 | 2026-12-11 | H21b | `j108_topics.py` defaults: every valid frame of the 174 failing routes in m15's space (8,329 frames); k-means codebook, size by seed agreement from 32, 64, 128; each route a bag of codeword counts; batch LDA per cut (2, 3, 5, ...), priors 1/k, 200 iterations, seed 0; group = dominant topic, largest first, distinct, first 10; pooled source first, then whole-route L8. Label-free output before scoring: Ward on m15's points reproduces `m15-source.json` (gate passed); seed agreement (adjusted Rand) 0.598, 0.684, 0.736 at 32, 64, 128, so **the rule picks 128, the largest candidate, with agreement still rising**; failing routes per codeword 1, 3, 6, 11, 17, 23, 33 (0, 10, 25, 50, 75, 90, 100%), one codeword held by one route only, the share of a codeword's frames in its main route median 0.23 (90% 0.54), so codewords recur across routes; run length 1, 1, 1, 2, 3, 5, 50 frames, so a route holds a codeword for about 2 frames before moving on; distinct codewords per route median 9 (1 to 22); Spearman of codeword-histogram Hellinger distance with m15's point distance 0.47, so the bag is not a re-reading of the mean; **median largest topic weight 0.97 to 0.99 at every cut from 2 to 12, so each route is one topic, not a mix**; dominant-topic sizes at cut 2 89, 85; cut 3 66, 63, 45; cut 5 44, 40, 34, 29, 27; cut 12 30, 22, 20, 18, 17, 16, 13, 11, 10, 6, 6, 5, so **no group under 5 routes at any cut from 2 to 12** and the topics split the routes evenly, unlike m15's 167 and 7 at cut 2; only cuts 2, 3 and 5 were needed; source sizes 89, 85, 66, 63, 45, 44, 40, 34, 29, 27 (every failing route in two or more axes); stability over 80% subsamples median 0.47 (per axis 0.54, 0.47, 0.52, 0.53, 0.37, 0.45, 0.49, 0.24, 0.22, 0.36), so the topics move with the subsample; Spearman of co-membership distance with route-mean distance 0.12 (Ward yardstick 0.59), with Ward's (m15's) co-membership 0.09, so no collapse and a grouping unlike m15's; best-match Jaccard of the source to m15's axes 0.16 to 0.55; m15's axes in the source: 167 → 0.52, 7 → 0.13, 159 → 0.55, 8 → 0.12, 139 → 0.46, 20 → 0.50, 4 → 0.10, 3 → 0.09, 120 → 0.51, 19 → 0.31, so m15's small groups are absent; pooled 89, 166, 85, 8, 66, 63, 12, 45, 116, 44 (source axes 1 to 6 and whole-route L8 axes 1, 2, 4, 5); pool to m23's axes 0.52, 0.95, 0.60, 1.00, 0.39, 0.42, 1.00, 0.26, 1.00, 0.31; m23's axes matched in the pool at 0.95, 0.25, 1.00, 0.09, 1.00, 1.00, 0.30, 0.39, 0.07, 0.62 (its m15 axes of 167, 7, 8, 20 and 4 routes missing or partial, its L8 axes present). 5 min 59 s wall-clock, 28 s CPU, under a load average near 13 from other jobs (measured) | 0.274 (0.213 / 0.529 / 0.080); rank-averaged 0.175 (per unit 0.187 / 0.276 / 0.062, m23 0.189 / 0.351 / 0.325); failing-only chance 0.127; recall at 0.5 0.33; decoy hit rate 0.0; floor ratio 1.281 against m23's 2.107 (descriptive) | top-10: +0.122 [+0.006, +0.289], p 0.015 / −0.120 [−0.283, +0.021], p 0.906; rank-averaged: +0.059 [+0.009, +0.135] / −0.113 [−0.240, +0.002]; floor-ratio margin over m23 −0.826 [−1.583, +0.016] (descriptive) | 293 + 1 |
| j109 | 2026-12-11 | H21b | `j108_topics.py --group ward`: j108 with one change, the grouping. Ward on the routes' bags, each the square root of its codeword frequencies (Euclidean distance there is the Hellinger distance times √2), at m15's cut schedule, instead of one LDA per cut; frames, codebook rule (128 again, seed 0), bags, cut schedule, distinctness, first 10 and pool as j108. Reason, from j108's label-free output and a label-free scout after its score (`results/h21/j108/j109-scout.txt`, activations and pass/fail only): with the codebook fixed, changing only the LDA seed moves j108's axes to 0.25 to 0.67, and the cut-5 dominant topics agree across LDA seeds 0 to 2 at adjusted Rand 0.22 to 0.26; every route sits in one topic (median largest weight 0.97 to 0.99); and the per-cut fits do not nest. So the topic layer adds a seed-dependent hard clustering of the bags, and this try asks whether the bags themselves, grouped by m15's own Ward, carry the gap types. The scout also found that seed agreement has no interior peak (0.736, 0.725, 0.741 at 128, 256, 512), unlike planted discrete states (above 0.99 at the true count), so the codebook size was left alone. Known exposure: this worker had read j91's and j98's post hoc readings that m15's small groups carry PedestriansOnRoad, and Ward makes uneven groups; the change was chosen from the seed scout, not to recover them, but the row is not blind to that reading. Label-free output before scoring: Ward on m15's points reproduces `m15-source.json` (gate passed); codebook and codeword use as j108; Ward group sizes at cut 2 151, 23; cut 3 112, 39, 23; cut 5 75, 39, 23, 19, 18; cut 12 45, 23, 19, 19, 13, 11, 9, 9, 9, 7, 6, 4, so no group under 4 routes at any cut from 2 to 12; source sizes 151, 23, 112, 39, 75, 19, 18, 26, 13, 60 (cuts 2, 2, 3, 3, 5, 5, 5, 6, 6, 7); stability over 80% subsamples median 0.88 (per axis 0.97, 0.88, 0.98, 0.97, 0.78, 0.25, 0.93, 0.68, 0.43, 0.73; j108 0.47); Spearman of co-membership distance with route-mean distance 0.08 (Ward yardstick 0.59), with Ward's (m15's) co-membership 0.11, so no collapse and a grouping unlike m15's; best-match Jaccard of the source to m15's axes 0.14 to 0.83; m15's axes in the source: 167 → 0.83, 7 → 0.12, 159 → 0.78, 8 → 0.13, 139 → 0.67, 20 → 0.57, 4 → 0.07, 3 → 0.05, 120 → 0.56, 19 → 0.25, so m15's 7-, 8-, 4- and 3-route groups are absent; source to j108's source 0.33 to 0.65; pooled 151, 23, 8, 112, 154, 39, 12, 75, 116, 19 (source axes 1 to 6 and whole-route L8 axes 2 to 5; L8's 166-route axis skipped as a 0.8-or-more match of the 151); pool to m23's axes 0.83, 0.17, 1.00, 0.70, 0.88, 0.93, 1.00, 0.48, 1.00, 0.15; m23's axes matched in the pool at 0.88, 0.25, 1.00, 0.11, 1.00, 1.00, 0.51, 0.93, 0.05, 0.62 (its m15 axes of 7, 8 and 4 routes missing); pool to j108's pool 0.33 to 1.00. 18.6 s wall-clock (measured) | 0.269 (0.210 / 0.529 / 0.067); rank-averaged 0.177 (per unit 0.176 / 0.296 / 0.060, m23 0.189 / 0.351 / 0.325); failing-only chance 0.121; recall at 0.5 0.33; decoy hit rate 0.0; floor ratio 1.226 against m23's 2.107 (descriptive) | top-10: +0.116 [+0.007, +0.285], p 0.018 / −0.126 [−0.301, +0.027], p 0.873; rank-averaged: +0.061 [+0.012, +0.148] / −0.111 [−0.244, +0.026]; floor-ratio margin over m23 −0.881 [−1.687, +0.014] (descriptive) | 293 + 2 |

**Stopped after j109 (2 of 5 tries; 293 + 2 = 295 methods tried, reconciled after parallel j103–j104).** No lead: neither row's rank-averaged difference from m23 has its interval above zero (j108 −0.113 [−0.240, +0.002], j109 −0.111 [−0.244, +0.026], measured). The stop rule holds. Both rows are above B3-behaviour (rank-averaged +0.059 [+0.009, +0.135] and +0.061 [+0.012, +0.148]) and keep CustomObstacles and Wall at about m23's top-10 level, but both lose PedestriansOnRoad (top-10 0.080 and 0.067 against m23's 0.444), as j71 to j99 did. j108's LDA topics split the failing routes evenly and moved with the subsample (stability 0.47) and with the LDA seed alone (cut-5 adjusted Rand 0.22 to 0.26). j109's Ward on the same bags was stable (0.88) and uneven (151 and 23 at cut 2), but it scored the same as j108. So the grouping step does not explain the gap: the bag of codewords itself does not hold m15's 7-, 8- and 4-route groups (best match 0.05 to 0.13 in both sources), which give m23 its PedestriansOnRoad score. The label-free output gives no sign of discrete frame states to build on. k-means seed agreement has no interior peak from 32 to 512 codewords (0.60 to 0.74, flat from 128), where planted discrete states peak above 0.99 at the true count. A route holds a codeword for a median of 2 frames, and every route sits in one topic (median largest weight 0.97 to 0.99), not in a mix. The moves left would each pick a knob after two scores: LDA restarts kept by their bound, another frame space, or another codebook size. Nothing is frozen, there is no `heldout-protocol.md`, and H27 was not read. Report: `results/h21/j108/report.md`.

### Exploratory, H21b pool, laptop j113+ (2026-12-12), similarity network fusion across four layers, rows written before any score

Laptop worker 20261212-000900-32138. One family, at most 5 tries (j113 to j117; a parallel worker uses j118 to j122, count reconciled by the orchestrator). Exploratory, dev, H21b only; nothing here can enter the UniAD read, and H27 is not read here.
- **Family choice.** More than 30 rows from j40 to j109 changed how one layer's frames are summarised, and all lost PedestriansOnRoad the same way. This family keeps m15's summary (the 50-frame window mean) and changes how layers are combined. Similarity network fusion (SNF; Wang et al. 2014, not yet checked against the citation ledger) builds one affinity network per layer and lets the networks correct each other: each layer's affinity is diffused through its own sparse k-nearest-neighbour kernel over the mean of the other layers' affinities, so a pair stays similar only where the other layers agree. The nearest earlier rows concatenate layers before one Ward tree: m08 (L5+L8+L20, sprint pool and H21) and m19 (layers picked by probe AUROC); m40 pools axes from two layers. None fused per-layer networks, and none of these ran on H21b (`grep -i` for fusion, SNF and cross-diffusion found nothing on 2026-12-12).
- **Recipe.** `src/discovery/j113_snf.py`. Each of `driving_queries` L5, L8, L10 and L20 in `results/savio/f2d-h21b/pool/cache-w50.npz` gets its own m15-style space by j91's `m15_points` at that layer (the 50-frame window mean, standardised, PCA 32 fitted on all 593 routes, scores standardised); L8's is m15's exact input. Among the 174 failing routes, per layer: the scaled exponential kernel of SNFtool's `affinityMatrix` (Gaussian density of the Euclidean distance with sd mu times (mean distance of i to its k nearest + the same for j + d_ij) / 3), then P with the self-similarity kept (off-diagonal row divided by twice its sum, diagonal 1/2, symmetrised) and the sparse kernel S (each row's k largest entries of P, itself included, rescaled to sum 1). Twenty iterations of P_v ← S_v (mean of P_u over u ≠ v) S_vᵀ, each renormalised; the fused affinity is the layers' mean, renormalised, plus I/2. k 20 (about a tenth of the failing routes, the authors' rule of thumb), mu 0.5, t 20. Average linkage on the distance 1 − fused (it merges the two groups of highest mean fused affinity), cut on m15's schedule (2, 3, 5, then 6, 7, ... until 10 distinct axes, `cache_methods.axes_from_partitions`), largest first within a cut. Pooled source first, then whole-route L8 (m23's order, as j59 to j109). Layers, k, mu, t, linkage and cut schedule were committed in `ddae1bf` before any H21b output. No dependency added (numpy, scipy). Tests: `tests/test_j113_snf.py` (4 pass: in three planted views of 60 routes, a 10-route group shared by all views, each view losing two different members of it to the background and holding its own 10-route group, is recovered exactly as the second cut-2 axis in 5 of 5 draws, while Ward on any one view never holds it; kernel, P and S are symmetric where they should be, with P's diagonal 1/2 and S's rows summing to 1 over k entries; fusion is symmetric, deterministic, has diagonal 1 and its change per iteration falls below 1e-6; axes failing-only, deterministic and distinct). `m15_points` gained a `layer` argument whose default keeps every earlier caller unchanged.
- **Label-free checks** printed by the script before scoring: Ward on the L8 points must reproduce `m15-source.json` exactly (the script stops otherwise); the relative change of the layers' mean P per iteration (convergence); per pair of layers the Spearman of their distances and the overlap of each route's 20 nearest neighbours, and each layer's distance Spearman with the fused distance; group sizes per cut 2 to 12 and the number of groups of 2 routes or fewer (near-singletons); best-match Jaccard of the source to Ward on each layer alone (m03 at that layer) and both ways to m15's axes; stability over 5 random 80% subsamples of the failing routes (SNF refitted); j65's co-membership checks against m15's points beside Ward's yardstick. `match.py` gives best-match Jaccard both ways to m15's source and to m23's axes.
- **Pool and scoring** exactly as `results/h21/j98/commands.sh`: `sprint_score.py`, gaps CustomObstacles, Wall, PedestriansOnRoad, the six decoys, 2,000 replicates, manifest `results/h21/j18/manifest-pair-fixed.json` (pair without `-sNN`), rivals B3-behaviour (primary) and m23, B3-infraction reported, rank-averaged by `score_views.py`. Also reported, descriptive only: the floor-ratio margin over m23 (freeze-rule candidate B, by `floor.py`). Outputs `results/h21/j113/`. The tried count starts at 295.
- **Rules fixed now.** Lead = a row whose rank-averaged difference from m23 has its 95% pair-bootstrap interval above zero. A lead is frozen in a committed `results/h21/j113/heldout-protocol.md` and the section stops; this worker does not score H27. A try after j113 runs only if no earlier try is a lead, changes one thing, and takes its reason from label-free output or the scores already read; its row is committed before its score. Stop early when two tries sit at or below m23 with intervals including or below zero and no label-free sign of a different grouping. The per-unit median margin is not used to pick anything (`results/h21/median-reversal/report.md`).

| id | date | pool | mechanism | score (CustomObstacles / Wall / PedestriansOnRoad) | minus B3-behaviour / minus m23 [95%] | methods tried |
|---|---|---|---|---|---|---|
| j113 | 2026-12-12 | H21b | `j113_snf.py` defaults: four layers (L5, L8, L10, L20 of `driving_queries`, 50-frame window mean), each in its own m15-style standardised PCA 32 space; SNF over the 174 failing routes, k 20, mu 0.5, 20 iterations; average linkage on 1 − fused at cuts 2, 3, 5, ..., largest first, distinct, first 10; pooled source first, then whole-route L8. Label-free output before scoring: Ward on the L8 points reproduces `m15-source.json` (gate passed); the relative change per iteration falls every step, 0.047 at iteration 1, 0.0053 at 5, 0.00058 at 10 and 1.1e-5 at 20, so the diffusion converged; the layers agree on overall geometry (distance Spearman 0.87 to 0.95, highest L5-L8 0.949, lowest L5-L20 and L10-L20 0.869) but share only 55% to 69% of each route's 20 nearest neighbours (highest L8-L10 0.693, lowest L5-L20 0.546), so there is local disagreement for fusion to settle; the fused affinity is sparse (off-diagonal quantiles 0, 10, 25, 50, 75, 90, 100%: 1.6e-5, 1.3e-4, 2.7e-4, 6.7e-4, 1.8e-3, 6.1e-3, 0.159) and its distance has Spearman 0.31 to 0.35 with each layer's distance; group sizes at cut 2 134, 40; cut 3 87, 47, 40; cut 5 47, 40, 36, 30, 21; cut 12 21, 21, 20, 20, 19, 17, 14, 11, 9, 8, 7, 7, so **no group of 2 or fewer routes at any cut from 2 to 12, and the smallest at cut 12 has 7**; source sizes 134, 40, 87, 47, 36, 30, 21, 32, 15, 16 (cuts 2, 2, 3, 3, 5, 5, 5, 6, 6, 7; every failing route in some axis, 134 in two or more); best-match Jaccard of the source to Ward on one layer alone, median (max) L5 0.27 (0.73), L8 0.33 (0.77), L10 0.36 (0.72), L20 0.29 (0.72), so the fused grouping re-reads no single layer; stability over 80% subsamples median 0.83 (per axis 0.58, 1.00, 0.69, 0.95, 0.96, 0.73, 0.73, 0.88, 0.47, 0.35); Spearman of co-membership distance with route-mean distance 0.33 (Ward yardstick 0.59), with Ward's (m15's) co-membership 0.29, so no collapse and a grouping unlike m15's; best-match Jaccard of the source to m15's axes 0.77, 0.50, 0.70, 0.35, 0.30, 0.23, 0.17, 0.50, 0.27, 0.13; m15's axes in the source: 167 → 0.73, 7 → 0.22, 159 → 0.68, 8 → 0.25, 139 → 0.77, 20 → 0.50, 4 → 0.27, 3 → 0.09, 120 → 0.70, 19 → 0.50, so **m15's 7-, 8-, 4- and 3-route groups are absent**; pooled 134, 166, 40, 8, 87, 47, 12, 36, 30, 21 (source axes 1 to 7 and whole-route L8 axes 1, 2, 4; L8's 154-, 116- and 38-route axes skipped as 0.8-or-more matches of kept axes); pool to m23's axes 0.84, 0.95, 0.95, 1.00, 0.57, 0.33, 1.00, 0.23, 0.26, 0.18; m23's axes matched in the pool at 0.95, 0.25, 1.00, 0.17, 1.00, 0.84, 0.50, 0.95, 0.09, 0.62 (its m15 axes of 7, 8 and 4 routes missing, its 20-route axis at 0.50, its L8 axes present). 4.1 s wall-clock (measured) | 0.284 (0.223 / 0.529 / 0.098); rank-averaged 0.190 (per unit 0.207 / 0.283 / 0.078, m23 0.189 / 0.351 / 0.325); failing-only chance 0.124; recall at 0.5 0.33; decoy hit rate 0.0; floor ratio 1.313 against m23's 2.107 (descriptive); scored by worker 20261212-000900-32138 and rerun by 20261212-043508-1186, reports byte-identical | top-10: +0.131 [+0.026, +0.300], p 0.005 / −0.111 [−0.271, +0.042], p 0.824; rank-averaged: +0.074 [+0.022, +0.149] / −0.099 [−0.233, +0.018]; floor-ratio margin over m23 −0.794 [−1.544, +0.143] (descriptive) | 295 + 1 |
| j114 | 2026-12-12 | H21b | `j113_snf.py --group diffusion`: j113 with one change, the grouping. Ward on the fused affinity's diffusion coordinates (j78's `diffusion_coordinates`: the walk D⁻¹W on the fused affinity, its 10 largest nontrivial eigenvectors, t 1), at m15's cut schedule, instead of average linkage on 1 − fused; layers, spaces, kernel, k, mu, iterations, cut schedule, distinctness, first 10 and pool as j113. Reason, from j113's label-free output: the fused affinity is sparse (three quarters of the off-diagonal pairs below 0.0018, the largest 0.159), so 1 − fused lies between 0.84 and 1 and three quarters of the pairs sit within 0.002 of 1; average linkage then merges on group means of nearly constant values, and j113's first cut-2 and cut-3 axes held up in only 0.58 and 0.69 of 80% subsamples. The SNF authors group the fused network spectrally (SNFtool's spectralClustering, on the same W with its diagonal); Ward on the walk's diffusion coordinates is the nested-cut form of that, and the brief named Ward on a spectral embedding as the alternative. Coordinates 10 and t 1 are j78's defaults, not chosen here. Known exposure: this worker had read j91's to j109's post hoc readings that m15's small groups carry PedestriansOnRoad, and j113's score; the change was chosen from the sparse affinity and the stability of the top axes, not to recover small groups, but the row is not blind to those readings. Synthetic check (`tests/test_j113_snf.py`): in the planted views this grouping's second cut-2 axis holds only members of the shared group, all 10 in 3 of 5 draws and 9 and 7 in the other two, so it is softer there than average linkage (10 in 5 of 5). Label-free output before scoring: Ward on the L8 points reproduces `m15-source.json` (gate passed); fusion, layer agreement and fused affinity as j113 (same settings); diffusion eigenvalues 0.945, 0.934, 0.916, 0.894, 0.880, 0.865, 0.849, 0.843, 0.834, 0.831, then 0.824, 0.820, so no eigengap; group sizes at cut 2 154, 20; cut 3 146, 20, 8; cut 5 113, 23, 20, 10, 8; cut 12 29, 21, 20, 19, 18, 18, 12, 10, 8, 8, 6, 5, so no group of 2 or fewer routes at any cut from 2 to 12; source sizes 154, 20, 146, 8, 113, 23, 10, 92, 21, 12 (cuts 2, 2, 3, 3, 5, 5, 5, 6, 6, 7; every failing route in some axis, 166 in two or more); best-match Jaccard of the source to Ward on one layer alone, median (max) L5 0.76 (1.00), L8 0.78 (1.00), L10 0.78 (1.00), L20 0.76 (0.92); stability over 80% subsamples median 0.77 (per axis 0.83, 0.67, 0.89, 1.00, 0.72, 0.58, 0.10, 0.82, 1.00, 0.78; j113 0.83); Spearman of co-membership distance with route-mean distance 0.33 (Ward yardstick 0.59), with Ward's (m15's) co-membership 0.72 (j113 0.29), so no collapse (under 0.9) but a grouping much nearer m15's than j113's; best-match Jaccard of the source to m15's axes 0.90, 1.00, 0.95, 1.00, 0.86, 0.50, 0.08, 0.70, 0.17, 0.60; m15's axes in the source: 167 → 0.84, 7 → 0.30, 159 → 0.84, 8 → 1.00, 139 → 0.95, 20 → 1.00, 4 → 0.17, 3 → 0.13, 120 → 0.86, 19 → 0.50, so **m15's 8- and 20-route groups are exact, its 7-, 4- and 3-route groups absent**; source to j113's source 0.25 to 0.87; pooled 154, 20, 8, 154, 8, 12, 113, 116, 23, 38 (source axes 1, 2, 4, 5, 6 and whole-route L8 axes 2 to 6; source axis 3 and L8's 166-route axis skipped as 0.8-or-more matches of the source's 154); pool to m23's axes 0.84, 1.00, 1.00, 0.88, 1.00, 1.00, 0.68, 1.00, 0.30, 1.00; m23's axes matched in the pool at 0.88, 0.30, 1.00, 1.00, 1.00, 1.00, 1.00, 1.00, 0.17, 0.62, so the pool holds 6 of m23's 10 axes exactly (both 8-route axes, the 12, 116, 20 and 38) and lacks its 7-, 4- and 5-route axes; pool to j113's pool 0.17 to 1.00. 2.4 s wall-clock (measured) | 0.308 (0.210 / 0.529 / 0.185); rank-averaged 0.192 (per unit 0.184 / 0.310 / 0.084, m23 0.189 / 0.351 / 0.325); failing-only chance 0.122; recall at 0.5 0.33; decoy hit rate 0.0; floor ratio 1.595 against m23's 2.107 (descriptive) | top-10: +0.156 [+0.015, +0.329], p 0.011 / −0.086 [−0.253, +0.025], p 0.908; rank-averaged: +0.077 [+0.003, +0.160] / −0.096 [−0.229, −0.006]; floor-ratio margin over m23 −0.512 [−1.244, +0.028] (descriptive) | 295 + 2 |

**Stopped after j114 (2 of 5 tries; 295 + 2 = 297 methods tried).** No lead: neither row's rank-averaged difference from m23 has its interval above zero (j113 −0.099 [−0.233, +0.018], j114 −0.096 [−0.229, −0.006], wholly below zero, measured). The stop rule holds. j113 (average linkage on 1 − fused) made a grouping unlike m15's (co-membership Spearman with Ward's 0.29) and re-read no single layer; it kept Wall's top-10 at m23's level (0.529) and lost PedestriansOnRoad (top-10 0.098 against 0.444), as j71 to j109 did. j114 (Ward on the fused affinity's diffusion coordinates) moved back towards m15 (0.72): its source holds m15's 8- and 20-route groups exactly and its pool holds 6 of m23's 10 axes exactly. Its PedestriansOnRoad top-10 rose to 0.185, but its rank-averaged scores stay below m23's on all three units (0.184 / 0.310 / 0.084 against 0.189 / 0.351 / 0.325). Both rows lack m15's 7-, 4- and 3-route groups (best 0.30 or less). The label-free output gives no sign of a different grouping left to try: with the same fused affinity, the two groupings have no group of 2 or fewer routes at any cut from 2 to 12, the diffusion spectrum has no gap, and the layers' distances agree at Spearman 0.87 to 0.95, so the views share most of their geometry and there is little for fusion to add. The moves left are a smaller k (each route's sparse kernel keeps its 20 nearest, so a group much smaller than 20 cannot stay apart; chosen now, it would be chosen because the scores show m15's small groups carry PedestriansOnRoad, so it fits the score), other layer sets, mu or t, which the label-free output does not single out. Nothing is frozen, there is no `heldout-protocol.md`, and H27 was not read. Report: `results/h21/j113/report.md`.

### Exploratory, H21b pool, laptop j118+ (2026-12-12), vision-coupled canonical variates of L8 (regularised CCA), rows written before any score

Laptop worker 20261212-000905-20301. One family, at most 5 tries (j118 to j122; a parallel worker uses j113 to j117, and the orchestrator reconciles the count). Exploratory, dev, H21b only; nothing here can enter the UniAD read, and H27 is not read here.
- **Family choice.** Finding 1 says captions beat behaviour because they read the visible inserted objects, while m15's points (`driving_queries` L8 window) mix what the planner sees with how the car moves. Canonical correlation analysis (CCA; Hotelling 1936, not yet checked against the citation ledger) finds pairs of directions, one in each of two spaces, whose scores correlate most across routes. Fitted between `vision_bridge` (the perception input to the language model) and m15's own points, the L8-side canonical variates are the part of L8 that moves with what the camera shows; grouping on them alone drops the L8 directions no vision direction explains. **This family has been tried before:** j32 and j33 (2026-12-01, `results/h21/j28/report.md`) fit ridge CCA between the same two sites, kept a fixed 8 pairs, grouped on the mean of both sides' standardised variates and pooled behind whole-route L8 (rank-averaged minus m23 −0.083 [−0.225, +0.021] and −0.086 [−0.230, +0.031]). j32's strongest pair was mostly ego-motion (kinematic R² 0.72). j118 differs in four ways: it keeps the L8 side only, it uses m15's exact points (standardised PCA scores, so the ridge only rescales and the directions are plain CCA's), the pair count comes from a permutation null instead of a fixed 8, and the source goes first in the pool.
- **Recipe.** `src/discovery/j118_rcca.py`. X is `vision_bridge`'s 50-frame window mean from `results/savio/f2d-h21b/pool/cache-w50.npz` (shape 593 × 3 summaries × 896: one site vector, no layer axis, so m15's code path `cache_methods.activations` takes the window summary directly), standardised, PCA 32 on all 593 routes, scores standardised. Y is m15's points (j91's `m15_points`). Ridge CCA on all 593 routes, ridge 0.1 of the mean variance (j32's `j28_scene.inverse_sqrt`). k = every pair whose score correlation is above the 95th percentile of the largest correlation over 200 row permutations of X (seed 0), at least 1. The L8 scores on those k pairs are standardised over all routes; Ward on the 174 failing routes at m15's cut schedule (2, 3, 5, then 6, 7, ... until 10 distinct axes, `cache_methods.axes_from`); pooled source first, then whole-route L8. No dependency added. Tests: `tests/test_j118_rcca.py` (3 pass: on a planted 2-dim shared signal holding three failing groups plus a larger Y-only signal that splits them, the permutation rule keeps k 2 and Ward on the scores recovers the three groups exactly in 3 of 3 draws, while Ward on Y does not and keeping every pair does not; on whitened inputs the ridge changes no correlation or score, and keeping every pair is a rotation of Y; axes failing-only, deterministic, distinct, 10, and cut 2 partitions the failing routes).
- **Label-free checks** printed by the script before scoring: Ward on m15's points must reproduce `m15-source.json` exactly (the script stops otherwise); the 32 canonical correlations, the permutation threshold and k; per pair the 5-fold R² of B3-behaviour's nine kinematic features on its L8 score, kept against dropped; Ward group sizes at cuts 2 to 12 (the near-singleton check); axis sizes; stability over 5 random 80% subsamples of all routes (CCA and k refitted, PCA kept, best-match Jaccard on the kept failing routes); best-match Jaccard both ways to m15's axes; j65's co-membership checks against m15's points beside Ward's yardstick. `match.py` gives best-match Jaccard to m23's axes and to j32's source.
- **Pool and scoring** exactly as `results/h21/j98/commands.sh` (`results/h21/j118/commands.sh`): `sprint_score.py`, gaps CustomObstacles, Wall, PedestriansOnRoad, the six decoys, 2,000 replicates, manifest `results/h21/j18/manifest-pair-fixed.json` (pair without `-sNN`), rivals B3-behaviour (primary) and m23, B3-infraction reported, rank-averaged by `score_views.py`. Also reported, descriptive only: the floor-ratio margin over m23 (freeze-rule candidate B, by `floor.py`). Outputs `results/h21/j118/`. The tried count starts at 297 (reconciled after parallel j113–j114), so j118 is try 298.
- **Rules fixed now.** Lead = a row whose rank-averaged difference from m23 has its 95% pair-bootstrap interval above zero. A lead is frozen in a committed `results/h21/j118/heldout-protocol.md` and the section stops; this worker does not score H27. A try after j118 runs only if no earlier try is a lead, changes one thing, and takes its reason from label-free output or the scores already read; its row is committed before its score. Stop early when two tries sit at or below m23 with intervals including or below zero and no label-free sign of a different grouping. j32 and j33 count as two such tries of this family, so a try after j118 needs a label-free sign that j118's grouping differs from j32's and m15's in a way one change can act on. The per-unit median margin is not used to pick anything (`results/h21/median-reversal/report.md`).

| id | date | pool | mechanism | score (CustomObstacles / Wall / PedestriansOnRoad) | minus B3-behaviour / minus m23 [95%] | methods tried |
|---|---|---|---|---|---|---|
| j118 | 2026-12-12 | H21b | `j118_rcca.py` defaults: ridge CCA (ridge 0.1 of the mean variance) between `vision_bridge`'s 50-frame window mean (standardised, PCA 32, scores standardised) and m15's points, fitted on all 593 routes; k = the pairs above the 95th percentile of the largest correlation over 200 row permutations of X; the L8 scores on those k pairs, standardised; Ward on the 174 failing routes at m15's cut schedule; pooled source first, then whole-route L8. Recipe committed before any H21b output (`40a0780`, previous worker); the label-free run was repeated by this worker and matches the previous worker's uncommitted output byte for byte. Label-free output before scoring: Ward on m15's points reproduces `m15-source.json` (gate passed); canonical correlations 0.983, 0.972, 0.956, 0.943, 0.934 for pairs 1 to 5, 0.477 at pair 20, 0.424 at pair 21, 0.003 at pair 32; permutation threshold 0.465, so **k = 20 of 32** (19 in each of the 5 subsamples); the 5-fold kinematic R² of pair 1's L8 score is 0.725 and of pairs 2 to 20 at most 0.119 (kept median 0.041, dropped 0.005), so **the strongest vision-coupled pair is ego-motion, as j32's was**, and the kept part is not less about motion than the dropped part; Ward group sizes at cut 2 166, 8; cut 3 130, 36, 8; cut 5 122, 32, 8, 8, 4; cut 12 39, 34, 22, 19, 14, 10, 8, 8, 8, 6, 4, 2, so no group under 4 routes at cuts 2 to 11 and one 2-route group at cut 12; source sizes 166, 8, 130, 36, 122, 32, 8, 4, 114, 8 (cuts 2, 2, 3, 3, 5, 5, 5, 5, 6, 6); stability over 80% subsamples median 0.90 (per axis 1.00, 1.00, 0.93, 0.90, 0.88, 1.00, 0.29, 1.00, 0.87, 1.00); Spearman of co-membership distance with route-mean distance 0.32 (Ward yardstick 0.59), with Ward's (m15's) co-membership 0.60, so **the grouping is close to m15's**; best-match Jaccard of the source to m15's axes 0.07 to 1.00; m15's axes in the source: 167 → 0.91, 7 → 0.57, 159 → 0.96, 8 → 1.00, 139 → 0.89, 20 → 0.62, 4 → 1.00, 3 → 0.38, 120 → 0.81, 19 → 0.23, so m15's 8- and 4-route groups are present exactly (source axes 2 and 8) and its 7-route group only in part; source to j32's source 0.14 to 0.94, j32's source axes in this source 0.20 to 0.94; pooled 166, 8, 8, 130, 36, 12, 116, 38, 8, 5 (source axes 1, 2, 3, 4, 7 and whole-route L8 axes 2, 4, 5, 6, 7; source axes 5 and 6 and L8 axes 1 and 3 skipped as 0.8-or-more matches; source axis 8, m15's exact 4-route group, falls outside the 10); pool to m23's axes 0.91, 1.00, 1.00, 0.75, 0.68, 1.00, 1.00, 1.00, 0.25, 1.00; m23's axes matched in the pool at 0.91, 0.25, 1.00, 1.00, 1.00, 1.00, 0.56, 1.00, 0.11, 1.00 (its m15 axes of 7, 20 and 4 routes missing or partial); pool to j32's pool 0.23 to 1.00. 6.1 s wall-clock (measured) | 0.308 (0.210 / 0.529 / 0.184); rank-averaged 0.212 (per unit 0.191 / 0.312 / 0.132, m23 0.189 / 0.351 / 0.325); failing-only chance 0.122; recall at 0.5 0.33; decoy hit rate 0.0; floor ratio 1.909 against m23's 2.107 (descriptive) | top-10: +0.156 [+0.006, +0.305], p 0.021 / −0.087 [−0.271, +0.034], p 0.823; rank-averaged: +0.096 [+0.019, +0.184] / −0.077 [−0.219, +0.017]; floor-ratio margin over m23 −0.198 [−0.975, +0.382] (descriptive) | 297 + 1 |

**Stopped after j118 (1 of 5 tries; 297 + 1 = 298 methods tried, reconciled after parallel j113–j114).** No lead: j118's rank-averaged difference from m23 is −0.077 [−0.219, +0.017] (measured), so its interval includes zero. The stop rule holds. With j32 and j33 counted as this family's first two tries, j118 is the third at or below m23 with an interval including zero, and its label-free output shows no different grouping for one change to act on. The vision-coupled part of L8 is 20 of its 32 directions, and Ward on it gives back m15's grouping (co-membership with Ward's 0.60; j98 0.28, j109 0.11): m15's 167-, 159-, 139-, 120-, 8- and 4-route groups are in the source at 0.81 to 1.00, and its 7-route group at 0.57. The strongest vision-coupled pair is ego-motion (kinematic R² 0.725), so the premise that the vision-coupled part of L8 is the part without motion does not hold on this cache. j118 is above B3-behaviour (rank-averaged +0.096 [+0.019, +0.184]) and its PedestriansOnRoad top-10 (0.184) is above j32's (0.156), but it stays well below m23's (0.444). The changes left would move j118 toward m23 itself, for example a pool order that keeps m15's exact 4-route group (source axis 8, outside the 10). That picks a knob after the score and tests nothing new. Nothing is frozen, there is no `heldout-protocol.md`, and H27 was not read. Report: `results/h21/j118/report.md`.

### Exploratory, H21b pool, laptop j123+ (2026-12-12), agglomerative information bottleneck over quantised frames, rows written before any score

Laptop worker 20261212-043519-16806, resumed from the saved branch of worker 20261212-000942-21244 (its recipe commit `cc35d01`, merged here as `b8b31e2`). One family, at most 5 tries (j123 to j127; parallel workers use j113 to j117 and j118 to j122, and the orchestrator reconciles the count). Exploratory, dev, H21b only; nothing here can enter the UniAD read, and H27 is not read here.
- **Family choice.** j108 and j109 quantised frames into codewords and grouped the routes' codeword bags by LDA topics (one seeded fit per cut) or by Ward on square-root frequencies (squared Hellinger distance). Both lost PedestriansOnRoad. The agglomerative information bottleneck (aIB; Slonim and Tishby 1999, not in `upstream-99p/docs/CITATION_AUDIT.md`, so unverified) treats each route as a distribution p(c | route) over codewords and builds one deterministic tree: at each step it merges the two clusters whose merge loses the least mutual information I(cluster; codeword). That loss is the two clusters' total mass times their mass-weighted Jensen-Shannon divergence, in bits, so it is at most 1 bit per unit of merged mass. It differs from j109 in the merge cost (bits of codeword information, not squared distance between group centres) and from j108 in being one tree with no seed after the codebook. The codebook also differs: it is fitted on every valid frame of all 593 routes, not on the failing routes' frames only. `grep` for information bottleneck, aIB, Slonim and Tishby found no earlier row (2026-12-12); `docs/research/literature-review.md` cites only Gondek and Hofmann's conditional information bottleneck, which is not used here.
- **Recipe.** `src/discovery/j123_aib.py`. Cache keys (checked on the files, 2026-12-12): `results/savio/f2d-h21b/pool/frames.npz` `frames` (593, 4, 50, 896) float16 with `layers` [5, 8, 10, 20], `site` `driving_queries`, `n_frames` 21 to 50, `route_id`, `meta`; `results/savio/f2d-h21b/pool/cache-w50.npz` `driving_queries` (593, 3, 24, 896), index 1 of axis 1 the 50-frame window mean (`cache_methods.SUMMARY["window"]`), layer 8, `route_id`, `meta` (`success`). Each valid frame, `frames[:, layers.index(8), 50 − n_frames:]`, is put in m15's space by j51's `m15_frame_clouds` (m15's standardise, PCA 32 and score standardise, fitted in float32 on the window means). The script stops unless both files agree on routes and outcomes, the frame space's route points equal m15's points (within 1e-3), and Ward on m15's points reproduces `m15-source.json` exactly. k-means (128 codewords, `n_init` 4, seed 0) on all 29,279 frames of the 593 routes gives the codebook; 128 is the size j108's seed-agreement rule picked, and it is fixed, not tuned. Each failing route is its frequency of frames per codeword, with mass 1/174. Greedy aIB on the 174 failing routes gives 173 merges, each the active pair of least information loss (ties to the lowest index pair). The tree is cut on m15's schedule (`cache_methods.axes_from_partitions`: cuts 2, 3, 5, then 6, 7, ... until 10 distinct axes, largest first within a cut). Pooled source first, then whole-route L8 (m23's order, as j59 to j109). numpy and scipy, with sklearn's `KMeans` for the codebook; no dependency added. The recipe was committed in `cc35d01` before any H21b output. Tests: `tests/test_j123_aib.py` (4 pass: routes drawn from 3 known overlapping codeword distributions, 30, 12 and 5 routes, are recovered exactly at cut 3 in 5 of 5 draws; the Jensen-Shannon merge cost equals a brute-force I(cluster; codeword) loss for every pair of 5 clusters with unequal masses and a zero cell, and the information left after each merge is the total minus the summed costs; each merge is the cheapest pair left; the source is deterministic, holds failing routes only, and is unchanged when passing routes' bags are scrambled).
- **Label-free checks** printed by the script before scoring: the three gates above; codeword use over the failing routes (as j108); the Spearman of the pairwise Jensen-Shannon divergence between routes with the distance between their m15 points; I(route; codeword); per cut 2 to 12 the group sizes, the groups of 1 or 2 routes (near-singletons) and the share of I(route; codeword) the clusters keep; the last 12 merge costs; axis sizes; stability over 5 random 80% subsamples of the failing routes (codebook refitted on the kept routes' frames); best-match Jaccard both ways to m15's axes; j65's co-membership checks against m15's points beside Ward's yardstick, and the co-membership Spearman with m23; and, report only, the source at codebook sizes 32, 64 and 256. `match.py` gives best-match Jaccard to m23's axes.
- **Pool and scoring** exactly as `results/h21/j98/commands.sh`: `sprint_score.py`, gaps CustomObstacles, Wall, PedestriansOnRoad, the six decoys, 2,000 replicates, manifest `results/h21/j18/manifest-pair-fixed.json` (pair without `-sNN`), rivals B3-behaviour (primary) and m23, B3-infraction reported, rank-averaged by `score_views.py`. Also reported, descriptive only: the floor-ratio margin over m23 (freeze-rule candidate B, by `floor.py`). Outputs `results/h21/j123/`. The tried count starts at 298 (reconciled after parallel j113–j114 and j118).
- **Rules fixed now.** Lead = a row whose rank-averaged difference from m23 has its 95% pair-bootstrap interval above zero. A lead is frozen in a committed `results/h21/j123/heldout-protocol.md` and the section stops; this worker does not score H27. A try after j123 runs only if no earlier try is a lead, changes one thing, and takes its reason from label-free output or the scores already read; its row is committed before its score. Stop early when two tries sit at or below m23 with intervals including or below zero and no label-free sign of a different grouping. The per-unit median margin is not used to pick anything (`results/h21/median-reversal/report.md`).

| id | date | pool | mechanism | score (CustomObstacles / Wall / PedestriansOnRoad) | minus B3-behaviour / minus m23 [95%] | methods tried |
|---|---|---|---|---|---|---|
| j123 | 2026-12-12 | H21b | `j123_aib.py` defaults: every valid frame of all 593 routes in m15's space (29,279 frames); k-means codebook of 128, seed 0; each failing route a distribution over codewords, mass 1/174; greedy aIB (merge of least I(cluster; codeword) loss, mass-weighted Jensen-Shannon) on the 174 failing routes; one tree cut on m15's schedule (2, 3, 5, ...), largest first, distinct, first 10; pooled source first, then whole-route L8. Label-free output before scoring: all three gates passed (frame space's route points within 0.000111 of m15's; Ward reproduces `m15-source.json`); the failing routes hold 8,329 frames and use 125 of the 128 codewords; failing routes per codeword 1, 3, 5, 10, 18, 26, 45 (0, 10, 25, 50, 75, 90, 100%), 6 codewords held by one route only, the share of a codeword's frames in its main route median 0.25 (90% 0.72); run length 1, 1, 1, 2, 3, 5, 50 frames; distinct codewords per route median 9 (1 to 21); Spearman of the Jensen-Shannon divergence between routes with m15's point distance 0.48, so the distributions are not a re-reading of the mean; I(route; codeword) 4.17 bits; **share of it kept 0.17, 0.28, 0.42, 0.59, 0.63 at cuts 2, 3, 5, 10, 12**; last 12 merge costs 0.073 to 0.705 bits, each at most 1.6 times the one before, so the tree shows no single natural cut; group sizes at cut 2 104, 70; cut 3 70, 64, 40; cut 5 44, 40, 33, 31, 26; cut 12 23, 20, 18, 16, 15, 15, 14, 13, 12, 12, 8, 8, so **no group under 8 routes at any cut from 2 to 12** and the tree splits the routes evenly, as j108's topics did and unlike m15's 167 and 7 at cut 2; only cuts 2, 3, 5 and 6 were needed; source sizes 104, 70, 64, 40, 44, 33, 31, 26, 23, 21 (every failing route in two or more axes); stability over 80% subsamples median 0.51 (per axis 0.62, 0.56, 0.54, 0.90, 0.42, 0.46, 0.42, 0.50, 0.55, 0.44), close to j108's 0.47; Spearman of co-membership distance with route-mean distance 0.09 (Ward yardstick 0.59), with Ward's (m15's) co-membership −0.01, with m23's co-membership 0.03, so no collapse and a grouping unlike m15's and m23's; best-match Jaccard of the source to m15's axes 0.19 to 0.62; m15's axes in the source: 167 → 0.62, 7 → 0.22, 159 → 0.57, 8 → 0.24, 139 → 0.46, 20 → 0.50, 4 → 0.11, 3 → 0.12, 120 → 0.45, 19 → 0.21, so m15's 7-, 8-, 4- and 3-route groups are absent; source to j108's source 0.16 to 0.63, to j109's source 0.31 to 0.97; codebook size, report only: at 32, 64 and 256 codewords the chosen axes are matched at 0.19 to 0.71, 0.17 to 0.93 and 0.29 to 0.83, the kept share at cut 5 is 0.48, 0.44 and 0.41, and m15's 7-, 8-, 4-route groups reach at most 0.30, 0.47 and 0.22 at any size; pooled 104, 166, 70, 8, 64, 40, 12, 44, 116, 33 (source axes 1 to 6 and whole-route L8 axes 1, 2, 4, 5); pool to m23's axes 0.62, 0.95, 0.49, 1.00, 0.42, 0.95, 1.00, 0.34, 1.00, 0.24; m23's axes matched in the pool at 0.95, 0.25, 1.00, 0.24, 1.00, 1.00, 0.50, 0.95, 0.06, 0.62 (its m15 axes of 7, 8 and 4 routes missing and of 20 partial, its L8 axes present). 15 s wall-clock with the tests, under a load average near 10 (measured) | 0.274 (0.210 / 0.529 / 0.082); rank-averaged 0.174 (per unit 0.177 / 0.271 / 0.074, m23 0.189 / 0.351 / 0.325); failing-only chance 0.125; recall at 0.5 0.33; decoy hit rate 0.0; floor ratio 1.236 against m23's 2.107 (descriptive) | top-10: +0.122 [+0.012, +0.297], p 0.011 / −0.121 [−0.288, +0.033], p 0.847; rank-averaged: +0.058 [+0.014, +0.139] / −0.114 [−0.243, +0.007]; floor-ratio margin over m23 −0.871 [−1.542, +0.051] (descriptive). Scored in 3.3 s (measured). No lead | 298 + 1 |
| j124 | 2026-12-12 | H21b | `j123_aib.py --size 16`: j123 with one change, the codebook has 16 codewords instead of 128; frames, frame space, codebook seed and fit on all 593 routes' frames, uniform route mass, aIB tree, cut schedule, distinctness, first 10 and pool as j123. Reason, from j123's label-free output and a label-free scout after its score (`results/h21/j123/j124_scout.py`, rule committed in `1997453` before it ran, output `j124-scout.txt`, activations and pass/fail only): each route's distribution over 128 codewords rests on 21 to 50 frames (median 9 distinct codewords), and j123's grouping moved with the subsample (0.51). The rule: take the size among 16, 32 and 64 whose grouping stability (mean of codebook-seed stability over seeds 1 and 2 and 80% subsample stability) beats 128's by at least 0.10, with a lower split-half noise ratio; otherwise stop. Measured at 16, 32, 64, 128: grouping stability 0.665, 0.616, 0.580, 0.541 (codebook seed 0.634, 0.586, 0.601, 0.575; subsample 0.697, 0.646, 0.559, 0.507); split-half ratio (median Jensen-Shannon divergence between a route's even- and odd-frame halves over that between different routes' halves) 0.049, 0.052, 0.064, 0.082, so the rule picks 16. Caveats on the scout: the split-half ratio is low at every size because adjacent frames share codewords, so it does not show that noise dominates; and the share of routes whose odd half is nearest their own even half falls from 0.655 at 128 to 0.586 at 16, so routes are less distinct at 16. Known exposure: this worker had read j98's and j109's post hoc readings that m15's small groups carry PedestriansOnRoad, and j123's report-only sensitivity printed m15's small groups at 32, 64 and 256 codewords (at most 0.30, 0.47, 0.22); 16 was not among them, and the size came from the committed stability rule, but the row is not blind to that reading. Label-free output before scoring: all three gates passed; all 16 codewords used by the failing routes; failing routes per codeword median 60.5 (3 to 137); run length 1, 1, 1, 1, 3, 6, 50 frames; distinct codewords per route median 6 (1 to 11); Spearman of the Jensen-Shannon divergence with m15's point distance 0.53; I(route; codeword) 1.71 bits; share kept 0.28, 0.44, 0.57, 0.73, 0.76 at cuts 2, 3, 5, 10, 12; last 12 merge costs 0.022 to 0.476 bits; group sizes at cut 2 145, 29; cut 3 83, 62, 29; cut 5 63, 62, 20, 20, 9; cut 12 25, 21, 20, 20, 17, 14, 14, 13, 10, 9, 6, 5, so no group of 1 or 2 routes at any cut from 2 to 12 (smallest 5) and the split is less even than j123's; source sizes 145, 29, 83, 62, 63, 20, 20, 9, 52, 10 (cuts 2, 2, 3, 3, 5, 5, 5, 5, 6, 6); stability over 80% subsamples median 0.70 (per axis 0.92, 0.64, 0.71, 0.76, 0.58, 0.69, 0.52, 0.88, 0.68, 0.19; j123 0.51); Spearman of co-membership distance with route-mean distance 0.32 (Ward yardstick 0.59), with Ward's (m15's) co-membership 0.25, with m23's 0.08, so no collapse; best-match Jaccard of the source to m15's axes 0.07 to 0.83; m15's axes in the source: 167 → 0.79, 7 → 0.70, 159 → 0.83, 8 → 0.40, 139 → 0.71, 20 → 0.54, 4 → 0.40, 3 → 0.30, 120 → 0.71, 19 → 0.34, so **m15's 7-route group is near the 9-route source axis 8 (0.70), but that axis is outside the pool**, and its 8- and 4-route groups are partial (0.40); source to j123's source 0.25 to 0.58; pooled 145, 166, 29, 8, 83, 62, 12, 63, 116, 20 (source axes 1 to 6 and whole-route L8 axes 1, 2, 4, 5); pool to m23's axes 0.79, 0.95, 0.28, 1.00, 0.50, 0.40, 1.00, 0.38, 1.00, 0.40; m23's axes matched in the pool at 0.95, 0.25, 1.00, 0.40, 1.00, 1.00, 0.24, 0.46, 0.06, 0.62 (its m15 axes of 7, 20 and 4 routes missing and of 8 partial, its L8 axes present); pool to j123's pool 0.24 to 1.00. 8.6 s wall-clock (measured) | 0.272 (0.210 / 0.529 / 0.076); rank-averaged 0.173 (per unit 0.177 / 0.271 / 0.069, m23 0.189 / 0.351 / 0.325); failing-only chance 0.120; recall at 0.5 0.33; decoy hit rate 0.0; floor ratio 1.452 against m23's 2.107 (descriptive) | top-10: +0.119 [−0.004, +0.283], p 0.032 / −0.123 [−0.296, +0.009], p 0.926; rank-averaged: +0.057 [+0.005, +0.128] / −0.116 [−0.251, −0.007]; floor-ratio margin over m23 −0.655 [−1.399, +0.141] (descriptive). Scored in 2.3 s (measured). No lead | 298 + 2 |

**Stopped after j124 (2 of 5 tries; 298 + 2 = 300 methods tried, reconciled after parallel j113–j114 and j118).** No lead: neither row's rank-averaged difference from m23 has its interval above zero (j123 −0.114 [−0.243, +0.007]; j124 −0.116 [−0.251, −0.007], wholly below zero; measured). The stop rule holds. Both rows are above B3-behaviour on the rank-averaged score (+0.058 [+0.014, +0.139] and +0.057 [+0.005, +0.128]) and keep CustomObstacles and Wall at m23's top-10 level, but both lose PedestriansOnRoad (top-10 0.082 and 0.076 against m23's 0.444), as j71 to j109 did. j123's aIB tree split the failing routes evenly (no group under 8 at cuts 2 to 12) and moved with the subsample (0.51), like j108's topics. j124's coarser codebook, picked by a stability rule committed before its scout ran, gave a more stable (0.70) and less even grouping that held m15's 7-route group at 0.70, but at source position 8, outside the pool's source axes 1 to 6; it scored the same as j123 (0.173 against 0.174). So across four bag rows (j108, j109, j123, j124) neither the grouping rule (topics, Ward on Hellinger, aIB) nor the codebook size moves the score. The moves left would each fit the post hoc reading that m15's small groups carry PedestriansOnRoad (an order that brings j124's 9-route axis into the pool) or have no label-free reason (route mass by frame count; frames.npz holds only `driving_queries`, so no second site's codewords exist). Nothing is frozen, there is no `heldout-protocol.md`, and H27 was not read. Report: `results/h21/j123/report.md`.


### Exploratory, H21b pool, laptop j138+ (2026-12-12), evidence-accumulation consensus as m23's window source, rows written before any score

Laptop worker 20261212-093500-19961. One family, at most 5 tries (j138 to j142; parallel workers use j128 to j132 and j133 to j137, and the orchestrator reconciles the count). Exploratory, dev, H21b only; nothing here can enter the UniAD read, and H27 is not read here.
- **Family choice: already tried, so the smallest untried change.** The brief asked for evidence-accumulation consensus clustering (many cheap k-means partitions, a co-association matrix, average linkage on one minus it; Fred and Jain 2005, not in `upstream-99p/docs/CITATION_AUDIT.md`, so unverified). `grep` for "consensus" and "co-association" finds two rows of it. **j28** built a co-association over 200 k-means runs (k 2 to 20, `n_init` 1) on two views, whole-route L8 and the `vision_bridge` window, cut it with Ward and listed it alone (0.212). **j34** built one over 300 perturbed runs (12 views of `driving_queries` L5 to L20, 80% routes, half the units, Ward or k-means), kept only groups that recur in most runs and listed it alone (0.157, 4 axes). Neither row was pooled. Both lost Wall (0.268, 0.275 against 0.529), because whole-route L8's 12-route Wall axis was not in their lists, and j34's recurrence filter also dropped every group under 5 routes. No row has put a consensus grouping where m15's Ward tree sits in m23 (window source first, then whole-route L8). So the smallest untried change is m23 with one change: m15's Ward tree is replaced by a co-association tree **on m15's own points**. The brief's other sources of diversity (other cached sites, other windows) would also change the input. They stay candidate later changes, each one change and each needing a label-free reason.
- **How it differs from j113 (similarity network fusion, the closest fusion family).** SNF fuses four fixed views (L5, L8, L10, L20), one Gaussian k-nearest-neighbour affinity each, by diffusing each view's affinity through the others. A pair stays close only where the other layers agree, and the result is a continuous affinity shaped by a kernel width and k 20, which kept every group at 7 routes or more. Consensus clustering fuses **partitions**, not affinities: each of many k-means runs (random k, random feature subspace, random start) casts a 0/1 vote per pair, and the co-association is the share of votes. It needs no kernel and no neighbour count, it uses one layer only, and a group as small as the smallest k-means cluster can survive.
- **Recipe.** `src/discovery/j138_consensus.py`. Cache keys (checked on the files, 2026-12-12): `results/savio/f2d-h21b/pool/cache-w50.npz` holds `route_id` (593,), `meta` (593, JSON with `success`, `failure_step`, `n_steps`, `infractions`; 174 failing), `driving_queries` (593, 3, 24, 896) float16, `all_tokens` (593, 3, 24, 896), `vision_bridge` (593, 3, 896), `ego_speed` and `step` (593, 1492). Axis 1 is route mean, window, early (`cache_methods.SUMMARY`). In `driving_queries` the window slot holds the 50-frame window mean at layers 5, 8, 10 and 20 only; its other 20 layers are NaN. `all_tokens` and `vision_bridge` are byte-identical to `cache.npz`, so their window slot is the 6-frame window, not 50. j138 reads `driving_queries[:, 1, 8]`, `route_id` and `meta` `success` only, through j91's `m15_points` (standardise, PCA 32 fitted on all 593 routes, scores standardised: m15's exact Ward input). The script stops unless Ward on these points reproduces `m15-source.json` exactly. 500 base partitions of the 174 failing routes, all drawn from one numpy generator (seed 0). Each draws k uniform in 2 to 20 (j28's range), a random half of the 32 columns (16, the random feature subspace) and a k-means seed, and runs sklearn `KMeans` (`n_init` 1). Co-association = the share of the 500 partitions that put two routes together (symmetric, unit diagonal). Average linkage on 1 − co-association gives one tree, cut on m15's schedule (`cache_methods.axes_from_partitions`: cuts 2, 3, 5, then 6, 7, ... until 10 distinct axes, largest first within a cut). Pooled source first, then whole-route L8 (m23's order, as j59 to j124). The number of partitions, the k range, the share and the seed are fixed here, not tuned. No dependency added (numpy, scipy, sklearn). Recipe code committed in `1481610` before any H21b output. Tests: `tests/test_j138_consensus.py` (4 pass). (1) Three planted groups of 30, 20 and 10 routes in 32 dimensions are recovered exactly at cut 3 and listed as axes in 5 of 5 draws, although only 2.5% to 3% of the base partitions equal the planted partition. (2) Base partitions that are the planted labels with 35% of routes relabelled at random still give the planted groups at cut 3. (3) The co-association is symmetric with unit diagonal, in [0, 1], in steps of 1/runs, and matches a hand-worked case. (4) The source is deterministic, holds failing routes only, and is unchanged when passing routes' points are scrambled.
- **Label-free checks** printed by the script before scoring: the Ward gate; the base partitions' k (min, median, max) and subspace size; the off-diagonal co-association histogram (ten bins), its quantiles, the shares below 0.1 and above 0.9, and Sarle's bimodality coefficient (above 5/9 suggests two modes); the Spearman of 1 − co-association with m15's point distance; group sizes per cut 2 to 12 and the groups of 2 routes or fewer (near-singletons); axis sizes; best-match Jaccard both ways to m15's axes; j65's co-membership checks against m15 (Spearman with Ward's co-membership; above 0.9 means a collapse to m15) and the co-membership Spearman with m23; stability over 5 random 80% subsamples of the failing routes (consensus refitted) and over consensus seeds 1 and 2; and, report only, the source at 100 and 1,000 partitions and at subspace shares 0.25, 0.75 and 1.0. `match.py` gives best-match Jaccard both ways to `m15-source.json` and to `m23.json`.
- **Pool and scoring** exactly as `results/h21/j123/commands.sh`: `sprint_score.py`, gaps CustomObstacles, Wall, PedestriansOnRoad, the six decoys, 2,000 replicates, manifest `results/h21/j18/manifest-pair-fixed.json` (pair without `-sNN`), rivals B3-behaviour (primary) and m23, B3-infraction reported, rank-averaged by `score_views.py`. Also reported, descriptive only: the floor-ratio margin over m23 (freeze-rule candidate B, by `floor.py`). Outputs `results/h21/j138/`. The tried count starts at 300 (no other rows had landed in this clone's VARIANTS.md; the orchestrator reconciles with j128+ and j133+).
- **Rules fixed now** (copied from j123). Lead = a row whose rank-averaged difference from m23 has its 95% pair-bootstrap interval above zero. A lead is frozen in a committed `results/h21/j138/heldout-protocol.md` and the section stops; this worker does not score H27. A try after j138 runs only if no earlier try is a lead, changes one thing, and takes its reason from label-free output or the scores already read; its row is committed before its score. Stop early when two tries sit at or below m23 with intervals including or below zero and no label-free sign of a different grouping. The per-unit median margin is not used to pick anything (`results/h21/median-reversal/report.md`).

| id | date | pool | mechanism | score (CustomObstacles / Wall / PedestriansOnRoad) | minus B3-behaviour / minus m23 [95%] | methods tried |
|---|---|---|---|---|---|---|
| j138 | 2026-12-12 | H21b | `j138_consensus.py` defaults: m15's points (`driving_queries` L8, 50-frame window mean, standardised, PCA 32 on all routes, scores standardised); 500 k-means partitions of the 174 failing routes (k uniform in 2 to 20, a random 16 of the 32 columns, `n_init` 1, one generator, seed 0); co-association = share of partitions that put two routes together; average linkage on 1 − co-association; one tree cut on m15's schedule (2, 3, 5, ...), largest first, distinct, first 10; pooled source first, then whole-route L8. Known exposure: this worker had read the post hoc finding that m23's PedestriansOnRoad score comes from a 4-route axis of m15's source (`research/findings.md`); the recipe was fixed and committed (`1591998`) before any H21b output, but the row is not blind to that reading. Label-free output before scoring (`results/h21/j138/j138-labelfree.txt`): Ward gate passed; k min, median, max 2, 11, 20; **off-diagonal co-association** quantiles (0, 10, 25, 50, 75, 90, 100%) 0.036, 0.080, 0.102, 0.158, 0.244, 0.376, 1.0, ten-bin counts 3480, 6096, 3103, 1017, 556, 196, 129, 173, 88, 213 (15,051 pairs), share below 0.1 0.231 and above 0.9 0.014, bimodality coefficient 0.699 (above 5/9: a large low mode and a small mode near 1, the tight small groups); Spearman of 1 − co-association with m15's point distance 0.751; group sizes at cut 2 162, 12; cut 3 162, 9, 3; cut 5 155, 9, 5, 3, 2; cut 12 61, 37, 19, 18, 9, 8, 6, 5, 3, 3, 3, 2, so **one group of 2 routes at every cut from 5 to 12 and none of 1**; source sizes 162, 12, 9, 3, 155, 5, 2, 136, 19, 119 (cuts 2, 2, 3, 3, 5, 5, 5, 6, 6, 7; every failing route in two or more axes); stability over 80% subsamples median 0.919 (per axis 0.96, 0.57, 0.83, 1.00, 0.94, 1.00, 0.40, 0.85, 0.93, 0.94), over consensus seeds 1 and 2 median 1.0 (axes 7 and 9, the 2- and 19-route groups, move with the seed: 0.11 and 0.14 in one seed each); co-membership Spearman with Ward's (m15's) 0.884 (under the 0.9 collapse line) and with m23's 0.495; Spearman of co-membership distance with mean distance 0.646 (Ward yardstick 0.589); best-match Jaccard of the source to m15's axes 0.97, 0.67, 0.89, 1.00, 0.97, 0.80, 0.11, 0.96, 0.95, 0.94; m15's axes in the source: 167 → 0.93, 7 → 0.50, 159 → 0.97, 8 → 0.89, 139 → 0.96, 20 → 0.95, 4 → 0.80, 3 → 1.00, 120 → 0.94, 19 → 0.12, so **m15's 7-route group (its 4 + 3) is split differently**: its 3 routes are a group alone and its 4 routes sit in a 5-route group with one more route, while m15's 8-route group gains one route (9) and is joined at cut 2 by the 3 (the 12-route axis); pooled 162, 12, 8, 9, 3, 12, 116, 5, 38, 2 (source axes 1, 2, 3, 4, 6, 7 and whole-route L8 axes 2, 4, 5, 6; source axis 4 equals whole-route L8's axis 8 and m15's 3-route group); pool to m23's axes 0.92, 0.67, 1.00, 0.89, 0.43, 1.00, 1.00, 0.80, 1.00, 0.02; m23's axes matched in the pool at 0.92, 0.50, 1.00, 0.89, 1.00, 1.00, 0.49, 1.00, 0.80, 0.62 (its m15 axes of 7 and 20 routes partial, its 4-route axis as the 5-route group, its L8 axes present). Report only: at 100 and 1,000 partitions the chosen axes are matched at 0.11 to 1.00 and 0.75 to 1.00; at subspace shares 0.25, 0.75 and 1.0 at 0.09 to 1.00, 0.02 to 1.00 and 0.02 to 0.98, so the 2-route axis 7 is the least stable choice. 11 s wall-clock with the tests (measured) | 0.432 (0.210 / 0.529 / 0.556); rank-averaged 0.234 (per unit 0.188 / 0.308 / 0.206, m23 0.189 / 0.351 / 0.325); failing-only chance 0.119; recall at 0.5 0.67; decoy hit rate 0.0; floor ratio 1.967 against m23's 2.107 (descriptive) | top-10: +0.279 [+0.067, +0.503], p 0.002 / +0.037 [−0.001, +0.327], p 0.374; rank-averaged: +0.118 [+0.031, +0.208] / −0.055 [−0.165, +0.070]; B3-infraction top-10 +0.145 [−0.069, +0.393], p 0.092; floor-ratio margin over m23 −0.140 [−0.835, +0.388] (descriptive). Scored in 4.3 s (measured). No lead | 300 + 1 |
| j139 | 2026-12-12 | H21b | j138 with one change: the base partitions take turns over **four layers** (`--layers 5 8 10 20`): partition r runs on `driving_queries` L5, L8, L10 or L20 (r mod 4), each in its own m15-style space by j91's `m15_points` (50-frame window mean, standardised, PCA 32 on all routes, scores standardised; j113's four views). 500 partitions in all (125 per layer), the same generator draws as j138 (so the L8 partitions are j138's partitions 0, 4, 8, ...), k 2 to 20, half the columns, `n_init` 1, seed 0; average linkage on 1 − co-association, m15's cut schedule, pooled source first, then whole-route L8. The Ward gate and the comparisons with m15 stay on L8. Recipe committed in `a0e6630` before any j139 output; with the default `--layers 8` it reproduces j138's source and diagnostics exactly (checked). Tests 6 pass (two new: views take turns with unchanged draws, so a one-view stack is j138's input; a pure-noise view dilutes but keeps three planted groups). **Why this change** (resuming worker 20261212-143742-27267, from j138's label-free output): j138's consensus nearly re-finds m15's Ward tree (co-membership Spearman with Ward's 0.884, near the 0.9 collapse line; 8 of its 10 source axes matched to m15's at 0.89 or more), so 500 votes on one layer add little beyond Ward, and its subspace-share sensitivity only moves the small groups (the 2-route axis). Diversity among the base partitions is the method's lever, and the four cached window layers are the cached diversity that keeps m15's window and summary; this also puts partition fusion and j113's affinity fusion on the same four views. Share 1.0 was not chosen: its report-only output moves toward m15 again. Known exposure, as j138: this worker had read the post hoc finding about m23's 4-route PedestriansOnRoad axis and j138's score before choosing. Label-free output before scoring (`results/h21/j138/j139-labelfree.txt`): Ward gate passed; per layer, own co-association against the fused one Spearman 0.90 (L5), 0.92 (L8), 0.89 (L10), 0.89 (L20), and 1 − fused co-association against that layer's point distance 0.67, 0.71, 0.69, 0.70; off-diagonal co-association quantiles (0, 10, 25, 50, 75, 90, 100%) 0.046, 0.082, 0.104, 0.156, 0.242, 0.360, 1.0, share below 0.1 0.216 and above 0.9 0.010, bimodality coefficient 0.704; group sizes at cut 2 165, 9; cut 3 161, 9, 4; cut 5 120, 21, 20, 9, 4; cut 12 50, 50, 20, 17, 9, 6, 6, 4, 4, 3, 3, 2, so one group of 2 routes from cut 7 on (j138: from cut 5); source sizes 165, 9, 161, 4, 120, 21, 20, 17, 4, 15 (165 routes in two or more axes); stability over 80% subsamples median 0.829 (per axis 0.95, 0.75, 0.98, 0.80, 0.95, 0.72, 1.00, 0.61, 0.33, 0.70), over consensus seeds 1 and 2 median 0.966 (the second 4-route axis, axis 9, 0.25 in both); co-membership Spearman with Ward's (m15's) 0.803, with m23's 0.334, with j138's 0.822, with j113's 0.326; co-membership distance against mean distance 0.697 (Ward yardstick 0.589); source to m15's axes 0.95, 0.89, 0.98, 1.00, 0.97, 0.74, 1.00, 0.89, 0.75, 0.79; m15's axes in the source: 167 → 0.93, 7 → 0.57, 159 → 0.98, 8 → 0.89, 139 → 0.86, 20 → 1.00, 4 → 1.00, 3 → 0.75, 120 → 0.97, 19 → 0.89, so **m15's 4-route group is source axis 4 exactly**, at cut 3 (in j138 it sat in a 5-route group at cut 5), and m15's 7-route group is split as in j138; source to j138's source 0.98, 1.00, 0.96, 0.80, 0.98, 0.14, 0.95, 0.12, 0.75, 0.11, so **three mid-sized axes (21, 17 and 15 routes) are not in j138**, and j138's 2-route axis is gone (0.12); source to j113's 0.12 to 0.72. Pooled 165, 9, 8, 4, 12, 120, 116, 21, 38, 20 (source axes 1 to 6 and whole-route L8 axes 2, 4, 5, 6); pool to m23's axes 0.91, 0.89, 1.00, 1.00, 1.00, 0.72, 1.00, 0.12, 1.00, 1.00; m23's axes in the pool 0.91, 0.57, 1.00, 0.89, 1.00, 1.00, 1.00, 1.00, 1.00, 0.62. Report only: at 100 and 1,000 partitions the chosen axes are matched at 0.50 to 1.00 and 0.25 to 1.00; at shares 0.25, 0.75 and 1.0 at 0.85 to 1.00, 0.25 to 1.00 and 0.25 to 1.00 (axis 9 least stable). 14 s wall-clock with the comparisons (measured) | 0.395 (0.210 / 0.529 / 0.444), equal to m23's on every unit; rank-averaged 0.288 (per unit 0.186 / 0.352 / 0.327, m23 0.189 / 0.351 / 0.325); failing-only chance 0.123; recall at 0.5 0.33; decoy hit rate 0.0; floor ratio 2.202 against m23's 2.107 (descriptive) | top-10: +0.242 [+0.040, +0.459], p 0.005 / +0.000 [+0.000, +0.016], p 0.851; rank-averaged: +0.173 [+0.035, +0.316] / −0.000 [−0.051, +0.052]; B3-infraction top-10 +0.108 [−0.090, +0.340], p 0.160; floor-ratio margin over m23 +0.095 [−0.286, +0.344] (descriptive). Scored in 3.6 s (measured). No lead. **The family stops here** (stop rule): j138 and j139 are at or below m23 with intervals that include 0, and j139's pool re-finds m23's (8 of its 10 axes matched to m23's at 0.89 or more), so there is no label-free sign of a grouping different from m23's | 300 + 2 |

### Exploratory, H21b pool, laptop j128+ (2026-12-12), hidden Markov model state occupancy pooled with whole-route L8, rows written before any score

Laptop worker 20261212-143734-10861, resumed from the saved branch of worker 20261212-093450-11036 (its wip `8b0ed41`). One family, at most 5 tries (j128 to j132; parallel workers use j133 to j137 and j138 to j142, and the orchestrator reconciles the count). Exploratory, dev, H21b only; nothing here can enter the UniAD read, and H27 is not read here.

- **An HMM family was already tried, so this is its smallest untried change.** `grep -i "hmm\|markov"` in this file finds j09 (a diagonal Gaussian hidden Markov model, HMM, over the frame sequence; `j09_hmm.py`), j10 (its Fisher score) and m33 to m36 (j09 at other layers, beside the window mean, on three layers; Chris's pool). On H21b j09 was scored alone, its own 10 axes in its own order (0.298 top-10, 2026-11-19, `results/h21/h21b/axes/j09.json`). It was never pooled the m23 way. So j128 keeps j09's source exactly and changes one thing: the source is pooled source first with whole-route L8 by `pool_axes.py`, as m23 pools m15 and j59 to j124 pool theirs. j128 is m23 with one change, its source. Two other changes the brief names, m15's PCA space as the frame space and occupancy over only the last W frames, would each be a second change; they stay as later one-change tries if label-free output gives a reason.
- **How it differs from the nearest temporal families.** j42 to j44 place a window at a change point in the mean and summarise it by its mean. j71 to j73 find short z-normalised stretches that recur across failing routes and rank them by a pass/fail contrast. Neither fits a model of the whole sequence. The HMM fits one shared set of hidden regimes to the frames of all 593 routes, with no labels, and describes a route by how long it sits in each regime and how it moves between them. Two routes with the same window mean but a different order (one dwells, one alternates) get different points.
- **Recipe.** `src/discovery/j128_hmm.py`, which calls `j09_hmm.py` unchanged. Cache keys (checked on the files, 2026-12-12): `results/savio/f2d-h21b/pool/frames.npz` `frames` (593, 4, 50, 896) float16 with `layers` [5, 8, 10, 20], `site` `driving_queries`, `n_frames` 21 to 50 (29,279 valid frames), `route_id`, `meta` (`success` read; 174 failing); `results/savio/f2d-h21b/pool/cache-w50.npz` `driving_queries` (593, 3, 24, 896), index 1 of axis 1 the 50-frame window mean, layer 8, `route_id`, `meta`. Each route is its valid frames `frames[:, layers.index(8), 50 − n_frames:]`, so W is every valid frame (21 to 50, the last 50 at most), as in j09. One root-mean-square scale and unwhitened PCA 16 are fitted on all 29,279 frames (`j09_hmm.scale_and_project`). One HMM (k-means init with seed 0, 30 Baum-Welch steps, variance floor 1e-3 of the pooled variance) is fitted on all 593 routes' sequences for each S in {4, 6, 8}, and BIC picks S. A failing route's point is the square root of [its mean posterior state occupancy, its expected transition counts divided by their sum], so Euclidean distance between points is the Hellinger distance (times √2). Ward on the 174 failing points, cut on m15's schedule (`cache_methods.axes_from_partitions`: cuts 2, 3, 5, then 6, 7, ... until 10 distinct axes, largest first within a cut), first 10. Pooled source first, then whole-route L8. The script stops unless both files agree on routes, outcomes and site, and Ward on m15's points reproduces `m15-source.json` exactly. numpy, scipy and sklearn (k-means init, PCA); hmmlearn is not installed and no dependency is added. The recipe was committed in `8b0ed41` and `4d0be72` before any H21b output. Tests: `tests/test_j128_hmm.py` (4 pass: failing routes drawn from 3 known HMMs, 20, 12 and 8 routes with 21 to 40 frames, where two plants share occupancy and window mean and differ only in transitions, are each an axis in 5 of 5 draws; the batched forward log-likelihood equals a brute-force sum over every state path for 5 sequences of mixed length; the Baum-Welch log-likelihood never decreases over 25 steps; the source is deterministic in its axes (points equal within 1e-10, since threaded sums differ near 1e-14), holds failing routes only, and its cut-2 groups partition them).
- **Pool and scoring** exactly as `results/h21/j123/commands.sh`: `sprint_score.py`, gaps CustomObstacles, Wall, PedestriansOnRoad, the six decoys, 2,000 replicates, manifest `results/h21/j18/manifest-pair-fixed.json` (pair without `-sNN`), rivals B3-behaviour (primary) and m23, B3-infraction reported, rank-averaged by `score_views.py`. Also reported, descriptive only: the floor-ratio margin over m23 (freeze-rule candidate B, by `floor.py`). Outputs `results/h21/j128/`. The tried count is 300 on `origin/main`; j138 on `origin/lw/20261212-093500-19961` took 301, so j128 is try 302 (301 + 1). Corrected on resume (worker 20261212-193602-9658): j138 and j139 on `origin/lw/20261212-143742-27267` take 301 and 302 (`origin/lw/20261212-093500-19961` holds an earlier save of the same j138), and no other `origin/lw/20261212-*` branch counts past 300, so j128 is try 303 (302 + 1) and j129 try 304; the orchestrator reconciles on landing.
- **Rules fixed now** (copied from j123). Lead = a row whose rank-averaged difference from m23 has its 95% pair-bootstrap interval above zero. A lead is frozen in a committed `results/h21/j128/heldout-protocol.md` and the section stops; this worker does not score H27. A try after j128 runs only if no earlier try is a lead, changes one thing, and takes its reason from label-free output or the scores already read; its row is committed before its score. Stop early when two tries sit at or below m23 with intervals including or below zero and no label-free sign of a different grouping. The per-unit median margin is not used to pick anything (`results/h21/median-reversal/report.md`).

| id | date | pool | mechanism | score (CustomObstacles / Wall / PedestriansOnRoad) | minus B3-behaviour / minus m23 [95%] | methods tried |
|---|---|---|---|---|---|---|
| j128 | 2026-12-12 | H21b | `j128_hmm.py` defaults: j09's source unchanged (every valid L8 frame of all 593 routes, 29,279 frames; RMS scale and unwhitened PCA 16; one diagonal Gaussian HMM, k-means init seed 0, 30 Baum-Welch steps, S by BIC from {4, 6, 8}; Hellinger map of each failing route's mean posterior occupancy and normalised expected transitions; Ward on the 174 failing points, m15's schedule, first 10); pooled source first, then whole-route L8. Label-free output before scoring: both gates passed (files agree; Ward reproduces `m15-source.json`); **the source equals the stored H21b j09 axes (`results/h21/h21b/axes/j09.json`, 2026-11-19, other machine) at Jaccard 1.00 for all 10 axes**, and BIC 1,492,092 / 1,420,507 / 1,360,551 at S 4 / 6 / 8 equals j09's stored values, so the fit reproduces; BIC picks S 8, the largest candidate, and still falls (log-likelihood per frame −25.46, −24.22, −23.18, −21.90, −21.29 at S 4, 6, 8, 10, 12), so S sits at the edge of its range; state shares 0.07 to 0.19; expected dwell 3.0, 3.8, 27.0, 3.7, 3.7, 21.6, 9.9, 37.0 frames, so three long-held states and four that last under 4 frames (1 s); the failing routes hold 8,329 frames; Spearman of the Hellinger distance with m15's point distance 0.41; group sizes at cut 2 135, 39; cut 3 74, 61, 39; cut 5 52, 44, 39, 22, 17; cut 12 24, 20, 20, 19, 17, 17, 15, 13, 12, 7, 5, 5, so **no group of 1 or 2 routes at any cut from 2 to 12** (smallest 5, from cut 8); source sizes 135, 39, 74, 61, 52, 44, 22, 17, 32, 20 (cuts 2, 2, 3, 3, 5, 5, 5, 5, 6, 6; 135 routes in two or more axes); **stability over 80% subsamples median 0.84** (per axis 0.94, 0.77, 0.88, 0.96, 0.78, 0.89, 0.78, 0.87, 0.75, 0.26; HMM refitted on all passing and 80% of failing routes), the highest of the recent families (j123 0.51, j124 0.70); Spearman of co-membership distance with route-mean distance 0.19 (Ward yardstick 0.59), with Ward's (m15's) co-membership 0.13, with m23's 0.07, with B3-behaviour's 0.11, so no collapse and a grouping unlike m15's, m23's and the behaviour rival's; best-match Jaccard of the source to m15's axes 0.18 to 0.80; m15's axes in the source: 167 → 0.77, 7 → 0.17, 159 → 0.80, 8 → 0.21, 139 → 0.68, 20 → 0.54, 4 → 0.20, 3 → 0.08, 120 → 0.75, 19 → 0.41, so m15's 7-, 8-, 4- and 3-route groups are absent; S, report only: at S 4, 6, 10, 12 the chosen axes are matched at 0.35 to 0.97, 0.19 to 1.00, 0.57 to 0.94 and 0.40 to 0.94, and m15's 7-, 8-, 4-route groups reach at most 0.25, 0.26 and 0.31 at any S; pooled 135, 166, 39, 8, 74, 61, 12, 52, 116, 44 (source axes 1 to 6 and whole-route L8 axes 1, 2, 4, 5; L8 axis 3 of 154 skipped by the 0.8 rule); pool to m23's axes 0.77, 0.95, 0.26, 1.00, 0.46, 0.50, 1.00, 0.39, 1.00, 0.26; m23's axes matched in the pool at 0.95, 0.25, 1.00, 0.21, 1.00, 1.00, 0.33, 0.50, 0.08, 0.62 (its m15 axes of 7, 8 and 4 routes missing, its L8 axes present). About 90 s wall-clock for the source and its checks, under a load average near 10 (measured). Rerun on resume after fixing a name clash the j129 code had introduced (`d9b9ddd`): source axes identical, pooled axes identical, 96 s under a load average near 36 (measured) | 0.290 (0.210 / 0.529 / 0.130); rank-averaged 0.185 (per unit 0.184 / 0.279 / 0.093, m23 0.189 / 0.351 / 0.325); failing-only chance 0.123; recall at 0.5 0.33; decoy hit rate 0.0; floor ratio 1.407 against m23's 2.107 (descriptive) | top-10: +0.137 [+0.006, +0.298], p 0.019 / −0.105 [−0.287, +0.019], p 0.908; rank-averaged: +0.070 [+0.013, +0.138] / −0.103 [−0.243, −0.004]; floor-ratio margin over m23 −0.700 [−1.416, +0.108] (descriptive). Scored in 3.9 s, byte-identical to the previous worker's uncommitted score (measured). No lead | 302 + 1 |
| j129 | 2026-12-12 | H21b | `j128_hmm.py --last 20`: j128 with one change, each failing route's point is read over its last 20 frames (mean posterior occupancy over those 20 frames and the expected counts of the 19 transitions between them, normalised) instead of over every valid frame; the posteriors still come from forward-backward on the whole sequence, and the frames, projection, HMM fit on all 593 routes, S by BIC, Hellinger map, Ward, cut schedule and pool are j128's. Reason, named in the j128 section before j128 was scored and taken from j128's label-free output: the brief asks for occupancy in the last W frames, and j128's HMM has three long-held states (expected dwell 27.0, 21.6 and 37.0 frames), so an average over up to 50 frames mostly records which long state held the route earlier on, not how it ended; 20 is the largest window every route has (valid frames 21 to 50; 85% of failing routes have 50, 10th percentile 44, measured). Known exposure: this row was written after j128's score had been read (rank-averaged −0.103 against m23, PedestriansOnRoad per unit 0.093 against m23's 0.325); W = 20 was fixed by the shortest route, not by that score. Label-free output before scoring: both gates passed; the HMM is j128's (same BIC, S 8, state shares and dwell); **the dominant state of the last-20 reading differs from the whole-sequence one for 0.27 of failing routes**; Spearman of the Hellinger distance with m15's point distance 0.23 (j128 0.41); group sizes at cut 2 114, 60; cut 3 76, 60, 38; cut 5 60, 38, 28, 26, 22; cut 12 26, 26, 25, 16, 15, 12, 12, 12, 11, 7, 7, 5, so no group of 1 or 2 routes at any cut from 2 to 12 (smallest 5, from cut 6); source sizes 114, 60, 76, 38, 28, 26, 22, 23, 5, 37 (cuts 2, 2, 3, 3, 5, 5, 5, 6, 6, 7; 151 routes in two or more axes); stability over 80% subsamples median 0.83 (per axis 0.99, 0.98, 0.95, 0.93, 0.70, 0.54, 0.40, 0.71, 0.71, 0.67; j128 0.84); Spearman of co-membership distance with route-mean distance −0.02 (Ward yardstick 0.59), with Ward's (m15's) co-membership 0.06, with m23's 0.22 (j128 0.07), with B3-behaviour's 0.06; best-match Jaccard of the source to m15's axes 0.04 to 0.64; m15's axes in the source: 167 → 0.61, 7 → 0.16, 159 → 0.57, 8 → 0.21, 139 → 0.64, 20 → 0.50, 4 → 0.18, 3 → 0.08, 120 → 0.56, 19 → 0.39, so m15's 7-, 8-, 4- and 3-route groups stay absent; **source to j128's source 0.23 to 0.92** (0.63, 0.92, 0.92, 0.83, 0.72, 0.71, 0.45, 0.55, 0.23, 0.61), so a different grouping; S, report only: at S 4, 6, 10, 12 the chosen axes are matched at 0.23 to 1.00, 0.34 to 1.00, 0.23 to 0.99 and 0.17 to 0.95, and m15's 7-, 8-, 4-route groups reach at most 0.17, 0.22 and 0.19 at any S; pooled 114, 166, 60, 8, 76, 38, 12, 28, 116, 26 (source axes 1 to 6 and whole-route L8 axes 1, 2, 4, 5; the 5-route source axis is outside the pool); pool to m23's axes 0.68, 0.95, 0.51, 1.00, 0.48, 0.25, 1.00, 0.29, 1.00, 0.17; m23's axes matched in the pool at 0.95, 0.25, 1.00, 0.21, 1.00, 1.00, 0.33, 0.51, 0.05, 0.62 (its m15 axes of 7, 8 and 4 routes missing, its L8 axes present); pool to j128's pool 0.38 to 1.00. 130 s wall-clock for the source and its checks, under a load average near 36 (measured) | 0.276 (0.210 / 0.529 / 0.090); rank-averaged 0.180 (per unit 0.184 / 0.277 / 0.078, m23 0.189 / 0.351 / 0.325); failing-only chance 0.127; recall at 0.5 0.33; decoy hit rate 0.0; floor ratio 1.291 against m23's 2.107 (descriptive) | top-10: +0.124 [+0.005, +0.288], p 0.018 / −0.118 [−0.290, +0.022], p 0.911; rank-averaged: +0.064 [+0.015, +0.136] / −0.109 [−0.241, −0.001]; floor-ratio margin over m23 −0.816 [−1.535, +0.033] (descriptive). Scored in 5.8 s (measured). No lead | 302 + 2 |

**Stopped after j129 (2 of 5 tries; 302 + 2 = 304 methods tried by this worker's count, after j138 and j139 on `origin/lw/20261212-143742-27267`; the orchestrator reconciles).** No lead: neither row's rank-averaged difference from m23 has its interval above zero (j128 −0.103 [−0.243, −0.004]; j129 −0.109 [−0.241, −0.001], both wholly below zero; measured). Both rows are above B3-behaviour on the rank-averaged score (+0.070 [+0.013, +0.138] and +0.064 [+0.015, +0.136]) and keep CustomObstacles and Wall at m23's top-10 level (0.210 and 0.529), but both lose PedestriansOnRoad (top-10 0.130 and 0.090 against m23's 0.444), as j71 to j124 did. The stop rule holds, read this way: j129 was the label-free sign of a different grouping that j128 left open (its source matched j128's at 0.23 to 0.92), it was tried, and it scored the same. No label-free output now points to a third grouping: at every S from 4 to 12 and under both readings, Ward on HMM occupancy never forms a group near m15's 7-, 8- or 4-route groups (at most 0.31 with whole sequences, 0.22 with the last 20 frames), and the pool always takes the large groups of cuts 2, 3 and 5. The one change the section left named, j09's PCA 16 replaced by m15's frame space, has no label-free reason behind it; a change in the pool order would be chosen only by the post hoc reading that m15's small groups carry PedestriansOnRoad. Nothing is frozen, there is no `heldout-protocol.md`, and H27 was not read. Report: `results/h21/j128/report.md`.

### Exploratory, H21b pool, laptop j143+ (2026-12-12), mixture of probabilistic PCA over frames, rows written before any score

Laptop worker 20261212-193628-22412. One family, at most 5 tries (j143 to j147; parallel workers use j128 to j132 and j133 to j137, and the orchestrator reconciles the count). Exploratory, dev, H21b only; nothing here can enter the UniAD read, and H27 is not read here.
- **Family choice.** `grep -i` for PPCA, probabilistic PCA, factor analysis, MFA and mixture of factor analysers in this file, `docs/`, `src/` and `research/` found no earlier row (2026-12-12; the only hits are Savio's multi-factor login and the brief's "enumerated-factor analysis"). A mixture of probabilistic PCA models (MPPCA; Tipping and Bishop 1999, Neural Computation 11:443-482, not in `upstream-99p/docs/CITATION_AUDIT.md`, so unverified) is a generative density over frames: K Gaussians, each with covariance W_i W_i^T + sigma_i^2 I, so each is a q-dimensional linear subspace plus isotropic noise, fitted by EM. Each frame gets soft responsibilities over the K local subspaces. It differs from the two nearest subspace rows. j45-j47 (sparse subspace clustering) wrote each failing route's window mean as a sparse combination of the other failing routes and cut the self-expression graph spectrally: no density, no noise term, no frames, and hard groups. j86-j87 (Grassmannian) gave each route its own subspace, the span of its own centred frames, and grouped routes by subspace distance: no means, no shared model, no responsibilities. Here the subspaces are shared, fitted on all 593 routes' frames, each has a mean and a noise level, and a route is the soft share of its frames that each local subspace explains. It also differs from the bag rows (j108, j109, j123, j124): their k-means codebook gives each frame one hard codeword by Euclidean distance; MPPCA's components are elongated along a subspace and give soft responsibilities.
- **Recipe.** `src/discovery/j143_mppca.py`. Cache keys and frame space exactly as j123 (checked on the files, 2026-12-12): `results/savio/f2d-h21b/pool/frames.npz` `frames` (593, 4, 50, 896) float16, `layers` [5, 8, 10, 20], `site` `driving_queries`, `n_frames` 21 to 50 (29,279 frames), `route_id`, `meta`; `results/savio/f2d-h21b/pool/cache-w50.npz` `driving_queries` (593, 3, 24, 896), index 1 of axis 1 the 50-frame window mean, layer 8, `route_id`, `meta` (`success`). Each valid frame, `frames[:, layers.index(8), 50 − n_frames:]`, goes into m15's space (32 dimensions) by j51's `m15_frame_clouds` (via `j123_aib.route_clouds`). The script stops unless both files agree on routes and outcomes, the frame space's route points equal m15's points (within 1e-3), and Ward on m15's points reproduces `m15-source.json`. MPPCA is fitted on all 29,279 frames of the 593 routes, so no failure label enters the fit: k-means initialisation (seed 0, `n_init` 4) as hard responsibilities, then EM with the closed-form M-step (W_i spans the top q eigenvectors of the responsibility-weighted scatter S_i; sigma_i^2 is the mean of the other 32 − q eigenvalues, floored at 1e-6), stopping when the mean log-likelihood per frame rises by less than 1e-6 or after 500 iterations. **K and q are the pair of least BIC on the frames** over K ∈ {2, 3, 4, 6, 8, 12, 16, 24, 32} and q ∈ {1, 2, 3, 4, 6, 8} (54 fits; free parameters K(32 + 32q − q(q − 1)/2 + 1) + K − 1), fixed here before any output and never chosen by score; if the least BIC sits on the grid's edge the edge is taken and reported. Each failing route is its mean posterior responsibility over its valid frames (W = 50, the window j123 reads: 21 to 50 frames). Ward on the square roots of those vectors (Hellinger embedding, as j109, through `j108_topics.grouping`) gives one tree, cut on m15's schedule (cuts 2, 3, 5, then 6, 7, ... until 10 distinct axes, largest first within a cut). Pooled source first, then whole-route L8 (m23's order, as j59 to j124). numpy and scipy, with sklearn's `KMeans` for the initialisation; no dependency added. Tests: `tests/test_j143_mppca.py` (6 pass: frames from 3 known 2-dimensional Gaussians in 10 dimensions are assigned exactly in 5 of 5 draws, with subspaces within 5 degrees, noise within 20% and weights within 0.01; the EM log-likelihood never decreases over 60 steps at three (K, q); q = d − 1 equals sklearn's full-covariance `GaussianMixture` from the same start to 1e-8; routes whose frames come mostly from one component are grouped by it at cut 3; the source is deterministic, holds failing routes only, and is unchanged when passing routes' mixtures are scrambled; the parameter count at q = d − 1 equals a full-covariance mixture's).
- **Label-free checks** printed by the script before scoring: the three gates; the BIC grid (log-likelihood, parameters, BIC, iterations, convergence; report only beyond picking K and q); at the chosen (K, q) the component weights, noise variances, the share of each component's variance in its subspace, the least log-likelihood step, frame responsibility softness (largest responsibility, entropy); the failing routes' mixtures (largest share, effective number of components, components leading a route); the Spearman of the Hellinger distance between routes with the distance between their m15 points; per cut 2 to 12 the group sizes and groups of 1 or 2 routes (near-singletons); axis sizes; stability over 5 random 80% subsamples of the failing routes (mixture refitted on the kept routes' frames) and over fit seeds 1 and 2; best-match Jaccard both ways to m15's axes; j65's co-membership checks against m15's points beside Ward's yardstick, and the co-membership Spearman with m23. `match.py` gives best-match Jaccard both ways to `m15-source.json` and `m23.json`.
- **Pool and scoring** exactly as `results/h21/j123/commands.sh`: `sprint_score.py`, gaps CustomObstacles, Wall, PedestriansOnRoad, the six decoys, 2,000 replicates, manifest `results/h21/j18/manifest-pair-fixed.json` (pair without `-sNN`), rivals B3-behaviour (primary) and m23, B3-infraction reported, rank-averaged by `score_views.py`. Also reported, descriptive only: the floor-ratio margin over m23 (freeze-rule candidate B, by `floor.py`). Outputs `results/h21/j143/`. **Tried count.** origin/main counts 300. Unlanded branches checked 2026-12-12: `lw/20261212-143742-27267` (and its parent `lw/20261212-093500-19961`) scored j138 and j139 (301, 302); `lw/20261212-143734-10861` holds the j128 row unscored and j129 in progress; `lw/20261212-143738-6363` holds j133's recipe unscored. If those three are scored, the count before this family is 305, so j143 is 305 + 1; the orchestrator reconciles it on landing. Rechecked 2026-12-13 by worker 20261213-054626-31695 (third in this chain, after 20261212-193628-22412 and 20261213-004121-12013): `origin/main` counts 304 (j128 and j129 landed); the parallel j133 to j137 family (`lw/20261213-004116-14359`, which holds `lw/20261212-143738-6363`) has j133's recipe, section and a report draft but no scored row; `lw/20261213-004130-27958`, `lw/20261213-004207-21433` and `lw/20261213-004212-9616` add no row. So j143 is written as 304 + 1; each try that family scores before this lands adds one.
- **Rules fixed now (copied from j123).** Lead = a row whose rank-averaged difference from m23 has its 95% pair-bootstrap interval above zero. A lead is frozen in a committed `results/h21/j143/heldout-protocol.md` and the section stops; this worker does not score H27. A try after j143 runs only if no earlier try is a lead, changes one thing, and takes its reason from label-free output or the scores already read; its row is committed before its score. Stop early when two tries sit at or below m23 with intervals including or below zero and no label-free sign of a different grouping. The per-unit median margin is not used to pick anything (`results/h21/median-reversal/report.md`).

| id | date | pool | mechanism | score (CustomObstacles / Wall / PedestriansOnRoad) | minus B3-behaviour / minus m23 [95%] | methods tried |
|---|---|---|---|---|---|---|
| j143 | 2026-12-13 | H21b | `j143_mppca.py` defaults: a mixture of probabilistic PCA fitted by EM on all 29,279 valid L8 frames of the 593 routes in m15's 32-dimensional space; K and q by least BIC over the fixed grid; each failing route is its mean responsibility over its valid frames; Ward on the Hellinger points, m15's schedule, first 10; pooled source first, then whole-route L8. Label-free output before scoring (`j143-labelfree.txt`, computed by worker 20261212-193628-22412; worker 20261213-054626-31695 reran the chosen fit, the grid cells (K 2, q 1) and (K 8, q 4), fit seeds 1 and 2, and the pool with the committed code and got the same log-likelihoods, BIC, iteration counts, axes, summaries, cuts and seed Jaccards to the printed digit): all three gates passed (files agree; frame-space route points within 0.000111 of m15's; Ward reproduces `m15-source.json`); all 54 fits converged; **BIC picks K 32, q 8, the corner of the grid, and still falls along both edges** (2,235,374 at K 24, q 8; 2,256,058 at K 32, q 6; 2,126,611 at K 32, q 8), so the fixed rule takes the edge; at the chosen fit the component weights run 0.004 to 0.077 and noise variances 0.003 to 1.14 (none at the 1e-6 floor; the smallest component holds 109 frames from 10 routes, `j143-components.txt`), and 73% to 100% of each component's variance lies in its 8-dimensional subspace; frame responsibilities are nearly hard (median largest responsibility 1.00; 90th-percentile entropy 0.02 nats); failing routes spread over components (median largest share 0.49, median effective number 3.59; 29 of 32 components lead some failing route); Spearman of the Hellinger distance with m15's point distance 0.55 (j128 0.41, j129 0.23); group sizes at cut 2 147, 27; cut 3 121, 27, 26; cut 5 75, 28, 27, 26, 18; cut 12 28, 27, 26, 18, 13, 11, 11, 10, 9, 8, 7, 6, so no group of 1 or 2 routes at any cut from 2 to 12 (smallest 6, at cut 12); source sizes 147, 27, 121, 26, 75, 28, 18, 65, 10, 57 (cuts 2, 2, 3, 3, 5, 5, 5, 6, 6, 7; 147 routes in two or more axes); **stability over 80% subsamples median 0.56** (per axis 0.82, 0.71, 0.64, 0.68, 0.56, 0.33, 0.56, 0.50, 0.55, 0.43) and over fit seeds 1 and 2 median 0.66, so less stable than j128 (0.84) and j129 (0.83); Spearman of co-membership distance with route-mean distance 0.10 (Ward yardstick 0.59), with Ward's (m15's) co-membership 0.15, with m23's 0.27; best-match Jaccard of the source to m15's axes 0.15 to 0.86; m15's axes in the source: 167 → 0.80, 7 → 0.12, 159 → 0.76, 8 → 0.12, 139 → 0.86, 20 → 0.74, 4 → 0.07, 3 → 0.05, 120 → 0.73, 19 → 0.38, so m15's 7-, 8-, 4- and 3-route groups are absent while its 20-route group is found at 0.74 (j128 0.54, j129 0.50); pooled 147, 166, 27, 8, 26, 12, 75, 116, 28, 38 (source axes 1, 2, 4, 5, 6 and whole-route L8 axes 1, 2, 4, 5, 6; source axis 3 and L8 axis 3 skipped by the 0.8 rule, Jaccard 0.82 and 0.93 with axis 1 of their source); pool to m23's axes 0.80, 0.95, 0.74, 1.00, 0.31, 1.00, 0.55, 1.00, 0.25, 1.00; m23's axes matched in the pool at 0.95, 0.25, 1.00, 0.11, 1.00, 1.00, 0.74, 1.00, 0.05, 0.62 (its m15 axes of 7, 8 and 4 routes missing, its 20-route m15 axis at 0.74, its L8 axes present). The chosen fit took 22 s wall-clock on the rerun (measured); the full 54-fit grid and the five subsample refits were not rerun | 0.272 (0.210 / 0.529 / 0.077); rank-averaged 0.195 (per unit 0.181 / 0.341 / 0.064, m23 0.189 / 0.351 / 0.325); failing-only chance 0.127; recall at 0.5 0.33; decoy hit rate 0.0; floor ratio 1.195 against m23's 2.107 (descriptive) | top-10: +0.120 [+0.014, +0.286], p 0.015 / −0.123 [−0.301, +0.037], p 0.866; rank-averaged: +0.080 [+0.014, +0.170] / −0.093 [−0.227, +0.031]; floor-ratio margin over m23 −0.912 [−1.687, −0.006] (descriptive). 100 pairs resampled; scored in 7.6 s (measured). No lead | 304 + 1 |
| j144 | 2026-12-13 | H21b | `j143_mppca.py --select routes --grid results/h21/j143/axes/j143-source.json`: j143 with one change, K and q are chosen by BIC with each route counted as one observation (the frames' log-likelihood scaled by 593 / 29,279 and the penalty log 593, `route_bic`) instead of each frame; frames, frame space, grid (its 54 fits reused from j143's saved output, reproduced at three cells), EM, fit seed, route descriptor, Hellinger map, Ward, cut schedule and pool as j143. Reason, from j143's label-free output: the frame BIC chose the grid's corner (K 32, q 8) and was still falling along both edges, and at K 32 several components are carried by few routes (151 frames from 4 routes; 109 frames from 10 routes, 40% from one; `j143-components.txt`). Frames within a route are serially dependent (j128's HMM held states for up to 37 frames), so the frame BIC counts each route's evidence about 49 times over and keeps buying components that fit single routes; counting routes is the fully dependent extreme and adds no free parameter. Extending the grid past K 32 was the other option and was not taken, since it keeps the frame count that the corner suggests is wrong. Known exposure: this row was written after j143's score had been read (rank-averaged −0.093 against m23; PedestriansOnRoad per unit 0.064 against m23's 0.325); the rule was fixed from j143's grid and components before j144's own output was seen. Label-free output before scoring (`j144-labelfree.txt`): all three gates passed; **route BIC picks K 8, q 8** (66,926; next 66,982 at K 8, q 6 and 67,000 at K 6, q 6), K inside the grid and q again on its edge; EM converged in 96 iterations; weights 0.076 to 0.186; noise variances 0.16 to 1.47; 69% to 94% of each component's variance in its subspace; frame responsibilities still nearly hard (median largest 1.00; 90th-percentile entropy 0.07 nats); failing routes' median largest share 0.61 and median effective number of components 2.37, every one of the 8 components leading some failing route; Spearman of the Hellinger distance with m15's point distance 0.45 (j143 0.55); group sizes at cut 2 154, 20; cut 3 91, 63, 20; cut 5 63, 38, 33, 20, 20; cut 12 31, 25, 20, 18, 13, 12, 12, 11, 9, 8, 8, 7, so no group of 1 or 2 routes at any cut from 2 to 12 (smallest 7, from cut 10); source sizes 154, 20, 91, 63, 38, 33, 20, 32, 31, 12 (154 routes in two or more axes); **stability over 80% subsamples median 0.52** (per axis 0.56, 0.38, 0.66, 0.60, 0.51, 0.93, 0.50, 0.37, 0.42, 0.56) and over fit seeds 1 and 2 median 0.50, both below j143 (0.56 and 0.66); Spearman of co-membership distance with route-mean distance 0.37 (Ward yardstick 0.59), with Ward's (m15's) co-membership 0.26, with m23's 0.20; **source to j143's source 0.31 to 0.79** (0.73, 0.31, 0.55, 0.40, 0.44, 0.79, 0.36, 0.36, 0.45, 0.57), so a different grouping; best-match Jaccard of the source to m15's axes 0.21 to 0.96; m15's axes in the source: 167 → 0.91, 7 → 0.29, 159 → 0.96, 8 → 0.40, 139 → 0.83, 20 → 0.31, 4 → 0.14, 3 → 0.15, 120 → 0.78, 19 → 0.35, so m15's 7- and 8-route groups are partly found (j143 0.12 and 0.12) and its 20-route group is lost (j143 0.74); pooled 154, 20, 8, 91, 63, 12, 38, 116, 33, 38 (source axes 1 to 6 and whole-route L8 axes 2, 4, 5, 6; L8 axes 1 and 3 skipped by the 0.8 rule, Jaccard 0.88 and 0.84 with source axis 1); pool to m23's axes 0.91, 0.40, 1.00, 0.56, 0.44, 1.00, 0.24, 1.00, 0.25, 1.00; m23's axes matched in the pool at 0.91, 0.29, 1.00, 0.40, 1.00, 1.00, 0.49, 1.00, 0.14, 0.62; pool to j143's pool 0.24 to 1.00. 100 s wall-clock for the source and its checks with the grid reused (measured) | 0.305 (0.269 / 0.529 / 0.115); rank-averaged 0.222 (per unit 0.242 / 0.315 / 0.108, m23 0.189 / 0.351 / 0.325); failing-only chance 0.126; recall at 0.5 0.33; decoy hit rate 0.0; floor ratio 1.661 against m23's 2.107 (descriptive) | top-10: +0.152 [+0.045, +0.336], p 0.001 / −0.090 [−0.217, +0.062], p 0.741; rank-averaged: +0.106 [+0.038, +0.218] / −0.067 [−0.165, +0.024]; floor-ratio margin over m23 −0.447 [−1.002, +0.206] (descriptive). 100 pairs resampled; scored in 9.1 s (measured). No lead | 304 + 2 |
| j145 | 2026-12-13 | H21b | `j143_mppca.py --select routes --grid results/h21/j143/axes/j143-source.json --k 6 --q 10`: j144 with one change, the grid's q range is extended to 10 and 12 at K 6, 8 and 12, and the pair of least route BIC over the extended grid, K 6, q 10, is fitted (passed as `--k 6 --q 10`, so the output's `chosen` shows `overridden` and its edge flags describe j144's pick); frames, frame space, EM, fit seed, route BIC, route descriptor, Hellinger map, Ward, cut schedule and pool as j144. Reason, from j144's label-free output and a scout whose rule was committed before it ran (`fc05a2b`; `j144-q-scout.txt`, activations and pass/fail only): j144's route BIC put q on the grid's edge (q 8); the rule fitted K 6, 8, 12 at q 10 and 12, and took the least cell only if it beat j144's 66,926.2 and its source matched j144's source at a median best-match Jaccard below 0.7. Measured: route BIC 66,238 at K 6, q 10 (the least; 67,046 at K 6, q 12; 67,058 and 67,545 at K 8, q 10 and 12; 71,562 and 73,076 at K 12), so q 10 is inside the extended range at K 6; K 2 to 4 were not fitted at q 10 (unchecked); the scout's source matched j144's at 0.40 to 0.79, median 0.60, so a different grouping. Known exposure: written after j143's and j144's scores had been read (rank-averaged −0.093 and −0.067 against m23); the scout's rule was fixed before its output and does not read a score. Label-free output before scoring (`j145-labelfree.txt`): all three gates passed; EM converged in 29 iterations; weights 0.076 to 0.288; noise variances 0.14 to 1.27; 74% to 95% of each component's variance in its 10-dimensional subspace; frame responsibilities nearly hard (median largest 1.00; 90th-percentile entropy 0.00 nats); failing routes' median largest share 0.70 and median effective number of components 1.90, all 6 components leading some failing route; Spearman of the Hellinger distance with m15's point distance 0.40 (j144 0.45, j143 0.55); group sizes at cut 2 130, 44; cut 3 103, 44, 27; cut 5 44, 40, 37, 27, 26; cut 12 28, 21, 19, 16, 15, 15, 14, 12, 11, 8, 8, 7, so no group of 1 or 2 routes at any cut from 2 to 12 (smallest 7, at cut 12); source sizes 130, 44, 103, 27, 40, 37, 26, 19, 8, 21 (130 routes in two or more axes); **stability over 80% subsamples median 0.47** (per axis 0.64, 0.47, 0.47, 0.40, 0.30, 0.25, 0.78, 0.52, 0.67, 0.28), the lowest of the three tries, and over fit seeds 1 and 2 median 0.69 (seed 1 0.53 to 1.00, seed 2 0.32 to 1.00); Spearman of co-membership distance with route-mean distance 0.20 (Ward yardstick 0.59), with Ward's (m15's) co-membership 0.30, with m23's 0.32; source to j144's source 0.40 to 0.79 and to j143's 0.14 to 0.88; best-match Jaccard of the source to m15's axes 0.07 to 0.75; m15's axes in the source: 167 → 0.71, 7 → 0.30, 159 → 0.66, 8 → 0.42, 139 → 0.75, 20 → 0.45, 4 → 0.15, 3 → 0.16, 120 → 0.65, 19 → 0.19; pooled 130, 166, 44, 8, 103, 27, 12, 40, 116, 37 (source axes 1 to 6 and whole-route L8 axes 1, 2, 4, 5; L8 axis 3 skipped by the 0.8 rule); pool to m23's axes 0.74, 0.95, 0.61, 1.00, 0.61, 0.30, 1.00, 0.26, 1.00, 0.28; m23's axes matched in the pool at 0.95, 0.25, 1.00, 0.30, 1.00, 1.00, 0.45, 0.61, 0.11, 0.62; pool to j144's pool 0.26 to 1.00. 42 s wall-clock for the source and its checks with the grid reused (measured) | 0.298 (0.275 / 0.529 / 0.091); rank-averaged 0.187 (per unit 0.221 / 0.269 / 0.072, m23 0.189 / 0.351 / 0.325); failing-only chance 0.127; recall at 0.5 0.33; decoy hit rate 0.0; floor ratio 1.456 against m23's 2.107 (descriptive) | top-10: +0.146 [+0.025, +0.329], p 0.006 / −0.096 [−0.237, +0.053], p 0.805; rank-averaged: +0.072 [+0.018, +0.146] / −0.101 [−0.219, +0.002]; floor-ratio margin over m23 −0.651 [−1.363, +0.162] (descriptive). 100 pairs resampled; scored in 6.6 s (measured). No lead | 304 + 3 |

### Exploratory, H21b pool, laptop j133+ (2026-12-12), Poincare-ball embedding of the routes' kNN graph pooled with whole-route L8, rows written before any score

Laptop worker 20261213-004116-14359, third in a chain: worker 20261212-093455-19536 began the source (`cfcaa2c`), worker 20261212-143738-6363 finished it with its tests and recipe (`adbc67a`) and ran j133's label-free pass once (saved, uncommitted), and worker 20261212-193609-13444 added j134's opt-in grouping (`2bd288c`) before the usage limit. Worker 20261213-004116-14359 wrote this header (`3423a0c`); worker 20261213-054630-10450 ran the label-free pass of j133 and j134 with the committed code (47 minutes each, measured) and hit the usage limit before committing it; worker 20261213-110009-7273 copied that saved output, refitted the embedding once with the committed code (72 s) and got the same final loss (1.037) and the same source and pool axes for both groupings, then wrote the rows. No score of j133 or j134 existed before its row was committed. One family, at most 5 tries (j133 to j137; parallel workers use j128 to j132, j138 to j142, j143 to j147 and j148 onward, and the orchestrator reconciles the count). Exploratory, dev, H21b only; nothing here can enter the UniAD read, and H27 is not read here.

- **Family choice.** `grep -i "hyperbolic\|poincar"` in this file, `docs/`, `research/` and `results/h21/` found nothing (2026-12-13), so no row embeds routes in a negatively curved space. A tree with branching b has b^depth leaves, so it cannot sit in a few Euclidean dimensions without squashing its leaves together, while a hyperbolic ball's volume grows exponentially with its radius and holds a tree with low distortion (Poincare embeddings, Nickel and Kiela 2017, not in `upstream-99p/docs/CITATION_AUDIT.md`, so unverified). If the failing routes form nested families (a broad kind of failure that splits into narrower ones), an embedding that keeps that nesting might separate m15's small groups from the cloud they sit beside. The two nearest geometry families differ as follows. j78 (diffusion maps) also starts from neighbourhoods, but as a dense Gaussian kernel whose width each route sets from its 7th nearest failing route, built on the 174 failing routes only (each the mean of its frames in a PCA 16 frame space), and it embeds that kernel's random walk in flat (Euclidean) diffusion coordinates, so a distance there says how easily the walk travels between two routes. j86 (Grassmannian) does not use a graph: each route is the subspace its frames span. j133 reads only m15's window mean, like m15, and fits the graph's hop order in the Poincare ball, where a point's radius stands for its depth in a hierarchy and its direction for its branch. Both j78 and j86 lost PedestriansOnRoad and scored at or below m23 (rank-averaged −0.085 and −0.101; `results/h21/j78/`, `results/h21/j86/`).
- **Recipe.** `src/discovery/j133_hyperbolic.py`. Cache keys (checked on the file): `results/savio/f2d-h21b/pool/cache-w50.npz` `route_id`, `meta` (`success`; 174 of 593 failing) and `driving_queries` (593, 3, 24, 896), index 1 of axis 1 the 50-frame window mean (`cache_methods.SUMMARY["window"]`), layer 8. The points are m15's exact Ward input (j91's `m15_points`: cache_methods m03, standardise, PCA 32 on all 593 routes, scores standardised); the script stops unless Ward on them reproduces `m15-source.json` exactly. The graph joins each route to its 10 nearest routes there, made symmetric (an edge if either is among the other's 10). It holds all 593 routes and reads no outcome. The Poincare fit (dimension 5): every ordered pair joined by a path is a positive each epoch; 20 negatives are drawn uniformly per positive and a draw counts only if it is more hops away than the positive (the hop order stands in for Nickel and Kiela's transitive closure, which a kNN graph does not have); the loss is their ranking loss (−log softmax of −d(u, v) against the counted −d(u, v′)); Riemannian SGD multiplies the gradient by (1 − |x|²)²/4 and pulls any point that leaves the ball back to radius 1 − 1e-5; 100 epochs at rate 10 (the first 10 at rate 1), batches of 4,096 pairs, start uniform in [−0.001, 0.001]^5, float64, one CPU thread, torch seed 0. The fit settings were set on synthetic graphs, not on H21b. The 174 failing routes are grouped by average linkage on their pairwise Poincare distances, cut on m15's schedule (`cache_methods.axes_from_partitions`: cuts 2, 3, 5, then 6, 7, ... until 10 distinct axes, largest first within a cut), first 10. Pooled source first, then whole-route L8. torch, numpy, scipy and sklearn; no dependency added. Recipe and tests committed in `adbc67a` before any H21b output. Tests: `tests/test_j133_hyperbolic.py` (6 pass: a balanced tree's 81 leaves are grouped by their three subtrees; the Poincare distance equals its closed form; points stay inside the ball after updates; the source is deterministic; axes hold failing routes only and the embedding is the same when pass/fail is flipped; j134's angle distance ignores radius and keeps the subtrees).
- **Label-free checks** printed by the script before scoring: the Ward gate; graph edges, degree and components; Gromov's four-point delta of the graph's hop metric over 20,000 sampled quadruples, relative to its diameter (0 for a tree, so a check of how tree-like the graph is); the final loss; the Spearman of Poincare distance with hop distance over connected pairs; graph reconstruction mean average precision (MAP, Nickel and Kiela's measure: each route's graph neighbours ranked among all routes by distance) of the Poincare embedding beside a Euclidean PCA of the points with the same dimension and the 32-dimensional points themselves; radius quantiles of the failing routes; over failing pairs, the Spearman of Poincare distance with m15's Euclidean distance and with the two routes' summed depth d(0, u) + d(0, v), and of the angle between their directions with m15's distance; per cut 2 to 12 the group sizes and groups of 1 or 2 routes (near-singletons); axis sizes; stability over 5 random 80% subsamples of the failing routes (graph and embedding refitted, passing routes kept); best-match Jaccard both ways to m15's axes and to average linkage on m15's Euclidean points; j65's co-membership checks and the co-membership Spearman with m23; and, report only, the source at dimension 2 and 10, 5 and 20 neighbours, and seeds 1 and 2. `match.py` gives best-match Jaccard of the pool to m23's axes.
- **Pool and scoring** exactly as `results/h21/j123/commands.sh`: `sprint_score.py`, gaps CustomObstacles, Wall, PedestriansOnRoad, the six decoys, 2,000 replicates, manifest `results/h21/j18/manifest-pair-fixed.json` (pair without `-sNN`), rivals B3-behaviour (primary) and m23, B3-infraction reported, rank-averaged by `score_views.py`. Also reported, descriptive only: the floor-ratio margin over m23 (freeze-rule candidate B, by `floor.py`). Outputs `results/h21/j133/`. The tried count is 304 on `origin/main` (after j128 and j129). Two unlanded branches add rows past it (checked 2026-12-13 on every `origin/lw/*` branch in this clone, `20261211-174716-29206` through `20261213-054642-17529`): j143, j144 and j145 as 304 + 1 to 304 + 3 on `origin/lw/20261213-054626-31695`, and j148 as 304 + 1 on `origin/lw/20261213-054642-17529`. Counting those four, this worker writes j133 as 308 + 1; the orchestrator reconciles on landing.
- **Rules fixed now** (copied from j123). Lead = a row whose rank-averaged difference from m23 has its 95% pair-bootstrap interval above zero. A lead is frozen in a committed `results/h21/j133/heldout-protocol.md` and the section stops; this worker does not score H27. A try after j133 runs only if no earlier try is a lead, changes one thing, and takes its reason from label-free output or the scores already read; its row is committed before its score. Stop early when two tries sit at or below m23 with intervals including or below zero and no label-free sign of a different grouping. The per-unit median margin is not used to pick anything (`results/h21/median-reversal/report.md`).

| id | date | pool | mechanism | score (CustomObstacles / Wall / PedestriansOnRoad) | minus B3-behaviour / minus m23 [95%] | methods tried |
|---|---|---|---|---|---|---|
| j133 | 2026-12-13 | H21b | `j133_hyperbolic.py` defaults: m15's points (window mean, L8, standardise, PCA 32 on all 593 routes, scores standardised); symmetric 10-nearest-neighbour graph on all 593 routes; Poincare ball of dimension 5 fitted to the graph's hop order (ranking loss, 20 negatives, Riemannian SGD, 100 epochs, torch seed 0); average linkage on the 174 failing routes' Poincare distances, m15's schedule, first 10; pooled source first, then whole-route L8. Label-free output before scoring (`results/h21/j133/j133-labelfree.txt`): the Ward gate passed; graph 4,038 edges, degree 10 / 12 / 19 / 38 (minimum, median, 90th percentile, maximum), one component, hop diameter 8; Gromov four-point delta over 20,000 quadruples at most 2 (0.25 of the diameter), mean 0.35, so the graph is only loosely tree-like; final loss 1.037; Spearman of Poincare distance with hop distance 0.78; graph reconstruction MAP 0.393 in the ball, 0.355 for a Euclidean PCA of the same dimension and 0.907 for the 32-dimensional points themselves; failing routes' radius 0.596 / 0.838 / 0.964 / 0.997 / 0.999 (minimum, 10th, 50th, 90th percentile, maximum), so most sit near the rim; **over failing pairs, Spearman of Poincare distance with m15's Euclidean distance 0.0002 and with the two routes' summed depth d(0, u) + d(0, v) 0.784**, so the distance mostly records how deep two routes sit, not where they are; the angle between their directions has Spearman 0.080 with m15's distance; **group sizes at every cut are one large group and single routes**: cut 2 173, 1; cut 3 172, 1, 1; cut 5 170, 1, 1, 1, 1; cut 8 163, 5 and six of 1; cut 12 159, 5 and ten of 1; source sizes 173, 1, 172, 1, 170, 1, 1, 169, 1, 168 (five single-route axes and five of 168 to 173 routes; 173 routes in two or more axes); stability over 80% subsamples median 0.985 (per axis 0.99, 1.00, 0.99, 1.00, 0.99, 0.01, 0.01, 0.98, 1.00, 0.97); Spearman of co-membership distance with route-mean distance −0.05 (Ward yardstick 0.59), with Ward's (m15's) co-membership −0.05, with m23's −0.03; best-match Jaccard of the source to m15's axes 0.01 to 0.95; m15's axes in the source: 167 → 0.95, 7 → 0.04, 159 → 0.91, 8 → 0.05, 139 → 0.79, 20 → 0.12, 4 → 0.02, 3 → 0.02, 120 → 0.68, 19 → 0.11; average linkage on m15's Euclidean points also chains (172, 2, 169, 3, 164, 4, 1, 163, 1, 156) and is matched in the source at 0.01 to 0.98; report only: at dimension 2 and 10, 5 and 20 neighbours, and seeds 1 and 2 the source keeps the same shape (one group of 166 to 173 routes and groups of 1 to 3), and m15's 7-, 8-, 4- and 3-route groups reach at most 0.04, 0.12, 0.02 and 0.02; pooled 173, 1, 8, 1, 12, 116, 1, 38, 1, 5 (source axes 1, 2, 4, 6, 7 and whole-route L8 axes 2, 4, 5, 6, 7; the source's 172- to 168-route axes and L8's 166-route axis are dropped as Jaccard ≥ 0.8 with the first); pool to m23's axes 0.95, 0.01, 1.00, 0.01, 1.00, 1.00, 0.05, 1.00, 0.01, 1.00; m23's axes matched in the pool at 0.95, 0.25, 1.00, 0.08, 1.00, 1.00, 0.49, 1.00, 0.03, 1.00, so the pool is m23's L8 axes plus one near-all-failing axis and four single routes, without m15's 7-, 8-, 20- and 4-route groups. 46 min 56 s wall-clock for the source and its 11 refits, measured | 0.269 (0.210 / 0.529 / 0.068); rank-averaged 0.197 (per unit 0.183 / 0.350 / 0.057, m23 0.189 / 0.351 / 0.325); failing-only chance 0.112; recall at 0.5 0.33; decoy hit rate 0.0; floor ratio 1.192 against m23's 2.107 (descriptive) | top-10: +0.117 [−0.025, +0.276], p 0.062 / −0.125 [−0.318, +0.000], p 0.997; rank-averaged: +0.081 [−0.006, +0.180] / −0.092 [−0.241, −0.000]; floor-ratio margin over m23 −0.915 [−1.783, −0.153] (descriptive). Scored in 2.0 s (measured). No lead | 308 + 1 |
| j134 | 2026-12-13 | H21b | `j133_hyperbolic.py --grouping angle`: j133 with one change, average linkage reads the angle at the ball's centre between the failing routes' directions instead of their Poincare distance; the graph, the fitted embedding (same final loss, 1.037), the cut schedule and the pool are j133's. Runs only if j133 is not a lead. Reason, from label-free output only (option committed in `2bd288c` and this row committed before j133 or j134 was scored): in j133 the Poincare distance over failing pairs follows the two routes' summed depth (Spearman 0.784) and not m15's distance (0.0002), and the failing routes sit near the rim (median radius 0.964), so average linkage peels off the deepest routes one at a time; in a Poincare embedding the radius carries depth and the direction carries the branch, so the angle drops depth and keeps branch. Label-free output before scoring (`results/h21/j133/j134-labelfree.txt`): the gates and every graph and embedding check equal j133's; group sizes at cut 2 89, 85; cut 3 89, 55, 30; cut 5 89, 55, 27, 2, 1; cut 8 88, 49, 27, 4, 2, 2, 1, 1; cut 12 85, 34, 15, 14, 12, 4, 3, 2, 2, 1, 1, 1, so groups of 1 or 2 routes appear from cut 4 (1 at cut 4, 5 at cut 12); source sizes 89, 85, 55, 30, 27, 2, 1, 88, 1, 53 (174 routes in two or more axes); stability over 80% subsamples median 0.633 (per axis 0.92, 0.66, 0.70, 0.61, 0.56, 0.05, 0.06, 0.90, 0.01, 0.70); Spearman of co-membership distance with route-mean distance 0.10 (Ward yardstick 0.59), with Ward's (m15's) co-membership 0.04, with m23's 0.08; best-match Jaccard of the source to m15's axes 0.01 to 0.56; m15's axes in the source: 167 → 0.53, 7 → 0.12, 159 → 0.56, 8 → 0.09, 139 → 0.45, 20 → 0.22, 4 → 0.08, 3 → 0.25, 120 → 0.42, 19 → 0.24; average linkage on m15's Euclidean points matched in the source at 0.01 to 0.54; source to j133's source 0.01 to 1.00 (0.51, 0.49, 0.32, 0.17, 0.16, 0.01, 1.00, 0.51, 1.00, 0.32), so a different grouping; report only: at dimension 2 and 10, 5 and 20 neighbours, and seeds 1 and 2 the chosen axes are matched at 0.02 to 0.83, 0.01 to 0.97, 0.03 to 0.76, 0.01 to 0.82, 0.01 to 0.97 and 0.01 to 0.95, and m15's 7-, 8-, 4- and 3-route groups reach at most 0.29, 0.19, 0.17 and 0.67 (the 3-route group only at dimension 10); pooled 89, 166, 85, 8, 55, 30, 12, 116, 2, 38 (source axes 1, 2, 3, 4, 6 and whole-route L8 axes 1, 2, 4, 5, 6); pool to m23's axes 0.53, 0.95, 0.52, 1.00, 0.38, 0.18, 1.00, 1.00, 0.12, 1.00; m23's axes matched in the pool at 0.95, 0.25, 1.00, 0.09, 1.00, 1.00, 0.49, 1.00, 0.07, 0.62 (its m15 axes of 7, 8, 20 and 4 routes missing, its L8 axes present); pool to j133's pool 0.11 to 1.00. 46 min 46 s wall-clock for the source and its 11 refits, measured | 0.275 (0.210 / 0.529 / 0.085); rank-averaged 0.175 (per unit 0.177 / 0.274 / 0.073, m23 0.189 / 0.351 / 0.325); failing-only chance 0.122; recall at 0.5 0.33; decoy hit rate 0.1; floor ratio 1.276 against m23's 2.107 (descriptive) | top-10: +0.122 [+0.000, +0.289], p 0.025 / −0.120 [−0.298, +0.019], p 0.908; rank-averaged: +0.059 [+0.005, +0.136] / −0.114 [−0.241, −0.005]; floor-ratio margin over m23 −0.831 [−1.551, +0.004] (descriptive). Scored in 2.3 s (measured). No lead | 308 + 2 |

**Stopped after j134 (2 of 5 tries; 308 + 2 = 310 methods tried by this worker's count, after j143 to j145 on `origin/lw/20261213-054626-31695` and j148 on `origin/lw/20261213-054642-17529`; the orchestrator reconciles).** No lead: neither row's rank-averaged difference from m23 has its interval above zero (j133 −0.092 [−0.241, −0.000]; j134 −0.114 [−0.241, −0.005], both below zero; measured). Both keep CustomObstacles and Wall at m23's top-10 level (0.210 and 0.529) through m23's whole-route L8 axes, and both lose PedestriansOnRoad (top-10 0.068 and 0.085 against m23's 0.444), as j71 to j129 did. On the rank-averaged score j134 is above B3-behaviour (+0.059 [+0.005, +0.136]) and j133's interval includes zero (+0.081 [−0.006, +0.180]). The stop rule holds, read this way: j134 was the label-free sign j133 left (its Poincare distance followed the routes' depth, not their position), it was tried, and it scored the same. No label-free output points to a third grouping. The embedding keeps little of m15's geometry under either reading (Spearman with m15's distance 0.0002 for the Poincare distance and 0.080 for the angle). The ball reconstructs the graph far worse than the 32-dimensional points the graph was built from (MAP 0.33 to 0.50 at every dimension, neighbour count and seed tried, against 0.91), and the graph is only loosely tree-like (four-point delta up to 0.25 of its diameter), so the premise that the failing routes form a hierarchy has no support here. At no dimension, neighbour count or seed does either grouping come near m15's 7-, 8- or 4-route groups (at most 0.29, 0.19 and 0.17). Those settings do move j134's groups (matched at 0.01 to 0.97; 80% subsample stability 0.63), but that is instability with no label-free reason to prefer one setting, and choosing among them would be tuning on the score. Nothing is frozen, there is no `heldout-protocol.md`, and H27 was not read. Report: `results/h21/j133/report.md`.

### Exploratory, H21b pool, laptop j148+ (2026-12-13), Dirichlet-process mixture of frames, rows written before any score

Laptop worker 20261213-054642-17529. One family, at most 5 tries (j148 to j152; parallel workers use j133 to j137 and j143 to j147, and the orchestrator reconciles the count). Exploratory, dev, H21b only; nothing here can enter the UniAD read, and H27 is not read here.
- **No Dirichlet-process or variational mixture was tried before.** `grep -i` for Dirichlet, DPMM, variational, BayesianGaussianMixture and GMM in this file and in `src/` (2026-12-13) finds only fixed-K Gaussian mixtures with K chosen by BIC: m49 (diagonal, failing routes' L8 window means, PCA 16, one axis per component; seed-fragile), j18/j19 (all 593 routes' window means, PCA 32, hard assignment, components as axes) and j12 (passing routes only, as a residual). "Dirichlet" otherwise appears only as LDA's topic prior (j108). So this is a new family, not a change of an old one.
- **How it differs from the closest families.** (a) m49 and j18 fit a mixture to **route** points (one window mean per route) and make each component an axis; j148 fits the mixture to **frames** (29,279 of them) and describes a route by the share of its frames in each component, then groups routes by Ward. (b) j108/j109/j123 quantise frames with a hard k-means codebook of a fixed size; j148's assignment is soft (a posterior responsibility per frame) and the number of components in use is inferred by the stick-breaking prior, not fixed. j109 is the nearest grouping rule (Ward on square-root codeword frequencies, the same Hellinger geometry). (c) j128/j129 fit a diagonal-Gaussian hidden Markov model to the same frames (all 593 routes) and group failing routes by Ward on the Hellinger map of mean state occupancy plus transitions. j148 is a mixture with no transitions (frames exchangeable within a route), lives in m15's frame space (standardised PCA 32, as j123) rather than j09's RMS-scaled PCA 16, and lets the prior set the number of states instead of BIC over {4, 6, 8}.
- **Recipe.** `src/discovery/j148_dpmm.py`. Cache keys as j123 (checked on the files, 2026-12-13): `results/savio/f2d-h21b/pool/frames.npz` `frames` (593, 4, 50, 896) float16 with `layers` [5, 8, 10, 20], `site` `driving_queries`, `n_frames`, `route_id`, `meta`; `results/savio/f2d-h21b/pool/cache-w50.npz` `driving_queries` (593, 3, 24, 896), index 1 of axis 1 the 50-frame window mean, layer 8, `route_id`, `meta` (`success`). Each valid frame, `frames[:, layers.index(8), 50 − n_frames:]`, goes into m15's space by j51's `m15_frame_clouds` (j123's `route_clouds`). One sklearn `BayesianGaussianMixture` (`weight_concentration_prior_type="dirichlet_process"`, diagonal covariance, `n_init` 4, `random_state` 0, `max_iter` 2000, sklearn's default tolerance and priors otherwise) on all valid frames of all 593 routes. Each failing route is its mean posterior responsibility over its valid frames (W = all, 21 to 50, as j123); its point is the square root of that vector (Hellinger embedding). Ward on the 174 failing points, m15's cut schedule (cuts 2, 3, 5, then 6, 7, ... until 10 distinct axes, largest first within a cut), first 10. Pooled source first, then whole-route L8 (m23's order). No dependency added (sklearn, scipy, joblib threads). Tests: `tests/test_j148_dpmm.py` (5 pass: 600 frames from 3 known Gaussians leave exactly 3 components above 1% under truncation 20, with weights 0.5, 0.3, 0.2; the truncation rule moves past a binding T (8 Gaussians, T 8 then 20); the ELBO correction equals the stick-prior normaliser term, checked against the explicit expectation; the source is deterministic with a fixed seed and its Hellinger rows have unit length; failing routes of three planted types are grouped back, every axis holds failing routes only, cut 2 partitions them, and scrambling passing routes' vectors leaves the axes unchanged).
- **Label-free choice of truncation T and concentration gamma, fixed here before any H21b output.** At each T in 30, 60, 120, fit gamma in 0.1, 1 and 10 and keep the gamma with the highest evidence lower bound (ELBO). sklearn's bound drops constants; the one that depends on gamma is T log gamma (the T Beta(1, gamma) stick normalisers), so it is added back before gammas are compared; bounds at different T are never compared. Accept the first T at which the kept fit leaves at least 5 components at or below 1% weight (the truncation does not bind). Diagonal covariance stays unless the within-component correlation check (median over used components of the mean absolute off-diagonal correlation, responsibility-weighted) is above 0.3; then full covariance is the next one-change try. Never chosen by score.
- **Label-free checks** printed before scoring: the three gates; every fit's ELBO, sklearn bound, components above 1%, convergence and iterations; the kept fit's sorted weights; the within-component correlation; components used by the failing routes and their effective number per route; the Spearman of the Hellinger distance with m15's point distance; group sizes and groups of 1 or 2 routes at cuts 2 to 12; axis sizes; best-match Jaccard both ways to m15's axes; co-membership Spearman with m15's (beside Ward's yardstick) and m23's axes; stability over 5 random 80% subsamples of the failing routes (mixture refitted on the kept routes' frames); and, report only, the source at mixture seeds 1 and 2 and at 2T. `match.py` gives best-match Jaccard to m15-source.json and m23.json.
- **Pool and scoring** exactly as `results/h21/j123/commands.sh`: `sprint_score.py`, gaps CustomObstacles, Wall, PedestriansOnRoad, the six decoys, 2,000 replicates, manifest `results/h21/j18/manifest-pair-fixed.json` (pair without `-sNN`), rivals B3-behaviour (primary) and m23, B3-infraction reported, rank-averaged by `score_views.py`. Also reported, descriptive only: the floor-ratio margin over m23 (freeze-rule candidate B, by `floor.py`). Outputs `results/h21/j148/`. Tried count: 304 on `origin/main`; the unlanded j133 branches (`origin/lw/20261212-143738-6363`, `-193609-13444`, `20261213-004116-14359`) and j143 branches (`origin/lw/20261212-193628-22412`, `20261213-004121-12013`) hold no scored row at the refs this worker sees (not fetched), so j148 is try 305 by this worker's count; the orchestrator reconciles.
- **Rules fixed now** (copied from j123). Lead = a row whose rank-averaged difference from m23 has its 95% pair-bootstrap interval above zero. A lead is frozen in a committed `results/h21/j148/heldout-protocol.md` and the section stops; this worker does not score H27. A try after j148 runs only if no earlier try is a lead, changes one thing, and takes its reason from label-free output or the scores already read; its row is committed before its score. Stop early when two tries sit at or below m23 with intervals including or below zero and no label-free sign of a different grouping. The per-unit median margin is not used to pick anything (`results/h21/median-reversal/report.md`).
- **j149, one change, written before any j149 output** (laptop worker 20261213-110017-26607, resuming after the first worker hit its usage limit; it merged `origin/lw/20261213-054642-17529` at `8baecc6` and checked that j148's row was committed at 06:05:10, before its score at 06:06:43, and that the score commit filled only the score columns). Every mixture fit, in the T-and-gamma rule, the source, the subsample refits and the report-only runs, becomes the fit with the highest corrected ELBO over a block of 4 mixture seeds (`--restarts 4`; block b is seeds 4b to 4b + 3, each with sklearn's `n_init` 4, so 16 initialisations; block 0 holds j148's own seed-0 fit, so no fit can have a lower bound than j148's). **Reason, label-free:** j148's chosen fit had the lowest bound of the three seeds it reported at the same T 60 and gamma 10 (−456,883.5 at seed 0, −450,452.8 at seed 1, −452,066.2 at seed 2), so four initialisations do not reach the best optimum the objective itself can find, and the axes moved with the seed (seed 2 matched the chosen axes at 0.17 to 0.91 and lost m15's 8-route group). A timing check by this worker at T 60, gamma 10 (bounds only, no labels) gave seed 3 −456,773.2, so seed 1 leads block 0 there; the rule still reruns at every T and gamma. The report-only runs become seed blocks 1 and 2 (seeds 4 to 7 and 8 to 11) and 2T with block 0. Nothing else changes: frames, space, prior grid, T rule, Hellinger embedding, Ward schedule, pool and scoring are j148's. `--stage` runs the source, the stability check and the sensitivity runs as separate processes so that each stays under ten minutes; with `--restarts 1` the source stage reproduces j148's axes exactly (checked by this worker). Tried count: j149 is 304 + 2 on this branch; `origin/lw/20261213-054626-31695` holds scored j143 to j145 (three more counts), and j133 on `origin/lw/20261213-054630-10450` holds no scored row at the ref this worker sees; the orchestrator reconciles.

| id | date | pool | mechanism | score (CustomObstacles / Wall / PedestriansOnRoad) | minus B3-behaviour / minus m23 [95%] | methods tried |
|---|---|---|---|---|---|---|
| j148 | 2026-12-13 | H21b | `j148_dpmm.py` defaults: every valid L8 frame of all 593 routes in m15's space (29,279 frames); Dirichlet-process mixture of diagonal Gaussians (sklearn `BayesianGaussianMixture`, `n_init` 4, seed 0), T and gamma by the label-free rule; each failing route its mean responsibility over its valid frames; Ward on the square roots (Hellinger), m15's schedule, first 10; pooled source first, then whole-route L8. Label-free output before scoring: all three gates passed (frame space's route points within 0.000111 of m15's; Ward reproduces `m15-source.json`); **T 30 binds** (27 components above 1% at every gamma, more than 30 − 5), so **the rule took T 60, where gamma 10 has the highest corrected ELBO** (−456,883.5 against −456,941.8 at gamma 1 and −457,068.5 at gamma 0.1; at T 30 gamma 1 was highest); every fit converged (123 to 139 iterations); **41 components above 1%** (largest weight 0.041), and the 19 at or below 1% hold 0.12 of the weight; the number used is not well pinned: 27 at T 30, 41 at T 60, 34 at T 120, 39 and 36 at mixture seeds 1 and 2 (report only), and the bound keeps rising with T, so the prior does not settle the number of frame states on these data; within-component mean absolute correlation median 0.23 (max 0.45), under the 0.3 line, so diagonal stays; the failing routes put above 1% on 59 components, effective components per failing route 1.0, 1.5, 5.0, 8.1, 10.6 (0, 10, 50, 90, 100%); Spearman of the Hellinger distance with m15's point distance 0.63 (j128 0.41, j123 0.48), so closer to the mean geometry than the HMM and codeword rows; group sizes at cut 2 124, 50; cut 3 94, 50, 30; cut 5 58, 50, 30, 28, 8; cut 12 33, 30, 19, 18, 18, 9, 9, 9, 8, 8, 8, 5, so **no group of 1 or 2 routes at any cut from 2 to 12** (smallest 5, from cut 9); source sizes 124, 50, 94, 30, 58, 28, 8, 33, 17, 40 (cuts 2, 2, 3, 3, 5, 5, 5, 6, 6, 7; every failing route in two or more axes); stability over 80% subsamples median 0.73 (per axis 0.88, 0.75, 0.72, 0.86, 0.57, 0.81, 1.00, 0.53, 0.50, 0.40); mixture seeds 1 and 2, report only: the chosen axes are matched at 0.40 to 1.00 and 0.17 to 0.91; T 120, report only: 0.17 to 0.88; co-membership Spearman with route-mean distance 0.14 (Ward yardstick 0.59), with Ward's (m15's) co-membership 0.17, with m23's 0.36, so no collapse to m15; best-match Jaccard of the source to m15's axes 0.21 to 1.00; m15's axes in the source: 167 → 0.67, 7 → 0.17, 159 → 0.63, **8 → 1.00**, 139 → 0.71, **20 → 0.85**, 4 → 0.10, 3 → 0.07, 120 → 0.58, 19 → 0.34, so m15's 8-route group is source axis 7 exactly and its 20-route group is close to source axis 9 (17 routes), while its 7-, 4- and 3-route groups are absent; the 8-route group also appears at seed 1 (1.00) but not at seed 2 (0.17) or T 120 (0.17); pooled 124, 166, 50, 8, 94, 30, 12, 58, 116, 28 (source axes 1 to 6 and whole-route L8 axes 1, 2, 4, 5), so source axes 7 to 10, including the 8-route one, are outside the pool; pool to m23's axes 0.76, 0.95, 0.66, 1.00, 0.65, 0.27, 1.00, 0.39, 1.00, 0.23; m23's axes matched in the pool at 0.95, 0.25, 1.00, 0.09, 1.00, 1.00, 0.40, 0.66, 0.07, 0.62 (its m15 axes of 7, 8 and 4 routes missing, its L8 axes present). 8 min 28 s wall-clock for the tests, source, checks and pool under a load average near 15 (measured) | 0.273 (0.210 / 0.529 / 0.081); rank-averaged 0.176 (per unit 0.174 / 0.293 / 0.061, m23 0.189 / 0.351 / 0.325); failing-only chance 0.123; recall at 0.5 0.33; decoy hit rate 0.0; floor ratio 1.205 against m23's 2.107 (descriptive) | top-10: +0.121 [+0.013, +0.291], p 0.015 / −0.121 [−0.286, +0.030], p 0.886; rank-averaged: +0.060 [+0.014, +0.143] / −0.112 [−0.243, +0.012]; floor-ratio margin over m23 −0.902 [−1.621, +0.015] (descriptive). Scored in 7.2 s (measured). No lead | 304 + 1 |
| j149 | 2026-12-13 | H21b | `j148_dpmm.py --restarts 4`: j148 with one change, every mixture fit is the one with the highest corrected ELBO over a block of 4 mixture seeds (block b is seeds 4b to 4b + 3, each `n_init` 4); frames, space, prior grid, T rule, Hellinger embedding, Ward schedule and pool are j148's. Label-free output before scoring (run by worker 20261213-110017-26607 with `--stage source`, `stability`, `sensitivity`; checked by worker 20261213-160240-25482 before this row: one refit at T 60, gamma 10, seed 1 gives the same bound and the same 10 source axes, the pool and the four best-match lists recompute identically): all three gates passed (frame space within 0.000111 of m15's points; Ward reproduces `m15-source.json`); T 30 binds again (best of the block 29 components above 1% at every gamma), so **the rule took T 60, gamma 10, seed 1** (corrected ELBO −450,452.8 against −450,511.1 at gamma 1 and −450,637.8 at gamma 0.1; 6,430.7 above j148's chosen −456,883.5; block 0 at gamma 10: seeds 0 to 3 −456,883.5, −450,452.8, −452,066.2, −456,773.2); converged in 202 iterations; **39 components above 1%** (largest weight 0.046), the 21 at or below 1% hold 0.122 of the weight; within-component mean absolute correlation median 0.23 (max 0.45), so diagonal stays; the failing routes put above 1% on 59 components, effective components per failing route 1.0, 1.5, 5.0, 8.2, 10.3 (0, 10, 50, 90, 100%); Spearman of the Hellinger distance with m15's point distance 0.60 (j148 0.63); group sizes at cut 2 137, 37; cut 3 102, 37, 35; cut 5 54, 40, 37, 35, 8; cut 12 21, 20, 20, 20, 18, 15, 15, 11, 9, 9, 8, 8, so no group of 1 or 2 routes at any cut from 2 to 12 (smallest 8); source sizes 137, 37, 102, 35, 54, 40, 8, 45, 9, 19 (cuts 2, 2, 3, 3, 5, 5, 5, 6, 6, 7; 156 of 174 failing routes in two or more axes); best match of j148's source axes in j149's 0.40 to 1.00 (0.91, 0.74, 0.83, 0.86, 0.63, 0.46, 1.00, 0.40, 0.89, 0.51); stability over 80% subsamples median 0.67 (j148 0.73; per axis 0.88, 0.67, 0.72, 0.64, 0.40, 0.60, 1.00, 0.46, 0.24, 0.53); report only: seed block 1 (best seed 7, −454,002.6, 38 used) matches the chosen axes at 0.37 to 1.00, seed block 2 (best seed 9, −455,399.9, 37 used) at 0.31 to 1.00, T 120 (seed 3, 41 used) at 0.13 to 1.00, so neither other block beats block 0's bound; co-membership Spearman with route-mean distance 0.04 (Ward yardstick 0.59), with Ward's (m15's) co-membership 0.19, with m23's 0.42; best-match Jaccard of the source to m15's axes 0.07 to 1.00; m15's axes in the source: 167 → 0.75, 7 → 0.17, 159 → 0.70, **8 → 1.00**, 139 → 0.79, **20 → 0.95**, 4 → 0.10, 3 → 0.07, 120 → 0.67, 19 → 0.37, so m15's 8-route group is source axis 7 exactly and now holds at both other seed blocks (1.00, 1.00; j148 lost it at seed 2), though not at T 120 (0.13); m15's 20-route group is source axis 10 (19 routes) at 0.95; pooled 137, 166, 37, 8, 102, 35, 12, 54, 40, 8 (source axes 1 to 7 and whole-route L8 axes 1, 2, 4; L8 axis 3 skipped at Jaccard ≥ 0.8), so **the 8-route m15 group is now inside the pool** (outside in j148); pool to m23's axes 0.82, 0.95, 0.88, 1.00, 0.68, 0.24, 1.00, 0.42, 0.25, 1.00; m23's axes matched in the pool at 0.95, 0.25, 1.00, 1.00, 1.00, 0.82, 0.54, 0.88, 0.10, 0.62 (m23's m15 axes of 167 and 8 routes at 0.95 and 1.00, its 20-route m15 axis only at 0.54 since source axis 10 is outside the pool, its 7- and 4-route m15 axes missing at 0.25 and 0.10; its five L8 axes at 1.00, 1.00, 0.82, 0.88, 0.62). Wall-clock of the three stages not recorded; the check refit took 41 s (measured) | 0.274 (0.179 / 0.529 / 0.114); rank-averaged 0.182 (per unit 0.179 / 0.292 / 0.074, m23 0.189 / 0.351 / 0.325); failing-only chance 0.127; recall at 0.5 0.33; decoy hit rate 0.0; floor ratio 1.277 against m23's 2.107 (descriptive) | top-10: +0.122 [+0.016, +0.298], p 0.009 / −0.121 [−0.284, +0.029], p 0.877; rank-averaged: +0.066 [+0.015, +0.144] / −0.107 [−0.242, +0.017]; floor-ratio margin over m23 −0.830 [−1.550, +0.078] (descriptive). Scored in 6.3 s (measured). No lead | 310 + 1 |

**Stopped after j149 (2 of 5 tries; 310 + 1 = 311 methods tried by this worker's count: `origin/main`'s 310, from j134's stop line above, already counts j148, and j153 on `origin/lw/20261213-111045-4693` holds no scored row at `f155f1e`; the orchestrator reconciles).** No lead: neither row's rank-averaged difference from m23 has its interval above zero (j148 −0.112 [−0.243, +0.012]; j149 −0.107 [−0.242, +0.017]; measured). Both are above B3-behaviour on the rank-averaged score (+0.060 [+0.014, +0.143]; +0.066 [+0.015, +0.144]). Both keep CustomObstacles and Wall at m23's top-10 level (0.210 or 0.179, and 0.529) and lose PedestriansOnRoad (top-10 0.081 and 0.114 against m23's 0.444), as j71 to j134 did. The stop rule holds, read this way: j149 was the label-free sign j148 left (its chosen fit had the lowest bound of the seeds it reported, and the axes moved with the seed); keeping the best of four seeds raised the bound by 6,430.7, made m15's 8-route group hold at all three seed blocks and brought it into the pool, and the score did not move (0.176 to 0.182). No label-free output points to a third grouping: the within-component correlation stays under the 0.3 line (median 0.23), so full covariance is not argued; the one variation that moves the axes most, T 120 (matched at 0.13 to 1.00), is outside the fixed T rule, and bounds at different T do not compare; and m15's 7- and 4-route groups are absent from the source at every seed block and T tried (at most 0.17 and 0.10), so no setting of this family reaches them. Choosing among settings by their effect on those groups would be tuning on the post hoc reading that they carry PedestriansOnRoad. Nothing is frozen, there is no `heldout-protocol.md`, and H27 was not read. Report: `results/h21/j148/report.md`.

### Exploratory, H21b pool, laptop j153+ (2026-12-13), self-organising map of frames, earth mover's distance on the lattice, rows written before any score

Laptop worker 20261213-111045-4693. One family, at most 5 tries (j153 to j157; the parallel worker uses j148 to j152, and the orchestrator reconciles the count). Exploratory, dev, H21b only; nothing here can enter the UniAD read, and H27 is not read here.
- **Family choice.** `grep -i` of this log for self-organ, Kohonen and `SOM ` found no row (2026-12-13). The closest rows quantise frames or compare frame distributions: the flat codebooks u01 to u14 (64 codewords over tokens), j108 and j109 (k-means codewords, LDA topics or Ward on Hellinger) and j123 and j124 (aIB over k-means codewords); the sliced 2-Wasserstein distance between frame clouds (j51, j52); and the frame mixtures on branches not yet on main (mixture of probabilistic PCA j143 to j145, Dirichlet-process mixture j148), where each route is its mean responsibility and Ward groups the Hellinger points. A self-organising map (Kohonen 1982, Biological Cybernetics; not in `upstream-99p/docs/CITATION_AUDIT.md`, so unverified) is a codebook whose nodes sit on a 2-D lattice and are trained so that nodes near each other on the lattice hold similar frames. How it differs:
  - **From the flat codebooks and the mixtures.** There, two different codewords or components are equally far apart, so two routes whose frames fall on neighbouring codewords count as far apart as two routes on opposite ends. Here the distance between two routes is the earth mover's distance between their node histograms with ground cost the lattice distance, so two routes that visit adjacent nodes count as close.
  - **From j51 and j52.** j51 moves frames in the 32-dimensional space itself, with no quantisation. Here frames are first pooled into map nodes and mass moves along the 2-D lattice, so distance is measured on the map's ordering, not in the frame space.
- **Recipe.** `src/discovery/j153_som.py`. Cache keys (checked on the files, 2026-12-13): `results/savio/f2d-h21b/pool/frames.npz` `frames` (593, 4, 50, 896) float16 with `layers` [5, 8, 10, 20], `site` `driving_queries`, `n_frames` 21 to 50 (29,279 frames), `route_id`, `meta`; `results/savio/f2d-h21b/pool/cache-w50.npz` `driving_queries` (593, 3, 24, 896), index 1 of axis 1 the 50-frame window mean, layer 8, `route_id`, `meta` (`success`). Each valid frame, `frames[:, layers.index(8), 50 − n_frames:]`, goes into m15's space by j51's `m15_frame_clouds`, through j123's `route_clouds`. The script stops unless both files agree on routes and outcomes, the frame space's route points equal m15's points (within 1e-3), and Ward on m15's points reproduces `m15-source.json` exactly. The map is a batch self-organising map on all 29,279 frames of the 593 routes (no failure label enters the fit): weights start at distinct frames drawn with seed 0; each epoch sets every node to the mean of the frames weighted by a Gaussian of the lattice distance between the node and each frame's best-matching node; the Gaussian's width shrinks geometrically from half the lattice's longer side to 1 node. Each failing route is the histogram of all its valid frames (at most 50, as j123) over the nodes. The distance between two failing routes is the exact earth mover's distance between their histograms, ground cost the Euclidean lattice distance, solved by linear programming on the two supports (scipy HiGHS). Average linkage on the 174 failing routes' distances gives one tree, cut on m15's schedule (`cache_methods.axes_from_partitions`: cuts 2, 3, 5, then 6, 7, ... until 10 distinct axes, largest first within a cut). Pooled source first, then whole-route L8 (m23's order, as j123). numpy and scipy only; no dependency added. Tests: `tests/test_j153_som.py` (6 pass: frames from 3 separated Gaussians take 3 disjoint node regions; the map and the source are deterministic for a fixed seed and the map changes with the seed; the distance of a histogram to itself is 0, between point masses at lattice (0, 0) and (3, 4) it is 5, adjacent nodes are closer than far ones, and a half-mass move of one node costs 0.5; a hand-checked case with disjoint supports; the source holds failing routes only and is unchanged when passing routes' histograms are scrambled; the lattice rule below on a constructed table).
- **Lattice and epochs, by a label-free rule fixed now** (`choose` in the script, before any H21b output). A scout fits the map at lattices 6×6, 8×8, 10×10 and 12×12 and at 20, 50 and 100 epochs (seed 0), and measures the quantisation error (mean distance of a frame to its node), the topographic error (share of frames whose two nearest nodes are not lattice neighbours, 8-neighbourhood), the share of nodes the failing routes' frames use and the median number of failing routes per node. Per lattice, epochs = the fewest whose quantisation error is within 1% of the 100-epoch value and whose topographic error is within 0.02 of it. Lattice = the largest whose failing routes use at least 90% of its nodes, whose median node holds frames of at least 5 failing routes, and whose topographic error is at most the 6×6 lattice's plus 0.05. If none passes, the family stops. Never by score.
- **Label-free checks** printed by the script before scoring: the three gates; the scout table and the rule's pick; quantisation and topographic error and node use at the pick; node use over the failing routes (as j108: frames and routes per node, run length, distinct nodes per route); quantiles of the distance and its Spearman with the distance between m15 points; per cut 2 to 12 the group sizes and the groups of 1 or 2 routes (near-singletons); axis sizes; stability over 5 random 80% subsamples of the failing routes (map refitted on the kept routes' frames) and over map seeds 1 and 2; best-match Jaccard both ways to m15's axes; j65's co-membership checks against m15's points beside Ward's yardstick, and the co-membership Spearman with m23; report only, a flat-codebook control (the same histograms with every pair of distinct nodes equally far apart, which is total variation, grouped the same way) that shows what the lattice adds; report only, the source at the scout's other lattices. `match.py` gives best-match Jaccard to m23's axes and to j123's and j124's sources.
- **Pool and scoring** exactly as `results/h21/j123/commands.sh`: `sprint_score.py`, gaps CustomObstacles, Wall, PedestriansOnRoad, the six decoys, 2,000 replicates, manifest `results/h21/j18/manifest-pair-fixed.json` (pair without `-sNN`), rivals B3-behaviour (primary) and m23, B3-infraction reported, rank-averaged by `score_views.py`. Also reported, descriptive only: the floor-ratio margin over m23 (freeze-rule candidate B, by `floor.py`). Outputs `results/h21/j153/`. The tried count starts at 310 by this worker's count: 304 on `origin/main` after j129, plus j143 to j145 (`origin/lw/20261213-110013-5998`), j148 (`origin/lw/20261213-054642-17529`) and j133 to j134 (`origin/lw/20261213-110009-7273`); the orchestrator reconciles.
- **Rules fixed now** (copied from j123). Lead = a row whose rank-averaged difference from m23 has its 95% pair-bootstrap interval above zero. A lead is frozen in a committed `results/h21/j153/heldout-protocol.md` and the section stops; this worker does not score H27. A try after j153 runs only if no earlier try is a lead, changes one thing, and takes its reason from label-free output or the scores already read; its row is committed before its score. Stop early when two tries sit at or below m23 with intervals including or below zero and no label-free sign of a different grouping. The per-unit median margin is not used to pick anything (`results/h21/median-reversal/report.md`).
- **j154, one change, written before any j154 output** (laptop worker 20261213-211634-21877, third in the chain: it merged `origin/lw/20261213-160247-19876` at `f2a2ace`, checked that j153's row was committed (`54c5641`, 16:05) before its score outputs (`f2a2ace`, 16:24), and reran j153's recipe to the same axes and byte-identical score reports). The grouping changes from average linkage on the earth mover's distances to Ward linkage on the routes' classical multidimensional scaling coordinates (`--linkage ward`; Torgerson scaling: the coordinates on every positive eigenvalue of −½ J D² J, where D is the matrix of distances and J the centring matrix). Ward needs a Euclidean space and the earth mover's distance on a lattice is not Euclidean in general, so the scaling is the embedding. **Reason, label-free:** j153's average-linkage tree chains: its first cut splits 170 routes from 4, one route splits off alone at cut 3, the source holds a single-route axis that the subsamples keep at 0.08, the subsample median is 0.586, and m15's Ward groups of 7 and 8 routes are matched only at 0.30 and 0.35. Ward's objective penalises adding to a large group, so it does not chain; m15, j109 and j148 group with Ward (j109 and j148 on Hellinger points). Classical scaling of j153's distances (printed by the j154 code on a rerun of j153, before any j154 output) keeps 78 dimensions, puts 0.11 of the eigenvalues' absolute mass on negative eigenvalues (dropped), and its Euclidean distances have Spearman 0.997 with the earth mover's distances, so the embedding keeps the distance order. Nothing else changes: frames, space, the lattice-and-epochs rule (it again picks 12×12 at 50 epochs, since the scout does not depend on the linkage), map seed, histograms, distance, m15's cut schedule, pool and scoring are j153's; the flat-codebook control, the subsample and seed refits and the report-only lattices use Ward on scaling too. Tests added for it in `tests/test_j153_som.py`: scaling of Euclidean distances is exact and Ward on it is Ward on the points; a non-Euclidean star metric reports a negative share. Tried count: j154 is 311 + 2 = 313 (`origin/main` holds 311 with j148 and j149; j153 is 312); the orchestrator reconciles.

| id | date | pool | mechanism | score (CustomObstacles / Wall / PedestriansOnRoad) | minus B3-behaviour / minus m23 [95%] | methods tried |
|---|---|---|---|---|---|---|
| j153 | 2026-12-13 | H21b | `j153_som.py` defaults: every valid L8 frame of all 593 routes (29,279 frames) in m15's 32-dimensional space; batch self-organising map, lattice and epochs by the label-free rule, map seed 0; each failing route is the histogram of its valid frames over the nodes; exact earth mover's distance with ground cost the Euclidean lattice distance; average linkage on the 174 failing routes, m15's schedule, first 10; pooled source first, then whole-route L8. Label-free output before scoring (`results/h21/j153/j153-labelfree.txt`, written by worker 20261213-111045-4693 and reproduced by worker 20261213-160247-19876: the same source axes and map quality from a refit at 12×12, 50 epochs, and the same pool and best-match lines): the three gates passed (frame-space gap to m15's points 0.000111); 8,329 of the frames belong to failing routes; scout, per lattice at the rule's epochs: 6×6 at 20 epochs quantisation error 7.62, topographic error 0.040, failing routes use 100% of nodes, median 47.5 failing routes per node; 8×8 at 20, 7.14, 0.039, 100%, 29; 10×10 at 20, 6.75, 0.049, 95%, 18; 12×12 at 50, 6.36, 0.043, 91%, 12; all four pass, so the rule picks the largest, **12×12 at 50 epochs**; at the pick 143 of 144 nodes hold a frame; over the failing routes, frames per used node 1 / 5 / 14.5 / 36 / 74.5 / 152 / 540 and failing routes per node 1 / 3 / 6 / 13 / 23.5 / 35 / 75 (minimum, 10th, 25th, 50th, 75th, 90th percentile, maximum), 6 nodes used by one route only, run length on one node median 1 frame, distinct nodes per route median 14 (1 to 27); distance quantiles 0 / 2.76 / 3.58 / 4.62 / 5.88 / 6.92 / 11.85 lattice steps; Spearman of the distance with the distance between m15 points 0.617; **group sizes**: cut 2 170, 4; cut 3 169, 4, 1; cut 5 112, 54, 4, 3, 1; cut 8 102, 23, 19, 12, 10, 4, 3, 1; cut 12 72, 24, 23, 19, 12, 9, 4, 4, 3, 2, 1, 1, so one single route splits off at cut 3 and groups of 1 or 2 routes number 1 from cut 3 to 9 and 3 at cut 12; source sizes 170, 4, 169, 1, 112, 54, 3, 31, 23, 102 (one single-route axis; 170 routes in two or more axes); stability over 80% subsamples median 0.586 (per axis 0.94, 1.00, 0.94, 0.08, 0.81, 0.42, 0.10, 0.24, 0.53, 0.79); over map seeds 1 and 2 median 0.792 (seed 1 0.06 to 1.00, seed 2 0.08 to 0.85); Spearman of co-membership distance with route-mean distance 0.58 (Ward yardstick 0.59), with Ward's (m15's) co-membership 0.55, with m23's 0.24; best-match Jaccard of the source to m15's axes 0.05 to 0.94; m15's axes in the source: 167 → 0.94, 7 → 0.30, 159 → 0.89, 8 → 0.35, 139 → 0.78, 20 → 0.55, 4 → 0.17, 3 → 0.13, 120 → 0.87, 19 → 0.19; source to j123's source 0.04 to 0.60 and j123's in the source 0.19 to 0.60; to j124's source 0.02 to 0.81 and j124's in the source 0.07 to 0.81; report only, flat-codebook control (the same histograms, total variation, average linkage): Spearman with the lattice distance 0.60, flat sizes 171, 3, 167, 4, 139, 18, 10, 15, 3, 7, the source's axes matched in it at 0.03 to 0.96, co-membership Spearman 0.34, so the lattice changes the grouping; report only, the chosen axes at the other lattices (50 epochs) are matched at 0.07 to 0.95 (6×6), 0.11 to 1.00 (8×8) and 0.18 to 0.85 (10×10); pooled 170, 4, 8, 1, 12, 112, 116, 54, 38, 3 (source axes 1, 2, 4, 5, 6, 7 and whole-route L8 axes 2, 4, 5, 6; the source's 169-route axis is dropped as Jaccard ≥ 0.8 with the first, and its 31-, 23- and 102-route axes fall past the budget); pool to m23's axes 0.94, 0.03, 1.00, 0.01, 1.00, 0.67, 1.00, 0.32, 1.00, 0.03; m23's axes matched in the pool at 0.94, 0.25, 1.00, 0.15, 1.00, 1.00, 0.49, 1.00, 0.07, 0.62, so the pool keeps m23's L8 axes and replaces m15's 7-, 8-, 20- and 4-route groups with a 4-route group, a single route, a 112/54 split and a 3-route group. A refit of the source alone at the pick took 22 s (measured); the full run's wall-clock was not recorded | 0.282 (0.210 / 0.529 / 0.105); rank-averaged 0.201 (per unit 0.183 / 0.351 / 0.069, m23 0.189 / 0.351 / 0.325); failing-only chance 0.119; recall at 0.5 0.33; decoy hit rate 0.0; floor ratio 1.276 against m23's 2.107 (descriptive) | top-10: +0.129 [−0.009, +0.289], p 0.039 / −0.113 [−0.300, +0.006], p 0.941; rank-averaged: +0.085 [−0.001, +0.184] / −0.088 [−0.229, −0.0002], wholly below zero; floor-ratio margin over m23 −0.831 [−1.626, +0.155] (descriptive). Scored by worker 20261213-160247-19876 after this row was committed (`54c5641`); worker 20261213-211634-21877 reran the whole recipe (label-free pass, then score, then a second score from the committed axes): the same source axes and byte-identical score reports, 4 min 22 s in all (measured). No lead | 311 + 1 = 312 (scored with `--tried 311`, written before j149 landed on `origin/main`; the count is a label only) |
| j154 | 2026-12-13 | H21b | `j153_som.py --linkage ward`: j153 with one change, Ward linkage on the failing routes' classical scaling coordinates (Torgerson, every positive eigenvalue) instead of average linkage on their earth mover's distances; frames, space, map (rule again picks 12×12 at 50 epochs, seed 0), histograms, distance, m15's schedule, first 10 and pool as j153. Label-free output before scoring (`results/h21/j153/j154-labelfree.txt`, worker 20261213-211634-21877, 4 min 49 s, measured): the three gates passed (gap 0.000111); map quality, node use and distance quantiles identical to j153's (quantisation error 6.36, topographic error 0.043, 143 of 144 nodes used; distance quantiles 0 / 2.76 / 3.58 / 4.62 / 5.88 / 6.92 / 11.85); classical scaling keeps 78 dimensions, negative-eigenvalue share 0.11, Spearman of its Euclidean distances with the earth mover's distances 0.997; **group sizes**: cut 2 147, 27; cut 3 116, 31, 27; cut 5 85, 31, 27, 19, 12; cut 8 33, 31, 31, 21, 19, 17, 12, 10; cut 12 31, 25, 23, 21, 17, 12, 12, 10, 7, 6, 6, 4, so no group of 1 or 2 routes at any cut 2 to 12 (j153 had 1 to 3 from cut 3); source sizes 147, 27, 116, 31, 85, 19, 12, 52, 33, 31 (no axis under 12 routes; 147 routes in two or more axes); stability over 80% subsamples median 0.522 (per axis 0.90, 0.63, 0.71, 0.44, 0.61, 0.52, 0.22, 0.54, 0.30, 0.40; j153 0.586), over map seeds 1 and 2 median 0.488 (seed 1 0.27 to 0.86, seed 2 0.22 to 0.84; j153 0.792), so Ward removes the chaining but its axes move more with the subsample and the map seed; Spearman of co-membership distance with route-mean distance 0.32 (Ward yardstick 0.59; j153 0.58), with m15's co-membership 0.25, with m23's 0.11; best-match Jaccard of the source to m15's axes 0.22 to 0.92; m15's axes in the source: 167 → 0.88, 7 → 0.26, 159 → 0.92, 8 → 0.30, 139 → 0.80, 20 → 0.86, 4 → 0.15, 3 → 0.11, 120 → 0.73, 19 → 0.35, so m15's 20-route group is now held (0.86; j153 0.55) and its 7-, 8-, 4- and 3-route groups are not (0.11 to 0.30); source to j153's source 0.25 to 0.86; to j123's source 0.15 to 0.61 and j123's in the source 0.22 to 0.61; to j124's source 0.25 to 0.80 and j124's in the source 0.14 to 0.80; report only, flat-codebook control under Ward: sizes 155, 19, 96, 59, 64, 23, 9, 33, 26, 51, the source's axes matched in it at 0.24 to 0.90, co-membership Spearman 0.21; report only, the chosen axes at the other lattices are matched at 0.29 to 0.62 (6×6), 0.26 to 0.83 (8×8) and 0.25 to 0.90 (10×10), lower than j153's; pooled 147, 27, 8, 116, 154, 31, 12, 85, 116, 19 (source axes 1 to 6 and whole-route L8 axes 2 to 5; L8's 166-route axis is dropped as Jaccard ≥ 0.8 with the source's first, and the source's 52-, 33- and 31-route axes fall past the budget); pool to m23's axes 0.88, 0.30, 1.00, 0.69, 0.88, 0.23, 1.00, 0.51, 1.00, 0.86; m23's axes matched in the pool at 0.88, 0.26, 1.00, 0.30, 1.00, 1.00, 0.86, 0.46, 0.15, 0.62, so the pool keeps m23's L8 axes and replaces m15's small groups (7, 8, 4, 3 routes) with groups of 27, 31, 19 and 85 routes | 0.300 (0.210 / 0.529 / 0.161); rank-averaged 0.202 (per unit 0.185 / 0.275 / 0.148, m23 0.189 / 0.351 / 0.325); failing-only chance 0.121; recall at 0.5 0.33; decoy hit rate 0.0; floor ratio 1.452 against m23's 2.107 (descriptive) | top-10: +0.148 [+0.012, +0.309], p 0.011 / −0.094 [−0.259, +0.019], p 0.920; rank-averaged: +0.087 [+0.020, +0.169] / −0.086 [−0.198, −0.0001], wholly below zero; floor-ratio margin over m23 −0.656 [−1.289, +0.016] (descriptive). Scored in 3.6 s (measured), after this row was committed (`cbc082a`). No lead | 311 + 2 = 313 |

**Stopped after j154 (2 of 5 tries; 311 + 2 = 313 methods tried by this worker's count: `origin/main` at `f482bef` holds 311 with j148 and j149, and this section adds j153 and j154; no other branch was checked; the orchestrator reconciles).** No lead: both rows' rank-averaged differences from m23 have intervals wholly below zero (j153 −0.088 [−0.229, −0.0002]; j154 −0.086 [−0.198, −0.0001]; measured), so the stop rule holds. Both are above B3-behaviour on the rank-averaged score (+0.085 [−0.001, +0.184] and +0.087 [+0.020, +0.169]). The two groupings of the same distances are very different (j153's average-linkage tree chains into a 170-route group and near-singletons; j154's Ward tree has no group under 4 routes at any cut; their sources match at 0.25 to 0.86), yet they score the same (0.201 and 0.202): Ward trades Wall (per unit 0.351 to 0.275) for PedestriansOnRoad (0.069 to 0.148), and neither reaches m23's PedestriansOnRoad (0.325). This matches j108, j109, j123 and j124: on H21b, how frames are quantised and how the bags are grouped does not move the score above m23. No label-free sign points to a third grouping: j154's Ward axes are less stable than j153's (subsample 0.522 against 0.586, map seed 0.488 against 0.792), the lattice sizes all passed the rule, and the remaining knobs (W, the ground cost, the lattice shape) have no label-free reason to change. Nothing is frozen, there is no `heldout-protocol.md`, and H27 was not read. Report: `results/h21/j153/report.md`.

### Exploratory, H21b pool, laptop j158+ (2026-12-13), symbolic aggregate approximation (SAX) words of frame trajectories, rows written before any score

Laptop worker 20261213-211855-26526. One family, at most 5 tries (j158 to j162). Exploratory, dev, H21b only; nothing here can enter the UniAD read, and H27 is not read here.
- **No symbolic or string comparison of routes was tried before.** `grep -i` in this file (2026-12-13) for symbolic, SAX, PAA, string, edit distance, Levenshtein and n-gram finds nothing; it finds 18 DTW lines and 8 bag lines. SAX (Lin, Keogh, Lonardi and Chiu 2003, DMKD workshop; not in `upstream-99p/docs/CITATION_AUDIT.md`, so unverified) turns each component's time series into a short word: piecewise aggregate approximation (PAA) cuts the series into w equal segments and keeps each segment's mean, and each mean becomes one of a symbols, cut at breakpoints that split a standard normal into a equally likely parts. Two words are compared by MINDIST, a distance that is 0 for equal or adjacent symbols and lower-bounds the Euclidean distance between the series. So two routes are close when their recent trajectories have the same coarse shape, and small amplitude or timing noise inside a segment or a symbol does not count.
- **How it differs from the closest families.** (a) **DTW, j53 to j55**: the same frames in the same space, but DTW aligns full-resolution frames one by one and lets time stretch inside a band; SAX does not align, it averages fixed segments and discretises their levels, so differences below a symbol step cost nothing. (b) **Codebook bags, j108, j109, j123, j124** (and the unlanded SOM j153 on `origin/lw/20261213-160247-19876`): there a codeword is a region of the whole 32-dimensional frame space, frames are exchangeable within a route, and order is lost; here each component is discretised on its own, and the word keeps the order of the segments. (c) **Haar wavelet energy, j103 and j104**: PAA means at w = 2^k segments are Haar approximation coefficients, but j103 kept the energy of the detail coefficients (how much a route moves at each scale, not where or in which direction); SAX keeps the approximation itself, discretised. (d) **Motifs, j71 to j73**: z-normalised 10-frame windows searched for recurring short stretches; SAX describes the whole window of each route.
- **Recipe.** `src/discovery/j158_sax.py`. Cache keys (checked on the files, 2026-12-13): `results/savio/f2d-h21b/pool/frames.npz` `frames` (593, 4, 50, 896) float16 with `layers` [5, 8, 10, 20], `site` `driving_queries`, `n_frames` 21 to 50 (29,279 frames; the 26 routes under 50 are all failing), `route_id`, `meta`, `ego_speed` (unused); `results/savio/f2d-h21b/pool/cache-w50.npz` `driving_queries` (593, 3, 24, 896), index 1 of axis 1 the 50-frame window mean, layer 8, `route_id`, `meta` (`success`). Each valid frame, `frames[:, layers.index(8), 50 − n_frames:]`, goes into m15's space (standardised PCA 32) by j51's `m15_frame_clouds`, through j123's `route_clouds`. The script stops unless both files agree on routes and outcomes, the frame space's route points equal m15's points (within 1e-3), and Ward on m15's points reproduces `m15-source.json` exactly. W = all valid frames of a route (21 to 50, as j123). Each of the first d components is z-normalised with the mean and standard deviation of all valid frames of all 593 routes (no failure label). Each failing route's series on each component is cut into w equal segments over its own valid frames (a frame split between two segments counts in each by its overlap, so a 21-frame route is stretched to the same w segments as a 50-frame one), and each segment mean becomes a symbol with Gaussian equiprobable breakpoints. The distance between two failing routes is the sum over the d components of MINDIST, √(n/w) · √(Σ cell²), n fixed at 50 (a common scale, so it does not change the grouping). Average linkage on the 174 failing routes (j53's `linkage_partition`), m15's cut schedule (`cache_methods.axes_from_partitions`: cuts 2, 3, 5, then 6, 7, ... until 10 distinct axes, largest first within a cut), first 10. Pooled source first, then whole-route L8 (m23's order, as j123). numpy and scipy only; no dependency added. Tests: `tests/test_j158_sax.py` (5 pass: breakpoints for a = 4 are the standard normal quartiles and a = 3 the terciles, and values map to the right symbols; PAA of a constant series is constant at lengths 50, 23 and 21, and a split middle frame counts in both segments; MINDIST of a word to itself is 0 and is at most the Euclidean distance between random z-normalised walks, at four (n, w) pairs including 23 frames into 5 segments, and a in 3, 4, 5, 8, 10; failing routes of three planted trajectory shapes with lengths 30 to 50 are grouped back exactly at cut 3 in 3 of 3 draws; the source is deterministic, holds failing routes only, and is unchanged when the passing routes are reordered).
- **d, w and a by a label-free rule fixed now** (`choose` in the script, committed before any H21b output). Grid: w in 5, 10, 25 (segments of 10, 5 and 2 frames of a 50-frame route); a in 3, 4, 5, 6, 8, 10; d in 4, 8, 16, 32. (1) w = the fewest segments whose PAA keeps at least half of the within-route variance (one minus the squared error of the PAA reconstruction over the squared deviation of each frame from its route's mean), over all valid frames of all 593 routes and all 32 components; if none, 25. (2) With that w, a = the smallest alphabet at which, on the median of the 32 components, at most half of the failing-route pairs are at MINDIST 0 on that component (words that tell routes apart); if none, 10. (3) With that w and a, d = the one with the fewest groups of 1 or 2 routes summed over cuts 2 to 12, then the highest median stability over 5 random 80% subsamples of the failing routes (pool statistics recomputed on the kept routes; rounded to 0.01), then the larger d. Never by score; the rule reads no m15 or m23 match.
- **Label-free checks** printed before scoring: the three gates; failing routes under 50 frames; the rule's numbers (PAA variance kept per w, median zero-MINDIST share per a, near-singletons, stability and axis sizes per d); symbol use over the failing routes; distinct words (whole word and per component); route pairs at distance 0 and the number of distinct distances; MINDIST over the PAA distance it bounds (tightness, at most 1); the Spearman of the SAX distance with m15's point distance; per cut 2 to 12 the realised groups (tied merge heights can give fewer than k), their sizes and the groups of 1 or 2; the last 12 merge heights; axis sizes; stability per axis; best-match Jaccard both ways to m15's axes; j65's co-membership checks against m15's points beside Ward's yardstick, and the co-membership Spearman with m23; and, report only, the chosen axes' best match at the other two w and the neighbouring a. `match.py` gives best-match Jaccard both ways to `m15-source.json` and `m23.json`.
- **Pool and scoring** exactly as `results/h21/j123/commands.sh`: `sprint_score.py`, gaps CustomObstacles, Wall, PedestriansOnRoad, the six decoys, 2,000 replicates, manifest `results/h21/j18/manifest-pair-fixed.json` (pair without `-sNN`), rivals B3-behaviour (primary) and m23, B3-infraction reported, rank-averaged by `score_views.py`. Also reported, descriptive only: the floor-ratio margin over m23 (freeze-rule candidate B, by `floor.py`). Outputs `results/h21/j158/`. Tried count: `origin/main` (`f482bef`) holds 311, after j149. Of the `origin/lw/*` branches ahead of it (fetched 2026-12-13), only `origin/lw/20261213-160247-19876` (`f2a2ace`) holds a new row, j153, scored but not landed. So j158 is try 313 by this worker's count; the orchestrator reconciles.
- **Rules fixed now** (copied from j123). Lead = a row whose rank-averaged difference from m23 has its 95% pair-bootstrap interval above zero. A lead is frozen in a committed `results/h21/j158/heldout-protocol.md` and the section stops; this worker does not score H27. A try after j158 runs only if no earlier try is a lead, changes one thing, and takes its reason from label-free output or the scores already read; its row is committed before its score. Stop early when two tries sit at or below m23 with intervals including or below zero and no label-free sign of a different grouping. The per-unit median margin is not used to pick anything (`results/h21/median-reversal/report.md`).
- **j159, one change, written before any j159 output** (same worker, after j158's score). The segment count w goes from 5 to 10 (5-frame segments of a 50-frame route instead of 10-frame ones); d = 32 and a = 3 stay at j158's values, and the rule is not rerun (`--fixed 32 10 3`). Everything else is j158's: frames, space, pool statistics, Gaussian breakpoints, MINDIST, average linkage, cut schedule, pool and scoring. **Reason, label-free:** both of the rule's first two choices sat on their lines (PAA kept 0.518 of the within-route variance at w = 5 against the 0.5 line; median zero-MINDIST share 0.484 at a = 3 against 0.5), so a small change in the data would flip them; of the two, only w moves the grouping. j158's report-only output matched the chosen axes at 0.28 to 0.99 at w = 10, but at 0.92 to 1.00 at a = 4 for every axis except source axis 9 (0.07), which is outside the pool, so a = 4 would score as j158. w = 10 is the next segment count in the grid, and it keeps 0.699 of the within-route variance. The 26 time-stretched short routes are not the reason: all 26 sit in j158's large group at every cut, and none is in a group under 38 routes (checked, label-free). This worker had read j158's score and the post hoc findings on m15's small groups; nothing here selects on them.

| id | date | pool | mechanism | score (CustomObstacles / Wall / PedestriansOnRoad) | minus B3-behaviour / minus m23 [95%] | methods tried |
|---|---|---|---|---|---|---|
| j158 | 2026-12-13 | H21b | `j158_sax.py` defaults: every valid L8 frame of all 593 routes in m15's 32-dimensional space, pool z-normalised; d, w and a by the rule above; each failing route's word per component (PAA over its own valid frames, Gaussian breakpoints); sum over components of MINDIST; average linkage at m15's cut schedule; pooled source first, then whole-route L8. Recipe and rule committed before any H21b output (`f60a14d`). Label-free output before scoring (`results/h21/j158/j158-labelfree.txt`): the three gates pass (route-point gap 0.000111); 26 failing routes have fewer than 50 frames. **Rule: w = 5** (PAA keeps 0.518 of the within-route variance at 5 segments, 0.699 at 10, 0.878 at 25); **a = 3** (median zero-MINDIST share 0.484 at 3, 0.244 at 4, 0.132 at 5, 0.021 at 10); **d = 32** (groups of 1 or 2 summed over cuts 2 to 12: 20, 3, 3, 2 at d 4, 8, 16, 32; stability 0.83, 0.84, 0.89, 0.96). Both w and a sit just past their lines (0.518 against 0.5, 0.484 against 0.5). Symbol use over the failing routes 0.31, 0.38, 0.32; all 174 words distinct, a median of 70.5 distinct words per component (38 to 90); 77 of 15,051 pairs at distance 0, 2,825 distinct distances; MINDIST over the PAA distance median 0.22 (max 0.33); Spearman of the SAX distance with m15's point distance 0.44. Average linkage peels small groups off one large group, less sharply than j53: cut 2 171, 3; cut 3 159, 12, 3; cut 5 114, 38, 12, 7, 3; cut 12 73, 21, 17, 14, 12, 11, 8, 5, 5, 3, 3, 2 (the only group under 3 routes at cuts 2 to 12 is that 2 at cuts 11 and 12); last merge heights rise from 53.3 to 70.8 with no large jump. Source sizes 171, 3, 159, 12, 114, 38, 7, 106, 8, 101; stability over 80% subsamples median 0.96 (per axis 0.89 to 1.00). m15's axes in the source 0.94, 0.18, 0.90, 0.21, 0.78, 0.40, 0.11, 0.08, 0.71, 0.50 (its 7-, 8-, 4- and 3-route groups at 0.18, 0.21, 0.11, 0.08); co-membership Spearman with Ward's (m15's) 0.20 and with m23's −0.01, so **the grouping is unlike m15's and m23's**. Report only: the chosen axes are matched at 0.28 to 0.99 at w 10, 0.05 to 1.00 at w 25 and 0.07 to 1.00 at a 4. Pooled 171, 3, 8, 12, 12, 114, 116, 38, 38, 7 (source axes 1, 2, 4, 5, 6, 7 and whole-route L8 axes 2, 4, 5, 6); m23's axes in the pool 0.94, 0.25, 1.00, 0.21, 1.00, 1.00, 0.49, 1.00, 0.11, 0.62 | 0.286 (0.210 / 0.529 / 0.119); rank-averaged 0.203 (per unit 0.185 / 0.350 / 0.073, m23 0.189 / 0.351 / 0.325); failing-only chance 0.124; recall at 0.5 0.33; decoy hit rate 0.1; floor ratio 1.684 against m23's 2.107 (descriptive) | top-10: +0.134 [−0.000, +0.298], p 0.025 / −0.108 [−0.285, +0.013], p 0.921; rank-averaged: +0.087 [+0.003, +0.189] / −0.086 [−0.221, +0.003]; floor-ratio margin over m23 −0.424 [−1.311, +0.549] (descriptive). Scored in 3.8 s (measured). No lead | 311 + 2 (313; see the section's count) |
| j159 | 2026-12-13 | H21b | `j158_sax.py --fixed 32 10 3`: j158 with one change, w = 10 segments instead of 5 (d = 32 and a = 3 kept; rule committed in `0299563` before any j159 output). Label-free output before scoring (`results/h21/j158/j159-labelfree.txt`): the three gates pass; PAA keeps 0.699 of the within-route variance (j158's rule output); symbol use 0.32, 0.35, 0.33; all 174 words distinct, a median of 133 distinct words per component (75 to 156); 43 pairs at distance 0, 12,809 distinct distances; MINDIST over the PAA distance median 0.24 (max 0.33); Spearman of the SAX distance with m15's point distance 0.28 (j158 0.44). Average linkage peels harder than in j158: cut 2 170, 4; cut 3 165, 5, 4; cut 5 152, 11, 5, 4, 2; cut 12 87, 40, 11, 11, 8, 3, 3, 3, 2, 2, 2, 2; groups of 1 or 2 summed over cuts 2 to 12: 22 (j158: 2). Source sizes 170, 4, 165, 5, 152, 11, 2, 138, 14, 2; stability over 80% subsamples median 1.00 (per axis 0.77 to 1.00). j158's source axes in j159's 0.99, 0.75, 0.96, 0.71, 0.89, 0.73, 0.29, 0.87, 0.86, 0.67. m15's axes in the source 0.94, 0.05, 0.89, 0.06, 0.78, 0.35, 0.03, 0.02, 0.67, 0.14 (its 7-, 8-, 4- and 3-route groups at 0.05, 0.06, 0.03, 0.02); co-membership Spearman with Ward's (m15's) −0.05 and with m23's −0.04. Report only: the chosen axes are matched at 0.29 to 0.99 at w 5, 0.07 to 1.00 at w 25 and 0.07 to 1.00 at a 4. Pooled 170, 4, 8, 5, 12, 116, 11, 38, 2, 5 (one 2-route axis); m23's axes in the pool 0.94, 0.25, 1.00, 0.08, 1.00, 1.00, 0.49, 1.00, 0.03, 1.00 | 0.269 (0.210 / 0.529 / 0.068); rank-averaged 0.198 (per unit 0.187 / 0.351 / 0.058, m23 0.189 / 0.351 / 0.325); failing-only chance 0.119; recall at 0.5 0.33; decoy hit rate 0.0; floor ratio 1.400 against m23's 2.107 (descriptive) | top-10: +0.117 [−0.025, +0.276], p 0.062 / −0.125 [−0.318, +0.000], p 1.000; rank-averaged: +0.083 [−0.005, +0.182] / −0.090 [−0.237, +0.001]; floor-ratio margin over m23 −0.708 [−1.589, +0.354] (descriptive). Scored in 2.5 s (measured). No lead | 311 + 3 (314; see the section's count) |

**Stopped after j159 (2 of 5 tries; 311 + 3 = 314 methods tried by this worker's count: `origin/main`'s 311 after j149, plus j153, scored but not landed on `origin/lw/20261213-160247-19876` at `f2a2ace`, plus j158 and j159; the orchestrator reconciles).** No lead: neither row's rank-averaged difference from m23 has its interval above zero (j158 −0.086 [−0.221, +0.003]; j159 −0.090 [−0.237, +0.001]; measured). j158 is above B3-behaviour on the rank-averaged score (+0.087 [+0.003, +0.189]); j159's interval reaches below zero (+0.083 [−0.005, +0.182]). Both keep CustomObstacles and Wall at m23's top-10 level (0.210 and 0.529) and lose PedestriansOnRoad (top-10 0.119 and 0.068 against m23's 0.444), as j71 to j149 did. The SAX groupings are unlike m15's and m23's (co-membership Spearman 0.20 and −0.01 for j158, −0.05 and −0.04 for j159) and very stable (0.96 and 1.00), so these rows group the failing routes differently from m23 and score lower. The stop rule holds, read this way: j159 was the label-free sign j158 left (w sat on its line and was the setting that moved the axes); it peeled more near-singletons (22 against 2 over cuts 2 to 12) and scored the same. a also sat on its line, but at w = 5 a = 4 changes only an axis outside the pool. One variation gives a visibly different grouping: d = 8 (cut 2 138, 36, against 171, 3 at d = 32), which the rule's d step passed over by one near-singleton (3 against 2). This worker does not count it as a new sign: it is the third edge of the same fixed rule, both earlier tries already moved along this rule, and no output after j158 pointed to it. The orchestrator may judge otherwise. Nothing is frozen, there is no `heldout-protocol.md`, and H27 was not read. Report: `results/h21/j158/report.md`. [Orchestrator count reconciliation on main: j153 = 312, j154 = 313, so j158 = 314 and j159 = 315; 315 methods tried in total.]

### Exploratory, H21b pool, laptop j173+ (2026-12-14), ordinal-pattern (Bandt-Pompe) histograms of frame trajectories, rows written before any score

Laptop worker 20261214-020445-8045, resumed from the saved branch of the same stamp (its recipe commit `dfdb5b3`, script and tests only, no H21b output saved). One family, at most 5 tries (j173 to j177). Exploratory, dev, H21b only; nothing here can enter the UniAD read, and H27 is not read here.
- **No ordinal-pattern row was tried before.** `grep -i` in this file (2026-12-14) for ordinal, permutation entropy and Bandt finds nothing; recurrence finds one line (j68's candidate list, not a row; RQA j163 is an unscored wip script on `origin/lw/20261214-020422-10375`), SAX and symbolic find the j158 section, and motif finds the j71 section. Ordinal patterns (Bandt and Pompe 2002, Physical Review Letters; not in `upstream-99p/docs/CITATION_AUDIT.md`, so unverified) replace each window of D values at delay tau, (x_t, x_t+tau, ..., x_t+(D−1)tau), by the permutation that sorts it. A series becomes a histogram over the D! permutations, and its Shannon entropy is the permutation entropy.
- **How it differs from the closest families.** (a) **SAX, j158 and j159**: SAX bins each segment mean by its level against Gaussian breakpoints, so a route's word records where the trajectory sits. Ordinal patterns keep only the rank order of D consecutive values along each PCA coordinate, so the encoding ignores level and scale (any increasing map of a coordinate leaves it unchanged; a test checks this) and records only the shape of local up-and-down movement; it also drops the order of the windows, which SAX keeps. (b) **Temporal motifs, j71 to j73**: z-normalised 10-frame windows matched by Euclidean distance across routes, looking for recurring stretches; here every window counts, only its rank pattern is kept, and a route is the frequency of each pattern. (c) **DTW, j53 to j55**: full-resolution frame-by-frame alignment with time stretch; here there is no alignment and no frame value enters. (d) **RQA, j163** (unscored, unlanded): recurrence of states in the whole space; here each coordinate is read alone and only its local order.
- **Recipe.** `src/discovery/j173_ordinal.py`. Cache keys (checked on the files, 2026-12-14, through j158's `gated_inputs`, which this script imports): `results/savio/f2d-h21b/pool/frames.npz` `frames` (593, 4, 50, 896) float16 with `layers` [5, 8, 10, 20], `site` `driving_queries`, `n_frames` 21 to 50 (29,279 frames; 8,329 from the 174 failing routes; the 26 routes under 50 are all failing), `route_id`, `meta`; `results/savio/f2d-h21b/pool/cache-w50.npz` `driving_queries` (593, 3, 24, 896), index 1 of axis 1 the 50-frame window mean, layer 8, `route_id`, `meta` (`success`). Each valid frame, `frames[:, layers.index(8), 50 − n_frames:]`, goes into m15's space (standardised PCA 32) by j51's `m15_frame_clouds`, through j123's `route_clouds`. The script stops unless both files agree on routes and outcomes, the frame space's route points equal m15's points (within 1e-3), and Ward on m15's points reproduces `m15-source.json` exactly. W = all valid frames of a route (21 to 50, as j123). For each of the first P coordinates, every window of D values at delay tau becomes its pattern, numbered by the lexicographic rank of its sorting permutation (a strictly rising window is 0). Ties in a window are broken by first occurrence (stable argsort: of two equal values the earlier ranks lower). A route is its P normalised D!-bin histograms. The distance between two failing routes is the Jensen-Shannon distance (base 2) of the concatenated histograms divided by P (the square root of the mean per-coordinate Jensen-Shannon divergence; in [0, 1]). Average linkage on the 174 failing routes (j53's `linkage_partition`), m15's cut schedule (`cache_methods.axes_from_partitions`: cuts 2, 3, 5, then 6, 7, ... until 10 distinct axes, largest first within a cut), first 10. Pooled source first, then whole-route L8 (m23's order, as j123). numpy and scipy only; no dependency added. Permutation entropy is printed as a diagnostic and does not enter the distance. Tests: `tests/test_j173_ordinal.py` (7 pass: a strictly rising series puts all mass on pattern 0 at D 3 to 5 and tau 1 to 3; Bandt and Pompe's 7-value example gives the hand-counted histograms at tau 1 and 2 and permutation entropy 1.52 bits, ties go to first occurrence, and a 4-window's rank is hand-checked; the uniform histogram's permutation entropy is log D!; adding a constant or scaling by a positive factor leaves the codes unchanged; the distance equals scipy's `jensenshannon` on the concatenated histograms; failing routes of three planted dynamics (trend, zigzag, noise) at random level and scale are grouped back exactly at cut 3 in 3 of 3 draws; the source is deterministic, holds failing routes only, and is unchanged when passing routes are reordered or replaced).
- **D, tau and P by a label-free rule fixed before any H21b output** (`choose` in the script, committed in `dfdb5b3`). Grid: tau in 1, 2, 3; D in 3, 4, 5; P in 4, 8, 16, 32. (1) tau = the smallest delay at which, at D = 3, the median over the 32 coordinates of the share of monotone windows (rising or falling) over all valid frames of all 593 routes is at most 0.5, a random walk's share; above it the patterns mostly record that a trend goes on. If none, 3. (2) With that tau, D = the largest dimension at which the median over the failing routes and the 32 coordinates of a route histogram's empty-bin share is at most 0.5. If none, 3. (3) With that D and tau, P = the one with the fewest groups of 1 or 2 routes summed over cuts 2 to 12, then the highest median stability over 5 random 80% subsamples (rounded to 0.01), then the larger P. Never by score; the rule reads no m15 or m23 match.
- **Label-free checks** printed before scoring: the three gates; the rule's numbers; windows per route; windows with a tie; pattern use per coordinate over the failing routes; the empty-bin share per coordinate; the monotone share per coordinate; the pooled pattern shares on coordinate 0; normalised permutation entropy per coordinate (median route and pooled); route pairs at distance 0; the distance's range; the Spearman of the distance with m15's point distance; per cut 2 to 12 the group sizes and groups of 1 or 2; the last 12 merge heights; axis sizes; stability per axis; best-match Jaccard both ways to m15's axes; j65's co-membership checks against m15's points beside Ward's yardstick, and the co-membership Spearman with m23; and, report only, the chosen axes' best match at the other two tau and the neighbouring D. `match.py` gives best-match Jaccard both ways to `m15-source.json` and `m23.json`. `results/h21/j173/short_routes.py` (written after the first label-free output, before any score) prints the frame counts of the routes in each small source group and how a route's mean distance to the others depends on its frame count.
- **Pool and scoring** exactly as `results/h21/j123/commands.sh`: `sprint_score.py`, gaps CustomObstacles, Wall, PedestriansOnRoad, the six decoys, 2,000 replicates, manifest `results/h21/j18/manifest-pair-fixed.json` (pair without `-sNN`), rivals B3-behaviour (primary) and m23, B3-infraction reported, rank-averaged by `score_views.py`. Also reported, descriptive only: the floor-ratio margin over m23 (freeze-rule candidate B, by `floor.py`). Outputs `results/h21/j173/`. Tried count: `origin/main` (`725c6c9`) holds 315, after j159 (the orchestrator's reconciliation note). Of the `origin/lw/*` branches ahead of it (checked 2026-12-14: `20261211-174716-29206`, `20261213-214152-25912`, `20261213-214310-13190`, `20261213-214312-5697`, `20261214-020409-16389`, `20261214-020418-27051`, `20261214-020422-10375`, `20261214-020431-5121`), none adds a scored row to this file; j163 (RQA) and j168 (VLAD) are unscored wip scripts. So j173 is try 316 by this worker's count; the orchestrator reconciles.
- **Rules fixed now** (copied from j123). Lead = a row whose rank-averaged difference from m23 has its 95% pair-bootstrap interval above zero. A lead is frozen in a committed `results/h21/j173/heldout-protocol.md` and the section stops; this worker does not score H27. A try after j173 runs only if no earlier try is a lead, changes one thing, and takes its reason from label-free output or the scores already read; its row is committed before its score. Stop early when two tries sit at or below m23 with intervals including or below zero and no label-free sign of a different grouping. The per-unit median margin is not used to pick anything (`results/h21/median-reversal/report.md`).

- **j174, one change, written before any j174 output** (same worker, after j173's score). Every route reads only its last 21 valid frames (`--last 21`; 21 is the fewest valid frames of any route), so every route has 18 windows per coordinate instead of 18 to 47. D = 4, tau = 1 and P = 8 stay at j173's values, and the rule is not rerun (`--fixed 8 4 1`). Everything else is j173's: frames, space, pattern numbering, ties, Jensen-Shannon distance, average linkage, cut schedule, pool and scoring. **Reason, label-free:** j173's average linkage peeled single routes, and the peeled routes were mostly the short ones (the source groups under 10 routes hold routes of 21 to 27 frames, plus one group of four 50-frame routes; 11 of the 26 routes under 50 frames sit in groups under 10 at cut 12; Spearman of frame count with mean distance to the others −0.33). A 24-bin histogram from 18 windows is noisier than one from 47, so a short route sits far from every other route whatever its dynamics. Equal window counts remove that confound; they do not remove the noise. The cost: a 50-frame route now shows only its last 21 frames. The rule is not rerun because at 18 windows its D step would move too, and that would be a second change. This worker had read j173's score; nothing here selects on it.

| id | date | pool | mechanism | score (CustomObstacles / Wall / PedestriansOnRoad) | minus B3-behaviour / minus m23 [95%] | methods tried |
|---|---|---|---|---|---|---|
| j173 | 2026-12-14 | H21b | `j173_ordinal.py` with the rule: D, tau and P chosen label-free; Jensen-Shannon distance of the concatenated per-coordinate ordinal-pattern histograms; average linkage on the 174 failing routes; m15's cut schedule; pooled source first, then whole-route L8. Label-free output before scoring (`results/h21/j173/j173-labelfree.txt`, `j173-short-routes.txt`): the three gates pass (frame-space gap to m15's points 0.000111). Rule: monotone share at D = 3 is 0.488, 0.442, 0.394 at tau 1, 2, 3, so tau = 1 (just under the 0.5 line); median empty-bin share 0.000, 0.208, 0.717 at D 3, 4, 5, so D = 4 (24 bins); groups of 1 or 2 over cuts 2 to 12 are 58, 52, 62, 61 at P 4, 8, 16, 32, with stability 1.00 at every P, so P = 8. Windows per failing route 18 to 47 (median 47); no window has a tie; every one of the 24 patterns is used on every coordinate; median empty-bin share per coordinate 0.21 to 0.25; monotone share per coordinate 0.25 to 0.31; normalised permutation entropy, median route 0.83 to 0.86, pooled 0.91 to 0.95; no pair at distance 0; distances 0.338 to 0.735, median 0.475; Spearman of the distance with m15's point distance 0.19. **Average linkage peels single routes off one group**: cut 2 173, 1; cut 3 171, 2, 1; cut 5 166, 4, 2, 1, 1; cut 12 158, 3, 2, 2, 2 and seven groups of 1 (10 groups of 1 or 2 at cut 12); last merge heights rise smoothly from 0.494 to 0.623. **The peeled routes are mostly the short ones**: the source groups under 10 routes hold routes of 22; 21, 21; 50, 50, 50, 50; 25; and 27 frames; 11 of the 26 routes under 50 frames sit in groups under 10 at cut 12; the Spearman of a route's frame count with its mean distance to the others is −0.33 (fewer windows, a noisier 24-bin histogram, farther from everyone). Source sizes 173, 1, 171, 2, 166, 4, 1, 165, 1, 159; stability median 1.00 (per axis 1.00 except one singleton at 0.00). m15's axes in the source 0.95, 0.04, 0.91, 0.05, 0.79, 0.13, 0.03, 0.02, 0.68, 0.21 (its 7-, 8-, 4- and 3-route groups at 0.04, 0.05, 0.03, 0.02); co-membership Spearman with Ward's (m15's) −0.07 and with m23's −0.06, so the grouping is unlike m15's and m23's. Report only: the chosen axes are matched at 0.02 to 1.00 at tau 2, 0.02 to 1.00 at tau 3, 0.01 to 1.00 at D 3 and 0.01 to 0.98 at D 5. Pooled 173, 1, 8, 2, 12, 116, 4, 38, 1, 5 (three axes of 1 or 2 routes); m23's axes in the pool 0.95, 0.25, 1.00, 0.08, 1.00, 1.00, 0.49, 1.00, 0.03, 1.00 | 0.269 (0.210 / 0.529 / 0.068); rank-averaged 0.197 (per unit 0.183 / 0.350 / 0.057, m23 0.189 / 0.351 / 0.325); failing-only chance 0.118; recall at 0.5 0.33; decoy hit rate 0.1; floor ratio 1.350 against m23's 2.107 (descriptive) | top-10: +0.117 [−0.025, +0.276], p 0.061 / −0.125 [−0.318, +0.000], p 0.998; rank-averaged: +0.081 [−0.006, +0.179] / −0.092 [−0.241, −0.000]; floor-ratio margin over m23 −0.757 [−1.689, +0.046] (descriptive). Scored in 2.1 s (measured). No lead | 315 + 1 (316) |
| j174 | 2026-12-14 | H21b | `j173_ordinal.py --fixed 8 4 1 --last 21`: j173 with one change, every route reads only its last 21 valid frames (D 4, tau 1, P 8 kept; recipe and row committed in `00da944` before any j174 output). Label-free output before scoring (`results/h21/j173/j174-labelfree.txt`): the three gates pass (on the full frames, before the cut to 21). 3,654 failing frames, 18 windows per route on each coordinate; no tie; every pattern used on every coordinate; median empty-bin share per coordinate 0.50 to 0.54 (j173 0.21 to 0.25), so a route's 24-bin histogram is now about half empty; normalised permutation entropy, median route 0.71 to 0.73, pooled 0.91 to 0.94; no pair at distance 0; distances 0.486 to 0.849, median 0.672 (j173 0.475); Spearman of the distance with m15's point distance 0.13 (j173 0.19). **The single-route peeling is gone, the noise is not**: cut 2 160, 14; cut 3 160, 13, 1; cut 5 157, 8, 5, 3, 1; cut 12 131, 20, 5, 3, 3, 2, 2, 2, 2, 2, 1, 1; groups of 1 or 2 over cuts 2 to 12: 37 (j173: 52); last merge heights 0.672 to 0.713, flatter than j173's. Source sizes 160, 14, 13, 1, 157, 8, 5, 3, 153, 4; **stability over 80% subsamples falls to median 0.74** (per axis 0.95, 0.60, 0.60, 0.10, 0.98, 0.73, 0.33, 1.00, 0.95, 0.03; j173 1.00). j173's source axes in j174's 0.91, 0.09, 0.08, 0.01, 0.90, 0.05, 0.03, 0.40, 0.87, 0.03. m15's axes in the source 0.88, 0.22, 0.83, 0.05, 0.72, 0.13, 0.14, 0.17, 0.62, 0.16 (its 7-, 8-, 4- and 3-route groups at 0.22, 0.05, 0.14, 0.17); co-membership Spearman with Ward's (m15's) −0.05 and with m23's −0.04. Report only: the chosen axes are matched at 0.01 to 0.89 at tau 2, 0.01 to 0.90 at tau 3, 0.01 to 0.92 at D 3 and 0.02 to 0.94 at D 5. Pooled 160, 14, 8, 1, 12, 116, 8, 38, 5, 5 (one 1-route axis); m23's axes in the pool 0.88, 0.25, 1.00, 0.08, 1.00, 1.00, 0.49, 1.00, 0.03, 1.00 | 0.278 (0.235 / 0.529 / 0.068); rank-averaged 0.212 (per unit 0.224 / 0.353 / 0.060, m23 0.189 / 0.351 / 0.325); failing-only chance 0.124; recall at 0.5 0.33; decoy hit rate 0.0; floor ratio 1.382 against m23's 2.107 (descriptive) | top-10: +0.125 [−0.012, +0.291], p 0.042 / −0.117 [−0.288, +0.053], p 0.867; rank-averaged: +0.096 [+0.004, +0.207] / −0.076 [−0.224, +0.050]; floor-ratio margin over m23 −0.725 [−1.581, +0.199] (descriptive). Scored in 2.3 s (measured). No lead | 315 + 2 (317) |

**Stopped after j174 (2 of 5 tries; 315 + 2 = 317 methods tried by this worker's count: `origin/main`'s 315 after j159, plus j173 and j174; j163 and j168 on other branches were unscored when checked; the orchestrator reconciles).** No lead: neither row's rank-averaged difference from m23 has its interval above zero (j173 −0.092 [−0.241, −0.0004], an interval just below zero; j174 −0.076 [−0.224, +0.050]; measured). j174 is above B3-behaviour on the rank-averaged score (+0.096 [+0.004, +0.207]); j173's interval reaches below zero (+0.081 [−0.006, +0.179]). Both keep CustomObstacles and Wall near m23's top-10 level (0.210 or 0.235, and 0.529) and lose PedestriansOnRoad (top-10 0.068 against m23's 0.444), as j71 to j159 did. The ordinal groupings are unlike m15's and m23's (co-membership Spearman with m23's −0.06 and −0.04). The stop rule holds, read this way: j174 was the label-free sign j173 left (short routes peeled as singletons); equal window counts removed the peeling but left each route's 24-bin histogram about half empty and the grouping less stable (0.74), and it scored in the same band. The label-free output says the encoding is short of windows: 18 to 47 windows per route into 24 bins (D = 4), and fewer at a longer delay. D = 3 (6 bins) is the setting with enough windows per bin, but j173's and j174's report-only output at D = 3 gives one large group with single routes peeled off (173, 1; 172, 1, ...), so it is not a sign of a different grouping. One variation groups visibly differently: tau = 3 at 21 frames (report only in j174: 170, 4, 134, 36, 97, 37, 21, 15, ...), and the rule's tau step sat just under its line (0.488 against 0.5). This worker does not count it as a new sign: tau = 3 leaves 12 windows per route for 24 bins, which makes the shortage worse, and it is an edge of the same fixed rule. The orchestrator may judge otherwise. Nothing is frozen, there is no `heldout-protocol.md`, and H27 was not read. Report: `results/h21/j173/report.md`.
