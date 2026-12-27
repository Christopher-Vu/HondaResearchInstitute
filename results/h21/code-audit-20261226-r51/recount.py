"""Code audit r51: an independent recount of D57, the size-matched relabelling null on H27's pools.

Written from docs/research/experiments/d57-h27-size-null/protocol.md (390d39b3) and docs/prereg-views.md. It imports no
code from D57, D56, D55 or D54. The loader, units rule, membership classes, within-seed shuffle, Jaccard scorer, pair
bootstrap and B1 random floor are its own. The committed scorer (results/h21/rescore-final/score_views.py) is imported
only to check the metric on the real rows and on the first draws of every row. Post hoc, descriptive; it cannot change
H27's locked no_conclusion.

    OMP_NUM_THREADS=2 PYTHONPATH=src nice -n 10 /opt/miniconda3/bin/python results/h21/code-audit-20261226-r51/recount.py --seed 51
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

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
H27 = REPO / "results/h27"
sys.path.insert(0, str(REPO / "results/h21/rescore-final"))
import score_views as locked  # noqa: E402  (the metric cross-check only)

POOLS = {
    "two_seed": {"res": H27, "axes": H27 / "axes", "read": H27 / "read.json", "seeds": (27, 28), "routes": 393,
                 "failing_by_seed": {27: 61, 28: 65},
                 "top10_floor": (REPO / "results/h21/top10-secondary/top10.json", ("h27", "floor", "top10"))},
    "three_seed": {"res": REPO / "results/savio/f2d-h27/res3", "axes": H27 / "axes3", "read": H27 / "read3.json",
                   "seeds": (27, 28, 29), "routes": 589, "failing_by_seed": {27: 61, 28: 65, 29: 62},
                   "top10_floor": (REPO / "results/h21/h27-three-seed-robust/results.json",
                                   ("B", "three_seed", "floor", "top10"))},
}
ROWS = {"m23": "m23", "m40": "m40", "j09": "j09", "B3_behaviour": "b3_behaviour", "B3_infraction": "b3_infraction",
        "query-mean": "query-mean", "img-mean-allseq": "img-mean-allseq"}
METRICS = ("rank_averaged", "top10")
BUDGET, MIN_FAILING, CEILING = 10, 5, "F2D_Wall"
FLOOR_SIZES = (1, 2, 3, 5, 8, 12, 16, 24, 32, 48, 64, 96, 128)
FLOOR_DRAWS, PAIR_DRAWS = 2000, 2000
QUANTILES = ("0.5", "2.5", "5", "25", "50", "75", "95", "97.5", "99.5")
EPS, TIE, TOL, BAND, ALPHA = 1e-12, 1e-9, 1e-4, 0.01, 0.025
CROSS_CHECK_DRAWS, OVERLAP_DRAWS, SE_RESAMPLES, BATCH = 200, 100, 1000, 500
SUFFIX = re.compile(r"-s\d+$")


class GateFailed(Exception):
    pass


def load_pool(res: Path) -> list[dict]:
    """Scored routes in manifest order (a routes.jsonl record with an outcome); seed from the manifest, pair unsuffixed."""
    outcomes = {}
    for line in (res / "routes.jsonl").read_text().splitlines():
        record = json.loads(line)
        if "success" in record:
            outcomes[record["id"]] = not record["success"]
    return [{**e, "failed": outcomes[e["id"]], "pair_key": SUFFIX.sub("", e["pair"])}
            for e in json.loads((res / "manifest.json").read_text()) if e["id"] in outcomes]


def admitted_units(routes: list[dict]) -> list[str]:
    """prereg-views: a type with at least 5 failing slice routes failing at least 1.5x as often as its base twins."""
    counts: dict[str, list[int]] = {}
    for r in routes:
        is_slice = r["role"] == "pilot_slice"
        for gap in r["practice_gaps"] if is_slice else r["neighbourhood_of"]:
            cell = counts.setdefault(gap, [0, 0, 0, 0])
            cell[0 if is_slice else 2] += r["failed"]
            cell[1 if is_slice else 3] += 1
    return sorted(g for g, (fs, ns, ft, nt) in counts.items() if fs >= MIN_FAILING and nt and 2 * fs * nt >= 3 * ft * ns)


def stored_runs(path: Path) -> list[list[list[str]]]:
    data = json.loads(path.read_text())
    data = data.get("directive", data)
    if "axes" not in data:
        return [run["axes"] for run in next(iter(data.values())).values()]
    return [[a["rollouts"] if "rollouts" in a else [e["episode_id"] for e in a["supporting_episodes"]]
             for a in data["axes"]]]


class Pool:
    def __init__(self, name: str):
        spec = POOLS[name]
        self.name, self.seeds = name, spec["seeds"]
        self.routes = load_pool(spec["res"])
        self.failing = [r["id"] for r in self.routes if r["failed"]]
        self.position = {r: i for i, r in enumerate(self.failing)}
        seed_of = {r["id"]: r["seed"] for r in self.routes}
        self.seed = np.array([seed_of[r] for r in self.failing])
        self.by_seed = {s: np.flatnonzero(self.seed == s) for s in self.seeds}
        self.units = [g for g in admitted_units(self.routes) if g != CEILING]
        self.unit_matrix = self.matrix([[r["id"] for r in self.routes if r["failed"] and r["role"] == "pilot_slice"
                                         and g in r["practice_gaps"]] for g in self.units])

    def matrix(self, groups: list[list[str]]) -> np.ndarray:
        out = np.zeros((len(groups), len(self.failing)), dtype=bool)
        for g, members in enumerate(groups):
            out[g, [self.position[r] for r in members]] = True
        return out


def first_distinct_places(groups: np.ndarray) -> list[int]:
    kept: list[int] = []
    for g in range(len(groups)):
        if not any(np.array_equal(groups[g], groups[k]) for k in kept):
            kept.append(g)
        if len(kept) == BUDGET:
            break
    return kept


def batch_scores(groups: np.ndarray, units: np.ndarray) -> dict[str, np.ndarray]:
    """groups (draws, groups, routes); per draw and unit, rank-averaged (mean over k = 1..10 of the best Jaccard among the
    first k groups) and top-10 (the k = 10 term). jaccard(empty, empty) = 0."""
    a, u = groups.astype(float), units.astype(float)
    inter = np.einsum("bgr,ur->bgu", a, u)
    union = a.sum(axis=2)[:, :, None] + u.sum(axis=1)[None, None, :] - inter
    jac = np.divide(inter, union, out=np.zeros_like(inter), where=union > 0)
    running = np.maximum.accumulate(jac, axis=1)
    padded = np.concatenate([running, np.repeat(running[:, -1:], BUDGET - running.shape[1], axis=1)], axis=1)
    return {"rank_averaged": padded.mean(axis=1), "top10": padded[:, -1]}


def weighted_rank_averaged(groups: np.ndarray, units: np.ndarray, weights: np.ndarray) -> np.ndarray:
    """Fixed groups (groups, routes), one weight per route and draw (draws, routes): the row's rank-averaged score per draw."""
    a, u = groups.astype(float), units.astype(float)
    inter = np.einsum("gr,ur,wr->wgu", a, u, weights)
    union = (weights @ a.T)[:, :, None] + (weights @ u.T)[:, None, :] - inter
    jac = np.divide(inter, union, out=np.zeros_like(inter), where=union > 0)
    running = np.maximum.accumulate(jac, axis=1)
    padded = np.concatenate([running, np.repeat(running[:, -1:], BUDGET - running.shape[1], axis=1)], axis=1)
    return padded.mean(axis=1).mean(axis=1)


