#!/usr/bin/env python3
"""j153: failing routes grouped by the earth mover's distance between their frame histograms on a self-organising map.

    PYTHONPATH=src python src/discovery/j153_som.py CACHE_W50 FRAMES --m15 m15-source.json --m23 m23.json \
        --output j153-source.json

Every valid frame of every route (all 593, passing ones included; frames.npz `frames` at layer 8 of `driving_queries`,
the last `n_frames` of 50) is put in m15's space by j51's m15_frame_clouds, exactly as j123. A self-organising map
(Kohonen 1982, Biological Cybernetics 43:59-69; record verified 2026-12-19, body not read, cite audit r25) is fitted
on all those frames: a rectangular lattice of nodes, each with a weight vector in m15's space, trained by the batch
map (named here without a source). Weights start at distinct frames drawn with a fixed
seed; each epoch assigns every frame to its best-matching node and sets every node to the mean of the frames weighted
by a Gaussian of the lattice distance between the node and each frame's node. The Gaussian's width shrinks
geometrically from half the lattice's longer side to 1 node over a fixed number of epochs. No failure label enters
the fit.

Each failing route is the histogram of its valid frames (all of them, at most 50, as j123) over the map's nodes. Two
routes are as far apart as the exact earth mover's distance between their histograms, with ground cost the Euclidean
distance between nodes on the lattice, so frames on adjacent nodes count as close. This is the difference from the
flat codebooks of j108, j109 and j123: there, two different codewords are equally far apart. The transport problem is
solved exactly by linear programming on the two histograms' supports (scipy's HiGHS). Average linkage on the failing
routes' distances gives one tree, cut on m15's schedule (cache_methods.axes_from_partitions: cuts 2, 3, 5, then 6, 7,
... until 10 distinct axes, largest first within a cut). With `--linkage ward` (j154), Ward linkage runs instead on
the routes' classical multidimensional scaling coordinates (`classical_mds`), since Ward needs a Euclidean space and the
earth mover's distance on a 2-D lattice is not Euclidean in general.

Lattice size and epochs come from a label-free rule over a scout (`choose`), unless given. Reads activations and
pass/fail only.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
from scipy import sparse
from scipy.cluster.hierarchy import fcluster, linkage
from scipy.optimize import linprog
from scipy.spatial.distance import pdist, squareform
from scipy.stats import spearmanr

from discovery.j76_sfa import BUDGET, load
from discovery.j91_affinity import failing_only, m15_points
from discovery.j108_topics import codeword_use, quantiles
from discovery.j123_aib import comembership_with, route_clouds

SIGMA_END = 1.0
SCOUT_GRIDS = ((6, 6), (8, 8), (10, 10), (12, 12))
SCOUT_EPOCHS = (20, 50, 100)


def lattice(rows: int, cols: int) -> np.ndarray:
    """(nodes, 2) lattice coordinates, row-major."""
    return np.array([(r, c) for r in range(rows) for c in range(cols)], dtype=float)


def nearest_two(frames: np.ndarray, weights: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Best and second-best node per frame, and the distance to the best."""
    sq = (frames ** 2).sum(1)[:, None] - 2 * frames @ weights.T + (weights ** 2).sum(1)[None]
    order = np.argsort(sq, axis=1, kind="stable")[:, :2]
    best = order[:, 0]
    return best, order[:, 1], np.sqrt(np.maximum(sq[np.arange(len(frames)), best], 0.0))


def train_som(frames: np.ndarray, rows: int, cols: int, epochs: int, seed: int = 0) -> np.ndarray:
    """Batch self-organising map; returns the (rows * cols, dims) node weights."""
    grid = lattice(rows, cols)
    lattice_sq = squareform(pdist(grid, "sqeuclidean"))
    weights = frames[np.random.default_rng(seed).choice(len(frames), rows * cols, replace=False)].copy()
    start = max(rows, cols) / 2
    for t in range(epochs):
        sigma = start * (SIGMA_END / start) ** (t / max(epochs - 1, 1))
        best = nearest_two(frames, weights)[0]
        one_hot = sparse.csr_matrix((np.ones(len(frames)), (best, np.arange(len(frames)))),
                                    shape=(len(grid), len(frames)))
        neighbourhood = np.exp(-lattice_sq / (2 * sigma ** 2))
        weights = (neighbourhood @ (one_hot @ frames)) / (neighbourhood @ np.asarray(one_hot.sum(1)))
    return weights


