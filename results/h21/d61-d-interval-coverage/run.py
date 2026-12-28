"""D61 (post hoc, descriptive): the coverage of D60's percentile interval for d when the true d is 0.

Protocol docs/research/experiments/d61-d-interval-coverage/protocol.md (ad6b83a5), committed before this file. Loading, the outer
draws, the scorer, the relabelling and the interval are D60's run.py (and through it D59's to D54's, D26's and the locked scorer),
imported. Only the two stored rows are replaced: each pair's routes trade group memberships between m23 and the rival by a random
mask, so the two rows are exchangeable and the true d is 0. Nothing is refit or chosen, no H28 data file is read, and nothing here
can change a locked word. H21b chose m23: not evidence.

    OMP_NUM_THREADS=1 PYTHONPATH=src nice -n 10 /opt/miniconda3/bin/python results/h21/d61-d-interval-coverage/run.py
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

import numpy as np
from scipy.stats import binomtest

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


d60 = load_module("d60_margin_d_interval", REPO / "results/h21/d60-margin-d-interval/run.py")
views = d60.views

PROTOCOL = REPO / "docs/research/experiments/d61-d-interval-coverage/protocol.md"
PROTOCOL_COMMIT = "ad6b83a5"
LABEL = ("post hoc, descriptive; a test of D60's interval procedure, not a try; H21b chose m23 (not evidence); cannot change "
         "H27's locked no_conclusion or H28's not_shown; reads no H28 data file; changes no tagged row, VARIANTS.md or the method "
         "count (325)")
D60_RESULTS = d60.HERE / "results.json"
POOLS = ("h21b", "two_seed")
RIVALS = d60.RIVALS
LEVELS, METRICS = d60.LEVELS, d60.METRICS
HEADLINE = [("h21b", "B3_behaviour", "route", "rank_averaged"), ("two_seed", "B3_behaviour", "route", "rank_averaged")]
SIMULATED, INNER, BASE_SEED, WORKERS = 400, 500, 61, 4
NOMINAL = 0.95
GateFailed = d60.GateFailed
_LOADED: dict = {}


def loaded(pool: str):
    """D60's load (model, stored runs, units, levels), once per process."""
    if pool not in _LOADED:
        _LOADED[pool] = d60.load(pool)
    return _LOADED[pool]


def pair_order(model) -> list[str]:
    """build_pool's sorted pair order, one mask bit per pair."""
    return sorted({views.pair_key(r) for r in model.routes})


def mask(pool: str, rival: str, k: int) -> np.ndarray:
    seed = (BASE_SEED, POOLS.index(pool), RIVALS.index(rival), k, 0)
    return np.random.default_rng(seed).integers(0, 2, size=d60.PAIRS)


def relabel_seed(pool: str, rival: str, k: int) -> tuple[int, ...]:
    return BASE_SEED, POOLS.index(pool), RIVALS.index(rival), k, 1


def swapped_rows(model, first: list, second: list, bits: np.ndarray) -> tuple[list[list[str]], list[list[str]]]:
    """A(s) and B(s): at each place, kept pairs' routes stay in their row and swapped pairs' routes trade rows."""
    swapped = {p for p, bit in zip(pair_order(model), bits) if bit}
    moved = {r["id"]: views.pair_key(r) in swapped for r in model.routes}
    a, b = [], []
    for k in range(max(len(first), len(second))):
        one = set(first[k]) if k < len(first) else set()
        two = set(second[k]) if k < len(second) else set()
        a.append([r for r in model.ids if (r in one and not moved[r]) or (r in two and moved[r])])
        b.append([r for r in model.ids if (r in two and not moved[r]) or (r in one and moved[r])])
    return a, b


def d_arrays(pool: str, rival: str, bits: np.ndarray, seed: tuple, inner: int) -> dict:
    """(level, metric) -> d in every outer draw and each row's null-median standard errors, on one simulated pool."""
    model, runs, _, levels = loaded(pool)
    rows = swapped_rows(model, runs["m23"], runs[rival], bits)
    nulls = [d60.null_summaries(model, row, levels, np.random.default_rng(seed), inner) for row in rows]
    real = [{lv: level.scores(row) for lv, level in levels.items()} for row in rows]
    out = {}
    for lv in LEVELS:
        for m in METRICS:
            margins = [real[i][lv][m] - nulls[i][lv][m]["median"] for i in (0, 1)]
            out[(lv, m)] = {"d": margins[0] - margins[1], "se": [nulls[i][lv][m]["se"] for i in (0, 1)]}
    return out


