"""D48 independent recount: plain set arithmetic and a fresh pair bootstrap, sharing no code with run.py or score_views.

Checks, on P5, P3 and P2: (a) every row's point score on all four metrics, both tie orders, against results.json;
(b) the caption-minus-B3-behaviour percentile interval on all four metrics from 2,000 draws of an own pair bootstrap
(seed 4848), whose ends must lie within the locked end's Monte Carlo range over seeds 0-5 plus that range again.

    PYTHONPATH=src /opt/miniconda3/bin/python results/h21/d48-h28-metric-interval/check.py
"""
from __future__ import annotations

import json
import re
from functools import lru_cache
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
F2D, H28 = REPO / "results/savio/f2d-h27", REPO / "results/h28"
POOLS = {"P5": (F2D / "res-s27-31all", F2D / "axes-s27-31all", "s27-31"),
         "P3": (F2D / "res3", REPO / "results/h27/axes3", "s27-29"),
         "P2": (F2D / "res-s30-31", F2D / "axes-s30-31", "s30-31")}
RIVALS = {"B3_behaviour": "b3_behaviour", "B3_infraction": "b3_infraction", "m23": "m23"}
BUDGET = {"top1": 1, "top5": 5, "top10": 10}
DRAWS, SEED = 2000, 4848


def routes(res: Path) -> list[dict]:
    outcome = {}
    for line in (res / "routes.jsonl").read_text().splitlines():
        record = json.loads(line)
        if "success" in record:
            outcome[record["id"]] = not record["success"]
    described = {m["route"] for m in json.loads((H28 / "mapping.json").read_text())["mapping"].values()}
    kept = [{**e, "failed": outcome[e["id"]]} for e in json.loads((res / "manifest.json").read_text()) if e["id"] in outcome]
    return [r for r in kept if not r["failed"] or r["id"] in described]


def caption_runs(path: Path, reverse: bool) -> list[list[set]]:
    out = []
    for run in json.loads(path.read_text())["H25_caption_cluster"]:
        named = sorted(zip(run["names"], run["axes"]), key=lambda t: t[0], reverse=reverse)
        out.append([set(a) for _, a in sorted(named, key=lambda t: -len(t[1]))])
    return out


def rival_runs(path: Path) -> list[list[set]]:
    data = json.loads(path.read_text())
    data = data.get("directive", data)
    return [[set(a["rollouts"] if "rollouts" in a else [e["episode_id"] for e in a["supporting_episodes"]])
             for a in data["axes"]]]


@lru_cache(maxsize=None)
def overlap(group: frozenset, gap: frozenset) -> tuple[np.ndarray, np.ndarray]:
    return np.array(sorted(group & gap), dtype=int), np.array(sorted(group | gap), dtype=int)


def unit_metrics(groups: list[set], gap: set, weight: np.ndarray) -> dict:
    """Weighted Jaccard of each of the first 10 distinct groups with the gap; the four metrics from the running best."""
    distinct = []
    for g in groups:
        if g not in distinct:
            distinct.append(g)
        if len(distinct) == 10:
            break
    best, running = 0.0, []
    for g in distinct + [None] * (10 - len(distinct)):
        if g is not None:
            inter_at, union_at = overlap(frozenset(g), frozenset(gap))
            inter, union = weight[inter_at].sum(), weight[union_at].sum()
            best = max(best, inter / union if union else 0.0)
        running.append(best)
    return {"rank_averaged": float(np.mean(running)), **{m: running[k - 1] for m, k in BUDGET.items()}}


def row_score(runs: list[list[set]], gaps: list[set], weight: np.ndarray, ids: dict) -> dict:
    per_run = []
    for run in runs:
        kept = [{ids[r] for r in g if r in ids} for g in run]
        scores = [unit_metrics(kept, gap, weight) for gap in gaps]
        per_run.append({m: np.mean([s[m] for s in scores]) for m in scores[0]})
    return {m: float(np.median([r[m] for r in per_run])) for m in per_run[0]}


def main() -> None:
    saved = json.loads((HERE / "results.json").read_text())["pools"]
    worst_point, verdicts = 0.0, []
    for name, (res, axes, stem) in POOLS.items():
        pool = routes(res)
        ids = {r["id"]: i for i, r in enumerate(pool)}
        units = json.loads((H28 / f"read-{stem}.json").read_text())["primary_units"]
        gaps = [{ids[r["id"]] for r in pool if r["failed"] and r["role"] == "pilot_slice" and u in r["practice_gaps"]} for u in units]
        rows = {"caption": caption_runs(H28 / f"axes-{stem}.json", False),
                "caption_reversed": caption_runs(H28 / f"axes-{stem}.json", True)}
        rows |= {row: rival_runs(axes / f"{s}.json") for row, s in RIVALS.items()}
        ones = np.ones(len(pool))
        for row, runs in rows.items():
            for metric, value in row_score(runs, gaps, ones, ids).items():
                worst_point = max(worst_point, abs(value - saved[name]["points"][metric][row]))
        pairs = sorted({re.sub(r"-s\d+$", "", r["pair"]) for r in pool})
        rng = np.random.default_rng(SEED)
        diffs = {m: [] for m in ("rank_averaged", *BUDGET)}
        for _ in range(DRAWS):
            counts = dict(zip(pairs, np.bincount(rng.integers(0, len(pairs), len(pairs)), minlength=len(pairs))))
            weight = np.array([counts[re.sub(r"-s\d+$", "", r["pair"])] for r in pool], dtype=float)
            cap, b3 = row_score(rows["caption"], gaps, weight, ids), row_score(rows["B3_behaviour"], gaps, weight, ids)
            for m in diffs:
                diffs[m].append(cap[m] - b3[m])
        for m, values in diffs.items():
            locked = saved[name]["contrasts"]["locked"]["B3_behaviour"][m]
            ends = np.percentile(values, [2.5, 97.5])
            moved = np.abs(ends - locked["percentile"]["interval"])
            allowed = 2 * np.array(locked["monte_carlo"]["range"])
            verdicts.append((name, m, ends.round(4).tolist(), np.round(locked["percentile"]["interval"], 4).tolist(),
                             bool((moved <= allowed).all())))
    print(f"largest point difference {worst_point:.2e} over 3 pools x 6 rows x 4 metrics")
    for v in verdicts:
        print(*v)
    assert worst_point < 1e-12 and all(v[-1] for v in verdicts)
    print("check passed")


if __name__ == "__main__":
    main()
