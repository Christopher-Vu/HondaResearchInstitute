"""Leave-one-pair-out and pair leverage on H21b and H27 (protocol.md, committed first). Post hoc, exploratory,
descriptive: rescores of stored axes, nothing is refit.

    PYTHONPATH=src /opt/miniconda3/bin/python results/h21/pair-influence/run.py > results/h21/pair-influence/run.log
"""
from __future__ import annotations

import csv
import filecmp
import json
import re
import sys
from functools import lru_cache
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path.insert(0, str(REPO / "results/h21/rescore-final"))
from score_views import (Model, first_distinct, load_model, membership, pair_key, read_axes,  # noqa: E402
                         run_unit_scores, unit_sets, units_rule)

LABEL = "post hoc, exploratory, descriptive; protocol results/h21/pair-influence/protocol.md"
TOL = 1e-9
TIE_DECIMALS = 12
KS = (1, 2, 3)
METRICS = ("rank_averaged", "top10")
FOCUS_PAIR = "f2d-86"
RIVALS = ("m40", "B3_behaviour", "B3_infraction", "j92")
REFERENCE = ("B3_infraction", "B3_behaviour")
VERDICT_RIVAL = "B3_behaviour"
PAIR_FORMAT = re.compile(r"^f2d-(\d+)$")
SEED_SUFFIX = re.compile(r"-s\d+$")
H21B_AXES = REPO / "results/h21/h21b/axes"
H27_AXES = REPO / "results/h27/axes"
STEMS = {"m23": "m23", "m40": "m40", "B3_behaviour": "b3_behaviour", "B3_infraction": "b3_infraction"}
POOLS = {
    "h21b": {"res": REPO / "results/h21/h21b", "routes": 593, "failing": 174,
             "axes": {**{row: H21B_AXES / f"{stem}.json" for row, stem in STEMS.items()},
                      "j92": REPO / "results/h21/j91/axes/j92.json"}},
    "h27": {"res": REPO / "results/savio/f2d-h27/res", "routes": 393, "failing": 126,
            "axes": {row: H27_AXES / f"{stem}.json" for row, stem in STEMS.items()}},
}
H27_COPY = REPO / "results/h27"
STORED = {"top10": REPO / "results/h21/top10-secondary/top10.json", "read": REPO / "results/h27/read.json",
          "decomp": REPO / "results/h21/h27-unit-decomp/decomp.json",
          "j92": REPO / "results/h21/j91/rankavg-j92-vs-m23.json"}


def pair_number(pair: str) -> int:
    return int(PAIR_FORMAT.match(pair).group(1))


# ---------- scoring a reduced pool ----------

def reduced_scores(model: Model, runs: dict[str, list[list[str]]], removed: frozenset[str],
                   units: list[str] | None) -> dict:
    """score(full minus the removed pairs): each row's RA and T10, and per-unit values. units=None re-evaluates
    admission on the reduced pool (prereg primary: admitted minus Wall)."""
    pool = Model(model.name, [r for r in model.routes if pair_key(r) not in removed])
    if units is None:
        units = unit_sets(units_rule(pool)["admitted"], [])["primary"]
    assert units, f"no unit admitted after removing {sorted(removed)}"
    index = {r: i for i, r in enumerate(pool.ids)}
    gaps = membership([pool.failing_slice(u) for u in units], index)
    ones = np.ones((1, len(index)))
    rows = {}
    for row, run in runs.items():
        axes = first_distinct([frozenset(r for r in axis if r in index) for axis in run])
        per_unit = run_unit_scores(membership(axes, index), gaps, ones)
        rows[row] = {m: {"score": float(per_unit[m][:, 0].mean()),
                         "per_unit": dict(zip(units, per_unit[m][:, 0].tolist()))} for m in METRICS}
    return {"units": units, "rows": rows}


def quantities(scored: dict, per_unit: bool) -> dict[str, float]:
    """Flat map of every quantity the protocol names."""
    rows = scored["rows"]
    out = {}
    for row, cell in rows.items():
        for m in METRICS:
            out[f"score:{row}:{m}"] = cell[m]["score"]
            if per_unit:
                out.update({f"unit:{row}:{m}:{u}": v for u, v in cell[m]["per_unit"].items()})
    contrasts = [("m23", rival) for rival in RIVALS] + [REFERENCE]
    for a, b in ((a, b) for a, b in contrasts if a in rows and b in rows):
        for m in METRICS:
            out[f"contrast:{a}-{b}:{m}"] = rows[a][m]["score"] - rows[b][m]["score"]
    return out


