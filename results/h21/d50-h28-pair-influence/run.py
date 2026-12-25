"""D50 (post hoc, descriptive): how much of H28's caption lead over B3-behaviour on P5 rests on single Fail2Drive pairs.

Protocol docs/research/experiments/d50-h28-pair-influence/protocol.md (e1da2892), committed before this file. Loading,
units and the scorer are H28's read.py through D46's and D48's run.py; the tie order, share bands and failing-pair
facts are the H21b pair study's. Groups are never refit and no unit is readmitted. Nothing here can change H28's
locked not_shown.

    PYTHONPATH=src /opt/miniconda3/bin/python results/h21/d50-h28-pair-influence/run.py > results/h21/d50-h28-pair-influence/run.log
"""
from __future__ import annotations

import csv
import hashlib
import importlib.util
import json
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]


def load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


d48 = load("d48_h28_metric_interval", REPO / "results/h21/d48-h28-metric-interval/run.py")
pi = load("pair_influence_run", REPO / "results/h21/pair-influence/run.py")
d46, views = d48.d46, d48.views

PROTOCOL = REPO / "docs/research/experiments/d50-h28-pair-influence/protocol.md"
PROTOCOL_COMMIT = "e1da2892"
LABEL = "post hoc, descriptive; cannot change H28's locked not_shown"
POOL = d46.POOLS["P5"]
STORED = d46.H28 / f"read-{POOL['stem']}.json"
D48_RESULTS = REPO / "results/h21/d48-h28-metric-interval/results.json"
ROWS = {"caption": d46.H28 / f"axes-{POOL['stem']}.json", "B3_behaviour": POOL["axes"] / "b3_behaviour.json",
        "B3_infraction": POOL["axes"] / "b3_infraction.json"}
RIVAL = {"Q_b": "B3_behaviour", "Q_i": "B3_infraction"}
READINGS = ("keep", "restrict")
LAYOUT = {"pairs": 100, "routes": 963, "failing": 315}
GATE_TOL, SAME_TOL, MOVES, D48_TOL = 1e-4, 1e-12, 1e-12, 1e-9
KS = (1, 2, 3)
REPORT_N = 5
CARRIER = "F2D_CustomObstacles"


class Scorer:
    """Each row's locked rank-averaged score on the pool minus sets of pairs, under one reading of "groups stay as on
    the pool". keep: the full pool's first 10 distinct groups, removed routes weigh 0. restrict: the scorer fed the
    reduced pool (groups lose the removed routes, then the first 10 distinct groups are taken)."""

    def __init__(self, model, runs: dict, units: list[str], reading: str):
        self.model, self.runs, self.units, self.reading = model, runs, units, reading
        self.pair_of = [views.pair_key(r) for r in model.routes]
        self.pairs = sorted(set(self.pair_of), key=pi.pair_number)

    def weights(self, removals: list[frozenset]) -> np.ndarray:
        return np.array([[float(p not in removed) for p in self.pair_of] for removed in removals])

    def stacked(self, removals: list[frozenset]) -> dict[str, np.ndarray]:
        """Each row's (runs, units, removals) rank-averaged scores."""
        if self.reading == "keep":
            weights = self.weights(removals)
            return {row: d48.unit_scores(self.model, weights, runs, self.units)["rank_averaged"]
                    for row, runs in self.runs.items()}
        out = {row: [] for row in self.runs}
        for removed in removals:
            reduced = type(self.model)(self.model.name, [r for r, p in zip(self.model.routes, self.pair_of)
                                                         if p not in removed])
            ones = np.ones((1, len(reduced.routes)))
            for row, runs in self.runs.items():
                out[row].append(d48.unit_scores(reduced, ones, runs, self.units)["rank_averaged"])
        return {row: np.concatenate(v, axis=2) for row, v in out.items()}

    def unit_split(self, removed) -> dict[str, dict[str, float]]:
        """Each row's per-unit point scores without the removed pairs; the caption's are D46's median-run split."""
        return {row: dict(zip(self.units, d46.median_run_unit_scores(s)[:, 0].tolist()))
                for row, s in self.stacked([frozenset(removed)]).items()}

    def values(self, removals: list) -> dict[str, np.ndarray]:
        """Q_b, Q_i and each row's own score, one value per removal set."""
        rows = {row: d48.row_score(s) for row, s in self.stacked([frozenset(r) for r in removals]).items()}
        return {**{q: rows["caption"] - rows[rival] for q, rival in RIVAL.items()},
                **{f"score:{row}": v for row, v in rows.items()}}


