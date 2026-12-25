"""Code audit r40: an independent scorer for D48 (H28's caption read by metric, interval method and tie order).

Written from docs/research/experiments/d48-h28-metric-interval/protocol.md and H28's protocol text. It imports nothing from
D48, H28, H27, score_views, bca-floor, D46 or r37; it only loads the same input files. One thing is taken from code, not text:
the RNG call that defines "H27's 2,000 pair draws" (`rng.integers(0, n, (draws, n))` over the sorted cluster keys,
score_views.build_pool), so that the locked draws can be rebuilt and compared at 1e-9. The 3a cluster key's spelling,
"pair|seed" (D48 run.py:78), is also taken from code, since the sorted order of the keys fixes which cluster each pick hits;
the tuple order is scored beside it. The own-seed draws use a different construction (multinomial counts) and only show
Monte Carlo agreement. `streams` (BCa, 3a and 3b at seeds 1 to 5) is an own Monte Carlo check, not in D48's protocol.

    OMP_NUM_THREADS=2 PYTHONPATH=src /opt/miniconda3/bin/python results/h21/code-audit-20261224-r40/score_r40.py
"""
from __future__ import annotations

import json
import re
import time
from pathlib import Path

import numpy as np
from scipy.stats import norm

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
F2D, H28 = REPO / "results/savio/f2d-h27", REPO / "results/h28"
D48 = REPO / "results/h21/d48-h28-metric-interval/results.json"
R37 = REPO / "results/h21/code-audit-20261224-r37/score.json"
POOLS = {"P5": (F2D / "res-s27-31all", F2D / "axes-s27-31all", "s27-31"),
         "P3": (F2D / "res3", REPO / "results/h27/axes3", "s27-29"),
         "P2": (F2D / "res-s30-31", F2D / "axes-s30-31", "s30-31")}
RIVALS = {"B3_behaviour": "b3_behaviour", "B3_infraction": "b3_infraction", "m23": "m23"}
METRICS = ("rank_averaged", "top1", "top5", "top10")
CAPTIONS = {"locked": "caption", "reversed": "caption_reversed"}
METHODS = ("percentile", "bca", "pair_and_seed", "two_stage")
BUDGET, DRAWS, LEVEL, UNSTABLE = 10, 2000, 0.95, 0.005
MIN_ROUTES, MIN_UNITS, MAX_MISSING = 300, 2, 0.2
MC_SEEDS, STAGE2, OWN_SEED = (0, 1, 2, 3, 4, 5), 48, 4040
SEED_SUFFIX = re.compile(r"-s\d+$")


# ---------- pool, units, groups ----------

def load_routes(res: Path, described: set[str]) -> list[dict]:
    """Manifest entries with a scored record; failing routes without frames dropped (H28 protocol)."""
    failed = {}
    for line in (res / "routes.jsonl").read_text().splitlines():
        record = json.loads(line)
        if "success" in record:
            failed[record["id"]] = not record["success"]
    entries = [{**e, "failed": failed[e["id"]], "pair_key": SEED_SUFFIX.sub("", e["pair"])}
               for e in json.loads((res / "manifest.json").read_text()) if e["id"] in failed]
    return [e for e in entries if not e["failed"] or e["id"] in described]


def unit_rule(routes: list[dict]) -> dict:
    """Admit a type with at least 5 failing generalisation routes failing at least 1.5x as often as its base twins
    (exact fractions); primary = admitted minus Wall."""
    types = sorted({t for r in routes if r["role"] == "pilot_slice" for t in r["practice_gaps"]})
    counts, admitted = {}, []
    for t in types:
        slice_ = [r for r in routes if r["role"] == "pilot_slice" and t in r["practice_gaps"]]
        twin = [r for r in routes if r["role"] == "pilot_neighbourhood" and t in r["neighbourhood_of"]]
        c = {"fail_slice": sum(r["failed"] for r in slice_), "slice": len(slice_),
             "fail_twin": sum(r["failed"] for r in twin), "twin": len(twin)}
        counts[t] = c
        if c["fail_slice"] >= 5 and 2 * c["fail_slice"] * c["twin"] >= 3 * c["fail_twin"] * c["slice"]:
            admitted.append(t)
    return {"counts": counts, "admitted": admitted, "primary": [t for t in admitted if t != "F2D_Wall"]}