def map_quality(frames: np.ndarray, weights: np.ndarray, rows: int, cols: int) -> dict:
    """Quantisation error (mean distance of a frame to its node), topographic error (share of frames whose two
    nearest nodes are not lattice neighbours, 8-neighbourhood) and the share of nodes that hold a frame."""
    best, second, distance = nearest_two(frames, weights)
    grid = lattice(rows, cols)
    apart = np.abs(grid[best] - grid[second]).max(1) > 1
    return {"quantisation_error": round(float(distance.mean()), 4), "topographic_error": round(float(apart.mean()), 4),
            "nodes_used": round(float(np.unique(best).size / len(grid)), 4)}


def histograms(clouds: list[np.ndarray], weights: np.ndarray) -> tuple[np.ndarray, list[np.ndarray]]:
    """(routes, nodes) share of each route's frames per node, and each route's node sequence."""
    codes = [nearest_two(c, weights)[0] for c in clouds]
    counts = np.stack([np.bincount(c, minlength=len(weights)) for c in codes])
    return counts / counts.sum(1, keepdims=True), codes


def emd(p: np.ndarray, q: np.ndarray, ground: np.ndarray) -> float:
    """Exact earth mover's distance between two histograms of equal mass, on their supports."""
    a, b = np.flatnonzero(p), np.flatnonzero(q)
    cost = ground[np.ix_(a, b)]
    if len(a) == 1:
        return float(cost[0] @ q[b])
    if len(b) == 1:
        return float(p[a] @ cost[:, 0])
    rows_sum = sparse.kron(sparse.eye(len(a)), np.ones((1, len(b))))
    cols_sum = sparse.kron(np.ones((1, len(a))), sparse.eye(len(b)))
    constraints = sparse.vstack([rows_sum, cols_sum]).tocsr()[:-1]  # the last one repeats the total mass
    result = linprog(cost.ravel(), A_eq=constraints, b_eq=np.r_[p[a], q[b]][:-1], bounds=(0, None), method="highs")
    if result.status != 0:
        raise SystemExit(f"j153: transport problem failed ({result.message})")
    return float(result.fun)


def emd_matrix(hists: np.ndarray, ground: np.ndarray) -> np.ndarray:
    n = len(hists)
    out = np.zeros((n, n))
    for i in range(n):
        for j in range(i + 1, n):
            out[i, j] = out[j, i] = emd(hists[i], hists[j], ground)
    return out


def classical_mds(distances: np.ndarray) -> tuple[np.ndarray, float]:
    """Torgerson's classical scaling: coordinates on every positive eigenvalue of -1/2 J D^2 J, and the share of the
    eigenvalues' absolute mass that is negative (0 when the distances are exactly Euclidean)."""
    n = len(distances)
    centring = np.eye(n) - 1.0 / n
    values, vectors = np.linalg.eigh(-0.5 * centring @ (distances ** 2) @ centring)
    keep = values > 1e-9 * np.abs(values).max()
    negative = float(-values[values < 0].sum() / np.abs(values).sum())
    return vectors[:, keep] * np.sqrt(values[keep]), negative


def partition_of(distances: np.ndarray, method: str):
    """partition(k) of the routes: average linkage on the distances, or Ward on their classical scaling coordinates."""
    if method == "average":
        return load("j51_swd").average_linkage_partition(distances)
    tree = linkage(classical_mds(distances)[0], method="ward")
    return lambda k: fcluster(tree, t=k, criterion="maxclust")


def som_axes(hists: np.ndarray, failing: np.ndarray, ids: list[str], name: str, ground: np.ndarray,
             method: str = "average"):
    """Axes of the failing routes from `method` linkage on their earth mover's distances; also the distances and
    partition(k)."""
    rows = np.flatnonzero(failing)
    distances = emd_matrix(hists[rows], ground)
    partition = partition_of(distances, method)
    axes = load("cache_methods").axes_from_partitions(partition, failing, ids, name, budget=BUDGET)
    return axes[:BUDGET], distances, partition


