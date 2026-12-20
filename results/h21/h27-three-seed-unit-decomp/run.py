"""D37: per-unit decomposition of m23's floor-ratio change from H21b to the three-seed H27 pool (protocol.md,
committed first). Post hoc, descriptive: it changes no locked reading and selects no method.

    PYTHONPATH=src /opt/miniconda3/bin/python results/h21/h27-three-seed-unit-decomp/run.py

Reuses h27-unit-decomp's decomposition, D27's gates and labels and floor-ratio-ci's bootstrap, imported unchanged.
New here: the j09 row, rank keep, leave-one-unit-out ratios and per-draw decomposition terms.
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
LABEL = "post hoc, descriptive; protocol results/h21/h27-three-seed-unit-decomp/protocol.md"
READ_ROWS = ("m23", "m40", "j09")
TOP = 3
FLOOR_DRAWS, FLOOR_SEED = 2000, 0
PEDESTRIANS = "F2D_PedestriansOnRoad"
TOL = 1e-9


def load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


robust = load("h27_three_seed_robust", REPO / "results/h21/h27-three-seed-robust/run.py")
frc, unit_decomp = robust.frc, robust.unit_decomp
from chance import method_free_floor, real_pool  # noqa: E402
from score_views import first_distinct, load_model, membership, read_axes, run_unit_scores, unit_sets, units_rule  # noqa: E402

ROWS = {**unit_decomp.ROWS, "j09": "j09"}
POOLS = {"h21b": {"res": unit_decomp.H21B, "axes": unit_decomp.H21B / "axes"},
         "h27": robust.TWO, "h27x3": robust.THREE}


def close(a: float, b: float) -> bool:
    return abs(a - b) < TOL


# Pure pieces (tested) -----------------------------------------------------------------------------------------------

def add_row(described: dict, per_unit: dict) -> dict:
    """The describe_pool arithmetic for a row it does not score: shares, unit ratios, score and ratio."""
    primary, floors = described["primary"], described["floor"]
    total = sum(per_unit[u]["rank_averaged"] for u in primary)
    for unit, cell in per_unit.items():
        cell["unit_floor"] = floors["at_joint_size"][unit]
        cell["unit_ratio"] = cell["rank_averaged"] / cell["unit_floor"] if cell["unit_floor"] else None
        cell["share"] = cell["rank_averaged"] / total if unit in primary else None
    score = total / len(primary)
    return {"score": score, "ratio": score / floors["joint"], "units": per_unit}


def unit_ranking(terms: dict[str, float]) -> list[str]:
    """Unit terms by |term|, largest first; the floor is not a unit. Ties keep name order."""
    units = sorted(k for k in terms if k != "floor")
    return sorted(units, key=lambda u: -abs(terms[u]))


def rank_keep(two: dict[str, float], three: dict[str, float], top: int = TOP) -> dict:
    """R1: the two-seed top units by |term| and their rank among the three-seed unit terms."""
    ranked_two, ranked_three = unit_ranking(two), unit_ranking(three)
    units = []
    for rank, unit in enumerate(ranked_two[:top], start=1):
        new = ranked_three.index(unit) + 1 if unit in ranked_three else None
        units.append({"unit": unit, "two_seed_rank": rank, "three_seed_rank": new,
                      "two_seed_term": two[unit], "three_seed_term": three.get(unit),
                      "keeps": new == rank})
    if not units[0]["keeps"]:
        reading = "changes"
    else:
        reading = "keeps" if all(u["keeps"] for u in units) else "top keeps"
    return {"reading": reading, "units": units, "three_seed_order": ranked_three}


def louo_reading(full_difference: float, by_unit: dict[str, dict]) -> dict:
    """R2: does the sign of three seeds minus H21b survive removing each unit?"""
    sign = np.sign(full_difference)
    rests_on = sorted(u for u, c in by_unit.items() if np.sign(c["difference"]) != sign)
    at_or_below_one = sorted(u for u, c in by_unit.items() if c["three_seed"] <= 1)
    return {"reading": "sign holds" if not rests_on else "sign rests on", "rests_on": rests_on,
            "three_seed_at_or_below_1": at_or_below_one}


def draw_terms(u21: dict[str, np.ndarray], u27: dict[str, np.ndarray], p21: list[str], p27: list[str],
               f21: np.ndarray, f27: np.ndarray) -> tuple[dict[str, np.ndarray], np.ndarray]:
    """unit_decomp.decompose applied in every draw; returns each term's per-draw array and the per-draw total."""
    draws = len(f21)
    per = [unit_decomp.decompose({u: v[b] for u, v in u21.items()}, {u: v[b] for u, v in u27.items()}, p21, p27,
                                 float(f21[b]), float(f27[b])) for b in range(draws)]
    terms = {k: np.array([d["terms"][k] for d in per]) for k in per[0]["terms"]}
    return terms, np.array([d["total"] for d in per])