class Pool:
    """One pool and one admission mode; scores of reduced pools are cached by removed set."""

    def __init__(self, model: Model, runs: dict, full_units: list[str], mode: str):
        self.model, self.runs, self.mode = model, runs, mode
        self.full_units = full_units
        self.pairs = sorted({pair_key(r) for r in model.routes}, key=pair_number)
        self._cached = lru_cache(maxsize=None)(self._score)

    def _score(self, removed: frozenset[str]) -> tuple[dict, list[str]]:
        scored = reduced_scores(self.model, self.runs, removed, self.full_units if self.mode == "F" else None)
        return quantities(scored, per_unit=self.mode == "F"), scored["units"]

    def values(self, removed=frozenset()) -> dict[str, float]:
        return self._cached(frozenset(removed))[0]

    def units(self, removed=frozenset()) -> list[str]:
        return self._cached(frozenset(removed))[1]


# ---------- influence ----------

def order(deltas: dict[str, float], largest: bool) -> list[str]:
    """Pairs by delta (largest or most negative first); deltas equal to 12 decimals tie, and ties go to smaller N."""
    sign = -1 if largest else 1
    return sorted(deltas, key=lambda p: (sign * round(deltas[p], TIE_DECIMALS), pair_number(p)))


def flips(full: float, without: float) -> bool:
    return (full > 0 and without <= 0) or (full < 0 and without >= 0)


def band(shares: dict[int, float | None]) -> str:
    if shares[1] is None:
        return "no lead"
    if shares[1] >= 0.5:
        return "single-pair"
    if max(shares[2], shares[3]) >= 0.5:
        return "few-pair"
    return "distributed"


def removal(pool: Pool, quantity: str, full: float, ranked: list[str], k: int) -> dict:
    without = pool.values(ranked[:k])[quantity]
    cell = {"pairs": ranked[:k], "without": without, "drop": full - without,
            "share": (full - without) / full if full > 0 else None}
    if quantity.startswith("contrast:"):
        cell["flips"] = flips(full, without)
    return cell


def summarize(pool: Pool, quantity: str, deltas: dict[str, float]) -> dict:
    full = pool.values()[quantity]
    ranked = order(deltas, largest=True)
    positive = sum(d for d in deltas.values() if d > 1e-12)
    top = {k: removal(pool, quantity, full, ranked, k) for k in KS}
    shares = {k: top[k]["share"] for k in KS}
    out = {"full": full, "top_pair": ranked[0], "top_delta": deltas[ranked[0]],
           "top_is_focus": ranked[0] == FOCUS_PAIR, "focus_delta": deltas[FOCUS_PAIR],
           "focus_rank": ranked.index(FOCUS_PAIR) + 1,
           "nonzero": sum(abs(d) > 1e-12 for d in deltas.values()),
           "c1": deltas[ranked[0]] / positive if positive > 0 else None,
           "top": {str(k): v for k, v in top.items()}, "band": band(shares)}
    if quantity.startswith("contrast:"):
        low = order(deltas, largest=False)
        out["bottom_pair"], out["bottom_delta"] = low[0], deltas[low[0]]
        out["bottom"] = {str(k): removal(pool, quantity, full, low, k) for k in KS}
        out["single_flips"] = sorted((p for p in pool.pairs if flips(full, full - deltas[p])), key=pair_number)
    return out


def influence(pool: Pool) -> tuple[dict, list[list]]:
    """Every quantity's leave-one-pair-out deltas, summary, and the csv rows."""
    full = pool.values()
    deltas = {q: {} for q in full}
    rows = []
    for p in pool.pairs:
        without = pool.values({p})
        for q, value in full.items():
            deltas[q][p] = value - without[q]
            rows.append([pool.mode, q, p, value, without[q], deltas[q][p]])
    return {q: summarize(pool, q, deltas[q]) for q in full}, rows


