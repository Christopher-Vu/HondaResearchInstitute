# Pre-registration — closed loop (discovery to repair)

**Status: approved by Chris 2026-12-04, tagged `closed-loop-prereg-v1`.** Written 2026-12-01 by an agent for Chris;
the open decisions were settled on 2026-12-04 (each marked *decided 2026-12-04* below), before any fine-tuned model
was evaluated anywhere. Changes after the tag go in a dated amendment section at the end, labelled post hoc where they
follow data.

Nothing here has been read from Fail2Drive outcomes of any fine-tuned model: none exists yet. The CONFLICTS entries
this plan needs are C44–C50 (`CONFLICTS.md`), added in the same commit.

Terms:
- A **mode** is one group of failing routes from the caption view's grouping (`docs/prereg-views.md`), named and
  described by the grouping model.
- A **target** is one mode (caption arm) or one listed hazard (hazard arm) that the authoring step turned into a
  scenario spec.
- A **rollout** is one (route, traffic seed, arm). **Failure** is the harness's existing binary route label.
- **Lane T** is TransFuser++ (released checkpoint `model_0030_0.pth`, sha256 `d6fbdc28…3b44`). **Lane P** is PlanT 2.0
  (released `epoch=029_final_1.ckpt`, sha256 `2f896d8d…99f4`). Each lane runs the whole plan on its own.

## 1. Hypotheses

Per lane:

| Id | Claim | Role |
|---|---|---|
| H1 | The caption-targeted arm (A2) fails less than the base model (A0) on the lane's targeted Fail2Drive route set | Primary, tested first |
| H2 | A2 fails less than the hazard-targeted arm (A3) on the same routes and seeds, at equal data budget | Primary, tested only if H1 passes |
| H3 | A2 fails less than A0 on the lane's held-out authored dev scenarios | Descriptive (floor result) |
| H4 | A2 is not worse than A0 on a Bench2Drive subset: lower bound of the one-sided 95% interval on the driving-score difference (A2 − A0) is at least −2 | Non-inferiority |
| H5 | Reproduction rate per target on the dev set; the all-routes Fail2Drive effect for every arm; A1 (generic) vs A0 | Descriptive |

