"""D49 (post hoc, descriptive): H28's caption row against B3-infraction and m23, unit by unit and seed by seed.

Protocol docs/research/experiments/d49-h28-other-rivals/protocol.md (fb468311), committed before this file. D46's run.py
is imported (and through it H28's read.py, H27's read.py and score_views); nothing here refits a group or readmits a unit.
It cannot change H28's locked not_shown.

    PYTHONPATH=src nice python results/h21/d49-h28-other-rivals/run.py           # gate, then results.json
    PYTHONPATH=src python results/h21/d49-h28-other-rivals/run.py --tables  # markdown tables from results.json
"""
from __future__ import annotations

import importlib.util
import json
import sys
import time
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("d46_run", REPO / "results/h21/d46-h28-seeds-units/run.py")
d46 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(d46)
h27, views = d46.h27, d46.views

PROTOCOL = "docs/research/experiments/d49-h28-other-rivals/protocol.md"
PROTOCOL_COMMIT = "fb468311"
LABEL = "post hoc, descriptive; cannot change H28's locked not_shown"
D46 = REPO / "results/h21/d46-h28-seeds-units/results.json"
R38 = REPO / "results/h21/code-audit-20261224-r38/score.json"
RIVALS = ("B3_behaviour", "B3_infraction", "m23")
ROWS = ("caption",) + RIVALS
GATE_TOL, SHARE_TOL, KEEP_TOL = 1e-9, 1e-10, 1e-12
MONTE_CARLO_BAND = 0.008
SAME_POINT = 1e-9


class GateFailure(Exception):
    pass


def row_paths(pool: dict) -> dict:
    paths = {"caption": {"h28": d46.H28 / f"axes-{pool['stem']}.json"}}
    return paths | {r: {"h28": pool["axes"] / f"{h27.ROWS[r]}.json"} for r in RIVALS}


def cell(x: np.ndarray) -> dict:
    """Point (draw 0), 95% percentile interval over the other draws, and its word."""
    c = views.contrast(x, 0)
    return {"point": c["delta"], "interval": c["interval"], "word": d46.word(c["interval"])}


def keep_groups(run: list[list[str]], pool_ids: set[str], subset_ids: set[str]) -> list[frozenset]:
    """The keep reading: the named pool's first 10 distinct groups, each then cut to the subset, none skipped."""
    on_pool = views.first_distinct([frozenset(r for r in axis if r in pool_ids) for axis in run])
    return [frozenset(r for r in g if r in subset_ids) for g in on_pool]


def scorer_groups(run: list[list[str]], subset_ids: set[str]) -> list[frozenset]:
    """The scorer reading, as score_views.model_row_scores builds it on the routes it is given."""
    return views.first_distinct([frozenset(r for r in axis if r in subset_ids) for axis in run])


def unit_scores(model, weights: np.ndarray, path: Path, units: list[str], groups_of) -> np.ndarray:
    """(runs, units, draws) rank-averaged scores, with each run's groups given by groups_of(run)."""
    index = {r: i for i, r in enumerate(model.ids)}
    gaps = views.membership([model.failing_slice(g) for g in units], index)
    runs = [views.run_unit_scores(views.membership(groups_of(run), index), gaps, weights)["rank_averaged"]
            for run in views.read_axes(path)]
    return np.stack(runs)


def rival_carrier(full: float, without: dict[str, float]) -> str | None:
    """The unit whose removal raises the contrast most, if any removal raises it (D46's carrier, mirrored)."""
    return d46.carrier(-full, {u: -v for u, v in without.items()})


def biggest(change: dict[str, float]) -> dict:
    return {"largest_lift": max(change, key=change.get), "largest_drop": min(change, key=change.get)}


def check(name: str, diffs: list[float], tol: float, checks: dict) -> None:
    worst = max(diffs)
    checks[name] = {"largest_difference": worst, "values_checked": len(diffs), "tolerance": tol, "passed": worst < tol}
    if not worst < tol:
        raise GateFailure(name)


