"""D30: leave-one-pair-out on the three-seed H27 pool, H21b beside it (protocol.md, committed first). Post hoc,
descriptive: stored axes only, nothing is refit or chosen.

    PYTHONPATH=src /opt/miniconda3/bin/python results/h21/h27-pair-influence/run.py > results/h21/h27-pair-influence/run.log

The reduced-pool scorer, top-k order, joint removals and share bands are the H21b study's
(results/h21/pair-influence/run.py), imported unchanged. New here: the floor and ratio of a reduced pool, the
half-width rule, and the gates.
"""
from __future__ import annotations

import csv
import importlib.util
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]


def load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


pi = load("pair_influence_run", REPO / "results/h21/pair-influence/run.py")
sys.path.insert(0, str(REPO / "results/h21/chance-floor"))
from chance import method_free_floor, real_pool  # noqa: E402
from score_views import Model, load_model, pair_key, read_axes, unit_sets, units_rule  # noqa: E402

LABEL = "post hoc, descriptive; protocol results/h21/h27-pair-influence/protocol.md"
TOL = 1e-9
FLOOR_DRAWS, FLOOR_SEED = 2000, 0
KS = (1, 2, 3)
TOP_N, REPORT_N = 10, 5
PEDESTRIANS = "F2D_PedestriansOnRoad"
ROWS = {"m23": "m23", "B3_behaviour": "b3_behaviour", "B3_infraction": "b3_infraction"}
METRICS = ("rank_averaged", "top10")
FLOOR = "floor:rank_averaged"
VERDICT = {"V1": "contrast:m23-B3_behaviour:rank_averaged", "V2": "contrast:m23-B3_behaviour:top10",
           "V3": "ratio:m23:rank_averaged"}
SEED_SUFFIX = re.compile(r"-s\d+$")
PAIR_FORMAT = re.compile(r"^f2d-\d+$")
D27 = REPO / "results/h21/h27-three-seed-robust/results.json"
READ3 = REPO / "results/h27/read3.json"
TOP10 = REPO / "results/h21/top10-secondary/top10.json"
RATIOS = REPO / "results/h21/floor-ratio-ci/ratios.json"
H21B_LOPO = REPO / "results/h21/pair-influence/lopo.csv"
POOLS = {
    "h27x3": {"res": REPO / "results/savio/f2d-h27/res3", "axes": REPO / "results/h27/axes3",
              "routes": 589, "failing": 188},
    "h21b": {"res": REPO / "results/h21/h21b", "axes": REPO / "results/h21/h21b/axes", "routes": 593, "failing": 174},
}


# ---------- floor and ratio of a reduced pool ----------

_FLOORS: dict[tuple, float] = {}


def floor_of(model: Model, units: list[str]) -> float:
    """read.py's floor: best-size mean of random groups, 2,000 draws, seed 0. It depends only on the failing routes
    (in pool order) and the units, so it is cached on those."""
    key = (tuple(r["id"] for r in model.routes if r["failed"]), tuple(units))
    if key not in _FLOORS:
        gaps = real_pool(model, units)["failing_gaps"]
        _FLOORS[key] = method_free_floor(gaps, FLOOR_DRAWS, FLOOR_SEED)["best_size_mean"]
    return _FLOORS[key]


class RatioPool(pi.Pool):
    """The H21b study's Pool, with the floor and each row's rank-averaged ratio added to every reduced pool."""

    def _score(self, removed: frozenset[str]) -> tuple[dict, list[str]]:
        values, units = super()._score(removed)
        reduced = Model(self.model.name, [r for r in self.model.routes if pair_key(r) not in removed])
        floor = floor_of(reduced, units)
        ratios = {f"ratio:{row}:rank_averaged": values[f"score:{row}:rank_averaged"] / floor for row in self.runs}
        return {**values, FLOOR: floor, **ratios}, units


# ---------- the half-width rule ----------

def half_width(interval: list[float]) -> float:
    return (interval[1] - interval[0]) / 2


def concentration(full: float, drops: dict[int, float], h: float) -> dict:
    """one pair / two or three pairs / spread, by whether the joint top-k removal moves Q by more than h."""
    needed = next((k for k in KS if drops[k] > h), None)
    if full <= 0:
        name = "no lead"
    elif needed == 1:
        name = "one pair"
    elif needed is not None:
        name = "two or three pairs"
    else:
        name = "spread"
    return {"label": name, "k_needed": needed if full > 0 else None, "h": h,
            "drops": {str(k): drops[k] for k in KS}}


