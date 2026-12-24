"""Audit r37: H28's caption-minus-B3-behaviour read, written from the protocol text (protocol.md, H27's protocol,
docs/prereg-views.md) and not from read.py, recount.py or score_views.py.

    python results/h21/code-audit-20261224-r37/score_r37.py --output results/h21/code-audit-20261224-r37/score.json

Rules as the texts give them:
- Scored routes: a manifest entry with an outcome in routes.jsonl. Failing routes without frames are dropped for every row.
- Units: a type is admitted when at least 5 of its generalisation routes fail and their failure rate is at least 1.5 times
  that of its base twins (exact fractions). Primary units: admitted minus Wall.
- Score: per unit, the mean over k = 1..10 of the best Jaccard among a row's first k distinct axes; a row's score is the
  mean over units. The caption score is the median over its grouping runs, taken in every draw.
- Interval: 2,000 draws resampling Fail2Drive pairs (pair with any -sNN removed); a pair drawn m times weighs its routes m.
  Both rows use the same draws. 95% percentile interval of the difference.
Draw streams: "h27" is numpy default_rng(0) drawing a (2000, pairs) index matrix over the sorted pair keys, which is what
"H27's 2,000 pair draws" means; "own" is default_rng(37) with the same shape, to show Monte Carlo spread only.
"""
from __future__ import annotations

import argparse
import json
import re
from fractions import Fraction
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[3]
SAVIO = REPO / "results/savio/f2d-h27"
H28 = REPO / "results/h28"
POOLS = {"s27-31": (SAVIO / "res-s27-31all", SAVIO / "axes-s27-31all"),
         "s27-29": (SAVIO / "res3", REPO / "results/h27/axes3"),
         "s30-31": (SAVIO / "res-s30-31", SAVIO / "axes-s30-31")}
RIVAL_FILES = {"B3_behaviour": "b3_behaviour", "B3_infraction": "b3_infraction", "m23": "m23", "query-mean": "query-mean"}
BUDGET, DRAWS = 10, 2000


def load_pool(res: Path, described: set[str]) -> list[dict]:
    outcome = {}
    for line in (res / "routes.jsonl").read_text().splitlines():
        row = json.loads(line)
        if "success" in row:
            outcome[row["id"]] = not row["success"]
    routes = [dict(e, failed=outcome[e["id"]]) for e in json.loads((res / "manifest.json").read_text()) if e["id"] in outcome]
    return [r for r in routes if not r["failed"] or r["id"] in described]


def primary_units(routes: list[dict]) -> list[str]:
    types = sorted({t for r in routes for t in r["practice_gaps"] + r["neighbourhood_of"]})
    admitted = []
    for t in types:
        gen = [r for r in routes if r["role"] == "pilot_slice" and t in r["practice_gaps"]]
        twin = [r for r in routes if r["role"] == "pilot_neighbourhood" and t in r["neighbourhood_of"]]
        fail_gen, fail_twin = sum(r["failed"] for r in gen), sum(r["failed"] for r in twin)
        if fail_gen >= 5 and twin and Fraction(fail_gen, len(gen)) >= Fraction(3, 2) * Fraction(fail_twin, len(twin)):
            admitted.append(t)
    return [t for t in admitted if t != "F2D_Wall"]


def gap_sets(routes: list[dict], units: list[str]) -> list[set[str]]:
    return [{r["id"] for r in routes if r["failed"] and r["role"] == "pilot_slice" and u in r["practice_gaps"]} for u in units]


def draw_weights(routes: list[dict], seed: int) -> np.ndarray:
    key = [re.sub(r"-s\d+$", "", r["pair"]) for r in routes]
    pairs = sorted(set(key))
    picks = np.random.default_rng(seed).integers(0, len(pairs), size=(DRAWS, len(pairs)))
    counts = np.array([np.bincount(row, minlength=len(pairs)) for row in picks], dtype=float)
    where = {p: i for i, p in enumerate(pairs)}
    columns = [where[k] for k in key]
    return np.vstack([np.ones(len(routes)), counts[:, columns]])


