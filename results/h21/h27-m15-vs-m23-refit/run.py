"""Pair-bootstrap interval on m15-source's lead over m23 on the three-seed H27 pool, with m15-source, route-L8 and m23
refit on every resample. Post hoc, descriptive; protocol.md came first. Nothing tuned, nothing selected.

    PYTHONPATH=src /opt/miniconda3/bin/python results/h21/h27-m15-vs-m23-refit/run.py > results/h21/h27-m15-vs-m23-refit/run.log
"""
from __future__ import annotations

import importlib.util
import json
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]


def load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


d21 = load("d21_run", REPO / "results/h21/h27-m15-vs-m23/run.py")
d23 = load("d23_run", REPO / "results/h21/h27-m15-vs-m23-ci/run.py")
cm = load("cache_methods", REPO / "docs/research/experiments/f2d-dev-simlingo/cache_methods.py")
from score_views import (build_pool, load_model, membership, read_axes, run_unit_scores, unit_sets,  # noqa: E402
                         units_rule)

DRAWS = 2000
BOOT_SEEDS = (0, 1)
KEPT_DRAWS = 51
TERMS = d23.TERMS
METRICS = d23.METRICS


class Recipe:
    """One cache_methods.py m03 run, its settings read from the stored axis file, refit on repeated rows."""

    def __init__(self, name: str):
        settings = json.loads((d21.AXES / f"{name}.json").read_text())["settings"]
        assert settings["method"] == "m03" and len(settings["layer"]) == 1, settings
        assert not (settings["auto_layers"] or settings["also_summary"] or settings["minus"] or settings["extra"])
        self.name, self.s = name, settings
        with np.load(REPO / settings["cache"]) as cache:
            self.ids = cache["route_id"].tolist()
            self.failing = np.array([not json.loads(m)["success"] for m in cache["meta"]])
            self.block = cache[settings["site"]][:, :, settings["layer"], :].copy()

    def fit(self, counts: np.ndarray) -> list[frozenset]:
        rows = np.repeat(np.arange(len(self.ids)), counts)
        s = self.s
        x = cm.activations({s["site"]: self.block[rows]}, s["site"], [0], s["summary"])
        features = cm.standardise(cm.embed("m03", x, self.failing[rows], s["dims"], s["keep"], s["seed"]))
        axes = cm.axes_from(features, self.failing[rows], [self.ids[i] for i in rows], self.name, s["cluster"],
                            tuple(s["cuts"]), s["seed"])[:10]
        return [frozenset(a["rollouts"]) for a in axes]


def refit_views(recipes: dict[str, Recipe], counts: np.ndarray, ids: set[str]) -> tuple[dict, dict]:
    sources = {name: r.fit(counts) for name, r in recipes.items()}
    m23_labelled, _ = d21.replay(sources)
    src = d21.restrict([(a, "m15-source", i + 1) for i, a in enumerate(sources["m15-source"])], ids)
    views = d21.views(src, d21.restrict(m23_labelled, ids))
    return views, sources


def drawn(axes: list[frozenset], present: set[str]) -> list[frozenset]:
    """Stored axes restricted to the drawn routes, empties and repeats dropped (descriptive comparison only)."""
    out: list[frozenset] = []
    for a in axes:
        part = a & present
        if part and part not in out:
            out.append(part)
    return out[:10]


