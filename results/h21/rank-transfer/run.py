"""Does a method's rank on H21b predict its rank on H27? (protocol.md, committed first: 426a433.) Post hoc,
exploratory, descriptive: rescores of logged rows, no tuning, no selection, H27's locked read unchanged.

One command, from the repo root (fits reuse h27-axes/ when present):

    nice -n 10 env PYTHONPATH=src /opt/miniconda3/bin/python results/h21/rank-transfer/run.py
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
from scipy import stats

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path.insert(0, str(REPO / "results/h21/rescore-final"))
sys.path.insert(0, str(REPO / "results/h21/chance-floor"))
from score_views import build_pool, first_distinct, load_model, pooled_row, read_axes, unit_sets, units_rule  # noqa: E402
from chance import method_free_floor, real_pool  # noqa: E402

LABEL = "post hoc, exploratory, descriptive; protocol results/h21/rank-transfer/protocol.md (426a433)"
D = "docs/research/experiments/f2d-dev-simlingo"
H21B, H27 = REPO / "results/h21/h21b", REPO / "results/h27"
H27_POOL = "results/savio/f2d-h27/pooled"
OUT_AXES = HERE / "h27-axes"
NAMED = ["F2D_CustomObstacles", "F2D_PedestriansOnRoad", "F2D_Wall"]
DRAWS, SEED, TOP, FIT_LIMIT_S = 2000, 0, 5, 300
TOL_VARIANTS, TOL_RECORDED = 1e-6, 1e-9
SCORES = ("variants", "floor_ratio")

# id: (H21b axes, VARIANTS.md 3-decimal score, report json, source fit argv or None, pool order)
# Pool order "route-first" = pool_axes(route-L8, source); "source-first" = pool_axes(source, route-L8); None = no pool.
J = "results/h21"
SEARCHED = {
    "j51": (f"{J}/j51/axes/j51.json", 0.432, f"{J}/j51/report-j51.json",
            ["j51_swd.py", "W50", "FRAMES"], "source-first"),
    "j53": (f"{J}/j53/axes/j53.json", 0.432, f"{J}/j53/report-j53.json",
            ["j53_dtw.py", "W50", "FRAMES"], "source-first"),
    "j68": (f"{J}/j67/axes/j68.json", 0.432, f"{J}/j67/report-j68.json",
            ["j67_community.py", "W50", "FRAMES", "--order", "conductance"], "source-first"),
    "m23": (f"{J}/h21b/axes/m23.json", 0.395, f"{J}/h21b/report-m23.json", None, None),
    "j66": (f"{J}/j65/axes/j66.json", 0.358, f"{J}/j65/report-j66.json",
            ["j65_bicluster.py", "W50", "FRAMES", "--method", "plaid"], "source-first"),
    "j46": (f"{J}/j45/axes/j46.json", 0.347, f"{J}/j45/report-j46.json",
            ["j45_ssc.py", "W50", "--unwhitened", "--name", "j46-ssc-unwhitened"], "source-first"),
    "j42": (f"{J}/j42/axes/j42.json", 0.330, f"{J}/j42/report-j42.json",
            ["j42_changepoint.py", "FRAMES"], "source-first"),
    "j38": (f"{J}/20261201-004543-22863/axes/j38.json", 0.327, f"{J}/20261201-004543-22863/report-j38.json",
            ["j38_verify.py", "CACHE", "W50"], None),
    "j44": (f"{J}/j42/axes/j44.json", 0.316, f"{J}/j42/report-j44.json",
            ["j42_changepoint.py", "FRAMES", "--detector", "local", "--name", "j44-localjump-w20"], "source-first"),
    "j50": (f"{J}/j48/axes/j50.json", 0.316, f"{J}/j48/report-j50.json",
            ["j48_archetypes.py", "W50", "--corner", "0.5", "--name", "j50-archetypes-corner"], "source-first"),
    "j18": (f"{J}/j18/axes/j18.json", 0.315, f"{J}/j18/report-j18.json",
            ["j18_gmm.py", "W50"], "route-first"),
    "j19": (f"{J}/j18/axes/j19.json", 0.315, f"{J}/j18/report-j19.json",
            ["j18_gmm.py", "W50", "--rank", "failure-rate", "--name", "j19"], "route-first"),
    "j48": (f"{J}/j48/axes/j48.json", 0.311, f"{J}/j48/report-j48.json",
            ["j48_archetypes.py", "W50"], "source-first"),
    "m40": (f"{J}/h21b/axes/m40.json", 0.310, f"{J}/h21b/report-m40.json", None, None),
    "j32": (f"{J}/j28/axes/j32.json", 0.310, f"{J}/j28/report-j32.json",
            ["j28_scene.py", "cca", "CACHE", "W50", "--name", "j32-cca-source"], "route-first"),
    "j62": (f"{J}/j62/axes/j62.json", 0.309, f"{J}/j62/report-j62.json",
            ["j62_sig.py", "W50", "FRAMES"], "source-first"),
    "j58": (f"{J}/j56/axes/j58.json", 0.308, f"{J}/j56/report-j58.json",
            ["j56_dmd.py", "W50", "FRAMES", "--feature", "moduli", "--name", "j58-dmd-moduli-ward"], "source-first"),
    "j31": (f"{J}/j28/axes/j31.json", 0.306, f"{J}/j28/report-j31.json",
            ["j28_scene.py", "matched", "CACHE", "W50", "--against", "failing", "--name",
             "j31-matched-failing-source"], "route-first"),
    "j09": (f"{J}/h21b/axes/j09.json", 0.298, f"{J}/h21b/report-j09.json", None, None),
    "j36": (f"{J}/20261201-004543-22863/axes/j36.json", 0.295, f"{J}/20261201-004543-22863/report-j36.json",
            ["j36_experts.py", "FRAMES", "CACHE"], "route-first"),
}
ADDED = {  # id: (H21b axes, H27 axes)
    "B3_behaviour": (f"{J}/h21b/axes/b3_behaviour.json", "results/h27/axes/b3_behaviour.json"),
    "B3_infraction": (f"{J}/h21b/axes/b3_infraction.json", "results/h27/axes/b3_infraction.json"),
    "query-mean": (f"{J}/top10-secondary/query-mean.json", "results/h27/axes/query-mean.json"),
    "img-mean-allseq": (f"{J}/top10-secondary/img-mean-allseq.json", "results/h27/axes/img-mean-allseq.json"),
}
RECORDED_H27 = {"m23", "m40", "j09"}


# ---------- arithmetic (tested in tests/test_rank_transfer.py) ----------

def top_set(scores: dict[str, float], k: int) -> set[str]:
    """Rows whose score is at least the k-th highest, so ties at the cut are kept."""
    cut = sorted(scores.values(), reverse=True)[k - 1]
    return {r for r, s in scores.items() if s >= cut}


def rank_correlations(x: np.ndarray, y: np.ndarray) -> tuple[float, float]:
    """Spearman's rho and Kendall's tau-b; nan when either side is constant."""
    if np.ptp(x) == 0 or np.ptp(y) == 0:
        return float("nan"), float("nan")
    return float(stats.spearmanr(x, y)[0]), float(stats.kendalltau(x, y)[0])


def percentile_interval(values: np.ndarray) -> list[float]:
    return [float(np.percentile(values, 2.5)), float(np.percentile(values, 97.5))]


def method_bootstrap(x: np.ndarray, y: np.ndarray, draws: int, seed: int) -> dict:
    """Rank correlation with a 95% interval over rows drawn with replacement; constant draws are left out."""
    rho, tau = rank_correlations(x, y)
    rng = np.random.default_rng(seed)
    picks = rng.integers(0, len(x), size=(draws, len(x)))
    boot = np.array([rank_correlations(x[p], y[p]) for p in picks])
    ok = ~np.isnan(boot).any(axis=1)
    return {"n": len(x), "spearman": rho, "spearman_interval": percentile_interval(boot[ok, 0]),
            "kendall": tau, "kendall_interval": percentile_interval(boot[ok, 1]),
            "draws_used": int(ok.sum()), "draws_undefined": int((~ok).sum())}


def drop_split(before: dict[str, float], after: dict[str, float], top: set[str], draws: int, seed: int) -> dict:
    """Mean drop (before minus after) of the top rows against the rest, with a within-group bootstrap interval."""
    drop = {r: before[r] - after[r] for r in before}
    a = np.array([drop[r] for r in sorted(top)])
    b = np.array([drop[r] for r in sorted(set(drop) - top)])
    rng = np.random.default_rng(seed)
    diffs = (a[rng.integers(0, len(a), size=(draws, len(a)))].mean(axis=1)
             - b[rng.integers(0, len(b), size=(draws, len(b)))].mean(axis=1))
    return {"top_mean_drop": float(a.mean()), "rest_mean_drop": float(b.mean()),
            "difference": float(a.mean() - b.mean()), "difference_interval": percentile_interval(diffs),
            "n_top": len(a), "n_rest": len(b)}


def retention(before: dict[str, float], after: dict[str, float], k: int) -> dict:
    """How many of the before-top-k are in the after-top-k, against a random order (hypergeometric)."""
    top_before, top_after = top_set(before, k), top_set(after, k)
    kept = len(top_before & top_after)
    n = len(before)
    return {"top_before": sorted(top_before), "top_after": sorted(top_after), "kept": kept,
            "expected_if_random": len(top_before) * len(top_after) / n,
            "p_at_least_kept": float(stats.hypergeom.sf(kept - 1, n, len(top_before), len(top_after)))}


def collapse_identical(order: list[str], signature: dict[str, tuple]) -> list[str]:
    """Keep the first row (in `order`) of each group with an identical signature."""
    seen, kept = set(), []
    for row in order:
        if signature[row] not in seen:
            seen.add(signature[row])
            kept.append(row)
    return kept


def reading(by_score: dict[str, dict]) -> dict:
    """The protocol's reading rule, applied mechanically."""
    lows = {s: by_score[s]["all"]["spearman_interval"] for s in SCORES}
    if all(lo > 0 for lo, _ in lows.values()):
        rank = "H21b rank predicts H27 rank"
    elif all(lo <= 0 <= hi for lo, hi in lows.values()):
        rank = "H21b rank is not shown to predict H27 rank"
    else:
        rank = "no conclusion (the two scores disagree)"
    shrink = all(by_score[s]["drop"]["difference_interval"][0] > 0 for s in SCORES)
    return {"rank": rank, "clear": not rank.startswith("no conclusion"),
            "lead_shrinks_more": "an H21b lead shrinks more than the rest" if shrink else "not shown"}


