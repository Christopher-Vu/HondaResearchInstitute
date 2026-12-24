"""D47 (post hoc, descriptive): what inside CustomObstacles carries H28's caption share over B3-behaviour.

Protocol docs/research/experiments/d47-customobstacles-share/protocol.md (0e5bb005), committed before this file. D46's
run.py (and through it H28's read.py and the scorer) is imported for loading, shares, leads and draws; r37's flip_ties
gives the reverse tie order. Nothing here refits a group or readmits a unit.

    PYTHONPATH=src python results/h21/d47-customobstacles-share/run.py
"""
from __future__ import annotations

import importlib.util
import json
import tempfile
import time
from itertools import combinations
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


d46 = _load("d46_run", REPO / "results/h21/d46-h28-seeds-units/run.py")
r37 = _load("score_r37", REPO / "results/h21/code-audit-20261224-r37/score_r37.py")
h27, views = d46.h27, d46.views
UNIT = "F2D_CustomObstacles"
H28 = d46.H28
ROUND_DIRS = {"round1": H28, "round2": H28 / "round2"}
EXACT, R37_TOL, READ_TOL = 1e-12, 1e-6, 1e-9
CAPTION_KEY = "H25_caption_cluster"


def credits(jaccards, budget: int = views.AXIS_BUDGET) -> np.ndarray:
    """Each group's part of the rank-averaged best match: its Jaccard times the k at which it is the earliest group
    holding the best among the first k, over the budget. The parts add up to the rank-averaged score."""
    out = np.zeros(len(jaccards))
    holder = None
    for k in range(budget):
        if k < len(jaccards) and (holder is None or jaccards[k] > jaccards[holder]):
            holder = k
        if holder is not None:
            out[holder] += jaccards[holder] / budget
    return out


def minimum_count(share_of: dict[frozenset, float], pairs: list[str]) -> dict:
    """Smallest number of pairs whose joint removal puts the share's point at or below 0, over every subset."""
    for size in range(len(pairs) + 1):
        hits = [s for s in share_of if len(s) == size and share_of[s] <= 0]
        if hits:
            return {"k": size, "subsets": hits, "of": len([s for s in share_of if len(s) == size])}
    raise ValueError("no subset reaches 0; the full removal should")


def greedy_path(share_of: dict[frozenset, float], pairs: list[str]) -> list[dict]:
    """Remove, one at a time, the pair that lowers the share's point most (ties: first in sorted order)."""
    removed, path = frozenset(), []
    while share_of[removed] > 0:
        left = sorted(set(pairs) - removed)
        best = min(left, key=lambda p: share_of[removed | {p}])
        removed = removed | {best}
        path.append({"pair": best, "share": share_of[removed]})
    return path


def runs_with_names(path: Path) -> list[tuple[list[list[str]], list[str]]]:
    data = json.loads(path.read_text())
    if CAPTION_KEY in data:
        runs = [(run["axes"], run["names"]) for run in data[CAPTION_KEY]]
    else:
        runs = [([views.axis_members(a) for a in data["axes"]], [a["name"] for a in data["axes"]])]
    assert [a for a, _ in runs] == views.read_axes(path), f"names do not line up with the scorer's axes in {path}"
    assert all(len(a) == len(n) for a, n in runs), f"a group has no name in {path}"
    return runs


def run_groups(axes: list[list[str]], names: list[str], index: dict[str, int]) -> list[dict]:
    """The scorer's first distinct groups of one run, with their names and places in the file."""
    restricted = [frozenset(r for r in axis if r in index) for axis in axes]
    return [{"routes": group, "name": names[restricted.index(group)], "file_rank": restricted.index(group) + 1}
            for group in views.first_distinct(restricted)]


def describe_run(groups: list[dict], gap: frozenset, other_units: frozenset) -> dict:
    jac = [views.jaccard(g["routes"], gap) for g in groups]
    part = credits(jac)
    table = [{"rank": i + 1, "file_rank": g["file_rank"], "name": g["name"], "size": len(g["routes"]),
              "jaccard": jac[i], "credit": float(part[i]), "unit_failing": len(g["routes"] & gap),
              "other_units_failing": len(g["routes"] & other_units - gap),
              "other": len(g["routes"] - gap - other_units)} for i, g in enumerate(groups)]
    best = int(np.argmax(jac)) if jac else None
    lead = int(np.argmax(part)) if len(part) and part.max() > 0 else None
    return {"score": float(part.sum()), "best_jaccard": max(jac, default=0.0),
            "groups": [row for row in table if row["credit"] > 0],
            "best_match": table[best] if best is not None else None,
            "lead_group": table[lead] if lead is not None else None,
            "lead_routes": sorted(groups[lead]["routes"]) if lead is not None else []}