def run_seed(seed, model, units, recipes, stored, fixed_views, gaps, index) -> dict:
    pool = build_pool({"h27": model}, DRAWS, seed)
    weights = pool.weights["h27"]
    cache_order = [index[r] for r in recipes["m15-source"].ids]
    gap_matrix = membership(gaps, index)
    per_unit = {m: {v: np.zeros((len(units), DRAWS + 1)) for v in d23.VIEWS} for m in METRICS}
    same = {"m15-source": 0, "route-L8": 0, "m23": 0}
    draw0 = None
    for d in range(DRAWS + 1):
        counts = weights[d, cache_order].astype(int)
        views, sources = refit_views(recipes, counts, set(model.ids))
        if d == 0:
            draw0 = {"sources": sources, "m23": views["m23"]}
        else:
            present = {r for r, c in zip(recipes["m15-source"].ids, counts) if c}
            same["m15-source"] += sources["m15-source"] == drawn(stored["m15-source"], present)
            same["route-L8"] += sources["route-L8"] == drawn(stored["route-L8"], present)
            same["m23"] += views["m23"] == drawn(stored["m23"], present)
        for name, axes in views.items():
            scored = run_unit_scores(membership(axes, index), gap_matrix, weights[d:d + 1])
            for m in METRICS:
                per_unit[m][name][:, d] = scored[m][:, 0]
    refit = d23.summarise(per_unit, units)
    fixed = d23.summarise(d23.score_views_weighted(fixed_views, gaps, model.ids, weights), units)
    return {"pool": pool, "refit": refit, "fixed": fixed, "draw0": draw0,
            "share_equal_stored": {k: v / DRAWS for k, v in same.items()}}


def gates(model, units, recipes, stored, boots) -> dict:
    ids = recipes["m15-source"].ids
    assert recipes["route-L8"].ids == ids and set(ids) == set(model.ids) and len(ids) == len(model.ids)
    by_id = {r["id"]: r["failed"] for r in model.routes}
    for r in recipes.values():
        assert [by_id[i] for i in r.ids] == r.failing.tolist(), r.name
    for seed, b in boots.items():
        for name in ("m15-source", "route-L8"):
            assert b["draw0"]["sources"][name] == stored[name], (seed, name)
        assert b["draw0"]["m23"] == stored["m23"], seed
    d21_full = json.loads((d21.HERE / "results.json").read_text())["full_pool"]
    assert units == d21_full["units"], (units, d21_full["units"])
    d23_saved = json.loads((d23.HERE / "results.json").read_text())["bootstrap"]
    worst, worst_fixed = 0.0, 0.0
    for seed, b in boots.items():
        for metric in METRICS:
            for key, saved in d21_full["row"][metric].items():
                worst = max(worst, abs(b["refit"][metric]["row"][key]["point"] - saved))
            for unit, d in d21_full["per_unit"].items():
                for key, saved in d[metric].items():
                    worst = max(worst, abs(b["refit"][metric]["per_unit"][unit][key]["point"] - saved))
            t = b["refit"][metric]["_unit_draws"]
            assert np.abs(t["dropped"] + t["delay"] + t["route_L8"] - t["G"]).max() < 1e-12, (seed, metric)
            for key, v in d23_saved[str(seed)][metric]["row"].items():
                got = b["fixed"][metric]["row"][key]
                worst_fixed = max(worst_fixed, abs(got["point"] - v["point"]),
                                  *(abs(x - y) for x, y in zip(got["interval"], v["interval"])))
    assert worst < 1e-12, worst
    assert worst_fixed < 1e-12, worst_fixed
    return {"draw0_refit_equals_stored_axes": True, "draw0_equals_d21_max_abs_diff": worst,
            "cache_ids_and_failing_equal_pool": True, "terms_sum_to_G_every_draw": True, "units_equal_d21": True,
            "fixed_axes_recount_equals_d23_max_abs_diff": worst_fixed}


def against_d23(refit_row: dict, fixed_row: dict, refit_draws: dict, fixed_draws: dict) -> dict:
    out = {}
    for key in TERMS:
        r, f = refit_row[key]["interval"], fixed_row[key]["interval"]
        diff = refit_draws[key] - fixed_draws[key]
        out[key] = {"refit_label": d23.label(r), "fixed_label": d23.label(f), "same_label": d23.label(r) == d23.label(f),
                    "width_ratio": (r[1] - r[0]) / (f[1] - f[0]),
                    "refit_minus_fixed_per_draw": {"median": float(np.median(diff[1:])), "interval": d23.interval(diff)}}
    return out