def close(a: list[float], b: list[float]) -> list[float]:
    return [abs(x - y) for x, y in zip(a, b, strict=True)]


def ends(c: dict) -> list[float]:
    return [c.get("delta", c.get("point")), *c["interval"]]


class Pool:
    """One locked pool: its routes, units, draws and the scorer's own rows."""

    def __init__(self, name: str):
        self.name, self.spec = name, d46.POOLS[name]
        self.model = d46.load(self.spec)
        self.stored = json.loads((d46.H28 / f"read-{self.spec['stem']}.json").read_text())
        self.units = self.stored["primary_units"]
        self.paths = row_paths(self.spec)
        self.draws = h27.build_pool({"h28": self.model}, h27.DRAWS, 0)
        self.scored = self.rows_on(self.draws, self.units)

    def rows_on(self, draws, units, rows=ROWS) -> dict[str, np.ndarray]:
        return {r: views.pooled_row(draws, self.paths[r], {"h28": units})["rank_averaged"] for r in rows}

    def contrasts(self, scored: dict) -> dict:
        return {r: views.contrast(scored["caption"], scored[r]) for r in RIVALS if r in scored}

    def without_unit(self, rival: str, unit: str) -> dict:
        """read.py's own leave-one-unit-out computation, with this rival, on the full pool's draws."""
        left = [u for u in self.units if u != unit]
        rows = {k: self.paths[k] for k in ("caption", rival)}
        return h27.score_unit_set(self.draws, rows, {"h28": left}, rival)["rows"]["caption"]["minus_" + rival]

    def per_unit(self, groups_of, rows=ROWS) -> dict[str, np.ndarray]:
        """(units, draws) per row on the full pool: caption in its median run (D46's rule), each rival in its one run."""
        out = {}
        for r in rows:
            stacked = unit_scores(self.model, self.draws.weights["h28"], self.paths[r]["h28"], self.units, groups_of)
            if r == "caption":
                out[r] = d46.median_run_unit_scores(stacked)
            else:
                assert stacked.shape[0] == 1, f"{r} has {stacked.shape[0]} runs"
                out[r] = stacked[0]
        return out

    def seed_cell(self, seed: int, reading: str, rows=ROWS) -> dict:
        """The pool without one seed, under the scorer or the keep reading."""
        sub = d46.subset(self.model, [s for s in self.spec["seeds"] if s != seed])
        draws = h27.build_pool({"h28": sub}, h27.DRAWS, 0)
        pool_ids, sub_ids = set(self.model.ids), set(sub.ids)
        if reading == "scorer":
            scored = self.rows_on(draws, self.units, rows)
        else:
            scored = {}
            for r in rows:
                stacked = unit_scores(sub, draws.weights["h28"], self.paths[r]["h28"], self.units,
                                      lambda run: keep_groups(run, pool_ids, sub_ids))
                scored[r] = np.median(stacked.mean(axis=1), axis=0)
        moved = {r: sum(scorer_groups(run, sub_ids) != keep_groups(run, pool_ids, sub_ids)
                        for run in views.read_axes(self.paths[r]["h28"])) for r in rows}
        return {"contrasts": self.contrasts(scored), "rows": {r: float(s[0]) for r, s in scored.items()},
                "runs_whose_groups_differ_between_readings": moved, "routes": len(sub.ids)}


GATE_ROWS = ("caption", "B3_behaviour")


