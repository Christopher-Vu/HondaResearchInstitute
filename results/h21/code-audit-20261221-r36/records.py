"""Code audit r36, part 1: D42's stored records checked and recounted without D42's code.

    PYTHONPATH=src /opt/miniconda3/bin/python results/h21/code-audit-20261221-r36/records.py

Reads D42's results.json and shards/, the two pools' manifests and routes (through r35's audit_ref.py, which imports
none of the study's scorer, floor, interval or coverage code). Writes records.json beside this file. Checks: the shard
merge, the outer slots against the protocol's formula, the per-pool route and failing weights, the inner draws'
distinct pairs, the miss counts of all 18 cells, the Monte Carlo intervals, the descriptive table, BCa's levels
rebuilt from the stored z0 and acceleration, the seed streams that coincide, and how near each stored BCa cell sits to
the pole of the level formula.
"""
from __future__ import annotations

import importlib.util
import json
from pathlib import Path

import numpy as np
from scipy.stats import beta, binom, norm

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
D42 = REPO / "results/h21/paired-gap-double-bootstrap"
POOLS = {"h21b": REPO / "results/h21/h21b", "three_seed": REPO / "results/savio/f2d-h27/res3"}
ROWS = ("m23", "m40", "B3_behaviour")
METHODS = ("percentile", "basic", "bca")
OUTER, PAIRS, INNER = 200, 100, 500
SEED = 20261220
LEVEL_BONFERRONI = 1 - 0.05 / 9

_spec = importlib.util.spec_from_file_location("audit_ref", REPO / "results/h21/code-audit-20261220-r35/audit_ref.py")
ref = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ref)


def clopper_pearson(hits: int, n: int, level: float) -> list[float]:
    tail = (1 - level) / 2
    return [float(beta.ppf(tail, hits, n - hits + 1)) if hits else 0.0,
            float(beta.ppf(1 - tail, hits + 1, n - hits)) if hits < n else 1.0]


def merge_check(records: list[dict]) -> dict:
    shards = {i: json.loads((D42 / "shards" / f"shard-{i}.json").read_text()) for i in range(5)}
    shard_js = {i: [r["j"] for r in s] for i, s in shards.items()}
    by_j = {r["j"]: r for s in shards.values() for r in s}
    all_js = [j for js in shard_js.values() for j in js]
    return {"shard_counts": {i: len(js) for i, js in shard_js.items()},
            "each_shard_holds_its_residue": all(all(j % 5 == i for j in js) for i, js in shard_js.items()),
            "shard_js_unique_and_complete": sorted(all_js) == list(range(OUTER)),
            "results_js": [r["j"] for r in records] == list(range(OUTER)),
            "results_records_equal_shard_records": sum(r == by_j[r["j"]] for r in records)}


def slots_check(records: list[dict]) -> dict:
    raw = np.random.default_rng(SEED).integers(0, PAIRS, size=(OUTER, PAIRS))
    slots = np.sort(raw, axis=1)
    distinct = np.array([np.unique(s).size for s in slots])
    stored = np.array([r["slots"] for r in records])
    # inner draws, the protocol's stream: slot positions drawn with replacement from the outer pool's 100 slots
    inner = []
    for j in range(OUTER):
        picks = slots[j][np.random.default_rng((SEED, j)).integers(0, PAIRS, size=(INNER, PAIRS))]
        inner.append([np.unique(p).size for p in picks])
    inner = np.array(inner)
    expected_outer = PAIRS * (1 - (1 - 1 / PAIRS) ** PAIRS)
    # E over the outer counts m_i of sum_i [1 - (1 - m_i/100)^100], m_i ~ Binomial(100, 1/100)
    m = np.arange(PAIRS + 1)
    expected_inner = PAIRS * float(np.sum(binom.pmf(m, PAIRS, 1 / PAIRS) * (1 - (1 - m / PAIRS) ** PAIRS)))
    return {"stored_equal_formula": bool((stored == slots).all()),
            "stored_distinct_equal": all(r["distinct_pairs"] == d for r, d in zip(records, distinct)),
            "outer_distinct": {"mean": float(distinct.mean()), "min": int(distinct.min()), "max": int(distinct.max()),
                               "expected": expected_outer},
            "inner_distinct": {"mean": float(inner.mean()), "min": int(inner.min()), "max": int(inner.max()),
                               "outer_pool_means_range": [float(inner.mean(1).min()), float(inner.mean(1).max())],
                               "expected": expected_inner},
            "largest_multiplicity": int(max(np.bincount(s).max() for s in slots))}


