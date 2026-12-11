# Closed loop round 2: every variant tried

CONFLICTS C52. One line per variant, in the order tried, kept even when dropped. Each says what changed, which arms
it applies to (a shared-recipe change applies to all), the commit, and what it was judged on (practice half or dev
scenarios only; never the test half). Caption text, specs, targets and mode names stay off git: refer to them by id.

| # | Date | Variant | Arms | Commit | Judged on | Outcome |
|---|---|---|---|---|---|---|
| 1 | 2026-12-10 | Practice/test split, rebalanced (27 seen + 8 drawn / 65) | all | a50ca8d, tag r2-split-v1 | n/a | fixed |
| 2 | 2026-12-10 | Discovery pool: base TF++, 73 unseen generalisation routes x seeds 107-112 | discovery | 86f5a85 | n/a | running |
| 3 | 2026-12-10 | Window evaluation (start 150 m before trigger) | eval | 237ca0b | route geometry only | dropped: only 6/100 routes would be cut |
| 4 | 2026-12-10 | Scenario kind "stock" (34 leaderboard types at Town12 training placements) | A2, A3 | 0a94b9e | compile smoke | kept |
| 5 | 2026-12-10 | Scene-centric two-field captions, grouping on scene alone | A2 | 7ad908f | pending (4a) | pending key rotation |
