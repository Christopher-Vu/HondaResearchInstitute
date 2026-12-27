"""Code audit r52: an independent recount of D58 (per-unit split of the size-matched null margins on H28, H21b and H27).

Written from docs/research/experiments/d58-size-null-per-unit/protocol.md (953c276e). It imports only the locked scorer and
its cache loaders (results/h21/rescore-final/score_views.py: load_model, read_axes, units_rule, unit_sets, model_row_scores).
No code from D58, D57, D56, D55, D54, D52 or D46 is imported. The studies' committed results.json files are read for the
gates (G1, G2) only, as the protocol says. Monte Carlo standard errors come from resampling each null's draws.

    OMP_NUM_THREADS=2 PYTHONPATH=src nice -n 10 /opt/miniconda3/bin/python \
        results/h21/code-audit-20261226-r52/recount.py --seed 58 --draws 10000
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import time
from collections import Counter
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(REPO / "results/h21/rescore-final"))
import score_views as views  # noqa: E402  (the locked scorer and its cache loaders, nothing else)

F2D = REPO / "results/savio/f2d-h27"
H28 = REPO / "results/h28"
H21B = REPO / "results/h21/h21b"
H27 = REPO / "results/h27"
STUDIES = {"d54": "d54-h28-size-null", "d55": "d55-h28-rival-size-null", "d56": "d56-h21b-size-null",
           "d57": "d57-h27-size-null"}
METRICS = ("rank_averaged", "top10")
H27_ROWS = ("m23", "m40", "j09", "B3_behaviour", "B3_infraction", "query-mean", "img-mean-allseq")
H21B_ROWS = ("m23", "m40", "j09", "B3_behaviour", "B3_infraction")
STEM = {"B3_behaviour": "b3_behaviour", "B3_infraction": "b3_infraction"}
POR, CO, WALL = "F2D_PedestriansOnRoad", "F2D_CustomObstacles", "F2D_Wall"
PRIMARY = ("H28", "H21b", "H27")
BAND = EDGE = 0.01
GATE_TOL, STREAM_TOL, MC_SE = 1e-4, 1e-3, 5
RESAMPLES = 200
SHAPE_CHECK_DRAWS = 20


def study(name: str) -> dict:
    return json.loads((REPO / "results/h21" / STUDIES[name] / "results.json").read_text())


def axes(path: Path) -> list:
    return views.read_axes(path)


def check_units(model, units: list[str], named: list[str] = ()) -> None:
    rule = views.unit_sets(views.units_rule(model)["admitted"], list(named))
    assert units in (rule["primary"], rule["named"]), f"{model.name}: units {units} not from the units rule"


def pool_h28() -> dict:
    """P5 (seeds 27 to 31) as H28's read.py loads it: failing routes with no description dropped."""
    res = F2D / "res-s27-31all"
    full = views.load_model("h28", res / "manifest.json", res / "routes.jsonl", None)
    described = {m["route"] for m in json.loads((H28 / "mapping.json").read_text())["mapping"].values()}
    model = views.Model("h28", [r for r in full.routes if not r["failed"] or r["id"] in described])
    units = json.loads((H28 / "read-s27-31.json").read_text())["primary_units"]
    check_units(model, units)
    rows = {"caption": axes(H28 / "axes-s27-31.json")}
    rows |= {row: axes(F2D / "axes-s27-31all" / f"{STEM[row]}.json") for row in ("B3_behaviour", "B3_infraction")}
    return {"name": "H28", "model": model, "rows": rows, "cells": {"H28": units}}