# ---------- fitting H27 axes ----------

def fit_env() -> dict:
    threads = {k: "3" for k in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS",
                                "VECLIB_MAXIMUM_THREADS")}
    return {**os.environ, **threads, "PYTHONPATH": "src", "LOKY_MAX_CPU_COUNT": "4"}


def run(argv: list[str], timeout: float) -> None:
    subprocess.run([sys.executable, *argv], cwd=REPO, env=fit_env(), check=True, timeout=timeout,
                   stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)


def fit_route_l8() -> Path:
    out = OUT_AXES / "route-L8.json"
    if not out.exists():
        run([f"{D}/cache_methods.py", f"{H27_POOL}/cache.npz", "--method", "m03", "--summary", "route", "--layer",
             "8", "--name", "route-L8", "--output", str(out)], FIT_LIMIT_S)
    assert read_axes(out) == read_axes(H27 / "axes/route-L8.json"), "route-L8 on H27 differs from the recorded fit"
    return out


def fit_row(row: str, argv: list[str], order: str | None, route_l8: Path, log: dict) -> None:
    """Fit one row on H27 inputs unchanged; record seconds, or the reason it is dropped."""
    out = OUT_AXES / f"{row}.json"
    if out.exists() and log.get(row, {}).get("status") == "fitted":
        return
    files = {"CACHE": f"{H27_POOL}/cache.npz", "W50": f"{H27_POOL}/cache-w50.npz", "FRAMES": f"{H27_POOL}/frames.npz"}
    script, *args = argv
    source = OUT_AXES / (f"{row}-source.json" if order else f"{row}.json")
    start = time.monotonic()
    try:
        run([f"{D}/{script}", *[files.get(a, a) for a in args], "--output", str(source)], FIT_LIMIT_S)
    except subprocess.TimeoutExpired:
        log[row] = {"status": "dropped", "reason": f"fit took more than {FIT_LIMIT_S} s"}
        return
    except subprocess.CalledProcessError as err:
        log[row] = {"status": "dropped", "reason": "fit failed: " + err.stderr.decode()[-500:]}
        return
    seconds = time.monotonic() - start
    if order:
        name = f"{row}-h27-{order}"
        sources = [route_l8, source] if order == "route-first" else [source, route_l8]
        run([f"{D}/pool_axes.py", "--name", name, *[a for s in sources for a in ("--source", str(s))],
             "--output", str(out)], FIT_LIMIT_S)
    log[row] = {"status": "fitted", "seconds": round(seconds, 1), "argv": argv, "pool": order}


