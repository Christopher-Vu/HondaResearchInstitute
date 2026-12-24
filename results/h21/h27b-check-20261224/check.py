"""Independent, post hoc check of the H27b read. Written from the prose definitions (h27, h27b, d27-repro protocols).

    /opt/miniconda3/bin/python results/h21/h27b-check-20261224/check.py

Imports no scorer of this repo: not run.py, read.py, score_views.py, chance.py or the seed-pairs code.
"""
from __future__ import annotations

import json
import re
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
from itertools import product
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
DATA = REPO / "results/savio/f2d-h27"
SEED = 20261224
PERMS = 2000
DRAWS = 2000
WORKERS = 4
BUDGET = 10
GRID = (1, 2, 3, 5, 8, 12, 16, 24, 32, 48, 64, 96, 128)
WALL = "F2D_Wall"
U4 = ("F2D_BadParking", "F2D_CustomObstacles", "F2D_FullyBlocked", "F2D_PedestriansOnRoad")
HIGH, LOW = 1.7, 1.2
ROWS = {"m23": "m23", "m40": "m40", "j09": "j09", "query-mean": "query-mean", "img-mean-allseq": "img-mean-allseq",
        "B3_infraction": "b3_infraction", "B3_behaviour": "b3_behaviour"}
# pool: (seeds, results folder, axes folder of the refit, stored read)
H27 = REPO / "results/h27"
POOLS = {"30+31": ((30, 31), "res-s30-31", DATA / "axes-s30-31", DATA / "read-s30-31.json"),
         "27+28": ((27, 28), "res", H27 / "axes", H27 / "read.json"),
         "27,28,30,31": ((27, 28, 30, 31), "res-s27-28-30-31", DATA / "axes-s27-28-30-31",
                         DATA / "read-s27-28-30-31.json"),
         "27-31": ((27, 28, 29, 30, 31), "res-s27-31all", DATA / "axes-s27-31all", DATA / "read-s27-31all.json"),
         "27+31": ((27, 31), "res-s27-31a40", DATA / "axes-s27-31a40", DATA / "read-s27-31a40.json"),
         "28+30": ((28, 30), "res-s28-30a5k", DATA / "axes-s28-30a5k", DATA / "read-s28-30a5k.json")}
# axes fit on another pool, scored on this one
FIXED = {"27+28": {"five seeds": DATA / "axes-s27-31all", "four seeds, no 29": DATA / "axes-s27-28-30-31",
                   "27 to 29": H27 / "axes3"},
         "30+31": {"five seeds": DATA / "axes-s27-31all", "four seeds, no 29": DATA / "axes-s27-28-30-31"}}


# ---------- data ----------
def load(folder: str, seeds: tuple[int, ...]) -> tuple[list[dict], list[dict]]:
    """Scored routes (manifest entry plus `failed`) and lost routes."""
    failed = {r["id"]: not r["success"]
              for r in map(json.loads, (DATA / folder / "routes.jsonl").read_text().splitlines())}
    entries = [e for e in json.loads((DATA / folder / "manifest.json").read_text()) if e["seed"] in seeds]
    for e in entries:
        e["slice"] = e["role"] == "pilot_slice"
        (e["type"],) = e["practice_gaps"] if e["slice"] else e["neighbourhood_of"]
        e["pair"] = re.sub(r"-s\d+$", "", e["pair"])
    return [e | {"failed": failed[e["id"]]} for e in entries if e["id"] in failed], \
        [e for e in entries if e["id"] not in failed]


def counts(routes: list[dict]) -> dict[str, tuple[int, int, int, int]]:
    """type -> failing slice, slice, failing twin, twin."""
    c = Counter()
    for r in routes:
        c[r["type"], r["slice"], "n"] += 1
        c[r["type"], r["slice"], "f"] += r["failed"]
    return {t: (c[t, True, "f"], c[t, True, "n"], c[t, False, "f"], c[t, False, "n"])
            for t in sorted({r["type"] for r in routes})}


