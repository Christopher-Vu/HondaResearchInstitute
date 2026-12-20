"""D28: D27's printed numbers recomputed from the prose definitions alone.

Every definition follows protocol.md, "Definitions, from the prose". Nothing here imports or copies a scorer of this
repository. One command; writes results.json beside this file.
"""

import json
import re
import time
from dataclasses import dataclass
from itertools import combinations
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent

AXIS_BUDGET = 10
DRAWS = 2000
PERMUTATIONS = 2000
SIZE_GRID = (1, 2, 3, 5, 8, 12, 16, 24, 32, 48, 64, 96, 128)
SEEDS = tuple(range(20261219, 20261224))
SEED_SUFFIX = re.compile(r"-s\d+$")
RATIO_BAND = 0.02
SCORE_BAND = 0.002
EDGE_SLACK = 1e-12

POOLS = {
    "three": ("results/savio/f2d-h27/res3", "results/h27/axes3"),
    "h21b": ("results/h21/h21b", "results/h21/h21b/axes"),
    "two": ("results/h27", "results/h27/axes"),
}
ROW_FILES = {
    "m23": "m23",
    "m40": "m40",
    "j09": "j09",
    "query-mean": "query-mean",
    "img-mean-allseq": "img-mean-allseq",
    "B3-behaviour": "b3_behaviour",
    "B3-infraction": "b3_infraction",
}
PART_A_ROWS = ("m23", "m40", "B3-infraction", "B3-behaviour")
CONTRASTS = [(row, "B3-behaviour") for row in ROW_FILES if row != "B3-behaviour"] + [
    ("m23", "j09"),
    ("m23", "img-mean-allseq"),
    ("query-mean", "j09"),
    ("query-mean", "img-mean-allseq"),
    ("m40", "img-mean-allseq"),
    ("B3-infraction", "img-mean-allseq"),
]
PART_C_EXTRA = ("Animals", "Wall")


@dataclass
class Pool:
    ids: list
    failed: np.ndarray
    pairs: list
    pair_index: np.ndarray
    slices: dict
    counts: dict
    primary: list
    axes_dir: Path

    def units(self, names):
        return np.stack([self.slices[name] for name in names])

    def axes(self, row):
        return first_distinct_axes(self.axes_dir / f"{ROW_FILES[row]}.json", self.ids)


def unit_counts(manifest, failed):
    """Per type: failing and scored slice routes, failing and scored twin routes; and the failing slice."""
    types = sorted({gap for e in manifest for gap in e["practice_gaps"] + e["neighbourhood_of"]})
    counts, slices = {}, {}
    for gap in types:
        in_slice = np.array([e["role"] == "pilot_slice" and gap in e["practice_gaps"] for e in manifest])
        in_twin = np.array([e["role"] == "pilot_neighbourhood" and gap in e["neighbourhood_of"] for e in manifest])
        unit = gap.removeprefix("F2D_")
        counts[unit] = [int((in_slice & failed).sum()), int(in_slice.sum()),
                        int((in_twin & failed).sum()), int(in_twin.sum())]
        slices[unit] = in_slice & failed
    return counts, slices


def admitted(counts):
    """Slice fail rate at least 1.5 times the twins' rate, and at least 5 failing slice routes."""
    return sorted(u for u, (sf, sn, tf, tn) in counts.items() if sf >= 5 and sf * tn >= 1.5 * tf * sn)


def load_pool(name):
    routes_dir, axes_dir = (ROOT / part for part in POOLS[name])
    success = {}
    for line in (routes_dir / "routes.jsonl").read_text().splitlines():
        record = json.loads(line)
        success[record["id"]] = record["success"]
    manifest = [e for e in json.loads((routes_dir / "manifest.json").read_text()) if e["id"] in success]
    assert len(manifest) == len(success), name
    failed = np.array([not success[e["id"]] for e in manifest])
    keys = [SEED_SUFFIX.sub("", e["pair"]) for e in manifest]
    pairs = sorted(set(keys))
    counts, slices = unit_counts(manifest, failed)
    return Pool(
        ids=[e["id"] for e in manifest],
        failed=failed,
        pairs=pairs,
        pair_index=np.array([pairs.index(k) for k in keys]),
        slices=slices,
        counts=counts,
        primary=[u for u in admitted(counts) if u != "Wall"],
        axes_dir=axes_dir,
    )