def pool_h21b() -> dict:
    """H21b: each route's seed is its base_id's -sNN suffix, else 24 (prereg A1); both unit sets on the same groups."""
    loaded = views.load_model("h21b", H21B / "manifest.json", H21B / "routes.jsonl", None)
    routes = []
    for r in loaded.routes:
        found = re.search(r"-s(\d+)$", r["base_id"])
        seed = int(found.group(1)) if found else 24
        assert r.get("seed", seed) == seed, r["id"]
        routes.append({**r, "seed": seed})
    model = views.Model("h21b", routes)
    named = sorted(json.loads((H21B / "report-m23.json").read_text())["gaps"])
    sets = views.unit_sets(views.units_rule(model)["admitted"], named)
    rows = {row: axes(H21B / "axes" / f"{STEM.get(row, row)}.json") for row in H21B_ROWS}
    return {"name": "H21b", "model": model, "rows": rows, "cells": {"H21b": sets["primary"], "H21b_named": sets["named"]}}


def pool_h27(two_seed: bool) -> dict:
    res = H27 if two_seed else F2D / "res3"
    model = views.load_model("h27", res / "manifest.json", res / "routes.jsonl", None)
    units = json.loads((H27 / ("read.json" if two_seed else "read3.json")).read_text())["primary_units"]
    check_units(model, units)
    folder = H27 / ("axes" if two_seed else "axes3")
    rows = {row: axes(folder / f"{STEM.get(row, row)}.json") for row in H27_ROWS}
    cell = "H27" if two_seed else "H27_three_seed"
    return {"name": cell, "model": model, "rows": rows, "cells": {cell: units}}


class Shape:
    """One stored run's membership classes: per seed (ascending), its failing routes in pool order and each one's pattern,
    the sorted group places that hold it (-1 when no group does)."""

    def __init__(self, model, run: list):
        failing = [r for r in model.routes if r["failed"]]
        is_failing = {r["id"] for r in failing}
        places: dict[str, set] = {}
        for g, group in enumerate(run):
            for rid in group:
                assert rid in is_failing, f"{rid} is in a group but is not a failing route of the pool"
                places.setdefault(rid, set()).add(g)
        self.patterns = sorted({tuple(sorted(p)) for p in places.values()})
        code = {p: i for i, p in enumerate(self.patterns)}
        self.n_groups = len(run)
        self.by_seed = []
        for seed in sorted({r["seed"] for r in failing}):
            members = [r["id"] for r in failing if r["seed"] == seed]
            labels = np.array([code[tuple(sorted(places[r]))] if r in places else -1 for r in members])
            self.by_seed.append((seed, members, labels))

    def groups(self, rng: np.random.Generator | None) -> list[list[str]]:
        out = [[] for _ in range(self.n_groups)]
        for _seed, members, labels in self.by_seed:
            moved = labels if rng is None else rng.permutation(labels)
            for rid, c in zip(members, moved):
                if c >= 0:
                    for g in self.patterns[c]:
                        out[g].append(rid)
        return out


def seed_patterns(groups: list, seed_of: dict) -> Counter:
    """Per seed, the count of routes held by each exact set of group places: every size and every overlap at once."""
    places: dict[str, set] = {}
    for g, group in enumerate(groups):
        for rid in group:
            places.setdefault(rid, set()).add(g)
    return Counter((seed_of[r], frozenset(p)) for r, p in places.items())


def middle_runs(per_run: np.ndarray) -> tuple[np.ndarray, bool]:
    """Each unit's score in the run whose mean over units is the median, or the mean of the two middle runs when the count is
    even (stable order). Also whether a tie in run means touches the middle, where the tie order could matter."""
    means = per_run.mean(axis=1)
    order = np.argsort(means, kind="stable")
    n = len(order)
    lo, hi = (n - 1) // 2, n // 2
    tied = any(abs(means[order[k]] - means[order[k + 1]]) < 1e-15 for k in range(max(lo - 1, 0), min(hi + 1, n - 1)))
    return per_run[[order[lo], order[hi]]].mean(axis=0), bool(tied and n > 1)


def score(model, runs: list, units: list[str]) -> tuple[dict, bool]:
    scored = views.model_row_scores(model, np.ones((1, len(model.ids))), runs, units)
    out, tied = {}, False
    for m in METRICS:
        unit_scores, tie = middle_runs(scored[m]["per_run_point"])
        row = float(scored[m]["score"][0])
        assert abs(unit_scores.mean() - row) < 1e-12, "row is not the mean of its unit scores"
        out[m] = {"row": row, "units": unit_scores}
        tied |= tie
    return out, tied


