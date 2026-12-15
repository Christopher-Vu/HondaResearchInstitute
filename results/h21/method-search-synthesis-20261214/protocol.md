# Method-search synthesis, 2026-12-14 (task O1): protocol

**Outer-loop synthesis, post hoc, descriptive.** No method is scored, nothing is refit, no H27 file is read beyond
committed reports, and no UniAD or `gaps/sealed/` file is read. Every number in the report is copied from a committed
report or JSON file, or is a simple tally of committed JSON defined below.

## Questions (answered in `report.md`, answer first)

1. What the families since j71 have in common, and the mechanism by which they lose to m23 (units, axes, the role of
   m15's small PedestriansOnRoad group, and of axis order).
2. Whether the evidence says the search space near m23 is exhausted, or names an untried direction with a label-free
   reason to expect a different outcome.
3. How much the H21b dev-pool score can still tell, given D20, D22 and the selection-inflation checks.
4. A recommendation for backlog item 1 (`~/autoresearch-local/role.md`, 2026-12-08: method search with a held-out
   pool), marked as a recommendation.

## Tallies (fixed here; `tally.py` writes `tally.json` and `tally.txt`)

Rows: every scored row with id number 71 or more that has both `results/h21/<family>/rankavg-<id>-vs-m23.json` and
`report-<id>.json`. Reference rows (m23, B3-behaviour, B3-infraction) come from the same files.

Per row, read from the JSON (no recomputation):

- Rank-averaged score on the reports' three units (`unit_sets.named`: CustomObstacles, Wall, PedestriansOnRoad), per
  unit and mean; its difference from m23 and from B3-behaviour with the stored 95% intervals.
- Top-10 best match per unit (`report-<id>.json`, the method row's `per_gap`).
- From the stored axis files `axes/<id>.json`, `axes/m23.json`, `axes/m15-source.json` and `axes/route-L8.json`
  (route-id sets, exact equality only): which of m23's ten axes the row's pool holds exactly, at which position, and
  how many pool axes are exact copies of a route-L8 axis.

Counts over rows (each a plain count or median):

- rows whose Wall top-10 equals m23's (|difference| < 0.001); rows whose CustomObstacles top-10 is within 0.02 of
  m23's; rows whose PedestriansOnRoad top-10 is below m23's by more than 0.001, and rows at 0.068 or below (the best
  any route-L8 axis reaches on that unit, `research/findings.md`, small-axis displacement);
- rows whose rank-averaged difference from m23 has its interval wholly above 0, wholly below 0, or including 0;
  rows whose difference from B3-behaviour has its interval wholly above 0;
- for rows below m23, the share of the rank-averaged deficit that sits on PedestriansOnRoad: (unit difference / 3)
  divided by the row difference;
- the median distance from a row's point difference to the lower end of its interval, as a descriptive guide to the
  point lead a new row would need for its lower end to clear 0. It is an extrapolation, not a measurement of any
  future row, and the report must say so;
- rows whose pool holds m15-source's 4-route axis, or its 7-route axis, exactly, and their PedestriansOnRoad scores.

No count above decides anything. The recommendation in question 4 is a judgment and is labelled as one.

## Order disclosure

A first extraction of the per-row scores (the same fields, printed only, from a scratch copy of `tally.py`) was run
before this protocol was committed, while reading the reports. The axis-set tallies had not been run. No rule here
depends on a value.