def first_distinct_axes(path, ids):
    index = {route: i for i, route in enumerate(ids)}
    kept = []
    for axis in json.loads(path.read_text())["axes"]:
        members = frozenset(axis["rollouts"])
        if members not in kept:
            kept.append(members)
        if len(kept) == AXIS_BUDGET:
            break
    matrix = np.zeros((len(kept), len(ids)), dtype=bool)
    for row, members in enumerate(kept):
        matrix[row, [index[r] for r in members]] = True
    return matrix


def best_match(inter, union):
    """Rank-averaged and top-10 best match over the last axis (the axes, in rank order)."""
    jaccard = np.divide(inter, union, out=np.zeros(np.shape(inter)), where=union > 0)
    running = np.maximum.accumulate(jaccard, axis=-1)
    missing = AXIS_BUDGET - running.shape[-1]
    if missing > 0:
        running = np.concatenate([running, np.repeat(running[..., -1:], missing, axis=-1)], axis=-1)
    return running.mean(axis=-1), running[..., -1]


def row_scores(axes, units, weights):
    """axes (A, N), units (U, N), weights (D, N) -> rank-averaged and top-10, each (D, U)."""
    axis_weight = axes.astype(float) @ weights.T
    unit_weight = units.astype(float) @ weights.T
    inter = np.stack([(axes & unit).astype(float) @ weights.T for unit in units])
    union = axis_weight[None] + unit_weight[:, None] - inter
    return best_match(inter.transpose(2, 0, 1), union.transpose(2, 0, 1))