def weights_check(records: list[dict]) -> dict:
    """Each record's routes and failing fields against my own route count weighted by pair multiplicity."""
    out = {}
    for name, res in POOLS.items():
        pool = ref.load_pool(res)
        keys = sorted(set(pool["pair"]))
        idx = np.array([keys.index(p) for p in pool["pair"]])
        bad = 0
        for r in records:
            counts = np.bincount(r["slots"], minlength=PAIRS)[idx]
            bad += (counts.sum() != r["routes"][name]) + (counts[pool["failed"]].sum() != r["failing"][name])
        out[name] = {"routes": len(pool["ids"]), "pairs": len(keys), "mismatches": int(bad)}
    return out


def recount(records: list[dict], truth: dict, summary: dict) -> dict:
    out = {}
    for arm in ("refit", "fixed"):
        for row in ROWS:
            for m in METHODS:
                sides = [ref.side(truth[row], r["arms"][arm]["gap"][row][m]) for r in records]
                tally = {s: sides.count(s) for s in ("below", "above", "inside", "undefined")}
                stored = summary[arm]["raw"][m]["rows"][row]
                rescaled = summary[arm]["rescaled"][m]["rows"][row]
                out[f"{arm} {row} {m}"] = tally | {
                    "stored": {s: stored[s] for s in ("below", "above", "inside", "undefined")},
                    "match": all(tally[s] == stored[s] == rescaled[s] for s in tally),
                    "lower_call": ref.end_call(tally["below"], OUTER, LEVEL_BONFERRONI),
                    "upper_call": ref.end_call(tally["above"], OUTER, LEVEL_BONFERRONI)}
    return out


def monte_carlo(hits: int, n: int = OUTER) -> dict:
    need = next(h for h in range(n + 1) if clopper_pearson(h, n, LEVEL_BONFERRONI)[0] > 0.025)
    p = hits / n
    return {"hits": hits, "n": n, "share": p, "ci95": clopper_pearson(hits, n, 0.95),
            "ci_bonferroni": clopper_pearson(hits, n, LEVEL_BONFERRONI), "hits_needed_for_too_low": need,
            "p_called_at_rate": {str(q): float(binom.sf(need - 1, n, q)) for q in (0.025, 0.05, p, 0.075, 0.1)}}


def descriptive(records: list[dict], truth: dict) -> dict:
    out = {}
    for arm in ("refit", "fixed"):
        for row in ROWS:
            cells = [r["arms"][arm]["gap"][row] for r in records]
            points = np.array([c["point"] for c in cells])
            z0 = np.array([c["bca_z0"] for c in cells])
            a = np.array([c["bca_acceleration"] for c in cells])
            share = np.array([c["truth_share"] for c in cells])
            pole = np.max(np.abs(a)[:, None] * np.abs(z0[:, None] + np.array([-1.959964, 1.959964])[None]), axis=1)
            out[f"{arm} {row}"] = {
                "real_shift": float(points.mean() - truth[row]),
                "bootstrap_shift": float(np.mean([c["median"] - c["point"] for c in cells])),
                "spread_ratio": float(points.std(ddof=1) / np.mean([c["sd"] for c in cells])),
                "z0_mean": float(z0.mean()), "z0_below_0": int((z0 < 0).sum()),
                "u_levels": [float(np.percentile(share, 2.5)), float(np.percentile(share, 97.5))],
                "undefined_draws": int(sum(c["undefined_draws"] for c in cells)),
                "bca_undefined": int(sum(c["bca"] is None for c in cells)),
                "point_outside_own_bca": int(sum(not (c["bca"][0] <= c["point"] <= c["bca"][1]) for c in cells)),
                "largest_a_times_z0_plus_z": float(pole.max())}
    return out