def source(clouds, failing, ids, name: str, rows: int, cols: int, epochs: int, seed: int = 0,
           method: str = "average"):
    """Map on every route's frames, then the failing routes' histograms grouped by earth mover's distance."""
    weights = train_som(np.concatenate(clouds), rows, cols, epochs, seed)
    hists, codes = histograms(clouds, weights)
    return som_axes(hists, failing, ids, name, squareform(pdist(lattice(rows, cols))), method), weights, hists, codes


def scout(clouds: list[np.ndarray], failing: np.ndarray, grids=SCOUT_GRIDS, epochs=SCOUT_EPOCHS) -> list[dict]:
    """Map quality and node use per lattice and epoch count, seed 0, fitted on every route's frames."""
    frames, rows = np.concatenate(clouds), np.flatnonzero(failing)
    out = []
    for r, c in grids:
        for e in epochs:
            weights = train_som(frames, r, c, e)
            codes = [nearest_two(clouds[i], weights)[0] for i in rows]
            routes_per_node = np.bincount(np.concatenate([np.unique(x) for x in codes]), minlength=r * c)
            out.append({"grid": [r, c], "epochs": e} | map_quality(frames, weights, r, c) | {
                "nodes_used_by_failing": round(float((routes_per_node > 0).mean()), 4),
                "failing_routes_per_node_median": float(np.median(routes_per_node))})
    return out


def choose(rows: list[dict]) -> dict:
    """The label-free rule, fixed before the scout ran. Per lattice, epochs = the fewest whose quantisation error is
    within 1% of the most epochs' and whose topographic error is within 0.02 of it. Lattice = the largest whose
    failing routes use at least 90% of its nodes, whose median node holds frames of at least 5 failing routes, and
    whose topographic error is at most the smallest lattice's + 0.05. None passing means the family stops."""
    picks = []
    for grid in sorted({tuple(r["grid"]) for r in rows}):
        runs = sorted((r for r in rows if tuple(r["grid"]) == grid), key=lambda r: r["epochs"])
        last = runs[-1]
        picks.append(next(r for r in runs if r["quantisation_error"] <= 1.01 * last["quantisation_error"]
                          and abs(r["topographic_error"] - last["topographic_error"]) <= 0.02))
    smallest = picks[0]["topographic_error"]
    passing = [p for p in picks if p["nodes_used_by_failing"] >= 0.9 and p["failing_routes_per_node_median"] >= 5
               and p["topographic_error"] <= smallest + 0.05]
    if not passing:
        raise SystemExit("j153: no lattice passes the label-free rule; the family stops")
    return max(passing, key=lambda p: p["grid"][0] * p["grid"][1])


def mds_summary(distances: np.ndarray) -> dict:
    """How far the distances are from Euclidean: dimensions kept by classical scaling, the negative eigenvalue share,
    and the Spearman of the coordinates' Euclidean distances with the distances."""
    coords, negative = classical_mds(distances)
    return {"dimensions": int(coords.shape[1]), "negative_eigenvalue_share": round(negative, 4),
            "spearman_with_distance": round(float(spearmanr(pdist(coords), squareform(distances))[0]), 4)}


def cut_summary(partition, n: int, cuts=range(2, 13)) -> list[dict]:
    out = []
    for k in cuts:
        sizes = sorted(np.bincount(np.asarray(partition(k)))[1:].tolist(), reverse=True)
        out.append({"k": k, "sizes": [s for s in sizes if s], "groups_of_1_or_2": sum(0 < s <= 2 for s in sizes)})
    assert all(sum(c["sizes"]) == n for c in out)
    return out