def gate(pools: dict[str, Pool], d46_out: dict, r38_out: dict, checks: dict) -> None:
    """G1 to G3, on H28's stored cells and D46's and r38's B3-behaviour numbers only: no new number is formed here
    except G3a's per-unit comparison, which the protocol asks of all four rows."""
    g1 = []
    for p in pools.values():
        mine = p.contrasts(p.scored)
        g1 += [d for r in RIVALS for d in close(ends(mine[r]), ends(p.stored["caption_minus"][r]))]
        g1 += [abs(float(p.scored[r][0]) - p.stored["rows"][r]["rank_averaged"]) for r in ROWS]
    check("G1_h28_cells", g1, GATE_TOL, checks)

    g2 = []
    for name, p in pools.items():
        stored = d46_out["q3_units"][name]
        units = p.per_unit(lambda run: scorer_groups(run, set(p.model.ids)), GATE_ROWS)
        share = (units["caption"] - units["B3_behaviour"]) / len(p.units)
        for i, u in enumerate(p.units):
            s = stored["shares"]["by_unit"][u]
            g2 += close(ends(cell(share[i])), ends(s))
            g2 += [abs(units["caption"][i, 0] - s["caption_on_unit"]), abs(units["B3_behaviour"][i, 0] - s["B3_behaviour_on_unit"])]
            g2 += close(ends(p.without_unit("B3_behaviour", u)), ends(stored["without_unit"][u]))
        for s in p.spec["seeds"]:
            c = p.seed_cell(s, "scorer", GATE_ROWS)
            g2 += close(ends(c["contrasts"]["B3_behaviour"]), ends(d46_out["q1_leave_one_seed_out"][name]["without_seed"][str(s)]["round1"]))
    check("G2_d46_b3_behaviour", g2, GATE_TOL, checks)

    g3_full, g3_r38 = [], []
    for name, p in pools.items():
        ids = set(p.model.ids)
        for r, path in p.paths.items():
            a = unit_scores(p.model, p.draws.weights["h28"], path["h28"], p.units, lambda run: scorer_groups(run, ids))
            b = unit_scores(p.model, p.draws.weights["h28"], path["h28"], p.units, lambda run: keep_groups(run, ids, ids))
            g3_full.append(float(np.abs(a - b).max()))
        for s in p.spec["seeds"]:
            c = p.seed_cell(s, "keep", GATE_ROWS)
            g3_r38 += close(ends(c["contrasts"]["B3_behaviour"]), ends(r38_out["keep"]["q1"][name][str(s)]["round1"]))
    check("G3a_keep_equals_scorer_on_full_pool", g3_full, KEEP_TOL, checks)
    check("G3b_keep_b3_behaviour_equals_r38", g3_r38, GATE_TOL, checks)


def shares(p: Pool, checks: dict) -> dict:
    """Question 1, with G4: shares add up to the scorer's contrast, catch-ups to B3-infraction minus B3-behaviour."""
    ids = set(p.model.ids)
    units = p.per_unit(lambda run: scorer_groups(run, ids))
    n = len(p.units)
    split = {r: (units["caption"] - units[r]) / n for r in RIVALS}
    catch_up = split["B3_behaviour"] - split["B3_infraction"]
    g4 = [float(np.abs(split[r].sum(axis=0) - (p.scored["caption"] - p.scored[r])).max()) for r in RIVALS]
    g4.append(float(np.abs(catch_up.sum(axis=0) - (p.scored["B3_infraction"] - p.scored["B3_behaviour"])).max()))
    check(f"G4_additivity_{p.name}", g4, SHARE_TOL, checks)

    def described(x: np.ndarray) -> dict:
        c = cell(x)
        c["draws_at_exactly_0"] = float(np.mean(x[1:] == 0))
        return c

    out = {r: {u: described(split[r][i]) | {"caption_on_unit": float(units["caption"][i, 0]),
                                            "rival_on_unit": float(units[r][i, 0])}
               for i, u in enumerate(p.units)} for r in RIVALS}
    out["catch_up"] = {u: described(catch_up[i]) for i, u in enumerate(p.units)}
    return out


def leave_one_unit_out(p: Pool) -> dict:
    """Question 3."""
    out = {}
    for r in RIVALS:
        full = p.contrasts(p.scored)[r]
        without = {u: p.without_unit(r, u) for u in p.units}
        changes = {u: w["delta"] - full["delta"] for u, w in without.items()}
        deltas = {u: w["delta"] for u, w in without.items()}
        out[r] = {"full": full | {"word": d46.word(full["interval"])},
                  "without_unit": {u: w | {"word": d46.word(w["interval"]), "change": changes[u],
                                           "word_changes": d46.word(w["interval"]) != d46.word(full["interval"])}
                                   for u, w in without.items()},
                  "carrier_for_captions": d46.carrier(full["delta"], deltas),
                  "carrier_for_rival": rival_carrier(full["delta"], deltas)}
    return out