def admitted(c: tuple[int, int, int, int]) -> bool:
    fs, ns, ft, nt = c
    return fs >= 5 and nt > 0 and fs * nt * 2 >= 3 * ft * ns


def primary(routes: list[dict]) -> list[str]:
    return [t for t, c in counts(routes).items() if admitted(c) and t != WALL]


# ---------- scores ----------
def groups(path: Path, ids: set[str]) -> list[frozenset]:
    """First ten distinct groups, cut to the pool's routes."""
    out: list[frozenset] = []
    for axis in json.loads(path.read_text())["axes"]:
        g = frozenset(axis["rollouts"]) & ids
        if g not in out:
            out.append(g)
    return out[:BUDGET]


def unit_scores(axes: list[frozenset], routes: list[dict], units, weights: np.ndarray) -> np.ndarray:
    """(units, draws): mean over k = 1..10 of the best weighted Jaccard among the first k groups."""
    unit_rows = []
    for u in units:
        gap = np.array([r["type"] == u and r["slice"] and r["failed"] for r in routes])
        best, total = np.zeros(len(weights)), np.zeros(len(weights))
        for k in range(BUDGET):
            if k < len(axes):
                a = np.array([r["id"] in axes[k] for r in routes])
                union = weights[:, a | gap].sum(1)
                best = np.maximum(best, np.divide(weights[:, a & gap].sum(1), union, out=np.zeros(len(weights)),
                                                  where=union > 0))
            total += best
        unit_rows.append(total / BUDGET)
    return np.array(unit_rows)


