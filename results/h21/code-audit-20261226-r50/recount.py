"""Code audit r50: an independent recount of D56, the size-matched relabelling null on the H21b dev pool.

Written from docs/research/experiments/d56-h21b-size-null/protocol.md (e9a2ef46) and docs/prereg-views.md. It imports no
code from D56, D55 or D54. The loader, units rule, membership classes, within-seed shuffle, Jaccard scorer, pair bootstrap
and B1 random floor are its own. The committed scorer (results/h21/rescore-final/score_views.py) is imported only to check
the metric on the real rows and on the first draws of every row. Post hoc, descriptive, dev data: H21b chose m23.

    OMP_NUM_THREADS=2 PYTHONPATH=src nice -n 10 /opt/miniconda3/bin/python results/h21/code-audit-20261226-r50/recount.py --seed 50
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
H21B = REPO / "results/h21/h21b"
SCORE_SEED0 = REPO / "results/h21/rescore-final/h21b-check/score-seed0.json"
CHANCE = REPO / "results/h21/chance-floor/chance.json"
TOP10 = REPO / "results/h21/top10-secondary/top10.json"
sys.path.insert(0, str(REPO / "results/h21/rescore-final"))
import score_views as locked  # noqa: E402  (the metric cross-check only)

ROWS = {"m23": "m23", "m40": "m40", "j09": "j09", "B3_behaviour": "b3_behaviour", "B3_infraction": "b3_infraction"}
REPORT_FILES = {"m23": "report-m23.json", "m40": "report-m40.json", "j09": "report-j09.json",
                "B3_behaviour": "report-B3-behaviour.json"}
SEEDS = (24, 25, 26)
UNIT_SETS = ("primary", "named")
METRICS = ("rank_averaged", "top10")
BUDGET, MIN_FAILING, CEILING = 10, 5, "F2D_Wall"
FLOOR_SIZES = (1, 2, 3, 5, 8, 12, 16, 24, 32, 48, 64, 96, 128)
FLOOR_DRAWS, PAIR_DRAWS = 2000, 2000
QUANTILES = ("0.5", "2.5", "5", "25", "50", "75", "95", "97.5", "99.5")
EPS, TIE, TOL, BAND, ALPHA = 1e-12, 1e-9, 1e-4, 0.01, 0.025
CROSS_CHECK_DRAWS, OVERLAP_DRAWS, SE_RESAMPLES = 200, 100, 1000
SUFFIX = re.compile(r"-s(\d+)$")


def load_pool() -> list[dict]:
    """Scored routes in manifest order: a routes.jsonl record with an outcome. Seed from base_id, pair with -sNN stripped."""
    outcomes = {}
    for line in (H21B / "routes.jsonl").read_text().splitlines():
        record = json.loads(line)
        if "success" in record:
            outcomes[record["id"]] = not record["success"]
    routes = []
    for entry in json.loads((H21B / "manifest.json").read_text()):
        if entry["id"] not in outcomes:
            continue
        match = SUFFIX.search(entry["base_id"])
        seed = int(match.group(1)) if match else 24
        assert entry.get("seed", seed) == seed, entry["id"]
        routes.append({**entry, "seed": seed, "failed": outcomes[entry["id"]], "pair_key": SUFFIX.sub("", entry["pair"])})
    return routes


def admitted_units(routes: list[dict]) -> list[str]:
    """prereg-views: a type whose failing slice routes number at least 5 and fail at least 1.5x as often as its twins."""
    counts: dict[str, list[int]] = {}
    for r in routes:
        is_slice = r["role"] == "pilot_slice"
        for gap in r["practice_gaps"] if is_slice else r["neighbourhood_of"]:
            cell = counts.setdefault(gap, [0, 0, 0, 0])
            cell[0 if is_slice else 2] += r["failed"]
            cell[1 if is_slice else 3] += 1
    return sorted(g for g, (fs, ns, ft, nt) in counts.items() if fs >= MIN_FAILING and nt and 2 * fs * nt >= 3 * ft * ns)


def unit_lists(routes: list[dict]) -> dict[str, list[str]]:
    named = sorted(json.loads((H21B / "report-m23.json").read_text())["gaps"])
    return {"primary": sorted((set(admitted_units(routes)) | set(named)) - {CEILING}), "named": named}


def stored_run(stem: str) -> list[list[str]]:
    data = json.loads((H21B / "axes" / f"{stem}.json").read_text())
    data = data.get("directive", data)
    assert "axes" in data, f"{stem} is not a one-run file"
    return [a["rollouts"] if "rollouts" in a else [e["episode_id"] for e in a["supporting_episodes"]] for a in data["axes"]]


class Pool:
    def __init__(self, routes: list[dict]):
        self.routes = routes
        self.failing = [r["id"] for r in routes if r["failed"]]
        self.position = {r: i for i, r in enumerate(self.failing)}
        seed_of = {r["id"]: r["seed"] for r in routes}
        self.seed = np.array([seed_of[r] for r in self.failing])
        self.by_seed = {s: np.flatnonzero(self.seed == s) for s in SEEDS}
        self.units = unit_lists(routes)
        self.unit_matrix = {name: self.matrix([[r["id"] for r in routes if r["failed"] and r["role"] == "pilot_slice"
                                                and g in r["practice_gaps"]] for g in units])
                            for name, units in self.units.items()}

    def matrix(self, groups: list[list[str]]) -> np.ndarray:
        out = np.zeros((len(groups), len(self.failing)), dtype=bool)
        for g, members in enumerate(groups):
            out[g, [self.position[r] for r in members]] = True
        return out


def first_distinct(groups: np.ndarray) -> np.ndarray:
    kept: list[np.ndarray] = []
    for g in groups:
        if not any(np.array_equal(g, k) for k in kept):
            kept.append(g)
        if len(kept) == BUDGET:
            break
    return np.array(kept)


def unit_scores(groups: np.ndarray, units: np.ndarray, weights: np.ndarray | None = None) -> dict[str, np.ndarray]:
    """Rank-averaged (mean over k = 1..10 of the best Jaccard among the first k groups) and top-10, per unit and draw."""
    w = np.ones((1, groups.shape[1])) if weights is None else weights
    a, u = groups.astype(float), units.astype(float)
    inter = np.einsum("gr,ur,dr->gud", a, u, w)
    union = (a @ w.T)[:, None, :] + (u @ w.T)[None] - inter
    jac = np.divide(inter, union, out=np.zeros_like(inter), where=union > 0)
    running = np.maximum.accumulate(jac, axis=0)
    padded = np.concatenate([running, np.repeat(running[-1:], BUDGET - len(running), axis=0)])
    return {"rank_averaged": padded.mean(axis=0), "top10": padded[-1]}


class Row:
    """A row's stored run as membership classes: class_of[route] indexes patterns; member[class, group] says who holds it."""

    def __init__(self, pool: Pool, run: list[list[str]]):
        outside = [r for g in run for r in g if r not in pool.position]
        assert not outside, f"{len(outside)} members are not failing routes of the pool"
        assert all(len(g) == len(set(g)) for g in run)
        self.stored = pool.matrix(run)
        assert len({g.tobytes() for g in self.stored}) == len(run), "stored groups are not distinct"
        patterns = [tuple(np.flatnonzero(self.stored[:, i])) for i in range(len(pool.failing))]
        keys = sorted(set(patterns))
        index = {k: i for i, k in enumerate(keys)}
        self.patterns = keys
        self.class_of = np.array([index[p] for p in patterns])
        self.member = np.zeros((len(keys), len(run)), dtype=bool)
        for i, k in enumerate(keys):
            self.member[i, list(k)] = True

    def groups(self, class_of: np.ndarray) -> np.ndarray:
        return self.member[class_of].T

    def shuffled(self, pool: Pool, rng: np.random.Generator) -> np.ndarray:
        out = self.class_of.copy()
        for s in SEEDS:
            where = pool.by_seed[s]
            out[where] = rng.permutation(self.class_of[where])
        return out