def lead_verdict(labels: dict[str, str]) -> str:
    return labels["V1"] if labels["V1"] == labels["V2"] else "mixed"


# ---------- loading and gates ----------

def load_pool(name: str) -> tuple[Model, dict, list[str]]:
    res = POOLS[name]["res"]
    model = load_model(name, res / "manifest.json", res / "routes.jsonl", None)
    runs = {row: read_axes(POOLS[name]["axes"] / f"{stem}.json")[0] for row, stem in ROWS.items()}
    units = unit_sets(units_rule(model)["admitted"], [])["primary"]
    return model, runs, units


def close(a: float, b: float, what: str) -> int:
    assert abs(a - b) <= TOL, f"gate: {what}: {a} != {b}"
    return 1


def gate_layout(name: str, model: Model) -> dict:
    for entry in json.loads((POOLS[name]["res"] / "manifest.json").read_text()):
        stripped = SEED_SUFFIX.sub("", entry["pair"])
        assert stripped == SEED_SUFFIX.sub("", entry["base_id"]), f"gate: pair and base_id differ: {entry['id']}"
        assert PAIR_FORMAT.match(stripped), f"gate: pair key {stripped}"
    pairs = {pair_key(r) for r in model.routes}
    failing = sum(r["failed"] for r in model.routes)
    expected = (100, POOLS[name]["routes"], POOLS[name]["failing"])
    assert (len(pairs), len(model.routes), failing) == expected, f"gate: {name} layout"
    return {"pairs": len(pairs), "routes": len(model.routes), "failing": failing}


def gate_three_seed(full: dict, units: list[str]) -> int:
    read3, d27 = json.loads(READ3.read_text()), json.loads(D27.read_text())
    assert units == read3["primary_units"] == d27["C"]["pools"]["h27x3"]["primary"], "gate: three-seed units"
    checks = close(full[FLOOR], read3["floor"]["best_size_mean"], "floor")
    for row in ROWS:
        stored = read3["scores"]["rows"][row]
        unit_cells = d27["C"]["pools"]["h27x3"]["rows"][row]["units"]
        checks += close(full[f"ratio:{row}:rank_averaged"], read3["ratios"][row], f"{row} ratio")
        for m in METRICS:
            checks += close(full[f"score:{row}:{m}"], stored[m], f"{row} {m}")
            for unit in units:
                checks += close(full[f"unit:{row}:{m}:{unit}"], unit_cells[unit][m], f"{row} {m} {unit}")
        for unit in units:
            checks += close(full[f"unit:{row}:rank_averaged:{unit}"], stored["per_unit"][f"h27:{unit}"], f"{row} {unit}")
    lead = d27["B"]["three_seed"]["rows"]["m23"]
    checks += close(full[VERDICT["V1"]], read3["scores"]["rows"]["m23"]["minus_B3_behaviour"]["delta"], "V1")
    checks += close(full[VERDICT["V1"]], lead["rank_averaged"]["minus_B3_behaviour"]["delta"], "V1 d27")
    checks += close(full[VERDICT["V2"]], lead["top10"]["minus_B3_behaviour"]["delta"], "V2")
    return checks


def gate_h21b(full: dict, units: list[str]) -> int:
    top10 = json.loads(TOP10.read_text())["h21b"]
    assert units == top10["units"], "gate: h21b units"
    checks = 0
    for row in ROWS:
        for m in METRICS:
            checks += close(full[f"score:{row}:{m}"], top10["rows"][row][m]["score"], f"h21b {row} {m}")
    for v, m in (("V1", "rank_averaged"), ("V2", "top10")):
        checks += close(full[VERDICT[v]], top10["rows"]["m23"][m]["minus_B3_behaviour"]["delta"], f"h21b {v}")
    checks += close(full[VERDICT["V3"]], json.loads(RATIOS.read_text())["h21b"]["ratios"]["m23"]["point"], "h21b V3")
    return checks


def gate_h21b_lopo(csv_rows: list[list]) -> int:
    """Every leave-one-out value the H21b study also computed (both modes) is reproduced."""
    mine = {(mode, q, p): without for _, mode, q, p, _, without, _ in csv_rows}
    checks = 0
    with open(H21B_LOPO) as handle:
        for rec in csv.DictReader(handle):
            key = (rec["mode"], rec["quantity"], rec["pair"])
            if rec["pool"] == "h21b" and key in mine:
                checks += close(mine[key], float(rec["without"]), f"h21b lopo {key}")
    assert checks > 0, "gate: no H21b lopo value matched"
    return checks