class Row:
    """A row's one stored run as membership classes: class_of[route] indexes patterns; member[class, group] says who holds it."""

    def __init__(self, pool: Pool, run: list[list[str]]):
        outside = [r for g in run for r in g if r not in pool.position]
        if outside:
            raise GateFailed(f"{len(outside)} members are not failing routes of the pool")
        if not all(len(g) == len(set(g)) for g in run):
            raise GateFailed("a group lists a route twice")
        self.stored = pool.matrix(run)
        self.places = first_distinct_places(self.stored)
        patterns = [tuple(np.flatnonzero(self.stored[:, i])) for i in range(len(pool.failing))]
        self.patterns = sorted(set(patterns))
        index = {k: i for i, k in enumerate(self.patterns)}
        self.class_of = np.array([index[p] for p in patterns])
        self.member = np.zeros((len(self.patterns), len(run)), dtype=bool)
        for i, k in enumerate(self.patterns):
            self.member[i, list(k)] = True

    def groups(self, class_of: np.ndarray) -> np.ndarray:
        """(..., routes) class labels to (..., groups, routes) groups, each the union of its classes."""
        return np.swapaxes(self.member[class_of], -1, -2)

    def shuffled(self, pool: Pool, rng: np.random.Generator) -> np.ndarray:
        out = self.class_of.copy()
        for s in pool.seeds:
            where = pool.by_seed[s]
            out[where] = rng.permutation(self.class_of[where])
        return out


