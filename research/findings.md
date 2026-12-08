# Findings (paper backbone)

Goal set 2026-12-07 by Jerry: findings presentable at a NeurIPS-level venue. Sources of record are
`docs/research/comparison-table.md`, `results/h21/chance-floor/`, `results/closed-loop/score-P.json`. This file only
says what they mean together; every number below is copied from them.

## Current understanding

1. **Captions beat behaviour everywhere (pre-registered, blind on UniAD).** Grouping a language model's
   descriptions of the frames before each failure is the only row whose interval clears B3-behaviour on SimLingo,
   TF++, UniAD and pooled (UniAD +0.048 [0.010, 0.114]; pooled +0.065 [0.030, 0.095]). It reads what is in view,
   and Fail2Drive's types are inserted visible objects, so this favours captions by construction.
2. **The method search overfit (post hoc).** Score over the best-size random floor: the search finalists m23/m40
   go 2.40x/2.47x on SimLingo, the pool the search was developed on (in-sample), to 0.65x/0.88x on blind UniAD. Untuned window means hold (query-mean 2.51x to
   2.55x, img-mean 1.94x to 2.25x), level with caption (2.71x to 2.51x). So the problem is selection on one model,
   not activations as such. `docs/mock-paper/figures/fig-transfer.pdf`.
3. **Behaviour monitoring is at chance on the blind model** (0.95x), so "beats behaviour" is a weak bar there.
4. **Targeted retraining did not measurably help PlanT 2.0** (+1.0 points [-4.1, 8.0], p 0.43). Layout
   collisions dominate (581 of 821 infractions for the released model), and targeted arms had more of them
   (A2 627, A3 664).

## Lessons and constraints
- Only UniAD is blind; SimLingo and TF++ outcomes were read before scoring. Say so next to every dev-model number.
- The best-size floor picks the size after seeing scores: it is generous, which makes "above floor" conservative and
  "below floor" lenient.
- This side cannot read Chris's scratch. Per-rollout closed-loop data, H3/H4 and Lane T arrive only through him.

## Open questions
- Why did targeted retraining not help: no effect on the targeted modes, or an effect hidden by layout collisions?
  Needs per-rollout Lane P records (asked on issue 9, 2026-12-07, comment 7503305962).
- Does Finding 1 hold on a fourth model (PlanT 2.0 discovery pool)? Proposed to Chris, same comment.
- Lane T (TF++) closed-loop result: queued on Savio V100s.
