"""Which H21b score, and which margin over m23, should freeze a new method? (protocol.md, committed first: 39c90c1.)
Post hoc, exploratory, descriptive: rescores of the 24 rank-transfer rows with their recorded axes; nothing is refit,
nothing is selected, H27's locked read is unchanged.

One command, from the repo root:

    nice -n 10 env PYTHONPATH=src /opt/miniconda3/bin/python results/h21/freeze-rule/run.py
"""
from __future__ import annotations

import importlib.util
import json
from math import comb
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
_spec = importlib.util.spec_from_file_location("rank_transfer_why", REPO / "results/h21/rank-transfer-why/run.py")
why = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(why)
rt = why.rt
import score_views  # noqa: E402  (on the path rank-transfer/run.py set)

LABEL = "post hoc, exploratory, descriptive; protocol results/h21/freeze-rule/protocol.md (39c90c1)"
DRAWS, SEED, TOL = 2000, 0, 1e-9
REFERENCE = "m23"
WITHOUT_PEDESTRIANS = ["F2D_CustomObstacles", "F2D_Wall"]
CANDIDATES = {"A": "three-unit score (top-10, named units)", "B": "floor ratio (rank-averaged, primary units)",
              "C": "three-unit score without PedestriansOnRoad (top-10, CustomObstacles and Wall)",
              "D": "per-unit median margin (rank-averaged, primary units)"}


# ---------- arithmetic (tested in tests/test_freeze_rule.py) ----------

def interval(draws: np.ndarray) -> list[float]:
    return [float(np.percentile(draws, 2.5)), float(np.percentile(draws, 97.5))]


def fitted_bar(lower: np.ndarray, positive: np.ndarray, keep: np.ndarray) -> float:
    """Lowest bar, never below 0, that freezes none of the kept rows whose outcome is not positive."""
    losers = lower[keep & ~positive]
    return max(0.0, float(losers.max())) if len(losers) else 0.0


def tally(frozen: np.ndarray, positive: np.ndarray) -> dict:
    n_pos, n, k = int(positive.sum()), len(positive), int(frozen.sum())
    return {"frozen": k, "hits": int((frozen & positive).sum()), "false_freezes": int((frozen & ~positive).sum()),
            "misses": int((~frozen & positive).sum()), "correct_passes": int((~frozen & ~positive).sum()),
            "base_rate": [n_pos, n], "chance_no_false_freeze_if_random": comb(n_pos, k) / comb(n, k)}


def freeze_rules(lower: np.ndarray, positive: np.ndarray) -> dict:
    """Default rule (lower > 0), leave-one-row-out fitted rule, and the bar fitted on every row."""
    everyone = np.ones(len(lower), dtype=bool)
    bars = np.array([fitted_bar(lower, positive, everyone & (np.arange(len(lower)) != i)) for i in range(len(lower))])
    loo = lower > bars
    return {"default": tally(lower > 0, positive), "loo_fitted": tally(loo, positive),
            "loo_frozen_rows": np.flatnonzero(loo).tolist(), "loo_bars": bars.tolist(),
            "bar_all_rows": fitted_bar(lower, positive, everyone)}


def passes(rho_interval: list[float], loo: dict) -> bool:
    return rho_interval[0] > 0 and loo["frozen"] >= 1 and loo["false_freezes"] == 0


def reading(cands: dict[str, dict]) -> dict:
    """Protocol rule: exactly one passing candidate, or one with strictly more hits than every other passing one."""
    passing = {c: v["primary"]["loo_fitted"]["hits"] for c, v in cands.items()
               if passes(v["spearman_interval"], v["primary"]["loo_fitted"])}
    best = [c for c, h in passing.items() if h == max(passing.values())] if passing else []
    clear = len(best) == 1
    return {"passing": sorted(passing), "answer": best[0] if clear else None, "clear": clear,
            "reading": f"candidate {best[0]} ({CANDIDATES[best[0]]}) with bar {cands[best[0]]['primary']['bar_all_rows']:.6g}"
            if clear else "the 24 rows do not decide the freeze score"}


# ---------- scoring ----------

def unit_draws(name: str, res: Path, paths: dict[str, Path], units: list[str]) -> dict[str, dict[str, np.ndarray]]:
    """row -> metric -> (units, draws) under the pair bootstrap; draw 0 is the point estimate."""
    model = rt.load_model(name, res / "manifest.json", res / "routes.jsonl", None)
    weights = score_views.build_pool({name: model}, DRAWS, SEED).weights[name]
    index = {r: i for i, r in enumerate(model.ids)}
    gaps = score_views.membership([model.failing_slice(u) for u in units], index)
    out = {}
    for row, path in paths.items():
        (run,) = rt.read_axes(path)
        distinct = score_views.first_distinct([frozenset(r for r in axis if r in index) for axis in run])
        out[row] = score_views.run_unit_scores(score_views.membership(distinct, index), gaps, weights)
    return out


def candidate_draws(per: dict, units: list[str], primary: list[str], floor: float) -> dict[str, np.ndarray]:
    """Per candidate, the row's per-draw value; D is defined only as a margin, so it is returned per unit."""
    pick = lambda metric, keep: per[metric][[units.index(u) for u in keep]]  # noqa: E731
    return {"A": pick("top10", rt.NAMED).mean(axis=0), "B": pick("rank_averaged", primary).mean(axis=0) / floor,
            "C": pick("top10", WITHOUT_PEDESTRIANS).mean(axis=0), "D": pick("rank_averaged", primary)}