def term_summary(term: np.ndarray, total: np.ndarray, top_unit: np.ndarray, unit: str, total_label: str) -> dict:
    """R3 for one term: its interval and label, the share's interval and whether it is read."""
    summary = frc.summary(term)
    with np.errstate(divide="ignore", invalid="ignore"):
        share = term / total
    finite = np.isfinite(share[1:])
    share_summary = {"point": float(share[0]), "median": float(np.median(share[1:][finite])),
                     "interval": [float(np.percentile(share[1:][finite], 2.5)),
                                  float(np.percentile(share[1:][finite], 97.5))],
                     "non_finite_draws": int((~finite).sum())}
    read = total_label in ("above", "below")
    return {"term": summary, "label": robust.label(summary["interval"], 0, robust.RATIO_EDGE),
            "share": share_summary, "share_read": read,
            "share_note": None if read else "not read: the total's interval includes 0",
            "same_sign_as_point": float(np.mean(np.sign(term[1:]) == np.sign(term[0]))),
            "largest_unit_term_in": float(np.mean(top_unit[1:] == unit))}


# Pools --------------------------------------------------------------------------------------------------------------

def models() -> dict:
    return {name: load_model(name, p["res"] / "manifest.json", p["res"] / "routes.jsonl", None)
            for name, p in POOLS.items()}


def describe(models_: dict, units: list[str]) -> dict:
    pools = {}
    for name, model in models_.items():
        described = unit_decomp.describe_pool(model, POOLS[name]["axes"], units, own_best=True)
        per_unit = unit_decomp.unit_scores(model, POOLS[name]["axes"] / "j09.json", sorted(described["rows"]["m23"]["units"]))
        described["rows"]["j09"] = add_row(described, per_unit)
        pools[name] = described
    return pools


def decompositions(ref: dict, new: dict) -> dict:
    out = {}
    for row in ROWS:
        u_ref = {u: c["rank_averaged"] for u, c in ref["rows"][row]["units"].items()}
        u_new = {u: c["rank_averaged"] for u, c in new["rows"][row]["units"].items()}
        d = unit_decomp.decompose(u_ref, u_new, ref["primary"], new["primary"], ref["floor"]["joint"],
                                  new["floor"]["joint"])
        d["level_timing"] = {c: unit_decomp.level_timing(ref["rows"][row]["units"][c], new["rows"][row]["units"][c])
                             for c in d["common"]}
        d["reading"] = unit_decomp.carriers(d)
        out[row] = d
    return out


def gates(pools: dict, decomp: dict, d27: dict) -> dict:
    recorded = json.loads((REPO / "results/h21/h27-unit-decomp/decomp.json").read_text())
    unit_decomp.gate("h21b", pools["h21b"])
    unit_decomp.gate("h27", pools["h27"])
    robust.gate_three(pools["h27x3"])
    four = list(unit_decomp.ROWS)

    def only(rows: dict) -> dict:
        return {r: rows[r] for r in four}

    def pool4(p: dict) -> dict:
        return {**p, "rows": only(p["rows"])}

    g1 = (all(robust.same_numbers(pool4(pools[p]), recorded["pools"][p]) for p in ("h21b", "h27"))
          and robust.same_numbers(only(decomp["h21b_to_two_seed"]), recorded["decomposition"]))
    g2 = (robust.same_numbers(pool4(pools["h27x3"]), d27["C"]["pools"]["h27x3"])
          and robust.same_numbers(only(decomp["h21b_to_three_seed"]), d27["C"]["decomposition"]["h21b_to_three_seed"])
          and close(pools["h27x3"]["rows"]["m23"]["ratio"], d27["C"]["pools"]["h27x3"]["rows"]["m23"]["ratio"]))
    h21b_check = json.loads((REPO / "results/h21/rescore-final/h21b-check/score-seed0.json").read_text())
    read2 = json.loads((REPO / "results/h27/read.json").read_text())
    read3 = json.loads(robust.READ3.read_text())
    j09 = {"h21b": h21b_check["unit_sets"]["primary"]["rows"]["j09"]["rank_averaged"],
           "h27": read2["scores"]["rows"]["j09"]["rank_averaged"],
           "h27x3": read3["scores"]["rows"]["j09"]["rank_averaged"]}
    g3 = (all(close(pools[p]["rows"]["j09"]["score"], v) for p, v in j09.items())
          and all(close(pools["h27x3"]["rows"]["j09"]["units"][u]["rank_averaged"],
                        read3["scores"]["rows"]["j09"]["per_unit"][f"h27:{u}"]) for u in pools["h27x3"]["primary"]))
    out = {"G1_two_seed_per_unit": g1, "G2_d27_three_seed": g2, "G3_j09": g3}
    if not all(out.values()):
        raise SystemExit(f"gate failed: {out}")
    return out


