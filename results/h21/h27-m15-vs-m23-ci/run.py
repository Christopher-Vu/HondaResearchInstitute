"""Pair-bootstrap interval on m15-source's lead over m23 (and its three parts) on the three-seed H27 pool.
Post hoc, descriptive; protocol.md came first. Stored axes only; nothing refit, nothing selected.

    PYTHONPATH=src /opt/miniconda3/bin/python results/h21/h27-m15-vs-m23-ci/run.py > results/h21/h27-m15-vs-m23-ci/run.log
"""
from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
D21_DIR = REPO / "results/h21/h27-m15-vs-m23"
SPEC = importlib.util.spec_from_file_location("d21_run", D21_DIR / "run.py")
d21 = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(d21)
from score_views import (AXIS_BUDGET, first_distinct, load_model, membership, read_axes,  # noqa: E402
                         run_unit_scores, unit_sets, units_rule, build_pool)

DRAWS = 2000
BOOT_SEEDS = (0, 1)
BAR = 0.02
VIEWS = ("src", "kept", "slots", "m23")
TERMS = ("G", "dropped", "delay", "route_L8")
METRICS = ("rank_averaged", "top10")
KEPT_DRAWS = 51


def decompose(s: dict[str, np.ndarray]) -> dict[str, np.ndarray]:
    return {"S_src": s["src"], "S_kept": s["kept"], "S_slots": s["slots"], "S_m23": s["m23"],
            "G": s["src"] - s["m23"], "dropped": s["src"] - s["kept"], "delay": s["kept"] - s["slots"],
            "route_L8": s["slots"] - s["m23"]}


def score_views_weighted(views: dict[str, list[frozenset]], gaps: list[frozenset], ids: list[str],
                         weights: np.ndarray) -> dict[str, dict[str, np.ndarray]]:
    """metric -> view -> (units, draws) scores, every view on the same weights."""
    index = {r: i for i, r in enumerate(ids)}
    gap_matrix = membership(gaps, index)
    out: dict[str, dict[str, np.ndarray]] = {m: {} for m in METRICS}
    for name, axes in views.items():
        scored = run_unit_scores(membership(axes, index), gap_matrix, weights)
        for metric in METRICS:
            out[metric][name] = scored[metric]
    return out


def label(interval: list[float]) -> str:
    lo, hi = interval
    return "above 0" if lo > 0 else "below 0" if hi < 0 else "includes 0"


def interval(x: np.ndarray) -> list[float]:
    return [float(np.percentile(x[1:], 2.5)), float(np.percentile(x[1:], 97.5))]


def summarise(per_unit: dict[str, dict[str, np.ndarray]], units: list[str]) -> dict:
    """per_unit: metric -> view -> (units, draws). Returns row and per-unit point + interval per key."""
    out = {}
    for metric in METRICS:
        unit_terms = decompose({v: per_unit[metric][v] for v in VIEWS})
        row_terms = {k: v.mean(axis=0) for k, v in unit_terms.items()}
        row = {k: {"point": float(v[0]), "interval": interval(v)} for k, v in row_terms.items()}
        units_out = {u: {k: {"point": float(v[i, 0]), "interval": interval(v[i])} for k, v in unit_terms.items()}
                     for i, u in enumerate(units)}
        out[metric] = {"row": row, "per_unit": units_out, "_row_draws": row_terms, "_unit_draws": unit_terms}
    return out


def descriptive(row_draws: dict[str, np.ndarray]) -> dict:
    boot = {k: v[1:] for k, v in row_draws.items()}
    stack = np.stack([boot[t] for t in ("dropped", "delay", "route_L8")])
    return {"share_G_above_bar": float((boot["G"] > BAR).mean()),
            "share_G_above_0": float((boot["G"] > 0).mean()),
            "share_delay_largest_term": float((stack.argmax(axis=0) == 1).mean())}


def reading(row: dict) -> dict:
    g = row["G"]["interval"]
    lead = "shown" if g[0] > 0 else "reversed" if g[1] < 0 else "not shown"
    terms = {t: label(row[t]["interval"]) for t in ("dropped", "delay", "route_L8")}
    return {"lead": lead, "terms": terms, "delay_shown": terms["delay"] == "above 0"}