def margins(scores: dict, rows: list[str], units: list[str], primary: list[str], floor: float) -> dict:
    """candidate -> row -> per-draw margin over m23 (paired draws)."""
    vals = {r: candidate_draws(scores[r], units, primary, floor) for r in rows}
    ref = vals[REFERENCE]
    out = {c: {} for c in CANDIDATES}
    for r in rows:
        for c in ("A", "B", "C"):
            out[c][r] = vals[r][c] - ref[c]
        out["D"][r] = np.median(vals[r]["D"] - ref["D"], axis=0)
    return out, vals


def gate(rows: list[str], vals: dict, stored: dict) -> dict:
    worst = 0.0
    for pool in ("h21b", "h27"):
        floor = stored[pool]["floor"]
        for r in rows:
            rec = stored[pool]["rows"][r]
            worst = max(worst, abs(vals[pool][r]["A"][0] - rec["variants"]),
                        abs(vals[pool][r]["B"][0] * floor - rec["rank_averaged_primary"]),
                        abs(vals[pool][r]["B"][0] - rec["floor_ratio"]))
    rho_diff = {}
    for score, c in (("variants", "A"), ("floor_ratio", "B")):
        x, y = (np.array([vals[p][r][c][0] for r in rows]) for p in ("h21b", "h27"))
        rho_diff[score] = abs(why.spearman(x, y) - stored["statistics"][score]["all"]["spearman"])
    assert worst < TOL and all(d < TOL for d in rho_diff.values()), (worst, rho_diff)
    return {"largest_score_difference": worst, "spearman_difference": rho_diff, "limit": TOL}


def main() -> None:
    stored = json.loads(rt.HERE.joinpath("rank-transfer.json").read_text())
    rows = stored["rows"]
    paths = dict(zip(("h21b", "h27"), why.row_paths(rows)))
    res = {"h21b": rt.H21B, "h27": rt.H27}
    marg, vals, units = {}, {}, {}
    for pool in ("h21b", "h27"):
        primary = stored[pool]["primary_units"]
        units[pool] = sorted(set(primary) | set(rt.NAMED))
        scores = unit_draws(pool, res[pool], paths[pool], units[pool])
        marg[pool], vals[pool] = margins(scores, rows, units[pool], primary, stored[pool]["floor"])
    checked = gate(rows, vals, stored)

    judged = [r for r in rows if r != REFERENCE]
    summary = lambda m: {"point": float(m[0]), "interval": interval(m[1:])}  # noqa: E731
    table = {c: {p: {r: summary(marg[p][c][r]) for r in rows} for p in marg} for c in CANDIDATES}
    h27_primary = table["B"]["h27"]
    outcomes = {"primary": np.array([h27_primary[r]["point"] > 0 for r in judged]),
                "clear_on_h27": np.array([h27_primary[r]["interval"][0] > 0 for r in judged])}
    picks = np.random.default_rng(SEED).integers(0, len(rows), size=(DRAWS, len(rows)))
    cands = {}
    for c in CANDIDATES:
        lower = np.array([table[c]["h21b"][r]["interval"][0] for r in judged])
        point = np.array([table[c]["h21b"][r]["point"] for r in judged])
        own = np.array([table[c]["h27"][r]["point"] > 0 for r in judged])
        x, y = (np.array([table[c][p][r]["point"] for r in rows]) for p in ("h21b", "h27"))
        boot = np.array([why.spearman(x[p], y[p]) for p in picks])
        cands[c] = {"name": CANDIDATES[c], "spearman": why.spearman(x, y),
                    "spearman_interval": interval(boot[np.isfinite(boot)]),
                    "spearman_draws_undefined": int(np.isnan(boot).sum()),
                    "primary": freeze_rules(lower, outcomes["primary"]),
                    "own_score": freeze_rules(lower, own),
                    "clear_on_h27": freeze_rules(lower, outcomes["clear_on_h27"]),
                    "point_rule": freeze_rules(point, outcomes["primary"])}
        for rule in ("primary", "own_score", "clear_on_h27", "point_rule"):
            cands[c][rule]["loo_frozen_rows"] = [judged[i] for i in cands[c][rule]["loo_frozen_rows"]]
    out = {"label": LABEL, "draws": DRAWS, "seed": SEED, "rows": rows, "judged": judged, "reference": REFERENCE,
           "units": {"named": rt.NAMED, "without_pedestrians": WITHOUT_PEDESTRIANS,
                     "primary": {p: stored[p]["primary_units"] for p in ("h21b", "h27")}},
           "floors": {p: stored[p]["floor"] for p in ("h21b", "h27")}, "gate": checked,
           "margins": table, "candidates": cands, "reading": reading(cands)}
    (HERE / "freeze.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps({"gate": checked, "reading": out["reading"],
                      **{c: {"rho": [v["spearman"], v["spearman_interval"]],
                             "default": v["primary"]["default"], "loo": v["primary"]["loo_fitted"],
                             "bar": v["primary"]["bar_all_rows"]} for c, v in cands.items()}}, indent=1))


if __name__ == "__main__":
    main()
