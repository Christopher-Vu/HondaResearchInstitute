"""Per-unit decomposition of H27's m23 drop (protocol.md, committed first). Post hoc, exploratory, descriptive: it
changes no locked reading and selects no method.

    python results/h21/h27-unit-decomp/run.py --work SCRATCH

SCRATCH receives the ten recomputed 67-pair draws of results/h21/pool-size (same pair sets, not redrawn); a draw
whose read.json is already there is reused.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import statistics
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path.insert(0, str(REPO / "results/h21/rescore-final"))
sys.path.insert(0, str(REPO / "results/h21/chance-floor"))
from score_views import (first_distinct, jaccard, load_model, model_row_scores, pair_key,  # noqa: E402
                         rank_averaged_best_match, read_axes, unit_sets, units_rule)
from chance import method_free_floor, random_floor_scores, real_pool  # noqa: E402

LABEL = "post hoc, exploratory, descriptive; protocol results/h21/h27-unit-decomp/protocol.md"
ROWS = {"m23": "m23", "m40": "m40", "B3_behaviour": "b3_behaviour", "B3_infraction": "b3_infraction"}
DRAWS, SEED = 2000, 0
MATCHED = "n67-"
TOL = 1e-9
H21B = REPO / "results/h21/h21b"
H27 = REPO / "results/h27"
H21B_POOL = REPO / "results/savio/f2d-h21b/pooled"


def close(a: float, b: float) -> bool:
    return abs(a - b) < TOL


def load_pool_size():
    spec = importlib.util.spec_from_file_location("pool_size_run", REPO / "results/h21/pool-size/run.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def best_axis(model, axes_path: Path, unit: str) -> dict:
    """The unit's best match among the row's first 10 distinct axes (draw 0, every route weight 1)."""
    index = set(model.ids)
    pairs = {r["id"]: pair_key(r) for r in model.routes}
    (run,) = read_axes(axes_path)
    distinct = first_distinct([frozenset(r for r in axis if r in index) for axis in run])
    gap = model.failing_slice(unit)
    scores = [jaccard(axis, gap) for axis in distinct]
    top = max(scores, default=0.0)
    rank = scores.index(top) + 1 if top > 0 else None
    axis = distinct[rank - 1] if rank else frozenset()
    return {"rank_averaged_unweighted": rank_averaged_best_match(distinct, gap), "top10_unweighted": top,
            "best_rank": rank, "best_axis_size": len(axis), "overlap": len(axis & gap), "failing_slice": len(gap),
            "overlap_pairs": sorted(pairs[r] for r in axis & gap)}


def unit_scores(model, axes_path: Path, units: list[str]) -> dict[str, dict]:
    """Per unit: the scorer's rank-averaged and top-10 best match, timing = their ratio, and the best axis."""
    ones = np.ones((1, len(model.ids)))
    scored = model_row_scores(model, ones, read_axes(axes_path), units)
    out = {}
    for unit in units:
        ra, top = scored["rank_averaged"]["per_unit"][unit], scored["top10"]["per_unit"][unit]
        axis = best_axis(model, axes_path, unit)
        assert close(axis.pop("rank_averaged_unweighted"), ra) and close(axis.pop("top10_unweighted"), top), unit
        out[unit] = {"rank_averaged": ra, "top10": top, "timing": ra / top if top else 0.0, **axis}
    return out


def unit_floors(model, primary: list[str], units: list[str], own_best: bool) -> dict:
    """Joint floor on the primary units, each unit's floor at that size (asserted additive), and optionally each
    unit's floor at its own best size."""
    joint = method_free_floor(real_pool(model, primary)["failing_gaps"], DRAWS, SEED)
    size = joint["best_size"]
    gaps = real_pool(model, units)["failing_gaps"]
    at_joint = {u: float(random_floor_scores(gaps[i:i + 1], size, DRAWS, SEED).mean()) for i, u in enumerate(units)}
    assert close(float(np.mean([at_joint[u] for u in primary])), joint["best_size_mean"])
    out = {"joint_best_size": size, "joint": joint["best_size_mean"], "failing_pool": joint["failing_pool"],
           "at_joint_size": at_joint}
    if own_best:
        own = {u: method_free_floor(gaps[i:i + 1], DRAWS, SEED) for i, u in enumerate(units)}
        out["own_best_size"] = {u: {"best_size": f["best_size"], "mean": f["best_size_mean"]} for u, f in own.items()}
    return out


