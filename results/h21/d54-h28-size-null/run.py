"""D54 (post hoc, descriptive): H28's caption row on P5 against random relabellings of its own groups, sizes kept per seed.

Protocol docs/research/experiments/d54-h28-size-null/protocol.md (2e25a8c4), committed before this file. Loading is D52's
load_pool; scoring is score_views.model_row_scores, the locked scorer; the per-unit split is D46's median_run_unit_scores; B1
random is chance.py's method_free_floor, as H28 computes it. Nothing is refit, and nothing here can change H28's locked not_shown.

    OMP_NUM_THREADS=2 PYTHONPATH=src nice -n 10 /opt/miniconda3/bin/python results/h21/d54-h28-size-null/run.py
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


d52 = load_module("d52_h28_seed_count", REPO / "results/h21/d52-h28-seed-count/run.py")
d46, h27, views = d52.d46, d52.h27, d52.views

PROTOCOL = REPO / "docs/research/experiments/d54-h28-size-null/protocol.md"
PROTOCOL_COMMIT = "2e25a8c4"
LABEL = "post hoc, descriptive; cannot change H28's locked not_shown; not a significance test"
METRICS = ("rank_averaged", "top10")
NULL_DRAWS, GENERATOR_SEED = 10_000, 54
DRAWS, POOL_SEED, TOL, SPLIT_TOL, EPS = h27.DRAWS, 0, 1e-4, 1e-12, 1e-12
QUANTILES = (0.5, 2.5, 5, 25, 50, 75, 95, 97.5, 99.5)
NONE = -1


def seed_labels(run: list, model) -> dict[int, tuple[list[str], np.ndarray]]:
    """Per seed, its failing routes in pool order and each one's group place in the run (NONE if no group holds it)."""
    failing = {r["id"]: r["seed"] for r in model.routes if r["failed"]}
    place = {}
    for g, axis in enumerate(run):
        for r in axis:
            assert r in failing, f"{r} is not a failing route of the pool"
            assert r not in place, f"{r} is in two groups of one run"
            place[r] = g
    ids = {}
    for r, seed in failing.items():
        ids.setdefault(seed, []).append(r)
    return {seed: (members, np.array([place.get(r, NONE) for r in members])) for seed, members in sorted(ids.items())}


def relabel(runs: list, model, rng: np.random.Generator | None = None) -> list:
    """Each run with its labels shuffled within seed, one permutation per seed in ascending order; rng None shuffles nothing."""
    out = []
    for run in runs:
        groups = [[] for _ in run]
        for members, labels in seed_labels(run, model).values():
            for r, g in zip(members, labels if rng is None else rng.permutation(labels)):
                if g != NONE:
                    groups[g].append(r)
        out.append(groups)
    return out


def point(model) -> np.ndarray:
    """The first row of build_pool's weights: every route counted once."""
    return np.ones((1, len(model.ids)))


def b1_random(model, units: list[str]) -> dict[str, float]:
    failing = h27.real_pool(model, units)["failing_gaps"]
    return {m: h27.method_free_floor(failing, DRAWS, POOL_SEED, metric=m)["best_size_mean"] for m in METRICS}


