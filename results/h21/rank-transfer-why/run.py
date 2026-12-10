"""Why do the two rank-transfer scores disagree, and what is an H21b lead over m23 worth on H27?
(protocol.md, committed first: cd31474.) Post hoc, exploratory, descriptive: rescores of the 24 rank-transfer rows
with their recorded axes; nothing is refit, nothing is selected, H27's locked read is unchanged.

One command, from the repo root:

    nice -n 10 env PYTHONPATH=src /opt/miniconda3/bin/python results/h21/rank-transfer-why/run.py
"""
from __future__ import annotations

import importlib.util
import json
from pathlib import Path

import numpy as np
from scipy import stats

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
_spec = importlib.util.spec_from_file_location("rank_transfer", REPO / "results/h21/rank-transfer/run.py")
rt = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(rt)
import score_views  # noqa: E402  (on the path rank-transfer/run.py set)

LABEL = "post hoc, exploratory, descriptive; protocol results/h21/rank-transfer-why/protocol.md (cd31474)"
STORED = REPO / "results/h21/rank-transfer/rank-transfer.json"
DRAWS, SEED, TOL = 2000, 0, 1e-9
METRICS = ("top10", "rank_averaged")
SEARCH_ONLY = ("F2D_CustomObstacles", "F2D_PedestriansOnRoad")
REFERENCE = "m23"


# ---------- arithmetic (tested in tests/test_rank_transfer_why.py) ----------

def spearman(x: np.ndarray, y: np.ndarray) -> float:
    """Spearman's rho with ties averaged; nan when either side is constant."""
    if np.ptp(x) == 0 or np.ptp(y) == 0:
        return float("nan")
    return float(stats.spearmanr(x, y)[0])


def interval(values: np.ndarray) -> list[float] | None:
    finite = values[np.isfinite(values)]
    return [float(np.percentile(finite, 2.5)), float(np.percentile(finite, 97.5))] if len(finite) else None


def rho_cell(x: np.ndarray, y: np.ndarray, picks: np.ndarray) -> dict:
    boot = np.array([spearman(x[p], y[p]) for p in picks])
    return {"spearman": spearman(x, y), "interval": interval(boot), "draws_undefined": int(np.isnan(boot).sum()),
            "_boot": boot}


def contrast(high: dict, low: dict) -> dict:
    """Paired difference high minus low over the same draws; draws undefined in either cell are left out."""
    diff = high["_boot"] - low["_boot"]
    return {"difference": high["spearman"] - low["spearman"], "interval": interval(diff),
            "draws_used": int(np.isfinite(diff).sum())}


def ols(x: np.ndarray, y: np.ndarray) -> tuple[float, float]:
    """Intercept and slope of y on x; nan when x is constant."""
    dx = x - x.mean()
    sxx = float(dx @ dx)
    if sxx == 0:
        return float("nan"), float("nan")
    slope = float(dx @ (y - y.mean())) / sxx
    return float(y.mean() - slope * x.mean()), slope


def loo_residuals(x: np.ndarray, y: np.ndarray) -> np.ndarray:
    """y_i minus its prediction from the fit on every other row."""
    out = np.empty(len(x))
    for i in range(len(x)):
        keep = np.arange(len(x)) != i
        a, b = ols(x[keep], y[keep])
        out[i] = y[i] - (a + b * x[i])
    return out


def margins(a: float, b: float, residuals: np.ndarray) -> dict:
    """Break-even margin d0 (predicted margin 0) and d+ (prediction interval's lower end at 0); None unless b > 0."""
    lo, hi = float(np.percentile(residuals, 2.5)), float(np.percentile(residuals, 97.5))
    ok = b > 0
    return {"residual_interval": [lo, hi], "d0": -a / b if ok else None, "d_plus": (-lo - a) / b if ok else None}


