# Round 2 arm data (plan v2 step 3.5), Lane T

Built 2026-12-29 on Savio by CPU job 44039253 (`$S/r2/data/arms.sh`: `closed-loop-r2/assemble.py` then
`closed-loop-s4/audit.py`), into `$S/r2/arms` (manifest sha256 `dcc91269eb7d906a...`). All numbers measured.

Settings: F = 45,000 targeted frames per arm, replay 0.333 (15,010 garage frames, the same for every arm), A2 split by
failure count (weights 82, 54, 39, 34, 27, 26, 20, 18 for mode01, 02, 04, 05, 06, 07, 09, 10), other arms even.
Routes come in each item's seeded list order (`$S/r2/data/lists/<item>.txt`, from the shuffled `all.txt`); a budget
is met when the running total first reaches it.

| Arm | Groups | Targeted frames | Replay | Total |
|---|---|---|---|---|
| A2 (discovery, by failure count) | 8 | 46,598 | 15,010 | 61,608 |
| A3-pub (SafeBench, even) | 8 | 46,804 | 15,010 | 61,814 |
| A4-rand (8 seeded stock types, even) | 8 | 46,813 | 15,010 | 61,823 |
| A3-llm (side result, even) | 10 | 44,019 | 15,010 | 59,029 |
| A1 (generic garage) | 1 | 45,022 | 15,010 | 60,032 |

- A2 per group: mode01 12,373; mode02 8,482; mode04 6,184; mode05 5,432; mode06 4,104; mode07 4,114; mode09 3,082;
  mode10 2,827.
- One budget short: A3-llm's llm-hazard08 has 2,238 of 4,500 frames (its usable expert routes ran out), so A3-llm
  is about 1,000 targeted frames under F. Every main arm (A1, A2, A3-pub, A4-rand) meets F.
- Targeted totals overshoot F by up to 4% because each group stops at the first route that reaches its budget.

Rule audit (Fail2Drive routes and assets, Town13, scenario classes, blueprint whitelist, data links): **passed, 0
violations**; 1,618 links checked, 1,118 distinct route files (replay is shared), 221 Fail2Drive route files hashed.
The audit now takes round 2's route list as an extra argument and the round-2 manifest records its lane (commit
"r2 audit: lane in manifest, extra route lists").

No arm is trained: the dose decision is open (VARIANTS row 6).