# Leave one unit out ------------------------------------------------------------------------------------------------

def louo(models_: dict, pools: dict, full_difference: dict) -> dict:
    three, h21b = pools["h27x3"], pools["h21b"]
    assert set(three["primary"]) <= set(h21b["primary"]), "a three-seed unit is not primary on H21b"
    floors = {}
    for name in ("h27x3", "h21b"):
        primary = pools[name]["primary"]
        joint = method_free_floor(real_pool(models_[name], primary)["failing_gaps"], FLOOR_DRAWS, FLOOR_SEED)
        assert close(joint["best_size_mean"], pools[name]["floor"]["joint"]), ("G5", name)
        for unit in three["primary"]:
            rest = [u for u in primary if u != unit]
            f = method_free_floor(real_pool(models_[name], rest)["failing_gaps"], FLOOR_DRAWS, FLOOR_SEED)
            floors[(name, unit)] = {"floor": f["best_size_mean"], "best_size": f["best_size"]}
    out = {"floors": {f"{n}:{u}": v for (n, u), v in floors.items()}, "rows": {}}
    for row in ROWS:
        by_unit = {}
        for unit in three["primary"]:
            cell = {}
            for name, key in (("h27x3", "three_seed"), ("h21b", "h21b")):
                rest = [u for u in pools[name]["primary"] if u != unit]
                score = float(np.mean([pools[name]["rows"][row]["units"][u]["rank_averaged"] for u in rest]))
                cell[key] = score / floors[(name, unit)]["floor"]
            cell["difference"] = cell["three_seed"] - cell["h21b"]
            by_unit[unit] = cell
        out["rows"][row] = {"full": {"three_seed": three["rows"][row]["ratio"], "h21b": h21b["rows"][row]["ratio"],
                                     "difference": full_difference[row]},
                            "by_unit": by_unit, "reading": louo_reading(full_difference[row], by_unit)}
    return out


# Bootstrap ---------------------------------------------------------------------------------------------------------

def per_draw_units(model, weights: np.ndarray, axes_path: Path, units: list[str]) -> dict[str, np.ndarray]:
    index = {r: i for i, r in enumerate(model.ids)}
    (run,) = read_axes(axes_path)
    distinct = first_distinct([frozenset(r for r in axis if r in index) for axis in run])
    gaps = membership([model.failing_slice(u) for u in units], index)
    scores = run_unit_scores(membership(distinct, index), gaps, weights)["rank_averaged"]
    return dict(zip(units, scores))


