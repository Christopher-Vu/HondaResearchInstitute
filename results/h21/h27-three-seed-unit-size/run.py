"""D36: m23 against B3-behaviour and B3-infraction, split by unit and by axis size, on three-seed H27 and H21b
(protocol.md, committed first: 05ab021b). Post hoc, descriptive: stored axes only; nothing is refit or chosen.

    PYTHONPATH=src /opt/miniconda3/bin/python results/h21/h27-three-seed-unit-size/run.py > .../run.log

Scoring, draws and units are score_views' (imported); pooling and origin are small-axis-displacement's (imported).
New here: crediting each rank's running best to the axis that supplies it, and the labels.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]


def load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


displacement = load("small_axis_displacement", REPO / "results/h21/small-axis-displacement/run.py")
sv = displacement.score_views

LABEL = "post hoc, descriptive; protocol results/h21/h27-three-seed-unit-size/protocol.md (05ab021b)"
POOLS = {"h27x3": (REPO / "results/savio/f2d-h27/res3", REPO / "results/h27/axes3"),
         "h21b": (REPO / "results/h21/h21b", REPO / "results/h21/h21b/axes")}
ROWS = {"m23": "m23", "B3_behaviour": "b3_behaviour", "B3_infraction": "b3_infraction"}
RIVALS = ("B3_behaviour", "B3_infraction")
METRICS = ("rank_averaged", "top10")
DECISION = "rank_averaged"
PEDESTRIANS = "F2D_PedestriansOnRoad"
SMALL, WIDE = 5, 10          # the task's size cut, and D27's (descriptive)
M15_SMALL = "m15-source small"
DRAWS, SEED = 2000, 0
TOL, IDENTITY = 1e-9, 1e-12
D27 = REPO / "results/h21/h27-three-seed-robust/results.json"
TOP10 = REPO / "results/h21/top10-secondary/top10.json"


# ---------- per-axis supply (tested) ----------

def running(jac: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """jac (axes, units, draws). For ranks k = 1..10: the earliest axis reaching the running best, and that best.
    Ranks past the last axis repeat it, as score_views.run_unit_scores pads."""
    n = len(jac)
    who = np.stack([jac[:min(k, n - 1) + 1].argmax(axis=0) for k in range(sv.AXIS_BUDGET)])
    return who, np.take_along_axis(jac, who, axis=0)


def supply(jac: np.ndarray) -> dict[str, np.ndarray]:
    """Per metric, (axes, units, draws): each axis's credited part of each unit's best-match score."""
    who, best = running(jac)
    credited = (who[:, None] == np.arange(len(jac))[None, :, None, None]) * best[:, None]
    return {"rank_averaged": credited.mean(axis=0), "top10": credited[-1]}


def share_label(part: str, totals: dict[str, float]) -> str:
    """majority: share >= 0.5 and above every other part; largest: above every other part; minor otherwise."""
    whole = sum(totals.values())
    shares = {k: v / whole for k, v in totals.items()}
    if not all(shares[part] > v for k, v in shares.items() if k != part):
        return "minor"
    return "majority" if shares[part] >= 0.5 else "largest"


def compare(three: str, h21b: str, same_sign: bool = True) -> str:
    if not same_sign:
        return "no reading"
    return "agrees" if three == h21b else "differs"


def answer(comparisons: dict[str, str]) -> str:
    if all(c == "agrees" for c in comparisons.values()):
        return "as on H21b"
    if "no reading" in comparisons.values():
        return "no reading"
    return "differs: " + ", ".join(k for k, c in comparisons.items() if c == "differs")


# ---------- scoring a pool ----------

def summary(values: np.ndarray) -> dict:
    return {"point": float(values[0]), "interval": [float(np.percentile(values[1:], 2.5)),
                                                    float(np.percentile(values[1:], 97.5))]}


def row_supply(model, weights: np.ndarray, path: Path, units: list[str]) -> dict:
    """The row's distinct axes as scored, their raw position in the file, and the supply, checked on every draw
    against the scorer's per-unit scores and row score."""
    index = {r: i for i, r in enumerate(model.ids)}
    (run,) = sv.read_axes(path)
    restricted = [frozenset(r for r in axis if r in index) for axis in run]
    axes = sv.first_distinct(restricted)
    gaps = sv.membership([model.failing_slice(u) for u in units], index)
    jac = sv.weighted_jaccard(sv.membership(axes, index), gaps, weights)
    credited = supply(jac)
    scorer = sv.run_unit_scores(sv.membership(axes, index), gaps, weights)
    rows = sv.model_row_scores(model, weights, [run], units)
    for m in METRICS:
        assert np.abs(credited[m].sum(axis=0) - scorer[m]).max() < IDENTITY, (path, m, "unit identity")
        assert np.abs(credited[m].sum(axis=0).mean(axis=0) - rows[m]["score"]).max() < IDENTITY, (path, m)
    return {"axes": axes, "raw_position": [restricted.index(a) for a in axes], "sizes": np.array(list(map(len, axes))),
            "jaccard": jac, "supply": credited, "scorer": {m: rows[m]["score"] for m in METRICS}}


