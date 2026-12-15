"""Failure-type null on H21b with whole pairs moved together (protocol.md), set beside D20's per-route null.

    PYTHONPATH=src /opt/miniconda3/bin/python results/h21/failure-type-null-pairs/run.py
"""
from __future__ import annotations

import importlib.util
import json
from collections import defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
D20_DIR = HERE.parent / "failure-type-null"
_spec = importlib.util.spec_from_file_location("d20", D20_DIR / "run.py")
d20 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(d20)
from score_views import build_pool, load_model, pair_key  # noqa: E402  (on sys.path once d20 is loaded)

chance = d20.chance
H21B = d20.H21B
ROWS, METRICS, LEADS = d20.ROWS, d20.METRICS, d20.LEADS
PERMS, DRAWS, SEED = d20.PERMS, d20.DRAWS, d20.SEED
HALF = 0.5
R_GRID = np.round(np.arange(-1.0, 2.0 + 1e-9, 0.005), 3)
TOL = 1e-12


def pair_blocks(model) -> dict[str, np.ndarray]:
    """Stripped pair -> positions of its failing scored routes (pairs with none are left out)."""
    blocks = defaultdict(list)
    for i, route in enumerate(model.routes):
        if route["failed"]:
            blocks[pair_key(route)].append(i)
    return {p: np.array(v) for p, v in sorted(blocks.items())}


def pair_type(keys: list[frozenset], kind: str) -> str:
    union = frozenset().union(*keys)
    return d20.priority_stratum(union) if kind == "priority" else d20.exact_stratum(union)


def pair_strata(blocks: dict[str, np.ndarray], route_keys: list[frozenset], kind: str) -> dict[str, tuple]:
    """Pair -> stratum: block size alone (unstratified) or (crash type of the union, block size)."""
    out = {}
    for pair, block in blocks.items():
        size = (len(block),)
        out[pair] = size if kind == "unstratified" else (pair_type([route_keys[i] for i in block], kind),) + size
    return out


def pair_permutations(blocks: dict[str, np.ndarray], strata: dict[str, tuple], n_routes: int, n: int,
                      seed: int) -> np.ndarray:
    """(n, routes) maps that move each pair's failing block whole onto another pair of the same stratum."""
    rng = np.random.default_rng(seed)
    groups = defaultdict(list)
    for pair in blocks:
        groups[strata[pair]].append(pair)
    ordered = [groups[k] for k in sorted(groups)]
    out = np.tile(np.arange(n_routes), (n, 1))
    for i in range(n):
        for members in ordered:
            sigma = rng.permutation(len(members))
            for q, p in zip(members, (members[j] for j in sigma)):
                out[i, blocks[q]] = rng.permutation(blocks[p])
    return out


def check_blocks(perms: np.ndarray, blocks: dict[str, np.ndarray], strata: dict[str, tuple]) -> None:
    owner = {int(i): p for p, b in blocks.items() for i in b}
    for relabel in perms:
        for q, block in blocks.items():
            sources = {owner.get(int(i)) for i in relabel[block]}
            assert len(sources) == 1, (q, sources)
            (p,) = sources
            assert p is not None and strata[p] == strata[q] and sorted(relabel[block]) == sorted(blocks[p])


def null_stats(axes: np.ndarray, gaps: np.ndarray, weights: np.ndarray, perms: np.ndarray) -> dict:
    """Mean null score per weight row, and the 1,000 permuted scores at unit weight (row 0), per metric."""
    total = {m: np.zeros(weights.shape[0]) for m in METRICS}
    point = {m: np.zeros(len(perms)) for m in METRICS}
    for k, relabel in enumerate(perms):
        for m, s in d20.scores(axes[:, relabel], gaps, weights).items():
            total[m] += s
            point[m][k] = s[0]
    return {"mean": {m: t / len(perms) for m, t in total.items()}, "point": point}


def spread(x: np.ndarray) -> dict:
    return {"mean": float(x.mean()), "sd": float(x.std(ddof=1)), "p2.5_p97.5": d20.interval(x)}


def inverted_interval(e_s: np.ndarray, e_u: np.ndarray) -> dict:
    """r on R_GRID whose 95% percentile interval of E_S - r E_U (bootstrap rows) contains 0."""
    diff = e_s[None, 1:] - R_GRID[:, None] * e_u[None, 1:]
    lo, hi = np.percentile(diff, 2.5, axis=1), np.percentile(diff, 97.5, axis=1)
    accepted = R_GRID[(lo <= 0) & (hi >= 0)]
    if not len(accepted):
        return {"interval": None, "one_stretch": None}
    steps = np.round(np.diff(accepted), 3)
    show = lambda v, edge, sign: f"{sign}{v:g}" if v == edge else float(v)  # noqa: E731
    return {"interval": [show(accepted[0], R_GRID[0], "<= "), show(accepted[-1], R_GRID[-1], ">= ")],
            "one_stretch": bool(np.all(steps == 0.005))}