def recorded_intervals() -> dict[str, dict[str, list[float]]]:
    read3, d27 = json.loads(READ3.read_text()), json.loads(D27.read_text())
    top10, ratios = json.loads(TOP10.read_text())["h21b"]["rows"]["m23"], json.loads(RATIOS.read_text())["h21b"]
    return {"h27x3": {"V1": read3["scores"]["rows"]["m23"]["minus_B3_behaviour"]["interval"],
                      "V2": d27["B"]["three_seed"]["rows"]["m23"]["top10"]["minus_B3_behaviour"]["interval"],
                      "V3": d27["A"]["three_seed"]["ratios"]["m23"]["interval"]},
            "h21b": {"V1": top10["rank_averaged"]["minus_B3_behaviour"]["interval"],
                     "V2": top10["top10"]["minus_B3_behaviour"]["interval"],
                     "V3": ratios["ratios"]["m23"]["interval"]}}


# ---------- per-pool reading ----------

def deltas_from(rows: list[list]) -> dict[str, dict[str, float]]:
    out: dict[str, dict[str, float]] = {}
    for _, q, p, _, _, delta in rows:
        out.setdefault(q, {})[p] = delta
    return out


def pair_facts(pair: str, failing: dict) -> dict:
    cell = failing.get(pair, {"failing": 0, "failing_slice_units": {}})
    return {"failing": cell["failing"], "failing_slice_units": cell["failing_slice_units"]}


def verdict_quantities(pool: RatioPool, summaries: dict, deltas: dict, h: dict, failing: dict) -> dict:
    out = {}
    for v, q in VERDICT.items():
        s = summaries[q]
        ranked = pi.order(deltas[q], largest=True)
        drops = {k: s["top"][str(k)]["drop"] for k in KS}
        out[v] = {"quantity": q, "full": s["full"], **concentration(s["full"], drops, h[v]),
                  "share_band": s["band"], "shares": {str(k): s["top"][str(k)]["share"] for k in KS},
                  "top_sets": {str(k): s["top"][str(k)]["pairs"] for k in KS},
                  "without": {str(k): s["top"][str(k)]["without"] for k in KS},
                  "top_pair": s["top_pair"], "focus_rank": s["focus_rank"], "nonzero": s["nonzero"],
                  "single_flips": s.get("single_flips"),
                  "top_n": [{"pair": p, "rank": i + 1, "delta": deltas[q][p], **pair_facts(p, failing)}
                            for i, p in enumerate(ranked[:TOP_N])]}
    return out


def pedestrians(pool: RatioPool, deltas: dict, failing: dict) -> dict:
    """Every pair with a failing PedestriansOnRoad slice route: its deltas and ranks, then all of them removed."""
    pairs = [p for p, c in failing.items() if PEDESTRIANS in c["failing_slice_units"]]
    ranks = {q: pi.order(deltas[q], largest=True) for q in VERDICT.values()}
    full, joint = pool.values(), pool.values(pairs)
    unit_q = f"unit:m23:top10:{PEDESTRIANS}"
    keys = [*VERDICT.values(), FLOOR] + ([unit_q] if unit_q in full else [])
    return {"pairs": {p: {**pair_facts(p, failing),
                          **{v: {"delta": deltas[q][p], "rank": ranks[q].index(p) + 1} for v, q in VERDICT.items()}}
                      for p in pairs},
            "joint_removal": {q: {"full": full[q], "without": joint[q]} for q in keys},
            "joint_units": pool.units(pairs)}


