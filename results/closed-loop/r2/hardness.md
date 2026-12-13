# Round 2 plan v2 step 3.4: hardness check (base model only)

A0 (released TF++ checkpoint) on dev-town variants compiled from A2's failure-conditioned specs and from A3-pub's
default-range SafeBench specs, seeds 503 and 504. Jobs 43154556-7, scored by job 43219033 (`$S/r2/hard/score.py`).
All numbers measured. Failure = route not completed without infraction (closed-loop-s6 `failed`).

| Situation | Group | Variants | Valid runs | Failures | Failure rate | Top infractions |
|---|---|---|---|---|---|---|
| Crossing | a2-mode06 (A2, conditioned) | 17 | 34 | 14 | 41.2% | stop 6, pedestrian 4, vehicle 4 |
| Crossing | pub-hazard01 (A3-pub, default) | 17 | 34 | 14 | 41.2% | vehicle 7, pedestrian 5, stop 4 |
| Pass obstacle via oncoming lane | a2-mode01 (A2, stock ConstructionObstacleTwoWays) | 25 | 40 | 11 | 27.5% | vehicle 13, off-lane 7 |
| Pass obstacle via oncoming lane | a2-mode07 (A2, conditioned in_lane_obstacle) | 25 | 44 | 40 | 90.9% | layout 32, timeout 18, vehicle 14 |
| Pass obstacle via oncoming lane | a2-mode01 + a2-mode07 pooled | 50 | 84 | 51 | 60.7% | |
| Pass obstacle via oncoming lane | pub-hazard04 (A3-pub, default) | 17 | 32 | 18 | 56.2% | vehicle 17, layout 11, timeout 8 |

Reading:
- Crossing: the conditioned versions are no harder than the default ones (equal rates).
- Passing: one conditioned group (a2-mode07) is much harder than the default (91% vs 56%); the stock group
  a2-mode01 is easier (28%). Pooled by variant count they are about equal (61% vs 56%).
- So most of any A2 edge at the practice read cannot be credited to "hard versions" in general. The one clear
  hardness effect is a2-mode07. A2 and A3-pub differ mainly in which situations get frames (RFM v2: 0.417 vs 0.185).
- 2 seeds × 17-25 variants: an interval of roughly ±12-17 points per rate (estimate), so differences under ~20
  points are not distinguishable here.