def gate(model, runs: dict, units: list[str]) -> dict:
    """The protocol's gate: the unshuffled caption row, its lead over B3-behaviour, B3-behaviour and B1 random against H28."""
    read = json.loads((d46.H28 / "read-s27-31.json").read_text())
    order_free = json.loads((d46.H28 / "order-free-s27-31.json").read_text())
    weights = h27.build_pool({"h28": model}, DRAWS, POOL_SEED).weights["h28"]
    caption = views.model_row_scores(model, weights, relabel(runs["caption"], model), units)
    behaviour = views.model_row_scores(model, weights, runs["B3_behaviour"], units)
    lead = views.contrast(caption["rank_averaged"]["score"], behaviour["rank_averaged"]["score"])
    stored_lead = read["caption_minus"]["B3_behaviour"]
    floors = b1_random(model, units)
    checks = {f"caption {m}": (float(caption[m]["score"][0]), read["rows"]["caption"][m]) for m in METRICS}
    checks |= {f"B3_behaviour {m}": (float(behaviour[m]["score"][0]), read["rows"]["B3_behaviour"][m]) for m in METRICS}
    checks |= {f"lead {k}": (a, b) for k, a, b in zip(("delta", "low", "high"), [lead["delta"], *lead["interval"]],
                                                      [stored_lead["delta"], *stored_lead["interval"]])}
    checks |= {"B1 rank_averaged": (floors["rank_averaged"], read["floor"]),
               "B1 top10": (floors["top10"], order_free["top10"]["floor"])}
    by_check = {name: abs(a - b) for name, (a, b) in checks.items()}
    failed = [name for name, d in by_check.items() if d > TOL]
    if failed:
        raise SystemExit(f"gate failed, nothing reported: {failed} {by_check}")
    return {"largest_difference": max(by_check.values()), "values_checked": len(by_check), "by_check": by_check,
            "lead": lead, "caption": {m: float(caption[m]["score"][0]) for m in METRICS},
            "B3_behaviour": {m: float(behaviour[m]["score"][0]) for m in METRICS}, "B1_random": floors}


def scored_point(model, runs: list, units: list[str]) -> dict:
    """At the point, per metric: the row score, each run's mean over units, and (rank-averaged) the per-unit split."""
    scored = views.model_row_scores(model, point(model), runs, units)
    out = {}
    for m in METRICS:
        per_run = scored[m]["per_run_point"]
        out[m] = {"row": float(scored[m]["score"][0]), "runs": per_run.mean(axis=1),
                  "units": d46.median_run_unit_scores(per_run[:, :, None])[:, 0]}
        assert abs(out[m]["units"].mean() - out[m]["row"]) < SPLIT_TOL, "per-unit split does not add up to the row"
    return out


def null_draws(model, runs: list, units: list[str]) -> dict:
    rng = np.random.default_rng(GENERATOR_SEED)
    out = {m: {"row": np.empty(NULL_DRAWS), "runs": np.empty((NULL_DRAWS, len(runs))),
               "units": np.empty((NULL_DRAWS, len(units)))} for m in METRICS}
    for d in range(NULL_DRAWS):
        scored = scored_point(model, relabel(runs, model, rng), units)
        for m in METRICS:
            for part in ("row", "runs", "units"):
                out[m][part][d] = scored[m][part]
    return out


def distribution(x: np.ndarray) -> dict:
    return {"mean": float(x.mean()), "sd": float(x.std()), "min": float(x.min()), "max": float(x.max()),
            "quantiles": {str(q): float(np.percentile(x, q)) for q in QUANTILES}}


def place_word(p: float) -> str:
    if p == 0:
        return "above every null draw"
    if p < 0.025:
        return "in the null's top tail"
    return "inside the null" if p <= 0.975 else "below the null"


def share_word(s: float) -> str:
    if s < 0.025:
        return "sizes alone almost never beat behaviour"
    return "sizes alone beat behaviour in a minority of draws" if s < 0.5 else "sizes alone beat behaviour in most draws"


def answer(p: float, s: float) -> str:
    if p < 0.025:
        return "the lead does not come from the sizes" if s < 0.5 else "sizes alone beat behaviour, and the members add more"
    if s >= 0.5:
        return "the lead comes from the sizes"
    return "the caption row is not told apart from its size-matched null, which mostly scores below behaviour"


def place(null: np.ndarray, value: float) -> dict:
    p = float(np.mean(null >= value - EPS))
    return {"value": value, "share_at_or_above": p, "share_strictly_above": float(np.mean(null > value + EPS)),
            "at_or_above_count": int(np.sum(null >= value - EPS)), "word": place_word(p)}


def metric_reading(real: dict, null: dict, behaviour: float, b1: float) -> dict:
    places = {"caption": place(null["row"], real["row"]), "B3_behaviour": place(null["row"], behaviour),
              "B1_random": place(null["row"], b1)}
    beat = places["B3_behaviour"]["share_strictly_above"]
    median = float(np.median(null["row"]))
    return {"null": distribution(null["row"]), "places": places,
            "share_beating_B3_behaviour": {"share": beat, "count": int(np.sum(null["row"] > behaviour + EPS)),
                                           "word": share_word(beat)},
            "lead": real["row"] - behaviour, "members_part": real["row"] - median, "sizes_part": median - behaviour,
            "times_random": {"null_median": median / b1, "caption": real["row"] / b1}}