def run_score(axes: list[list[str]], gaps: list[set[str]], ids: list[str], weights: np.ndarray, top10: bool) -> np.ndarray:
    """Mean over units of the rank-averaged (or top-10) best match, per draw. Axes are cut to their first 10 distinct ones."""
    distinct: list[frozenset] = []
    for axis in axes:
        members = frozenset(axis)
        if members not in distinct:
            distinct.append(members)
        if len(distinct) == BUDGET:
            break
    column = {r: i for i, r in enumerate(ids)}
    total = np.zeros(weights.shape[0])
    for gap in gaps:
        best, running = np.zeros(weights.shape[0]), np.zeros(weights.shape[0])
        for k in range(BUDGET):
            if k < len(distinct):
                both = [column[r] for r in distinct[k] & gap]
                either = [column[r] for r in distinct[k] | gap if r in column]
                inter, union = weights[:, both].sum(axis=1), weights[:, either].sum(axis=1)
                best = np.maximum(best, np.divide(inter, union, out=np.zeros_like(inter), where=union > 0))
            running = running + best
        total = total + (best if top10 else running / BUDGET)
    return total / len(gaps)


def row_score(runs: list[list[list[str]]], gaps, ids, weights, top10=False) -> np.ndarray:
    return np.median(np.stack([run_score(run, gaps, ids, weights, top10) for run in runs]), axis=0)


def contrast(a: np.ndarray, b: np.ndarray) -> dict:
    d = a - b
    return {"delta": round(float(d[0]), 6), "interval": [round(float(np.percentile(d[1:], 2.5)), 6),
                                                         round(float(np.percentile(d[1:], 97.5)), 6)]}


def word(routes: int, units: int, missing_share: float, interval: list[float]) -> str:
    if routes < 300 or units < 2 or missing_share > 0.2:
        return "untested"
    if interval[0] > 0:
        return "replicates"
    return "reversed" if interval[1] < 0 else "not_shown"


def caption_runs(path: Path) -> list[list[list[str]]]:
    return [run["axes"] for run in json.loads(path.read_text())["H25_caption_cluster"]]


def rival_runs(axes_dir: Path, stem: str) -> list[list[list[str]]]:
    return [[axis["rollouts"] for axis in json.loads((axes_dir / f"{stem}.json").read_text())["axes"]]]


def flip_ties(path: Path) -> list[list[list[str]]]:
    """The same groups with equal-size modes put in reverse name order instead of name order (sensitivity only)."""
    runs = []
    for run in json.loads(path.read_text())["H25_caption_cluster"]:
        named = sorted(zip(run["names"], run["axes"]), key=lambda t: t[0], reverse=True)
        runs.append([a for _, a in sorted(named, key=lambda t: -len(t[1]))])
    return runs


def score_pool(name: str, res: Path, axes_dir: Path, described: set[str], seed: int, full: bool) -> dict:
    routes = load_pool(res, described)
    ids = [r["id"] for r in routes]
    units = primary_units(routes)
    gaps = gap_sets(routes, units)
    weights = draw_weights(routes, seed)
    outside = {}
    caption = {"r1": caption_runs(H28 / f"axes-{name}.json"), "r2": caption_runs(H28 / f"round2/axes-{name}.json")}
    if name == "s27-31":
        caption["both"] = caption_runs(H28 / "round2/axes-both-s27-31.json")
    rows = {k: v for k, v in caption.items()}
    rows.update({k: rival_runs(axes_dir, stem) for k, stem in RIVAL_FILES.items() if full or k == "B3_behaviour"})
    for k, runs in rows.items():
        outside[k] = sum(r not in set(ids) for run in runs for axis in run for r in axis)
    scores = {k: row_score(runs, gaps, ids, weights) for k, runs in rows.items()}
    out = {"routes": len(routes), "failing": sum(r["failed"] for r in routes), "pairs": len({re.sub(r"-s\d+$", "", r["pair"]) for r in routes}),
           "units": units, "axis_routes_outside_pool": outside,
           "scores": {k: round(float(v[0]), 6) for k, v in scores.items()}, "caption_minus_B3_behaviour": {}}
    for tag in caption:
        cell = contrast(scores[tag], scores["B3_behaviour"])
        out["caption_minus_B3_behaviour"][tag] = dict(cell, word=word(len(routes), len(units), 0.0, cell["interval"]))
    if not full:
        return out
    out["r1_minus"] = {k: contrast(scores["r1"], scores[k]) for k in RIVAL_FILES if k != "B3_behaviour"}
    out["without_unit"] = {}
    for tag in ("r1", "r2"):
        for i, unit in enumerate(units):
            keep = [g for j, g in enumerate(gaps) if j != i]
            out["without_unit"][f"{tag}:{unit}"] = contrast(row_score(caption[tag], keep, ids, weights),
                                                            row_score(rival_runs(axes_dir, "b3_behaviour"), keep, ids, weights))
    out["order_free"] = {}
    b3_top = row_score(rival_runs(axes_dir, "b3_behaviour"), gaps, ids, weights, top10=True)
    m23_top = row_score(rival_runs(axes_dir, "m23"), gaps, ids, weights, top10=True)
    for tag in caption:
        top = row_score(caption[tag], gaps, ids, weights, top10=True)
        out["order_free"][tag] = {"score": round(float(top[0]), 6), "minus_B3_behaviour": contrast(top, b3_top),
                                  "minus_m23": contrast(top, m23_top)}
    animals = [j for j, u in enumerate(units) if u == "F2D_Animals"]
    if animals:
        keep = [g for j, g in enumerate(gaps) if j != animals[0]]
        for tag in ("r1", "r2"):
            out["order_free"][f"{tag}:without_Animals"] = contrast(
                row_score(caption[tag], keep, ids, weights, top10=True),
                row_score(rival_runs(axes_dir, "b3_behaviour"), keep, ids, weights, top10=True))
    flipped = flip_ties(H28 / f"axes-{name}.json")
    out["r1_ties_reversed"] = contrast(row_score(flipped, gaps, ids, weights), scores["B3_behaviour"])
    out["orders_point"] = {tag: orders_point(caption[tag], gaps) for tag in ("r1", "r2")}
    return out