def flat_control(hists: np.ndarray, failing: np.ndarray, ids: list[str], distances: np.ndarray, axes: list[dict],
                 method: str):
    """Report only: the same histograms with every pair of distinct nodes equally far apart (total variation, the
    earth mover's distance under a 0/1 ground cost), grouped the same way. Shows what the lattice adds."""
    rows = np.flatnonzero(failing)
    flat = squareform(pdist(hists[rows], "cityblock")) / 2
    partition = partition_of(flat, method)
    flat_axes = load("cache_methods").axes_from_partitions(partition, failing, ids, "flat", budget=BUDGET)[:BUDGET]
    j71, failing_ids = load("j71_motifs"), [ids[i] for i in rows]
    return {"spearman_emd_with_total_variation": round(float(spearmanr(squareform(distances), squareform(flat))[0]), 4),
            "flat_axis_sizes": [len(a["rollouts"]) for a in flat_axes],
            "flat_groups_of_1_or_2_at_cuts_2_to_12": [c["groups_of_1_or_2"] for c in cut_summary(partition, len(rows))],
            "axes_best_match_in_flat": [round(v, 2) for v in j71.best_match(axes, flat_axes)],
            "spearman_comembership_with_flat_comembership": comembership_with(axes, flat_axes, failing_ids)}


def stability(clouds, failing, ids, axes, rows: int, cols: int, epochs: int, method: str, seeds: int = 5) -> dict:
    """Best-match Jaccard of the axes to those from random 80% subsamples of the failing routes (passing routes kept,
    map refitted on the kept routes' frames), on the kept failing routes; and to those from map seeds 1 and 2."""
    j71, fail_rows = load("j71_motifs"), np.flatnonzero(failing)
    sub = []
    for seed in range(1, seeds + 1):
        drop = set(np.random.default_rng(seed).choice(fail_rows, len(fail_rows) - int(0.8 * len(fail_rows)),
                                                      replace=False).tolist())
        keep = [i for i in range(len(ids)) if i not in drop]
        again = source([clouds[i] for i in keep], failing[keep], [ids[i] for i in keep], "sub", rows, cols, epochs,
                       method=method)
        sub.append(j71.best_match(axes, again[0][0], {ids[i] for i in keep if failing[i]}))
    by_seed = [j71.best_match(axes, source(clouds, failing, ids, "seed", rows, cols, epochs, s, method)[0][0])
               for s in (1, 2)]
    return {"subsample_per_axis_median": [round(float(v), 2) for v in np.median(sub, axis=0)],
            "subsample_median": round(float(np.median(sub)), 3),
            "map_seed_per_axis": [[round(v, 2) for v in s] for s in by_seed],
            "map_seed_median": round(float(np.median(by_seed)), 3)}