def simulate(pool: str, rival: str, k: int, inner: int = INNER) -> dict:
    """One simulated pool: its mask, and per cell d's point, interval, outer-draw SD and null-median errors."""
    bits = mask(pool, rival, k)
    cells = {}
    for (lv, m), x in d_arrays(pool, rival, bits, relabel_seed(pool, rival, k), inner).items():
        described = d60.described(x["d"])
        cells[f"{lv} {m}"] = {"point": described["point"], "interval": described["interval"],
                              "sd": float(np.std(x["d"][1:])), "largest_median_se": float(max(se.max() for se in x["se"])),
                              "identity_median_se": [float(se[0]) for se in x["se"]]}
    return {"pool": pool, "rival": rival, "k": k, "swapped_pairs": int(bits.sum()), "cells": cells}


def gate(pool: str) -> dict:
    """Gates 1 to 3: D60's fixed gates, the swap at the identity and its reverse, and exact antisymmetry at k = 0."""
    model, runs, _, levels = loaded(pool)
    real = d60.real_scores(runs, levels)
    fixed = d60.gate_fixed(pool, real)
    if len(pair_order(model)) != d60.PAIRS:
        raise GateFailed(f"{pool}: {len(pair_order(model))} pairs in the mask order")
    antisymmetry = {}
    for rival in RIVALS:
        for bits, want in ((np.zeros(d60.PAIRS, dtype=int), ("m23", rival)), (np.ones(d60.PAIRS, dtype=int), (rival, "m23"))):
            for built, row in zip(swapped_rows(model, runs["m23"], runs[rival], bits), want):
                stored = [set(g) for g in runs[row]]
                stored += [set()] * (len(built) - len(stored))
                if [set(g) for g in built] != stored:
                    raise GateFailed(f"{pool} {rival}: mask {bits[0]} does not rebuild {row} as sets")
                for lv, level in levels.items():
                    for m, scores in level.scores(built).items():
                        if not np.array_equal(scores, real[lv][m][row]):
                            raise GateFailed(f"{pool} {rival}: mask {bits[0]} {lv} {m} scores differ from stored {row}")
        bits, seed = mask(pool, rival, 0), relabel_seed(pool, rival, 0)
        forward, backward = d_arrays(pool, rival, bits, seed, INNER), d_arrays(pool, rival, 1 - bits, seed, INNER)
        largest = max(float(np.max(np.abs(forward[c]["d"] + backward[c]["d"]))) for c in forward)
        if not all(np.array_equal(forward[c]["d"], -backward[c]["d"]) for c in forward):
            raise GateFailed(f"{pool} {rival}: d(1 - s) is not -d(s) exactly (largest |sum| {largest})")
        antisymmetry[rival] = {"largest_abs_sum": largest, "swapped_pairs": int(bits.sum())}
    return {"fixed": {k: v for k, v in fixed.items() if k != "by_check"}, "identity_and_reverse": "exact",
            "antisymmetry_k0": antisymmetry}


def share(hits: int, n: int) -> dict:
    ci = binomtest(hits, n).proportion_ci(0.95, "exact")
    return {"count": hits, "share": hits / n, "interval": [float(ci.low), float(ci.high)]}


def coverage_word(interval: list[float]) -> str:
    if interval[1] < NOMINAL:
        return "undercovers"
    if interval[0] > NOMINAL:
        return "overcovers"
    return "not distinguishable from 0.95"


def summarise(records: list[dict], pool: str, rival: str, cell: str, d60_width: float) -> dict:
    rows = [r["cells"][cell] for r in records if r["pool"] == pool and r["rival"] == rival]
    n = len(rows)
    low, high = np.array([r["interval"][0] for r in rows]), np.array([r["interval"][1] for r in rows])
    covered, left, right = int(np.sum((low <= 0) & (high >= 0))), int(np.sum(low > 0)), int(np.sum(high < 0))
    assert covered + left + right == n
    width, points = high - low, np.array([r["point"] for r in rows])
    mc_pass = [r["largest_median_se"] < d60.MC_SHARE * (r["interval"][1] - r["interval"][0]) for r in rows]
    identity_error = [float(np.hypot(*r["identity_median_se"])) for r in rows]
    coverage = share(covered, n)
    return {"n": n, "coverage": coverage, "word": coverage_word(coverage["interval"]), "left_miss": share(left, n),
            "right_miss": share(right, n),
            "width": {"mean": float(width.mean()), "median": float(np.median(width)), "d60": d60_width,
                      "mean_over_d60": float(width.mean() / d60_width)},
            "point": {"mean": float(points.mean()), "sd": float(points.std(ddof=1))},
            "outer_sd_mean": float(np.mean([r["sd"] for r in rows])),
            "monte_carlo": {"share_passing": float(np.mean(mc_pass)), "largest_median_se": max(r["largest_median_se"] for r in rows),
                            "identity_d_error_if_independent_mean": float(np.mean(identity_error))}}