def load_pool() -> tuple:
    model = d46.load(POOL)
    stored = json.loads(STORED.read_text())
    assert stored["failing_without_frames"] == [], "a failing route lacks frames"
    runs = {row: views.read_axes(path) for row, path in ROWS.items()}
    return model, runs, stored["primary_units"], stored


def gate(model, runs: dict, units: list[str], stored: dict) -> dict:
    """The protocol's gate, before anything else is computed: layout, the full pool against read-s27-31.json, the two
    readings' full pools, and the keep reading's rows against D48's jackknife rows."""
    layout = {"pairs": len({views.pair_key(r) for r in model.routes}), "routes": len(model.routes),
              "failing": int(sum(r["failed"] for r in model.routes))}
    assert layout == LAYOUT, f"gate: layout {layout}"
    full = {reading: {q: float(v[0]) for q, v in Scorer(model, runs, units, reading).values([()]).items()}
            for reading in READINGS}
    want = {**{q: stored["caption_minus"][rival]["delta"] for q, rival in RIVAL.items()},
            **{f"score:{row}": stored["rows"][row]["rank_averaged"] for row in ROWS}}
    diffs = {q: abs(full["keep"][q] - v) for q, v in want.items()}
    same = max(abs(full["keep"][q] - full["restrict"][q]) for q in full["keep"])
    keep = Scorer(model, runs, units, "keep")
    jack = d48.leave_one_pair_out(model)
    rows_equal = bool(np.array_equal(keep.weights([{p} for p in sorted(keep.pairs)]), jack))
    out = {"layout": layout, "full": full["keep"], "stored": want, "differences": diffs,
           "largest_difference": max(diffs.values()), "tolerance": GATE_TOL, "readings_largest_difference": same,
           "keep_rows_equal_d48_jackknife": rows_equal}
    print(f"gate: largest difference {out['largest_difference']:.3e} (tolerance {GATE_TOL}); readings differ by "
          f"{same:.3e}; keep rows equal D48's jackknife rows: {rows_equal}", flush=True)
    assert out["largest_difference"] <= GATE_TOL, f"gate failed: {diffs}"
    assert same <= SAME_TOL, f"gate failed: the readings' full pools differ by {same}"
    assert rows_equal, "gate failed: keep rows differ from D48's jackknife rows"
    return out


def leave_one_out(scorer: Scorer) -> dict[str, dict]:
    full = scorer.values([()])
    without = scorer.values([{p} for p in scorer.pairs])
    return {q: {"full": float(full[q][0]), "without": dict(zip(scorer.pairs, without[q].tolist()))} for q in full}


def d48_acceleration(keep: dict) -> dict:
    """Addition to the gate: D48's stored BCa acceleration recomputed from the keep values (bca_floor.bca's formula)."""
    stored = json.loads(D48_RESULTS.read_text())["pools"]["P5"]["contrasts"]["locked"]
    out = {}
    for q, rival in RIVAL.items():
        jack = np.array([keep[q]["without"][p] for p in sorted(keep[q]["without"])])
        deviation = jack.mean() - jack
        mine = float(np.sum(deviation ** 3) / (6 * np.sum(deviation ** 2) ** 1.5))
        want = stored[rival]["rank_averaged"]["bca"]["acceleration"]
        out[q] = {"recomputed": mine, "d48": want, "difference": abs(mine - want)}
        assert out[q]["difference"] <= D48_TOL, f"keep values do not give D48's acceleration: {out[q]}"
    return out


def pair_cell(p: str, delta: float, cells: dict, q: str, failing: dict) -> dict:
    """One pair's shift on q, split into the caption's and the rival's own shifts, with its failing routes."""
    rows = {row: cells[f"score:{row}"]["full"] - cells[f"score:{row}"]["without"][p] for row in ("caption", RIVAL[q])}
    facts = failing.get(p, {"failing": 0, "failing_slice_units": {}})
    return {"pair": p, "delta": delta, "without": cells[q]["without"][p], "row_shifts": rows, **facts}


def labels(full: float, drops: dict[int, float], h: float) -> dict:
    """D30's half-width rule as the protocol words it, and the H21b share band."""
    if full <= 0:
        return {"half_width": "no lead", "share_band": "no lead", "d30_code_differs": False}
    shares = {k: drops[k] / full for k in KS}
    rule = "one pair" if drops[1] > h else "two or three pairs" if drops[3] > h else "spread"
    return {"half_width": rule, "share_band": pi.band(shares), "shares": shares,
            "d30_code_differs": drops[1] <= h < drops[2] and drops[3] <= h}