def m23_origins(axes_dir: Path, m23: dict) -> tuple[list[dict], bool]:
    """Gate 4 (re-pooling m15-source and route-L8 gives m23's stored axes) and each scored m23 axis's origin."""
    sources = {"m15-source": displacement.read_source(axes_dir / "m15-source.json"),
               "route-L8": displacement.read_source(axes_dir / "route-L8.json")}
    stored = displacement.raw_axes(axes_dir / "m23.json")
    kept, _ = displacement.pool(list(sources.items()))
    reproduced = [k["axis"] for k in kept] == stored
    origins = [displacement.origin_of(stored[i], sources) for i in m23["raw_position"]]
    return origins, reproduced and all(o["origin"] != "neither" for o in origins)


def classes(origins: list[dict], sizes: np.ndarray) -> list[str]:
    """A's four classes of m23 axes: source (m15-source or both) by size (small: at most SMALL routes)."""
    return [("m15-source" if o["origin"] in ("m15-source", "both") else "route-L8")
            + (" small" if s <= SMALL else " larger") for o, s in zip(origins, sizes)]


def unit_table(row: dict, units: list[str], origins: list[dict] | None) -> dict:
    """Measurement 1 at the point: each unit's score, share, main supplier and top-10 axis, and every supply."""
    who, _ = running(row["jaccard"])
    ra, top = row["supply"]["rank_averaged"][:, :, 0], row["supply"]["top10"][:, :, 0]
    totals = ra.sum(axis=0)

    def describe(j: int, u: int) -> dict:
        cell = {"rank": j + 1, "size": int(row["sizes"][j]), "jaccard": float(row["jaccard"][j, u, 0]),
                "ranks_supplied": [k + 1 for k in range(sv.AXIS_BUDGET) if who[k, u, 0] == j],
                "supply_rank_averaged": float(ra[j, u]), "supply_top10": float(top[j, u])}
        if origins is not None:
            cell.update(origins[j])
        return cell

    out = {}
    for u, unit in enumerate(units):
        main = int(ra[:, u].argmax())
        out[unit] = {"rank_averaged": float(totals[u]), "top10": float(top[:, u].sum()),
                     "contribution": float(totals[u]) / len(units), "share_of_row": float(totals[u] / totals.sum()),
                     "main_supplier": describe(main, u), "top10_axis": describe(int(who[-1, u, 0]), u),
                     "suppliers": [describe(j, u) for j in sorted(set(who[:, u, 0].tolist()))]}
    return out


def by_size(supplied: np.ndarray, sizes: np.ndarray, cut: int, n_units: int) -> np.ndarray:
    """(units, draws) supply from axes of at most `cut` routes, per unit, in row-score units."""
    return supplied[sizes <= cut].sum(axis=0) / n_units


def gap(rows: dict, rival: str, metric: str, n_units: int, units: list[str]) -> dict:
    """Measurements 2 and 3 for m23 minus one rival."""
    a, b = rows["m23"], rows[rival]
    per_unit = (a["supply"][metric].sum(axis=0) - b["supply"][metric].sum(axis=0)) / n_units
    total = per_unit.sum(axis=0)
    assert np.abs(total - (a["scorer"][metric] - b["scorer"][metric])).max() < IDENTITY, (rival, metric, "unit split")
    out = {"delta": summary(total),
           "units": {u: {**summary(per_unit[i]), "share": float(per_unit[i, 0] / total[0])} for i, u in enumerate(units)},
           "size": {}}
    for cut in (SMALL, WIDE):
        small_units = (by_size(a["supply"][metric], a["sizes"], cut, n_units)
                       - by_size(b["supply"][metric], b["sizes"], cut, n_units))
        small = small_units.sum(axis=0)
        large = (a["supply"][metric][a["sizes"] > cut].sum(axis=(0, 1))
                 - b["supply"][metric][b["sizes"] > cut].sum(axis=(0, 1))) / n_units
        assert np.abs(small + large - total).max() < IDENTITY, (rival, metric, cut, "size split")
        out["size"][f"le{cut}"] = {"small": summary(small), "large": summary(total - small),
                                   "small_share": float(small[0] / total[0]),
                                   "small_by_unit": {u: summary(small_units[i]) for i, u in enumerate(units)}}
    return out