def summaries(records: list[dict]) -> dict:
    d60_cells = json.loads(D60_RESULTS.read_text())["pools"]
    return {pool: {rival: {lv: {m: summarise(records, pool, rival, f"{lv} {m}",
                                             d60_cells[pool]["cells"][lv][m]["contrasts"][rival]["d"]["width"])
                                for m in METRICS} for lv in LEVELS} for rival in RIVALS} for pool in POOLS}


def inputs() -> dict:
    files = [d60.HERE / "run.py", D60_RESULTS]
    named = {str(f.relative_to(REPO)): hashlib.sha256(f.read_bytes()).hexdigest() for f in files}
    for pool in POOLS:
        named |= d60.inputs(pool)
    return named


def main() -> None:
    start = time.time()
    gates = {}
    try:
        for pool in POOLS:
            gates[pool] = gate(pool)
            print(f"{pool} gates 1-3 passed ({time.time() - start:.0f} s)", flush=True)
    except GateFailed as failure:
        raise SystemExit(f"gate failed, nothing reported: {failure}")
    tasks = [(pool, rival, k) for k in range(SIMULATED) for pool in POOLS for rival in RIVALS]
    records = []
    with ProcessPoolExecutor(WORKERS) as pool_of_workers:
        futures = [pool_of_workers.submit(simulate, *task) for task in tasks]
        for done, future in enumerate(as_completed(futures), 1):
            records.append(future.result())
            if done % 100 == 0 or done == len(tasks):
                print(f"{done} of {len(tasks)} simulated pools ({time.time() - start:.0f} s)", flush=True)
    records.sort(key=lambda r: (POOLS.index(r["pool"]), RIVALS.index(r["rival"]), r["k"]))
    with (HERE / "records.jsonl").open("w") as out:
        out.writelines(json.dumps(r) + "\n" for r in records)
    cells = summaries(records)
    answers = {f"{pool} {lv} {m} m23 vs {rival}": cells[pool][rival][lv][m] for pool, rival, lv, m in HEADLINE}
    result = {"protocol": str(PROTOCOL.relative_to(REPO)), "protocol_commit": PROTOCOL_COMMIT,
              "protocol_sha256": hashlib.sha256(PROTOCOL.read_bytes()).hexdigest(), "label": LABEL,
              "settings": {"simulated_per_pool_and_rival": SIMULATED, "inner_draws": INNER, "workers": WORKERS,
                           "outer": f"score_views.build_pool(pool, {d60.OUTER_DRAWS}, {d60.OUTER_SEED}), column 0 the identity",
                           "mask": f"numpy.random.default_rng(({BASE_SEED}, P, F, k, 0)).integers(0, 2, size=100)",
                           "relabelling": f"numpy.random.default_rng(({BASE_SEED}, P, F, k, 1)), fresh for each row",
                           "pools": list(POOLS), "rivals": list(RIVALS), "nominal": NOMINAL},
              "gates": gates, "cells": cells, "answers": answers, "inputs_sha256": inputs(),
              "seconds": round(time.time() - start, 1)}
    (HERE / "results.json").write_text(json.dumps(result, indent=1) + "\n")
    for pool, by_rival in cells.items():
        for rival, by_level in by_rival.items():
            for lv, by_metric in by_level.items():
                for m, c in by_metric.items():
                    cov, left, right = c["coverage"], c["left_miss"], c["right_miss"]
                    print(f"{pool} {rival} {lv} {m}: coverage {cov['share']:.4f} [{cov['interval'][0]:.4f}, "
                          f"{cov['interval'][1]:.4f}] {c['word']}; left {left['count']}, right {right['count']} of {c['n']}; "
                          f"mean width {c['width']['mean']:.4f} (D60 {c['width']['d60']:.4f}); MC passing "
                          f"{c['monte_carlo']['share_passing']:.4f}", flush=True)
    print(f"seconds {result['seconds']}")


if __name__ == "__main__":
    main()