def reading(e_s: np.ndarray, e_u: np.ndarray) -> dict:
    """The locked D-rule (protocol.md): D = E_S - 0.5 E_U; 'no reading' if E_U <= 0 in over 2.5% of draws."""
    d = e_s - HALF * e_u
    nonpositive = float(np.mean(e_u[1:] <= 0))
    lo, hi = d20.interval(d[1:])
    if nonpositive > 0.025:
        verdict = "no reading"
    else:
        verdict = "beyond type" if lo > 0 else "type-explained" if hi < 0 else "mixed"
    return {"D": float(d[0]), "D_interval": [lo, hi], "share_E_U_nonpositive": nonpositive, "reading": verdict,
            "R": float(e_s[0] / e_u[0]) if e_u[0] > 0 else None, "R_inverted": inverted_interval(e_s, e_u)}


def level(obs: np.ndarray, n_u: np.ndarray, n_s: np.ndarray) -> dict:
    e_u, e_s = obs - n_u, obs - n_s
    return {"N_U": float(n_u[0]), "N_S": float(n_s[0]), "E_U": float(e_u[0]), "E_U_interval": d20.interval(e_u[1:]),
            "E_S": float(e_s[0]), "E_S_interval": d20.interval(e_s[1:]), "R_ratio_D20_rule": d20.retained(e_s, e_u),
            "D_rule": reading(e_s, e_u)}


def summarise(raw: dict, strata: str, m: str) -> dict:
    rows, leads = {}, {}
    for row, v in raw.items():
        obs = v["obs"][m]
        rows[row] = {"obs": float(obs[0]),
                     "route": level(obs, v["route"]["unstratified"]["mean"][m], v["route"][strata]["mean"][m]),
                     "pair": level(obs, v["pair"]["unstratified"]["mean"][m], v["pair"][strata]["mean"][m])}
    for a, b in LEADS:
        raw_lead = raw[a]["obs"][m] - raw[b]["obs"][m]
        out = {"raw": float(raw_lead[0]), "raw_interval": d20.interval(raw_lead[1:])}
        for lvl in ("route", "pair"):
            cond = raw_lead - (raw[a][lvl][strata]["mean"][m] - raw[b][lvl][strata]["mean"][m])
            out[f"conditioned_{lvl}"] = float(cond[0])
            out[f"conditioned_{lvl}_interval"] = d20.interval(cond[1:])
        leads[f"{a} - {b}"] = out
    return {"rows": rows, "leads": leads}


def check_against_d20(out: dict, d20_out: dict) -> dict:
    gaps = {"obs": 0.0, "N_U": 0.0, "N_S": 0.0}
    for set_name, s in out["unit_sets"].items():
        for cell_name, cell in s["cells"].items():
            theirs = d20_out["unit_sets"][set_name]["cells"][cell_name]["rows"]
            for row, v in cell["rows"].items():
                gaps["obs"] = max(gaps["obs"], abs(v["obs"] - theirs[row]["obs"]))
                for k in ("N_U", "N_S"):
                    gaps[k] = max(gaps[k], abs(v["route"][k] - theirs[row][k]))
    assert all(g <= TOL for g in gaps.values()), gaps
    return {f"max_abs_gap_{k}": g for k, g in gaps.items()}