def regression(x: np.ndarray, y: np.ndarray, picks: np.ndarray) -> dict:
    a, b = ols(x, y)
    boot = np.array([ols(x[p], y[p]) for p in picks])
    positive = boot[:, 1] > 0
    d0_boot = np.where(positive, -boot[:, 0] / np.where(positive, boot[:, 1], 1), np.nan)
    resid = loo_residuals(x, y)
    return {"intercept": a, "slope": b, "slope_interval": interval(boot[:, 1]),
            "slope_draws_undefined": int(np.isnan(boot[:, 1]).sum()),
            "slope_draws_not_positive": int((~positive & ~np.isnan(boot[:, 1])).sum()),
            "d0_interval_descriptive": interval(d0_boot), "loo_residuals": resid.tolist(),
            **margins(a, b, resid), "largest_h21b_margin": float(x.max())}


def variance_shares(terms: dict[str, np.ndarray]) -> dict[str, float]:
    """Each term's share of the variance of their sum across rows: cov(term, total) / var(total); sums to 1."""
    total = sum(terms.values())
    dt = total - total.mean()
    return {k: float((v - v.mean()) @ dt / (dt @ dt)) for k, v in terms.items()}


def reading_a(contrasts: dict) -> dict:
    """Rule (a): unit set if every unit-set contrast is wholly above 0; metric if every metric contrast is."""
    above = lambda c: c["interval"] is not None and c["interval"][0] > 0  # noqa: E731
    units = all(above(contrasts[f"unit_set:{m}"]) for m in METRICS)
    metric = all(above(contrasts[f"metric:{g}"]) for g in ("named", "primary"))
    names = [n for n, hit in (("the unit set", units), ("the metric", metric)) if hit]
    return {"unit_set": units, "metric": metric, "clear": bool(names),
            "reading": "attributed to " + " and ".join(names) if names else "no conclusion: not attributed"}


def reading_b(reg: dict) -> str:
    lo, hi = reg["slope_interval"]
    if lo <= 0:
        return "an H21b lead is not shown to carry over (slope interval contains 0)"
    if hi >= 1:
        return "carry-over shown, shrinkage not shown (slope interval contains 1)"
    tail = "" if reg["d_plus"] <= reg["largest_h21b_margin"] else "; no H21b lead among the 24 rows reached d+"
    return "H21b scores regress toward the mean; a positive H27 margin is predicted only from d+ upward" + tail


# ---------- scoring ----------

def row_paths(rows: list[str]) -> tuple[dict, dict]:
    h21b = {r: REPO / (rt.SEARCHED[r][0] if r in rt.SEARCHED else rt.ADDED[r][0]) for r in rows}
    h27 = {r: (rt.H27 / "axes" / f"{r}.json") if r in rt.RECORDED_H27
           else (rt.OUT_AXES / f"{r}.json") if r in rt.SEARCHED else REPO / rt.ADDED[r][1] for r in rows}
    return h21b, h27


def unit_groups(primary: list[str]) -> dict[str, list[str]]:
    return {"named": rt.NAMED, "primary": primary, "other": [u for u in primary if u not in SEARCH_ONLY]}


def score_pool(name: str, res: Path, paths: dict[str, Path], primary: list[str], singles: list[str]) -> dict:
    model = rt.load_model(name, res / "manifest.json", res / "routes.jsonl", None)
    weights = np.ones((1, len(model.ids)))
    out = {}
    for row, path in paths.items():
        runs = rt.read_axes(path)
        group = {g: score_views.model_row_scores(model, weights, runs, units) for g, units in unit_groups(primary).items()}
        single = score_views.model_row_scores(model, weights, runs, singles)
        out[row] = {**{f"{g}:{m}": float(s[m]["score"][0]) for g, s in group.items() for m in METRICS},
                    **{f"unit:{u}:{m}": float(single[m]["per_unit"][u]) for u in singles for m in METRICS}}
    return out


def gate(rows: list[str], scores: dict, stored: dict) -> dict:
    worst = 0.0
    for pool in ("h21b", "h27"):
        floor = stored[pool]["floor"]
        for r in rows:
            s, rec = scores[pool][r], stored[pool]["rows"][r]
            for mine, theirs in ((s["named:top10"], rec["variants"]),
                                 (s["primary:rank_averaged"], rec["rank_averaged_primary"]),
                                 (s["primary:rank_averaged"] / floor, rec["floor_ratio"])):
                worst = max(worst, abs(mine - theirs))
    rho_diff = {}
    for score, key in (("variants", "named:top10"), ("floor_ratio", "primary:rank_averaged")):
        x = np.array([scores["h21b"][r][key] for r in rows])
        y = np.array([scores["h27"][r][key] for r in rows])
        rho_diff[score] = abs(spearman(x, y) - stored["statistics"][score]["all"]["spearman"])
    assert worst < TOL and all(d < TOL for d in rho_diff.values()), (worst, rho_diff)
    return {"largest_score_difference": worst, "spearman_difference": rho_diff, "limit": TOL}


