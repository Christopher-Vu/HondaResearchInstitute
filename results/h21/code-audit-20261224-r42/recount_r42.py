"""Code audit r42: D49's numbers recounted from the protocol texts (D49, D46, H28 and H27 protocol.md, prereg A1 and the
scorer's docstring), not from D49's run.py, D46's run.py, H28's read.py or score_views.py. Nothing here imports them.

    PYTHONPATH=src python results/h21/code-audit-20261224-r42/recount_r42.py \
        --output results/h21/code-audit-20261224-r42/score.json

Rules as the texts give them:
- Scored routes: a manifest entry whose routes.jsonl record has an outcome ("success"); failing routes without frames
  (results/h28/mapping.json) are dropped. A seed subset is the routes whose manifest seed is in it.
- Units: the pool's read-*.json primary_units (D49 protocol table). The admission rule (at least 5 failing slice routes,
  slice failure rate at least 1.5 times the twins', exact fractions, Wall removed) is recomputed only to check them.
  A unit's routes are its failing pilot_slice routes on the routes in play; a unit with none scores 0.
- A run's score on a unit: the mean over k = 1..10 of the best weighted Jaccard between the unit and any of the run's
  first k groups (empty union gives 0; fewer than 10 groups keep the last best).
- Groups on a seed subset (D49 protocol): "scorer" cuts each group to the subset, then takes the first 10 distinct;
  "keep" takes the named pool's first 10 distinct groups (each cut to the pool) and then cuts each to the subset, none
  skipped. On a full pool they are the same.
- Rows: the caption row is the median over its 6 runs of the run mean over units, in every draw; a rival has one run.
- Draws: Fail2Drive pairs with any -sNN removed, sorted; numpy default_rng(seed).integers(0, pairs, (draws, pairs)); a
  pair drawn m times weighs its routes m; row 0 is the point (all weights 1). This layout is not in the texts; it is
  H27's (as code audits r38 and r41 took it), so the streams can be compared at full precision.
- Interval: 2.5th and 97.5th percentiles (numpy's default linear rule) over draws 1..2000. Words: above 0 (lower end
  above 0), below 0 (upper end below 0), includes 0.
- Share of unit u (D46 Question 3a, D49 Question 1): (caption on u in the median run, the mean of the two middle runs by
  run mean, ties to the earlier run, minus the rival on u) / units. Catch-up: B3-behaviour share minus B3-infraction share.
- Carriers: for captions, the unit whose removal lowers the contrast most, if any lowers it; for the rival, the one whose
  removal raises it most, if any raises it. Largest lift / drop: the seed whose removal raises / lowers it most.
"""
from __future__ import annotations

import argparse
import json
import re
from fractions import Fraction
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[3]
F2D, H28 = REPO / "results/savio/f2d-h27", REPO / "results/h28"
POOLS = {"P5": (F2D / "res-s27-31all", F2D / "axes-s27-31all", "s27-31", (27, 28, 29, 30, 31)),
         "P3": (F2D / "res3", REPO / "results/h27/axes3", "s27-29", (27, 28, 29)),
         "P2": (F2D / "res-s30-31", F2D / "axes-s30-31", "s30-31", (30, 31))}
RIVALS = ("B3_behaviour", "B3_infraction", "m23")
RIVAL_FILES = {"B3_behaviour": "b3_behaviour.json", "B3_infraction": "b3_infraction.json", "m23": "m23.json"}
BUDGET, DRAWS, BAND = 10, 2000, 0.008
PED = "F2D_PedestriansOnRoad"


def load_routes(res: Path, described: set[str]) -> list[dict]:
    outcome = {}
    for line in (res / "routes.jsonl").read_text().splitlines():
        row = json.loads(line)
        if "success" in row:
            outcome[row["id"]] = not row["success"]
    routes = [dict(e, failed=outcome[e["id"]]) for e in json.loads((res / "manifest.json").read_text()) if e["id"] in outcome]
    return [r for r in routes if not r["failed"] or r["id"] in described]


def admitted(routes: list[dict]) -> list[str]:
    kinds = sorted({t for r in routes for t in r["practice_gaps"] + r["neighbourhood_of"]})
    out = []
    for t in kinds:
        slice_ = [r["failed"] for r in routes if r["role"] == "pilot_slice" and t in r["practice_gaps"]]
        twin = [r["failed"] for r in routes if r["role"] == "pilot_neighbourhood" and t in r["neighbourhood_of"]]
        if sum(slice_) >= 5 and twin and Fraction(sum(slice_), len(slice_)) >= Fraction(3, 2) * Fraction(sum(twin), len(twin)):
            out.append(t)
    return [t for t in out if t != "F2D_Wall"]