def committed() -> dict:
    """Each study's committed real points, null mean and median, margin, and per-unit real scores and null means."""
    def row(readings: dict, per_unit: dict, real_of) -> dict:
        return {"metrics": {m: {"real": real_of(readings[m]), "mu": readings[m]["null"]["mean"],
                                "nu": readings[m]["null"]["quantiles"]["50"],
                                "margin": readings[m].get("margin", readings[m].get("members_part"))} for m in METRICS},
                "units": {u: (v["real"], v["null_mean"]) for u, v in per_unit.items()}}

    d54, d55, d56, d57 = (study(k) for k in STUDIES)
    out = {"H28": {"caption": row(d54["readings"], d54["per_unit"], lambda r: r["places"]["caption"]["value"])}}
    out["H28"] |= {r: row(d55["readings"][r], d55["per_unit"][r], lambda x: x["real"]["value"]) for r in STEM}
    for cell, s in (("H21b", "primary"), ("H21b_named", "named")):
        out[cell] = {r: row(d56["readings"][r][s], d56["per_unit"][r][s], lambda x: x["real"]["value"]) for r in H21B_ROWS}
    for cell, name in (("H27", "two_seed"), ("H27_three_seed", "three_seed")):
        p = d57["pools"][name]
        out[cell] = {r: row(p["readings"][r], p["per_unit"][r], lambda x: x["real"]["value"]) for r in H27_ROWS}
    return out


def run_pool(pool: dict, rng: np.random.Generator, draws: int, want: dict) -> dict:
    model = pool["model"]
    seed_of = {r["id"]: r["seed"] for r in model.routes}
    shapes = {row: [Shape(model, run) for run in runs] for row, runs in pool["rows"].items()}
    stored_shape = {row: [seed_patterns(run, seed_of) for run in runs] for row, runs in pool["rows"].items()}
    real, g1, ties = {}, {}, 0
    for row, row_shapes in shapes.items():
        rebuilt = [s.groups(None) for s in row_shapes]
        assert [[set(g) for g in r] for r in rebuilt] == [[set(g) for g in r] for r in pool["rows"][row]], row
        for cell, units in pool["cells"].items():
            scored, _ = score(model, rebuilt, units)
            real.setdefault(cell, {})[row] = scored
            w = want[cell][row]
            assert list(w["units"]) == units, f"{cell} {row}: committed units {list(w['units'])}"
            g1 |= {f"{cell} {row} {m}": abs(scored[m]["row"] - w["metrics"][m]["real"]) for m in METRICS}
            g1 |= {f"{cell} {row} unit {u}": abs(float(scored["rank_averaged"]["units"][i]) - w["units"][u][0])
                   for i, u in enumerate(units)}
    null = {cell: {row: {m: {"row": np.empty(draws), "units": np.empty((draws, len(units)))} for m in METRICS}
                   for row in pool["rows"]} for cell, units in pool["cells"].items()}
    shape_kept = Counter()
    for d in range(draws):
        for row, row_shapes in shapes.items():
            runs = [s.groups(rng) for s in row_shapes]
            if d < SHAPE_CHECK_DRAWS:
                shape_kept[row] += all(seed_patterns(r, seed_of) == s for r, s in zip(runs, stored_shape[row]))
            for cell, units in pool["cells"].items():
                scored, tied = score(model, runs, units)
                ties += tied
                for m in METRICS:
                    null[cell][row][m]["row"][d] = scored[m]["row"]
                    null[cell][row][m]["units"][d] = scored[m]["units"]
    return {"real": real, "null": null, "g1": g1, "ties": ties,
            "shape_kept": {row: f"{k} of {min(draws, SHAPE_CHECK_DRAWS)}" for row, k in shape_kept.items()}}


