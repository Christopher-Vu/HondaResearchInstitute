"""Route, pair or scenario as the bootstrap resampling unit on H21b and H27 (protocol.md, committed first).
Post hoc, exploratory, descriptive: rescores of stored axes, nothing is refit.

    export OMP_NUM_THREADS=3 MKL_NUM_THREADS=3 OPENBLAS_NUM_THREADS=3 VECLIB_MAXIMUM_THREADS=3
    PYTHONPATH=src /opt/miniconda3/bin/python results/h21/resample-key/run.py
"""
from __future__ import annotations

import argparse
import csv
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
for folder in ("rescore-final", "chance-floor"):
    sys.path.insert(0, str(REPO / "results/h21" / folder))
from chance import method_free_floor, real_pool  # noqa: E402
from score_views import Model, Pool, build_pool, contrast, load_model, pair_key, pooled_row, unit_sets, units_rule  # noqa: E402

_spec = importlib.util.spec_from_file_location("floor_ratio_ci_run", REPO / "results/h21/floor-ratio-ci/run.py")
floor_ratio_ci = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(floor_ratio_ci)
summary = floor_ratio_ci.summary

LABEL = "post hoc, exploratory, descriptive; protocol results/h21/resample-key/protocol.md"
DRAWS, SEED, FLOOR_DRAWS = 2000, 0, 2000
TOL = 1e-9
MARGIN = 0.025
KEYS = ("route", "pair", "scenario")
ROWS = {"m23": "m23", "m40": "m40", "j09": "j09", "B3_behaviour": "b3_behaviour", "B3_infraction": "b3_infraction"}
POOLS = {"h21b": {"res": REPO / "results/h21/h21b", "axes": REPO / "results/h21/h21b/axes"},
         "h27": {"res": REPO / "results/h27", "axes": REPO / "results/h27/axes"}}
CONTRASTS = [("m23", "B3_behaviour"), ("m23", "B3_infraction"), ("m40", "B3_behaviour"), ("m40", "B3_infraction"),
             ("j09", "B3_behaviour"), ("j09", "B3_infraction"), ("B3_infraction", "B3_behaviour")]
DECISION_CONTRASTS = {("h21b", "m23", "B3_behaviour"): "D1", ("h21b", "m23", "B3_infraction"): "D2",
                      ("h27", "m23", "B3_behaviour"): "D3", ("h27", "m23", "B3_infraction"): "D4"}
DECISION_RATIOS = {(pool, row): f"D{first + i}" for pool, first in (("h21b", 6), ("h27", 11))
                   for i, row in enumerate(ROWS)}


def slice_scenarios(model: Model) -> dict[str, str]:
    """Each pair's scenario: the `scenario` field of its slice routes, which must be one non-null value."""
    seen: dict[str, set] = {}
    for r in model.routes:
        if r["role"] == "pilot_slice":
            seen.setdefault(pair_key(r), set()).add(r["scenario"])
    pairs = {pair_key(r) for r in model.routes}
    bad = {p: s for p, s in seen.items() if len(s) != 1 or None in s}
    assert not bad and set(seen) == pairs, f"pairs without exactly one slice scenario: {bad or pairs - set(seen)}"
    return {p: next(iter(s)) for p, s in seen.items()}


def cluster_labels(model: Model, key: str) -> list[str]:
    if key == "route":
        return [r["id"] for r in model.routes]
    if key == "pair":
        return [pair_key(r) for r in model.routes]
    scenario = slice_scenarios(model)
    return [scenario[pair_key(r)] for r in model.routes]


def cluster_weights(labels: list[str], draws: int, seed: int) -> tuple[list[str], np.ndarray]:
    """Clusters sorted; draw 0 all ones, then `draws` resamples of the clusters; each route takes its cluster's count.
    For pair labels this is score_views.build_pool exactly."""
    clusters = sorted(set(labels))
    position = {c: i for i, c in enumerate(clusters)}
    picks = np.random.default_rng(seed).integers(0, len(clusters), size=(draws, len(clusters)))
    counts = np.stack([np.bincount(row, minlength=len(clusters)) for row in picks]).astype(float)
    counts = np.vstack([np.ones(len(clusters)), counts])
    return clusters, counts[:, [position[c] for c in labels]]


