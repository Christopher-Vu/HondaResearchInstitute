"""D35: does a stored row's rank on H21b predict its rank on the three-seed H27 pool? (protocol.md, committed first:
4631d44b.) Post hoc, descriptive: rank-transfer's 24 rows, its frozen fit code, no tuning, no selection.

    PYTHONPATH=src /opt/miniconda3/bin/python results/h21/h27-three-seed-rank-transfer/run.py

Fits reuse h27x3-axes/ when present. New here: one paired pair bootstrap over every pool, rho per draw, the readings.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import sys
import tempfile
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


rt = load("rank_transfer", REPO / "results/h21/rank-transfer/run.py")
seed_pairs = load("h27_seed_pairs", REPO / "results/h21/h27-seed-pairs/run.py")
from chance import method_free_floor, real_pool  # noqa: E402  (on sys.path through rank_transfer)
from score_views import Model, build_pool, load_model, pair_key, pooled_row, read_axes, unit_sets, units_rule  # noqa: E402

LABEL = "post hoc, descriptive; protocol results/h21/h27-three-seed-rank-transfer/protocol.md (4631d44b)"
POOL2, POOL3 = "results/savio/f2d-h27/pooled", "results/savio/f2d-h27/pooled3"
RES3, AXES2, AXES3 = REPO / "results/savio/f2d-h27/res3", REPO / "results/h27/axes", REPO / "results/h27/axes3"
OUT_AXES = HERE / "h27x3-axes"
STEMS3 = {"m23": "m23", "m40": "m40", "j09": "j09", "B3_behaviour": "b3_behaviour", "B3_infraction": "b3_infraction",
          "query-mean": "query-mean", "img-mean-allseq": "img-mean-allseq"}
CUTS = {"drop29": (27, 28), "s27": (27,), "s28": (28,), "s29": (29,)}
CUT_ROUTES = {"s27": 199, "s28": 194, "s29": 196}
H27_POOLS = ("two", "three", *CUTS)
SCORES = rt.SCORES  # ("variants", "floor_ratio")
DRAWS, SEED, TOL = rt.DRAWS, rt.SEED, 1e-9
STORED_RHO = {"variants": 0.2073170928342564, "floor_ratio": 0.7771254804280341}


# ---------- arithmetic (tested in tests/test_h27_three_seed_rank_transfer.py) ----------

def rho_draws(before: np.ndarray, after: np.ndarray) -> np.ndarray:
    """(draws, 2) Spearman and Kendall per draw between rows' scores; inputs are (draws, rows); nan if constant."""
    return np.array([rt.rank_correlations(x, y) for x, y in zip(before, after)])


def summarise(values: np.ndarray) -> dict:
    """Draw 0 is the point; the interval is over draws 1.. that have a value."""
    boot = values[1:]
    ok = boot[~np.isnan(boot)]
    return {"point": float(values[0]), "interval": rt.percentile_interval(ok) if len(ok) else None,
            "draws_used": int(len(ok)), "draws_undefined": int(len(boot) - len(ok))}


def label(interval: list[float] | None) -> str:
    if interval is None:
        return "no value"
    low, high = interval
    return "above" if low > 0 else "below" if high < 0 else "includes"


def reading(labels: dict[str, str]) -> str:
    """rank-transfer's rule on two scores' labels."""
    if set(labels.values()) == {"above"}:
        return "H21b rank predicts H27 rank"
    if set(labels.values()) == {"includes"}:
        return "not shown to predict"
    return "no conclusion"


def difference(a: np.ndarray, b: np.ndarray) -> dict:
    """Paired rho difference a - b over the same draws; a draw without a value on either side is left out."""
    out = summarise(a - b)
    lab = label(out["interval"])
    out["label"] = {"above": "higher", "below": "lower", "includes": "not shown to differ"}.get(lab, lab)
    return out


# ---------- fits ----------

