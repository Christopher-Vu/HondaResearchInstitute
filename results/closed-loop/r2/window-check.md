# Round 2 check 4c: window evaluation (2026-12-10)

`docs/research/experiments/closed-loop-r2/window.py` (job 42899914) planned every Fail2Drive route on Town13's road
network and measured where its scenario trigger sits (`window.json`; a scenario-free base route uses its
generalisation twin's trigger). Measured over the 100 pairs: median route 216 m, median trigger 60 m after the start,
and only 6 of 100 routes have their trigger more than 150 m in (median 79 m cut from those 6).

So a 150 m window is the full route for 94 of 100 routes. It would save almost no driving time and cannot reduce
variance, which was its purpose. **Recommendation: no validation drives; round 2 uses full routes**, the metric
round 1 used. The prereg-v2 records this. If a shorter lead is wanted later, the tool takes `--lead`.
