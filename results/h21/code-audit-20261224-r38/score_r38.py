"""Audit r38: D46's numbers, recounted from the protocol texts (D46 protocol.md, H28 protocol.md, H27 protocol.md and
the chance-floor docstring), not from D46's run.py, H28's read.py or score_views.py. The texts fix the draw count and
seed but not how the random numbers are laid out; that layout (sorted pairs, one integers() call of shape (draws,
pairs)) follows score_views.build_pool, so that the two streams are the same and every cell compares at full precision.

    PYTHONPATH=src python results/h21/code-audit-20261224-r38/score_r38.py \
        --output results/h21/code-audit-20261224-r38/score.json

Rules as the texts give them:
- Scored routes: a manifest entry with an outcome in routes.jsonl. Failing routes without frames (mapping.json) are dropped.
- A subset of a pool: its routes whose manifest seed is in the subset. Groups and units stay as on the named pool.
- Units: from read-*.json (protocol table); the admission rule (at least 5 failing generalisation routes, failure rate at
  least 1.5 times the base twins', exact fractions; Wall removed) is recomputed only to check those lists.
- A row's run score on one unit: the mean over k = 1..10 of the best weighted Jaccard among its first k distinct groups.
  The caption row is the median over its runs of the mean over units, in every draw.
- Draws: Fail2Drive pairs with any -sNN removed, sorted; numpy default_rng(seed).integers over them, shape (draws, pairs);
  a pair drawn m times weighs its routes m; row 0 is the point (all weights 1). 95% percentile ends over the draws.
- Share of unit u (D46 Question 3a): (caption on u in the median run, or the mean of the two middle runs when the count
  is even, minus B3-behaviour on u) / units, per draw. Middle runs are picked by the run mean over units.
- Floor (null 2): 10 disjoint random groups of s failing routes, s in (1, 2, 3, 5, 8, 12, 16, 24, 32, 48, 64, 96, 128)
  plus n // 10 where 10 s <= n, one default_rng(0) stream per size, 2,000 draws; the best size's mean, unweighted.

Groups that reach outside a subset: "restrict" removes the outside routes before taking the first 10 distinct groups
(what a scorer fed the subset does); "keep" takes the first 10 distinct groups as on the named pool and lets outside
routes weigh 0. The two agree on a full pool. The protocol text does not choose; both are reported.

Ladder "units_first" (not in the protocol): the other order of Question 4's two steps, own groups with the five-seed units.
"""
from __future__ import annotations

import argparse
import json
import re
from fractions import Fraction
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[3]
F2D = REPO / "results/savio/f2d-h27"
H28 = REPO / "results/h28"
POOLS = {"P5": (F2D / "res-s27-31all", F2D / "axes-s27-31all", "s27-31", (27, 28, 29, 30, 31)),
         "P3": (F2D / "res3", REPO / "results/h27/axes3", "s27-29", (27, 28, 29)),
         "P2": (F2D / "res-s30-31", F2D / "axes-s30-31", "s30-31", (30, 31))}
BUDGET, DRAWS = 10, 2000
FLOOR_SIZES = (1, 2, 3, 5, 8, 12, 16, 24, 32, 48, 64, 96, 128)


def load_pool(res: Path, described: set[str]) -> list[dict]:
    outcome = {}
    for line in (res / "routes.jsonl").read_text().splitlines():
        row = json.loads(line)
        if "success" in row:
            outcome[row["id"]] = not row["success"]
    routes = [dict(e, failed=outcome[e["id"]]) for e in json.loads((res / "manifest.json").read_text()) if e["id"] in outcome]
    return [r for r in routes if not r["failed"] or r["id"] in described]


def admitted_units(routes: list[dict]) -> list[str]:
    types = sorted({t for r in routes for t in r["practice_gaps"] + r["neighbourhood_of"]})
    out = []
    for t in types:
        gen = [r["failed"] for r in routes if r["role"] == "pilot_slice" and t in r["practice_gaps"]]
        twin = [r["failed"] for r in routes if r["role"] == "pilot_neighbourhood" and t in r["neighbourhood_of"]]
        if sum(gen) >= 5 and twin and Fraction(sum(gen), len(gen)) >= Fraction(3, 2) * Fraction(sum(twin), len(twin)):
            out.append(t)
    return [t for t in out if t != "F2D_Wall"]


