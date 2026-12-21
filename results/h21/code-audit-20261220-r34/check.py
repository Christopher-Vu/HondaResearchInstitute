"""Code audit r34: the interval code of D34, D39, bca-floor and floor-ratio-ci, checked against bca_ref.py.

    OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 PYTHONPATH=src \
        /opt/miniconda3/bin/python results/h21/code-audit-20261220-r34/check.py

Reruns D34's draws and jackknife through D34's own code (gate: every stored gap cell to 1e-9), then reads them with the
independent intervals in bca_ref.py, checks what a draw and a jackknife value hold, measures the Monte Carlo noise of
the point floor and of the jackknife keys, and recounts D39's m23 misses from its stored records. Writes check.json.
Changes no stored result.
"""
from __future__ import annotations

import importlib.util
import json
import math
import re
import os
import pickle
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
TOLERANCE = 1e-9


def load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


ref = load("bca_ref", HERE / "bca_ref.py")
d34 = load("h27_three_seed_bca", REPO / "results/h21/h27-three-seed-bca/run.py")
bca_floor, ci = d34.bca_floor, d34.ci
from chance import method_free_floor, real_pool  # noqa: E402
from score_views import Model, Pool, build_pool, pair_key  # noqa: E402

ROWS = d34.ROWS
STORED = json.loads((REPO / "results/h21/h27-three-seed-bca/results.json").read_text())
D39 = json.loads((REPO / "results/h21/paired-gap-coverage/results.json").read_text())
RULES = {"stored_convention_midrank_linear": ("midrank", "linear"), "efron_tibshirani_strict_linear": ("strict", "linear"),
         "strict_order_statistic_b_plus_1": ("strict", "dh"),
         "at_or_below_over_b_plus_1_order_statistic": ("at_or_below", "dh")}


def flat(value) -> list[float]:
    if isinstance(value, dict):
        return [x for k in sorted(value) for x in flat(value[k])]
    if isinstance(value, list):
        return [x for v in value for x in flat(v)]
    return [float(value)] if isinstance(value, (int, float)) and not isinstance(value, bool) else []


def same(a, b) -> bool:
    fa, fb = flat(a), flat(b)
    return len(fa) == len(fb) and all(abs(x - y) <= TOLERANCE for x, y in zip(fa, fb))


def independent(point: float, values: np.ndarray, jack: np.ndarray) -> dict:
    draws = values[1:][np.isfinite(values[1:])]
    out = {"percentile": ref.percentile(draws), "basic": ref.basic(point, draws),
           "draws_strictly_below_point": int(np.sum(draws < point)), "draws_equal_to_point": int(np.sum(draws == point)),
           "defined_draws": int(draws.size)}
    for name, (z0_rule, q_rule) in RULES.items():
        b = ref.bca(point, draws, jack, z0_rule=z0_rule, quantile_rule=q_rule)
        out[f"bca_{name}"] = {k: b[k] for k in ("interval", "z0", "acceleration", "levels")}
    return out


def pairing_checks(three: dict, h21b: dict) -> dict:
    """A draw gives every route of a pair the pair's count, the counts sum to 100, and both pools' pair b counts agree."""
    out = {}
    counts = {}
    for name, boot in (("three_seed", three), ("h21b", h21b)):
        keys = [pair_key(r) for r in boot["model"].routes]
        pairs = sorted(set(keys))
        w = boot["weights"]
        columns = [w[:, [i for i, k in enumerate(keys) if k == p]] for p in pairs]
        out[f"{name}_routes_per_pair"] = sorted({c.shape[1] for c in columns})
        out[f"{name}_constant_within_pair"] = all(bool((c == c[:, :1]).all()) for c in columns)
        counts[name] = np.stack([c[:, 0] for c in columns], axis=1)
        out[f"{name}_draw_sums"] = sorted({float(s) for s in counts[name][1:].sum(axis=1)})
        out[f"{name}_draw0_all_ones"] = bool((counts[name][0] == 1).all())
        out[f"{name}_keys_with_seed_suffix"] = sum(bool(re.search(r"-s\d+$", k)) for k in pairs)
    out["same_counts_both_pools"] = bool((counts["three_seed"] == counts["h21b"]).all())
    return out


def jackknife_by_removal(boot: dict, jack: dict, picks: list[int]) -> dict:
    """Leave-one-pair-out ratios rebuilt by dropping the pair's routes from the model (not by zero weights)."""
    model, units = boot["model"], boot["units"]
    pairs = sorted({pair_key(r) for r in model.routes})
    failing_gaps = real_pool(model, units)["failing_gaps"]
    failing = [r for r in model.routes if r["failed"]]
    keys = np.random.default_rng(bca_floor.JACKKNIFE_KEY_SEED).random((ci.FLOOR_DRAWS, failing_gaps.shape[1]))
    worst = 0.0
    for i in picks:
        kept = Model("p", [r for r in model.routes if pair_key(r) != pairs[i]])
        scores = ci.row_scores(Pool({"p": kept}, {"p": np.ones((1, len(kept.routes)))}, len(pairs) - 1), units,
                               boot["paths"]["axes"])
        present = np.array([pair_key(r) != pairs[i] for r in failing])
        order = np.argsort(keys[:, present], axis=1)
        sizes, _ = bca_floor.floor_sizes(int(present.sum()))
        floor = max(float(ci.random_axes_scores(order, s, failing_gaps[:, present], np.ones(int(present.sum()))).mean())
                    for s in sizes)
        for row in ROWS:
            worst = max(worst, abs(scores[row][0] / floor - jack[row][i]))
    return {"pairs_checked": picks, "largest_difference": worst, "values": len(next(iter(jack.values())))}