def read_pool(name: str, intervals: dict) -> tuple[dict, list[list], dict]:
    model, runs, units = load_pool(name)
    modes = {mode: RatioPool(model, runs, units, mode) for mode in ("F", "R")}
    assert modes["R"].units() == units, f"{name}: re-evaluated full-pool units differ from the fixed set"
    failing = pi.failing_pairs(model, units)
    h = {v: half_width(i) for v, i in intervals.items()}
    cell = {"units": units, "layout": gate_layout(name, model), "intervals": intervals, "half_widths": h,
            "failing_pairs": failing, "modes": {}}
    csv_rows = []
    for mode, pool in modes.items():
        summaries, rows = pi.influence(pool)
        csv_rows += [[name, *r] for r in rows]
        deltas = deltas_from(rows)
        cell["modes"][mode] = {"verdict_quantities": verdict_quantities(pool, summaries, deltas, h, failing),
                               "quantities": summaries}
        if mode == "F":
            cell["pedestrians"] = pedestrians(pool, deltas, failing)
    cell["modes"]["R"]["admission_changes"] = pi.admission_changes(modes["R"])
    labels = {m: {v: c["label"] for v, c in cell["modes"][m]["verdict_quantities"].items()} for m in ("F", "R")}
    cell["verdict"] = {"lead": lead_verdict(labels["F"]), "ratio": labels["F"]["V3"], "labels": labels,
                       "admission_sensitive": labels["F"] != labels["R"]}
    return cell, csv_rows, modes["F"].values()


def comparison(pools: dict) -> dict:
    out = {}
    for v in VERDICT:
        out[v] = {name: {k: cell["modes"]["F"]["verdict_quantities"][v][k]
                         for k in ("full", "label", "k_needed", "h", "share_band", "top_pair", "focus_rank")}
                  for name, cell in pools.items()}
    return out


def run() -> tuple[dict, list[list]]:
    intervals = recorded_intervals()
    result = {"label": LABEL, "floor": {"draws": FLOOR_DRAWS, "seed": FLOOR_SEED}, "pools": {}, "gate": {}}
    csv_rows = []
    for name in POOLS:
        cell, rows, full = read_pool(name, intervals[name])
        checks = gate_three_seed(full, cell["units"]) if name == "h27x3" else gate_h21b(full, cell["units"])
        if name == "h21b":
            checks += gate_h21b_lopo(rows)
        result["gate"][name] = {"checks": checks, **cell["layout"]}
        result["pools"][name] = cell
        csv_rows += rows
    result["comparison"] = comparison(result["pools"])
    result["floors_computed"] = len(_FLOORS)
    return result, csv_rows


# ---------- printing ----------

def fmt(x) -> str:
    return "n/a" if x is None else f"{x:+.4f}"


def units_of(entry: dict) -> str:
    return ", ".join(f"{u.removeprefix('F2D_')} {n}" for u, n in entry["failing_slice_units"].items()) or "none primary"


def print_pool(name: str, cell: dict) -> None:
    print(f"\n== {name}: units {[u.removeprefix('F2D_') for u in cell['units']]}")
    print(f"verdict: {json.dumps(cell['verdict'])}")
    print("admission changes (R):", json.dumps(cell["modes"]["R"]["admission_changes"]))
    for mode in ("F", "R"):
        for v, c in cell["modes"][mode]["verdict_quantities"].items():
            drops = " ".join(fmt(c["drops"][str(k)]) for k in KS)
            print(f"{mode} {v} {c['quantity']:42s} full {c['full']:+.4f} h {c['h']:.4f} drops {drops} -> {c['label']} "
                  f"(k {c['k_needed']}); share band {c['share_band']}; top sets {c['top_sets']['3']}")
            if mode == "F":
                for e in c["top_n"][:REPORT_N]:
                    print(f"    #{e['rank']} {e['pair']:>7s} {e['delta']:+.4f}  failing {e['failing']}: {units_of(e)}")
    ped = cell["pedestrians"]
    print("PedestriansOnRoad pairs (F):")
    for p, e in ped["pairs"].items():
        ranks = "  ".join(f"{v} {e[v]['delta']:+.4f} #{e[v]['rank']}" for v in VERDICT)
        print(f"    {p:>7s} failing slice {e['failing_slice_units'][PEDESTRIANS]}: {ranks}")
    print("  all removed together:", json.dumps(ped["joint_removal"]))


def main() -> None:
    result, csv_rows = run()
    (HERE / "results.json").write_text(json.dumps(result, indent=1) + "\n")
    with open(HERE / "lopo.csv", "w", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["pool", "mode", "quantity", "pair", "full", "without", "delta"])
        writer.writerows([*r[:4], repr(r[4]), repr(r[5]), repr(r[6])] for r in csv_rows)
    print(LABEL)
    print("gate passed:", json.dumps(result["gate"]), "floors computed:", result["floors_computed"])
    for name, cell in result["pools"].items():
        print_pool(name, cell)
    print("\ncomparison:", json.dumps(result["comparison"], indent=1))


if __name__ == "__main__":
    main()
