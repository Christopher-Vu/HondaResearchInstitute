"""Independent verifier for sensitivity.json. Imports nothing from run.py, score_views or chance.

From the raw manifest, outcomes and axis files it recomputes: unit admission for every A code; every cell's point
scores of all six rows on both pools (Python sets); every cell's floor (the chance.py null-2 random stream, rebuilt
here); and, for the prereg cell and the 14 one-factor cells, every row minus B3_behaviour interval and both m23
drop intervals. Everything must match run.py's output to 1e-9.

    PYTHONPATH=src python results/h21/metric-admission-sensitivity/check.py
"""
from __future__ import annotations

import argparse
import itertools
import json
import re
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
TOL = 1e-9
DRAWS, K = 2000, 10
FLOOR_SIZES = (1, 2, 3, 5, 8, 12, 16, 24, 32, 48, 64, 96, 128)
ROWS = ("m23", "m40", "query-mean", "img-mean-allseq", "B3_behaviour", "B3_infraction")
FILES = {"m23": "m23", "m40": "m40", "query-mean": "query-mean", "img-mean-allseq": "img-mean-allseq",
         "B3_behaviour": "b3_behaviour", "B3_infraction": "b3_infraction"}
NINE = ["F2D_Animals", "F2D_BadParking", "F2D_ConstructionPedestrian", "F2D_ConstructionPermutations",
        "F2D_CustomObstacles", "F2D_FullyBlocked", "F2D_PedestriansOnRoad", "F2D_RightConstruction", "F2D_Wall"]
THRESHOLD = {"A1": 4, "A2": 6, "A3": 8, "A4": 10}
WALL = "F2D_Wall"
SLICE_CELLS = (["A0/W0/J-RA10"] + [f"{a}/W0/J-RA10" for a in ("A1", "A2", "A3", "A4", "A5")]
               + ["A0/W1/J-RA10", "A0/W2/J-RA10"]
               + [f"A0/W0/{m}" for m in ("J-RA5", "J-T5", "J-T10", "D-RA10", "D-RA5", "D-T5", "D-T10")])
SUFFIX = re.compile(r"-s\d+$")


def axis_dir(pool: str, row: str) -> Path:
    if pool == "h27":
        return REPO / "results/h27/axes"
    return REPO / ("results/h21/top10-secondary" if row in ("query-mean", "img-mean-allseq") else "results/h21/h21b/axes")


def read_pool(pool: str) -> dict:
    base = REPO / ("results/h21/h21b" if pool == "h21b" else "results/h27")
    failed = {}
    with open(base / "routes.jsonl") as handle:
        for line in handle:
            rec = json.loads(line)
            if "success" in rec:
                failed[rec["id"]] = not rec["success"]
    routes = [dict(e, failed=failed[e["id"]], pairkey=SUFFIX.sub("", e["pair"]))
              for e in json.loads((base / "manifest.json").read_text()) if e["id"] in failed]
    ids = [r["id"] for r in routes]
    scored = set(ids)
    axes = {}
    for row in ROWS:
        raw = json.loads((axis_dir(pool, row) / f"{FILES[row]}.json").read_text())["axes"]
        kept = []
        for axis in raw:
            members = frozenset(x for x in axis["rollouts"] if x in scored)
            if members not in kept:
                kept.append(members)
            if len(kept) == K:
                break
        axes[row] = kept
    return {"routes": routes, "ids": ids, "axes": axes}


def type_table(routes: list[dict]) -> dict[str, dict]:
    table: dict[str, dict] = {}
    for r in routes:
        slice_route = r["role"] == "pilot_slice"
        for gap in (r["practice_gaps"] if slice_route else r["neighbourhood_of"]):
            t = table.setdefault(gap, {"fs": 0, "ns": 0, "ft": 0, "nt": 0, "fail": set(), "pairs": {}})
            if slice_route:
                t["ns"] += 1
                if r["failed"]:
                    t["fs"] += 1
                    t["fail"].add(r["id"])
                    t["pairs"].setdefault(r["pairkey"], r["id"])
            else:
                t["nt"] += 1
                t["ft"] += r["failed"]
    return table


def admit(table: dict[str, dict]) -> dict[str, list[str]]:
    def ratio(t):
        return t["nt"] > 0 and 2 * t["fs"] * t["nt"] >= 3 * t["ft"] * t["ns"]
    out = {"A0": sorted(g for g, t in table.items() if t["fs"] >= 5 and ratio(t) and g != WALL)}
    for code, need in THRESHOLD.items():
        out[code] = sorted(g for g, t in table.items() if len(t["pairs"]) >= need and ratio(t) and g != WALL)
    out["A5"] = NINE
    return out