def split(real: dict, null: dict, want: dict, units: list[str]) -> dict:
    """The protocol's quantities: M_D = A + S + E, and the brief's median split B with remainder R = M_D - B."""
    x, rows = null["units"], null["row"]
    mu_u, nu_u, sd_u = x.mean(axis=0), np.median(x, axis=0), x.std(axis=0)
    mu, nu = float(rows.mean()), float(np.median(rows))
    a, b = real["units"] - mu_u, real["units"] - nu_u
    big_a = float(a.mean())
    return {"real": real["row"], "mu": mu, "nu": nu, "sd": float(rows.std()), "nu_D": want["nu"], "mu_D": want["mu"],
            "M_D": want["margin"], "A": big_a, "S": mu - nu, "E": nu - want["nu"], "M": big_a + mu - nu,
            "B": float(b.mean()), "R": want["margin"] - float(b.mean()),
            "units": {u: {"real": float(real["units"][i]), "mu": float(mu_u[i]), "nu": float(nu_u[i]), "sd": float(sd_u[i]),
                          "a": float(a[i]), "b": float(b[i])} for i, u in enumerate(units)}}


def unit_word(share: float, n: int) -> tuple[str, bool]:
    """The protocol's unit words and the edge mark: the share within 0.01 of a bound of the band it was read in."""
    large = 1.5 / n
    if share >= 0.5:
        return "carries the margin", abs(share - 0.5) < EDGE
    if share >= large:
        return "holds a large part", min(abs(share - large), abs(share - 0.5)) < EDGE
    if share > -large:
        return "holds a small part or none", min(abs(share + large), abs(share - large)) < EDGE
    return "pulls against the margin", abs(share + large) < EDGE


def carriers(shares: dict) -> dict:
    """Largest share first (ties by name) until the running sum reaches 0.5. edge: the protocol's rule (the sum at the last
    carrier within 0.01 of 0.5); edge_before: the sum before the last carrier within 0.01 of 0.5 (D58's addition)."""
    chosen, total = [], 0.0
    for u in sorted(shares, key=lambda u: (-shares[u], u)):
        chosen.append(u)
        total += shares[u]
        if total >= 0.5:
            break
    before = total - shares[chosen[-1]]
    return {"units": chosen, "sum": total, "edge": abs(total - 0.5) < EDGE, "edge_before": 0.5 - before < EDGE}


def read(s: dict) -> dict:
    if s["A"] < BAND:
        return {"read": False}
    n = len(s["units"])
    total_a = sum(v["a"] for v in s["units"].values())
    shares = {u: v["a"] / total_a for u, v in s["units"].items()}
    out = {"read": True, "shares": shares, "words": {u: unit_word(x, n) for u, x in shares.items()},
           "carriers": carriers(shares)}
    if s["B"] < BAND:
        return out | {"median": {"read": False}}
    total_b = sum(v["b"] for v in s["units"].values())
    median_shares = {u: v["b"] / total_b for u, v in s["units"].items()}
    median = carriers(median_shares)
    return out | {"median": {"read": True, "shares": median_shares, "carriers": median,
                             "agrees_as_set": set(median["units"]) == set(out["carriers"]["units"]),
                             "agrees_as_list": median["units"] == out["carriers"]["units"]}}


def q1_word(shares: dict) -> str:
    named = sum(shares[u] for u in (POR, CO, WALL) if u in shares)
    if shares[POR] >= 0.5:
        return "PedestriansOnRoad carries m23's margin"
    return "PedestriansOnRoad and the route-L8 units together carry it" if named >= 0.5 else "the named units do not carry it"


def q3_word(sets: dict) -> str:
    if len(sets) < 2:
        return "read on fewer than two pools"
    values = [set(v) for v in sets.values()]
    if all(v == values[0] for v in values):
        return "same carriers"
    return "a shared carrier" if set.intersection(*values) else "different carriers"