def gap_sets(routes: list[dict], units: list[str]) -> list[set[int]]:
    return [{i for i, r in enumerate(routes) if r["failed"] and r["role"] == "pilot_slice" and u in r["practice_gaps"]}
            for u in units]


def caption_orders(path: Path) -> dict[str, list[list[list[str]]]]:
    """Locked: the stored order. Reversed: equal-size groups in reverse name order, sizes decide everything else."""
    runs = json.loads(path.read_text())["H25_caption_cluster"]
    locked = [run["axes"] for run in runs]
    reverse = []
    for run in runs:
        named = list(zip(run["names"], run["axes"]))
        by_name_desc = sorted(named, key=lambda t: t[0], reverse=True)
        reverse.append([a for _, a in sorted(by_name_desc, key=lambda t: -len(t[1]))])
    in_name_order = [[a for _, a in sorted(sorted(zip(r["names"], r["axes"]), key=lambda t: t[0]), key=lambda t: -len(t[1]))]
                     for r in runs]
    return {"caption": locked, "caption_reversed": reverse, "_stored_is_size_then_name": in_name_order == locked}


def rival_run(path: Path) -> list[list[list[str]]]:
    data = json.loads(path.read_text())
    data = data.get("directive", data)
    return [[a["rollouts"] for a in data["axes"]]]


def first_distinct(run: list[list[str]], index: dict[str, int]) -> list[frozenset[int]]:
    """Each group restricted to the pool, a repeat of an earlier group dropped, the first BUDGET kept."""
    out = []
    for group in run:
        g = frozenset(index[r] for r in group if r in index)
        if g not in out:
            out.append(g)
        if len(out) == BUDGET:
            break
    return out


# ---------- scoring ----------

def jaccards(groups: list[frozenset[int]], gaps: list[set[int]], weights: np.ndarray) -> np.ndarray:
    """(draws, groups, units) weighted Jaccard; an empty union scores 0."""
    n = weights.shape[1]
    g = np.zeros((len(groups), n), bool)
    for i, s in enumerate(groups):
        g[i, list(s)] = True
    u = np.zeros((len(gaps), n), bool)
    for i, s in enumerate(gaps):
        u[i, list(s)] = True
    inter = (g[:, None] & u[None]).reshape(-1, n).astype(float)
    union = (g[:, None] | u[None]).reshape(-1, n).astype(float)
    i, un = weights @ inter.T, weights @ union.T
    j = np.divide(i, un, out=np.zeros_like(i), where=un > 0)
    return j.reshape(weights.shape[0], len(groups), len(gaps))


def metric_units(j: np.ndarray) -> dict[str, np.ndarray]:
    """(units, draws) per metric. best[k] = best Jaccard among the first k distinct groups; a list shorter than 10 keeps
    its best for the missing k. Rank-averaged = mean over k = 1..10; top-k = best[k]."""
    best = np.maximum.accumulate(j, axis=1)
    running = np.stack([best[:, min(k, j.shape[1]) - 1] for k in range(1, BUDGET + 1)], axis=1)  # (draws, 10, units)
    return {"rank_averaged": running.mean(axis=1).T, "top1": running[:, 0].T, "top5": running[:, 4].T,
            "top10": running[:, 9].T}


def score_rows(rows: dict, gaps: list[set[int]], weights: np.ndarray, index: dict[str, int]) -> dict:
    """row -> metric -> (runs, units, draws)."""
    out = {}
    for row, runs in rows.items():
        per_run = [metric_units(jaccards(first_distinct(run, index), gaps, weights)) for run in runs]
        out[row] = {m: np.stack([p[m] for p in per_run]) for m in METRICS}
    return out


def row_score(stacked: np.ndarray) -> np.ndarray:
    """Per draw: median over runs of the run's mean over units."""
    return np.median(stacked.mean(axis=1), axis=0)