def top_k(scorer: Scorer, q: str, full: float, ranked: list[str], h: float) -> dict:
    values = scorer.values([ranked[:k] for k in KS])[q]
    drops = {k: full - float(values[k - 1]) for k in KS}
    sets = {str(k): {"pairs": ranked[:k], "without": float(values[k - 1]), "drop": drops[k]} for k in KS}
    return {"h": h, "sets": sets, **labels(full, drops, h)}


def greedy(scorer: Scorer, q: str, full: float, lower: bool) -> dict:
    """Remove, one at a time, the remaining pair giving the lowest Q (lower) or the highest; stop at the first Q <= 0
    (lower) or Q > 0. Ties equal to 12 decimals go to the smaller N."""
    sign = 1 if lower else -1
    removed, steps, value = [], [], full
    while (value > 0 if lower else value <= 0) and len(removed) < len(scorer.pairs):
        left = [p for p in scorer.pairs if p not in removed]
        values = scorer.values([[*removed, p] for p in left])
        best = min(range(len(left)), key=lambda i: (sign * round(values[q][i], pi.TIE_DECIMALS), pi.pair_number(left[i])))
        removed.append(left[best])
        value = float(values[q][best])
        rows = {k: float(v[best]) for k, v in values.items() if k.startswith("score:")}
        steps.append({"pair": left[best], "value": value, "rows": rows})
    reached = value <= 0 if lower else value > 0
    return {"direction": "to zero or below" if lower else "above zero", "set": removed, "size": len(removed),
            "steps": steps, "reached": reached}


def outcome(full: float, size: int) -> str:
    if full <= 0:
        return "no lead"
    return "rests on one pair" if size == 1 else "rests on a few pairs" if size <= 3 else "spread"


def summary(scorer: Scorer, cells: dict, q: str, h: float, failing: dict) -> dict:
    full, without = cells[q]["full"], cells[q]["without"]
    delta = {p: full - w for p, w in without.items()}
    ranked, low = pi.order(delta, largest=True), pi.order(delta, largest=False)
    values = np.array([without[p] for p in scorer.pairs])
    out = {"full": full, "top": [pair_cell(p, delta[p], cells, q, failing) for p in ranked[:REPORT_N]],
           "bottom": [pair_cell(p, delta[p], cells, q, failing) for p in low[:REPORT_N]],
           "without_spread": {"min": float(values.min()), "median": float(np.median(values)), "max": float(values.max()),
                              "min_pair": ranked[0], "max_pair": low[0]},
           "moves": sum(abs(d) > MOVES for d in delta.values()),
           "single_at_or_below_zero": sorted((p for p in without if without[p] <= 0), key=pi.pair_number),
           "single_above_zero": sum(w > 0 for w in without.values()),
           "rank": {p: i + 1 for i, p in enumerate(ranked)}, "delta": delta,
           "top_k": top_k(scorer, q, full, ranked, h), "greedy": greedy(scorer, q, full, lower=True)}
    if full <= 0:
        out["greedy_mirror"] = greedy(scorer, q, full, lower=False)
    for found in (out[k] for k in ("greedy", "greedy_mirror") if k in out and out[k]["set"]):
        found["unit_scores"] = {"full": scorer.unit_split(()), "without_set": scorer.unit_split(found["set"])}
    out["outcome"] = outcome(full, out["greedy"]["size"])
    return out


def carrier_pairs(scorer: Scorer, readings: dict, failing: dict) -> dict:
    """Every pair with a failing CustomObstacles slice route: its shift and rank on each quantity, then all removed."""
    pairs = [p for p, c in failing.items() if CARRIER in c["failing_slice_units"]]
    joint = scorer.values([(), pairs])
    cells = {p: {"failing": failing[p]["failing"], "failing_slice_units": failing[p]["failing_slice_units"],
                 **{q: {"delta": s["delta"][p], "rank": s["rank"][p]} for q, s in readings.items()}} for p in pairs}
    return {"pairs": cells, "joint_removal": {q: {"full": float(v[0]), "without": float(v[1])} for q, v in joint.items()}}


def half_widths(stored: dict) -> dict[str, float]:
    return {q: (stored["caption_minus"][rival]["interval"][1] - stored["caption_minus"][rival]["interval"][0]) / 2
            for q, rival in RIVAL.items()}


