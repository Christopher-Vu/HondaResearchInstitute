"""D60 (post hoc, descriptive): the pair-bootstrap interval of d, m23's own-shape null margin minus a rival's.

Protocol docs/research/experiments/d60-margin-d-interval/protocol.md (88d22a58), committed before this file. Loading, rows, units,
the relabelling and the collapse are D59's run.py (and through it D57's, D56's, D55's, D54's and D26's), imported. The outer draws
are the locked pair bootstrap's own (score_views.build_pool, 2,000 draws, seed 0); the inner relabellings come from
default_rng(60). Nothing is refit or chosen, nothing reads H28, and nothing here can change H27's locked no_conclusion. H21b chose
m23: not evidence.

    OMP_NUM_THREADS=2 PYTHONPATH=src nice -n 10 /opt/miniconda3/bin/python results/h21/d60-margin-d-interval/run.py
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import math
import sys
import time
from collections import Counter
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


d59 = load_module("d59_collapsed_size_null", REPO / "results/h21/d59-collapsed-size-null/run.py")
d57, d56, d55, d54, d26, views = d59.d57, d59.d56, d59.d55, d59.d54, d59.d26, d59.views

PROTOCOL = REPO / "docs/research/experiments/d60-margin-d-interval/protocol.md"
PROTOCOL_COMMIT = "88d22a58"
LABEL = ("post hoc, descriptive; H21b chose m23 (not evidence); cannot change H27's locked no_conclusion; not a significance "
         "test; reads no H28 file; changes no tagged row, VARIANTS.md or the method count (325)")
D59_RESULTS = d59.HERE / "results.json"
SCORE_SEED0 = d56.SCORE_SEED0
TOP10 = d56.TOP10
POOLS = {
    "h21b": {"role": "dev pool that chose m23, not evidence", "read": None, "top10": "h21b", "d26": "h21b"},
    "two_seed": {"role": "the main H27 reading", "read": REPO / "results/h27/read.json", "top10": "h27", "d26": None},
    "three_seed": {"role": "descriptive only, no answer read", "read": REPO / "results/h27/read3.json", "top10": None,
                   "d26": "h27"},
}
LEVELS = d59.LEVELS
METRICS = d54.METRICS
ROWS = ("m23", "B3_behaviour", "B3_infraction")
RIVALS = ROWS[1:]
UNIT_SET = "primary"
HEADLINE = [("h21b", "route", "rank_averaged", "B3_behaviour"), ("two_seed", "route", "rank_averaged", "B3_behaviour")]
OUTER_DRAWS, OUTER_SEED, PAIRS = 2000, 0, 100
INNER_DRAWS, GENERATOR_SEED, COMMITTED_INNER = 10_000, 60, 10_000
TOL, SPLIT_TOL = 1e-9, 1e-12
Z95, WIDTH_BAND, EDGE_SES, MC_SHARE = 1.96, (0.9, 1.1), 2.0, 0.1
GateFailed = d59.GateFailed


class Level:
    """D59's Level (D26's any-copy rule, or its identity key) with the outer draws' weights in place of the point."""

    def __init__(self, model, rule: str, units: list[str], route_weights: np.ndarray):
        self.base = d59.Level(model, rule, {UNIT_SET: units})
        self.weights = d26.item_weights(model, list(self.base.index), self.base.keyed, route_weights)

    def scores(self, groups: list) -> dict[str, np.ndarray]:
        """metric -> the row's score (mean over units) in every outer draw, column 0 the identity."""
        axes = self.base.axes(groups)
        scored = views.run_unit_scores(views.membership(axes, self.base.index), self.base.gap_matrix[UNIT_SET], self.weights)
        return {m: scored[m].mean(axis=0) for m in METRICS}