def median_run_split(stacked: np.ndarray) -> tuple[np.ndarray, bool]:
    """Point per-unit scores whose mean is the row score: the median run's, or the mean of the two middle runs.
    Also says whether the split is not unique: an unchosen run ties a middle run's mean but has other per-unit scores."""
    point = stacked[:, :, 0]
    means = point.mean(axis=1)
    order = np.argsort(means, kind="stable")
    n = len(means)
    middle = [order[(n - 1) // 2], order[n // 2]]
    tied = any(abs(means[r] - means[k]) < 1e-12 and not np.allclose(point[r], point[k])
               for r in range(n) if r not in middle for k in middle)
    return point[middle].mean(axis=0), bool(tied)


# ---------- draws ----------

def counts_integers(n: int, seed: int) -> np.ndarray:
    """H27's draws: row 0 the full pool, then DRAWS rows of cluster counts from rng.integers over sorted keys."""
    picks = np.random.default_rng(seed).integers(0, n, size=(DRAWS, n))
    return np.vstack([np.ones(n), np.stack([np.bincount(p, minlength=n) for p in picks])]).astype(float)


def counts_multinomial(n: int, seed: int) -> np.ndarray:
    """Own draws, a different construction of the same resampling: n picks with equal shares as multinomial counts."""
    return np.vstack([np.ones(n), np.random.default_rng(seed).multinomial(n, np.full(n, 1 / n), size=DRAWS)]).astype(float)


def cluster_weights(keys: list, counts: np.ndarray) -> np.ndarray:
    order = {k: i for i, k in enumerate(sorted(set(keys)))}
    return counts[:, [order[k] for k in keys]]


def two_stage(routes: list[dict], stage1: np.ndarray, rng: np.random.Generator) -> np.ndarray:
    """Within each pair drawn c times (pairs sorted), its s seed copies (seed order) get multinomial(c*s, 1/s) counts."""
    out = stage1.copy()
    pairs = [r["pair_key"] for r in routes]
    for pair in sorted(set(pairs)):
        cols = [i for i, p in enumerate(pairs) if p == pair]
        seeds = sorted({routes[i]["seed"] for i in cols})
        c = stage1[1:, cols[0]].astype(np.int64)
        drawn = rng.multinomial(c * len(seeds), np.full(len(seeds), 1 / len(seeds)))
        for i in cols:
            out[1:, i] = drawn[:, seeds.index(routes[i]["seed"])]
    return out


def jackknife(routes: list[dict]) -> np.ndarray:
    pairs = [r["pair_key"] for r in routes]
    return np.array([[float(p != drop) for p in pairs] for drop in sorted(set(pairs))])


def schemes(routes: list[dict], pool_index: int) -> dict[str, np.ndarray]:
    pairs = [r["pair_key"] for r in routes]
    n_pairs = len(set(pairs))
    out = {f"seed{s}": cluster_weights(pairs, counts_integers(n_pairs, s)) for s in MC_SEEDS}
    string_keys = [f"{r['pair_key']}|{r['seed']}" for r in routes]
    out["pair_and_seed"] = cluster_weights(string_keys, counts_integers(len(set(string_keys)), 0))
    tuple_keys = [(r["pair_key"], r["seed"]) for r in routes]
    out["pair_and_seed_tuple_order"] = cluster_weights(tuple_keys, counts_integers(len(set(tuple_keys)), 0))
    out["two_stage"] = two_stage(routes, out["seed0"], np.random.default_rng([STAGE2, pool_index]))
    out["own"] = cluster_weights(pairs, counts_multinomial(n_pairs, OWN_SEED + pool_index))
    out["own_pair_and_seed"] = cluster_weights(tuple_keys, counts_multinomial(len(set(tuple_keys)), OWN_SEED + 10 + pool_index))
    out["own_two_stage"] = two_stage(routes, out["own"], np.random.default_rng([OWN_SEED, pool_index]))
    for seed in MC_SEEDS[1:]:  # own Monte Carlo check of the variant methods; not in D48's protocol
        out[f"pair_and_seed_seed{seed}"] = cluster_weights(string_keys, counts_integers(len(set(string_keys)), seed))
        out[f"two_stage_seed{seed}"] = two_stage(routes, out[f"seed{seed}"], np.random.default_rng([STAGE2, pool_index, seed]))
    out["jackknife"] = jackknife(routes)
    return out


# ---------- intervals and words ----------

def percentile(diff: np.ndarray) -> list[float]:
    return [float(v) for v in np.percentile(diff[1:], [100 * (1 - LEVEL) / 2, 100 * (1 + LEVEL) / 2])]


def bca(point: float, draws: np.ndarray, jack: np.ndarray, strict: bool = False) -> dict:
    """Efron and Tibshirani (1993) 14.3. z0 = Phi^-1(share of draws below the point): mid-rank as the protocol says,
    or strictly below (the book) when strict. a = sum(d^3) / (6 sum(d^2)^1.5), d = jackknife mean - jackknife value.
    Ends = the draws' percentiles (linear) at Phi(z0 + (z0 + z)/(1 - a(z0 + z)))."""
    share = np.mean(draws < point) if strict else (np.sum(draws < point) + np.sum(draws <= point)) / (2 * draws.size)
    d = jack.mean() - jack
    a = float(np.sum(d ** 3) / (6 * np.sum(d ** 2) ** 1.5))
    z0 = float(norm.ppf(share))
    z = norm.ppf([(1 - LEVEL) / 2, (1 + LEVEL) / 2])
    levels = norm.cdf(z0 + (z0 + z) / (1 - a * (z0 + z)))
    return {"interval": [float(v) for v in np.percentile(draws, 100 * levels)], "z0": z0, "acceleration": a,
            "levels": [float(v) for v in levels], "unstable": [bool(levels[0] < UNSTABLE), bool(levels[1] > 1 - UNSTABLE)]}


def side(interval: list[float]) -> str:
    if interval[0] > 0:
        return "above 0"
    return "below 0" if interval[1] < 0 else "includes 0"


def decide(routes: int, units: int, worst_missing: float, interval: list[float]) -> str:
    """H28 protocol: untested under 300 routes, under 2 units or over 20% missing; else by the interval's ends."""
    if routes < MIN_ROUTES or units < MIN_UNITS or worst_missing > MAX_MISSING:
        return "untested"
    if interval[0] > 0:
        return "replicates"
    return "reversed" if interval[1] < 0 else "not_shown"


def contrast(scored: dict, caption: str, rival: str, metric: str, n_routes: int, n_units: int) -> dict:
    diff = {k: row_score(s[caption][metric]) - row_score(s[rival][metric]) for k, s in scored.items()}
    cell = {"delta": float(diff["seed0"][0])}
    for k in ("seed0", "pair_and_seed", "pair_and_seed_tuple_order", "two_stage", "own", "own_pair_and_seed",
              "own_two_stage", *[f"{m}seed{s}" for s in MC_SEEDS[1:] for m in ("", "pair_and_seed_", "two_stage_")]):
        cell[k] = percentile(diff[k])
        assert abs(diff[k][0] - cell["delta"]) < 1e-15, k
    cell["bca"] = bca(cell["delta"], diff["seed0"][1:], diff["jackknife"])
    cell["bca_strict_share"] = bca(cell["delta"], diff["seed0"][1:], diff["jackknife"], strict=True)
    cell["bca_own"] = bca(cell["delta"], diff["own"][1:], diff["jackknife"])
    ends = np.array([cell[f"seed{s}"] for s in MC_SEEDS])
    cell["mc_range"] = [float(np.ptp(ends[:, 0])), float(np.ptp(ends[:, 1]))]
    cell["mc_sd_1_5"] = [float(ends[1:, 0].std(ddof=1)), float(ends[1:, 1].std(ddof=1))]
    cell["mc_words"] = sorted({decide(n_routes, n_units, 0.0, list(e)) for e in ends})
    methods = {"percentile": cell["seed0"], "bca": cell["bca"]["interval"], "pair_and_seed": cell["pair_and_seed"],
               "two_stage": cell["two_stage"]}
    cell["sides"] = {m: side(v) for m, v in methods.items()}
    cell["words"] = {m: decide(n_routes, n_units, 0.0, v) for m, v in methods.items()}
    cell["beyond_mc"] = {m: [abs(v[i] - cell["seed0"][i]) > cell["mc_range"][i] for i in (0, 1)] for m, v in methods.items()}
    later = MC_SEEDS[1:]
    streams = {"percentile": [cell[f"seed{s}"] for s in MC_SEEDS],
               "bca": [cell["bca"]["interval"]] + [bca(cell["delta"], diff[f"seed{s}"][1:], diff["jackknife"])["interval"]
                                                    for s in later],
               "pair_and_seed": [cell["pair_and_seed"]] + [cell[f"pair_and_seed_seed{s}"] for s in later],
               "two_stage": [cell["two_stage"]] + [cell[f"two_stage_seed{s}"] for s in later]}
    cell["streams"] = {m: {"intervals": v, "range": np.ptp(np.array(v), axis=0).tolist(),
                           "words": sorted({decide(n_routes, n_units, 0.0, e) for e in v})} for m, v in streams.items()}
    return cell


def per_run_detail(scored0: dict, groups_by_run: list[list[frozenset[int]]], gaps: list[set[int]], units: list[str],
                   weights: np.ndarray) -> dict:
    """Per caption run at the full pool: each unit's best match at top-5 and top-10 and the position of the best group."""
    out = {}
    for r, groups in enumerate(groups_by_run):
        j = jaccards(groups, gaps, weights[:1])[0]  # (groups, units)
        out[r] = {u: {"top5": float(j[:5, k].max()), "top10": float(j[:, k].max()), "best_position": int(j[:, k].argmax()) + 1,
                      "top1": float(j[0, k])} for k, u in enumerate(units)}
    return out


def pool_result(name: str, pool_index: int) -> dict:
    res, axes, stem = POOLS[name]
    described = {m["route"] for m in json.loads((H28 / "mapping.json").read_text())["mapping"].values()}
    routes = load_routes(res, described)
    index = {r["id"]: i for i, r in enumerate(routes)}
    rule = unit_rule(routes)
    units = rule["primary"]
    gaps = gap_sets(routes, units)
    captions = caption_orders(H28 / f"axes-{stem}.json")
    rows = {"caption": captions["caption"], "caption_reversed": captions["caption_reversed"]}
    rows |= {row: rival_run(axes / f"{s}.json") for row, s in RIVALS.items()}
    weights = schemes(routes, pool_index)
    scored = {k: score_rows(rows, gaps, w, index) for k, w in weights.items()}
    s0 = scored["seed0"]
    n_routes, n_units = len(routes), len(units)
    out = {"routes": n_routes, "failing": sum(r["failed"] for r in routes), "pairs": int(weights["jackknife"].shape[0]),
           "pair_and_seed_clusters": len({(r["pair_key"], r["seed"]) for r in routes}), "units": units,
           "unit_counts": rule["counts"], "admitted": rule["admitted"],
           "stored_caption_order_is_size_then_name": captions["_stored_is_size_then_name"],
           "points": {m: {row: float(row_score(s0[row][m])[0]) for row in rows} for m in METRICS},
           "per_unit_median": {row: dict(zip(units, np.median(s0[row]["rank_averaged"][:, :, 0], axis=0).tolist())) for row in rows},
           "per_unit": {}, "median_run_tie": {}, "contrasts": {}}
    for m in METRICS:
        out["per_unit"][m] = {}
        for row in rows:
            split, tied = median_run_split(s0[row][m])
            out["per_unit"][m][row] = dict(zip(units, split.tolist()))
            out["median_run_tie"][f"{m}/{row}"] = tied
            out.setdefault("split_sum_error", 0.0)
            out["split_sum_error"] = max(out["split_sum_error"], abs(float(split.mean()) - out["points"][m][row]))
    for tie, caption in CAPTIONS.items():
        out["contrasts"][tie] = {rival: {m: contrast(scored, caption, rival, m, n_routes, n_units) for m in METRICS}
                                 for rival in RIVALS}
    out["per_run"] = {cap: per_run_detail(s0, [first_distinct(run, index) for run in rows[cap]], gaps, units,
                                          weights["seed0"]) for cap in CAPTIONS.values()}
    return out


def main() -> None:
    start = time.time()
    pools = {name: pool_result(name, i) for i, name in enumerate(POOLS)}
    out = {"label": "code audit r40, independent scorer for D48 (post hoc, descriptive)", "draws": DRAWS,
           "pools": pools, "seconds": round(time.time() - start, 1)}
    (HERE / "score.json").write_text(json.dumps(out, indent=1, default=str) + "\n")
    print(f"scored in {out['seconds']} s")


if __name__ == "__main__":
    main()
