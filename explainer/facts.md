# Facts used in the explainer video and deck

Every figure on screen or in the narration, with where it was read on 2026-12-07.
"Table" means `docs/research/comparison-table.md`, section "Final UniAD read".
"Paper" means `docs/mock-paper/neurips/main.tex` (agent draft, not yet reviewed by the team).

| Figure | Value | Source |
|---|---|---|
| Failing routes on UniAD, final read | 837 of 1,198 driven | Table, coverage line |
| UniAD primary gaps | PedestriansOnRoad 16/30 vs 0/30; RightConstruction 11/30 vs 6/30 | Table, coverage line |
| Failing routes in the two primary gaps | 27 | Paper, limitations (16 + 11) |
| Caption minus behaviour, UniAD primary | +0.048 [0.010, 0.114] | Table, row "caption" |
| Caption minus behaviour, pooled primary | +0.065 [0.030, 0.095] | Table, row "caption" |
| Caption above behaviour on each model | SimLingo +0.038 [0.006, 0.077]; TF++ +0.103 [0.033, 0.143]; UniAD +0.048 | Table, primary-units section and final read |
| query-mean minus behaviour, UniAD primary | +0.049 [-0.006, 0.138] (tie) | Table |
| img-mean minus behaviour, UniAD primary | +0.040 [-0.019, 0.160] (tie) | Table |
| m23 minus behaviour, UniAD primary | -0.009 [-0.025, -0.002] (below) | Table |
| m40 minus behaviour, UniAD primary | -0.002 [-0.012, 0.003] (tie) | Table |
| Interim read | 872 routes driven, 869 scored, 552 failing; query-mean +0.169 [0.047, 0.206] | Paper, "An interim lead that did not hold" |
| query-mean on PedestriansOnRoad | 0.42 (interim, 14 failing) to 0.07 (final, 16 failing) | Table, reading list |
| Score / random-group floor, SimLingo to UniAD (post hoc) | caption 2.71 to 2.51; query-mean 2.51 to 2.55; img-mean 1.94 to 2.25; m23 2.40 to 0.65; m40 2.47 to 0.88; behaviour 2.10 to 0.95 | `dashboard/src/data/transfer.json` |
| Method variants tried | 219 in total across the project; about 190 before the first freeze, mostly on SimLingo | `docs/STATUS.md` (2026-11-16 entry: 188 tried; prereg count 219) |
| Closed loop, PlanT | 34 targeted routes x 15 seeds; caption-targeted 87.1% vs base 88.0%, +1.0 points [-4.1, 8.0], p = 0.43 | `results/closed-loop/score-P.json` via Paper section "Closing the loop" |
| Layout collisions, base planner | 581 of 821 infractions | Paper, same section |
| Uncorrected intervals in the final table | 42 | Paper, limitations |
| Generic retraining arm (A1) | 83.7%, +4.3 points [-2.2, 12.7] against base, descriptive | Paper, "Closing the loop" |
| Correction for chance | 16 post hoc comparisons, bar 0.05/16; no row clearly past it on UniAD (caption 0.33% of draws, query-mean 0.30%) | Paper, "No row is clearly past chance on UniAD" |
| Against the overfitting reading | Unsearched baselines also fell; pattern absent on TF++; no consistent selection effect inside SimLingo | Paper, Finding 2 and Discussion |
| Next | H27 fresh SimLingo seeds 27 to 29, drives starting; TF++ retraining lane partly driven; Bench2Drive check pending for both lanes | `docs/STATUS.md`, 2026-12-07 entries |

Not sourced, so shown only as a schematic: the positions of the dots. Their counts are real (837, 16, 11); where
they sit on screen is a drawing, not a measurement.
