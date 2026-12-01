# Closed loop: shared inputs

`blueprints-stock.txt` is the stock CARLA 0.9.15 blueprint library (`.runtime/carla-linux`), and
`blueprints-fail2drive.txt` is the Fail2Drive build's (`fail2drive_simulator.tar.gz`). Both were dumped by
`world.get_blueprint_library()` on a `-nullrhi` server (Savio job 42413776, 2026-11-30, measured).
`blueprints-fail2drive-added.txt` is the difference: 31 ids, 13 `static.prop.*` and 18 `walker.animal.*`. No stock id
is missing from the Fail2Drive build. The stock list is the whitelist for authored training scenarios
(EXECUTION-PLAN S2, §8 audit). Stock CARLA has no animals, so animal modes are not authorable.