def leave_out(row: dict, drop: list[int], m23_scores: dict, rival_scores: dict) -> dict:
    """Measurement 5: m23 without the given axes (order kept, a missing rank repeats the last value)."""
    keep = [j for j in range(len(row["axes"])) if j not in drop]
    credited = supply(row["jaccard"][keep])
    out = {"dropped_ranks": [j + 1 for j in drop]}
    for m in METRICS:
        score = credited[m].sum(axis=0).mean(axis=0)
        out[m] = {"score": summary(score), "change_in_m23_and_in_each_delta": summary(score - m23_scores[m]),
                  "delta_without": {x: summary(score - rival_scores[x][m]) for x in rival_scores}}
    return out


def score_pool(name: str) -> dict:
    res, axes_dir = POOLS[name]
    model = sv.load_model(name, res / "manifest.json", res / "routes.jsonl", None)
    units = sv.unit_sets(sv.units_rule(model)["admitted"], [])["primary"]
    weights = sv.build_pool({name: model}, DRAWS, SEED).weights[name]
    rows = {row: row_supply(model, weights, axes_dir / f"{stem}.json", units) for row, stem in ROWS.items()}
    origins, provenance = m23_origins(axes_dir, rows["m23"])
    n = len(units)
    scores = {row: {m: r["supply"][m].sum(axis=(0, 1)) / n for m in METRICS} for row, r in rows.items()}
    m23 = rows["m23"]
    cls = np.array(classes(origins, m23["sizes"]))
    ped = units.index(PEDESTRIANS)
    m15_small = [j for j, c in enumerate(cls) if c == M15_SMALL]
    out = {"routes": len(model.ids), "failing": int(sum(r["failed"] for r in model.routes)),
           "pairs": sorted({sv.pair_key(r) for r in model.routes}), "units": units, "provenance_reproduced": provenance,
           "rows": {}, "gaps": {}, "m23_carriers": {}}
    for row, r in rows.items():
        axes_meta = [{"rank": j + 1, "size": int(s), **(origins[j] if row == "m23" else {})}
                     for j, s in enumerate(r["sizes"])]
        cell = {"axes": axes_meta, "units": unit_table(r, units, origins if row == "m23" else None)}
        for m in METRICS:
            cell[m] = {"score": summary(scores[row][m])}
            for cut in (SMALL, WIDE):
                small = by_size(r["supply"][m], r["sizes"], cut, n).sum(axis=0)
                cell[m][f"small_le{cut}"] = {**summary(small), "share_of_row": float(small[0] / scores[row][m][0])}
        out["rows"][row] = cell
    for m in METRICS:
        out["gaps"][m] = {x: gap(rows, x, m, n, units) for x in RIVALS}
        ped_supply = m23["supply"][m][:, ped]
        by_class = {c: ped_supply[cls == c].sum(axis=0) for c in
                    ("m15-source small", "m15-source larger", "route-L8 small", "route-L8 larger")}
        m15_row = m23["supply"][m][m15_small].sum(axis=(0, 1)) / n
        row_by_class = {c: m23["supply"][m][cls == c].sum(axis=(0, 1)) / n for c in by_class}
        out["m23_carriers"][m] = {
            "pedestrians_by_class": {c: summary(v) for c, v in by_class.items()},
            "pedestrians_m15_small_share": float(by_class[M15_SMALL][0] / ped_supply.sum(axis=0)[0]),
            "row_m15_small": {**summary(m15_row), "share_of_row": float(m15_row[0] / scores["m23"][m][0])},
            "row_by_class": {c: {**summary(v), "share_of_row": float(v[0] / scores["m23"][m][0])}
                             for c, v in row_by_class.items()}}
    out["leave_out_m15_small"] = leave_out(m23, m15_small, scores["m23"], {x: scores[x] for x in RIVALS})
    out["_scores"] = scores
    return out


# ---------- gate ----------

def close(a: float, b: float) -> bool:
    return abs(a - b) < TOL


def check_pool(pool: dict, rows_rec: dict, units_rec: dict, pairs_rec: list, units: list[str]) -> dict:
    """Rows' scores, per-unit scores and the three contrasts (delta and interval, both metrics) against a record."""
    scores = pool["_scores"]
    checks = {"units": pool["units"] == units}
    for row in ROWS:
        for m in METRICS:
            checks[f"{row}:{m}"] = close(scores[row][m][0], rows_rec[row][m]["score"])
            for unit in pool["units"]:
                checks[f"{row}:{m}:{unit}"] = close(pool["rows"][row]["units"][unit][m], units_rec[row]["units"][unit][m])
    found = {(p["a"], p["b"]) for p in pairs_rec if p["a"] in ROWS and p["b"] in ROWS}
    checks["three_contrasts_recorded"] = found == {("m23", "B3_behaviour"), ("m23", "B3_infraction"),
                                                   ("B3_behaviour", "B3_infraction")}
    for p in pairs_rec:
        if p["a"] in ROWS and p["b"] in ROWS:
            for m in METRICS:
                got = sv.contrast(scores[p["a"]][m], scores[p["b"]][m])
                checks[f"{p['a']}-{p['b']}:{m}"] = (close(got["delta"], p[m]["delta"])
                                                     and all(map(close, got["interval"], p[m]["interval"])))
    return checks