def floor_sizes(n):
    return sorted(s for s in set(SIZE_GRID) | {n // 10} if s >= 1 and AXIS_BUDGET * s <= n)


def permutations(rng, n):
    return rng.permuted(np.tile(np.arange(n), (PERMUTATIONS, 1)), axis=1)


def null_scores(weights, units, perms, sizes):
    """Null 2: per size, rank-averaged and top-10 of each permutation's 10 blocks, each (P, U).

    weights (n,) and units (U, n) cover the failing routes present; perms (P, n) orders them.
    """
    ordered = weights[perms]
    zero = np.zeros((len(perms), 1))
    cum = np.concatenate([zero, ordered.cumsum(axis=1)], axis=1)
    cum_unit = np.stack([np.concatenate([zero, (ordered * unit[perms]).cumsum(axis=1)], axis=1) for unit in units])
    unit_weight = units.astype(float) @ weights
    out = {}
    for s in sizes:
        edges = np.arange(AXIS_BUDGET + 1) * s
        axis_weight = np.diff(cum[:, edges], axis=1)
        inter = np.diff(cum_unit[:, :, edges], axis=2)
        union = axis_weight[None] + unit_weight[:, None, None] - inter
        rank, top = best_match(inter, union)
        out[s] = (rank.T, top.T)
    return out


def draw_floor(units, failed, weights, rng):
    """Rank-averaged floor of one bootstrap draw: failing routes present, weighted, best size in the draw."""
    present = failed & (weights > 0)
    n = int(present.sum())
    scores = null_scores(weights[present], units[:, present], permutations(rng, n), floor_sizes(n))
    return max(rank.mean() for rank, _ in scores.values())


def point_floor(pool, described, rng):
    """Full-pool floor per metric; best size by the mean over primary units; per-unit floors at it."""
    n = int(pool.failed.sum())
    units = pool.units(described)[:, pool.failed]
    scores = null_scores(np.ones(n), units, permutations(rng, n), floor_sizes(n))
    primary = np.array([u in pool.primary for u in described])
    out = {}
    for metric, slot in (("rank", 0), ("top10", 1)):
        joint = {s: per[slot][:, primary].mean(axis=1) for s, per in scores.items()}
        size = max(joint, key=lambda s: joint[s].mean())
        out[metric] = {
            "size": size,
            "value": float(joint[size].mean()),
            "p975": float(np.percentile(joint[size], 97.5)),
            "unit": {u: float(v) for u, v in zip(described, scores[size][slot].mean(axis=0))},
        }
    return out


def summary(values):
    rest = values[1:]
    return {"point": float(values[0]), "median": float(np.median(rest)),
            "lo": float(np.percentile(rest, 2.5)), "hi": float(np.percentile(rest, 97.5))}


def label(lo, hi, bar, band):
    if abs(lo - bar) <= band + EDGE_SLACK or abs(hi - bar) <= band + EDGE_SLACK:
        return "edge"
    if lo > bar + band:
        return "above"
    if hi < bar - band:
        return "below"
    return "includes"


def flatten(prefix, stats):
    return {f"{prefix}.{k}": v for k, v in stats.items()}


def best_axes(axes, unit):
    """Rank (1-based), size and unit routes held of the first axis reaching the unit's top-10 Jaccard."""
    inter = (axes & unit).sum(axis=1)
    union = (axes | unit).sum(axis=1)
    jaccard = np.divide(inter, union, out=np.zeros(len(axes)), where=union > 0)
    best = int(np.argmax(jaccard))
    return {"rank": best + 1, "size": int(axes[best].sum()), "held": int(inter[best]), "unit_failing": int(unit.sum())}


def part_a(pools, counts, seed):
    """Floor ratios per draw on both pools, and the paired difference."""
    numbers, facts, ratios = {}, {}, {}
    for p, name in enumerate(("three", "h21b")):
        pool = pools[name]
        units = pool.units(pool.primary)
        weights = np.vstack([np.ones(len(pool.ids)), counts[:, pool.pair_index].astype(float)])
        floor = point_floor(pool, pool.primary, np.random.default_rng([seed, p, 0]))
        floors = np.array([floor["rank"]["value"]] + [
            draw_floor(units, pool.failed, weights[b], np.random.default_rng([seed, p, b]))
            for b in range(1, DRAWS + 1)
        ])
        numbers.update(flatten(f"A.floor.{name}", summary(floors)))
        facts[f"A.floor.{name}.size"] = floor["rank"]["size"]
        for row in PART_A_ROWS:
            rank, _ = row_scores(pool.axes(row), units, weights)
            ratios[name, row] = rank.mean(axis=1) / floors
            numbers.update(flatten(f"A.{row}.{name}", summary(ratios[name, row])))
    for row in PART_A_ROWS:
        gap = summary(ratios["three", row] - ratios["h21b", row])
        numbers.update(flatten(f"A.{row}.gap", gap))
        three = summary(ratios["three", row])
        facts[f"A.{row}.three.label"] = label(three["lo"], three["hi"], 1.0, RATIO_BAND)
        facts[f"A.{row}.gap.label"] = label(gap["lo"], gap["hi"], 0.0, RATIO_BAND)
    return numbers, facts


def contrast_facts(scores, metric):
    """Separated and edge pairs among all row pairs, named higher point minus lower point."""
    separated, edge = [], []
    for a, b in combinations(sorted(scores), 2):
        high, low = (a, b) if scores[a][0] >= scores[b][0] else (b, a)
        stats = summary(scores[high] - scores[low])
        verdict = label(stats["lo"], stats["hi"], 0.0, SCORE_BAND)
        if verdict == "edge":
            edge.append(f"{high} - {low}")
        elif verdict != "includes":
            separated.append(f"{high} - {low}")
    return {f"B.{metric}.separated": sorted(separated), f"B.{metric}.edge": sorted(edge)}


def part_b(pool, counts, floor):
    numbers, facts = {}, {}
    units = pool.units(pool.primary)
    weights = np.vstack([np.ones(len(pool.ids)), counts[:, pool.pair_index].astype(float)])
    scores = {"rank": {}, "top10": {}}
    for row in ROW_FILES:
        rank, top = row_scores(pool.axes(row), units, weights)
        scores["rank"][row], scores["top10"][row] = rank.mean(axis=1), top.mean(axis=1)
    for metric, rows in scores.items():
        numbers[f"B.floor.{metric}.value"] = floor[metric]["value"]
        numbers[f"B.floor.{metric}.p975"] = floor[metric]["p975"]
        facts[f"B.floor.{metric}.size"] = floor[metric]["size"]
        for row, values in rows.items():
            numbers[f"B.{row}.{metric}.score"] = float(values[0])
            numbers[f"B.{row}.{metric}.ratio"] = float(values[0]) / floor[metric]["value"]
        for a, b in CONTRASTS:
            numbers.update(flatten(f"B.{a} - {b}.{metric}", summary(rows[a] - rows[b])))
        facts.update(contrast_facts(rows, metric))
    return numbers, facts


def part_c(pools, floor):
    """m23 per unit on three seeds, with H21b's and two seeds' per-unit scores beside it."""
    three = pools["three"]
    described = three.primary + list(PART_C_EXTRA)
    axes = three.axes("m23")
    rank, top = row_scores(axes, three.units(described), np.ones((1, len(three.ids))))
    total = sum(rank[0][i] for i, u in enumerate(described) if u in three.primary)
    numbers, facts = {}, {"C.joint_size": floor["rank"]["size"]}
    for i, unit in enumerate(described):
        unit_floor = floor["rank"]["unit"][unit]
        numbers[f"C.{unit}.score"] = float(rank[0][i])
        numbers[f"C.{unit}.top10"] = float(top[0][i])
        numbers[f"C.{unit}.floor"] = unit_floor
        numbers[f"C.{unit}.ratio"] = float(rank[0][i]) / unit_floor
        if unit in three.primary:
            numbers[f"C.{unit}.share"] = float(rank[0][i] / total)
        facts[f"C.{unit}.best"] = best_axes(axes, three.slices[unit])
    for name in ("h21b", "two"):
        pool = pools[name]
        other, _ = row_scores(pool.axes("m23"), pool.units(described), np.ones((1, len(pool.ids))))
        for i, unit in enumerate(described):
            numbers[f"C.{unit}.{name}"] = float(other[0][i])
    return numbers, facts


def run(seed, pools):
    three, h21b = pools["three"], pools["h21b"]
    assert three.pairs == h21b.pairs and len(three.pairs) == 100
    rng = np.random.default_rng(seed)
    counts = rng.multinomial(len(three.pairs), np.full(len(three.pairs), 1 / len(three.pairs)), size=DRAWS)
    numbers, facts = part_a(pools, counts, seed)
    described = three.primary + list(PART_C_EXTRA)
    floor = point_floor(three, described, np.random.default_rng([seed, 0, 0]))
    for part in (part_b(three, counts, floor), part_c(pools, floor)):
        numbers.update(part[0])
        facts.update(part[1])
    return numbers, facts


def pool_facts(pools):
    return {
        name: {
            "routes": len(pool.ids),
            "failing": int(pool.failed.sum()),
            "pairs": len(pool.pairs),
            "primary": pool.primary,
            "admitted": admitted(pool.counts),
            "counts": pool.counts,
        }
        for name, pool in pools.items()
    }


def main():
    pools = {name: load_pool(name) for name in POOLS}
    print(json.dumps({k: {f: v for f, v in d.items() if f != "counts"} for k, d in pool_facts(pools).items()}))
    runs = []
    for seed in SEEDS:
        start = time.time()
        runs.append(run(seed, pools))
        print(f"seed {seed}: {time.time() - start:.0f} s", flush=True)
    numbers, facts = runs[0]
    sigma = {k: float(np.std([r[0][k] for r in runs], ddof=1)) for k in numbers}
    unstable = sorted(k for k in facts if any(r[1][k] != facts[k] for r in runs))
    result = {
        "protocol": "31abe4ef",
        "seeds": list(SEEDS),
        "draws": DRAWS,
        "permutations": PERMUTATIONS,
        "pools": pool_facts(pools),
        "facts": facts,
        "facts_differing_across_seeds": {k: [r[1][k] for r in runs] for k in unstable},
        "numbers": numbers,
        "sigma": sigma,
        "runs": [r[0] for r in runs],
    }
    (HERE / "results.json").write_text(json.dumps(result, indent=1) + "\n")
    for key, value in numbers.items():
        print(f"{key:55s} {value:+.4f}  sd {sigma[key]:.4f}")
    print(json.dumps(facts, indent=1))


if __name__ == "__main__":
    main()