# ---------- random floor ----------
def sizes_for(n: int) -> list[int]:
    return sorted(s for s in {*GRID, n // BUDGET} if s and BUDGET * s <= n)


def floor_table(unit_of: np.ndarray, n_units: int, weights: np.ndarray, rng, perms: int = PERMS,
                sizes: list[int] | None = None) -> dict[int, np.ndarray]:
    """size -> per-unit mean score of ten disjoint random groups of failing routes (weight 0 routes are absent)."""
    here = weights > 0
    unit_of, w = unit_of[here], weights[here].astype(np.float32)
    order = np.argsort(rng.random((perms, w.size), dtype=np.float32), axis=1)
    w_o, u_o = w[order], unit_of[order]
    gap_total = np.array([w[unit_of == u].sum() for u in range(n_units)])
    out = {}
    for s in sizes or sizes_for(w.size):
        block_w = w_o[:, :BUDGET * s].reshape(perms, BUDGET, s)
        block_u = u_o[:, :BUDGET * s].reshape(perms, BUDGET, s)
        size_w = block_w.sum(2)
        cell = np.zeros(n_units)
        for u in range(n_units):
            if gap_total[u] > 0:
                inter = (block_w * (block_u == u)).sum(2)
                cell[u] = np.maximum.accumulate(inter / (size_w + gap_total[u] - inter), axis=1).mean()
        out[s] = cell
    return out


def best_size(table: dict[int, np.ndarray], pick) -> tuple[int, float]:
    means = {s: float(v[pick].mean()) for s, v in table.items()}
    s = max(means, key=means.get)
    return s, means[s]


def failing_units(routes: list[dict], units) -> np.ndarray:
    """For each failing route, the index of the unit whose failing slice holds it, else -1."""
    position = {u: i for i, u in enumerate(units)}
    return np.array([position.get(r["type"], -1) if r["slice"] else -1 for r in routes if r["failed"]])


# ---------- bootstrap ----------
def pair_counts(seed: int = SEED) -> tuple[list[str], np.ndarray]:
    pairs = sorted({e["pair"] for e in load("res-s27-31all", (27, 28, 29, 30, 31))[0]})
    draws = np.random.default_rng(seed).multinomial(len(pairs), np.full(len(pairs), 1 / len(pairs)), size=DRAWS)
    return pairs, np.vstack([np.ones(len(pairs), int), draws])


def floor_chunk(args) -> np.ndarray:
    unit_of, n_units, weights, picks, first = args
    out = []
    for i, w in enumerate(weights):
        table = floor_table(unit_of, n_units, w, np.random.default_rng([SEED, first + i]))
        out.append([best_size(table, p)[1] for p in picks])
    return np.array(out)


def summary(x: np.ndarray) -> dict:
    return {"point": float(x[0]), "median": float(np.median(x[1:])),
            "interval": [float(v) for v in np.percentile(x[1:], (2.5, 97.5))],
            "share_of_draws_below_point": float((x[1:] < x[0]).mean())}


def bootstrap_pool(name: str, executor, seed: int = SEED) -> tuple[dict, dict]:
    seeds, folder, axes, _ = POOLS[name]
    routes, _ = load(folder, seeds)
    prim = primary(routes)
    units = sorted({*prim, *U4})
    pick = {"primary": [units.index(u) for u in prim], "U4": [units.index(u) for u in U4]}
    pairs, draws = pair_counts(seed)
    w = draws[:, [pairs.index(r["pair"]) for r in routes]]
    unit_of, failing_w = failing_units(routes, units), w[:, [r["failed"] for r in routes]]
    step = 125
    jobs = [(unit_of, len(units), failing_w[i:i + step], list(pick.values()), i) for i in range(0, len(w), step)]
    floors = np.concatenate(list(executor.map(floor_chunk, jobs)))
    ids = {r["id"] for r in routes}
    out, raw = {"units": prim}, {}
    for source, folder_axes in {"refit": axes, **FIXED.get(name, {})}.items():
        for row in ("m23", "m40", "B3_infraction", "B3_behaviour"):
            per_unit = unit_scores(groups(folder_axes / f"{ROWS[row]}.json", ids), routes, units, w)
            for j, (unit_set, p) in enumerate(pick.items()):
                score = per_unit[p].mean(0)
                raw[source, row, unit_set] = score / floors[:, j]
                out[f"{source} | {row} | {unit_set}"] = summary(score / floors[:, j]) | {
                    "score": float(score[0]), "score_median": float(np.median(score[1:]))}
    base = unit_scores(groups(axes / "b3_behaviour.json", ids), routes, units, w)[pick["primary"]].mean(0)
    out["score minus B3_behaviour"] = {
        row: summary(unit_scores(groups(axes / f"{stem}.json", ids), routes, units, w)[pick["primary"]].mean(0) - base)
        for row, stem in ROWS.items() if row != "B3_behaviour"}
    for j, unit_set in enumerate(pick):
        out[f"floor | {unit_set}"] = summary(floors[:, j])
    return out, raw


# ---------- lost routes ----------
@lru_cache(None)
def one_unit_floor(n: int, s: int, g: int) -> float:
    """Expected null-2 score of one unit with g of n failing routes, groups of size s."""
    rng = np.random.default_rng([SEED, n, s, g])
    block = np.argsort(rng.random((5 * PERMS, n)), axis=1)[:, :g] // s
    inter = np.stack([(block == k).sum(1) for k in range(BUDGET)], axis=1)
    return float(np.maximum.accumulate(inter / (s + g - inter), axis=1).mean())


def lost_pattern_ratio(routes, lost, axes, extra: dict[tuple[str, bool], int], placed: bool, idle: int = 0) -> tuple:
    """R and units if extra[type, is_slice] of the lost routes failed and the rest passed, stored groups held fixed.
    idle: failing lost routes of types that cannot become units; they only enlarge the floor's pool.
    placed: every failing lost slice route sits in whichever group helps its unit most (an upper bound)."""
    base, lost_n = counts(routes), Counter((r["type"], r["slice"]) for r in lost)
    now = {t: (fs + extra.get((t, True), 0), ns + lost_n[t, True], ft + extra.get((t, False), 0), nt + lost_n[t, False])
           for t, (fs, ns, ft, nt) in base.items()}
    units = [t for t, c in now.items() if admitted(c) and t != WALL]
    n = sum(r["failed"] for r in routes) + sum(extra.values()) + idle
    scores = []
    for u in units:
        gap = {r["id"] for r in routes if r["type"] == u and r["slice"] and r["failed"]}
        more, best, total = extra.get((u, True), 0), 0.0, 0.0
        for k in range(BUDGET):
            if k < len(axes):
                inter = len(axes[k] & gap) + (more if placed else 0)
                best = max(best, inter / (len(axes[k] | gap) + more))
            total += best
        scores.append(total / BUDGET)
    floor = max(np.mean([one_unit_floor(n, s, now[u][0]) for u in units]) for s in sizes_for(n))
    return float(np.mean(scores) / floor), units, n


def lost_routes(name: str) -> dict:
    seeds, folder, axes_dir, _ = POOLS[name]
    routes, lost = load(folder, seeds)
    axes = groups(axes_dir / "m23.json", {r["id"] for r in routes})
    n = Counter((r["type"], r["slice"]) for r in lost)
    every = dict(n)
    out = {"as_scored": lost_pattern_ratio(routes, [], axes, {}, False),
           "all_passed": lost_pattern_ratio(routes, lost, axes, {}, False),
           "all_failed_in_no_group": lost_pattern_ratio(routes, lost, axes, every, False),
           "all_failed_in_the_best_group": lost_pattern_ratio(routes, lost, axes, every, True)}
    # Only types that are, or can become, units change the score; the rest only add failing routes to the floor's pool.
    base = counts(routes)
    can = [t for t in base if t != WALL and any(
        admitted((base[t][0] + a, base[t][1] + n[t, True], base[t][2] + b, base[t][3] + n[t, False]))
        for a in range(n[t, True] + 1) for b in range(n[t, False] + 1))]
    keys = [k for k in n if k[0] in can]
    idle = sum(v for k, v in n.items() if k[0] not in can)
    results = []
    for combo in product(*(range(n[k] + 1) for k in keys)):
        for more in range(idle + 1):
            extra = dict(zip(keys, combo))
            for placed in (False, True):
                r, units, _ = lost_pattern_ratio(routes, lost, axes, extra, placed, more)
                results.append((r, units, {f"{t} {'slice' if s else 'twin'}": v for (t, s), v in extra.items() if v}
                                | {"other types": more}, "in the best group" if placed else "in no group"))
    out["patterns"] = len(results)
    out["lowest"], out["highest"] = min(results, key=lambda x: x[0]), max(results, key=lambda x: x[0])
    out["patterns_below_high"] = sum(r[0] < HIGH for r in results)
    out["types_that_can_be_units"] = can
    rng, chance = np.random.default_rng([SEED, 11]), {}
    rate = {(t, s): (c[0] / c[1] if s else c[2] / c[3]) for t, c in base.items() for s in (True, False)}
    drawn = [{k: int(rng.binomial(v, rate[k])) for k, v in n.items()} for _ in range(5000)]
    for placed in (False, True):
        r = np.array([lost_pattern_ratio(routes, lost, axes, e, placed)[0] for e in drawn])
        chance["in the best group" if placed else "in no group"] = {
            "median": float(np.median(r)), "2.5 to 97.5": [float(v) for v in np.percentile(r, (2.5, 97.5))],
            "share_below_high": float((r < HIGH).mean())}
    out["lost_routes_fail_at_their_types_rate"] = chance
    return out


def loss_spread(name: str) -> dict:
    seeds, folder, *_ = POOLS[name]
    routes, lost = load(folder, seeds)
    planned = Counter(r["type"] for r in routes + lost)
    got = Counter(r["type"] for r in lost)
    types = sorted(planned)
    total = sum(planned.values())
    expected = np.array([planned[t] * len(lost) / total for t in types])
    chi = lambda x: ((x - expected) ** 2 / expected).sum(-1)
    fake = np.random.default_rng(SEED).multivariate_hypergeometric([planned[t] for t in types], len(lost), size=20000)
    observed = chi(np.array([got[t] for t in types]))
    return {"by_type_slice_twin": {t: [sum(r["type"] == t and r["slice"] for r in lost),
                                       sum(r["type"] == t and not r["slice"] for r in lost), planned[t]] for t in types},
            "by_seed": dict(Counter(r["seed"] for r in lost)), "slice": sum(r["slice"] for r in lost),
            "even_loss_p": float((chi(fake) >= observed - 1e-9).mean())}


# ---------- point checks ----------
def point_checks(name: str) -> dict:
    seeds, folder, axes_dir, read_path = POOLS[name]
    routes, _ = load(folder, seeds)
    read = json.loads(read_path.read_text())
    units, ids = primary(routes), {r["id"] for r in routes}
    failing = {r["id"] for r in routes if r["failed"]}
    unit_of, one = failing_units(routes, units), np.ones((1, len(routes)))
    every = list(range(len(units)))
    tables = [floor_table(unit_of, len(units), np.ones(len(unit_of)), np.random.default_rng([SEED, 99, i]))
              for i in range(20)]
    floors = [best_size(t, every) for t in tables]
    floor = floors[0][1]
    out = {"scored": len(routes), "failing": len(failing), "units": units, "counts": counts(routes),
           "same_as_stored": {"routes": len(routes) == read["routes"], "failing": len(failing) == read["failing"],
                              "units": units == read["primary_units"]},
           "floor": floor, "best_size": floors[0][0], "floor_stored": read["floor"]["best_size_mean"],
           "floor_20_streams": [min(f[1] for f in floors), max(f[1] for f in floors)], "rows": {}}
    for row, stem in ROWS.items():
        axes = groups(axes_dir / f"{stem}.json", ids)
        per_unit = unit_scores(axes, routes, units, one)[:, 0]
        without = {}
        for i, u in enumerate(units):
            rest = [j for j in every if j != i]
            without[u] = float(per_unit[rest].mean() / best_size(tables[0], rest)[1])
        out["rows"][row] = {
            "score": float(per_unit.mean()), "stored_score": read["scores"]["rows"][row]["rank_averaged"],
            "ratio": float(per_unit.mean() / floor), "stored_ratio": read["ratios"][row],
            "per_unit": dict(zip(units, map(float, per_unit))),
            "per_unit_floor": dict(zip(units, map(float, tables[0][floors[0][0]]))),
            "ratio_without_unit": without, "passing_routes_in_groups": len(set().union(*axes) - failing)}
    return out


def other_floors() -> dict:
    """R on 30 + 31 under other random floors, to see which could change `high`."""
    seeds, folder, axes_dir, _ = POOLS["30+31"]
    routes, _ = load(folder, seeds)
    units = primary(routes)
    unit_of, n = failing_units(routes, units), sum(r["failed"] for r in routes)
    axes = groups(axes_dir / "m23.json", {r["id"] for r in routes})
    score = unit_scores(axes, routes, units, np.ones((1, len(routes)))).mean()
    rng = np.random.default_rng([SEED, 7])
    fine = floor_table(unit_of, len(units), np.ones(n), rng, 10000, list(range(1, n // BUDGET + 1)))

    def overlapping(sizes) -> np.ndarray:
        """Ten independent random groups of the given sizes, overlaps allowed: score of each of 2,000 draws."""
        best, total = np.zeros((PERMS, len(units))), 0
        for s in sizes:
            member = np.argsort(np.argsort(rng.random((PERMS, n)), axis=1), axis=1) < s
            inter = np.stack([member[:, unit_of == u].sum(1) for u in range(len(units))], axis=1)
            best = np.maximum(best, inter / (s + np.bincount(unit_of[unit_of >= 0]) - inter))
            total = total + best
        return (total / BUDGET).mean(1)

    same = {s: float(overlapping([s] * BUDGET).mean()) for s in range(5, n + 1, 5)}
    big = max(same, key=same.get)
    index = [r["id"] for r in routes if r["failed"]]
    unit_sets = [frozenset(index[i] for i in np.flatnonzero(unit_of == u)) for u in range(len(units))]
    shuffled = []
    for _ in range(PERMS):
        rename = dict(zip(index, rng.permutation(index)))
        best, total = np.zeros(len(units)), 0
        for a in axes:
            b = {rename[i] for i in a}
            best = np.maximum(best, [len(b & g) / len(b | g) for g in unit_sets])
            total = total + best
        shuffled.append((total / BUDGET).mean())
    shuffled = np.array(shuffled)
    floors = {"every size 1 to 12, 10,000 draws": best_size(fine, list(range(len(units))))[1],
              f"ten overlapping groups, best size ({big})": same[big],
              "m23's own group sizes and overlaps, routes shuffled": float(shuffled.mean())}
    return {"score": float(score), "group_sizes": [len(a) for a in axes],
            "floor_needed_to_leave_high": float(score / HIGH), "floor_needed_for_low": float(score / LOW),
            "floors": {k: {"floor": v, "R": float(score / v)} for k, v in floors.items()},
            "shuffled_at_or_above_m23": float((shuffled >= score).mean()),
            "shuffled_97.5": float(np.percentile(shuffled, 97.5))}


def why_floor_rises() -> dict:
    """Mean floor over 300 draws on 30 + 31: repeated routes weighted, then the same distinct routes at weight 1."""
    seeds, folder, *_ = POOLS["30+31"]
    routes, _ = load(folder, seeds)
    units = primary(routes)
    unit_of, every = failing_units(routes, units), list(range(len(units)))
    pairs, draws = pair_counts()
    w = draws[1:301, [pairs.index(r["pair"]) for r in routes if r["failed"]]]
    f = lambda x, i: best_size(floor_table(unit_of, len(units), x, np.random.default_rng([SEED, 5, i]), 500), every)[1]
    return {"full_pool": f(np.ones(len(unit_of)), 0),
            "distinct_failing_routes_mean": float((w > 0).sum(1).mean()),
            "weighted": float(np.mean([f(x, i) for i, x in enumerate(w)])),
            "same_routes_unweighted": float(np.mean([f((x > 0).astype(float), i) for i, x in enumerate(w)]))}


def main() -> None:
    routes, lost = load("res-s27-31all", (27, 28, 29, 30, 31))
    out = {"label": "post hoc audit; decides nothing",
           "per_seed": {s: {"scored": sum(r["seed"] == s for r in routes),
                            "failing": sum(r["failed"] for r in routes if r["seed"] == s),
                            "lost": sum(r["seed"] == s for r in lost)} for s in range(27, 32)},
           "points": {name: point_checks(name) for name in POOLS}, "other_floors": other_floors(),
           "why_floor_rises": why_floor_rises(),
           "loss_spread": {name: loss_spread(name) for name in ("30+31", "27+28")},
           "lost_30_31": lost_routes("30+31")}
    with ProcessPoolExecutor(WORKERS) as executor:
        boots = {name: bootstrap_pool(name, executor) for name in POOLS}
        repeats = [{name: bootstrap_pool(name, executor, SEED + i)[1] for name in ("30+31", "27+28")}
                   for i in range(1, 5)]
    out["bootstrap"] = {name: b[0] for name, b in boots.items()}
    diffs = {}
    for row in ("m23", "m40", "B3_infraction", "B3_behaviour"):
        for unit_set in ("primary", "U4"):
            a, b = boots["30+31"][1], boots["27+28"][1]
            for source in ("refit", "five seeds", "four seeds, no 29"):
                diffs[f"{source} | 30+31 minus 27+28 | {row} | {unit_set}"] = summary(
                    a[source, row, unit_set] - b[source, row, unit_set])
            for pool, raw in (("27+28", b), ("30+31", a)):
                for source in FIXED[pool]:
                    diffs[f"{pool} | {source} minus refit | {row} | {unit_set}"] = summary(
                        raw[source, row, unit_set] - raw["refit", row, unit_set])
    out["paired_differences"] = diffs
    out["refit m23 gap, 30+31 minus 27+28, four more draw seeds"] = {
        u: [summary(r["30+31"]["refit", "m23", u] - r["27+28"]["refit", "m23", u])["interval"] for r in repeats]
        for u in ("primary", "U4")}
    (HERE / "results.json").write_text(json.dumps(out, indent=1) + "\n")


if __name__ == "__main__":
    main()