def fit_pool(pool: str, out: Path) -> dict:
    """rank-transfer's fit_row and route-L8 call, unchanged, pointed at `pool` and writing into `out`."""
    out.mkdir(exist_ok=True)
    rt.H27_POOL, rt.OUT_AXES = pool, out
    route_l8 = out / "route-L8.json"
    if not route_l8.exists():
        rt.run([f"{rt.D}/cache_methods.py", f"{pool}/cache.npz", "--method", "m03", "--summary", "route", "--layer",
                "8", "--name", "route-L8", "--output", str(route_l8)], rt.FIT_LIMIT_S)
    log_path = out / "fits.json"
    log = json.loads(log_path.read_text()) if log_path.exists() else {}
    for row, (_, _, _, argv, order) in rt.SEARCHED.items():
        if argv is not None:
            rt.fit_row(row, argv, order, route_l8, log)
            log_path.write_text(json.dumps(log, indent=1) + "\n")
            print(pool, row, log[row].get("seconds", log[row].get("reason")), flush=True)
    return log


def same_axes(a: Path, b: Path) -> bool:
    return read_axes(a) == read_axes(b)


def fit_gates() -> tuple[dict, dict]:
    """Gate 2 (frozen code reproduces rank-transfer's two-seed axes) and the three-seed fits with gate 3's route-L8."""
    fitted = [r for r, spec in rt.SEARCHED.items() if spec[3] is not None]
    with tempfile.TemporaryDirectory() as tmp:
        log2 = fit_pool(POOL2, Path(tmp))
        two = {r: log2[r]["status"] == "fitted"
               and same_axes(Path(tmp) / f"{r}.json", REPO / "results/h21/rank-transfer/h27-axes" / f"{r}.json")
               for r in fitted}
        two["route-L8"] = same_axes(Path(tmp) / "route-L8.json", AXES2 / "route-L8.json")
    if not all(two.values()):
        raise SystemExit(f"gate 2 failed: two-seed refit differs from rank-transfer/h27-axes: {two}")
    log3 = fit_pool(POOL3, OUT_AXES)
    route_l8 = same_axes(OUT_AXES / "route-L8.json", AXES3 / "route-L8.json")
    if not route_l8:
        raise SystemExit("gate 3 failed: route-L8 on pooled3 differs from results/h27/axes3/route-L8.json")
    return {"two_seed_refit_equals_rank_transfer": two, "route_l8_three_seed_equals_axes3": route_l8}, log3


# ---------- pools and scores ----------

def pools() -> dict[str, Model]:
    """Each pool keyed by its own name, which pooled_row uses to find its weights."""
    h21b = load_model("h21b", rt.H21B / "manifest.json", rt.H21B / "routes.jsonl", None)
    two = load_model("two", rt.H27 / "manifest.json", rt.H27 / "routes.jsonl", None)
    three = load_model("three", RES3 / "manifest.json", RES3 / "routes.jsonl", None)
    cuts = {name: Model(name, [r for r in three.routes if seed_pairs.seed_of(r) in seeds])
            for name, seeds in CUTS.items()}
    return {"h21b": h21b, "two": two, "three": three, **cuts}


def axes_paths(rows: list[str]) -> dict[str, dict[str, Path]]:
    h21b = {**{r: REPO / rt.SEARCHED[r][0] for r in rows if r in rt.SEARCHED},
            **{r: REPO / p for r, (p, _) in rt.ADDED.items()}}
    two = {**{r: (AXES2 if r in rt.RECORDED_H27 else rt.HERE / "h27-axes") / f"{r}.json"
              for r in rows if r in rt.SEARCHED},
           **{r: REPO / p for r, (_, p) in rt.ADDED.items()}}
    three = {r: AXES3 / f"{STEMS3[r]}.json" if r in STEMS3 else OUT_AXES / f"{r}.json" for r in rows}
    return {"h21b": h21b, "two": two, **{name: three for name in ("three", *CUTS)}}


