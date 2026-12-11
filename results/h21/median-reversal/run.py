"""Why does the per-unit median margin over m23 reverse rank between H21b and H27? (protocol.md, committed first:
b2a9e41.) Post hoc, exploratory, descriptive: point rescores from stored per-unit scores; nothing is refit.

    PYTHONPATH=src /opt/miniconda3/bin/python results/h21/median-reversal/run.py
"""
from __future__ import annotations

import importlib.util
import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
_spec = importlib.util.spec_from_file_location("freeze_rule", REPO / "results/h21/freeze-rule/run.py")
fr = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(fr)

LABEL = "post hoc, exploratory, descriptive; protocol results/h21/median-reversal/protocol.md (b2a9e41)"
POOLS = ("h21b", "h27")
DRAWS, SEED, TOL = 2000, 0, 1e-9
REFERENCE, OTHER_REFERENCE = "m23", "B3_behaviour"


# ---------- arithmetic (tested in tests/test_median_reversal.py) ----------

def unit_margins(scores: dict, row: str, ref: str, units: list[str]) -> dict[str, float]:
    key = "unit:{}:rank_averaged".format
    return {u: scores[row][key(u)] - scores[ref][key(u)] for u in units}


def median_units(margins: dict[str, float]) -> list[str]:
    """Unit(s) at the median position: the middle one for an odd count, the two middle ones for an even count.
    Ties are broken by unit name, so the choice is deterministic."""
    order = sorted(margins, key=lambda u: (margins[u], u))
    n = len(order)
    return order[n // 2:n // 2 + 1] if n % 2 else order[n // 2 - 1:n // 2 + 1]


def rho_with_interval(x: np.ndarray, y: np.ndarray) -> dict:
    picks = np.random.default_rng(SEED).integers(0, len(x), size=(DRAWS, len(x)))
    boot = np.array([fr.why.spearman(x[p], y[p]) for p in picks])
    interval = fr.interval(boot[np.isfinite(boot)])
    return {"rho": fr.why.spearman(x, y), "interval": interval, "undefined_draws": int(np.isnan(boot).sum()),
            "reversal_removed": bool(interval[1] >= 0)}


# ---------- variants ----------

def variant(scores: dict, rows: list[str], ref: str, units: dict[str, list[str]]) -> dict:
    vals = {p: np.array([float(np.median(list(unit_margins(scores[p], r, ref, units[p]).values()))) for r in rows])
            for p in POOLS}
    return {"rows": rows, "values": {p: vals[p].tolist() for p in POOLS}, **rho_with_interval(vals["h21b"], vals["h27"])}


def gate(base: dict, frozen: dict) -> dict:
    stored = frozen["candidates"]["D"]
    worst = max(abs(v - frozen["margins"]["D"][p][r]["point"])
                for p in POOLS for r, v in zip(base["rows"], base["values"][p]))
    diffs = [abs(base["rho"] - stored["spearman"])] + [abs(a - b) for a, b in zip(base["interval"],
                                                                                  stored["spearman_interval"])]
    assert worst < TOL and max(diffs) < TOL, (worst, diffs)
    return {"largest_margin_difference": worst, "largest_spearman_difference": max(diffs), "limit": TOL}


def main() -> None:
    scores = json.loads((REPO / "results/h21/rank-transfer-why/why.json").read_text())["scores"]
    frozen = json.loads((REPO / "results/h21/freeze-rule/freeze.json").read_text())
    rows, primary = frozen["rows"], frozen["units"]["primary"]
    base = variant(scores, rows, REFERENCE, primary)
    checked = gate(base, frozen)

    common = [u for u in primary["h21b"] if u in primary["h27"]]
    searched = [r for r in rows if r not in fr.rt.ADDED]
    every_unit = sorted(set(primary["h21b"]) | set(primary["h27"]))
    tests = {
        "a_common_units": variant(scores, rows, REFERENCE, {p: common for p in POOLS}),
        "b_reference_B3_behaviour": variant(scores, rows, OTHER_REFERENCE, primary),
        "c_leave_one_unit_out": {u: variant(scores, rows, REFERENCE, {p: [v for v in primary[p] if v != u]
                                                                      for p in POOLS}) for u in every_unit},
        "d_searched_rows_only": variant(scores, searched, REFERENCE, primary),
    }
    supported = {"a": tests["a_common_units"]["reversal_removed"],
                 "b": tests["b_reference_B3_behaviour"]["reversal_removed"],
                 "c": any(v["reversal_removed"] for v in tests["c_leave_one_unit_out"].values()),
                 "d": tests["d_searched_rows_only"]["reversal_removed"]}
    named = [k for k, v in supported.items() if v]
    reading = ("the reason is not among these four" if not named else
               f"explanation ({named[0]}) is the reason D reverses on these rows" if len(named) == 1 else
               f"explanations {', '.join(named)} are supported and not separable on these rows")

    medians = {r: {p: median_units(unit_margins(scores[p], r, REFERENCE, primary[p])) for p in POOLS} for r in rows}
    ref_margins = {p: {u: scores[p][OTHER_REFERENCE][f"unit:{u}:rank_averaged"]
                       - scores[p][REFERENCE][f"unit:{u}:rank_averaged"] for u in primary[p]} for p in POOLS}
    own = {p: np.array([float(np.median([scores[p][r][f"unit:{u}:rank_averaged"] for u in primary[p]]))
                        for r in rows]) for p in POOLS}
    change = lambda keep: float(np.mean([base["values"]["h27"][i] - base["values"]["h21b"][i]  # noqa: E731
                                         for i, r in enumerate(rows) if keep(r)]))
    descriptive = {
        "median_units_m23": medians,
        "rows_median_units_disjoint": [r for r in rows if r != REFERENCE
                                       and not set(medians[r]["h21b"]) & set(medians[r]["h27"])],
        "m23_unit_scores": {p: {u: scores[p][REFERENCE][f"unit:{u}:rank_averaged"] for u in primary[p]} for p in POOLS},
        "B3_behaviour_minus_m23_per_unit": ref_margins,
        "rho_by_reference": {ref: variant(scores, rows, ref, primary)["rho"] for ref in rows},
        "rho_reference_free_median": fr.why.spearman(own["h21b"], own["h27"]),
        "mean_change_h27_minus_h21b": {"searched": change(lambda r: r in searched),
                                       "added": change(lambda r: r not in searched)},
    }
    out = {"label": LABEL, "draws": DRAWS, "seed": SEED, "reference": REFERENCE, "rows": rows, "searched": searched,
           "units": {"primary": primary, "common": common}, "gate": checked, "base": base, "tests": tests,
           "supported": supported, "reading": reading, "descriptive": descriptive}
    (HERE / "reversal.json").write_text(json.dumps(out, indent=1) + "\n")
    brief = lambda v: [round(v["rho"], 3), [round(e, 3) for e in v["interval"]], v["reversal_removed"]]  # noqa: E731
    print(json.dumps({"gate": checked, "base": brief(base),
                      "a": brief(tests["a_common_units"]), "b": brief(tests["b_reference_B3_behaviour"]),
                      "c": {u: brief(v) for u, v in tests["c_leave_one_unit_out"].items()},
                      "d": brief(tests["d_searched_rows_only"]), "supported": supported, "reading": reading},
                     indent=1))


if __name__ == "__main__":
    main()