def answers(readings: dict, key: str = "carriers", shares_key: str = "shares") -> dict:
    """Q1 to Q3 from one split's readings (the mean split by default; the median split with key 'median')."""
    def get(r: dict):
        if key == "carriers":
            return r if r["read"] else None
        return r["median"] if r["read"] and r["median"]["read"] else None

    q1 = {}
    for cell in ("H21b", "H21b_named", "H27", "H27_three_seed"):
        r = get(readings[cell]["m23"]["rank_averaged"])
        q1[cell] = {"word": "margin too small to split"} if r is None else {
            "word": q1_word(r[shares_key]), "PedestriansOnRoad": r[shares_key][POR],
            "named_sum": sum(r[shares_key][u] for u in (POR, CO, WALL) if u in r[shares_key])}
    cap = get(readings["H28"]["caption"]["rank_averaged"])
    q2 = {"share": cap[shares_key][CO], "word": unit_word(cap[shares_key][CO], len(cap[shares_key]))[0],
          "carriers": cap["carriers"]["units"]}
    rows = dict.fromkeys(r for cell in PRIMARY for r in readings[cell])
    q3 = {}
    for row in rows:
        sets = {}
        for cell in PRIMARY:
            r = get(readings[cell][row]["rank_averaged"]) if row in readings[cell] else None
            if r is not None:
                sets[cell] = r["carriers"]["units"]
        q3[row] = {"cells": sets, "word": q3_word(sets)}
    return {"Q1": q1, "Q2": q2, "Q3": q3}