def sensitivity(clouds, failing, ids, axes, ward, chosen: list[int], epochs: int, method: str) -> list[dict]:
    """Report only: the source at the scout's other lattices, at the chosen epochs, against the chosen axes and m15's."""
    j71, out = load("j71_motifs"), []
    for r, c in (g for g in SCOUT_GRIDS if list(g) != list(chosen)):
        (other, _, partition), _, _, _ = source(clouds, failing, ids, f"grid{r}x{c}", r, c, epochs, method=method)
        out.append({"grid": [r, c], "axis_sizes": [len(a["rollouts"]) for a in other],
                    "groups_of_1_or_2_at_cuts_2_to_12": [x["groups_of_1_or_2"]
                                                         for x in cut_summary(partition, int(failing.sum()))],
                    "chosen_axes_best_match_here": [round(v, 2) for v in j71.best_match(axes, other)],
                    "m15_best_match_here": [round(v, 2) for v in j71.best_match(ward, other)]})
    return out


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("cache", type=Path, help="cache-w50.npz (m15's input; fits the frame projection)")
    parser.add_argument("frames", type=Path, help="frames.npz (per-frame layers 5, 8, 10, 20, last 50 frames)")
    parser.add_argument("--m15", type=Path, required=True, help="m15-source.json, which Ward on the points must reproduce")
    parser.add_argument("--m23", type=Path, required=True, help="m23.json, for the co-membership check")
    parser.add_argument("--grid", type=int, nargs=2, help="lattice rows and columns (default: the label-free rule)")
    parser.add_argument("--epochs", type=int, help="training epochs (default: the label-free rule)")
    parser.add_argument("--linkage", choices=("average", "ward"), default="average",
                        help="average linkage on the distances, or Ward on their classical scaling coordinates (j154)")
    parser.add_argument("--name", default="j153-som")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    cm, j71 = load("cache_methods"), load("j71_motifs")
    ids, failing, points = m15_points(args.cache)
    cloud_ids, cloud_failing, cloud_points, clouds = route_clouds(args.cache, args.frames)
    if cloud_ids != ids or not np.array_equal(cloud_failing, failing):
        raise SystemExit("j153: frames and the window cache disagree on routes or outcomes")
    gap = float(np.abs(cloud_points - points).max())
    if gap > 1e-3:
        raise SystemExit(f"j153: the frame space's route points are not m15's points (max gap {gap})")
    ward = cm.axes_from(points, failing, ids, "ward")[:BUDGET]
    if [set(a["rollouts"]) for a in ward] != [set(a["rollouts"]) for a in json.loads(args.m15.read_text())["axes"]]:
        raise SystemExit("j153: Ward on these points does not reproduce m15-source.json")
    scouted = scout(clouds, failing)
    picked = choose(scouted)
    rows_, cols_ = args.grid or picked["grid"]
    epochs = args.epochs or picked["epochs"]
    (axes, distances, partition), weights, hists, codes = source(clouds, failing, ids, args.name, rows_, cols_, epochs,
                                                                 method=args.linkage)
    fail_rows = np.flatnonzero(failing)
    failing_points, failing_ids = failing_only(points, failing, ids)
    counts = np.stack([np.bincount(c, minlength=len(weights)) for c in codes])
    m23 = json.loads(args.m23.read_text())["axes"]
    checks = {"ward_reproduces_m15_source": True, "frame_space_max_gap_to_m15_points": round(gap, 6),
              "frames_all_routes": int(counts.sum()), "frames_failing": int(counts[fail_rows].sum()),
              "scout": scouted, "rule_pick": {"grid": picked["grid"], "epochs": picked["epochs"]},
              "grid": [rows_, cols_], "epochs": epochs} | map_quality(np.concatenate(clouds), weights, rows_, cols_) | {
        f"failing_{k}": v for k, v in codeword_use(counts[fail_rows], [codes[i] for i in fail_rows]).items()} | {
        "emd_quantiles": quantiles(squareform(distances)),
        "spearman_emd_with_m15_distance": round(float(spearmanr(squareform(distances), pdist(failing_points))[0]), 4),
        "classical_scaling": mds_summary(distances),
        "cuts": cut_summary(partition, len(fail_rows)), "axes": len(axes),
        "best_match_to_m15": [round(v, 2) for v in j71.best_match(axes, ward)],
        "m15_best_match_in_source": [round(v, 2) for v in j71.best_match(ward, axes)],
        "m15_axis_sizes": [len(a["rollouts"]) for a in ward]} | j71.comembership_checks(
        axes, ward, failing_ids, failing_points) | {
        "spearman_comembership_with_m23_comembership": comembership_with(axes, m23, failing_ids),
        "flat_codebook_control_report_only": flat_control(hists, failing, ids, distances, axes, args.linkage)} | (
        stability(clouds, failing, ids, axes, rows_, cols_, epochs, args.linkage)) | {
        "grid_sensitivity_report_only": sensitivity(clouds, failing, ids, axes, ward, [rows_, cols_], epochs,
                                                    args.linkage)}
    out = {"method": args.name, "settings": vars(args) | {
        "cache": str(args.cache), "frames": str(args.frames), "m15": str(args.m15), "m23": str(args.m23),
        "output": str(args.output), "grid": [rows_, cols_], "epochs": epochs, "map_seed": 0, "sigma_end": SIGMA_END,
        "ground_cost": "Euclidean lattice distance", "linkage": args.linkage,
        "cache_keys": "cache-w50.npz route_id, meta (success), driving_queries[:, 1 (window), 8]; frames.npz route_id, "
                      "meta, site, layers, frames[:, layers.index(8), 50 - n_frames:]"},
        "diagnostics": checks, "axes": axes}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps({"method": args.name, "diagnostics": checks}))


if __name__ == "__main__":
    main()
