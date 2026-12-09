#!/usr/bin/env python3
"""j59: failing routes grouped by the persistent homology of their frame clouds (exploratory, H21b).

    PYTHONPATH=src python docs/research/experiments/f2d-dev-simlingo/j59_topo.py CACHE_W50 FRAMES --output j59-source.json

Each failing route is the cloud of its valid frames (the last W frames at most) in m15's PCA 32, exactly as j51 and
j56 (j51_swd.m15_frame_clouds). Its Vietoris-Rips persistence is computed in 0 and 1 dimensions: H0 bars are the
merge heights of single linkage (the minimum spanning tree's edges), so they read how the cloud breaks into branches
and clumps; H1 bars come from reducing the triangle boundary matrix over Z/2 (the standard algorithm, Edelsbrunner,
Letscher and Zomorodian 2002), so they read loops. No persistence library is installed (ripser, gudhi and giotto-tda
were checked on 2026-12-09), so this is a small numpy version. Triangles are built only up to the enclosing radius
(min over points of the largest distance from that point): there the complex is a cone, so every loop has died, which
the code asserts. Persistence reads only pairwise distances, so it is blind to where the route sits (m15's input).

Each diagram becomes a persistence landscape (Bubenik 2015, JMLR 16:77-102): its first --layers landscape functions
sampled at --grid radii from 0 to the largest finite death over all failing routes. The H0 and H1 blocks are each
centred and scaled to unit total variance (j56's equal_blocks) and put side by side; the distance is Euclidean, so
Ward linkage (m15's and m23's) is exact. Ward on the failing routes at k = 2, 3, 5, continued to 10 distinct axes
(cache_methods.axes_from_partitions, A2), largest first within a k. j60 (--with-point) puts m15's point beside the
landscapes, each block centred and scaled to unit total variance, as j57 did for the DMD operator. j61 (--with-point
--loops-only) keeps only the H1 block beside the point. Reads activations and the pass/fail flag only.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
from pathlib import Path

import numpy as np
from scipy.cluster.hierarchy import fcluster, linkage
from scipy.spatial.distance import pdist, squareform
from scipy.stats import spearmanr

LAYER = 8
HERE = Path(__file__).parent


def load(name: str):
    spec = importlib.util.spec_from_file_location(name, HERE / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def rips_persistence(dist: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Rips persistence of one distance matrix: finite H0 deaths (all born at 0, ascending, n - 1 of them) and the H1
    bars (birth, death) of positive length. Edges are ordered by length, ties by index; Kruskal's union-find marks the
    edges that merge components (H0), the rest open loops, and triangles up to the enclosing radius close them."""
    n = len(dist)
    rows, cols = np.triu_indices(n, 1)
    order = np.lexsort((np.arange(len(rows)), dist[rows, cols]))
    lengths = dist[rows, cols][order]
    rank = np.zeros((n, n), dtype=np.int64)
    rank[rows[order], cols[order]] = np.arange(len(order))
    rank = rank + rank.T
    parent = list(range(n))

    def root(a: int) -> int:
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a

    merging = set()
    for r, (a, b) in enumerate(zip(rows[order], cols[order])):
        ra, rb = root(int(a)), root(int(b))
        if ra != rb:
            parent[ra] = rb
            merging.add(r)
    radius = dist.max(1).min()
    i, j, k = np.array([(a, b, c) for a in range(n) for b in range(a + 1, n) for c in range(b + 1, n)]).reshape(-1, 3).T
    faces = np.stack([rank[i, j], rank[i, k], rank[j, k]], 1)
    top = faces.max(1)
    faces, top = faces[lengths[top] <= radius], top[lengths[top] <= radius]
    pivots, bars = {}, []
    for t in np.lexsort((np.arange(len(top)), top)):
        column = sum(1 << int(f) for f in faces[t])
        while column:
            low = column.bit_length() - 1
            if low not in pivots:
                pivots[low] = column
                if lengths[top[t]] > lengths[low]:
                    bars.append((lengths[low], lengths[top[t]]))
                break
            column ^= pivots[low]
    open_loops = [r for r in range(len(order)) if lengths[r] < radius and r not in merging and r not in pivots]
    if open_loops:
        raise AssertionError(f"j59: {len(open_loops)} loops alive at the enclosing radius")
    return np.sort(lengths[sorted(merging)]), np.array(bars, dtype=np.float64).reshape(-1, 2)


def landscape(bars: np.ndarray, grid: np.ndarray, layers: int) -> np.ndarray:
    """First `layers` persistence landscape functions sampled on `grid`, flattened (layers * len(grid))."""
    tents = np.maximum(0.0, np.minimum(grid[None] - bars[:, :1], bars[:, 1:] - grid[None]))
    tents = -np.sort(-tents, axis=0)
    out = np.zeros((layers, len(grid)))
    out[:min(layers, len(tents))] = tents[:layers]
    return out.ravel()