def per_metric(best: list[float]) -> dict[str, float]:
    return {"RA10": sum(best) / 10, "RA5": sum(best[:5]) / 5, "T5": best[4], "T10": best[9]}


def set_scores(axes: list[frozenset], unit: frozenset) -> dict[str, float]:
    out = {}
    for sim in ("J", "D"):
        best, running = [], 0.0
        for k in range(K):
            if k < len(axes):
                a = axes[k]
                inter = len(a & unit)
                if sim == "J":
                    union = len(a | unit)
                    value = inter / union if union else 0.0
                else:
                    total = len(a) + len(unit)
                    value = 2 * inter / total if total else 0.0
                running = max(running, value)
            best.append(running)
        out.update({f"{sim}-{h}": v for h, v in per_metric(best).items()})
    return out


def full_weights(table: dict, unit: str, code: str) -> float:
    t = table.get(unit)
    if code == "W0":
        return 1.0
    if t is None:
        return 0.0
    return float(len(t["fail"]) if code == "W1" else len(t["pairs"]))


def weighted_mean(values: list[float], weights: list[float]) -> float:
    total = sum(weights)
    return sum(v * w for v, w in zip(values, weights)) / total if total else 0.0


def floor_curves(table: dict, routes: list[dict], units: list[str]) -> dict[int, dict]:
    """Per size: per unit, per random draw, the best curve b_1..b_10 under J and D (chance.py null 2 stream)."""
    failing = [r["id"] for r in routes if r["failed"]]
    n = len(failing)
    sizes = sorted(set(FLOOR_SIZES) | {n // K})
    position = {rid: i for i, rid in enumerate(failing)}
    members = {u: np.array(sorted(position[x] for x in table.get(u, {"fail": set()})["fail"]), dtype=int)
               for u in units}
    out = {}
    for s in [x for x in sizes if K * x <= n]:
        rng = np.random.default_rng(0)
        curves = {u: {"J": np.zeros((DRAWS, K)), "D": np.zeros((DRAWS, K))} for u in units}
        for d in range(DRAWS):
            label = np.full(n, -1)
            label[rng.permutation(n)[:K * s]] = np.arange(K * s) // s
            for u in units:
                hit = label[members[u]]
                inter = np.bincount(hit[hit >= 0], minlength=K).astype(float)
                size_u = len(members[u])
                jac = inter / (s + size_u - inter)
                dice = 2 * inter / (s + size_u)
                curves[u]["J"][d] = np.maximum.accumulate(jac)
                curves[u]["D"][d] = np.maximum.accumulate(dice)
        out[s] = curves
    return out


def horizon(curve: np.ndarray, h: str) -> np.ndarray:
    return {"RA10": curve.mean(axis=1), "RA5": curve[:, :5].mean(axis=1), "T5": curve[:, 4], "T10": curve[:, 9]}[h]


def cell_floor(curves: dict, table: dict, units: list[str], weighting: str, metric: str) -> tuple[int, float]:
    sim, h = metric.split("-")
    w = np.array([full_weights(table, u, weighting) for u in units])
    means = {}
    for s, by_unit in curves.items():
        stacked = np.stack([horizon(by_unit[u][sim], h) for u in units])
        means[s] = float(((stacked * w[:, None]).sum(axis=0) / w.sum()).mean()) if w.sum() else 0.0
    best = max(means, key=means.get)
    return best, means[best]


def draw_weights(routes: list[dict]) -> np.ndarray:
    pairs = sorted({r["pairkey"] for r in routes})
    rng = np.random.default_rng(0)
    picks = rng.integers(0, len(pairs), size=(DRAWS, len(pairs)))
    counts = np.ones((DRAWS + 1, len(pairs)))
    for d in range(DRAWS):
        counts[d + 1] = np.bincount(picks[d], minlength=len(pairs))
    col = {p: i for i, p in enumerate(pairs)}
    return counts[:, [col[r["pairkey"]] for r in routes]]


def draw_row_scores(data: dict, table: dict, units: list[str], weighting: str, metric: str,
                    weights: np.ndarray) -> dict[str, np.ndarray]:
    ids = data["ids"]
    def mask(members):
        return np.array([i in members for i in ids], dtype=float)
    unit_masks = [mask(table.get(u, {"fail": set()})["fail"]) for u in units]
    rep_masks = [mask(set(table.get(u, {"pairs": {}})["pairs"].values())) for u in units]
    unit_w = {"W0": [np.ones(len(weights)) for _ in units], "W1": [weights @ m for m in unit_masks],
              "W2": [weights @ m for m in rep_masks]}[weighting]
    sim, h = metric.split("-")
    out = {}
    for row in ROWS:
        axis_masks = [mask(a) for a in data["axes"][row]]
        per_unit = []
        for um in unit_masks:
            size_u = weights @ um
            curve = np.zeros((len(weights), K))
            running = np.zeros(len(weights))
            for k in range(K):
                if k < len(axis_masks):
                    inter = weights @ (axis_masks[k] * um)
                    size_a = weights @ axis_masks[k]
                    den = size_a + size_u - inter if sim == "J" else size_a + size_u
                    num = inter if sim == "J" else 2 * inter
                    value = np.where(den > 0, num / np.where(den > 0, den, 1), 0.0)
                    running = np.maximum(running, value)
                curve[:, k] = running
            per_unit.append(horizon(curve, h))
        num = sum(w * s for w, s in zip(unit_w, per_unit))
        den = sum(unit_w)
        out[row] = np.where(den > 0, num / np.where(den > 0, den, 1), 0.0)
    return out


def interval(x: np.ndarray) -> list[float]:
    return [float(np.percentile(x[1:], 2.5)), float(np.percentile(x[1:], 97.5))]


def diff(a: float, b: float) -> float:
    return abs(a - b)


def check(sens: dict) -> dict:
    worst = {"admission": 0, "points": 0.0, "floors": 0.0, "floor_sizes": 0, "rival_intervals": 0.0,
             "drop_intervals": 0.0}
    pools = {p: read_pool(p) for p in ("h21b", "h27")}
    tables = {p: type_table(d["routes"]) for p, d in pools.items()}
    admissions = {p: admit(t) for p, t in tables.items()}
    for p in pools:
        worst["admission"] += sum(admissions[p][c] != sens["pools"][p]["admission"][c] for c in admissions[p])
    curves = {p: floor_curves(tables[p], pools[p]["routes"], sorted(set(itertools.chain(*admissions[p].values()))))
              for p in pools}
    for key, cell in sens["cells"].items():
        admission, weighting, metric = key.split("/")
        for p in pools:
            units = admissions[p][admission]
            if not units:
                worst["admission"] += cell[p] is not None
                continue
            w = [full_weights(tables[p], u, weighting) for u in units]
            for row in ROWS:
                values = [set_scores(pools[p]["axes"][row], frozenset(tables[p].get(u, {"fail": set()})["fail"]))[metric]
                          for u in units]
                worst["points"] = max(worst["points"], diff(weighted_mean(values, w), cell[p]["rows"][row]["score"]))
            size, mean = cell_floor(curves[p], tables[p], units, weighting, metric)
            worst["floor_sizes"] += size != cell[p]["floor"]["best_size"]
            worst["floors"] = max(worst["floors"], diff(mean, cell[p]["floor"]["best_size_mean"]))
    weights = {p: draw_weights(d["routes"]) for p, d in pools.items()}
    for key in SLICE_CELLS:
        admission, weighting, metric = key.split("/")
        cell = sens["cells"][key]
        arrays = {}
        for p in pools:
            units = admissions[p][admission]
            if not units:
                continue
            arrays[p] = draw_row_scores(pools[p], tables[p], units, weighting, metric, weights[p])
            for row in ROWS:
                if row == "B3_behaviour":
                    continue
                mine = interval(arrays[p][row] - arrays[p]["B3_behaviour"])
                stored = cell[p]["rows"][row]["minus_B3_behaviour"]["interval"]
                worst["rival_intervals"] = max(worst["rival_intervals"], *map(diff, mine, stored))
        if len(arrays) == 2:
            a, b = arrays["h21b"], arrays["h27"]
            pairs = [(interval(a["m23"] - b["m23"]), cell["drop"]["m23_score_drop"]["interval"]),
                     (interval((a["m23"] - a["B3_infraction"]) - (b["m23"] - b["B3_infraction"])),
                      cell["drop"]["m23_drop_beyond_B3_infraction"]["interval"])]
            for mine, stored in pairs:
                worst["drop_intervals"] = max(worst["drop_intervals"], *map(diff, mine, stored))
    passed = (worst["admission"] == 0 and worst["floor_sizes"] == 0
              and all(worst[k] < TOL for k in ("points", "floors", "rival_intervals", "drop_intervals")))
    return {"passed": passed, "tolerance": TOL, "worst": worst, "cells_point_checked": len(sens["cells"]),
            "cells_interval_checked": SLICE_CELLS}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--sensitivity", type=Path, default=HERE / "sensitivity.json")
    parser.add_argument("--output", type=Path, default=HERE / "check.json")
    args = parser.parse_args()
    result = check(json.loads(args.sensitivity.read_text()))
    args.output.write_text(json.dumps(result, indent=1) + "\n")
    print(json.dumps(result, indent=1))
    if not result["passed"]:
        raise SystemExit("check.py disagrees with run.py")


if __name__ == "__main__":
    main()