def point_matrix(run: list[list[str]], gaps: list[set[str]]) -> np.ndarray:
    """(groups, units) Jaccard at the point estimate, first 10 distinct groups."""
    distinct: list[frozenset] = []
    for axis in run:
        if frozenset(axis) not in distinct:
            distinct.append(frozenset(axis))
    distinct = distinct[:BUDGET]
    return np.array([[len(a & g) / len(a | g) if a | g else 0.0 for g in gaps] for a in distinct])


def random_order_point(match: np.ndarray) -> float:
    """Mean over all orders of the groups, by averaging over every permutation's prefix maxima in closed form: the
    best of a random k-subset is the i-th smallest value with probability C(i-1, k-1) / C(n, k)."""
    from math import comb
    n = len(match)
    total = 0.0
    for k in range(1, BUDGET + 1):
        size = min(k, n)
        for u in range(match.shape[1]):
            values = np.sort(match[:, u])
            total += sum(values[i] * comb(i, size - 1) for i in range(n)) / comb(n, size) / match.shape[1]
    return total / BUDGET


def best_order_point(match: np.ndarray) -> float:
    """Highest score any order of the groups reaches (it uses the answer): a search over subsets in order of size."""
    n = len(match)
    value = {0: 0.0}
    best = {0: np.zeros(match.shape[1])}
    for s in sorted(range(1, 1 << n), key=lambda s: bin(s).count("1")):
        members = [i for i in range(n) if s >> i & 1]
        best[s] = match[members].max(axis=0)
        value[s] = best[s].mean() + max(value[s ^ (1 << i)] for i in members)
    full = (1 << n) - 1
    return float((value[full] + (BUDGET - n) * best[full].mean()) / BUDGET)


def orders_point(runs: list[list[list[str]]], gaps: list[set[str]]) -> dict:
    mats = [point_matrix(run, gaps) for run in runs]
    return {"random_order": round(float(np.median([random_order_point(m) for m in mats])), 6),
            "best_order": round(float(np.median([best_order_point(m) for m in mats])), 6),
            "order_free": round(float(np.median([m.max(axis=0).mean() for m in mats])), 6)}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    described = {e["route"] for e in json.loads((H28 / "mapping.json").read_text())["mapping"].values()}
    report = {}
    for stream, seed in (("h27", 0), ("own", 37)):
        report[stream] = {name: score_pool(name, res, axes, described, seed, full=stream == "h27")
                          for name, (res, axes) in POOLS.items()}
    args.output.write_text(json.dumps(report, indent=1) + "\n")
    for stream, pools in report.items():
        for name, cell in pools.items():
            print(stream, name, cell["routes"], cell["failing"], cell["pairs"], cell["units"], cell["scores"],
                  cell["caption_minus_B3_behaviour"])


if __name__ == "__main__":
    main()