def leave_one_seed_out(p: Pool) -> dict:
    """Question 2, both readings, with each removal's change from the pool's own contrast."""
    full = p.contrasts(p.scored)
    cells = {reading: {s: p.seed_cell(s, reading) for s in p.spec["seeds"]} for reading in ("scorer", "keep")}
    out = {}
    for reading, by_seed in cells.items():
        rows = {}
        for r in RIVALS:
            per_seed = {str(s): c["contrasts"][r] | {"word": d46.word(c["contrasts"][r]["interval"]),
                                                     "change": c["contrasts"][r]["delta"] - full[r]["delta"],
                                                     "word_changes": d46.word(c["contrasts"][r]["interval"]) != d46.word(full[r]["interval"])}
                        for s, c in by_seed.items()}
            rows[r] = {"without_seed": per_seed, **biggest({s: c["change"] for s, c in per_seed.items()})}
        out[reading] = {"contrasts": rows,
                        "rows": {str(s): c["rows"] for s, c in by_seed.items()},
                        "routes": {str(s): c["routes"] for s, c in by_seed.items()},
                        "runs_whose_groups_differ_between_readings": {str(s): c["runs_whose_groups_differ_between_readings"]
                                                                       for s, c in by_seed.items()}}
    out["keep_differs"] = {r: [s for s, k in out["keep"]["contrasts"][r]["without_seed"].items()
                               if abs(k["delta"] - out["scorer"]["contrasts"][r]["without_seed"][s]["delta"]) > SAME_POINT
                               or k["word"] != out["scorer"]["contrasts"][r]["without_seed"][s]["word"]]
                           for r in RIVALS}
    return out


def side_by_side(p: Pool, q1: dict, q3: dict) -> dict:
    """Question 4: every unit's role in each contrast, and which units move one contrast but not another."""
    table, movers = {}, {}
    for r in RIVALS:
        movers[r] = {}
        for u in p.units:
            how = [{"above 0": "share for captions", "below 0": "share for the rival"}[q1[r][u]["word"]]] \
                if q1[r][u]["word"] != "includes 0" else []
            how += [role for role, key in (("carrier for captions", "carrier_for_captions"),
                                           ("carrier for the rival", "carrier_for_rival")) if q3[r][key] == u]
            if how:
                movers[r][u] = how
    for u in p.units:
        table[u] = {r: {"share": q1[r][u]["point"], "interval": q1[r][u]["interval"], "word": q1[r][u]["word"],
                        "without_unit": q3[r]["without_unit"][u]["delta"], "moves": movers[r].get(u, [])}
                    for r in RIVALS}
    only = {f"{a}_not_{b}": sorted(set(movers[a]) - set(movers[b])) for a in RIVALS for b in RIVALS if a != b}
    return {"by_unit": table, "movers": movers, "moves_one_not_another": only}


def statements(p: Pool, q1: dict, q2: dict, q3: dict) -> dict:
    b3_carrier = q3["B3_behaviour"]["carrier_for_captions"]
    catch = {u: c["point"] for u, c in q1["catch_up"].items()}
    m23 = {u: c["point"] for u, c in q1["m23"].items()}
    ped = "F2D_PedestriansOnRoad"
    t3 = {}
    for reading in ("scorer", "keep"):
        rows = q2[reading]["contrasts"]
        t3[reading] = {r: {"lift": rows[r]["largest_lift"], "drop": rows[r]["largest_drop"],
                           "holds": (rows[r]["largest_lift"], rows[r]["largest_drop"])
                           == (rows["B3_behaviour"]["largest_lift"], rows["B3_behaviour"]["largest_drop"])}
                       for r in RIVALS}
    return {"T1_infraction_catches_up_where_behaviour_trails": {
                "b3_behaviour_carrier": b3_carrier, "largest_catch_up": max(catch, key=catch.get),
                "holds": b3_carrier is not None and max(catch, key=catch.get) == b3_carrier,
                "carrier_share_of_minus_B3_infraction": q1["B3_infraction"][b3_carrier] if b3_carrier else None},
            "T2_pedestrians_on_road_puts_m23_ahead": {
                "a_carrier_for_m23": q3["m23"]["carrier_for_rival"], "a_holds": q3["m23"]["carrier_for_rival"] == ped,
                "b_lowest_share": min(m23, key=m23.get), "b_holds": ped in m23 and min(m23, key=m23.get) == ped},
            "T3_same_seeds_move_all_three": t3}


