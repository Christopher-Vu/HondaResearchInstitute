# Selection inflation within SimLingo's development pool (protocol)

**Post hoc, exploratory.** Written 2026-12-07 before any number below exists. The question comes from the critic
review of the NeurIPS-format mock paper: the search finalists m23 and m40 kept only 27-36% of their SimLingo level on
blind UniAD, but unsearched baselines also fell, so selection could not be told apart from the change of model. This
test asks how much picking the best of many methods inflates the winner's score **within one model**, where the model
does not change.

## Data (laptop, `~/autoresearch-local/data/results/h21/`)
- Pool: H21b, SimLingo, Fail2Drive routes under seeds 24, 25, 26 (`h21b/manifest.json`, `h21b/routes.jsonl`).
- Candidates: every activation axes file under `~/autoresearch-local/data/results/h21/*/axes/` and
  `land/results/h21/*/axes/` whose axes hold failing routes of all three seeds, excluding `b3_*` and the
  `robust-h21b` refits (those are per-subset refits, not fixed groupings). Byte-identical files count once (route-L8
  and m23 appear in several folders). The list is printed by the script before any score.
- Baselines, scored the same way but never selected: `h21b/axes/b3_behaviour.json`, `b3_infraction.json`.

## Metric
The rank-averaged best match of `results/h21/rescore-final/score_views.py`, imported, not re-implemented. Units are the
H21b rescore primary set (`units_rule` on the full pool, Wall removed), fixed for every fold. On a seed subset, routes,
unit members and axis members are restricted to that subset; a unit with no failing route in the subset is dropped for
every candidate alike. Axes are restricted first, then `first_distinct` keeps the first 10.

## Procedure
For each held-out seed h in {24, 25, 26}, with S the other two seeds:
1. Score every candidate on S. The winner w is the top score (ties broken by file name).
2. Report score(w, S), score(w, h), w's rank on h among candidates, and the best score on h.
3. Shrinkage of a candidate = score(c, S) - score(c, h). **Selection inflation** = shrinkage(w) - median shrinkage over
   all candidates. The median removes what changes between seed sets for every method alike.
4. The same in/out scores for the two baselines.
Report all three folds and their mean. No interval: three folds of a few failing routes per unit are descriptive only.
Also report the unit set of the mock paper's reports (CustomObstacles, Wall, PedestriansOnRoad) as a sensitivity row.

## How it will be read
- Inflation near 0 in every fold: within one model, picking the best does not inflate it much, so the finalists'
  drop on UniAD is not explained by selection on this pool.
- Inflation clearly above 0 in every fold: selection alone inflates the winner on this pool, so part of the drop
  can be selection.
- Mixed signs: no conclusion.

## Known limits, stated before running
- The candidates were developed while their authors could see all three seeds, so held-out scores are not fully
  clean. Selection inflation measured here is therefore a lower bound.
- Some tens of candidates, not the 219 tries of the search; the inflation of a larger search is likely larger.
- Per-seed units hold 2 to 10 failing routes, so single-fold numbers swing.
