"""Selection inflation on the fresh three-seed H27 pool. Post hoc, descriptive; protocol.md was committed first.

    PYTHONPATH=src python results/h21/h27-selection-inflation/run.py > results/h21/h27-selection-inflation/run.log
"""
from __future__ import annotations

import hashlib
import json
import statistics
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path.insert(0, str(REPO / "results/h21/selection-inflation"))
import inflation  # noqa: E402  (also puts score_views on the path)
from score_views import Model, load_model, read_axes, unit_sets, units_rule  # noqa: E402

H27_RES = REPO / "results/savio/f2d-h27/res3"
H27_AXES = REPO / "results/h27/axes3"
READ3 = REPO / "results/h27/read3.json"
H21B = REPO / "results/h21/h21b"
H21B_REFIT = REPO / "results/h21/top10-secondary"
H21B_RECORDED = REPO / "results/h21/selection-inflation/inflation.json"
H27_SEEDS = ("27", "28", "29")
H21B_SEEDS = ("24", "25", "26")
READ3_ROWS = {"m23": "m23", "m40": "m40", "j09": "j09", "query-mean": "query-mean",
              "img-mean-allseq": "img-mean-allseq", "B3-behaviour": "B3_behaviour", "B3-infraction": "B3_infraction"}
H21B_REFIT_ROWS = ("query-mean", "img-mean-allseq")
BAR = 0.02


def seeds_of(model: Model) -> dict[str, str]:
    return {r["id"]: inflation.seed_of(r) for r in model.routes}


def distinct_rows(paths: dict[str, Path], model: Model, seeds: tuple[str, ...]) -> dict[str, list[list[str]]]:
    """H21b's content-distinct dedup, then the rule that a row's axes hold failing routes of every seed."""
    seed_by_id = seeds_of(model)
    failing = {r["id"] for r in model.routes if r["failed"]}
    found: dict[str, list[list[str]]] = {}
    seen: set[str] = set()
    for name, path in paths.items():
        run = read_axes(path)[0]
        digest = hashlib.sha256(json.dumps(run).encode()).hexdigest()
        if digest in seen or not run or {seed_by_id[r] for axis in run for r in axis if r in failing} != set(seeds):
            continue
        seen.add(digest)
        found[name] = run
    return found


def fold(model: Model, units: list[str], rows: dict, baselines: dict, held: str, seeds: tuple[str, ...]) -> dict:
    """inflation.fold with the seed set as a parameter."""
    selection = tuple(s for s in seeds if s != held)
    inside, outside = inflation.subset(model, selection), inflation.subset(model, (held,))
    scores = {name: (inflation.score(inside, units, run), inflation.score(outside, units, run))
              for name, run in rows.items()}
    winner = max(sorted(scores), key=lambda name: scores[name][0])
    shrink = {name: s_in - s_out for name, (s_in, s_out) in scores.items()}
    held_order = sorted(scores, key=lambda name: -scores[name][1])
    return {"held_out_seed": held, "candidates": len(scores), "winner": winner,
            "winner_in": scores[winner][0], "winner_out": scores[winner][1],
            "winner_rank_on_held_out": held_order.index(winner) + 1,
            "best_on_held_out": {"name": held_order[0], "score": scores[held_order[0]][1]},
            "winner_shrinkage": shrink[winner], "median_shrinkage": statistics.median(shrink.values()),
            "selection_inflation": shrink[winner] - statistics.median(shrink.values()),
            "baselines": {name: {"in": inflation.score(inside, units, run), "out": inflation.score(outside, units, run)}
                          for name, run in baselines.items()},
            "scores": {name: {"in": s_in, "out": s_out} for name, (s_in, s_out) in sorted(scores.items())}}


def reading(values: list[float]) -> str:
    if all(abs(v) <= BAR for v in values):
        return "near 0"
    if all(v > BAR for v in values):
        return "clearly above 0"
    return "no conclusion"


def agreement(values: list[float]) -> str:
    if all(v > BAR for v in values):
        return "disagrees"
    if any(v <= 0 for v in values) or all(abs(v) <= BAR for v in values):
        return "agrees"
    return "unclear"


def units_with_failing(model: Model, units: list[str], seeds: tuple[str, ...]) -> list[str]:
    part = inflation.subset(model, seeds)
    return [g for g in units if part.failing_slice(g)]


def row(model: Model, units: list[str], rows: dict, baselines: dict, seeds: tuple[str, ...]) -> dict:
    folds = [fold(model, units, rows, baselines, held, seeds) for held in seeds]
    for f in folds:
        selection = tuple(s for s in seeds if s != f["held_out_seed"])
        f["units_scored"] = {"in": units_with_failing(model, units, selection),
                             "out": units_with_failing(model, units, (f["held_out_seed"],))}
    values = [f["selection_inflation"] for f in folds]
    return {"units": units, "candidates": list(rows), "folds": folds, "inflation": values,
            "mean_selection_inflation": statistics.mean(values), "reading": reading(values),
            "m23_wins": sum(f["winner"] == "m23" for f in folds)}