def point(groups: np.ndarray, places: list[int], pool: Pool) -> dict:
    scored = batch_scores(groups[None, places], pool.unit_matrix)
    return {m: {"row": float(scored[m][0].mean()), "units": scored[m][0]} for m in METRICS}


def pair_weights(pool: Pool) -> tuple[np.ndarray, int]:
    """2,000 draws of the pairs with replacement (seed 0), the point first; a failing route weighs its pair's count."""
    pairs = sorted({r["pair_key"] for r in pool.routes})
    rng = np.random.default_rng(0)
    picks = rng.integers(0, len(pairs), size=(PAIR_DRAWS, len(pairs)))
    counts = np.vstack([np.ones(len(pairs)), [np.bincount(p, minlength=len(pairs)) for p in picks]])
    column = {p: i for i, p in enumerate(pairs)}
    pair_of = {r["id"]: r["pair_key"] for r in pool.routes}
    return counts[:, [column[pair_of[r]] for r in pool.failing]], len(pairs)


def b1_random(units: np.ndarray) -> dict[str, float]:
    """Null 2 of results/h21/chance-floor: 10 disjoint random groups of one size, each size on seed 0, the best mean."""
    n = units.shape[1]
    best = {m: -1.0 for m in METRICS}
    for size in sorted(set(FLOOR_SIZES) | {n // BUDGET}):
        if BUDGET * size > n:
            continue
        rng = np.random.default_rng(0)
        picks = np.stack([rng.permutation(n)[:BUDGET * size] for _ in range(FLOOR_DRAWS)])
        groups = np.zeros((FLOOR_DRAWS, BUDGET, n), dtype=bool)
        groups[np.arange(FLOOR_DRAWS)[:, None], np.repeat(np.arange(BUDGET), size)[None], picks] = True
        scored = batch_scores(groups, units)
        for m in METRICS:
            best[m] = max(best[m], float(scored[m].mean(axis=1).mean()))
    return best


def place_word(p: float) -> str:
    if p == 0:
        return "above every null draw"
    if p < ALPHA:
        return "in the null's top tail"
    return "inside the null" if p <= 1 - ALPHA else "below the null"


def answer_word(p: float) -> str:
    return "the row scores above its own group sizes" if p < ALPHA else "the row is not told apart from its own group sizes"


def margin_word(d: float) -> str:
    if d >= BAND:
        return "m23's margin is the larger"
    return "B3-behaviour's margin is the larger" if d <= -BAND else "about the same margin"


def committed(path: Path, keys: tuple[str, ...]):
    cell = json.loads(path.read_text())
    for key in keys:
        cell = cell[key]
    return cell


def gate(pool: Pool, rows: dict[str, Row], runs: dict[str, list]) -> dict:
    """The protocol's gate for one pool, from this file's own code; raises GateFailed on any miss."""
    spec = POOLS[pool.name]
    read = json.loads(spec["read"].read_text())
    by_seed = {s: int(len(pool.by_seed[s])) for s in pool.seeds}
    if (len(pool.routes), len(pool.failing), by_seed) != (spec["routes"], sum(spec["failing_by_seed"].values()),
                                                           spec["failing_by_seed"]):
        raise GateFailed(f"{pool.name}: {len(pool.routes)} routes, failing {by_seed}")
    if (len(pool.routes), len(pool.failing)) != (read["routes"], read["failing"]):
        raise GateFailed(f"{pool.name}: counts differ from {spec['read'].name}")
    if not all(r["id"][:2] == str(r["seed"]) for r in pool.routes):
        raise GateFailed(f"{pool.name}: a route id does not start with its seed")
    if pool.units != read["primary_units"]:
        raise GateFailed(f"{pool.name}: units {pool.units}")
    for row, r in rows.items():
        if len(runs[row]) != 1:
            raise GateFailed(f"{pool.name}: {row} has {len(runs[row])} runs")
        if not np.array_equal(r.groups(r.class_of), r.stored):
            raise GateFailed(f"{pool.name}: unshuffled {row} does not rebuild its stored groups")
    stored = read["scores"]["rows"]
    real = {row: point(r.stored, r.places, pool) for row, r in rows.items()}
    checks = {}
    for row in ROWS:
        checks |= {f"{row} {m}": (real[row][m]["row"], stored[row][m]) for m in METRICS}
        checks |= {f"{row} unit {u}": (float(real[row]["rank_averaged"]["units"][i]), stored[row]["per_unit"][f"h27:{u}"])
                   for i, u in enumerate(pool.units)}
    weights, n_pairs = pair_weights(pool)
    if n_pairs != 100:
        raise GateFailed(f"{pool.name}: {n_pairs} pairs")
    per_draw = {row: weighted_rank_averaged(r.stored[r.places], pool.unit_matrix, weights) for row, r in rows.items()}
    for row in ROWS:
        if row == "B3_behaviour":
            continue
        lead = per_draw[row] - per_draw["B3_behaviour"]
        got = [lead[0], *np.percentile(lead[1:], [2.5, 97.5])]
        want = stored[row]["minus_B3_behaviour"]
        checks |= {f"{row} minus B3_behaviour {k}": (float(a), b)
                   for k, a, b in zip(("delta", "low", "high"), got, [want["delta"], *want["interval"]])}
    floors = b1_random(pool.unit_matrix)
    checks |= {"B1 rank_averaged": (floors["rank_averaged"], read["floor"]["best_size_mean"]),
               "B1 top10": (floors["top10"], committed(*spec["top10_floor"])["best_size_mean"])}
    checks |= {f"{row} ratio": (real[row]["rank_averaged"]["row"] / floors["rank_averaged"], read["ratios"][row])
               for row in ROWS}
    gaps = {k: abs(a - b) for k, (a, b) in checks.items()}
    failed = [k for k, v in gaps.items() if v > TOL]
    if failed:
        raise GateFailed(f"{pool.name}: {failed}")
    return {"values_checked": len(gaps), "largest_difference": max(gaps.values()), "B1_random": floors, "real": real,
            "lead_interval_width": {row: float(np.diff(np.percentile(per_draw[row][1:] - per_draw["B3_behaviour"][1:],
                                                                     [2.5, 97.5]))[0]) for row in ROWS if row != "B3_behaviour"}}


def locked_check(pool: Pool, model, groups: np.ndarray, mine: dict) -> float:
    """Largest gap between this scorer and score_views.model_row_scores at the point, both metrics."""
    run = [[pool.failing[i] for i in np.flatnonzero(g)] for g in groups]
    theirs = locked.model_row_scores(model, np.ones((1, len(model.ids))), [run], pool.units)
    return max(max(abs(float(theirs[m]["score"][0]) - mine[m]["row"]),
                   float(np.abs(theirs[m]["per_run_point"][0] - mine[m]["units"]).max())) for m in METRICS)


def overlap_counts(groups: np.ndarray, pool: Pool) -> Counter:
    """Routes of each seed per exact set of groups holding them: every group's per-seed size and every overlap at once."""
    return Counter((int(pool.seed[i]), tuple(np.flatnonzero(groups[:, i]))) for i in range(groups.shape[1]))


def control_groups(row: Row, pool: Pool, rng: np.random.Generator) -> np.ndarray:
    """Each group's members drawn on their own from its seeds' failing routes: per-seed sizes kept, overlaps not."""
    out = np.zeros_like(row.stored)
    for g in range(len(row.stored)):
        for s in pool.seeds:
            where = pool.by_seed[s]
            out[g, rng.choice(where, size=int(row.stored[g, where].sum()), replace=False)] = True
    return out


def place(null: np.ndarray, value: float) -> dict:
    p = float(np.mean(null >= value - EPS))
    return {"value": value, "at_or_above": int(np.sum(null >= value - EPS)), "share_at_or_above": p,
            "strictly_above": int(np.sum(null > value + EPS)), "ties": int(np.sum(np.abs(null - value) <= TIE)),
            "word": place_word(p), "binomial_se": float(np.sqrt(p * (1 - p) / len(null)))}


def quantile_se(null: np.ndarray, rng: np.random.Generator) -> dict[str, float]:
    """Each quantile's Monte Carlo standard error, by resampling the null draws."""
    qs = [float(k) for k in QUANTILES]
    rows = []
    for start in range(0, SE_RESAMPLES, 100):
        picks = rng.integers(0, len(null), size=(min(100, SE_RESAMPLES - start), len(null)))
        rows.append(np.percentile(null[picks], qs, axis=1).T)
    return dict(zip(QUANTILES, np.vstack(rows).std(axis=0).tolist()))


def summary(null: np.ndarray, real: float, b1: float, rng: np.random.Generator) -> dict:
    q = {k: float(np.percentile(null, float(k))) for k in QUANTILES}
    here = place(null, real)
    return {"mean": float(null.mean()), "sd": float(null.std()), "min": float(null.min()), "max": float(null.max()),
            "quantiles": q, "quantile_se": quantile_se(null, rng), "real": here, "B1_random": place(null, b1),
            "margin": real - q["50"], "times_null": real / q["50"], "null_median_over_B1": q["50"] / b1,
            "real_over_B1": real / b1, "answer": answer_word(here["share_at_or_above"])}


def structure(pool: Pool, row: Row) -> dict:
    return {"sizes": row.stored.sum(axis=1).tolist(), "memberships": int(row.stored.sum()), "classes": len(row.patterns),
            "distinct_groups": len(row.places),
            "routes_in_two_or_more": int((row.stored.sum(axis=0) > 1).sum()),
            "routes_in_none": int((row.stored.sum(axis=0) == 0).sum()),
            "sizes_by_seed": [{str(s): int(g[pool.by_seed[s]].sum()) for s in pool.seeds} for g in row.stored]}


def load(name: str) -> tuple[Pool, dict[str, Row], dict[str, list]]:
    pool = Pool(name)
    runs = {row: stored_runs(POOLS[name]["axes"] / f"{stem}.json") for row, stem in ROWS.items()}
    return pool, {row: Row(pool, run[0]) for row, run in runs.items()}, runs


def draw_labels(pool: Pool, rows: dict[str, Row], names: list[str], draws: int, rng: np.random.Generator) -> dict:
    """The protocol's order: draw, then rows in ROWS order, then seeds ascending, one permutation per seed."""
    labels = {row: np.empty((draws, len(pool.failing)), dtype=np.int16) for row in names}
    for d in range(draws):
        for row in names:
            labels[row][d] = rows[row].shuffled(pool, rng)
    return labels


def cell(name: str, names: list[str], draws: int, rng: np.random.Generator, seed: int) -> dict:
    pool, rows, runs = load(name)
    checked = gate(pool, rows, runs)
    model = locked.Model("h27", pool.routes)
    real, floors = checked["real"], checked["B1_random"]
    cross = max(locked_check(pool, model, rows[row].stored, real[row]) for row in rows)
    labels = draw_labels(pool, rows, names, draws, rng)
    null = {row: {m: {"row": np.empty(draws), "units": np.empty((draws, len(pool.units)))} for m in METRICS} for row in names}
    overlap = {row: {"kept": 0, "moved": 0, "distinct_kept": 0, "control_kept": 0, "control_sizes_kept": 0} for row in names}
    control_rng = np.random.default_rng(seed + 10_000)
    for row in names:
        r = rows[row]
        for start in range(0, draws, BATCH):
            groups = r.groups(labels[row][start:start + BATCH])
            scored = batch_scores(groups[:, r.places], pool.unit_matrix)
            for m in METRICS:
                null[row][m]["units"][start:start + BATCH] = scored[m]
                null[row][m]["row"][start:start + BATCH] = scored[m].mean(axis=1)
        want = overlap_counts(r.stored, pool)
        for d in range(min(CROSS_CHECK_DRAWS, draws)):
            groups = r.groups(labels[row][d])
            mine = {m: {"row": null[row][m]["row"][d], "units": null[row][m]["units"][d]} for m in METRICS}
            cross = max(cross, locked_check(pool, model, groups, mine))
            if d < OVERLAP_DRAWS:
                overlap[row]["kept"] += overlap_counts(groups, pool) == want
                overlap[row]["distinct_kept"] += first_distinct_places(groups) == r.places
                overlap[row]["moved"] += not np.array_equal(groups, r.stored)
                control = control_groups(r, pool, control_rng)
                overlap[row]["control_kept"] += overlap_counts(control, pool) == want
                overlap[row]["control_sizes_kept"] += all(control[g, pool.by_seed[s]].sum() == r.stored[g, pool.by_seed[s]].sum()
                                                          for g in range(len(r.stored)) for s in pool.seeds)
    se_rng = np.random.default_rng(seed + 20_000)
    readings = {row: {m: summary(null[row][m]["row"], real[row][m]["row"], floors[m], se_rng) for m in METRICS}
                for row in names}
    per_unit = {row: {u: {"real": float(real[row]["rank_averaged"]["units"][i]),
                          "null_mean": float(null[row]["rank_averaged"]["units"][:, i].mean()),
                          "real_minus_null_mean": float(real[row]["rank_averaged"]["units"][i]
                                                        - null[row]["rank_averaged"]["units"][:, i].mean()),
                          "at_or_above": place(null[row]["rank_averaged"]["units"][:, i],
                                               float(real[row]["rank_averaged"]["units"][i]))["at_or_above"]}
                      for i, u in enumerate(pool.units)} for row in names}
    compared = {}
    if {"m23", "B3_behaviour"} <= set(names):
        for m in METRICS:
            a, b = readings["m23"][m], readings["B3_behaviour"][m]
            d = a["margin"] - b["margin"]
            lead = a["real"]["value"] - b["real"]["value"]
            gap = a["quantiles"]["50"] - b["quantiles"]["50"]
            compared[m] = {"lead": lead, "d": d, "null_median_gap": gap, "word": margin_word(d),
                           "identity_error": abs(lead - d - gap), "m23_margin": a["margin"], "B3_behaviour_margin": b["margin"]}
    medians = {m: [readings[row][m]["quantiles"]["50"] for row in names] for m in METRICS}
    return {"routes": len(pool.routes), "failing": len(pool.failing),
            "failing_by_seed": {str(s): int(len(pool.by_seed[s])) for s in pool.seeds},
            "pairs": len({r["pair_key"] for r in pool.routes}), "units": pool.units,
            "structure": {row: structure(pool, rows[row]) for row in ROWS},
            "gate": {k: v for k, v in checked.items() if k != "real"},
            "real": {row: {m: {"row": real[row][m]["row"], "units": real[row][m]["units"].tolist()} for m in METRICS}
                     for row in ROWS},
            "locked_scorer_largest_difference": cross, "overlap_check": {"draws": min(OVERLAP_DRAWS, draws), **overlap},
            "readings": readings, "per_unit": per_unit, "compared": compared,
            "null_median_spread": {m: max(v) - min(v) for m, v in medians.items()},
            "answers": {"per_row": {row: readings[row]["rank_averaged"]["answer"] for row in names},
                        **({"margins": compared["rank_averaged"]["word"]} if compared else {})}}


def run(seed: int, draws: int, names: list[str], pools: list[str]) -> dict:
    start = time.time()
    rng = np.random.default_rng(seed)
    out = {"label": "code audit r51, post hoc, descriptive; cannot change H27's locked no_conclusion; not a significance test",
           "generator": f"numpy.random.default_rng({seed})", "draws": draws, "rows": names, "pools": {}}
    for name in pools:
        try:
            out["pools"][name] = cell(name, names, draws, rng, seed)
        except GateFailed as failure:
            if name == "two_seed":
                raise SystemExit(f"recount gate failed, nothing reported: {failure}")
            out["pools"][name] = {"gate_failed": str(failure)}
    out["seconds"] = round(time.time() - start, 1)
    return out


def main(argv=None) -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--seed", type=int, required=True)
    parser.add_argument("--draws", type=int, default=10_000)
    parser.add_argument("--rows", nargs="+", default=list(ROWS), choices=list(ROWS))
    parser.add_argument("--pools", nargs="+", default=list(POOLS), choices=list(POOLS))
    parser.add_argument("--output", type=Path)
    args = parser.parse_args(argv)
    names = [row for row in ROWS if row in args.rows]
    out = run(args.seed, args.draws, names, [p for p in POOLS if p in args.pools])
    (args.output or HERE / f"recount-seed{args.seed}.json").write_text(json.dumps(out, indent=1) + "\n")
    for name, p in out["pools"].items():
        if "gate_failed" in p:
            print(f"{name} gate failed: {p['gate_failed']}")
            continue
        print(f"{name} gate passed: {p['gate']['values_checked']} values, largest difference "
              f"{p['gate']['largest_difference']:.2e}; locked scorer largest difference {p['locked_scorer_largest_difference']:.2e}")
        for m in METRICS:
            for row in names:
                r = p["readings"][row][m]
                q = r["quantiles"]
                print(f"{name} {m} {row}: real {r['real']['value']:.4f}; null median {q['50']:.4f} [{q['2.5']:.4f}, "
                      f"{q['97.5']:.4f}] max {r['max']:.4f}; at or above {r['real']['at_or_above']} (ties "
                      f"{r['real']['ties']}) {r['real']['word']}; margin {r['margin']:+.4f}; B1 {r['B1_random']['value']:.4f} "
                      f"at or above {r['B1_random']['at_or_above']}")
            c = p["compared"].get(m)
            if c:
                print(f"{name} {m} m23 vs B3_behaviour: lead {c['lead']:+.4f} = d {c['d']:+.4f} + gap "
                      f"{c['null_median_gap']:+.4f}; {c['word']}")
        print(f"{name} overlap check: {json.dumps(p['overlap_check'])}")
        print(f"{name} answers: {json.dumps(p['answers'])}")
    print(f"seconds {out['seconds']}")


if __name__ == "__main__":
    main()