def gap_set(routes: list[dict], unit: str) -> set[str]:
    return {r["id"] for r in routes if r["failed"] and r["role"] == "pilot_slice" and unit in r["practice_gaps"]}


def pair(route: dict) -> str:
    return re.sub(r"-s\d+$", "", route["pair"])


def draw_weights(routes: list[dict], seed: int, draws: int) -> np.ndarray:
    pairs = sorted({pair(r) for r in routes})
    picks = np.random.default_rng(seed).integers(0, len(pairs), size=(draws, len(pairs)))
    counts = np.array([np.bincount(row, minlength=len(pairs)) for row in picks], dtype=float)
    where = {p: i for i, p in enumerate(pairs)}
    return np.vstack([np.ones(len(routes)), counts[:, [where[pair(r)] for r in routes]]])


def first_ten(run: list[list[str]], ids: set[str], mode: str) -> list[frozenset]:
    seen, kept = [], []
    for axis in run:
        key = frozenset(r for r in axis if r in ids) if mode == "restrict" else frozenset(axis)
        if key not in seen:
            seen.append(key)
            kept.append(frozenset(r for r in axis if r in ids))
        if len(kept) == BUDGET:
            break
    return kept


def run_units(run: list[list[str]], units: list[set[str]], routes: list[dict], weights: np.ndarray, mode: str) -> np.ndarray:
    """(units, draws): mean over k = 1..10 of the best weighted Jaccard among the first k distinct groups."""
    column = {r["id"]: i for i, r in enumerate(routes)}
    groups = first_ten(run, set(column), mode)
    out = np.zeros((len(units), weights.shape[0]))
    for u, gap in enumerate(units):
        best, running = np.zeros(weights.shape[0]), np.zeros(weights.shape[0])
        for k in range(BUDGET):
            if k < len(groups):
                inter = weights[:, [column[r] for r in groups[k] & gap]].sum(axis=1)
                union = weights[:, [column[r] for r in groups[k] | gap]].sum(axis=1)
                best = np.maximum(best, np.divide(inter, union, out=np.zeros_like(inter), where=union > 0))
            running += best
        out[u] = running / BUDGET
    return out


def caption_runs(path: Path) -> list[list[list[str]]]:
    return [run["axes"] for run in json.loads(path.read_text())["H25_caption_cluster"]]


def b3_run(axes_dir: Path) -> list[list[str]]:
    return [a["rollouts"] for a in json.loads((axes_dir / "b3_behaviour.json").read_text())["axes"]]


def interval(x: np.ndarray) -> list[float]:
    return [float(np.percentile(x[1:], 2.5)), float(np.percentile(x[1:], 97.5))]


def cell(x: np.ndarray) -> dict:
    return {"delta": float(x[0]), "interval": interval(x)}