def gates(model, units, views, sources, stored_m23, boots) -> dict:
    d21_full = json.loads((D21_DIR / "results.json").read_text())["full_pool"]
    assert [u for u in units] == d21_full["units"], (units, d21_full["units"])
    assert views["src"] == first_distinct(sources["m15-source"])[:AXIS_BUDGET], "restrict is not a no-op (src)"
    assert views["m23"] == first_distinct(stored_m23)[:AXIS_BUDGET], "restrict is not a no-op (m23)"
    worst = 0.0
    for seed, b in boots.items():
        for metric in METRICS:
            for key, saved in d21_full["row"][metric].items():
                worst = max(worst, abs(b[metric]["row"][key]["point"] - saved))
            for unit, d in d21_full["per_unit"].items():
                for key, saved in d[metric].items():
                    worst = max(worst, abs(b[metric]["per_unit"][unit][key]["point"] - saved))
            t = b[metric]["_unit_draws"]
            assert np.abs(t["dropped"] + t["delay"] + t["route_L8"] - t["G"]).max() < 1e-12, (seed, metric)
    assert worst < 1e-12, worst
    return {"draw0_equals_d21_max_abs_diff": worst, "restrict_is_noop": True, "terms_sum_to_G_every_draw": True,
            "units_equal_d21": True}


def main() -> None:
    model = load_model("h27", d21.RES / "manifest.json", d21.RES / "routes.jsonl", None)
    units = unit_sets(units_rule(model)["admitted"], [])["primary"]
    sources = {name: [frozenset(a) for a in read_axes(d21.AXES / f"{name}.json")[0]] for name in d21.SOURCES}
    stored_m23 = [frozenset(a) for a in read_axes(d21.AXES / "m23.json")[0]]
    m23_labelled, _ = d21.replay(sources)
    ids = set(model.ids)
    src = d21.restrict([(a, "m15-source", i + 1) for i, a in enumerate(sources["m15-source"])], ids)
    views = d21.views(src, d21.restrict(m23_labelled, ids))
    gaps = [model.failing_slice(u) for u in units]
    boots = {}
    for seed in BOOT_SEEDS:
        pool = build_pool({"h27": model}, DRAWS, seed)
        boots[seed] = summarise(score_views_weighted(views, gaps, model.ids, pool.weights["h27"]), units)
        boots[seed]["n_pairs"] = pool.n_pairs
    out = {"label": "post hoc, descriptive; protocol.md committed before this ran", "draws": DRAWS, "bar": BAR,
           "routes": len(model.ids), "units": units,
           "gates": gates(model, units, views, sources, stored_m23, boots), "bootstrap": {}}
    for seed, b in boots.items():
        ra = b["rank_averaged"]
        out["bootstrap"][str(seed)] = {
            "n_pairs": b["n_pairs"], "reading": reading(ra["row"]), "descriptive": descriptive(ra["_row_draws"]),
            **{m: {"row": b[m]["row"], "per_unit": b[m]["per_unit"]} for m in METRICS}}
    r0, r1 = (out["bootstrap"][str(s)]["reading"] for s in BOOT_SEEDS)
    out["reading"] = {**r0, "same_on_bootstrap_seed_1": r0 == r1, "clear": r0 == r1}
    out["seed0_first_draws"] = {k: boots[0]["rank_averaged"]["_row_draws"][k][:KEPT_DRAWS].tolist() for k in TERMS}
    (HERE / "results.json").write_text(json.dumps(out, indent=1) + "\n")
    print(f"routes {out['routes']}, pairs {boots[0]['n_pairs']}, draws {DRAWS}; gates {out['gates']}")
    for seed in BOOT_SEEDS:
        b = out["bootstrap"][str(seed)]
        for metric in METRICS:
            print(f"boot seed {seed} {metric}:")
            for key in ("S_src", "S_m23") + TERMS:
                v = b[metric]["row"][key]
                print(f"   {key:9s} {v['point']:+.4f} [{v['interval'][0]:+.4f}, {v['interval'][1]:+.4f}]")
        for unit in units:
            v = b["rank_averaged"]["per_unit"][unit]
            print(f"   {unit:28s} G {v['G']['point']:+.3f} [{v['G']['interval'][0]:+.3f}, {v['G']['interval'][1]:+.3f}]"
                  f"  delay {v['delay']['point']:+.3f} [{v['delay']['interval'][0]:+.3f}, {v['delay']['interval'][1]:+.3f}]")
        print("   reading", b["reading"], "descriptive", b["descriptive"])
    print("final reading", json.dumps(out["reading"]))


if __name__ == "__main__":
    main()