def fit_all() -> dict:
    OUT_AXES.mkdir(exist_ok=True)
    log_path = OUT_AXES / "fits.json"
    log = json.loads(log_path.read_text()) if log_path.exists() else {}
    route_l8 = fit_route_l8()
    for row, (_, _, _, argv, order) in SEARCHED.items():
        if argv is not None:
            fit_row(row, argv, order, route_l8, log)
            log_path.write_text(json.dumps(log, indent=1) + "\n")
            print(row, log[row].get("seconds", log[row].get("reason")), flush=True)
    return log


# ---------- scoring ----------

def point_scores(model, units: list[str], paths: dict[str, Path]) -> dict[str, dict[str, float]]:
    pool = build_pool({model.name: model}, 1, SEED)
    out = {}
    for row, path in paths.items():
        s = pooled_row(pool, {model.name: path}, {model.name: units})
        out[row] = {"rank_averaged": float(s["rank_averaged"][0]), "top10": float(s["top10"][0])}
    return out


def score_pool(name: str, res: Path, paths: dict[str, Path]) -> dict:
    model = load_model(name, res / "manifest.json", res / "routes.jsonl", None)
    primary = unit_sets(units_rule(model)["admitted"], [])["primary"]
    floor = method_free_floor(real_pool(model, primary)["failing_gaps"], DRAWS, SEED)["best_size_mean"]
    named = point_scores(model, NAMED, paths)
    prim = point_scores(model, primary, paths)
    rows = {r: {"variants": named[r]["top10"], "floor_ratio": prim[r]["rank_averaged"] / floor,
                "rank_averaged_primary": prim[r]["rank_averaged"]} for r in paths}
    index = {r: i for i, r in enumerate(model.ids)}
    signature = {r: tuple(first_distinct([frozenset(x for x in a if x in index) for a in read_axes(p)[0]]))
                 for r, p in paths.items()}
    return {"routes": len(model.ids), "failing": int(sum(r["failed"] for r in model.routes)),
            "primary_units": primary, "named_units": NAMED, "floor": floor, "rows": rows, "_signature": signature}