def floors(model: Model, units: list[str], weights: np.ndarray) -> np.ndarray:
    """Draw 0: chance.method_free_floor on the full pool; draw b: floor-ratio-ci's weighted floor, rng (1, b)."""
    failing_gaps = real_pool(model, units)["failing_gaps"]
    failing_weights = weights[:, [r["failed"] for r in model.routes]]
    point = method_free_floor(failing_gaps, FLOOR_DRAWS, SEED)["best_size_mean"]
    rest = [floor_ratio_ci.weighted_floor(failing_gaps, failing_weights[b], np.random.default_rng((1, b)))
            for b in range(1, weights.shape[0])]
    return np.array([point, *rest])


def load(name: str) -> tuple[Model, list[str]]:
    res = POOLS[name]["res"]
    model = load_model(name, res / "manifest.json", res / "routes.jsonl", None)
    return model, unit_sets(units_rule(model)["admitted"], [])["primary"]


def score_key(model: Model, units: list[str], axes: Path, key: str) -> dict:
    clusters, weights = cluster_weights(cluster_labels(model, key), DRAWS, SEED)
    pool = Pool({"p": model}, {"p": weights}, len(clusters))
    scores = {row: pooled_row(pool, {"p": axes / f"{stem}.json"}, {"p": units})["rank_averaged"]
              for row, stem in ROWS.items()}
    floor = floors(model, units, weights)
    failing = weights[:, [r["failed"] for r in model.routes]]
    gaps = real_pool(model, units)["gaps"]
    absent = (weights[1:] @ gaps.T.astype(float) == 0).mean(axis=0)
    return {"clusters": clusters, "weights": weights, "scores": scores, "floors": floor,
            "ratios": {row: s / floor for row, s in scores.items()},
            "failing_present_median": float(np.median((failing[1:] > 0).sum(axis=1))),
            "unit_absent_share": dict(zip(units, absent.tolist()))}


# ---------- gate ----------

def close(a: float, b: float) -> bool:
    return abs(a - b) < TOL


def same_summary(mine: dict, recorded: dict) -> bool:
    return (close(mine["point"], recorded["point"]) and close(mine["median"], recorded["median"])
            and all(map(close, mine["interval"], recorded["interval"])))


def same_contrast(mine: dict, recorded: dict) -> bool:
    return close(mine["delta"], recorded["delta"]) and all(map(close, mine["interval"], recorded["interval"]))


def gate_points(name: str, model: Model, units: list[str], scored: dict) -> None:
    top10 = json.loads((REPO / "results/h21/top10-secondary/top10.json").read_text())[name]
    pair = scored["pair"]
    assert units == top10["units"], (name, units)
    assert close(pair["floors"][0], top10["floor"]["rank_averaged"]["best_size_mean"]), (name, "floor")
    for row in ROWS:
        recorded = top10["rows"][row]["rank_averaged"]
        assert close(pair["scores"][row][0], recorded["score"]), (name, row, "score")
        assert close(pair["ratios"][row][0], recorded["ratio"]), (name, row, "ratio")
        if "minus_B3_behaviour" in recorded:
            mine = contrast(pair["scores"][row], pair["scores"]["B3_behaviour"])
            assert same_contrast(mine, recorded["minus_B3_behaviour"]), (name, row, "minus_B3_behaviour")
    if name == "h27":
        read = json.loads((REPO / "results/h27/read.json").read_text())
        assert units == read["primary_units"] and close(pair["floors"][0], read["floor"]["best_size_mean"])
        for row in ROWS:
            assert close(pair["scores"][row][0], read["scores"]["rows"][row]["rank_averaged"]), ("read.json", row)
    for key in KEYS:
        assert close(scored[key]["floors"][0], pair["floors"][0]), (name, key, "floor point")
        for row in ROWS:
            assert close(scored[key]["scores"][row][0], pair["scores"][row][0]), (name, key, row, "point")
    assert np.array_equal(pair["weights"], build_pool({name: model}, DRAWS, SEED).weights[name]), (name, "draws")