def describe_pool(model, axes_dir: Path, units: list[str], own_best: bool) -> dict:
    primary = unit_sets(units_rule(model)["admitted"], [])["primary"]
    units = sorted(set(units) | set(primary))
    floors = unit_floors(model, primary, units, own_best)
    rows = {}
    for row, stem in ROWS.items():
        per_unit = unit_scores(model, axes_dir / f"{stem}.json", units)
        total = sum(per_unit[u]["rank_averaged"] for u in primary)
        for unit, cell in per_unit.items():
            cell["unit_floor"] = floors["at_joint_size"][unit]
            cell["unit_ratio"] = cell["rank_averaged"] / cell["unit_floor"] if cell["unit_floor"] else None
            cell["share"] = cell["rank_averaged"] / total if unit in primary else None
        score = total / len(primary)
        rows[row] = {"score": score, "ratio": score / floors["joint"], "units": per_unit}
    return {"routes": len(model.ids), "failing": int(sum(r["failed"] for r in model.routes)), "primary": primary,
            "floor": floors, "rows": rows}


def decompose(u21: dict[str, float], u27: dict[str, float], p21: list[str], p27: list[str], f21: float,
              f27: float) -> dict:
    """R27 - R21 split exactly into a floor term, one term per common unit and one per unit primary on one pool."""
    common = sorted(set(p21) & set(p27))
    assert common, "no common units"
    s21, s27 = (float(np.mean([u[p] for p in ps])) for u, ps in ((u21, p21), (u27, p27)))
    c21, c27 = (float(np.mean([u[c] for c in common])) for u in (u21, u27))
    terms = {"floor": s27 / f27 - s27 / f21}
    terms.update({c: (u27[c] - u21[c]) / (len(common) * f21) for c in common})
    terms.update({g: (u27[g] - c27) / (len(p27) * f21) for g in p27 if g not in common})
    terms.update({g: -(u21[g] - c21) / (len(p21) * f21) for g in p21 if g not in common})
    total = s27 / f27 - s21 / f21
    assert abs(sum(terms.values()) - total) < TOL, (sum(terms.values()), total)
    return {"total": total, "common": common, "h21b_only": sorted(set(p21) - set(common)),
            "h27_only": sorted(set(p27) - set(common)), "terms": terms,
            "share_of_total": {k: v / total for k, v in terms.items()}}


def level_timing(cell21: dict, cell27: dict) -> dict:
    """u27 - u21 = (T27 - T21) e21 + T27 (e27 - e21), with T the top-10 best and e the timing factor."""
    level = (cell27["top10"] - cell21["top10"]) * cell21["timing"]
    timing = cell27["top10"] * (cell27["timing"] - cell21["timing"])
    return {"change": cell27["rank_averaged"] - cell21["rank_averaged"], "level": level, "timing": timing}


def carriers(decomp: dict) -> dict:
    """Protocol reading: one unit carries the drop, the unit-set change carries it, or it is spread."""
    share = decomp["share_of_total"]
    units = {k: v for k, v in share.items() if k != "floor"}
    top = max(units, key=units.get)
    one = top if units[top] >= 0.5 and all(units[top] > v for k, v in share.items() if k != top) else None
    unit_set = sum(units[g] for g in decomp["h21b_only"] + decomp["h27_only"])
    return {"one_unit": one, "unit_set_share": unit_set, "unit_set_carries": unit_set >= 0.5,
            "spread": one is None and unit_set < 0.5, "floor_share": share["floor"]}


def matched_draws(work: Path, units: list[str]) -> list[dict]:
    """The 67-pair draws of pool-size, recomputed (same pair sets), gated against draws.json, then described."""
    pool_size = load_pool_size()
    stored = {d["draw"]: d for d in json.loads((REPO / "results/h21/pool-size/draws.json").read_text())}
    out = []
    for name, pairs in pool_size.draw_plan(H21B / "manifest.json"):
        if not name.startswith(MATCHED):
            continue
        d = work / name
        if not (d / "read.json").exists():
            pool_size.one_draw(name, pairs, H21B_POOL, H21B, work, sys.executable)
        read = json.loads((d / "read.json").read_text())
        want = stored[name]
        assert read["primary_units"] == want["units"] and close(read["floor"]["best_size_mean"], want["floor"]), name
        assert all(close(read["ratios"][r], want["ratios"][r]) for r in want["ratios"]), name
        model = load_model(name, d / "res/manifest.json", d / "res/routes.jsonl", None)
        described = describe_pool(model, d / "axes", units, own_best=False)
        assert described["primary"] == want["units"], name
        for row, cell in described["rows"].items():
            assert close(cell["ratio"], want["ratios"][row]), (name, row)
        out.append({"draw": name, "pairs": len(pairs), **described})
    return out