def gates(h21b: dict, h27: dict) -> dict:
    out = {"variants_match": {}, "variants_3dp_match": {}}
    for row, (_, three_dp, report, _, _) in SEARCHED.items():
        if row not in h21b["rows"]:
            continue
        (method,) = [r for r in json.loads((REPO / report).read_text())["rows"].values() if r["role"] == "method"]
        diff = h21b["rows"][row]["variants"] - method["mean_best"]
        out["variants_match"][row] = {"rescore": h21b["rows"][row]["variants"], "recorded": method["mean_best"],
                                      "difference": diff, "ok": abs(diff) < TOL_VARIANTS}
        out["variants_3dp_match"][row] = round(h21b["rows"][row]["variants"], 3) == three_dp
    chance = json.loads((REPO / "results/h21/chance-floor/chance.json").read_text())
    read27 = json.loads((H27 / "read.json").read_text())
    out["floor_h21b"] = abs(h21b["floor"] - chance["h21b"]["unit_sets"]["rescore_primary"]["null2"]["best_size_mean"]) < TOL_RECORDED
    out["floor_h27"] = abs(h27["floor"] - read27["floor"]["best_size_mean"]) < TOL_RECORDED
    top10 = json.loads((REPO / "results/h21/top10-secondary/top10.json").read_text())
    out["recorded_rank_averaged"] = {
        f"{pool}:{row}": abs(scored["rows"][row]["rank_averaged_primary"] - cell["rank_averaged"]["score"]) < TOL_RECORDED
        for pool, scored in (("h21b", h21b), ("h27", h27)) for row, cell in top10[pool]["rows"].items()}
    return out


