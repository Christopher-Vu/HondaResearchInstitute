# Closed loop: shared inputs

`blueprints-stock.txt` is the stock CARLA 0.9.15 blueprint library (`.runtime/carla-linux`), and
`blueprints-fail2drive.txt` is the Fail2Drive build's (`fail2drive_simulator.tar.gz`). Both were dumped by
`world.get_blueprint_library()` on a `-nullrhi` server (Savio job 42413776, 2026-11-30, measured).
`blueprints-fail2drive-added.txt` is the difference: 31 ids, 13 `static.prop.*` and 18 `walker.animal.*`. No stock id
is missing from the Fail2Drive build. The stock list is the whitelist for authored training scenarios
(EXECUTION-PLAN S2, §8 audit). Stock CARLA has no animals, so animal modes are not authorable.

`hazard/` is the hazard-list arm (EXECUTION-PLAN S2), made 2026-11-30 with `closed-loop-s2/spec.py` and
`claude-opus-5-5`: `hazards.json` is the one call's list of 10 (no rollouts, no benchmark named), `hazardNN.json`
each hazard's spec with the full request and answers, `summary.json` the authorability table. The arm's targets are
the first K authorable in list order. The caption arm's specs quote unpublished caption text, so they stay on Savio
(`hri-tfpp/results/closed-loop/specs/specs-tfpp-caption/`).