def failing_clouds(cache_path: Path, frames_path: Path, dims: int, seed: int):
    """Route ids, the failing mask, and each failing route's m15 point and frame cloud (j51_swd.m15_frame_clouds)."""
    with np.load(cache_path) as cache:
        ids = cache["route_id"].tolist()
        failing = np.array([not json.loads(m)["success"] for m in cache["meta"]])
        window = cache["driving_queries"][:, 1, LAYER].astype(np.float32)  # m15 fits in float32
    with np.load(frames_path) as f:
        if f["route_id"].tolist() != ids:
            raise SystemExit("j59: frames.npz and the window cache list routes in a different order")
        frames = f["frames"][:, [int(v) for v in f["layers"]].index(LAYER)].astype(np.float64)
        n_frames = f["n_frames"]
    points, clouds = load("j51_swd").m15_frame_clouds(window, frames, n_frames, dims, seed)
    return ids, failing, points[failing], [clouds[i] for i in np.flatnonzero(failing)]


def topo_features(clouds: list[np.ndarray], layers: int, grid: int, loops_only: bool = False):
    """H0 and H1 landscapes of each cloud, as equal-weight blocks (j56's equal_blocks), or H1's alone; also the diagrams."""
    diagrams = [rips_persistence(squareform(pdist(c))) for c in clouds]
    h0 = [np.column_stack([np.zeros(len(deaths)), deaths]) for deaths, _ in diagrams]
    h1 = [bars for _, bars in diagrams]
    blocks = []
    for dimension in (h1,) if loops_only else (h0, h1):
        radii = np.linspace(0.0, max(float(b[:, 1].max()) for b in dimension if len(b)), grid)
        blocks.append(np.stack([landscape(b, radii, layers) for b in dimension]))
    return load("j56_dmd").equal_blocks(*blocks), h0, h1


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("cache", type=Path, help="cache-w50.npz (m15's input, fits the PCA)")
    parser.add_argument("frames", type=Path, help="frames.npz (per-frame L8, last 50 frames)")
    parser.add_argument("--dims", type=int, default=32)
    parser.add_argument("--layers", type=int, default=5)
    parser.add_argument("--grid", type=int, default=50)
    parser.add_argument("--with-point", action="store_true", help="j60: m15's point beside the landscapes, equal weight")
    parser.add_argument("--loops-only", action="store_true", help="j61: the H1 landscape block alone, no H0 block")
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--name", default="j59-rips-ward")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    ids, failing, points, clouds = failing_clouds(args.cache, args.frames, args.dims, args.seed)
    features, h0, h1 = topo_features(clouds, args.layers, args.grid, args.loops_only)
    topology = pdist(features)
    if args.with_point:
        features = load("j56_dmd").equal_blocks(points, features)
    tree = linkage(features, method="ward")
    axes = load("cache_methods").axes_from_partitions(lambda k: fcluster(tree, t=k, criterion="maxclust"), failing,
                                                      ids, args.name)[:10]
    distances = pdist(features)
    spread = np.array([np.sqrt(((c - c.mean(0)) ** 2).sum(1).mean()) for c in clouds])
    longest = [float((b[:, 1] - b[:, 0]).max()) if len(b) else 0.0 for b in h1]
    diagnostics = {"spearman_with_mean_distance": round(float(spearmanr(distances, pdist(np.stack([c.mean(0) for c in clouds])))[0]), 4),
                   "spearman_with_topology_distance": round(float(spearmanr(distances, topology)[0]), 4),
                   "spearman_with_spread_difference": round(float(spearmanr(distances, pdist(spread[:, None]))[0]), 4),
                   "median_distance": round(float(np.median(distances)), 4),
                   "median_frames": float(np.median([len(c) for c in clouds])),
                   "median_cloud_rms": round(float(np.median(spread)), 3),
                   "median_h0_largest_death": round(float(np.median([b[-1, 1] for b in h0])), 3),
                   "median_h1_bars": float(np.median([len(b) for b in h1])),
                   "share_without_h1": round(float(np.mean([len(b) == 0 for b in h1])), 4),
                   "median_h1_longest_lifetime": round(float(np.median(longest)), 3)}
    out = {"method": args.name, "settings": vars(args) | {"cache": str(args.cache), "frames": str(args.frames),
                                                          "output": str(args.output)},
           "diagnostics": diagnostics, "axes": axes}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps({"method": args.name, "diagnostics": diagnostics, "axes": [len(a["rollouts"]) for a in axes]}))


if __name__ == "__main__":
    main()
