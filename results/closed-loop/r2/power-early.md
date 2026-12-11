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

## Addendum 2026-12-11 ~05:00 PT: the test half's real base rates

The 27 round-1 routes were chosen because they failed (88%); the test half is not. In base TF++'s discovery pool
(seeds 101-106, measured), 42 of the 65 test generalisation routes and 48 of the 65 test base routes never failed;
23 + 17 = 40 test routes failed at least once, at a mean rate of 48%. The new seeds 107-112 agree (unseen
generalisation routes: 18.0% vs 18.6% failing).

Power on those 40 routes (job 42966965, `power-test-failing.json`; arm vs a hazard arm cutting 10%; rho 0.5, uneven
spread; estimate): a 30% cut gives 0.79-0.84 with route-by-arm heterogeneity tau 1 (1.00 without); a 40% cut (about
14 points over the hazard arm) gives 0.98; 50% gives 0.99.

So: (1) counting both halves of each test pair as test routes is what makes >= 30 targeted test routes possible (23
otherwise); (2) this assumes the targets cover all 40 failing routes, so K = 2 targets will cover fewer and the
route-coverage term in target scoring matters; (3) the effect needed is a cut of about 40% of base failures on targeted
routes, against round 1's equal cuts for the two arms. Levers queued: base-route discovery on seeds 107-112 (more
captioned failures, better per-route base rates for the covariate) and the dose test (variant 6).