def main() -> None:
    start = time.time()
    model = load_model("h27", d21.RES / "manifest.json", d21.RES / "routes.jsonl", None)
    units = unit_sets(units_rule(model)["admitted"], [])["primary"]
    recipes = {name: Recipe(name) for name in d21.SOURCES}
    stored = {name: [frozenset(a) for a in read_axes(d21.AXES / f"{name}.json")[0]] for name in d21.SOURCES + ("m23",)}
    labelled, _ = d21.replay({n: stored[n] for n in d21.SOURCES})
    ids = set(model.ids)
    fixed_views = d21.views(d21.restrict([(a, "m15-source", i + 1) for i, a in enumerate(stored["m15-source"])], ids),
                            d21.restrict(labelled, ids))
    gaps = [model.failing_slice(u) for u in units]
    index = {r: i for i, r in enumerate(model.ids)}
    boots = {seed: run_seed(seed, model, units, recipes, stored, fixed_views, gaps, index) for seed in BOOT_SEEDS}
    out = {"label": "post hoc, descriptive; protocol.md committed before this ran", "draws": DRAWS, "bar": d23.BAR,
           "routes": len(model.ids), "units": units, "gates": gates(model, units, recipes, stored, boots),
           "bootstrap": {}}
    for seed, b in boots.items():
        ra, fx = b["refit"]["rank_averaged"], b["fixed"]["rank_averaged"]
        out["bootstrap"][str(seed)] = {
            "n_pairs": b["pool"].n_pairs, "reading": d23.reading(ra["row"]),
            "descriptive": {**d23.descriptive(ra["_row_draws"]), "share_equal_stored": b["share_equal_stored"]},
            "fixed_axes_reading": d23.reading(fx["row"]),
            "against_d23": against_d23(ra["row"], fx["row"], ra["_row_draws"], fx["_row_draws"]),
            **{m: {"row": b["refit"][m]["row"], "per_unit": b["refit"][m]["per_unit"],
                   "fixed_row": b["fixed"][m]["row"]} for m in METRICS}}
    r0, r1 = (out["bootstrap"][str(s)]["reading"] for s in BOOT_SEEDS)
    out["reading"] = {**r0, "same_on_bootstrap_seed_1": r0 == r1, "clear": r0 == r1}
    out["seed0_first_draws"] = {k: boots[0]["refit"]["rank_averaged"]["_row_draws"][k][:KEPT_DRAWS].tolist()
                                for k in TERMS}
    out["seconds"] = round(time.time() - start, 1)
    (HERE / "results.json").write_text(json.dumps(out, indent=1) + "\n")
    print(f"routes {out['routes']}, pairs {boots[0]['pool'].n_pairs}, draws {DRAWS}; {out['seconds']} s")
    print("gates", out["gates"])
    for seed in BOOT_SEEDS:
        b = out["bootstrap"][str(seed)]
        for metric in METRICS:
            print(f"boot seed {seed} {metric} (refit | fixed axes):")
            for key in ("S_src", "S_m23") + TERMS:
                v, f = b[metric]["row"][key], b[metric]["fixed_row"][key]
                print(f"   {key:9s} {v['point']:+.4f} [{v['interval'][0]:+.4f}, {v['interval'][1]:+.4f}]"
                      f"   | [{f['interval'][0]:+.4f}, {f['interval'][1]:+.4f}]")
        for unit in units:
            v = b["rank_averaged"]["per_unit"][unit]
            print(f"   {unit:28s} G {v['G']['point']:+.3f} [{v['G']['interval'][0]:+.3f}, {v['G']['interval'][1]:+.3f}]"
                  f"  delay {v['delay']['point']:+.3f} [{v['delay']['interval'][0]:+.3f}, {v['delay']['interval'][1]:+.3f}]")
        print("   reading", b["reading"])
        print("   descriptive", b["descriptive"])
        print("   against D23", json.dumps(b["against_d23"]))
    print("final reading", json.dumps(out["reading"]))


if __name__ == "__main__":
    main()