def pair_of(route: dict) -> str:
    return re.sub(r"-s\d+$", "", route["pair"])


def weights(routes: list[dict], seed: int, draws: int) -> np.ndarray:
    """(draws + 1, routes); row 0 all ones."""
    pairs = sorted({pair_of(r) for r in routes})
    picks = np.random.default_rng(seed).integers(0, len(pairs), size=(draws, len(pairs)))
    counts = np.zeros((draws, len(pairs)))
    np.add.at(counts, (np.repeat(np.arange(draws), len(pairs)), picks.ravel()), 1)
    where = {p: i for i, p in enumerate(pairs)}
    return np.vstack([np.ones(len(routes)), counts[:, [where[pair_of(r)] for r in routes]]])


def distinct(groups: list[frozenset]) -> list[frozenset]:
    out = []
    for g in groups:
        if g not in out:
            out.append(g)
        if len(out) == BUDGET:
            break
    return out


def groups_for(run: list[list[str]], pool_ids: set[str], ids: set[str], reading: str) -> list[frozenset]:
    if reading == "scorer":
        return distinct([frozenset(a) & ids for a in run])
    return [g & ids for g in distinct([frozenset(a) & pool_ids for a in run])]


def read_runs(path: Path) -> list[list[list[str]]]:
    data = json.loads(path.read_text())
    if "H25_caption_cluster" in data:
        return [run["axes"] for run in data["H25_caption_cluster"]]
    return [[a["rollouts"] for a in data["axes"]]]


def run_by_unit(groups: list[frozenset], units: list[frozenset], ids: list[str], w: np.ndarray) -> np.ndarray:
    """(units, draws): mean over k = 1..10 of the best weighted Jaccard among the first k groups."""
    col = {r: i for i, r in enumerate(ids)}
    out = np.zeros((len(units), w.shape[0]))
    for u, unit in enumerate(units):
        best, total = np.zeros(w.shape[0]), np.zeros(w.shape[0])
        for k in range(BUDGET):
            if k < len(groups):
                inter = w[:, [col[r] for r in groups[k] & unit]].sum(axis=1)
                union = w[:, [col[r] for r in groups[k] | unit]].sum(axis=1)
                best = np.maximum(best, np.divide(inter, union, out=np.zeros_like(inter), where=union > 0))
            total += best
        out[u] = total / BUDGET
    return out


def interval(x: np.ndarray) -> list[float]:
    return [float(np.percentile(x[1:], 2.5)), float(np.percentile(x[1:], 97.5))]


def word(iv: list[float]) -> str:
    return "above 0" if iv[0] > 0 else "below 0" if iv[1] < 0 else "includes 0"


def cell(x: np.ndarray) -> dict:
    iv = interval(x)
    return {"point": float(x[0]), "interval": iv, "word": word(iv)}


