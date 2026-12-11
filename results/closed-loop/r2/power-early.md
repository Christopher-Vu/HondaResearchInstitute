# Round 2 early power estimate (2026-12-11, before targets; for approval point A2)

`docs/research/experiments/closed-loop-power/power.py --comparator 0.1 --reductions 0.3 0.4 0.5 --tau 0 0.5 1 1.5
--n-routes {30,40} --seeds 20 30` (jobs 42904881-882; `power-early-30.json`, `power-early-40.json`). Base failure
rates come only from the base model's discovery pool (seeds 101-106) on round 1's 27 targeted routes, used as a
stand-in for the mix of targeted test routes; no fine-tuned outcome is read. The comparator is a hazard arm that
removes 10% of base failures; the tested arm removes 30-50%. tau is route-by-arm heterogeneity on the logit scale.

- With a 30-50% cut against a 10% one, power at one-sided alpha 0.05 is 0.91-1.00 for every heterogeneity tried, at
  30 or 40 routes and 20 or 30 seeds (estimate). A 30% cut is a gap of about 17 points (88% base: 62% vs 79%).
- Rule of thumb from round 1's reported A2-vs-A3 interval (standard error about 4.5 points at 27 routes x 15 seeds):
  80% power needs a gap of about 11 points over the hazard arm, 90% about 13 (estimate). Seeds beyond 20 add little;
  routes and effect size are what move it.
- So the requirement is effect size: the caption arm must cut failures on the targeted routes about three times as
  much as the hazard arm (in round 1 they were equal). The brief's gate (>= 15 points on practice, reconfirmed on fresh
  seeds) sits just above this. The calibrated simulation (§7.4) uses the reconfirmation data in place of these guesses.
