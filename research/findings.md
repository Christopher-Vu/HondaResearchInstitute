# Findings (paper backbone)

Goal set 2026-12-07 by Jerry: findings presentable at a NeurIPS-level venue. Sources of record are
`docs/research/comparison-table.md`, `results/h21/chance-floor/`, `results/closed-loop/score-P.json`. This file only
says what they mean together; every number below is copied from them.

## Current understanding

1. **Captions beat behaviour everywhere (pre-registered, blind on UniAD).** Grouping a language model's
   descriptions of the frames before each failure is the only row whose interval clears B3-behaviour on SimLingo,
   TF++, UniAD and pooled (UniAD +0.048 [0.010, 0.114]; pooled +0.065 [0.030, 0.095]). It reads what is in view,
   and Fail2Drive's types are inserted visible objects, so this favours captions by construction.
2. **What held on the blind model (post hoc, descriptive).** Score over the best-size random floor, UniAD level as
   a share of the SimLingo level (SimLingo is the pool the search was developed on, so in-sample): img-mean 116%,
   query-mean 101%, caption 93%; B3-infraction 61%, B3-behaviour 45%, m40 36%, B7-pool 35%, m23 27%. The finalists
   fell furthest and ended below the floor, but unsearched baselines also fell, so selection cannot be separated
   from the model change. On TF++ (the finalists' first held-out model) query-mean ranked below behaviour, so the
   pattern is not general. Critic review 2026-12-07 removed the earlier "the search overfit" claim.
   Leave-one-seed-out check inside SimLingo (protocol 39b0b30, result f62cb5e): selection inflation +0.042, -0.058,
   +0.008 over 53 candidates, mixed signs, so no conclusion; m23 stays on top in most folds. Weak test: candidates
   built after 2026-11-19 had all three seeds visible. m23 and m40 were frozen on seed 24's scores alone; whether
   seeds 25-26 outcomes were seen before the freeze is unrecorded (results/h21/freeze-provenance.md).
3. **Behaviour monitoring is at chance on the blind model** (0.95x), so "beats behaviour" is a weak bar there.
4. **Targeted retraining did not measurably help PlanT 2.0** (+1.0 points [-4.1, 8.0], p 0.43). Layout
   collisions dominate (581 of 821 infractions for the released model), and targeted arms had more of them
   (A2 627, A3 664).

5. **Fresh seeds (H27, protocol-first, locked read `no_conclusion`).** On unseen SimLingo seeds 27 and 28, m23's
   ratio is 1.27, below every in-sample two-seed pool (1.64-2.00) and the lowest same-size in-sample draw (1.33);
   m40 1.38. The unsearched infraction log is at 1.89, just below its in-sample range (2.00-2.18). The direction would fit selection inflation, but the infraction
   log also fell and the locked rule reads no conclusion; the unit set changed, and seed 28 drove on A5000s (`results/h27/report.md`).
   Bias-corrected intervals (post hoc, measured) lift the seeds-25-26 pool's m23 lower end to 1.54 (BCa) or 1.44
   (basic), above H27's 1.27, so the percentile "inside its range" reading does not survive a bias correction; read
   it as that, not as "H27 is below", since the correction can overcorrect and every BCa upper end is unstable
   (`results/h21/bca-floor/report.md`). A later coverage test on real 50-pair H21b sub-pools (post hoc, measured)
   found that BCa and basic do overcorrect in m23 (lower-end miss 0.123 and 0.103 against 0.025) while the percentile
   end never did, so the "inside" reading stands and the reversal does not (`results/h21/interval-calibration/report.md`).
   m23 and m40 were frozen on seed 24's scores alone: for seeds 25-26 the audit
   says "cannot tell whether outcomes were read, not used by the selection" (`results/h21/freeze-provenance.md`).
6. **Lane P secondary checks (Chris, 2026-12-08).** H3: retraining did not change failures on authored dev routes
   either (-0.35 points [-3.1, 2.4]). H4: no-harm on Bench2Drive not shown (lower bound -2.35 against margin -2);
   13 of 60 routes dropped, rule left open (`results/closed-loop/checks-P.json`).

## Lessons and constraints
- Refit rows score higher against random groups on bigger pools (pool-size test f231a1e: m23 median 1.51 at 34
  pairs to 2.11 at 100; B3-infraction flat near 2). Compare ratios only at matched pool size.
- Only UniAD is blind; SimLingo and TF++ outcomes were read before scoring. Say so next to every dev-model number.
- The best-size floor picks the size after seeing scores: it is generous, which makes "above floor" conservative and
  "below floor" lenient.
- This side cannot read Chris's scratch. Per-rollout closed-loop data, H3/H4 and Lane T arrive only through him.

## Open questions
- Why did targeted retraining not help: no effect on the targeted modes, or an effect hidden by layout collisions?
  Needs per-rollout Lane P records (asked on issue 9, 2026-12-07, comment 7503305962).
- Does Finding 1 hold on a fourth model (PlanT 2.0 discovery pool)? Proposed to Chris, same comment.
- Lane T (TF++) closed-loop result: queued on Savio V100s.
