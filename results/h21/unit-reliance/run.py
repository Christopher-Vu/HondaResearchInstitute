"""D45: m23's level on every SimLingo pool, with each unit left out in turn (protocol.md, committed first). Post hoc.

    PYTHONPATH=src /opt/miniconda3/bin/python results/h21/unit-reliance/run.py
"""
from __future__ import annotations

import importlib.util
import json
import tempfile
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
_spec = importlib.util.spec_from_file_location("h27_seed_pairs", REPO / "results/h21/h27-seed-pairs/run.py")
seed_pairs = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(seed_pairs)
frc = seed_pairs.floor_ratio_ci
from chance import method_free_floor, real_pool  # noqa: E402
from score_views import Model, load_model, pair_key, pooled_row, unit_sets, units_rule  # noqa: E402

CARRIER = "F2D_PedestriansOnRoad"
DATA, H27, DEV = REPO / "results/savio/f2d-h27", REPO / "results/h27", REPO / "results/h21/robust-h21b"
HIGH, LOW, TOLERANCE = 1.7, 1.2, 0.002
FIVE = DATA / "axes-s27-31all"


def read_json(path: Path) -> dict:
    return json.loads(path.read_text())


def floor(model: Model, units: list[str]) -> float:
    return method_free_floor(real_pool(model, units)["failing_gaps"], frc.FLOOR_DRAWS, 0)["best_size_mean"]


def seed_of(route: dict) -> int:
    """The base_id suffix; dev seed 24 carries none (robust-h21b/pool_inputs.py)."""
    found = seed_pairs.SEED_SUFFIX.search(route["base_id"])
    return int(found.group(1)) if found else 24


def cut(model: Model, seeds: tuple[int, ...]) -> Model:
    return Model(model.name, [r for r in model.routes if seed_of(r) in seeds])


def pools(work: Path) -> dict[str, tuple[Model, Path, dict[str, float]]]:
    """name -> scored routes, groups folder, committed ratios with all units."""
    dev = load_model("dev", REPO / "results/h21/h21b/manifest.json", REPO / "results/h21/h21b/routes.jsonl", None)
    fresh = load_model("fresh", DATA / "res-s27-31all/manifest.json", DATA / "res-s27-31all/routes.jsonl", None)
    two_seed_dev = read_json(REPO / "docs/research/experiments/h27-fresh-seeds/in-sample-reference.json")["pools"]
    three_dev = read_json(REPO / "results/h21/h27-three-seed-unit-decomp/results.json")["pools"]["h21b"]["rows"]
    pairs = read_json(REPO / "results/h21/h27-seed-pairs/results.json")["cells"]["primary"]
    h27b = read_json(REPO / "results/h27b/results.json")["pools"]

    def points(cell: dict) -> dict[str, float]:
        return {row: c["point"] for row, c in cell["ratios"].items()}

    out = {"dev 24-26": (dev, REPO / "results/h21/h21b/axes", {r: three_dev[r]["ratio"] for r in frc.ROWS})}
    for name, seeds in {"no24": (25, 26), "no25": (24, 26), "no26": (24, 25)}.items():
        out[f"dev {seeds[0]}+{seeds[1]}"] = (cut(dev, seeds), DEV / name / "axes", two_seed_dev[name]["ratios"])
    for name, seeds, axes in (("s27-28", (27, 28), H27 / "axes"), ("s27-29", (27, 29), None),
                              ("s28-29", (28, 29), None), ("s27-28-29", (27, 28, 29), H27 / "axes3")):
        out["+".join(map(str, seeds))] = (cut(fresh, seeds), axes or seed_pairs.build(seeds, work / name),
                                          points(pairs[name]))
    for name, seeds in {"s30-31": (30, 31), "s27-31a40": (27, 31), "s28-30a5k": (28, 30),
                        "s27-28-30-31": (27, 28, 30, 31), "s27-31all": (27, 28, 29, 30, 31)}.items():
        out["+".join(map(str, seeds))] = (cut(fresh, seeds), DATA / f"axes-{name}", points(h27b[name]["primary"]))
    for seeds in ((27, 28), (30, 31)):
        a, b = seeds
        out[f"{a}+{b}, five-seed groups"] = (cut(fresh, seeds), FIVE, points(h27b[f"fixed s{a}-{b}"]["primary"]))
    return out