def middle_runs(stacked_point: np.ndarray) -> list[int]:
    """(runs, units) point scores -> the run(s) D46's median_run_unit_scores averages at the point."""
    order = np.argsort(stacked_point.mean(axis=1), kind="stable")
    n = len(order)
    return sorted({int(order[(n - 1) // 2]), int(order[n // 2])})


def q1_groups(model, rows: dict, units: list[str]) -> dict:
    """Question 1 at the point: credits of every group on the unit, the middle runs and the share's two splits."""
    index = {r: i for i, r in enumerate(model.ids)}
    gap = model.failing_slice(UNIT)
    others = frozenset().union(*(model.failing_slice(u) for u in units if u != UNIT))
    ones, u = np.ones((1, len(model.ids))), units.index(UNIT)
    out, point = {}, {}
    for row, path in (("caption", rows["caption"]["h28"]), ("B3_behaviour", rows["B3_behaviour"]["h28"])):
        stacked = d46.unit_scores(model, ones, path, units)[:, :, 0]
        runs = [describe_run(run_groups(axes, names, index), gap, others) for axes, names in runs_with_names(path)]
        worst = max(abs(r["score"] - s) for r, s in zip(runs, stacked[:, u]))
        assert worst < EXACT, f"credits do not add up to the scorer's {row} score: {worst}"
        out[row], point[row] = runs, stacked
    middle = middle_runs(point["caption"])
    caption_on_unit = float(np.mean([out["caption"][i]["score"] for i in middle]))
    b3 = out["B3_behaviour"][0]
    share = (caption_on_unit - b3["score"]) / len(units)
    split = [{"row": "caption", "run": i, "rank": g["rank"], "name": g["name"],
              "part": g["credit"] / len(middle) / len(units)} for i in middle for g in out["caption"][i]["groups"]]
    split += [{"row": "B3_behaviour", "run": 0, "rank": g["rank"], "name": g["name"], "part": -g["credit"] / len(units)}
              for g in b3["groups"]]
    assert abs(sum(s["part"] for s in split) - share) < EXACT, "the group split does not add up to the share"
    match = (np.mean([out["caption"][i]["best_jaccard"] for i in middle]) - b3["best_jaccard"]) / len(units)
    lead_halves = [out["caption"][i]["lead_group"]["credit"] >= out["caption"][i]["score"] / 2 for i in middle]
    return {"caption_runs": out["caption"], "B3_behaviour": b3, "middle_runs": middle, "caption_on_unit": caption_on_unit,
            "share": share, "split_by_group": split, "match_part": float(match), "order_part": float(share - match),
            "share_word": None if share <= 0 else ("from a better match" if match >= share - match else "from an earlier match"),
            "T1_one_caption_group_per_run": all(lead_halves)}


def drop_pairs(model, pairs) -> object:
    return type(model)(model.name, [r for r in model.routes if views.pair_key(r) not in set(pairs)])


def restriction_changes_groups(rows: dict, model, removed: set[str]) -> list[dict]:
    """The runs whose first distinct groups change, when the routes leave the pool, other than by losing those routes:
    a group made a copy of an earlier one is dropped and, past ten, a later one enters. Only then can a rebuilt pool
    differ from the same routes at weight 0. Empty when nothing changes."""
    index = set(model.ids)
    changes = []
    for row, paths in rows.items():
        for i, (run, names) in enumerate(runs_with_names(paths["h28"])):
            kept = [frozenset(r for r in axis if r in index) for axis in run]
            shrunk = [a - removed for a in kept]
            fixed = [kept.index(a) for a in views.first_distinct(kept)]
            rebuilt = [shrunk.index(a) for a in views.first_distinct(shrunk)]
            if [shrunk[j] for j in fixed] != [shrunk[j] for j in rebuilt]:
                changes.append({"row": row, "run": i, "groups_kept": len(fixed), "groups_when_rebuilt": len(rebuilt),
                                "dropped": [names[j] for j in fixed if j not in rebuilt],
                                "entered": [names[j] for j in rebuilt if j not in fixed]})
    return changes


def zero_weight_draws(model, pair: str):
    """The rebuilt pool's own 2,000 draws (seed 0 over the pairs that remain), put on the full pool's routes with the
    pair at weight 0 in every draw, so groups stay exactly as on the named pool."""
    sub = drop_pairs(model, [pair])
    rebuilt = h27.build_pool({"h28": sub}, h27.DRAWS, 0)
    column = {r["id"]: i for i, r in enumerate(sub.routes)}
    weights = np.zeros((rebuilt.weights["h28"].shape[0], len(model.ids)))
    for j, route in enumerate(model.ids):
        if route in column:
            weights[:, j] = rebuilt.weights["h28"][:, column[route]]
    return sub, rebuilt, views.Pool({"h28": model}, {"h28": weights}, rebuilt.n_pairs)


def q2_pairs(model, rows: dict, units: list[str], stored_lead: float) -> dict:
    """Question 2: every subset of the unit's pairs at weight 0 at the point; single pairs also with intervals."""
    gap = model.failing_slice(UNIT)
    pair_of = [views.pair_key(r) for r in model.routes]
    pairs = sorted({p for p, r in zip(pair_of, model.routes) if r["id"] in gap})
    subsets = [frozenset(c) for size in range(len(pairs) + 1) for c in combinations(pairs, size)]
    weights = np.array([[0.0 if p in s else 1.0 for p in pair_of] for s in subsets])
    pool = views.Pool({"h28": model}, {"h28": weights}, len(set(pair_of)))
    caption = d46.median_run_unit_scores(d46.unit_scores(model, weights, rows["caption"]["h28"], units))
    behaviour = d46.unit_scores(model, weights, rows["B3_behaviour"]["h28"], units)[0]
    per_unit = (caption - behaviour) / len(units)
    scored = {n: views.pooled_row(pool, p, {"h28": units})["rank_averaged"] for n, p in rows.items()}
    lead = per_unit.sum(axis=0)
    worst = float(np.abs(lead - (scored["caption"] - scored["B3_behaviour"])).max())
    assert worst < EXACT, f"subset leads do not match the scorer: {worst}"
    share_of = dict(zip(subsets, per_unit[units.index(UNIT)].tolist()))
    lead_of = dict(zip(subsets, lead.tolist()))
    base_share, base_lead = share_of[frozenset()], lead_of[frozenset()]
    assert abs(base_lead - stored_lead) < EXACT, f"lead with nothing removed is not read-*.json's: {base_lead - stored_lead}"
    singles, checks = {}, []
    for p in pairs:
        sub, rebuilt, draws = zero_weight_draws(model, p)
        full = d46.lead(model, rows, units, draws)
        share = d46.shares(model, draws, rows, units)["by_unit"][UNIT]
        checks += [abs(full["delta"] - lead_of[frozenset([p])]), abs(share["point"] - share_of[frozenset([p])])]
        other = {"lead": d46.lead(sub, rows, units, rebuilt), "share": d46.shares(sub, rebuilt, rows, units)["by_unit"][UNIT]}
        gap_to_rebuilt = max(abs(other["lead"]["delta"] - full["delta"]), abs(other["share"]["point"] - share["point"]))
        removed = {r["id"] for r in model.routes if views.pair_key(r) == p}
        groups_changed = restriction_changes_groups(rows, model, removed)
        assert gap_to_rebuilt < EXACT or groups_changed, f"{p}: rebuilt pool differs with no group changed"
        singles[p] = {"unit_failing": sorted(r["id"] for r in model.routes if r["id"] in gap and views.pair_key(r) == p),
                      "routes_left": len(sub.ids), "share": share, "share_change": share["point"] - base_share,
                      "lead": full, "lead_change": full["delta"] - base_lead,
                      "rebuilt_pool": {**other, "groups_change_when_rebuilt": groups_changed,
                                       "point_difference_from_weight_0": gap_to_rebuilt}}
    assert max(checks) < EXACT, f"weight 0 at the point and over draws disagree: {max(checks)}"
    found = minimum_count(share_of, pairs)
    by_size = {size: sum(1 for s in share_of if len(s) == size and share_of[s] <= 0) for size in range(len(pairs) + 1)}
    k = found["k"]
    band = "one or two pairs" if k <= 2 else ("spread over the unit's pairs" if k >= -(-len(pairs) // 2) else "a few pairs")
    share_change = {p: c["share_change"] for p, c in singles.items()}
    lead_change = {p: c["lead_change"] for p, c in singles.items()}
    return {"pairs": pairs, "share_point": base_share, "lead_point": base_lead, "without_pair": singles,
            "share_largest_drop": min(share_change, key=share_change.get),
            "share_largest_lift": max(share_change, key=share_change.get),
            "lead_largest_drop": min(lead_change, key=lead_change.get),
            "lead_largest_lift": max(lead_change, key=lead_change.get),
            "minimum_count": k, "minimum_count_word": band, "subsets_of_that_size": found["of"],
            "subsets_reaching_0": [sorted(s) for s in found["subsets"]],
            "lead_range_at_minimum": [min(lead_of[s] for s in found["subsets"]), max(lead_of[s] for s in found["subsets"])],
            "subsets_reaching_0_by_size": by_size, "greedy_path": greedy_path(share_of, pairs),
            "largest_check_difference": max(checks + [worst])}


def flipped_file(path: Path, folder: Path) -> Path:
    """r37's reverse tie order, written in the stored format with the group names carried along."""
    runs = json.loads(path.read_text())[CAPTION_KEY]
    out = []
    for run, axes in zip(runs, r37.flip_ties(path)):
        name_of = {tuple(a): n for a, n in zip(run["axes"], run["names"])}
        assert len(name_of) == len(run["axes"]), "two groups with the same routes"
        out.append({"run": run["run"], "names": [name_of[tuple(a)] for a in axes], "axes": axes})
    target = folder / path.name
    target.write_text(json.dumps({CAPTION_KEY: out}))
    return target


def q3_ties(model, rows: dict, units: list[str], folder: Path, locked: dict) -> dict:
    flipped = {**rows, "caption": {"h28": flipped_file(rows["caption"]["h28"], folder)}}
    draws = h27.build_pool({"h28": model}, h27.DRAWS, 0)
    share = d46.shares(model, draws, flipped, units)["by_unit"][UNIT]
    groups = q1_groups(model, flipped, units)
    moved = []
    for i, (before, after) in enumerate(zip(locked["caption_runs"], groups["caption_runs"])):
        a, b = before["lead_group"], after["lead_group"]
        moved.append({"run": i, "before": a and (a["name"], a["rank"]), "after": b and (b["name"], b["rank"]),
                      "changed": (a and (a["name"], a["rank"])) != (b and (b["name"], b["rank"]))})
    return {"share": share, "share_change": share["point"] - locked["share"], "lead": d46.lead(model, flipped, units, draws),
            "middle_runs": groups["middle_runs"], "lead_group_by_run": moved}


def without_units(model, rows: dict, units: list[str]) -> dict:
    draws = h27.build_pool({"h28": model}, h27.DRAWS, 0)
    return {u: d46.lead(model, rows, [v for v in units if v != u], draws) for u in units}


def one_round(model, pool: dict, round_name: str, units: list[str], folder: Path) -> dict:
    rows = {"caption": {"h28": ROUND_DIRS[round_name] / f"axes-{pool['stem']}.json"},
            "B3_behaviour": {"h28": pool["axes"] / "b3_behaviour.json"}}
    stored = json.loads((ROUND_DIRS[round_name] / f"read-{pool['stem']}.json").read_text())
    draws = h27.build_pool({"h28": model}, h27.DRAWS, 0)
    q1 = q1_groups(model, rows, units)
    share = d46.shares(model, draws, rows, units)["by_unit"][UNIT]
    assert abs(share["point"] - q1["share"]) < EXACT, "Question 1's share is not the scorer's"
    lead = d46.lead(model, rows, units, draws)
    without = without_units(model, rows, units)
    stored_lead = stored["caption_minus"]["B3_behaviour"]
    diffs = [abs(a - b) for a, b in zip([lead["delta"], *lead["interval"]], [stored_lead["delta"], *stored_lead["interval"]])]
    for unit, cell in stored["without_unit"].items():
        diffs += [abs(a - b) for a, b in zip([without[unit]["delta"], *without[unit]["interval"]], [cell["delta"], *cell["interval"]])]
    assert max(diffs) < READ_TOL, f"{pool['stem']} {round_name} does not reproduce read-*.json: {max(diffs)}"
    q2 = q2_pairs(model, rows, units, stored_lead["delta"])
    assert abs(q2["share_point"] - share["point"]) < EXACT, "the share with nothing removed is not the scorer's"
    return {"lead": lead, "without_unit": without,
            "carrier": d46.carrier(lead["delta"], {u: w["delta"] for u, w in without.items()}),
            "share": share, "q1": q1, "q2": q2,
            "q3": q3_ties(model, rows, units, folder, q1), "read_largest_difference": max(diffs)}


def same_groups(r1: dict, r2: dict) -> dict:
    """R2: median Jaccard between the lead groups of every round 1 run and every round 2 run."""
    sets = {name: [frozenset(run["lead_routes"]) for run in r["q1"]["caption_runs"]] for name, r in (("1", r1), ("2", r2))}
    values = [views.jaccard(a, b) for a in sets["1"] for b in sets["2"]]
    return {"median_jaccard": float(np.median(values)), "pairs": len(values), "min": min(values), "max": max(values),
            "holds": bool(np.median(values) >= 0.5)}


def gate_d46(results: dict) -> float:
    stored = json.loads((REPO / "results/h21/d46-h28-seeds-units/results.json").read_text())["q3_units"]
    diffs = []
    for name, pool in results.items():
        mine, theirs = pool["round1"], stored[name]["shares"]["by_unit"][UNIT]
        diffs += [abs(a - b) for a, b in zip([mine["share"]["point"], *mine["share"]["interval"]],
                                             [theirs["point"], *theirs["interval"]])]
        diffs.append(abs(mine["q1"]["caption_on_unit"] - theirs["caption_on_unit"]))
        diffs.append(abs(mine["q1"]["B3_behaviour"]["score"] - theirs["B3_behaviour_on_unit"]))
    assert max(diffs) < EXACT, f"D46's CustomObstacles share is not reproduced: {max(diffs)}"
    return max(diffs)


def gate_g3(results: dict) -> dict:
    """G3 as written: each single-pair removal gives the same points at weight 0 as on the rebuilt pool within 1e-12.
    Pairs that miss it are listed with the groups the scorer's first-distinct rule drops on the rebuilt pool."""
    held, missed = [], []
    for name, pool in results.items():
        for round_name in ROUND_DIRS:
            for pair, cell in pool[round_name]["q2"]["without_pair"].items():
                rebuilt = cell["rebuilt_pool"]
                difference = rebuilt["point_difference_from_weight_0"]
                if difference < EXACT:
                    held.append(difference)
                else:
                    missed.append({"pool": name, "round": round_name, "pair": pair, "point_difference": difference,
                                   "groups_change_when_rebuilt": rebuilt["groups_change_when_rebuilt"]})
    return {"holds_as_written": not missed, "pairs_held": len(held), "largest_difference_held": max(held, default=0.0),
            "missed": missed}


def gate_r37(results: dict) -> float:
    stored = json.loads((REPO / "results/h21/code-audit-20261224-r37/score.json").read_text())["h27"]
    diffs = []
    for name, pool in results.items():
        mine, theirs = pool["round1"]["q3"]["lead"], stored[d46.POOLS[name]["stem"]]["r1_ties_reversed"]
        diffs += [abs(a - b) for a, b in zip([mine["delta"], *mine["interval"]], [theirs["delta"], *theirs["interval"]])]
    assert max(diffs) < R37_TOL, f"reverse-tie leads do not match r37: {max(diffs)}"
    return max(diffs)


def main() -> None:
    start = time.time()
    results = {}
    with tempfile.TemporaryDirectory() as tmp:
        for name, pool in d46.POOLS.items():
            model = d46.load(pool)
            units = json.loads((H28 / f"read-{pool['stem']}.json").read_text())["primary_units"]
            results[name] = {}
            for round_name in ROUND_DIRS:
                folder = Path(tmp) / name / round_name
                folder.mkdir(parents=True)
                results[name][round_name] = one_round(model, pool, round_name, units, folder)
            r1, r2 = results[name]["round1"], results[name]["round2"]
            results[name]["statements"] = {"R1_customobstacles_carries_round2": r2["carrier"] == UNIT,
                                           "R2_same_groups_do_the_work": same_groups(r1, r2)}
    gate = {"G1_d46_share": gate_d46(results), "G4_r37_reverse_ties": gate_r37(results),
            "G3_weight_0_against_rebuilt_pools": gate_g3(results),
            "G2_G5": "asserted inline (credits against the scorer, subsets, read-*.json leads and leads without each unit)"}
    out = {"protocol": "docs/research/experiments/d47-customobstacles-share/protocol.md", "protocol_commit": "0e5bb005",
           "label": "post hoc, descriptive; cannot change H28's locked not_shown", "unit": UNIT, "draws": h27.DRAWS,
           "seed": 0, "gate": gate, "pools": results, "seconds": round(time.time() - start, 1)}
    (HERE / "results.json").write_text(json.dumps(out, indent=1, default=float) + "\n")
    print(json.dumps({"gate": gate, "seconds": out["seconds"],
                      "statements": {n: p["statements"] for n, p in results.items()}}, indent=1, default=float))


if __name__ == "__main__":
    main()