def per_run(real: dict, null: dict) -> list[dict]:
    out = []
    for i, score in enumerate(real["runs"]):
        x = null["runs"][:, i]
        out.append({"run": i, "real": float(score), **{k: v for k, v in place(x, float(score)).items() if k != "value"},
                    "null_quantiles": {str(q): float(np.percentile(x, q)) for q in (2.5, 50, 97.5)}})
    return out


def per_unit(real: dict, null: dict, units: list[str]) -> dict:
    return {u: {"real": float(real["units"][i]), "null_mean": float(null["units"][:, i].mean()),
                "real_minus_null_mean": float(real["units"][i] - null["units"][:, i].mean())} for i, u in enumerate(units)}


def committed_spreads(null_row: np.ndarray) -> dict:
    """Output 8: the null's spread beside D52's and D53's, read from their committed results.json."""
    d52_out = json.loads((REPO / "results/h21/d52-h28-seed-count/results.json").read_text())
    d53_out = json.loads((REPO / "results/h21/d53-h28-run-count/results.json").read_text())
    sizes = d52_out["readings"]["scorer:rank_averaged:B3_behaviour"]["per_size"]
    return {"null_sd": float(null_row.std()),
            "null_95_range": float(np.percentile(null_row, 97.5) - np.percentile(null_row, 2.5)),
            "d52_single_seed_sd": sizes["1"]["sd"], "d52_five_seed_width": sizes["5"]["mean_width"],
            "d53_run_sd": d53_out["readings"]["rank_averaged:B3_behaviour"]["spread"]["sd"],
            "d53_six_run_width": d53_out["readings"]["rank_averaged:B3_behaviour"]["spread"]["six_run_width"]}


def main() -> None:
    start = time.time()
    model, runs, units = d52.load_pool()
    checked = gate(model, runs, units)
    print(f"gate passed: largest difference {checked['largest_difference']:.2e} over {checked['values_checked']} values",
          flush=True)
    real = scored_point(model, relabel(runs["caption"], model), units)
    null = null_draws(model, runs["caption"], units)
    readings = {m: metric_reading(real[m], null[m], checked["B3_behaviour"][m], checked["B1_random"][m]) for m in METRICS}
    rank = readings["rank_averaged"]
    out = {"protocol": str(PROTOCOL.relative_to(REPO)), "protocol_commit": PROTOCOL_COMMIT,
           "protocol_sha256": hashlib.sha256(PROTOCOL.read_bytes()).hexdigest(), "label": LABEL,
           "null_draws": NULL_DRAWS, "generator": f"numpy.random.default_rng({GENERATOR_SEED})",
           "routes": len(model.ids), "failing": int(sum(r["failed"] for r in model.routes)), "units": units,
           "gate": checked, "readings": readings,
           "answer": answer(rank["places"]["caption"]["share_at_or_above"], rank["share_beating_B3_behaviour"]["share"]),
           "per_run": {m: per_run(real[m], null[m]) for m in METRICS},
           "per_unit": per_unit(real["rank_averaged"], null["rank_averaged"], units),
           "spreads": committed_spreads(null["rank_averaged"]["row"]), "seconds": round(time.time() - start, 1)}
    (HERE / "results.json").write_text(json.dumps(out, indent=1) + "\n")
    for m, r in readings.items():
        q = r["null"]["quantiles"]
        print(f"{m}: null median {q['50']:.4f} [{q['2.5']:.4f}, {q['97.5']:.4f}] max {r['null']['max']:.4f}; "
              + "; ".join(f"{k} {v['value']:.4f} p {v['share_at_or_above']:.4f} {v['word']}" for k, v in r["places"].items())
              + f"; beat B3 {r['share_beating_B3_behaviour']['share']:.4f}")
    print(f"answer: {out['answer']}  seconds {out['seconds']}")


if __name__ == "__main__":
    main()