def near_zero_ends(results: dict) -> list[dict]:
    """Every printed interval end within the Monte Carlo band of 0, for the report's caution list."""
    found = []

    def visit(node, where):
        if isinstance(node, dict):
            if "interval" in node and isinstance(node["interval"], list):
                for side, end in zip(("lower", "upper"), node["interval"]):
                    if abs(end) <= MONTE_CARLO_BAND:
                        found.append({"where": where, "end": side, "value": end,
                                      "exactly_0": end == 0, "draws_at_exactly_0": node.get("draws_at_exactly_0")})
            for k, v in node.items():
                visit(v, f"{where}/{k}")

    for key in ("q1_shares", "q2_leave_one_seed_out", "q3_leave_one_unit_out"):
        visit(results[key], key)
    return found


def main() -> None:
    start = time.time()
    pools = {name: Pool(name) for name in d46.POOLS}
    checks: dict = {}
    try:
        gate(pools, json.loads(D46.read_text()), json.loads(R38.read_text()), checks)
        q1 = {name: shares(p, checks) for name, p in pools.items()}
    except GateFailure as failed:
        (HERE / "gate.json").write_text(json.dumps({"failed": str(failed), "checks": checks}, indent=1) + "\n")
        print(f"gate failed: {failed}; wrote gate.json only", file=sys.stderr)
        sys.exit(1)
    q2 = {name: leave_one_seed_out(p) for name, p in pools.items()}
    q3 = {name: leave_one_unit_out(p) for name, p in pools.items()}
    q4 = {name: side_by_side(p, q1[name], q3[name]) for name, p in pools.items()}
    st = {name: statements(p, q1[name], q2[name], q3[name]) for name, p in pools.items()}
    out = {"protocol": PROTOCOL, "protocol_commit": PROTOCOL_COMMIT, "label": LABEL, "draws": h27.DRAWS, "seed": 0,
           "units": {n: p.units for n, p in pools.items()},
           "routes": {n: {"routes": len(p.model.ids), "failing": int(sum(r["failed"] for r in p.model.routes))}
                      for n, p in pools.items()},
           "gate": checks, "q1_shares": q1, "q2_leave_one_seed_out": q2, "q3_leave_one_unit_out": q3,
           "q4_side_by_side": q4, "statements": st}
    out["near_zero_ends"] = near_zero_ends(out)
    out["seconds"] = round(time.time() - start, 1)
    (HERE / "results.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps({"gate": checks, "statements": st, "seconds": out["seconds"]}, indent=1))


SHORT = {"B3_behaviour": "B3-behaviour", "B3_infraction": "B3-infraction", "m23": "m23"}


def unit_name(unit: str | None) -> str:
    return unit.removeprefix("F2D_") if unit else "none"


def fmt(c: dict) -> str:
    point = c.get("point", c.get("delta"))
    return f"{point:+.3f} [{c['interval'][0]:.3f}, {c['interval'][1]:.3f}]"


def tables(res: dict) -> str:
    """Markdown tables for report.md, from results.json only."""
    lines = []
    for name, units in res["units"].items():
        q1, q2, q3 = res["q1_shares"][name], res["q2_leave_one_seed_out"][name], res["q3_leave_one_unit_out"][name]
        lines += [f"\n### {name}: shares (Question 1; post hoc, descriptive, measured)\n",
                  "| Unit | Caption on unit | B3-beh. / B3-inf. / m23 on unit | Share, minus B3-behaviour | Share, minus B3-infraction "
                  "| Share, minus m23 | Catch-up |", "|---|---|---|---|---|---|---|"]
        for u in units:
            on = " / ".join(f"{q1[r][u]['rival_on_unit']:.3f}" for r in RIVALS)
            lines.append(f"| {unit_name(u)} | {q1['m23'][u]['caption_on_unit']:.3f} | {on} | "
                         + " | ".join(f"{fmt(q1[r][u])} {q1[r][u]['word']}" for r in RIVALS)
                         + f" | {fmt(q1['catch_up'][u])} {q1['catch_up'][u]['word']} |")
        full = {r: q3[r]["full"] for r in RIVALS}
        lines.append("| **All units (the contrast)** | | | " + " | ".join(f"{fmt(full[r])} {full[r]['word']}" for r in RIVALS) + " | |")
        lines += [f"\n### {name}: leave one unit out (Question 3; post hoc, descriptive, measured)\n",
                  "| Unit left out | Minus B3-behaviour (change) | Minus B3-infraction (change) | Minus m23 (change) |",
                  "|---|---|---|---|"]
        for u in units:
            lines.append(f"| {unit_name(u)} | " + " | ".join(
                f"{fmt(q3[r]['without_unit'][u])} {q3[r]['without_unit'][u]['word']} ({q3[r]['without_unit'][u]['change']:+.3f})"
                for r in RIVALS) + " |")
        lines.append("| Carrier for captions / for the rival | " + " | ".join(
            f"{unit_name(q3[r]['carrier_for_captions'])} / {unit_name(q3[r]['carrier_for_rival'])}" for r in RIVALS) + " |")
        lines += [f"\n### {name}: leave one seed out (Question 2; post hoc, descriptive, measured). Scorer reading; keep reading in italics where it differs\n",
                  "| Seed left out | Routes | Minus B3-behaviour (change) | Minus B3-infraction (change) | Minus m23 (change) "
                  "| Runs whose groups differ (caption, B3-b., B3-i., m23) |", "|---|---|---|---|---|---|"]
        for s in q2["scorer"]["contrasts"]["B3_behaviour"]["without_seed"]:
            cells = []
            for r in RIVALS:
                sc, kp = q2["scorer"]["contrasts"][r]["without_seed"][s], q2["keep"]["contrasts"][r]["without_seed"][s]
                text = f"{fmt(sc)} {sc['word']} ({sc['change']:+.3f})"
                if s in q2["keep_differs"][r]:
                    text += f"; *keep {fmt(kp)} {kp['word']} ({kp['change']:+.3f})*"
                cells.append(text)
            moved = q2["scorer"]["runs_whose_groups_differ_between_readings"][s]
            lines.append(f"| {s} | {q2['scorer']['routes'][s]} | " + " | ".join(cells) + " | " + ", ".join(str(moved[r]) for r in ROWS) + " |")
        lines.append("| Largest lift / drop, scorer (keep) | | " + " | ".join(
            f"{q2['scorer']['contrasts'][r]['largest_lift']} / {q2['scorer']['contrasts'][r]['largest_drop']} "
            f"({q2['keep']['contrasts'][r]['largest_lift']} / {q2['keep']['contrasts'][r]['largest_drop']})" for r in RIVALS) + " | |")
        q4 = res["q4_side_by_side"][name]
        lines += [f"\n### {name}: side by side (Question 4; post hoc, descriptive, measured)\n",
                  "| Unit | " + " | ".join(f"Caption minus {SHORT[r]}: share word; role" for r in RIVALS) + " |",
                  "|---|---|---|---|"]
        for u in units:
            lines.append(f"| {unit_name(u)} | " + " | ".join(
                f"{q4['by_unit'][u][r]['share']:+.3f} {q4['by_unit'][u][r]['word']}; "
                + (", ".join(q4["by_unit"][u][r]["moves"]) or "moves nothing") for r in RIVALS) + " |")
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    if "--tables" in sys.argv:
        print(tables(json.loads((HERE / "results.json").read_text())))
    else:
        main()