def series(scores: dict, rows: list[str], key: str) -> tuple[np.ndarray, np.ndarray]:
    return (np.array([scores["h21b"][r][key] for r in rows]), np.array([scores["h27"][r][key] for r in rows]))


def main() -> None:
    stored = json.loads(STORED.read_text())
    rows = stored["rows"]
    primary = {p: stored[p]["primary_units"] for p in ("h21b", "h27")}
    singles = sorted(set(rt.NAMED) | set(primary["h21b"]) | set(primary["h27"]))
    paths21, paths27 = row_paths(rows)
    scores = {"h21b": score_pool("h21b", rt.H21B, paths21, primary["h21b"], singles),
              "h27": score_pool("h27", rt.H27, paths27, primary["h27"], singles)}
    checked = gate(rows, scores, stored)
    picks = np.random.default_rng(SEED).integers(0, len(rows), size=(DRAWS, len(rows)))
    keys = [f"{g}:{m}" for g in ("named", "primary", "other") for m in METRICS]
    keys += [f"unit:{u}:{m}" for u in singles for m in METRICS]
    cells = {k: rho_cell(*series(scores, rows, k), picks) for k in keys}
    contrasts = {**{f"unit_set:{m}": contrast(cells[f"other:{m}"], cells[f"named:{m}"]) for m in METRICS},
                 **{f"metric:{g}": contrast(cells[f"{g}:rank_averaged"], cells[f"{g}:top10"])
                    for g in ("named", "primary")}}
    searched = [r for r in rows if r in rt.SEARCHED]
    extra = {"note": "not in the protocol; added after the first run, descriptive only",
             "more_units": {m: contrast(cells[f"primary:{m}"], cells[f"named:{m}"]) for m in METRICS},
             "named_top10_variance_shares": {
                 f"{pool}:{name}": variance_shares({u: np.array([scores[pool][r][f"unit:{u}:top10"] / 3 for r in keep])
                                                    for u in rt.NAMED})
                 for pool in ("h21b", "h27") for name, keep in (("all", rows), ("searched", searched))},
             "named_top10_distinct_values_searched": {
                 f"{pool}:{u}": len({round(scores[pool][r][f"unit:{u}:top10"], 12) for r in searched})
                 for pool in ("h21b", "h27") for u in rt.NAMED}}
    regressions = {}
    for score, key in (("variants", "named:top10"), ("floor_ratio", "primary:rank_averaged")):
        x, y = series(scores, rows, key)
        if score == "floor_ratio":
            x, y = x / stored["h21b"]["floor"], y / stored["h27"]["floor"]
        ref = rows.index(REFERENCE)
        regressions[score] = regression(x - x[ref], y - y[ref], picks)
        regressions[score]["reading"] = reading_b(regressions[score])
    out = {"label": LABEL, "draws": DRAWS, "seed": SEED, "rows": rows, "reference": REFERENCE,
           "units": {"named": rt.NAMED, "primary": primary, "singles": singles,
                     "other": {p: unit_groups(primary[p])["other"] for p in primary}},
           "gate": checked, "scores": scores, "floors": {p: stored[p]["floor"] for p in primary},
           "cells": {k: {f: v for f, v in c.items() if f != "_boot"} for k, c in cells.items()},
           "contrasts": contrasts, "post_protocol_descriptive": extra, "reading_a": reading_a(contrasts), "regression": regressions}
    (HERE / "why.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps({"gate": checked, "reading_a": out["reading_a"],
                      "reading_b": {s: r["reading"] for s, r in regressions.items()}}, indent=1))


if __name__ == "__main__":
    main()