def gate(pools: dict) -> dict:
    d27 = json.loads(D27.read_text())
    top10 = json.loads(TOP10.read_text())["h21b"]
    three = d27["B"]["three_seed"]
    out = {"three_seed_reproduces_d27": check_pool(pools["h27x3"], three["rows"], d27["C"]["pools"]["h27x3"]["rows"],
                                                   three["pairs"], three["units"]),
           "h21b_reproduces_record": check_pool(pools["h21b"], top10["rows"], d27["C"]["pools"]["h21b"]["rows"],
                                                top10["pairs"], top10["units"]),
           "provenance": {p: pools[p]["provenance_reproduced"] for p in pools},
           "pairs": {"equal": pools["h27x3"]["pairs"] == pools["h21b"]["pairs"],
                     "count_100": all(len(pools[p]["pairs"]) == 100 for p in pools)}}
    failed = [f"{k}:{c}" for k, v in out.items() for c, ok in v.items() if not ok]
    if failed:
        raise SystemExit(f"gate failed, nothing written: {failed[:10]}")
    return {k: {"checks": len(v), "passed": all(v.values())} for k, v in out.items()}


# ---------- readings ----------

def pool_labels(pool: dict, metric: str) -> dict:
    units = pool["rows"]["m23"]["units"]
    gaps = pool["gaps"][metric]
    return {"U_score": share_label(PEDESTRIANS, {u: c[metric] for u, c in units.items()}),
            **{f"U_gap({x})": share_label(PEDESTRIANS, {u: c["point"] for u, c in gaps[x]["units"].items()})
               for x in RIVALS},
            "A": share_label(M15_SMALL, {c: v["point"] for c, v in
                                         pool["m23_carriers"][metric]["pedestrians_by_class"].items()}),
            **{f"S({x})": "small carries" if gaps[x]["size"][f"le{SMALL}"]["small_share"] >= 0.5
               else "small does not carry" for x in RIVALS},
            "gap_sign": {x: float(np.sign(gaps[x]["delta"]["point"])) for x in RIVALS}}


def readings(pools: dict) -> dict:
    out = {}
    for m in METRICS:
        labels = {p: pool_labels(pools[p], m) for p in pools}
        three, h21b = labels["h27x3"], labels["h21b"]
        same = {x: three["gap_sign"][x] == h21b["gap_sign"][x] for x in RIVALS}
        comparison = {"U_score": compare(three["U_score"], h21b["U_score"]), "A": compare(three["A"], h21b["A"])}
        for x in RIVALS:
            for item in (f"U_gap({x})", f"S({x})"):
                comparison[item] = compare(three[item], h21b[item], same[x])
        core = {k: comparison[k] for k in ("U_score", "U_gap(B3_behaviour)", "A")}
        out[m] = {"labels": labels, "comparison": comparison, "answer_q4": answer(core),
                  "answer_q3": comparison["S(B3_behaviour)"]}
    items = ("U_score", "U_gap(B3_behaviour)", "A", "S(B3_behaviour)")
    out["findings_line_warranted"] = all(out[DECISION]["comparison"][k] in ("agrees", "differs") for k in items)
    out["top10_differs_from_rank_averaged"] = {
        "comparison": [k for k in out[DECISION]["comparison"]
                       if out["top10"]["comparison"][k] != out[DECISION]["comparison"][k]],
        "labels": {p: [k for k in out[DECISION]["labels"][p] if k != "gap_sign"
                       and out["top10"]["labels"][p][k] != out[DECISION]["labels"][p][k]] for p in POOLS}}
    return out


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--output", type=Path, default=HERE / "results.json")
    args = parser.parse_args()
    pools = {name: score_pool(name) for name in POOLS}
    gates = gate(pools)
    print("gate", json.dumps(gates), flush=True)
    for p in pools.values():
        p.pop("_scores")
        p["pairs"] = len(p["pairs"])
    read = readings(pools)
    for m in METRICS:
        print(m, json.dumps(read[m]["labels"]), json.dumps(read[m]["comparison"]), read[m]["answer_q4"], flush=True)
    print("findings line warranted:", read["findings_line_warranted"])
    out = {"label": LABEL, "draws": DRAWS, "seed": SEED, "size_cuts": {"small": SMALL, "wide": WIDE},
           "decision_metric": DECISION, "gate": gates, "pools": pools, "readings": read}
    args.output.write_text(json.dumps(out, indent=1) + "\n")


if __name__ == "__main__":
    main()