H2 is the claim the project is about: A2 and A3 share the pipeline, budget, expert and hyperparameters and differ
only in where the targets came from (discovered modes vs an LLM's hazard list written without any rollout).

## 2. Arms and data budget

| Arm | Fine-tune data (each batch also mixes replay 1:1) |
|---|---|
| A0 base | none: the released checkpoint |
| A1 generic | expert data on ordinary training routes with no added hazard, F frames |
| A2 caption-targeted | 80% generic + 20% from the caption arm's targets, F frames |
| A3 hazard-targeted | 80% generic + 20% from the hazard arm's targets, F frames |

- Targeted frames are split evenly across the arm's targets. A1, A2 and A3 share the same generic frames.
- The expert is PDM-Lite, in each lane's own data format (Lane T: Fail2Drive's `team_code/data_agent.py`; Lane P:
  PlanT 2.0's `carla_garage/data_agent.py`), on the stock scenario trees, never Fail2Drive's.
- **F** is set from measured collection throughput before data generation starts, equal across arms within a lane.
  *Decided 2026-12-04:* **F = 34,000 frames per arm in both lanes.** Lane P's arms were built at F with no shortfall.
  Lane T trains on the expert data collected before the Savio scratch outage (2026-12-03 to 12-04); the planned
  top-up collection is skipped to keep the freeze date. Measured shortfall in the Lane T arm build (dry run,
  2026-12-04): replay 30,535 of 34,000 frames, the same replay for every arm; caption target 3 has 1,931 of its 2,266
  frames. Every other component is at budget. The final counts are in the arm manifests.
- **Replay:** Lane T, PDM-Lite routes on ordinary Bench2Drive training routes outside Town13 (the released training set
  is private); Lane P, a seeded sample of the released PlanT 2.0 dataset excluding Town13.
- The optional oracle arm (A4) is **dropped** (*decided 2026-12-04*).
- Expert correction (DAgger) is not part of this plan (C49).

## 3. Targets

**Caption arm, label-free rule** (applied mechanically; Fail2Drive type labels are never read in S1–S2):
1. Consensus grouping run: the one whose route partition has the highest mean adjusted Rand index with the other runs.
2. Rank its modes by number of failing routes.
3. Take the top K = 3 modes the spec writer marks authorable. If fewer than 3 are authorable, take what there is (at
   least 1) and record it.

**Hazard arm** (*rule decided 2026-12-04*): one call to the same model with the fixed prompt `prompts/hazard_list.md` (no rollouts, no Fail2Drive
mention) asking for 10 ranked hazards; take the first K (K equal to the caption arm's) that the spec writer marks
authorable. This mirrors the caption rule; the plan's earlier wording ("first K") would leave the arm short when a
listed hazard is not authorable.

**Spec writer:** `claude-opus-5-5`, effort medium, adaptive thinking, one call per target, one retry on an invalid
answer, one regeneration if the contamination guard fires (then kept and flagged). Prompts: `prompts/spec_writer.md`,
`prompts/hazard_list.md`. Code: `docs/research/experiments/closed-loop-s2/spec.py`. Three buildable kinds:
`in_lane_obstacle` (our `AuthoredObstacle` class), `crossing` (stock `DynamicObjectCrossing`), `lead_brake` (stock
`HardBreakRoute`). Blueprints only from the stock CARLA 0.9.15 whitelist (Fail2Drive-added assets excluded).

**Lane T targets, already fixed (measured 2026-11-30):**
- Caption arm: consensus-run modes ranked 1, 2, 3 (kinds `lead_brake`, `in_lane_obstacle`, `in_lane_obstacle`).
  Ranks 4–10 were declined or ranked below. The mode texts quote unpublished captions, so they are kept off this
  public repo and fixed here by hash (files on Savio under `hri-tfpp/results/closed-loop/`):
  - `tfpp/s1-targets.json` `8069f576c66397e719f576dc1665caad9b207a7b45af286b6c13f1b1e5cdd764`
  - `specs/specs-tfpp-caption/mode01.json` `b1e1af0ef6f59100c2898705eb0730d63870c2ced69fcf8c05a4edff0283fe6a`
  - `specs/specs-tfpp-caption/mode02.json` `f2de3a95e1c7cb88b6b950f25be0aca740c61a554604a991e50894a74c978190`
  - `specs/specs-tfpp-caption/mode03.json` `03c04a06545ac84573812751f09d8f486196d9e133b740cc75f0e32e97224c5e`
  - `specs/specs-tfpp-caption/summary.json` `bd6438e5c2f5aefe91fd0fa017865a8642b7644686181f008c9bf1b9c741f6a8`
- Hazard arm: hazards 1, 4, 7 (`results/closed-loop/hazard/`, in git): occluded pedestrian crossing (`crossing`),
  lead vehicle braking (`lead_brake`), construction zone (`in_lane_obstacle`).

**Lane P targets, fixed (measured 2026-12-01):** the same rule on the Lane P discovery pool's captions. The pool is
what finished before Savio's 2026-12-01 09:00 maintenance, fixed as the pool before any grouping was read: base PlanT
2.0 on the 200 Fail2Drive routes, seeds 101-103, 554 rollouts, 518 valid (s101 183, s102 200, s103 139 with a
result), 162 failing, all 162 captioned. Consensus run 4 (mean adjusted Rand index 0.80). Modes ranked 1, 2, 3 are
authorable (kinds `in_lane_obstacle`, `lead_brake`, `in_lane_obstacle`); the contamination guard flagged modes 1 and
3 after their regeneration, so they are kept and flagged. Files outside the repo (laptop
`caption-api/closed-loop/` and Savio `hri-tfpp/results/closed-loop/plant-targets/`):
  - `s1-targets-plant.json` `b0b510e53019fde99cfc0186ad4aad90b9a97f4060ed4f1e2176a79be0e2d845`
  - `plant/groups.json` `74c1c7fe1624504ec740436b1a8cbcfb57bfb0024ba570974393f91f245ec770`
  - `specs-plant-caption/mode01.json` `fb262ddd63e69710c4f796e4cd2c3e9654f78484d670d4bbe194a8a1e817965d`
  - `specs-plant-caption/mode02.json` `145015e47aa65db28d1e0ce34b569a086c0af59b7f6ba226e2f43550f91fbe3f`
  - `specs-plant-caption/mode03.json` `448e3df18d0e0329ef07d3edde16fe608c81fc4e2d4d94c99a6c925b1bd9f056`
  - `specs-plant-caption/summary.json` `5662980a050aeb0013602d9823d3450db31994237e666d8f59e1cf7f9239ab79`
The hazard arm's targets are the same for both lanes (the hazard call sees no rollouts).

## 4. Scenarios, towns and checks

- Compiler `docs/research/experiments/closed-loop-s2/compile.py`: leaderboard 2.0 route files, one scenario each,
  parameters drawn from the spec's ranges, seeded per variant.
- **Train towns:** Town12 and Town01–05. **Dev towns (held out from training):** Town06, Town07, Town10HD, Town15.
  Town13 (every Fail2Drive route) is never used for authoring or training.
- **Per target, reported, not gates** (C45): variants that fail to compile or run are dropped and counted; variants
  the expert does not solve are dropped and the solve rate reported; reproduction = A0's failure rate on the dev set
  vs the same roads without the hazard.
- A variant is used for training when the expert finishes it and its only infractions are minimum-speed ones (the
  trainers' own filter).
- **Fail2Drive rule audit** (`EXECUTION-PLAN` §8; `docs/research/experiments/closed-loop-s4/audit.py`): run before
  every Lane T fine-tune with its output committed. Lane P was fine-tuned before the script existed; it is run over
  Lane P's arms before the Lane P freeze, and that it ran late is recorded. The script
  fails if any training scenario uses a blueprint off the stock whitelist, any training route comes from Fail2Drive's
  route set or is in Town13, or any scenario class comes from Fail2Drive's scenario tree.

Expert solve rates measured so far (Lane T format, 8 variants per target in train towns; usable = completed with
only minimum-speed infractions; jobs 42418557, 42418560, 42431266, 42431267): caption 1: 7/8, caption 2: 7/8, caption
3: 5/8; hazard 1: 7/8, hazard 4: 7/8, hazard 7: 7/8. The obstacle targets were measured after fix a190482.

## 5. Fine-tuning

- Full fine-tune from the released checkpoint (no frozen modules; C47), fresh optimiser, the same hyperparameters for
  every arm in a lane.
- **Hyperparameters, fixed without a dev-tuning round** (*decided 2026-12-04*; the outage left no time for one):
  learning rate 3e-5 (Lane T) and 1e-5 (Lane P), 2 epochs, the trainers' default schedule otherwise. They were chosen
  before any fine-tuned model was driven anywhere.
- **Training seeds** (*decided 2026-12-04*): seeds 1 and 2 per arm. The primary tests use seed 1 only; seed 2 is
  reported descriptively.
- **Freezes (binding, C50):** each lane is frozen as soon as its seed-1 arms are trained (*decided 2026-12-04*), and
  at the latest `closed-loop-freeze-P` by 2026-12-10 12:00 PT and `closed-loop-freeze-T` by 2026-12-11 12:00 PT. What
  is trained by then is what is evaluated. A freeze tag records the sha256 of every checkpoint it freezes.

## 6. Evaluation

**Targeted route set (per lane, label-free):** every Fail2Drive generalisation route on which at least one
discovery-pool failure was grouped into a selected caption mode (consensus run). Route ids only; types are not read.
Lane T's set is computed from the hashed files above and its route-id list committed before any eval rollout. Computed 2026-12-03, before any eval rollout: Lane T 27 routes (`results/closed-loop/eval/targeted-T.txt`; from
the 118 failing rollouts of consensus modes 1-3, pool ids mapped to route files by their XML id), Lane P 34 routes
(`results/closed-loop/eval/targeted-P.txt`; from 95 failing rollouts of modes 1-3).

**Seeds** (*decided 2026-12-04*): fresh traffic seeds not used in any earlier pool, 301–315 (15 seeds) for priorities
1–3, the same seeds for every arm. Seeds already used: 24, 25, 26, 101–106.

**Priority order** (a cut drops only the tail):
1. A0 and A2 on the targeted set × all eval seeds (H1).
2. A3 on the same (H2).
3. A1 on the same.
4. Bench2Drive subset, A0 and A2 × 2 seeds (H4): 60 routes drawn without replacement from
   `bench2drive220.xml` with `random.Random(20261204).sample(sorted(route_ids), 60)`.
5. Dev sets, A0 and A2 seed 1 × seeds 501–502 (H3).
6. All other Fail2Drive routes × 1–2 seeds, all arms (H5).

Priorities 1–3 are required; 4–6 run if time allows (*decided 2026-12-04*).

A0 is re-run alongside the other arms in the same job configuration; earlier base rollouts are not reused.

**Window evaluation (speed option):** each route starts 150 m before its scenario trigger, identically for all arms,
only if a validation on at least 20 routes × 2 seeds of A0 shows route failure agreeing with full-route runs on at
least **90%** of rollouts. Validation routes are drawn from Fail2Drive's base (not generalisation) routes. Otherwise
full routes are used. Either way the mode is fixed before the freeze and recorded.

**Fail2Drive is read once per lane,** after that lane's freeze tag, by one scoring run over all arms.

## 7. Statistics

- **Unit:** rollout; arms paired on (route, seed).
- **Primary metric:** route failure rate. Secondary, descriptive: infraction counts by type.
- **Test (H1, H2):** one-sided paired difference in failure rate, route-cluster bootstrap (resample routes with all
  their seeds), 10,000 draws, seeded; report the 95% interval and p. A lost rollout (crash, no result) is reported and
  its (route, seed) pair dropped from every arm of that comparison.
- **α = 0.05** one-sided (*decided 2026-12-04*).
- **Within a lane:** H2 is tested only if H1 passes (fixed sequence).
- **Across lanes:** Holm over the two lanes' H1 tests; each lane's H2 then at the level its H1 was tested at. If a lane
  is dropped (Lane P go/no-go, Dec 2), Lane T is tested alone at α.
- **H4:** route-cluster bootstrap one-sided 95% lower bound on mean driving score (A2 − A0) ≥ −2 (`PRD.md` §9.4).
- **Everything else** (H3, H5, per-target and per-type breakdowns) is descriptive and labelled so.
- **Sample-size caveat:** Fail2Drive has 5–10 routes per type; even a broad mode's route set is a few dozen routes,
  so intervals are route-limited.

## 8. What will be reported for each outcome

| | Positive | Tie (interval includes 0) | Negative |
|---|---|---|---|
| H1 | "Fine-tuning on scenarios written from the discovered failure modes reduced failures on held-out Fail2Drive routes by X points (95% CI …)." | "Fine-tuning on the discovered modes did not measurably change failures on held-out Fail2Drive routes (X points, 95% CI …)." | "Fine-tuning on the discovered modes increased failures on held-out Fail2Drive routes by X points (95% CI …)." |
| H2 | "At equal data budget, targets from discovered failures beat targets from a generic hazard list by X points (95% CI …): discovery mattered." | "Targets from discovered failures and from a generic hazard list did equally well (X points, 95% CI …): the gain cannot be credited to discovery." | "A generic hazard list beat the discovered targets by X points (95% CI …)." |
| H3 | "The repair worked on our own held-out authored scenarios (X points)." | "The repair did not measurably change failures on our own held-out scenarios." | "The repair made our own held-out scenarios worse." |
| H4 | "No regression on Bench2Drive: the driving-score drop is at most 2 (lower bound L)." | — | "Driving score on Bench2Drive dropped by more than the 2-point margin (lower bound L)." |

If H1 fails, H2 is reported as "not tested (H1 did not pass)" with its descriptive numbers.

## 9. Fallbacks (binding dates)

| Date | Gate | If missed |
|---|---|---|
| Dec 2 | Lane P trains and drives on Savio | Drop Lane P; its compute goes to Lane T |
| Dec 3 | Lane P discovery pool captioned | Use the modes from whatever is captioned (at least 100 failing routes) |
| Dec 4 | Specs compiled for ≥1 caption target and as many hazard targets; this file tagged | Tag with what exists |
| Dec 8 | Data generated | Train on what exists, equal across arms; record it |
| Dec 10/11 noon | Freeze tags | Freeze the last trained checkpoints as they are |
| Dec 16 | Eval done | Score what completed; the priority order guarantees H1 first |

Cut order if behind: second training seed; H5 all-routes seeds to 1; A1 generic; Bench2Drive to 1 seed. A0, A2 and
A3 on the targeted set are never cut.