def h27_pool() -> tuple[Model, list[str], dict, dict]:
    model = load_model("h27", H27_RES / "manifest.json", H27_RES / "routes.jsonl", None)
    assert all(inflation.SEED_SUFFIX.search(r["base_id"]) for r in model.routes), "an H27 route has no seed suffix"
    primary = unit_sets(units_rule(model)["admitted"], [])["primary"]
    paths = {p.stem: p for p in sorted(H27_AXES.glob("*.json")) if not p.name.startswith("b3_")}
    rows = distinct_rows(paths, model, H27_SEEDS)
    baselines = {name: read_axes(H27_AXES / stem)[0] for name, stem in inflation.BASELINES.items()}
    return model, primary, rows, baselines


def h27_gate(model: Model, primary: list[str], rows: dict, baselines: dict) -> dict:
    recorded = json.loads(READ3.read_text())
    assert primary == recorded["primary_units"], (primary, recorded["primary_units"])
    named = {**rows, **baselines}
    out = {}
    for name, key in READ3_ROWS.items():
        got, want = inflation.score(model, primary, named[name]), recorded["scores"]["rows"][key]["rank_averaged"]
        assert abs(got - want) < 1e-9, (name, got, want)
        out[name] = got
    return out


def h21b_pool(names: list[str]) -> tuple[Model, list[str], dict, dict]:
    model = load_model("h21b", H21B / "manifest.json", H21B / "routes.jsonl", None)
    primary = unit_sets(units_rule(model)["admitted"], [])["primary"]
    paths = {name: (H21B_REFIT if name in H21B_REFIT_ROWS else H21B / "axes") / f"{name}.json" for name in names}
    rows = distinct_rows(paths, model, H21B_SEEDS)
    baselines = {name: read_axes(H21B / "axes" / stem)[0] for name, stem in inflation.BASELINES.items()}
    return model, primary, rows, baselines


def h21b_gate(model: Model, primary: list[str], rows: dict, baselines: dict) -> dict:
    named = {**rows, **baselines}
    top10 = json.loads((H21B_REFIT / "top10.json").read_text())["h21b"]["rows"]
    recorded = {**inflation.RECORDED_FULL_POOL, **{n: top10[n]["rank_averaged"]["score"] for n in H21B_REFIT_ROWS}}
    out = {}
    for name, want in recorded.items():
        got = inflation.score(model, primary, named[name])
        assert abs(got - want) < (1e-9 if name in H21B_REFIT_ROWS else 5e-5), (name, got, want)
        out[name] = got
    return out


def recorded_h21b() -> dict:
    saved = json.loads(H21B_RECORDED.read_text())["content_distinct_rescore_primary"]
    return {"source": str(H21B_RECORDED.relative_to(REPO)), "candidates": saved["folds"][0]["candidates"],
            "folds": [{k: f[k] for k in ("held_out_seed", "winner", "winner_in", "winner_out",
                                         "winner_rank_on_held_out", "selection_inflation")} for f in saved["folds"]],
            "mean_selection_inflation": saved["mean_selection_inflation"]}


def show(name: str, result: dict) -> None:
    for f in result["folds"]:
        print(f"{name:20s} held {f['held_out_seed']}: winner {f['winner']:16s} in {f['winner_in']:.3f} "
              f"out {f['winner_out']:.3f} rank {f['winner_rank_on_held_out']}/{f['candidates']} "
              f"median shrink {f['median_shrinkage']:+.3f} inflation {f['selection_inflation']:+.3f}")
    print(f"{name:20s} mean {result['mean_selection_inflation']:+.3f} reading: {result['reading']}")


def main() -> None:
    model, primary, rows, baselines = h27_pool()
    print(f"{len(rows)} H27 candidates (content-distinct): {', '.join(rows)}")
    gate_h27 = h27_gate(model, primary, rows, baselines)
    m21, primary21, rows21, baselines21 = h21b_pool(list(rows))
    assert list(rows21) == list(rows), (list(rows21), list(rows))
    gate_h21b = h21b_gate(m21, primary21, rows21, baselines21)
    print("gates passed: H27 full-pool scores equal read3.json; H21b matched rows equal their records")
    results = {"h27_primary": row(model, primary, rows, baselines, H27_SEEDS),
               "h27_reports_units": row(model, inflation.REPORTS_UNITS, rows, baselines, H27_SEEDS),
               "h21b_matched": row(m21, primary21, rows21, baselines21, H21B_SEEDS)}
    for name, result in results.items():
        show(name, result)
    call = agreement(results["h27_primary"]["inflation"])
    print(f"H27 against H21b: {call}")
    out = {"label": "post hoc, exploratory, descriptive; protocol.md committed before this ran",
           "pool": {"routes": len(model.routes), "failing": sum(r["failed"] for r in model.routes),
                    "failing_by_seed": {s: sum(r["failed"] for r in inflation.subset(model, (s,)).routes)
                                        for s in H27_SEEDS}},
           "bar": BAR, "gates": {"h27_full_pool": gate_h27, "h21b_full_pool": gate_h21b},
           "rows": results, "agreement": call, "h21b_recorded": recorded_h21b()}
    (HERE / "results.json").write_text(json.dumps(out, indent=1) + "\n")


if __name__ == "__main__":
    main()