def agreement(readings: dict) -> dict:
    out = {}
    for q in RIVAL:
        keep, restrict = (readings[r]["quantities"][q] for r in READINGS)
        same = {"outcome": keep["outcome"] == restrict["outcome"],
                "top_pair": keep["top"][0]["pair"] == restrict["top"][0]["pair"],
                "greedy_size": keep["greedy"]["size"] == restrict["greedy"]["size"]}
        out[q] = {**same, "agree": same["outcome"] and same["top_pair"]}
    return out


def run() -> tuple[dict, list[list]]:
    start = time.time()
    model, runs, units, stored = load_pool()
    checked = gate(model, runs, units, stored)
    failing = pi.failing_pairs(model, units)
    h = half_widths(stored)
    readings, csv_rows = {}, []
    for reading in READINGS:
        scorer = Scorer(model, runs, units, reading)
        cells = leave_one_out(scorer)
        if reading == "keep":
            checked["d48_acceleration"] = d48_acceleration(cells)
        quantities = {q: summary(scorer, cells, q, h[q], failing) for q in RIVAL}
        readings[reading] = {"quantities": quantities, "customobstacles": carrier_pairs(scorer, quantities, failing)}
        csv_rows += [[reading, q, p, c["full"], w, c["full"] - w] for q, c in cells.items() for p, w in c["without"].items()]
        print(f"{reading}: done at {time.time() - start:.0f} s", flush=True)
    out = {"protocol": str(PROTOCOL.relative_to(REPO)), "protocol_commit": PROTOCOL_COMMIT,
           "protocol_sha256": hashlib.sha256(PROTOCOL.read_bytes()).hexdigest(), "label": LABEL, "reading": "keep",
           "pool": {"res": str(POOL["res"].relative_to(REPO)), **checked["layout"], "units": units,
                    "pairs_with_failing_route": len(failing)},
           "half_widths": h, "gate": checked, "failing_pairs": failing, "readings": readings,
           "agreement": agreement(readings), "seconds": round(time.time() - start, 1)}
    return out, csv_rows


def fmt_pair(c: dict) -> str:
    units = ", ".join(f"{u.removeprefix('F2D_')} {n}" for u, n in c["failing_slice_units"].items()) or "none primary"
    shifts = " ".join(f"{row} {v:+.4f}" for row, v in c["row_shifts"].items())
    return f"{c['pair']:>7s} {c['delta']:+.4f} (without {c['without']:+.4f}; {shifts}) failing {c['failing']}: {units}"


def print_result(out: dict) -> None:
    print(LABEL)
    print("gate:", json.dumps({k: out["gate"][k] for k in ("layout", "largest_difference", "d48_acceleration")}))
    for reading, cell in out["readings"].items():
        for q, s in cell["quantities"].items():
            t, g = s["top_k"], s["greedy"]
            drops = " ".join(f"{t['sets'][str(k)]['drop']:+.4f}" for k in KS)
            print(f"\n== {reading} {q}: full {s['full']:+.4f}; without one pair {json.dumps(s['without_spread'])}; "
                  f"moves {s['moves']}; single removals at or below 0: {len(s['single_at_or_below_zero'])}")
            print(f"   top-k drops {drops} h {t['h']:.4f} -> {t['half_width']}; band {t['share_band']}")
            print(f"   greedy {g['direction']}: size {g['size']} {[(x['pair'], round(x['value'], 4)) for x in g['steps']]}"
                  f" -> {s['outcome']}")
            if "greedy_mirror" in s:
                m = s["greedy_mirror"]
                print(f"   mirror greedy {m['direction']}: size {m['size']} "
                      f"{[(x['pair'], round(x['value'], 4)) for x in m['steps']]}")
            for side in ("top", "bottom"):
                for c in s[side]:
                    print(f"   {side:6s} {fmt_pair(c)}")
        print(f"   CustomObstacles pairs: {json.dumps(cell['customobstacles'])}")
    print("\nagreement:", json.dumps(out["agreement"]), f"\nseconds {out['seconds']}")


def main() -> None:
    out, csv_rows = run()
    (HERE / "results.json").write_text(json.dumps(out, indent=1) + "\n")
    with open(HERE / "lopo.csv", "w", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["reading", "quantity", "pair", "full", "without", "delta"])
        writer.writerows([*r[:3], repr(r[3]), repr(r[4]), repr(r[5])] for r in csv_rows)
    print_result(out)


if __name__ == "__main__":
    main()