def score_pool(pool, name: str, model: Model, paths: dict[str, Path]) -> dict:
    """Per row, per draw: the VARIANTS.md score and the rank-averaged primary mean; point floor and ratios."""
    primary = unit_sets(units_rule(model)["admitted"], [])["primary"]
    draws, cells = {"variants": {}, "floor_ratio": {}}, {}
    floor = (method_free_floor(real_pool(model, primary)["failing_gaps"], DRAWS, SEED)["best_size_mean"]
             if primary else None)
    for row, path in paths.items():
        named = pooled_row(pool, {name: path}, {name: rt.NAMED})
        draws["variants"][row] = named["top10"]
        cells[row] = {"variants": float(named["top10"][0])}
        if primary:
            prim = pooled_row(pool, {name: path}, {name: primary})
            draws["floor_ratio"][row] = prim["rank_averaged"]
            cells[row].update({"floor_ratio": float(prim["rank_averaged"][0]) / floor,
                               "rank_averaged_primary": float(prim["rank_averaged"][0]),
                               "top10_primary": float(prim["top10"][0])})
    counts = units_rule(model)["counts"]
    return {"routes": len(model.routes), "failing": int(sum(r["failed"] for r in model.routes)),
            "pairs": len({pair_key(r) for r in model.routes}), "primary_units": primary,
            "named_failing": {u: counts.get(u, {}).get("fail_slice", 0) for u in rt.NAMED},
            "floor": floor, "rows": cells, "_draws": draws}


def matrix(scored: dict, score: str, rows: list[str]) -> np.ndarray | None:
    by_row = scored["_draws"][score]
    return np.stack([by_row[r] for r in rows], axis=1) if by_row else None


# ---------- gates ----------

def close(a: float, b: float) -> bool:
    return abs(a - b) < TOL


def gate_two_seed(scored: dict, rows: list[str]) -> dict:
    stored = json.loads((rt.HERE / "rank-transfer.json").read_text())
    values = {f"{pool}:{row}:{s}": close(scored[pool]["rows"][row][s], stored[key]["rows"][row][s])
              for pool, key in (("h21b", "h21b"), ("two", "h27")) for row in rows for s in SCORES}
    floors = {pool: close(scored[pool]["floor"], stored[key]["floor"]) for pool, key in (("h21b", "h21b"), ("two", "h27"))}
    rho, row_boot = {}, {}
    for s in SCORES:
        x, y = (np.array([scored[p]["rows"][r][s] for r in rows]) for p in ("h21b", "two"))
        rho[s] = close(rt.rank_correlations(x, y)[0], STORED_RHO[s])
        mine = rt.method_bootstrap(x, y, DRAWS, SEED)["spearman_interval"]
        row_boot[s] = all(map(close, mine, stored["statistics"][s]["all"]["spearman_interval"]))
    gate = {"rho": rho, "values": all(values.values()), "floors": floors, "row_bootstrap_interval": row_boot}
    if not (all(rho.values()) and gate["values"] and all(floors.values()) and all(row_boot.values())):
        raise SystemExit(f"gate 1 failed: {gate}, values off: {[k for k, ok in values.items() if not ok]}")
    return gate


def gate_three_seed(scored: dict) -> dict:
    read3 = json.loads((rt.H27 / "read3.json").read_text())
    three = scored["three"]
    rows = {f"{row}:{m}": close(three["rows"][row][f"{m}_primary"], cell[m])
            for row, cell in read3["scores"]["rows"].items() for m in ("rank_averaged", "top10")}
    gate = {"routes": three["routes"] == read3["routes"], "failing": three["failing"] == read3["failing"],
            "primary_units": three["primary_units"] == read3["primary_units"],
            "floor": close(three["floor"], read3["floor"]["best_size_mean"]), "stored_rows": all(rows.values())}
    if not all(gate.values()):
        raise SystemExit(f"gate 3 failed: {gate}, rows off: {[k for k, ok in rows.items() if not ok]}")
    return gate


def gate_cuts(models: dict[str, Model], pool) -> dict:
    outcomes = {name: sorted((r["id"], r["failed"]) for r in models[name].routes) for name in ("two", "drop29")}
    gate = {"drop29_equals_two_seed": outcomes["two"] == outcomes["drop29"],
            **{f"{c}_routes": len(models[c].routes) == n for c, n in CUT_ROUTES.items()},
            "pairs_union_equals_h21b": pool.n_pairs == len({pair_key(r) for r in models["h21b"].routes}) == 100}
    if not all(gate.values()):
        raise SystemExit(f"gate 4 failed: {gate}")
    return gate