def main() -> None:
    model = load_model("h21b", H21B / "manifest.json", H21B / "routes.jsonl", None)
    records = {json.loads(l)["id"]: json.loads(l) for l in (H21B / "routes.jsonl").read_text().splitlines()}
    failed = np.array([r["failed"] for r in model.routes])
    route_keys = [d20.crash_keys(records[r["id"]]) if r["failed"] else frozenset() for r in model.routes]
    keys_by_id = {r["id"]: k for r, k in zip(model.routes, route_keys) if r["failed"]}

    route_labels = {k: d20.labels(model, keys_by_id, k) for k in ("unstratified", "priority", "exact")}
    route_perms = {k: d20.permutations(v, PERMS, SEED) for k, v in route_labels.items()}
    blocks = pair_blocks(model)
    assert sum(map(len, blocks.values())) == int(failed.sum())
    strata = {k: pair_strata(blocks, route_keys, k) for k in ("unstratified", "priority", "exact")}
    pair_perms = {}
    for k, s in strata.items():
        pair_perms[k] = pair_permutations(blocks, s, len(model.routes), PERMS, SEED)
        check_blocks(pair_perms[k], blocks, s)
    weights = build_pool({"h21b": model}, DRAWS, SEED).weights["h21b"]
    assert np.all(weights[0] == 1)

    def tally(s):
        counts = defaultdict(int)
        for v in s.values():
            counts[v] += 1
        fixed = sum(len(blocks[p]) for p, v in s.items() if counts[v] == 1)
        return {"strata": len(counts), "single_pair_strata": sum(c == 1 for c in counts.values()),
                "failing_routes_fixed": fixed}

    out = {"label": "post hoc, exploratory, descriptive (protocol.md)", "routes": len(model.ids),
           "failing": int(failed.sum()), "pairs_with_failing": len(blocks), "permutations": PERMS,
           "bootstrap_draws": DRAWS, "seed": SEED,
           "pair_strata": {k: tally(s) for k, s in strata.items()},
           "pair_priority_strata": {"/".join(map(str, k)): n for k, n in
                                    sorted(((v, sum(1 for x in strata["priority"].values() if x == v))
                                            for v in set(strata["priority"].values())))},
           "unit_sets": {}}
    for set_name, units in chance.h21b_unit_sets(model).items():
        pool = chance.real_pool(model, units)
        raw = {}
        for row, stem in ROWS.items():
            axes = chance.row_axes(H21B / f"axes/{stem}.json", pool["index"])
            assert not axes[:, ~failed].any(), row
            raw[row] = {"obs": d20.scores(axes, pool["gaps"], weights),
                        "route": {k: null_stats(axes, pool["gaps"], weights, p) for k, p in route_perms.items()},
                        "pair": {k: null_stats(axes, pool["gaps"], weights, p) for k, p in pair_perms.items()}}
        cells = {f"{s}/{m}": summarise(raw, s, m) for s in ("priority", "exact") for m in METRICS}
        null_spread = {row: {f"{lvl}/{k}/{m}": spread(v[lvl][k]["point"][m])
                             for lvl in ("route", "pair") for k in ("unstratified", "priority", "exact")
                             for m in METRICS} for row, v in raw.items()}
        out["unit_sets"][set_name] = {"units": units, "cells": cells, "null_spread_unit_weight": null_spread}

    out["checks"] = check_against_d20(out, json.loads((D20_DIR / "results.json").read_text()))
    primary = out["unit_sets"]["rescore_primary"]["cells"]["priority/RA"]
    lead = primary["leads"]["m23 - B3_behaviour"]
    out["locked"] = {"cell": "rescore_primary / priority pair strata / RA",
                     "readings": {row: v["pair"]["D_rule"]["reading"] for row, v in primary["rows"].items()},
                     "m23_lead_over_B3_behaviour": ("lead survives conditioning"
                                                    if lead["conditioned_pair_interval"][0] > 0 else "lead not shown"),
                     "raw_lead_interval_includes_0": bool(lead["raw_interval"][0] <= 0 <= lead["raw_interval"][1])}
    (HERE / "results.json").write_text(json.dumps(out, indent=1))
    print(json.dumps({k: out[k] for k in ("locked", "checks", "pair_strata")}, indent=1))
    for set_name, s in out["unit_sets"].items():
        for cell_name, cell in s["cells"].items():
            print(f"\n== {set_name} {cell_name}")
            for row, v in cell["rows"].items():
                for lvl in ("route", "pair"):
                    x, dr = v[lvl], v[lvl]["D_rule"]
                    print(f"{row:14s} {lvl:5s} obs {v['obs']:.4f} N_U {x['N_U']:.4f} N_S {x['N_S']:.4f} "
                          f"E_U {x['E_U']:+.4f} E_S {x['E_S']:+.4f} R {dr['R']} inv {dr['R_inverted']} "
                          f"D {dr['D']:+.4f} {np.round(dr['D_interval'], 4)} {dr['reading']} "
                          f"(ratio rule: {x['R_ratio_D20_rule']['reading']})")
            for name, v in cell["leads"].items():
                print(f"  {name}: raw {v['raw']:+.4f} {np.round(v['raw_interval'], 4)} "
                      f"route {v['conditioned_route']:+.4f} {np.round(v['conditioned_route_interval'], 4)} "
                      f"pair {v['conditioned_pair']:+.4f} {np.round(v['conditioned_pair_interval'], 4)}")


if __name__ == "__main__":
    main()
