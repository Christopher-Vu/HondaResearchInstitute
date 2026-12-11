# Round 2 check 4b: expert audit of round 1's targeted scenarios (2026-12-10)

Round 1's Lane T targeted expert data, `results/savio/closed-loop-data/T/targeted/` on Savio (24 variants collected per
target, Town01-05 and Town12). Counts from each run's `results.json.gz`; usable = Completed or Perfect with only
minimum-speed infractions (the trainers' filter). Numbers: `expert-audit.json`. All measured.

| Target | Runs with a result | Usable | Infractions in unusable runs | Routes in the A2/A3 arm |
|---|---|---|---|---|
| caption mode 1 | 23 | 23 | none | 13 |
| caption mode 2 | 23 | 20 | 1 vehicle collision, 1 outside lanes, 1 red light | 16 |
| caption mode 3 | 22 | 15 | 7 vehicle collisions, 2 red lights, 1 scenario timeout | 15 |
| hazard 1 | 23 | 20 | 2 red lights, 1 outside lanes, 1 pedestrian collision | 12 |
| hazard 4 | 23 | 23 | none | 7 |
| hazard 7 | 21 | 14 | 7 vehicle collisions, 3 red lights, 2 outside lanes, 1 scenario timeout | 9 |

- **Dose:** each target contributed 7-16 expert routes (1,931-2,756 frames) to its arm. That is the round-1 dose.
- **Expert quality:** the expert solves four targets cleanly (87-100%). Caption mode 3 (68%) and hazard 7 (67%) have
  frequent vehicle collisions; the unusable runs were filtered out of training, so they cost data, not label quality.
- **Frame spot-check** (5 runs per target drawn with seed 20261211, frames at 35/55/75% of each run, contact sheets
  on Savio at `/global/scratch/users/christophervu/r2/audit/`): the expert drives sensibly in every sampled run, and
  the hazard is visible where it is in frame. But lighting is often poor: in caption mode 1, 3 of 5 sampled runs are
  at night and 2 are nearly black; caption mode 3 has one nearly black run; the hazard targets are mostly daylight.
  For a camera policy part of the targeted data may carry little usable signal. Round 2 should cap night and dense
  fog in the weather draw, or check the camera exposure, and report the share of dark frames per target.

**Follow-up (same day, measured):** mean grey level of 3 frames (30/50/70% of each run) against the weather preset in
the variant's route file does not track the preset: ClearNoon runs range down to 7.8 (of 255), ClearNight runs
average 99. Lane T's collector (`data_agent.py`) draws its own weather and time of day per route, as TF++'s original
training data does, so the route file's weather is overridden. Dark frames are part of TF++'s own data distribution,
not a compiler fault, and restricting the spec's weather list cannot change them. If dose turns out to be short, a
lever is to count only frames above a brightness floor toward each target's budget, applied equally to every arm.