def point(groups: np.ndarray, pool: Pool) -> dict:
    distinct = first_distinct(groups)
    out = {}
    for name, units in pool.unit_matrix.items():
        scored = unit_scores(distinct, units)
        out[name] = {m: {"row": float(scored[m][:, 0].mean()), "units": scored[m][:, 0]} for m in METRICS}
    return out


def pair_weights(pool: Pool) -> tuple[np.ndarray, int]:
    """2,000 draws of the 100 pairs with replacement (seed 0), the point first; a failing route weighs its pair's count."""
    pairs = sorted({r["pair_key"] for r in pool.routes})
    rng = np.random.default_rng(0)
    picks = rng.integers(0, len(pairs), size=(PAIR_DRAWS, len(pairs)))
    counts = np.vstack([np.ones(len(pairs)), [np.bincount(p, minlength=len(pairs)) for p in picks]])
    column = {p: i for i, p in enumerate(pairs)}
    pair_of = {r["id"]: r["pair_key"] for r in pool.routes}
    return counts[:, [column[pair_of[r]] for r in pool.failing]], len(pairs)


def b1_random(units: np.ndarray) -> dict[str, float]:
    """Null 2 of results/h21/chance-floor: 10 disjoint random groups of one size, every size on seed 0, the best mean."""
    n = units.shape[1]
    means: dict[str, dict[int, float]] = {m: {} for m in METRICS}
    for size in sorted(set(FLOOR_SIZES) | {n // BUDGET}):
        if BUDGET * size > n:
            continue
        rng = np.random.default_rng(0)
        rows = np.repeat(np.arange(BUDGET), size)
        totals = {m: [] for m in METRICS}
        for _ in range(FLOOR_DRAWS):
            groups = np.zeros((BUDGET, n), dtype=bool)
            groups[rows, rng.permutation(n)[:BUDGET * size]] = True
            scored = unit_scores(groups, units)
            for m in METRICS:
                totals[m].append(scored[m][:, 0].mean())
        for m in METRICS:
            means[m][size] = float(np.mean(totals[m]))
    return {m: max(means[m].values()) for m in METRICS}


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


def place(null: np.ndarray, value: float) -> dict:
    p = float(np.mean(null >= value - EPS))
    return {"value": value, "at_or_above": int(np.sum(null >= value - EPS)), "share_at_or_above": p,
            "strictly_above": int(np.sum(null > value + EPS)), "ties": int(np.sum(np.abs(null - value) <= TIE)),
            "word": place_word(p), "binomial_se": float(np.sqrt(p * (1 - p) / len(null)))}


def summary(null: np.ndarray, real: float, b1: float, rng: np.random.Generator) -> dict:
    q = {k: float(np.percentile(null, float(k))) for k in QUANTILES}
    resampled = np.percentile(null[rng.integers(0, len(null), size=(SE_RESAMPLES, len(null)))],
                              [float(k) for k in QUANTILES], axis=1)
    here = place(null, real)
    return {"mean": float(null.mean()), "sd": float(null.std()), "min": float(null.min()), "max": float(null.max()),
            "quantiles": q, "quantile_se": dict(zip(QUANTILES, resampled.std(axis=1).tolist())),
            "real": here, "B1_random": place(null, b1), "margin": real - q["50"], "times_null": real / q["50"],
            "answer": answer_word(here["share_at_or_above"])}


def gate(pool: Pool, rows: dict[str, Row]) -> dict:
    stored = json.loads(SCORE_SEED0.read_text())
    sets = stored["unit_sets"]
    for name in UNIT_SETS:
        assert pool.units[name] == sets[name]["units"]["h21b"], (name, pool.units[name])
    checks = {}
    for row, r in rows.items():
        rebuilt = r.groups(r.class_of)
        assert np.array_equal(rebuilt, r.stored), f"unshuffled {row} does not rebuild its stored groups"
        real = point(rebuilt, pool)
        for name in UNIT_SETS:
            cell = sets[name]["rows"][row]
            checks |= {f"{row} {name} {m}": (real[name][m]["row"], cell[m]) for m in METRICS}
            checks |= {f"{row} {name} unit {u}": (float(real[name]["rank_averaged"]["units"][i]), cell["per_unit"][f"h21b:{u}"])
                       for i, u in enumerate(pool.units[name])}
        if row in REPORT_FILES:
            [method] = [x for x in json.loads((H21B / REPORT_FILES[row]).read_text())["rows"].values() if x["role"] == "method"]
            report = method["mean_best"]
        else:
            report = json.loads((H21B / REPORT_FILES["m23"]).read_text())["rows"]["B3_infraction"]["mean_best"]
        checks[f"{row} named top10 (report mean_best)"] = (real["named"]["top10"]["row"], report)
    weights, n_pairs = pair_weights(pool)
    assert n_pairs == stored["pairs_resampled"] == 100, n_pairs
    for name in UNIT_SETS:
        per_draw = {row: unit_scores(first_distinct(rows[row].stored), pool.unit_matrix[name], weights)["rank_averaged"]
                    .mean(axis=0) for row in ("m23", "B3_behaviour")}
        lead = per_draw["m23"] - per_draw["B3_behaviour"]
        want = sets[name]["rows"]["m23"]["minus_B3_behaviour"]
        got = [lead[0], *np.percentile(lead[1:], [2.5, 97.5])]
        checks |= {f"lead {name} {k}": (float(a), b) for k, a, b in zip(("delta", "low", "high"), got,
                                                                         [want["delta"], *want["interval"]])}
    floors = {name: b1_random(pool.unit_matrix[name]) for name in UNIT_SETS}
    chance = json.loads(CHANCE.read_text())["h21b"]["unit_sets"]
    top10 = json.loads(TOP10.read_text())["h21b"]["floor"]
    checks |= {"B1 primary rank_averaged (chance.json)": (floors["primary"]["rank_averaged"],
                                                          chance["rescore_primary"]["null2"]["best_size_mean"]),
               "B1 primary rank_averaged (top10.json)": (floors["primary"]["rank_averaged"], top10["rank_averaged"]["best_size_mean"]),
               "B1 primary top10 (top10.json)": (floors["primary"]["top10"], top10["top10"]["best_size_mean"]),
               "B1 named rank_averaged (chance.json)": (floors["named"]["rank_averaged"], chance["reports"]["null2"]["best_size_mean"])}
    gaps = {k: abs(a - b) for k, (a, b) in checks.items()}
    failed = [k for k, v in gaps.items() if v > TOL]
    if failed:
        raise SystemExit(f"recount gate failed: {failed}")
    return {"values_checked": len(gaps), "largest_difference": max(gaps.values()), "B1_random": floors,
            "real": {row: point(rows[row].stored, pool) for row in rows}}


def locked_check(pool: Pool, groups: np.ndarray, mine: dict, model) -> float:
    """Largest gap between this scorer and score_views.model_row_scores at the point, both unit sets and metrics."""
    run = [[pool.failing[i] for i in np.flatnonzero(g)] for g in groups]
    worst = 0.0
    for name in UNIT_SETS:
        theirs = locked.model_row_scores(model, np.ones((1, len(model.ids))), [run], pool.units[name])
        for m in METRICS:
            worst = max(worst, abs(float(theirs[m]["score"][0]) - mine[name][m]["row"]),
                        float(np.abs(theirs[m]["per_run_point"][0] - mine[name][m]["units"]).max()))
    return worst


def overlap_counts(groups: np.ndarray, pool: Pool) -> Counter:
    """Routes of each seed per exact set of groups holding them: every group's per-seed size and every overlap at once."""
    return Counter((int(pool.seed[i]), tuple(np.flatnonzero(groups[:, i]))) for i in range(groups.shape[1]))


def control_groups(row: Row, pool: Pool, rng: np.random.Generator) -> np.ndarray:
    """Each group's members drawn on their own from its seeds' failing routes, per-seed sizes kept, overlaps not."""
    out = np.zeros_like(row.stored)
    for g in range(len(row.stored)):
        for s in SEEDS:
            where = pool.by_seed[s]
            out[g, rng.choice(where, size=int(row.stored[g, where].sum()), replace=False)] = True
    return out


def run(seed: int, draws: int, only: list[str]) -> dict:
    start = time.time()
    pool = Pool(load_pool())
    rows = {row: Row(pool, stored_run(stem)) for row, stem in ROWS.items()}
    checked = gate(pool, rows)
    model = locked.Model("h21b", pool.routes)
    cross = max(locked_check(pool, rows[row].stored, checked["real"][row], model) for row in rows)
    names = [row for row in ROWS if row in only]
    rng = np.random.default_rng(seed)
    null = {row: {name: {m: {"row": np.empty(draws), "units": np.empty((draws, len(pool.units[name])))} for m in METRICS}
                  for name in UNIT_SETS} for row in names}
    control_rng = np.random.default_rng(seed + 10_000)
    overlap = {row: {"kept": 0, "moved": 0, "control_kept": 0, "control_sizes_kept": 0} for row in names}
    for d in range(draws):
        for row in names:
            r = rows[row]
            groups = r.groups(r.shuffled(pool, rng))
            scored = point(groups, pool)
            for name in UNIT_SETS:
                for m in METRICS:
                    null[row][name][m]["row"][d] = scored[name][m]["row"]
                    null[row][name][m]["units"][d] = scored[name][m]["units"]
            if d < CROSS_CHECK_DRAWS:
                cross = max(cross, locked_check(pool, groups, scored, model))
            if d < OVERLAP_DRAWS:
                want = overlap_counts(r.stored, pool)
                overlap[row]["kept"] += overlap_counts(groups, pool) == want and len({g.tobytes() for g in groups}) == len(groups)
                overlap[row]["moved"] += not np.array_equal(groups, r.stored)
                control = control_groups(r, pool, control_rng)
                overlap[row]["control_kept"] += overlap_counts(control, pool) == want
                overlap[row]["control_sizes_kept"] += all(
                    control[g, pool.by_seed[s]].sum() == r.stored[g, pool.by_seed[s]].sum()
                    for g in range(len(r.stored)) for s in SEEDS)
    se_rng = np.random.default_rng(seed + 20_000)
    real, floors = checked["real"], checked["B1_random"]
    readings = {row: {name: {m: summary(null[row][name][m]["row"], real[row][name][m]["row"], floors[name][m], se_rng)
                             for m in METRICS} for name in UNIT_SETS} for row in names}
    per_unit = {row: {name: {m: {u: {"real": float(real[row][name][m]["units"][i]),
                                     "null_mean": float(null[row][name][m]["units"][:, i].mean()),
                                     "real_minus_null_mean": float(real[row][name][m]["units"][i]
                                                                   - null[row][name][m]["units"][:, i].mean()),
                                     "null_97.5": float(np.percentile(null[row][name][m]["units"][:, i], 97.5)),
                                     **{k: v for k, v in place(null[row][name][m]["units"][:, i],
                                                               float(real[row][name][m]["units"][i])).items()
                                        if k in ("at_or_above", "strictly_above", "ties", "word")}}
                                 for i, u in enumerate(pool.units[name])} for m in METRICS}
                        for name in UNIT_SETS} for row in names}
    compared = {}
    if {"m23", "B3_behaviour"} <= set(names):
        for name in UNIT_SETS:
            for m in METRICS:
                a, b = readings["m23"][name][m], readings["B3_behaviour"][name][m]
                d = a["margin"] - b["margin"]
                lead = a["real"]["value"] - b["real"]["value"]
                gap = a["quantiles"]["50"] - b["quantiles"]["50"]
                compared[f"{name} {m}"] = {"lead": lead, "d": d, "null_median_gap": gap, "word": margin_word(d),
                                           "identity_error": abs(lead - d - gap)}
    medians = {f"{name} {m}": [readings[row][name][m]["quantiles"]["50"] for row in names] for name in UNIT_SETS
               for m in METRICS}
    return {"label": "code audit r50, post hoc, descriptive, dev data (H21b chose m23); not a significance test",
            "generator": f"numpy.random.default_rng({seed})", "draws": draws, "rows": names,
            "routes": len(pool.routes), "failing": len(pool.failing),
            "failing_by_seed": {str(s): int(len(pool.by_seed[s])) for s in SEEDS},
            "routes_by_seed": {str(s): sum(r["seed"] == s for r in pool.routes) for s in SEEDS},
            "pairs": len({r["pair_key"] for r in pool.routes}), "units": pool.units,
            "structure": {row: {"sizes": rows[row].stored.sum(axis=1).tolist(), "memberships": int(rows[row].stored.sum()),
                                "classes": len(rows[row].patterns),
                                "routes_in_two_or_more": int((rows[row].stored.sum(axis=0) > 1).sum()),
                                "routes_in_none": int((rows[row].stored.sum(axis=0) == 0).sum())} for row in ROWS},
            "gate": {k: v for k, v in checked.items() if k != "real"},
            "real": {row: {name: {m: {"row": real[row][name][m]["row"], "units": real[row][name][m]["units"].tolist()}
                                  for m in METRICS} for name in UNIT_SETS} for row in ROWS},
            "locked_scorer_largest_difference": cross, "overlap_check": {"draws": min(OVERLAP_DRAWS, draws), **overlap},
            "readings": readings, "per_unit": per_unit, "compared": compared,
            "null_median_spread": {k: max(v) - min(v) for k, v in medians.items()},
            "answers": {"per_row": {row: readings[row]["primary"]["rank_averaged"]["answer"] for row in names},
                        **({"margins": compared["primary rank_averaged"]["word"],
                            "task_cell_named_top10": compared["named top10"]["word"]} if compared else {})},
            "seconds": round(time.time() - start, 1)}


def main(argv=None) -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--seed", type=int, required=True)
    parser.add_argument("--draws", type=int, default=10_000)
    parser.add_argument("--rows", nargs="+", default=list(ROWS), choices=list(ROWS))
    parser.add_argument("--output", type=Path)
    args = parser.parse_args(argv)
    out = run(args.seed, args.draws, args.rows)
    path = args.output or HERE / f"recount-seed{args.seed}.json"
    path.write_text(json.dumps(out, indent=1) + "\n")
    print(f"gate passed: {out['gate']['values_checked']} values, largest difference {out['gate']['largest_difference']:.2e}; "
          f"locked scorer largest difference {out['locked_scorer_largest_difference']:.2e}")
    for name in UNIT_SETS:
        for m in METRICS:
            for row in out["rows"]:
                r = out["readings"][row][name][m]
                q = r["quantiles"]
                print(f"{name} {m} {row}: real {r['real']['value']:.4f}; null median {q['50']:.4f} [{q['2.5']:.4f}, "
                      f"{q['97.5']:.4f}] max {r['max']:.4f}; at or above {r['real']['at_or_above']} (ties "
                      f"{r['real']['ties']}) {r['real']['word']}; margin {r['margin']:+.4f}; B1 {r['B1_random']['value']:.4f} "
                      f"at or above {r['B1_random']['at_or_above']}")
            c = out["compared"].get(f"{name} {m}")
            if c:
                print(f"{name} {m} m23 vs B3_behaviour: lead {c['lead']:+.4f} = d {c['d']:+.4f} + gap "
                      f"{c['null_median_gap']:+.4f}; {c['word']}")
    print(f"overlap check: {json.dumps(out['overlap_check'])}")
    print(f"answers: {json.dumps(out['answers'])}  seconds {out['seconds']}")


if __name__ == "__main__":
    main()