def mc_errors(real: dict, null: dict, want: dict, units: list[str], rng: np.random.Generator) -> dict:
    """Monte Carlo standard errors by resampling the draws: row median, every unit mean and median, A, S, B, every share;
    and how often the carrier set and each unit word stay as on the full stream."""
    n = len(null["row"])
    full = read(split(real, null, want, units))
    keep = {"nu": [], "S": [], "A": [], "B": [], "mu_u": [], "nu_u": [], "shares": []}
    same_carriers = same_words = 0
    for _ in range(RESAMPLES):
        pick = rng.integers(0, n, n)
        s = split(real, {"row": null["row"][pick], "units": null["units"][pick]}, want, units)
        for k in ("nu", "S", "A", "B"):
            keep[k].append(s[k])
        keep["mu_u"].append([s["units"][u]["mu"] for u in units])
        keep["nu_u"].append([s["units"][u]["nu"] for u in units])
        r = read(s)
        if full["read"] and r["read"]:
            keep["shares"].append([r["shares"][u] for u in units])
            same_carriers += set(r["carriers"]["units"]) == set(full["carriers"]["units"])
            same_words += all(r["words"][u][0] == full["words"][u][0] for u in units)
    out = {k: float(np.std(keep[k])) for k in ("nu", "S", "A", "B")}
    out |= {k: dict(zip(units, np.std(keep[k], axis=0).tolist())) for k in ("mu_u", "nu_u")}
    if keep["shares"]:
        out["shares"] = dict(zip(units, np.std(keep["shares"], axis=0).tolist()))
        out["carriers_kept"] = same_carriers / RESAMPLES
        out["words_kept"] = same_words / RESAMPLES
    return out


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--seed", type=int, required=True)
    parser.add_argument("--draws", type=int, default=10_000)
    parser.add_argument("--out", type=Path, default=None)
    args = parser.parse_args()
    start = time.time()
    want = committed()
    pools = [pool_h28(), pool_h21b(), pool_h27(True), pool_h27(False)]
    rng = np.random.default_rng(args.seed)
    boot = np.random.default_rng([args.seed, 52])
    splits, readings, mcse, units, g1, g2, shape_kept, ties = {}, {}, {}, {}, {}, {}, {}, 0
    for pool in pools:
        got = run_pool(pool, rng, args.draws, want)
        g1 |= got["g1"]
        ties += got["ties"]
        shape_kept[pool["name"]] = got["shape_kept"]
        for cell, cell_units in pool["cells"].items():
            units[cell] = cell_units
            splits[cell], readings[cell], mcse[cell] = {}, {}, {}
            for row in pool["rows"]:
                w = want[cell][row]
                splits[cell][row] = {m: split(got["real"][cell][row][m], got["null"][cell][row][m], w["metrics"][m],
                                              cell_units) for m in METRICS}
                readings[cell][row] = {m: read(s) for m, s in splits[cell][row].items()}
                mcse[cell][row] = {m: mc_errors(got["real"][cell][row][m], got["null"][cell][row][m], w["metrics"][m],
                                                cell_units, boot) for m in METRICS}
                for m, s in splits[cell][row].items():
                    g2[f"{cell} {row} {m} |E|"] = (abs(s["E"]), STREAM_TOL)
                    g2[f"{cell} {row} {m} mu-mu_D"] = (abs(s["mu"] - s["mu_D"]), STREAM_TOL)
                for u, v in splits[cell][row]["rank_averaged"]["units"].items():
                    bound = max(STREAM_TOL, MC_SE * v["sd"] * np.sqrt(2 / args.draws))
                    g2[f"{cell} {row} unit {u} mu_u-mu_D,u"] = (abs(v["mu"] - w["units"][u][1]), float(bound))
        print(f"{list(pool['cells'])} drawn, {time.time() - start:.0f} s", flush=True)
    g1_fail = [k for k, v in g1.items() if v > GATE_TOL]
    g2_fail = [k for k, (v, bound) in g2.items() if v > bound]
    worst2 = max(g2, key=lambda k: g2[k][0])
    gate = {"G1": {"values": len(g1), "largest": max(g1.values()), "failed": g1_fail},
            "G2": {"values": len(g2), "largest": {"check": worst2, "difference": g2[worst2][0], "bound": g2[worst2][1]},
                   "failed": g2_fail,
                   "largest_E": {m: max(abs(splits[c][r][m]["E"]) for c in splits for r in splits[c]) for m in METRICS},
                   "largest_mu": {m: max(abs(splits[c][r][m]["mu"] - splits[c][r][m]["mu_D"]) for c in splits
                                         for r in splits[c]) for m in METRICS}},
            "shape_kept": shape_kept, "middle_run_ties": ties}
    out = {"seed": args.seed, "draws": args.draws, "resamples": RESAMPLES, "units": units, "gate": gate,
           "answers": answers(readings), "answers_median_split": answers(readings, "median"),
           "splits": splits, "readings": readings, "mcse": mcse, "seconds": round(time.time() - start, 1)}
    path = args.out or HERE / f"recount-seed{args.seed}.json"
    path.write_text(json.dumps(out, indent=1) + "\n")
    print(f"G1: {len(g1)} values, largest {max(g1.values()):.2e}, failed {g1_fail}")
    print(f"G2: {len(g2)} values, largest {gate['G2']['largest']}, failed {g2_fail}")
    print(f"shape kept: {shape_kept}; middle-run ties: {ties}")
    for cell, rows in readings.items():
        for row, r in rows.items():
            s, x = splits[cell][row]["rank_averaged"], r["rank_averaged"]
            tail = ("margin too small to split" if not x["read"] else
                    ", ".join(f"{u[4:]} {x['shares'][u]:.3f}" for u in x["carriers"]["units"]))
            print(f"{cell} {row}: M_D {s['M_D']:+.4f} A {s['A']:+.4f} S {s['S']:+.4f} E {s['E']:+.4f} B {s['B']:+.4f} "
                  f"R {s['R']:+.4f}; {tail}")
    for k in ("answers", "answers_median_split"):
        a = out[k]
        print(f"{k}: Q1 " + "; ".join(f"{c} {v['word']}" for c, v in a["Q1"].items()) +
              f" | Q2 {a['Q2']['share']:.3f} {a['Q2']['word']} | Q3 " + "; ".join(f"{r} {v['word']}" for r, v in a["Q3"].items()))
    print(f"seconds {out['seconds']}")


if __name__ == "__main__":
    main()