def level(ratio: float) -> str:
    return "at or above 1.7" if ratio >= HIGH else "at or below 1.2" if ratio <= LOW else "between"


def measure(name: str, model: Model, axes: Path, committed: dict[str, float]) -> dict:
    units = frc.primary_units(model)
    everything = floor(model, units)
    rest_floor = {u: floor(model, [v for v in units if v != u]) for u in units}
    pool = frc.one_draw_pool(model, np.ones(len(model.ids)))
    size = {u: model.failing_slice(u) for u in units}
    pair_of = {r["id"]: pair_key(r) for r in model.routes}
    rows = {}
    for row, stem in frc.ROWS.items():
        path = axes / f"{stem}.json"
        score = {u: float(pooled_row(pool, {"p": path}, {"p": [u]})["rank_averaged"][0]) for u in units}
        ratio = float(np.mean(list(score.values()))) / everything
        if abs(ratio - committed[row]) > TOLERANCE:
            raise SystemExit(f"gate failed, {name} {row}: {ratio} against {committed[row]}")
        without = {u: float(np.mean([score[v] for v in units if v != u])) / rest_floor[u] for u in units}
        lowest = min(without, key=without.get)
        rows[row] = {"ratio": ratio, "without": without, "per_unit": score, "lowest_when_left_out": lowest,
                     "carrier_is_pedestrians": lowest == CARRIER and without[CARRIER] < ratio,
                     "level": level(ratio), "level_without_pedestrians": level(without[CARRIER])}
    return {"routes": len(model.ids), "failing": sum(r["failed"] for r in model.routes), "floor": everything,
            "units": {u: {"failing_routes": len(m), "pairs": len({pair_of[i] for i in m})} for u, m in size.items()},
            "rows": rows}


def test_pool_bounds() -> dict:
    model = load_model("test", REPO / "configs/rollout/f2d-test-simlingo.manifest.json",
                       REPO / "results/savio/f2d-test-simlingo/routes.jsonl", None)
    recorded = read_json(REPO / "results/h21/rescore-final/simlingo/score.json")["unit_sets"]["primary"]
    units = recorded["units"]["simlingo"]
    members = model.failing_slice(CARRIER)
    if len(members) != 22:
        raise SystemExit(f"{CARRIER} holds {len(members)} failing test-pool routes, not the 22 that VARIANTS.md gives")
    match = 13 / 22
    everything, rest = floor(model, units), floor(model, [u for u in units if u != CARRIER])
    out = {"units": units, "floor": everything, "floor_without_pedestrians": rest, "pedestrian_score_bounds":
           [0.8 * match, match], "rows": {}}
    for row, score in {"m23": 0.150, "m40": 0.154}.items():
        total = score * len(units)
        out["rows"][row] = {"ratio": score / everything, "without_pedestrians_bounds":
                            [(total - p) / (len(units) - 1) / rest for p in (match, 0.8 * match)]}
    return out


def main() -> None:
    with tempfile.TemporaryDirectory() as work:
        cells = {name: measure(name, *pool) for name, pool in pools(Path(work)).items()}
    out = {"label": "post hoc, descriptive; protocol results/h21/unit-reliance/protocol.md", "gate_passed": True,
           "pools": cells, "test_pool": test_pool_bounds()}
    (HERE / "results.json").write_text(json.dumps(out, indent=1) + "\n")
    for name, c in cells.items():
        ped = c["units"][CARRIER]
        print(f"{name:26s} units {len(c['units'])} ped {ped['failing_routes']}/{ped['pairs']} pairs", " | ".join(
            f"{row} {r['ratio']:.2f}->{r['without'][CARRIER]:.2f}{'*' if r['carrier_is_pedestrians'] else ''}"
            f" (ped {r['per_unit'][CARRIER]:.2f}; lowest {r['lowest_when_left_out'][4:]})" for row, r in c["rows"].items()))
    print(json.dumps(out["test_pool"], indent=1))


if __name__ == "__main__":
    main()