# ---------- statistics ----------

def statistics(scored: dict, rows: list[str]) -> tuple[dict, dict]:
    """Per H27 pool and score: rho and tau with pair-bootstrap intervals, labels and the pool's reading. Also the
    per-draw rho, for the paired differences."""
    stats_out, rho = {}, {}
    for pool in H27_POOLS:
        cell, labels = {}, {}
        for s in SCORES:
            before, after = matrix(scored["h21b"], s, rows), matrix(scored[pool], s, rows)
            if after is None:
                labels[s] = "no value"
                cell[s] = None
                continue
            per_draw = rho_draws(before, after)
            rho[(pool, s)] = per_draw[:, 0]
            cell[s] = {"spearman": summarise(per_draw[:, 0]), "kendall": summarise(per_draw[:, 1])}
            labels[s] = cell[s]["label"] = label(cell[s]["spearman"]["interval"])
        stats_out[pool] = {**cell, "labels": labels, "reading": reading(labels)}
    return stats_out, rho


def differences(rho: dict) -> dict:
    pairs = {"three_minus_two": ("three", "two"), "drop29_minus_two": ("drop29", "two"),
             "three_minus_drop29": ("three", "drop29")}
    return {name: {s: difference(rho[(a, s)], rho[(b, s)]) for s in SCORES if (a, s) in rho and (b, s) in rho}
            for name, (a, b) in pairs.items()}


def readings(stats_out: dict, diffs: dict) -> dict:
    r1 = stats_out["three"]["reading"]
    singles = {c: stats_out[c]["reading"] for c in ("s27", "s28", "s29")}
    return {"R1_three_seed": r1,
            "R2_drop29": {"reading": stats_out["drop29"]["reading"],
                          "label": "R1 holds without seed 29" if stats_out["drop29"]["reading"] == r1
                          else "R1 changes without seed 29"},
            "R2_single_seeds": {"readings": singles,
                                "label": "seeds agree" if len(set(singles.values())) == 1 else "seeds disagree"},
            "R3_three_minus_two": {s: d["label"] for s, d in diffs["three_minus_two"].items()},
            "two_seed_pair_bootstrap": stats_out["two"]["reading"],
            "findings_line": r1 != "no conclusion"}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--output", type=Path, default=HERE / "results.json")
    args = parser.parse_args()
    fit_gate, fits = fit_gates()
    dropped = sorted(r for r, f in fits.items() if f["status"] == "dropped")
    all_rows = list(rt.SEARCHED) + list(rt.ADDED)
    rows = [r for r in all_rows if r not in dropped]
    models = pools()
    pool = build_pool(models, DRAWS, SEED)
    cut_gate = gate_cuts(models, pool)
    paths = axes_paths(all_rows)
    scored = {name: score_pool(pool, name, model, paths[name]) for name, model in models.items()}
    gates = {"1_two_seed": gate_two_seed(scored, all_rows), "2_3_fits": fit_gate,
             "3_three_seed": gate_three_seed(scored), "4_cuts": cut_gate}
    stats_out, rho = statistics(scored, rows)
    diffs = differences(rho)
    point = {s: [np.array([scored[p]["rows"][r][s] for r in rows]) for p in ("h21b", "three")] for s in SCORES}
    row_boot = {s: rt.method_bootstrap(*point[s], DRAWS, SEED) for s in SCORES}
    for cell in scored.values():
        cell.pop("_draws")
    out = {"label": LABEL, "draws": DRAWS, "seed": SEED, "rows": rows, "dropped_at_fit": dropped, "fits": fits,
           "gates": gates, "pools": scored, "statistics": stats_out, "differences": diffs,
           "descriptive_three_seed_row_bootstrap": row_boot, "readings": readings(stats_out, diffs)}
    args.output.write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out["readings"], indent=1))


if __name__ == "__main__":
    main()