def gate(name: str, described: dict) -> dict:
    """Reproduce the committed primary units, row scores and joint floor."""
    if name == "h21b":
        check = json.loads((REPO / "results/h21/rescore-final/h21b-check/score-seed0.json").read_text())
        units = check["unit_sets"]["primary"]["units"]["h21b"]
        scores = {r: c["rank_averaged"] for r, c in check["unit_sets"]["primary"]["rows"].items()}
        chance = json.loads((REPO / "results/h21/chance-floor/chance.json").read_text())
        floor = chance["h21b"]["unit_sets"]["rescore_primary"]["null2"]["best_size_mean"]
    else:
        read = json.loads((H27 / "read.json").read_text())
        units, floor = read["primary_units"], read["floor"]["best_size_mean"]
        scores = {r: c["rank_averaged"] for r, c in read["scores"]["rows"].items()}
    assert described["primary"] == units, (name, described["primary"])
    assert close(described["floor"]["joint"], floor), name
    for row, cell in described["rows"].items():
        assert close(cell["score"], scores[row]), (name, row)
    return {"units": units, "floor": floor, "scores": {r: scores[r] for r in ROWS}}


def summarize_matched(h21b: dict, h27: dict, draws: list[dict], decomps: dict) -> dict:
    out = {}
    for row in ROWS:
        ratios = [d["rows"][row]["ratio"] for d in draws]
        r21, r27 = h21b["rows"][row]["ratio"], h27["rows"][row]["ratio"]
        med = statistics.median(ratios)
        units = {}
        for unit in decomps[row]["common"]:
            values = [d["rows"][row]["units"][unit]["rank_averaged"] for d in draws]
            u21, u27 = (p["rows"][row]["units"][unit]["rank_averaged"] for p in (h21b, h27))
            umed = statistics.median(values)
            units[unit] = {
                "median": umed, "min": min(values), "max": max(values),
                "admitted_in": sum(unit in d["primary"] for d in draws),
                "median_top10": statistics.median(d["rows"][row]["units"][unit]["top10"] for d in draws),
                "median_timing": statistics.median(d["rows"][row]["units"][unit]["timing"] for d in draws),
                "pool_size_share": (umed - u21) / (u27 - u21) if u27 != u21 else None,
                "h27_vs_range": "below" if u27 < min(values) else "above" if u27 > max(values) else "inside"}
        out[row] = {"ratios": ratios, "median_ratio": med, "min_ratio": min(ratios), "max_ratio": max(ratios),
                    "pool_size_share": (med - r21) / (r27 - r21), "common_units": units}
    return out


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--work", type=Path, required=True)
    parser.add_argument("--output", type=Path, default=HERE / "decomp.json")
    args = parser.parse_args()
    sprint = json.loads((H21B / "report-m23.json").read_text())
    named, decoys = sorted(sprint["gaps"]), sorted(sprint["decoys"])
    roles = {"named_gap": named, "decoy": decoys}
    models = {name: load_model(name, res / "manifest.json", res / "routes.jsonl", None)
              for name, res in (("h21b", H21B), ("h27", H27))}
    primaries = {u for m in models.values() for u in unit_sets(units_rule(m)["admitted"], [])["primary"]}
    described_units = sorted(set(named) | set(decoys) | primaries)
    pools = {"h21b": describe_pool(models["h21b"], H21B / "axes", described_units, own_best=True),
             "h27": describe_pool(models["h27"], H27 / "axes", described_units, own_best=True)}
    gates = {name: gate(name, p) for name, p in pools.items()}
    h21b, h27 = pools["h21b"], pools["h27"]
    decomps = {}
    for row in ROWS:
        u21 = {u: c["rank_averaged"] for u, c in h21b["rows"][row]["units"].items()}
        u27 = {u: c["rank_averaged"] for u, c in h27["rows"][row]["units"].items()}
        d = decompose(u21, u27, h21b["primary"], h27["primary"], h21b["floor"]["joint"], h27["floor"]["joint"])
        d["level_timing"] = {c: level_timing(h21b["rows"][row]["units"][c], h27["rows"][row]["units"][c])
                             for c in d["common"]}
        d["reading"] = carriers(d)
        decomps[row] = d
    draws = matched_draws(args.work, described_units)
    out = {"label": LABEL, "draws": DRAWS, "seed": SEED, "roles": roles, "gate": gates, "pools": pools,
           "decomposition": decomps, "matched_size": {"draws": draws, "summary": summarize_matched(
               h21b, h27, draws, decomps)}}
    args.output.write_text(json.dumps(out, indent=1) + "\n")
    for row, d in decomps.items():
        print(row, round(d["total"], 4), d["reading"],
              round(out["matched_size"]["summary"][row]["pool_size_share"], 3))


if __name__ == "__main__":
    main()