def load(pool: str):
    """D59's load, the primary units only, the outer draws and both levels."""
    model, runs, units = d59.load(pool)
    d59.check_layout(pool, model, units, d59.committed(pool))
    drawn = views.build_pool({pool: model}, OUTER_DRAWS, OUTER_SEED)
    weights = drawn.weights[pool]
    if drawn.n_pairs != PAIRS or not np.array_equal(weights[0], np.ones(len(model.ids))):
        raise GateFailed(f"{pool}: {drawn.n_pairs} pairs, or column 0 is not the identity")
    primary = units[UNIT_SET]
    levels = {lv: Level(model, lv, primary, weights) for lv in LEVELS}
    return model, {row: runs[row] for row in ROWS}, primary, levels


def committed_lead(pool: str) -> dict:
    """(level, metric, rival) -> the committed m23-minus-rival lead [point, low, high] on these draws, by source."""
    spec, out = POOLS[pool], {}
    if pool == "h21b":
        lead = json.loads(SCORE_SEED0.read_text())["unit_sets"]["primary"]["rows"]["m23"]["minus_B3_behaviour"]
        out[("route", "rank_averaged", "B3_behaviour", "score-seed0.json")] = [lead["delta"], *lead["interval"]]
    if spec["read"] is not None:
        lead = json.loads(spec["read"].read_text())["scores"]["rows"]["m23"]["minus_B3_behaviour"]
        out[("route", "rank_averaged", "B3_behaviour", spec["read"].name)] = [lead["delta"], *lead["interval"]]
    if spec["top10"] is not None:
        for pair in json.loads(TOP10.read_text())[spec["top10"]]["pairs"]:
            if pair["a"] == "m23" and pair["b"] in RIVALS:
                for m in METRICS:
                    out[("route", m, pair["b"], "top10.json")] = [pair[m]["delta"], *pair[m]["interval"]]
    if spec["d26"] is not None:
        cells = json.loads(d26.HERE.joinpath("results.json").read_text())["pools"][spec["d26"]]["cells"][UNIT_SET]
        for m in METRICS:
            for lv in LEVELS:
                for rival in RIVALS:
                    vs = cells[m][lv]["rows"][rival]["vs_m23"]
                    out[(lv, m, rival, "D26")] = [-vs["delta"], -vs["interval"][1], -vs["interval"][0]]
    return out


def committed_points(pool: str) -> dict:
    """(level, metric, row) -> the committed real point, null median and margin (D56/D57 route level, D59 collapsed)."""
    ref = d59.committed(pool)
    cells = json.loads(D59_RESULTS.read_text())["pools"][pool]["cells"][UNIT_SET]
    out = {}
    for m in METRICS:
        for row in ROWS:
            route = ref["readings"][row][UNIT_SET][m]
            out[("route", m, row)] = {"real": ref["rows"][row][UNIT_SET][m], "median": route["null"]["quantiles"]["50"],
                                      "margin": route["margin"]}
            collapsed = cells[m]["rows"][row]["any"]
            out[("any", m, row)] = {"real": collapsed["real"]["value"], "median": collapsed["null"]["quantiles"]["50"],
                                    "margin": collapsed["margin"]}
    return out


def real_scores(runs: dict, levels: dict) -> dict:
    """level -> metric -> row -> the real row's score in every outer draw."""
    out = {lv: {m: {} for m in METRICS} for lv in LEVELS}
    for row, run in runs.items():
        for lv, level in levels.items():
            for m, scores in level.scores(run).items():
                out[lv][m][row] = scores
    return out