def gate_intervals(name: str, pair: dict) -> None:
    ci = json.loads((REPO / "results/h21/floor-ratio-ci/ratios.json").read_text())[name]
    assert same_summary(summary(pair["floors"]), ci["floor"]), (name, "floor-ratio-ci floor")
    for row, recorded in ci["ratios"].items():
        assert same_summary(summary(pair["ratios"][row]), recorded), (name, "floor-ratio-ci", row)
    seed_repeat = json.loads((REPO / "results/h21/seed-repeat-inflation/seed-repeat.json").read_text())
    recorded = seed_repeat["pools"][name]["scoring"]["route"]["m23_minus"]["B3_infraction"]
    assert same_contrast(contrast(pair["scores"]["m23"], pair["scores"]["B3_infraction"]), recorded["score"]), name
    assert same_contrast(contrast(pair["ratios"]["m23"], pair["ratios"]["B3_infraction"]), recorded["ratio"]), name


def gate_drops(drops: dict) -> None:
    recorded = json.loads((REPO / "results/h21/seed-repeat-inflation/seed-repeat.json").read_text())
    for row in ("m23", "m40", "B3_behaviour", "B3_infraction"):
        assert same_summary(drops["pair"]["ratio"][row], recorded["drop_h21b_minus_h27"]["route"][row]), ("drop", row)


# ---------- statements and the locked rule ----------

def interval_class(lower: float, upper: float, null: float) -> str:
    return "above" if lower > null else "below" if upper < null else "includes"


def deciding_end(cell: dict) -> float:
    """The interval end that decides the class: the lower end of "above", the upper end of "below", and for
    "includes" the end nearest the null."""
    lower, upper, null = cell["lower"], cell["upper"], cell["null"]
    if cell["class"] == "above":
        return lower
    if cell["class"] == "below":
        return upper
    return lower if abs(lower - null) <= abs(upper - null) else upper


def cell(sid: str, text: str, pool: str, null: float, key: str, values: np.ndarray) -> dict:
    s = summary(values)
    lower, upper = s["interval"]
    return {"id": sid, "statement": text, "pool": pool, "null": null, "key": key, "point": s["point"],
            "median": s["median"], "lower": lower, "upper": upper, "class": interval_class(lower, upper, null),
            "direction_change": bool((s["median"] - null) * (s["point"] - null) < 0)}


def statements(scored: dict, drops: dict) -> list[dict]:
    out = []
    for key in KEYS:
        for pool, by_key in scored.items():
            s = by_key[key]
            for row, rival in CONTRASTS:
                sid = DECISION_CONTRASTS.get((pool, row, rival), "")
                out.append(cell(sid, f"{row} - {rival} (score)", pool, 0.0, key, s["scores"][row] - s["scores"][rival]))
            for row in ROWS:
                out.append(cell(DECISION_RATIOS[(pool, row)], f"{row} floor ratio", pool, 1.0, key, s["ratios"][row]))
        for row in ROWS:
            sid = "D5" if row == "m23" else ""
            out.append(cell(sid, f"{row} ratio drop h21b - h27", "both", 0.0, key, drops[key]["ratio_draws"][row]))
            out.append(cell("", f"{row} score drop h21b - h27", "both", 0.0, key, drops[key]["score_draws"][row]))
    return out


def compare_with_pair(cells: list[dict]) -> None:
    """Adds the pair-key class, the verdict change and its marginal flag to every cell."""
    pair = {(c["statement"], c["pool"]): c for c in cells if c["key"] == "pair"}
    for c in cells:
        ref = pair[(c["statement"], c["pool"])]
        delta = MARGIN * (ref["upper"] - ref["lower"])
        c["pair_class"] = ref["class"]
        c["verdict_change"] = c["class"] != ref["class"]
        c["marginal"] = bool(c["verdict_change"] and min(abs(deciding_end(c) - c["null"]),
                                                         abs(deciding_end(ref) - ref["null"])) < delta)
        c["change"] = ("" if not c["verdict_change"] else
                       "weaker" if c["class"] == "includes" else "stronger" if ref["class"] == "includes" else "flipped")


