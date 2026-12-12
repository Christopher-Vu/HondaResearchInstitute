# Closed loop round 2: every variant tried

CONFLICTS C52. One line per variant, in the order tried, kept even when dropped. Each says what changed, which arms
it applies to (a shared-recipe change applies to all), the commit, and what it was judged on (practice half or dev
scenarios only; never the test half). Caption text, specs, targets and mode names stay off git: refer to them by id.

| # | Date | Variant | Arms | Commit | Judged on | Outcome |
|---|---|---|---|---|---|---|
| 1 | 2026-12-10 | Practice/test split, rebalanced (27 seen + 8 drawn / 65) | all | a50ca8d, tag r2-split-v1 | n/a | fixed |
| 2 | 2026-12-10 | Discovery pool: base TF++, 73 unseen generalisation routes x seeds 107-112 | discovery | 86f5a85 | n/a | done: 438 of 438 routes driven (measured); 436 with a valid attempt, 78 failing (17.9%, measured), frames exported |
| 3 | 2026-12-10 | Window evaluation (start 150 m before trigger) | eval | 237ca0b | route geometry only | dropped: only 6/100 routes would be cut |
| 4 | 2026-12-10 | Scenario kind "stock" (34 leaderboard types at Town12 training placements) | A2, A3 | 0a94b9e | compile smoke | kept |
| 5 | 2026-12-10 | Scene-centric two-field captions, grouping on scene alone | A2 | 7ad908f | 4a headroom | done 2026-12-12: 362 failing routes (230 round-1 pool d + 78 + 54 new), 6 runs, mean ARI 0.87-0.91 (measured), 10 modes; 6 authorable (fidelity 3-4), 4 not rebuildable from stock assets (114 failures, 31%). Headroom by situation vs the 10 hazards: about 20 of 362 (5.5%, my coverage call), below the brief's 15% stop line; reported to Chris |
| 6 | 2026-12-11 | Dose test: round 1's caption target 2, 300 new train-town variants (seed 2026121102), 100% targeted + replay <= 1:3, lr 1e-4, 4-6 epochs | recipe (shared) | — | its dev variants (A0 82% failing, round 1 A2 64%) | expert collection done: 241 of 300 usable (measured); arm = 45,168 targeted + 15,010 replay frames; A0 on the 25 dev variants x seeds 503-506: 80 of 98 valid runs fail, 81.6% (measured), so the control needs <= 56.6%; trained lr 1e-4: 4 epochs 3.4 h, 6 epochs 5.0 h (measured; TF++ cosine schedule restarts, so 6 epochs stops mid-cycle); dev failure, 25 variants x seeds 503-506 (measured): A0 81.6% (80/98), 4 epochs 61.5% (59/96, -20.1 pts, short), 6 epochs 50.5% (49/97, -31.1 pts, passes the 25-pt control); one training seed, no CI yet; 6 epochs seed 2 queued to reconfirm |
| 7 | 2026-12-11 | Discovery pool also on the 73 unseen pairs' base routes x seeds 107-112 (low priority) | discovery | — | n/a | driven (2 of 222 array tasks failed, seed 112; not rerun); 437 routes with a valid attempt, 54 failing (12.4%, measured), frames in caption-frames/r2b |
| 8 | 2026-12-11 | Failure-conditioned spec ranges for A2 (conditions.py); stock-fidelity rating 1-5 for both arms | A2 ranges; both ratings | e80376f, 1b2809f | pending targets | conditions computed for all 10 modes (0 unmatched); both arms' specs written (hazard arm: 10 of 10 authorable, fidelity 3-4) |