def middle_pair(stack: np.ndarray, reverse: bool = False) -> np.ndarray:
    """(runs, units, draws) -> (units, draws): the mean of the two middle runs by run mean; ties to the earlier run
    (or to the later one with reverse)."""
    order = list(range(stack.shape[0]))[::-1] if reverse else list(range(stack.shape[0]))
    means = stack[order].mean(axis=1)
    rank = np.argsort(means, axis=0, kind="stable")
    n = len(order)
    lo, hi = np.array(order)[rank[(n - 1) // 2]], np.array(order)[rank[n // 2]]
    d = np.arange(stack.shape[2])
    return (stack[lo, :, d] + stack[hi, :, d]).T / 2


class Cell:
    """Per-run, per-unit scores of the caption runs and the three rivals on one set of routes and one draw stream."""

    def __init__(self, routes, pool_ids, units, runs, seed=0, draws=DRAWS, reading="scorer"):
        self.ids = [r["id"] for r in routes]
        ids = set(self.ids)
        self.units = units
        unit_sets = [frozenset(r["id"] for r in routes if r["failed"] and r["role"] == "pilot_slice" and u in r["practice_gaps"])
                     for u in units]
        w = weights(routes, seed, draws)
        self.groups = {row: [groups_for(run, pool_ids, ids, reading) for run in rr] for row, rr in runs.items()}
        self.other = {row: [groups_for(run, pool_ids, ids, "keep" if reading == "scorer" else "scorer") for run in rr]
                      for row, rr in runs.items()}
        self.by_unit = {row: np.stack([run_by_unit(g, unit_sets, self.ids, w) for g in gs]) for row, gs in self.groups.items()}

    def row(self, name: str, keep: list[str] | None = None) -> np.ndarray:
        rows = [i for i, u in enumerate(self.units) if keep is None or u in keep]
        return np.median(self.by_unit[name][:, rows].mean(axis=1), axis=0)

    def contrast(self, rival: str, keep=None) -> np.ndarray:
        return self.row("caption", keep) - self.row(rival, keep)

    def runs_that_differ(self) -> dict:
        return {row: sum(a != b for a, b in zip(self.groups[row], self.other[row])) for row in self.groups}


def contrast_cell(x: np.ndarray, full: dict | None = None) -> dict:
    c = cell(x)
    if full is not None:
        c["change"] = c["point"] - full["point"]
        c["word_changes"] = c["word"] != full["word"]
    return c


def pool_inputs(name: str, described: set[str]):
    res, axes, stem, seeds = POOLS[name]
    routes = load_routes(res, described)
    stored = json.loads((H28 / f"read-{stem}.json").read_text())
    runs = {"caption": read_runs(H28 / f"axes-{stem}.json"), **{r: read_runs(axes / RIVAL_FILES[r]) for r in RIVALS}}
    return routes, stored, runs, seeds


def shares(full: Cell) -> dict:
    n = len(full.units)
    caption = middle_pair(full.by_unit["caption"])
    split = {r: (caption - full.by_unit[r][0]) / n for r in RIVALS}
    split["catch_up"] = split["B3_behaviour"] - split["B3_infraction"]
    out = {}
    for r, x in split.items():
        out[r] = {}
        for i, u in enumerate(full.units):
            c = cell(x[i]) | {"draws_at_exactly_0": float(np.mean(x[i, 1:] == 0))}
            if r != "catch_up":
                c |= {"caption_on_unit": float(caption[i, 0]), "rival_on_unit": float(full.by_unit[r][0, i, 0])}
            out[r][u] = c
    additivity = [float(np.abs(split[r].sum(axis=0) - full.contrast(r)).max()) for r in RIVALS]
    additivity.append(float(np.abs(split["catch_up"].sum(axis=0) - (full.row("B3_infraction") - full.row("B3_behaviour"))).max()))
    reversed_ties = float(np.abs(middle_pair(full.by_unit["caption"], reverse=True) - caption).max()) / n
    return {"shares": out, "additivity": additivity, "largest_share_change_if_ties_reversed": reversed_ties}


def carriers(full: float, without: dict[str, float]) -> dict:
    low, high = min(without, key=without.get), max(without, key=without.get)
    ties = {"low": sorted(u for u, v in without.items() if v == without[low]),
            "high": sorted(u for u, v in without.items() if v == without[high])}
    return {"carrier_for_captions": low if without[low] < full else None,
            "carrier_for_rival": high if without[high] > full else None, "ties": ties}


def units_out(full: Cell) -> dict:
    out = {}
    for r in RIVALS:
        f = contrast_cell(full.contrast(r))
        without = {u: contrast_cell(full.contrast(r, [v for v in full.units if v != u]), f) for u in full.units}
        out[r] = {"full": f, "without_unit": without, **carriers(f["point"], {u: c["point"] for u, c in without.items()})}
    return out


def seeds_out(routes, pool_ids, units, runs, seeds, full_q3, seed=0, draws=DRAWS) -> dict:
    out = {}
    for reading in ("scorer", "keep"):
        cells = {}
        for s in seeds:
            sub = [r for r in routes if r["seed"] != s]
            cells[str(s)] = Cell(sub, pool_ids, units, runs, seed, draws, reading)
        rows = {}
        for r in RIVALS:
            per = {s: contrast_cell(c.contrast(r), full_q3[r]["full"]) for s, c in cells.items()}
            change = {s: v["change"] for s, v in per.items()}
            rows[r] = {"without_seed": per, "largest_lift": max(change, key=change.get),
                       "largest_drop": min(change, key=change.get)}
        out[reading] = {"contrasts": rows,
                        "rows": {s: {row: float(c.row(row)[0]) for row in ("caption",) + RIVALS} for s, c in cells.items()},
                        "routes": {s: len(c.ids) for s, c in cells.items()},
                        "runs_whose_groups_differ_between_readings": {s: c.runs_that_differ() for s, c in cells.items()}}
    out["keep_differs"] = {r: [s for s in out["scorer"]["contrasts"][r]["without_seed"]
                               if abs(out["keep"]["contrasts"][r]["without_seed"][s]["point"]
                                      - out["scorer"]["contrasts"][r]["without_seed"][s]["point"]) > 1e-9
                               or out["keep"]["contrasts"][r]["without_seed"][s]["word"]
                               != out["scorer"]["contrasts"][r]["without_seed"][s]["word"]] for r in RIVALS}
    out["largest_point_gap_between_readings"] = {r: max(abs(out["keep"]["contrasts"][r]["without_seed"][s]["point"]
                                                            - out["scorer"]["contrasts"][r]["without_seed"][s]["point"])
                                                        for s in out["scorer"]["contrasts"][r]["without_seed"]) for r in RIVALS}
    return out


def movers(units, q1, q3) -> dict:
    by = {}
    for r in RIVALS:
        by[r] = {}
        for u in units:
            how = {"above 0": ["share for captions"], "below 0": ["share for the rival"]}.get(q1[r][u]["word"], [])
            how += ["carrier for captions"] if q3[r]["carrier_for_captions"] == u else []
            how += ["carrier for the rival"] if q3[r]["carrier_for_rival"] == u else []
            if how:
                by[r][u] = how
    only = {f"{a}_not_{b}": sorted(set(by[a]) - set(by[b])) for a in RIVALS for b in RIVALS if a != b}
    return {"movers": by, "moves_one_not_another": only}


def statements(q1, q2, q3) -> dict:
    carrier = q3["B3_behaviour"]["carrier_for_captions"]
    catch = {u: c["point"] for u, c in q1["catch_up"].items()}
    m23 = {u: c["point"] for u, c in q1["m23"].items()}
    top = max(catch, key=catch.get)
    t3 = {reading: {r: {"lift": q2[reading]["contrasts"][r]["largest_lift"], "drop": q2[reading]["contrasts"][r]["largest_drop"],
                        "holds": (q2[reading]["contrasts"][r]["largest_lift"], q2[reading]["contrasts"][r]["largest_drop"])
                        == (q2[reading]["contrasts"]["B3_behaviour"]["largest_lift"],
                            q2[reading]["contrasts"]["B3_behaviour"]["largest_drop"])} for r in RIVALS}
          for reading in ("scorer", "keep")}
    return {"T1": {"b3_behaviour_carrier": carrier, "largest_catch_up": top, "holds": carrier is not None and top == carrier,
                   "carrier_share_of_minus_B3_infraction": q1["B3_infraction"].get(carrier)},
            "T2": {"a_carrier_for_m23": q3["m23"]["carrier_for_rival"], "a_holds": q3["m23"]["carrier_for_rival"] == PED,
                   "b_lowest_share": min(m23, key=m23.get), "b_holds": min(m23, key=m23.get) == PED},
            "T3": t3}


def ends_near_zero(tree, where="") -> list[dict]:
    found = []
    if isinstance(tree, dict):
        if isinstance(tree.get("interval"), list):
            for side, end in zip(("lower", "upper"), tree["interval"]):
                if abs(end) <= BAND:
                    found.append({"where": where, "end": side, "value": end, "exactly_0": end == 0})
        for k, v in tree.items():
            found += ends_near_zero(v, f"{where}/{k}")
    return found


def all_intervals(tree, where="") -> dict[str, list[float]]:
    out = {}
    if isinstance(tree, dict):
        if isinstance(tree.get("interval"), list):
            out[where] = tree["interval"]
        for k, v in tree.items():
            out |= all_intervals(v, f"{where}/{k}")
    return out


def score_pool(name: str, described: set[str], seed=0, draws=DRAWS) -> dict:
    routes, stored, runs, seeds = pool_inputs(name, described)
    units = stored["primary_units"]
    pool_ids = {r["id"] for r in routes}
    full = Cell(routes, pool_ids, units, runs, seed, draws, "scorer")
    q1 = shares(full)
    q3 = units_out(full)
    q2 = seeds_out(routes, pool_ids, units, runs, seeds, q3, seed, draws)
    out = {"q1": q1["shares"], "q2": q2, "q3": q3}
    if seed == 0 and draws == DRAWS:
        keep_full = Cell(routes, pool_ids, units, runs, seed, draws, "keep")
        out |= {"q4": movers(units, q1["shares"], q3), "statements": statements(q1["shares"], q2, q3),
                "additivity": q1["additivity"], "largest_share_change_if_ties_reversed": q1["largest_share_change_if_ties_reversed"],
                "keep_equals_scorer_on_full_pool": {r: float(np.abs(full.by_unit[r] - keep_full.by_unit[r]).max())
                                                    for r in full.by_unit},
                "rows": {r: float(full.row(r)[0]) for r in ("caption",) + RIVALS},
                "routes": {"routes": len(routes), "failing": sum(r["failed"] for r in routes)},
                "units": units, "units_recomputed": admitted(routes),
                "axis_ids_outside_pool": {r: sum(len(set(a) - pool_ids) for run in rr for a in run) for r, rr in runs.items()},
                "r38_keep_variant_differs": r38_variant_differs(routes, pool_ids, runs, seeds)}
    return out


def r38_variant_differs(routes, pool_ids, runs, seeds) -> int:
    """r38's keep takes distinct groups on the uncut lists; D49's on lists cut to the pool. Count runs where they differ."""
    n = 0
    for s in seeds:
        ids = {r["id"] for r in routes if r["seed"] != s}
        for rr in runs.values():
            for run in rr:
                r38 = []
                for a in run:
                    if frozenset(a) not in [frozenset(x) for x in r38]:
                        r38.append(a)
                    if len(r38) == BUDGET:
                        break
                n += [frozenset(a) & ids for a in r38] != groups_for(run, pool_ids, ids, "keep")
    return n


def gate(mine: dict) -> dict:
    """D49's G1 to G4, recomputed against the stored files D49 names."""
    d46 = json.loads((REPO / "results/h21/d46-h28-seeds-units/results.json").read_text())
    r38 = json.loads((REPO / "results/h21/code-audit-20261224-r38/score.json").read_text())
    g = {"G1": [], "G2": [], "G3b": [], "G4": [], "G3a": []}
    for name, (_, _, stem, seeds) in POOLS.items():
        stored, p = json.loads((H28 / f"read-{stem}.json").read_text()), mine[name]
        for r in RIVALS:
            c, s = p["q3"][r]["full"], stored["caption_minus"][r]
            g["G1"] += [abs(c["point"] - s["delta"]), *(abs(a - b) for a, b in zip(c["interval"], s["interval"]))]
        g["G1"] += [abs(p["rows"][r] - stored["rows"][r]["rank_averaged"]) for r in ("caption",) + RIVALS]
        q3d = d46["q3_units"][name]
        for u in p["units"]:
            s, c = q3d["shares"]["by_unit"][u], p["q1"]["B3_behaviour"][u]
            g["G2"] += [abs(c["point"] - s["point"]), *(abs(a - b) for a, b in zip(c["interval"], s["interval"])),
                        abs(c["caption_on_unit"] - s["caption_on_unit"]), abs(c["rival_on_unit"] - s["B3_behaviour_on_unit"])]
            w, sw = p["q3"]["B3_behaviour"]["without_unit"][u], q3d["without_unit"][u]
            g["G2"] += [abs(w["point"] - sw["delta"]), *(abs(a - b) for a, b in zip(w["interval"], sw["interval"]))]
        for s in seeds:
            c = p["q2"]["scorer"]["contrasts"]["B3_behaviour"]["without_seed"][str(s)]
            sd = d46["q1_leave_one_seed_out"][name]["without_seed"][str(s)]["round1"]
            g["G2"] += [abs(c["point"] - sd["delta"]), *(abs(a - b) for a, b in zip(c["interval"], sd["interval"]))]
            k, sr = p["q2"]["keep"]["contrasts"]["B3_behaviour"]["without_seed"][str(s)], r38["keep"]["q1"][name][str(s)]["round1"]
            g["G3b"] += [abs(k["point"] - sr["delta"]), *(abs(a - b) for a, b in zip(k["interval"], sr["interval"]))]
        g["G4"] += p["additivity"]
        g["G3a"] += list(p["keep_equals_scorer_on_full_pool"].values())
    return {k: {"values": len(v), "largest_difference": max(v)} for k, v in g.items()}


def second_streams(described: set[str], seeds: list[int]) -> dict:
    """Every interval of Questions 1 to 3 under other bootstrap seeds (2,000 draws each)."""
    return {str(s): {name: all_intervals({k: v for k, v in score_pool(name, described, seed=s).items()}, name) for name in POOLS}
            for s in seeds}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--streams", type=int, nargs="*", default=[42] + list(range(1, 11)))
    args = parser.parse_args()
    described = {m["route"] for m in json.loads((H28 / "mapping.json").read_text())["mapping"].values()}
    mine = {name: score_pool(name, described) for name in POOLS}
    out = {"pools": mine, "gate": gate(mine)}
    out["near_zero_ends"] = [e for name in POOLS for key in ("q1", "q2", "q3") for e in ends_near_zero(mine[name][key], f"{name}/{key}")]
    out["seed0_intervals"] = {name: all_intervals({k: mine[name][k] for k in ("q1", "q2", "q3")}, name) for name in POOLS}
    out["streams"] = second_streams(described, args.streams)
    args.output.write_text(json.dumps(out, indent=1) + "\n")


if __name__ == "__main__":
    main()