def statistics(rows: list[str], h21b: dict, h27: dict, searched: list[str], distinct: list[str]) -> dict:
    out = {}
    for s in SCORES:
        before = {r: h21b["rows"][r][s] for r in rows}
        after = {r: h27["rows"][r][s] for r in rows}
        vec = lambda keep: (np.array([before[r] for r in keep]), np.array([after[r] for r in keep]))  # noqa: E731
        out[s] = {"all": method_bootstrap(*vec(rows), DRAWS, SEED),
                  "searched_only": method_bootstrap(*vec(searched), DRAWS, SEED),
                  "identical_collapsed": {**method_bootstrap(*vec(distinct), DRAWS, SEED),
                                          "dropped": sorted(set(rows) - set(distinct))},
                  "drop": drop_split(before, after, top_set(before, TOP), DRAWS, SEED),
                  "retention": retention(before, after, TOP)}
    return out


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--output", type=Path, default=HERE / "rank-transfer.json")
    args = parser.parse_args()
    fits = fit_all()
    kept = [r for r in SEARCHED if r in RECORDED_H27 or fits[r]["status"] == "fitted"]
    paths21 = {**{r: REPO / SEARCHED[r][0] for r in kept}, **{r: REPO / p for r, (p, _) in ADDED.items()}}
    paths27 = {**{r: (H27 / "axes" / f"{r}.json") if r in RECORDED_H27 else OUT_AXES / f"{r}.json" for r in kept},
               **{r: REPO / p for r, (_, p) in ADDED.items()}}
    h21b, h27 = score_pool("h21b", H21B, paths21), score_pool("h27", H27, paths27)
    gate = gates(h21b, h27)
    bad = [r for r, g in gate["variants_match"].items() if not g["ok"]]
    assert gate["floor_h21b"] and gate["floor_h27"] and all(gate["recorded_rank_averaged"].values()), gate
    rows = [r for r in paths21 if r not in bad]
    order = sorted(rows, key=lambda r: -h21b["rows"][r]["variants"])
    distinct = collapse_identical(order, h21b.pop("_signature"))
    h27.pop("_signature")
    by_score = statistics(rows, h21b, h27, [r for r in rows if r in SEARCHED], distinct)
    out = {"label": LABEL, "draws": DRAWS, "seed": SEED, "top": TOP, "rows": rows,
           "dropped_at_fit": {r: f for r, f in fits.items() if f["status"] == "dropped"},
           "dropped_at_gate": bad, "fits": fits, "gates": gate, "h21b": h21b, "h27": h27,
           "statistics": by_score, "reading": reading(by_score)}
    args.output.write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out["reading"], indent=1))


if __name__ == "__main__":
    main()