class Scored:
    """Per-unit scores of the caption runs and of B3-behaviour on one set of routes, one draw stream."""

    def __init__(self, routes, units, caption, b3, seed=0, draws=DRAWS, mode="restrict"):
        self.units = units
        gaps = [gap_set(routes, u) for u in units]
        weights = draw_weights(routes, seed, draws)
        self.caption = np.stack([run_units(run, gaps, routes, weights, mode) for run in caption])
        self.b3 = run_units(b3, gaps, routes, weights, mode)
        self.routes, self.failing = len(routes), sum(r["failed"] for r in routes)

    def lead(self, keep: list[str] | None = None) -> np.ndarray:
        rows = [i for i, u in enumerate(self.units) if keep is None or u in keep]
        return np.median(self.caption[:, rows].mean(axis=1), axis=0) - self.b3[rows].mean(axis=0)

    def scores(self) -> tuple[float, float]:
        return float(np.median(self.caption.mean(axis=1)[:, 0])), float(self.b3.mean(axis=0)[0])

    def median_run(self, reverse_ties: bool = False) -> np.ndarray:
        """(units, draws): the median run's unit scores, the two middle runs averaged; ties go to the earlier run,
        or to the later one with reverse_ties."""
        stack = self.caption[::-1] if reverse_ties else self.caption
        order = np.argsort(stack.mean(axis=1), axis=0, kind="stable")
        n, draws = len(stack), np.arange(stack.shape[2])
        return (stack[order[(n - 1) // 2], :, draws] + stack[order[n // 2], :, draws]).T / 2

    def shares(self) -> dict:
        median_run = self.median_run()
        per_unit = (median_run - self.b3) / len(self.units)
        error = float(np.abs(per_unit.sum(axis=0) - self.lead()).max())
        tie_effect = float(np.abs(self.median_run(reverse_ties=True) - median_run).max()) / len(self.units)
        return {"sum_error": error, "largest_share_change_if_ties_reversed": tie_effect,
                "by_unit": {u: {**cell(per_unit[i]), "caption_on_unit": float(median_run[i, 0]),
                                "B3_on_unit": float(self.b3[i, 0]),
                                "draws_zero_positive": [float(np.mean(per_unit[i, 1:] == 0)), float(np.mean(per_unit[i, 1:] > 0))]}
                           for i, u in enumerate(self.units)}}


def floor_by_unit(routes: list[dict], units: list[str], seed: int = 0, draws: int = DRAWS) -> dict:
    """Null 2: per size, (units,) mean over draws of the unweighted rank-averaged score of 10 disjoint random groups."""
    failing = [r["id"] for r in routes if r["failed"]]
    n = len(failing)
    member = np.array([[r in gap_set(routes, u) for r in failing] for u in units])
    sizes = [s for s in sorted(set(FLOOR_SIZES) | {n // BUDGET}) if BUDGET * s <= n]
    out = {}
    for s in sizes:
        rng = np.random.default_rng(seed)
        label = np.full((draws, n), -1)
        for d in range(draws):
            label[d, rng.permutation(n)[:BUDGET * s]] = np.repeat(np.arange(BUDGET), s)
        total = np.zeros(len(units))
        for u in range(len(units)):
            size = member[u].sum()
            counts = np.stack([((label == j) & member[u]).sum(axis=1) for j in range(BUDGET)], axis=1)
            jac = counts / (s + size - counts)
            total[u] = np.maximum.accumulate(jac, axis=1).mean(axis=1).mean()
        out[s] = total
    return out


def floor(by_size: dict, units: list[str], keep: list[str]) -> float:
    rows = [i for i, u in enumerate(units) if u in keep]
    return max(float(v[rows].mean()) for v in by_size.values())


def lead_cell(scored: Scored, keep=None) -> dict:
    x = scored.lead(keep)
    return {**cell(x), "routes": scored.routes, "failing": scored.failing}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    described = {m["route"] for m in json.loads((H28 / "mapping.json").read_text())["mapping"].values()}
    pools, units, groups = {}, {}, {}
    out = {"units_check": {}, "q3": {}, "restrict": {}, "keep": {}, "groups_moved": {}, "task3": {}}
    for name, (res, axes, stem, _) in POOLS.items():
        pools[name] = load_pool(res, described)
        units[name] = json.loads((H28 / f"read-{stem}.json").read_text())["primary_units"]
        groups[name] = {"round1": caption_runs(H28 / f"axes-{stem}.json"),
                        "round2": caption_runs(H28 / f"round2/axes-{stem}.json"), "b3": b3_run(axes)}
        out["units_check"][name] = {"recomputed": admitted_units(pools[name]), "stored": units[name],
                                    "equal": admitted_units(pools[name]) == units[name]}

    def scored(name, seeds=None, rnd="round1", mode="restrict", seed=0, draws=DRAWS, groups_of=None, units_of=None):
        routes = [r for r in pools[name] if seeds is None or r["seed"] in seeds]
        g = groups[groups_of or name]
        return Scored(routes, units[units_of or name], g[rnd], g["b3"], seed, draws, mode)

    for name in POOLS:
        full = {rnd: scored(name, rnd=rnd) for rnd in ("round1", "round2")}
        q3 = {"lead": lead_cell(full["round1"]), "round2_lead": lead_cell(full["round2"]),
              "keep_mode_lead": lead_cell(scored(name, mode="keep")),
              "scores": full["round1"].scores(), "shares": full["round1"].shares(), "without_unit": {}, "ratios": {}}
        by_size = floor_by_unit(pools[name], units[name])
        x = full["round1"]
        for keep_name, keep in [("all", units[name])] + [(u, [v for v in units[name] if v != u]) for u in units[name]]:
            f = floor(by_size, units[name], keep)
            rows = [i for i, u in enumerate(units[name]) if u in keep]
            cap = float(np.median(x.caption[:, rows, 0].mean(axis=1)))
            q3["ratios"][keep_name] = {"floor": f, "caption": cap / f, "B3_behaviour": float(x.b3[rows, 0].mean()) / f}
            if keep_name != "all":
                q3["without_unit"][keep_name] = cell(x.lead(keep))
        out["q3"][name] = q3
    for mode in ("restrict", "keep"):
        q1, q2, ladder = {}, {}, {}
        for name in POOLS:
            seeds = POOLS[name][3]
            q1[name] = {}
            for drop in seeds:
                keep = tuple(s for s in seeds if s != drop)
                q1[name][str(drop)] = {}
                for rnd in ("round1", "round2"):
                    c = lead_cell(scored(name, keep, rnd=rnd, mode=mode))
                    c["change"] = c["delta"] - out["q3"][name]["lead" if rnd == "round1" else "round2_lead"]["delta"]
                    q1[name][str(drop)][rnd] = c
        for name in ("P5", "P3"):
            q2[name] = {}
            for s in POOLS[name][3]:
                q2[name][str(s)] = {}
                for rnd in ("round1", "round2"):
                    x = scored(name, (s,), rnd=rnd, mode=mode)
                    q2[name][str(s)][rnd] = {**lead_cell(x), "scores": x.scores()}
        for name in ("P3", "P2"):
            seeds = POOLS[name][3]
            ladder[name] = {"b": lead_cell(scored("P5", seeds, mode=mode, units_of=name)),
                            "c": lead_cell(scored("P5", seeds, mode=mode)),
                            "units_first": lead_cell(scored(name, units_of="P5"))}
        out[mode] = {"q1": q1, "q2": q2, "ladder": ladder}
    for name in ("P3", "P2"):
        restricted = [r for r in pools["P5"] if r["seed"] in POOLS[name][3]]
        out["restrict"]["ladder"][name]["same_routes_as_own_pool"] = (
            {(r["id"], r["failed"]) for r in restricted} == {(r["id"], r["failed"]) for r in pools[name]})
    out["failing_slice_routes"] = {u: {str(s): len(gap_set([r for r in pools["P5"] if r["seed"] == s], u))
                                       for s in POOLS["P5"][3]} for u in units["P5"]}
    out["failing_slice_pairs"] = {u: len({pair(r) for r in pools["P5"] if r["id"] in gap_set(pools["P5"], u)})
                                  for u in units["P5"]}
    for name in POOLS:
        for seeds in [tuple(s for s in POOLS[name][3] if s != d) for d in POOLS[name][3]] + [(s,) for s in POOLS[name][3]]:
            ids = {r["id"] for r in pools[name] if r["seed"] in seeds}
            runs = {**{f"caption run {i + 1}": run for i, run in enumerate(groups[name]["round1"])}, "B3": groups[name]["b3"]}
            moved = [k for k, run in runs.items() if first_ten(run, ids, "restrict") != first_ten(run, ids, "keep")]
            out["groups_moved"][f"{name} seeds {','.join(map(str, seeds))}"] = moved
    for name in ("P5", "P3"):
        rows = {}
        for seed, draws in [(38, 5000)] + [(s, 5000) for s in range(1, 11)]:
            x = scored(name, seed=seed, draws=draws).shares()["by_unit"]["F2D_CustomObstacles"]
            rows[f"seed {seed}, {draws} draws"] = x["interval"]
        out["task3"][name] = rows
    args.output.write_text(json.dumps(out, indent=1) + "\n")


if __name__ == "__main__":
    main()
