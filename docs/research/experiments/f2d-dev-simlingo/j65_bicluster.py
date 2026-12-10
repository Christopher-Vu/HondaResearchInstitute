#!/usr/bin/env python3
"""j65: failing routes grouped together with the activation components they share (biclustering, exploratory, H21b).

    PYTHONPATH=src python docs/research/experiments/f2d-dev-simlingo/j65_bicluster.py CACHE_W50 FRAMES --output j65-source.json

Each failing route is m15's point: its window mean (`driving_queries` L8, last 50 frames) standardised, projected on
PCA 32 fitted on all routes, scores standardised (j59_topo.failing_clouds, as j56, j59 and j62). m15 and m23 group
these points by Ward on the whole 32-wide vector. A bicluster is a block of routes together with a subset of the
components on which they are alike, so two routes in one block may differ on every other component.

--method cocluster (j65): spectral co-clustering (Dhillon 2001, sklearn SpectralCoclustering) needs a non-negative
matrix, so each score is split into its positive and negative parts (64 columns, as j40's NMF input): a column is one
component in one direction. Co-clustering at k cuts the routes and the columns into k blocks at once, each route
block paired with one column block. A route's axis is its block; blocks at k = 2, 3, 5, continued to 10 distinct
axes (cache_methods.axes_from_partitions, A2). Every route is in exactly one block at each k.

Diagnostics (label-free): the co-membership distance between two routes is the number of the source's axes that hold
exactly one of them. Its Spearman correlation with the distance between route means (m15's points) says whether the
grouping collapses to m15 (above 0.9); the same quantity for Ward on the points (m15's own source) is the yardstick.
Reads activations and the pass/fail flag only.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
from pathlib import Path

import numpy as np
from scipy.cluster.hierarchy import fcluster, linkage
from scipy.spatial.distance import pdist
from scipy.stats import spearmanr
from sklearn.cluster import SpectralCoclustering

HERE = Path(__file__).parent


def load(name: str):
    spec = importlib.util.spec_from_file_location(name, HERE / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def split_signs(points: np.ndarray) -> np.ndarray:
    """Each column as two non-negative columns: its positive part, then (after all of them) its negative part."""
    return np.hstack([np.maximum(points, 0.0), np.maximum(-points, 0.0)])


def cocluster(matrix: np.ndarray, k: int, seed: int) -> tuple[np.ndarray, np.ndarray]:
    """Row and column labels of spectral co-clustering into k blocks. A tiny constant keeps empty rows or columns
    (all zero) from dividing by zero in the bistochastic scaling."""
    model = SpectralCoclustering(n_clusters=k, random_state=seed).fit(matrix + 1e-9)
    return model.row_labels_, model.column_labels_


def membership(axes: list[dict], ids: list[str]) -> np.ndarray:
    """Route x axis membership (0 or 1), routes in the order of `ids`."""
    index = {r: i for i, r in enumerate(ids)}
    out = np.zeros((len(ids), len(axes)))
    for j, axis in enumerate(axes):
        out[[index[r] for r in axis["rollouts"]], j] = 1.0
    return out


def comembership_distance(axes: list[dict], ids: list[str]) -> np.ndarray:
    """Condensed distance: for each pair of routes, how many axes hold exactly one of them."""
    return pdist(membership(axes, ids), metric="cityblock")


def column_names(labels: np.ndarray, width: int) -> list[list[str]]:
    """For each block, its columns as component numbers with a sign (+3 is component 3's positive part)."""
    name = lambda c: f"+{c}" if c < width else f"-{c - width}"
    return [[name(c) for c in np.flatnonzero(labels == b)] for b in range(int(labels.max()) + 1)]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("cache", type=Path, help="cache-w50.npz (m15's input, fits the PCA)")
    parser.add_argument("frames", type=Path, help="frames.npz (read only to share j59's loader)")
    parser.add_argument("--dims", type=int, default=32)
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--name", default="j65-cocluster")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    ids, failing, points, _ = load("j59_topo").failing_clouds(args.cache, args.frames, args.dims, args.seed)
    failing_ids = [ids[i] for i in np.flatnonzero(failing)]
    matrix = split_signs(points)
    columns = {}

    def partition(k: int) -> np.ndarray:
        rows, cols = cocluster(matrix, k, args.seed)
        columns[k] = column_names(cols, points.shape[1])
        return rows

    cm = load("cache_methods")
    axes = cm.axes_from_partitions(partition, failing, ids, args.name)[:10]
    tree = linkage(points, method="ward")
    ward = cm.axes_from_partitions(lambda k: fcluster(tree, t=k, criterion="maxclust"), failing, ids, "ward")[:10]
    mean_distance = pdist(points)
    rho = lambda a, b: round(float(spearmanr(a, b)[0]), 4)
    own, yardstick = comembership_distance(axes, failing_ids), comembership_distance(ward, failing_ids)
    diagnostics = {"spearman_comembership_with_mean_distance": rho(own, mean_distance),
                   "ward_yardstick_spearman_comembership_with_mean_distance": rho(yardstick, mean_distance),
                   "spearman_comembership_with_ward_comembership": rho(own, yardstick),
                   "routes_in_no_axis": int((membership(axes, failing_ids).sum(1) == 0).sum()),
                   "columns_per_block": {k: [len(c) for c in v] for k, v in columns.items()}}
    out = {"method": args.name, "settings": vars(args) | {"cache": str(args.cache), "frames": str(args.frames),
                                                          "output": str(args.output)},
           "diagnostics": diagnostics, "column_blocks": columns, "axes": axes}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps({"method": args.name, "diagnostics": diagnostics, "axes": [len(a["rollouts"]) for a in axes]}))


if __name__ == "__main__":
    main()