def bca_levels(records: list[dict], truth: dict) -> dict:
    """BCa's two percentile levels per outer pool, rebuilt from the stored z0 and acceleration; how many fall where
    500 draws resolve the end poorly (bca-floor's UNSTABLE_TAIL 0.005, and beyond 1/500); and how many stored upper
    ends sit within 0.03 of the truth, on either side (ends a small point shift could carry across it)."""
    z = norm.ppf([0.025, 0.975])
    out = {}
    for arm in ("refit", "fixed"):
        for row in ROWS:
            cells = [r["arms"][arm]["gap"][row] for r in records]
            z0 = np.array([c["bca_z0"] for c in cells])[:, None]
            a = np.array([c["bca_acceleration"] for c in cells])[:, None]
            levels = norm.cdf(z0 + (z0 + z) / (1 - a * (z0 + z)))
            upper = np.array([c["bca"][1] for c in cells])
            out[f"{arm} {row}"] = {
                "lower_level_range": [float(levels[:, 0].min()), float(levels[:, 0].max())],
                "upper_level_range": [float(levels[:, 1].min()), float(levels[:, 1].max())],
                "lower_below_0.005": int((levels[:, 0] < 0.005).sum()), "upper_above_0.995": int((levels[:, 1] > 0.995).sum()),
                "lower_below_1_in_500": int((levels[:, 0] < 1 / INNER).sum()),
                "upper_above_499_in_500": int((levels[:, 1] > 1 - 1 / INNER).sum()),
                "acceleration_range": [float(a.min()), float(a.max())],
                "upper_end_within_0.03": {"below_truth": int(((upper < truth[row]) & (truth[row] - upper < 0.03)).sum()),
                                          "at_or_above_truth": int(((upper >= truth[row]) & (upper - truth[row] < 0.03)).sum())}}
    return out


def seed_streams() -> dict:
    """Which of D42's seed tuples name one numpy stream (SeedSequence pads short entropy with zeros)."""
    def same(a, b) -> bool:
        x, y = np.random.default_rng(a), np.random.default_rng(b)
        return bool((x.integers(0, 2 ** 62, 64) == y.integers(0, 2 ** 62, 64)).all())

    raw0 = np.random.default_rng(SEED).integers(0, PAIRS, size=(OUTER, PAIRS))[0]
    inner0 = np.random.default_rng((SEED, 0)).integers(0, PAIRS, size=(INNER, PAIRS))[0]
    return {"outer_point_floor_equals_inner_counts_stream_all_j": all(same((SEED, j), (SEED, j, 0)) for j in range(OUTER)),
            "outer_slots_equals_pool0_counts_stream": same(SEED, (SEED, 0)),
            "pool0_draw1_positions_equal_unsorted_slots_row0": bool((raw0 == inner0).all()),
            "draw_floor_b_ge_1_distinct_from_counts": not any(same((SEED, j, 1), (SEED, k)) for j in range(3)
                                                              for k in range(3)),
            "gate4_floor_equals": "(20261220, 200), used by no outer pool (j < 200)"}


def main() -> None:
    d = json.loads((D42 / "results.json").read_text())
    records, truth = d["records"], d["truth"]
    cells = recount(records, truth, d["summary"])
    m23 = {m: {"upper": cells[f"refit m23 {m}"]["above"], "lower": cells[f"refit m23 {m}"]["below"]} for m in METHODS}
    out = {"label": "code audit r36: D42's stored records, recounted without D42's code",
           "merge": merge_check(records), "slots": slots_check(records), "weights": weights_check(records),
           "recount": cells, "cells_matching": sum(c["match"] for c in cells.values()),
           "m23_refit_misses": m23,
           "monte_carlo": {"bca_upper": monte_carlo(m23["bca"]["upper"]),
                           "percentile_upper": monte_carlo(m23["percentile"]["upper"])},
           "descriptive": descriptive(records, truth), "bca_levels": bca_levels(records, truth),
           "seed_streams": seed_streams(),
           "rule": {"refit_case": d["reading"]["case"], "fixed_case": d["fixed_axes_reading"]["case"],
                    "refit_methods_calibrated": d["rule"]["methods"],
                    "bonferroni_level": d["bonferroni_level"], "control": d["reading"]["control"]}}
    (HERE / "records.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps({k: v for k, v in out.items() if k not in ("recount", "descriptive")}, indent=1))
    print(json.dumps({k: {"L": v["below"], "U": v["above"], "match": v["match"], "calls": [v["lower_call"], v["upper_call"]]}
                      for k, v in cells.items()}, indent=0))
    print(json.dumps(out["descriptive"], indent=0))


if __name__ == "__main__":
    main()