def bootstrap_terms(pools: dict, decomp_three: dict, d27: dict) -> dict:
    three_summary, three = frc.bootstrap(robust.THREE)
    h21b_summary, h21b = frc.bootstrap(frc.H21B)
    g4 = {"three_seed_summary": robust.same_numbers(three_summary, d27["A"]["three_seed"]),
          "h21b_summary": robust.same_numbers(h21b_summary, d27["A"]["h21b"])}
    robust.assert_paired(three["model"], h21b["model"])
    assert three["units"] == pools["h27x3"]["primary"] and h21b["units"] == pools["h21b"]["primary"]
    out = {"rows": {}}
    for row, stem in ROWS.items():
        u27 = per_draw_units(three["model"], three["weights"], POOLS["h27x3"]["axes"] / f"{stem}.json", three["units"])
        u21 = per_draw_units(h21b["model"], h21b["weights"], POOLS["h21b"]["axes"] / f"{stem}.json", h21b["units"])
        terms, total = draw_terms(u21, u27, h21b["units"], three["units"], h21b["floors"], three["floors"])
        point = decomp_three[row]
        g4[f"{row}_draw0"] = (close(total[0], point["total"])
                              and all(close(terms[k][0], v) for k, v in point["terms"].items()))
        if row in frc.ROWS:
            for draws, unit_arrays in ((three, u27), (h21b, u21)):
                ratio = np.mean([unit_arrays[u] for u in draws["units"]], axis=0) / draws["floors"]
                g4[f"{row}_ratio_draws_{'three' if draws is three else 'h21b'}"] = bool(
                    np.all(np.abs(ratio - draws["ratios"][row]) < TOL))
            g4[f"{row}_total"] = robust.same_numbers(frc.summary(total), d27["A"]["rows"][row]["three_minus_h21b"])
        units = unit_ranking(point["terms"])
        magnitudes = np.stack([np.abs(terms[u]) for u in units])
        top_unit = np.array(units)[np.argmax(magnitudes, axis=0)]
        total_summary = frc.summary(total)
        total_label = robust.label(total_summary["interval"], 0, robust.RATIO_EDGE)
        out["rows"][row] = {"total": total_summary, "total_label": total_label, "top": units[:TOP],
                            "terms": {u: term_summary(terms[u], total, top_unit, u, total_label) for u in units},
                            "floor_term": frc.summary(terms["floor"])}
    if not all(g4.values()):
        raise SystemExit(f"G4 failed: {g4}")
    out["gates"] = g4
    return out


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--output", type=Path, default=HERE / "results.json")
    args = parser.parse_args()
    d27 = json.loads((REPO / "results/h21/h27-three-seed-robust/results.json").read_text())
    models_ = models()
    units = d27["C"]["described_units"]
    primaries = {u for m in models_.values() for u in unit_sets(units_rule(m)["admitted"], [])["primary"]}
    assert primaries <= set(units)
    pools = describe(models_, units)
    decomp = {"h21b_to_two_seed": decompositions(pools["h21b"], pools["h27"]),
              "h21b_to_three_seed": decompositions(pools["h21b"], pools["h27x3"])}
    gate = gates(pools, decomp, d27)
    print("gates", json.dumps(gate), flush=True)
    r1 = {row: rank_keep(decomp["h21b_to_two_seed"][row]["terms"], decomp["h21b_to_three_seed"][row]["terms"])
          for row in ROWS}
    print("R1", json.dumps({r: c["reading"] for r, c in r1.items()}), flush=True)
    r2 = louo(models_, pools, {row: decomp["h21b_to_three_seed"][row]["total"] for row in ROWS})
    print("R2", json.dumps({r: c["reading"] for r, c in r2["rows"].items()}), flush=True)
    r3 = bootstrap_terms(pools, decomp["h21b_to_three_seed"], d27)
    print("R3", json.dumps({r: {"total": c["total_label"], **{u: c["terms"][u]["label"] for u in c["top"]}}
                            for r, c in r3["rows"].items()}), flush=True)
    m23_ped = r3["rows"]["m23"]["terms"][PEDESTRIANS]["label"]
    findings = {"m23_pedestrians_term_label": m23_ped,
                "m23_sign_rests_on_pedestrians": PEDESTRIANS in r2["rows"]["m23"]["reading"]["rests_on"]}
    findings["add_line"] = m23_ped != "above" or findings["m23_sign_rests_on_pedestrians"]
    print("findings", json.dumps(findings), flush=True)
    out = {"label": LABEL, "draws": frc.DRAWS, "seed": 0, "ratio_edge": robust.RATIO_EDGE, "top": TOP,
           "read_rows": list(READ_ROWS), "described_units": units, "gates": {**gate, "G4": r3.pop("gates"), "G5": True},
           "pools": pools, "decomposition": decomp, "R1_rank_keep": r1, "R2_leave_one_unit_out": r2,
           "R3_term_intervals": r3, "findings_rule": findings}
    args.output.write_text(json.dumps(out, indent=1) + "\n")


if __name__ == "__main__":
    main()
