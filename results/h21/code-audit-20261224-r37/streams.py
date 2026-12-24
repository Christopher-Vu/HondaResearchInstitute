"""Audit r37: how far H28's interval ends move with the bootstrap seed (Monte Carlo spread only, descriptive).

    python results/h21/code-audit-20261224-r37/streams.py > results/h21/code-audit-20261224-r37/streams.txt
Seeds 100..119, 2,000 pair draws each, round 1 caption minus B3-behaviour, with score_r37.py's rules.
"""
from __future__ import annotations

import json

import numpy as np

import score_r37 as s

described = {e["route"] for e in json.loads((s.H28 / "mapping.json").read_text())["mapping"].values()}
for name, (res, axes) in s.POOLS.items():
    routes = s.load_pool(res, described)
    ids, gaps = [r["id"] for r in routes], s.gap_sets(routes, s.primary_units(routes))
    ends, words = [], []
    for seed in range(100, 120):
        weights = s.draw_weights(routes, seed)
        cell = s.contrast(s.row_score(s.caption_runs(s.H28 / f"axes-{name}.json"), gaps, ids, weights),
                          s.row_score(s.rival_runs(axes, "b3_behaviour"), gaps, ids, weights))
        ends.append(cell["interval"])
        words.append(s.word(len(routes), len(gaps), 0.0, cell["interval"]))
    low, high = np.array(ends).T
    print(f"{name}: lower end {low.min():+.4f} to {low.max():+.4f}, upper end {high.min():+.4f} to {high.max():+.4f}, "
          f"words {sorted(set(words))} over {len(words)} seeds")