def admission_changes(pool: Pool) -> dict[str, dict]:
    """Pairs whose single removal changes the re-evaluated unit list."""
    base = set(pool.units())
    out = {}
    for p in pool.pairs:
        now = set(pool.units({p}))
        if now != base:
            out[p] = {"dropped": sorted(base - now), "added": sorted(now - base)}
    return out


def verdict(summaries: dict[str, dict]) -> dict:
    keys = {m: f"contrast:m23-{VERDICT_RIVAL}:{m}" for m in METRICS}
    bands = {m: summaries[keys[m]]["band"] for m in METRICS}
    first, second = bands.values()
    return {"bands": bands, "verdict": first if first == second else "mixed"}


# ---------- loading and gate ----------

def load(name: str) -> tuple[Model, dict, list[str]]:
    res = POOLS[name]["res"]
    model = load_model(name, res / "manifest.json", res / "routes.jsonl", None)
    runs = {row: read_axes(path)[0] for row, path in POOLS[name]["axes"].items()}
    units = unit_sets(units_rule(model)["admitted"], [])["primary"]
    return model, runs, units


def close(a: float, b: float, what: str) -> None:
    assert abs(a - b) <= TOL, f"gate: {what}: {a} != {b}"


def gate_layout(name: str, model: Model) -> dict:
    manifest = json.loads((POOLS[name]["res"] / "manifest.json").read_text())
    for entry in manifest:
        stripped = SEED_SUFFIX.sub("", entry["pair"])
        assert stripped == SEED_SUFFIX.sub("", entry["base_id"]), f"gate: pair and base_id differ: {entry['id']}"
        assert PAIR_FORMAT.match(stripped), f"gate: pair key {stripped}"
    pairs = {pair_key(r) for r in model.routes}
    failing = sum(r["failed"] for r in model.routes)
    assert (len(pairs), len(model.routes), failing) == (100, POOLS[name]["routes"], POOLS[name]["failing"]), \
        f"gate: {name} layout {len(pairs)}, {len(model.routes)}, {failing}"
    return {"pairs": len(pairs), "routes": len(model.routes), "failing": failing}


def gate_scores(name: str, full: dict, units: list[str], stored: dict) -> int:
    """Full-pool scores against every stored file the protocol names. Returns the number of checks."""
    checks = 0
    top10 = stored["top10"][name]
    assert units == top10["units"], f"gate: {name} units"
    for row in STEMS:
        for m in METRICS:
            close(full[f"score:{row}:{m}"], top10["rows"][row][m]["score"], f"{name} {row} {m}")
            checks += 1
            stored_units = stored["decomp"]["pools"][name]["rows"][row]["units"]
            for unit in units:
                close(full[f"unit:{row}:{m}:{unit}"], stored_units[unit][m], f"{name} {row} {m} {unit}")
                checks += 1
    for m in METRICS:
        close(full[f"contrast:m23-B3_behaviour:{m}"], top10["rows"]["m23"][m]["minus_B3_behaviour"]["delta"],
              f"{name} m23 lead {m}")
        checks += 1
    if name == "h27":
        read = stored["read"]
        assert units == read["primary_units"] == read["scores"]["units"]["h27"], "gate: h27 read.json units"
        for row in STEMS:
            for m in METRICS:
                close(full[f"score:{row}:{m}"], read["scores"]["rows"][row][m], f"h27 read.json {row} {m}")
                checks += 1
    if name == "h21b":
        checks += gate_j92(full, units, stored["j92"]["unit_sets"]["primary"])
    return checks


def gate_j92(full: dict, units: list[str], primary: dict) -> int:
    checks = 0
    assert primary["units"]["h21b"] == units, "gate: j92 file units"
    for row in ("j92", "m23", "B3_behaviour", "B3_infraction"):
        cell = primary["rows"][row]
        for m in METRICS:
            close(full[f"score:{row}:{m}"], cell[m], f"j92 file {row} {m}")
        for key, value in cell["per_unit"].items():
            close(full[f"unit:{row}:rank_averaged:{key.split(':', 1)[1]}"], value, f"j92 file {row} {key}")
        if row != "m23":
            close(-full[f"contrast:m23-{row}:rank_averaged"], cell["minus_m23"]["delta"], f"j92 file {row}-m23")
        checks += 2 + len(cell["per_unit"]) + (row != "m23")
    return checks