def floor_noise(boot: dict) -> dict:
    """The point floor (method_free_floor, seed 0) beside other streams of the same estimator and beside the draw
    estimator (weighted_floor) run on the full pool."""
    gaps = real_pool(boot["model"], boot["units"])["failing_gaps"]
    ones = np.ones(gaps.shape[1])
    point = [method_free_floor(gaps, ci.FLOOR_DRAWS, s)["best_size_mean"] for s in range(6)]
    draw_rule = [ci.weighted_floor(gaps, ones, np.random.default_rng((9, s))) for s in range(6)]
    return {"stored_point": float(boot["floors"][0]), "method_free_floor_seeds_0_5": point,
            "weighted_floor_full_pool_6_streams": draw_rule,
            "sd_method_free": float(np.std(point, ddof=1)), "sd_weighted": float(np.std(draw_rule, ddof=1)),
            "bootstrap_sd_of_floor": float(np.std(boot["floors"][1:], ddof=1))}


def d39_recount() -> dict:
    """m23 gap misses from D39's stored refit-arm records, at the protocol's c and at c with the n/(n-1) term."""
    truth = D39["truth"]["m23"]
    cells = [r["arms"]["refit"]["gap"]["m23"] for r in D39["records"]]
    out = {}
    for label, c in (("c_sqrt_0.5", math.sqrt(0.5)), ("c_sqrt_0.5_x_50_over_49", math.sqrt(0.5 * 50 / 49)),
                     ("raw", 1.0)):
        out[label] = {"c": c}
        for m in ("percentile", "basic", "bca"):
            lower = upper = 0
            for cell in cells:
                if cell[m] is None:
                    continue
                low, high = (cell["point"] + c * (e - cell["point"]) for e in cell[m])
                lower += truth < low
                upper += truth > high
            out[label][m] = {"lower_miss": lower, "upper_miss": upper}
    stored = D39["summary"]["refit"]
    out["stored"] = {s: {m: {"lower_miss": stored[s][m]["rows"]["m23"]["lower_miss"]["hits"],
                             "upper_miss": stored[s][m]["rows"]["m23"]["upper_miss"]["hits"]}
                         for m in ("percentile", "basic", "bca")} for s in ("rescaled", "raw")}
    return out


def main() -> None:
    with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR")) as tmp:
        h21b_paths = {"res": d34.H21B_RES, "axes": d34.h21b_axes(Path(tmp))}
        cache = Path(os.environ["R34_CACHE"]) if "R34_CACHE" in os.environ else None
        if cache and cache.exists():
            three, h21b, jack_three, jack_h21b = pickle.loads(cache.read_bytes())
            h21b["paths"] = h21b_paths
        else:
            with ThreadPoolExecutor(2) as executor:
                three, h21b = executor.map(d34.bootstrap, [d34.THREE, h21b_paths])
            d34.d27.assert_paired(three["model"], h21b["model"])
            with ThreadPoolExecutor(2) as executor:
                jack_three, jack_h21b = executor.map(bca_floor.jackknife, [three, h21b])
            if cache:
                cache.write_bytes(pickle.dumps((three, h21b, jack_three, jack_h21b)))
        gap_draws, gap_jack = d34.gap(h21b["ratios"], three["ratios"]), d34.gap(jack_h21b, jack_three)
        gap_cells = {r: bca_floor.cell(gap_draws[r], gap_jack[r]) for r in ROWS}
        gate = {r: same(gap_cells[r], STORED["gap_h21b_minus_three_seed"][r]) for r in ROWS}
        if not all(gate.values()):
            raise SystemExit(f"gate failed: {gate}")
        print("gate passed: D34's seven gap cells reproduced to 1e-9", flush=True)
        out = {"label": "code audit r34; changes no stored result", "gate_gap_cells_reproduced": gate,
               "pairing": pairing_checks(three, h21b),
               "jackknife_by_removal": {"three_seed": jackknife_by_removal(three, jack_three, [0, 37, 99]),
                                        "h21b": jackknife_by_removal(h21b, jack_h21b, [0, 37, 99])},
               "gap": {r: {"stored": STORED["gap_h21b_minus_three_seed"][r]} |
                       independent(float(gap_draws[r][0]), gap_draws[r], gap_jack[r]) for r in ROWS},
               "pools": {name: {r: {"stored": STORED["pools"][name]["ratios"][r]} |
                                independent(float(boot["ratios"][r][0]), boot["ratios"][r], jack[r]) for r in ROWS}
                         for name, boot, jack in (("three_seed", three, jack_three), ("h21b", h21b, jack_h21b))}}
        print("independent intervals done", flush=True)
        out["floor_noise"] = {"three_seed": floor_noise(three), "h21b": floor_noise(h21b)}
        print("floor noise done", flush=True)
        key_runs = {}
        for key_seed in ((2, 1), (2, 2)):
            bca_floor.JACKKNIFE_KEY_SEED = key_seed
            with ThreadPoolExecutor(2) as executor:
                jt, jh = executor.map(bca_floor.jackknife, [three, h21b])
            jg = d34.gap(jh, jt)
            key_runs[str(key_seed)] = {r: ref.bca(float(gap_draws[r][0]), gap_draws[r][1:][np.isfinite(gap_draws[r][1:])], jg[r], z0_rule="midrank")
                                       for r in ("m23", "m40", "B3_behaviour")}
        bca_floor.JACKKNIFE_KEY_SEED = (2, 0)
        out["jackknife_key_seed_sensitivity"] = key_runs
    out["d39_m23_recount"] = d39_recount()
    (HERE / "check.json").write_text(json.dumps(out, indent=1) + "\n")
    m23 = out["gap"]["m23"]
    print(json.dumps({k: m23[k] for k in m23 if k != "stored"}, indent=1))


if __name__ == "__main__":
    main()
