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

`power/` is a power check for H1 (`docs/prereg-closed-loop.md` §7), made 2026-12-04 before the tag with
`docs/research/experiments/closed-loop-power/power.py`. **Stand-in data:** TF++'s and PlanT's base outcomes on
`hri-tfpp` scratch could not be read that day (every read stalled past 75 s), so `proxy-simlingo-{T,P}.json` use
SimLingo's test pool (`f2d-test-simlingo/routes.jsonl`, seeds 101-106) on each lane's targeted routes. SimLingo is
not either lane's model, so the base failure rates (Lane T routes 0.785, Lane P routes 0.585) are a stand-in; rerun
with each lane's own pool once scratch reads work. Reading (simulated, one-sided α 0.025, 400 simulations of
2,000 bootstrap draws each): with 15 eval seeds a 20% relative cut in failures is found with probability 0.97 or more
in every setting tried, and a 10% cut with 0.62 to 0.92. A 10% cut needs about 30 seeds for 0.86 or more. H2 compares
two fine-tuned arms, whose difference is likely smaller than either arm's cut against A0, so it is the test that
needs the extra seeds.