def reading(cells: list[dict], keys: tuple[str, ...]) -> dict:
    decision = [c for c in cells if c["id"] and c["key"] in keys]
    changes = [{k: c[k] for k in ("id", "statement", "pool", "key", "pair_class", "class", "change", "marginal",
                                  "direction_change")}
               for c in decision if c["verdict_change"] or c["direction_change"]]
    clear = [c for c in changes if c["direction_change"] or not c["marginal"]]
    verdict = ("robust to the resampling unit" if not changes else "key-sensitive" if clear else "no clear verdict")
    return {"keys": list(keys), "statements": len({c["id"] for c in decision}), "verdict": verdict, "changes": changes}


def drop_draws(scored: dict) -> dict:
    out = {}
    for key in KEYS:
        h21b, h27 = scored["h21b"][key], scored["h27"][key]
        ratio = {row: h21b["ratios"][row] - h27["ratios"][row] for row in ROWS}
        score = {row: h21b["scores"][row] - h27["scores"][row] for row in ROWS}
        out[key] = {"ratio_draws": ratio, "score_draws": score,
                    "ratio": {row: summary(v) for row, v in ratio.items()},
                    "joint": h21b["clusters"] == h27["clusters"]}
        assert out[key]["joint"] == (key != "route"), (key, "joint draws")
    return out


def describe(scored: dict) -> dict:
    return {pool: {key: {"clusters": len(s["clusters"]), "failing_present_median": s["failing_present_median"],
                         "unit_absent_share": s["unit_absent_share"], "floor": summary(s["floors"]),
                         "ratios": {row: summary(r) for row, r in s["ratios"].items()},
                         "ratio_bias_median_minus_point": {row: float(np.median(r[1:]) - r[0])
                                                           for row, r in s["ratios"].items()}}
                   for key, s in by_key.items()} for pool, by_key in scored.items()}


def write_csv(path: Path, cells: list[dict]) -> None:
    fields = ["id", "statement", "pool", "null", "key", "point", "median", "lower", "upper", "class", "pair_class",
              "verdict_change", "change", "marginal", "direction_change"]
    with path.open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(cells)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--output", type=Path, default=HERE / "resample-key.json")
    args = parser.parse_args()
    scored, meta = {}, {}
    for name in POOLS:
        model, units = load(name)
        scored[name] = {key: score_key(model, units, POOLS[name]["axes"], key) for key in KEYS}
        gate_points(name, model, units, scored[name])
        gate_intervals(name, scored[name]["pair"])
        meta[name] = {"routes": len(model.routes), "failing": int(sum(r["failed"] for r in model.routes)),
                      "units": units, "scenario_of_pair": slice_scenarios(model)}
        print(name, "scored, gate passed", flush=True)
    assert meta["h21b"]["scenario_of_pair"] == meta["h27"]["scenario_of_pair"], "pools differ in pair-scenario map"
    drops = drop_draws(scored)
    gate_drops(drops)
    cells = statements(scored, drops)
    compare_with_pair(cells)
    out = {"label": LABEL, "draws": DRAWS, "seed": SEED, "floor_draws": FLOOR_DRAWS, "margin": MARGIN,
           "gate": {"passed": True, "tolerance": TOL}, "pools": meta, "by_key": describe(scored),
           "drops": {key: {"joint": d["joint"], "ratio": d["ratio"]} for key, d in drops.items()},
           "statements": cells,
           "reading": {"overall": reading(cells, ("route", "scenario")), "route": reading(cells, ("route",)),
                       "scenario": reading(cells, ("scenario",))}}
    args.output.write_text(json.dumps(out, indent=1) + "\n")
    write_csv(HERE / "statements.csv", cells)
    print(json.dumps(out["reading"], indent=1))


if __name__ == "__main__":
    main()