def gate(models: dict, fulls: dict, units: dict) -> dict:
    for f in ("manifest.json", "routes.jsonl"):
        assert filecmp.cmp(POOLS["h27"]["res"] / f, H27_COPY / f, shallow=False), f"gate: h27 copies differ: {f}"
    stored = {k: json.loads(p.read_text()) for k, p in STORED.items()}
    out = {"tolerance": TOL, "h27_copies_identical": True}
    for name, model in models.items():
        out[name] = {**gate_layout(name, model), "units": units[name],
                     "score_checks": gate_scores(name, fulls[name], units[name], stored)}
    return out


# ---------- descriptive pair facts ----------

def failing_pairs(model: Model, units: list[str]) -> dict[str, dict]:
    out = {}
    for route in model.routes:
        if not route["failed"]:
            continue
        cell = out.setdefault(pair_key(route), {"failing": 0, "failing_slice_units": {}})
        cell["failing"] += 1
        if route["role"] == "pilot_slice":
            for gap in (g for g in route["practice_gaps"] if g in units):
                cell["failing_slice_units"][gap] = cell["failing_slice_units"].get(gap, 0) + 1
    return dict(sorted(out.items(), key=lambda kv: pair_number(kv[0])))


# ---------- main ----------

def run() -> tuple[dict, list[list]]:
    loaded = {name: load(name) for name in POOLS}
    pools = {name: {mode: Pool(model, runs, units, mode) for mode in ("F", "R")}
             for name, (model, runs, units) in loaded.items()}
    fulls = {name: modes["F"].values() for name, modes in pools.items()}
    result = {"label": LABEL, "gate": gate({n: v[0] for n, v in loaded.items()}, fulls,
                                           {n: v[2] for n, v in loaded.items()}), "pools": {}}
    csv_rows = []
    for name, modes in pools.items():
        model, _, units = loaded[name]
        assert modes["R"].units() == units, f"{name}: re-evaluated full-pool units differ from the fixed set"
        cell = {"units": units, "failing_pairs": failing_pairs(model, units), "modes": {}}
        for mode, pool in modes.items():
            summaries, rows = influence(pool)
            csv_rows += [[name, *r] for r in rows]
            cell["modes"][mode] = {"quantities": summaries, "verdict": verdict(summaries)}
        cell["modes"]["R"]["admission_changes"] = admission_changes(modes["R"])
        bands_f, bands_r = (cell["modes"][m]["verdict"]["bands"] for m in ("F", "R"))
        cell["verdict"] = {**cell["modes"]["F"]["verdict"], "admission_sensitive": bands_f != bands_r,
                           "bands_R": bands_r, "scope": "answers the question" if name == "h21b" else "descriptive"}
        result["pools"][name] = cell
    return result, csv_rows


def fmt(x) -> str:
    return "n/a" if x is None else f"{x:+.3f}"


def print_summary(result: dict) -> None:
    print(LABEL)
    print("gate passed:", json.dumps(result["gate"]))
    for name, cell in result["pools"].items():
        print(f"\n== {name}: verdict {cell['verdict']}")
        print("admission changes (R):", json.dumps(cell["modes"]["R"]["admission_changes"]))
        for mode in ("F", "R"):
            for q, s in cell["modes"][mode]["quantities"].items():
                if q.startswith("unit:") and s["full"] == 0 and s["nonzero"] == 0:
                    continue
                shares = " ".join(fmt(s["top"][str(k)]["share"]) for k in KS)
                print(f"{mode} {q:58s} full {s['full']:.4f} top {s['top_pair']:>7s} {s['top_delta']:+.4f} "
                      f"f2d-86 #{s['focus_rank']} {s['focus_delta']:+.4f} shares {shares} -> {s['band']}")


def main() -> None:
    result, csv_rows = run()
    (HERE / "influence.json").write_text(json.dumps(result, indent=1) + "\n")
    with open(HERE / "lopo.csv", "w", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["pool", "mode", "quantity", "pair", "full", "without", "delta"])
        writer.writerows([*r[:4], repr(r[4]), repr(r[5]), repr(r[6])] for r in csv_rows)
    print_summary(result)


if __name__ == "__main__":
    main()