def gate_fixed(pool: str, real: dict) -> dict:
    """Gates 2 and 3: real points at the identity and every committed lead interval, both within 1e-9."""
    checks = {f"{lv} {m} {row} real": (float(real[lv][m][row][0]), want["real"])
              for (lv, m, row), want in committed_points(pool).items()}
    for (lv, m, rival, source), want in committed_lead(pool).items():
        got = views.contrast(real[lv][m]["m23"], real[lv][m][rival])
        checks |= {f"{lv} {m} m23 minus {rival} {k} ({source})": (a, b)
                   for k, a, b in zip(("delta", "low", "high"), [got["delta"], *got["interval"]], want)}
    by_check = {key: abs(a - b) for key, (a, b) in checks.items()}
    failed = [key for key, d in by_check.items() if d > TOL]
    if failed:
        raise GateFailed(f"{pool}: {failed} {by_check}")
    return {"largest_difference": max(by_check.values()), "values_checked": len(by_check),
            "lead_intervals_checked": sum(k.endswith(")") for k in by_check) // 3, "by_check": by_check}


def order_ranks(n: int, p: float) -> tuple[int, int]:
    """1-based ranks of the distribution-free 95% interval for the p-quantile of n draws."""
    half = Z95 * math.sqrt(n * p * (1 - p))
    return max(1, math.floor(n * p - half)), min(n, math.ceil(n * p + half))


def order_se(sorted_draws: np.ndarray, ranks: tuple[int, int]) -> np.ndarray:
    """Order-statistic standard error: the width of the rank interval over 2 x 1.96, along axis 0."""
    return (sorted_draws[ranks[1] - 1] - sorted_draws[ranks[0] - 1]) / (2 * Z95)


def null_summaries(model, run: list, levels: dict, rng: np.random.Generator, inner: int) -> dict:
    """level -> metric -> the null median in every outer draw, its standard error, each half's median and the identity draws."""
    n_outer = next(iter(levels.values())).weights.shape[0]
    null = {lv: {m: np.empty((inner, n_outer)) for m in METRICS} for lv in LEVELS}
    for i in range(inner):
        groups = d55.relabel(run, model, rng)
        for lv, level in levels.items():
            for m, scores in level.scores(groups).items():
                null[lv][m][i] = scores
    ranks = order_ranks(inner, 0.5)
    out = {}
    for lv in LEVELS:
        for m in METRICS:
            draws = null[lv][m]
            out.setdefault(lv, {})[m] = {
                "median": np.median(draws, axis=0), "se": order_se(np.sort(draws, axis=0), ranks),
                "halves": [np.median(draws[: inner // 2], axis=0), np.median(draws[inner // 2:], axis=0)],
                "identity": draws[:, 0].copy()}
            null[lv][m] = None
    return out


def interval_of(x: np.ndarray) -> list[float]:
    return [float(np.percentile(x[1:], 2.5)), float(np.percentile(x[1:], 97.5))]


def end_ses(x: np.ndarray) -> list[float]:
    """Outer-draw standard error of each percentile end, ranks mirrored for the upper end."""
    ordered, n = np.sort(x[1:]), len(x) - 1
    low = order_ranks(n, 0.025)
    high = (n + 1 - low[1], n + 1 - low[0])
    return [float(order_se(ordered, low)), float(order_se(ordered, high))]


def zero_word(interval: list[float]) -> str:
    low, high = interval
    return "above 0" if low > 0 else "below 0" if high < 0 else "interval includes 0"


def on_edge(interval: list[float], ses: list[float]) -> bool:
    nearer = int(abs(interval[1]) < abs(interval[0]))
    return abs(interval[nearer]) < EDGE_SES * ses[nearer]


def width_word(ratio: float) -> str:
    if ratio >= WIDTH_BAND[1]:
        return "wider than the lead's interval"
    if ratio <= WIDTH_BAND[0]:
        return "narrower than the lead's interval"
    return "about as wide as the lead's interval"


def described(x: np.ndarray) -> dict:
    interval, ses = interval_of(x), end_ses(x)
    return {"point": float(x[0]), "interval": interval, "width": interval[1] - interval[0], "end_se": ses,
            "word": zero_word(interval), "on_edge": on_edge(interval, ses)}


def contrast_cell(real: dict, nulls: dict, rival: str, committed: dict, inner: int) -> dict:
    """One cell, one rival: d, the lead and the null-median gap on the same outer draws, with the checks and words."""
    margin = {row: real[row] - nulls[row]["median"] for row in ("m23", rival)}
    d, lead = margin["m23"] - margin[rival], real["m23"] - real[rival]
    gap = nulls["m23"]["median"] - nulls[rival]["median"]
    split = float(np.max(np.abs(d - (lead - gap))))
    assert split < SPLIT_TOL, f"d does not equal the lead minus the gap ({split})"
    out = {"d": described(d), "lead": described(lead), "gap": described(gap)}
    ratio = out["d"]["width"] / out["lead"]["width"]
    worst_se = {row: float(nulls[row]["se"].max()) for row in ("m23", rival)}
    halves = [interval_of(real["m23"] - nulls["m23"]["halves"][h] - real[rival] + nulls[rival]["halves"][h]) for h in (0, 1)]
    identity_se = math.sqrt(sum(float(nulls[row]["se"][0]) ** 2 for row in ("m23", rival)) * (1 + inner / COMMITTED_INNER))
    committed_d = committed["m23"]["margin"] - committed[rival]["margin"]
    mc_ok = max(worst_se.values()) < MC_SHARE * out["d"]["width"]
    return out | {
        "width_ratio": ratio, "width_word": width_word(ratio), "same_word_as_lead": out["d"]["word"] == out["lead"]["word"],
        "monte_carlo": {"largest_median_se": worst_se, "limit": MC_SHARE * out["d"]["width"], "passes": mc_ok,
                        "word": "small enough" if mc_ok else "Monte Carlo error too large"},
        "split_half": {"first_half": halves[0], "second_half": halves[1],
                       "half_end_differences": [abs(a - b) / 2 for a, b in zip(*halves)]},
        "identity": {"d": float(d[0]), "committed_d": committed_d, "difference": float(d[0]) - committed_d,
                     "se": identity_se},
        "largest_split_error": split}


def median_gate(pool: str, nulls: dict, inner: int) -> dict:
    """Gate 4: each committed null median sits at a mid-rank share of this run's identity null near 0.5."""
    half_band = 4 * 0.5 * math.sqrt(1 / inner + 1 / COMMITTED_INNER)
    band = (0.5 - half_band, 0.5 + half_band)
    shares = {f"{lv} {m} {row}": d59.median_share(nulls[row][lv][m]["identity"], want["median"])
              for (lv, m, row), want in committed_points(pool).items()}
    failed = {k: v for k, v in shares.items() if not band[0] <= v <= band[1]}
    if failed:
        raise GateFailed(f"{pool}: committed null medians outside {band}: {failed}")
    return {"band": list(band), "shares": shares, "furthest_from_half": max(abs(v - 0.5) for v in shares.values())}


def row_summary(real: np.ndarray, null: dict) -> dict:
    margin = real - null["median"]
    return {"real": described(real), "null_median": described(null["median"]), "margin": described(margin),
            "median_se": {"identity": float(null["se"][0]), "median_over_draws": float(np.median(null["se"])),
                          "largest": float(null["se"].max())}}


def cell(pool: str, rng: np.random.Generator, inner: int = INNER_DRAWS) -> dict:
    model, runs, units, levels = load(pool)
    real = real_scores(runs, levels)
    fixed = gate_fixed(pool, real)
    print(f"{pool} gates 1-3 passed: largest difference {fixed['largest_difference']:.2e} over {fixed['values_checked']} "
          f"values ({fixed['lead_intervals_checked']} committed lead intervals)", flush=True)
    nulls = {row: null_summaries(model, run, levels, rng, inner) for row, run in runs.items()}
    medians = median_gate(pool, nulls, inner)
    print(f"{pool} gate 4 passed: committed null medians at mid-rank shares within {medians['furthest_from_half']:.4f} "
          f"of 0.5 (band {medians['band'][0]:.4f} to {medians['band'][1]:.4f})", flush=True)
    points = committed_points(pool)
    cells = {}
    for lv in LEVELS:
        for m in METRICS:
            by_row = {row: nulls[row][lv][m] for row in ROWS}
            here = {row: real[lv][m][row] for row in ROWS}
            committed = {row: points[(lv, m, row)] for row in ROWS}
            cells.setdefault(lv, {})[m] = {
                "rows": {row: row_summary(here[row], by_row[row]) for row in ROWS},
                "contrasts": {rival: contrast_cell(here, by_row, rival, committed, inner) for rival in RIVALS}}
    failing = [r for r in model.routes if r["failed"]]
    return {"role": POOLS[pool]["role"], "routes": len(model.ids), "failing": len(failing),
            "failing_by_seed": {str(s): c for s, c in sorted(Counter(r["seed"] for r in failing).items())},
            "units": units, "inputs_sha256": inputs(pool), "gate": fixed | {"median_gate": medians}, "cells": cells}


def inputs(pool: str) -> dict:
    files = {D59_RESULTS, d26.HERE / "results.json", SCORE_SEED0, TOP10}
    files |= {POOLS[pool]["read"]} if POOLS[pool]["read"] else set()
    named = {str(f.relative_to(REPO)): hashlib.sha256(f.read_bytes()).hexdigest() for f in sorted(files)}
    return named | d59.inputs(pool)


def answers(pools: dict) -> dict:
    out = {}
    for pool, lv, m, rival in HEADLINE:
        c = pools[pool]["cells"][lv][m]["contrasts"][rival]
        out[f"{pool} {lv} {m} m23 vs {rival}"] = {
            "d": c["d"]["point"], "interval": c["d"]["interval"], "word": c["d"]["word"], "on_edge": c["d"]["on_edge"],
            "width_word": c["width_word"], "lead_interval": c["lead"]["interval"], "monte_carlo": c["monte_carlo"]["word"]}
    return out


def show(pool: str, out: dict) -> None:
    for lv, metrics in out["cells"].items():
        for m, c in metrics.items():
            for rival, x in c["contrasts"].items():
                d, lead, gap = x["d"], x["lead"], x["gap"]
                edge = " (on the edge)" if d["on_edge"] else ""
                print(f"{pool} {lv} {m} m23 vs {rival}: d {d['point']:+.4f} [{d['interval'][0]:+.4f}, {d['interval'][1]:+.4f}] "
                      f"{d['word']}{edge}; lead {lead['point']:+.4f} [{lead['interval'][0]:+.4f}, {lead['interval'][1]:+.4f}] "
                      f"{lead['word']}; gap {gap['point']:+.4f} [{gap['interval'][0]:+.4f}, {gap['interval'][1]:+.4f}]; "
                      f"width ratio {x['width_ratio']:.3f} {x['width_word']}; MC {x['monte_carlo']['word']} "
                      f"(largest median SE {max(x['monte_carlo']['largest_median_se'].values()):.5f}); identity d minus "
                      f"committed {x['identity']['difference']:+.5f} (SE {x['identity']['se']:.5f})", flush=True)


def main() -> None:
    start = time.time()
    rng = np.random.default_rng(GENERATOR_SEED)
    pools = {}
    try:
        for pool in ("h21b", "two_seed"):
            pools[pool] = cell(pool, rng)
            show(pool, pools[pool])
    except GateFailed as failure:
        raise SystemExit(f"gate failed, nothing reported: {failure}")
    try:
        pools["three_seed"] = cell("three_seed", rng)
        show("three_seed", pools["three_seed"])
    except GateFailed as failure:
        pools["three_seed"] = {"role": POOLS["three_seed"]["role"], "gate_failed": str(failure)}
        print(f"three_seed gate failed, descriptive cells not reported: {failure}")
    result = {"protocol": str(PROTOCOL.relative_to(REPO)), "protocol_commit": PROTOCOL_COMMIT,
              "protocol_sha256": hashlib.sha256(PROTOCOL.read_bytes()).hexdigest(), "label": LABEL,
              "outer": f"score_views.build_pool(pool, {OUTER_DRAWS}, {OUTER_SEED}), column 0 the identity",
              "inner_draws": INNER_DRAWS, "generator": f"numpy.random.default_rng({GENERATOR_SEED})",
              "collapse": "D26 any-copy rule: item = (pair key, role)", "pools": pools,
              "answers": answers(pools),
              "seconds": round(time.time() - start, 1)}
    (HERE / "results.json").write_text(json.dumps(result, indent=1) + "\n")
    print(f"answers: {json.dumps(result['answers'])}")
    print(f"seconds {result['seconds']}")


if __name__ == "__main__":
    main()
