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
sklearn scales the matrix as D_r^-1/2 X D_c^-1/2 (row and column sums D_r, D_c) and divides the row singular vectors
by sqrt(D_r) again before k-means. That does not make the grouping blind to a route's size: on H21b's failing routes,
rescaling every route to unit mass gives adjusted Rand index -0.04, 0.03 and 0.32 against the original partition at
k = 2, 3, 5, while other seeds and a global rescaling give 0.97 to 1.00 (cite audit r28, 2026-12-20, measured).

--method plaid (j66): a plaid layer search (Lazzeroni and Owen 2002; binary least squares as Turner et al. 2005) on the
same sign-split matrix minus its grand mean (a constant background; no route effect is removed, so a route's size is
kept; j66's reason said co-clustering's scaling drops size, which cite audit r28 found it does not, see above).
A layer is a block of routes and columns with one constant excess mu > 0.
It is grown from one start per route (that route's high-side columns, and the routes whose mean over them is above
half the route's own; a start from the leading singular pair of the residual gave a diffuse block that the release
rule emptied, so no layer, on H21b and on its shuffles) and the best by importance is kept. Growing alternates: a route joins if its mean
over the block's columns exceeds mu / 2 (adding the layer lowers its squared residual), a column likewise over the
block's routes, and at each update a route or column whose block residual is above 30% of its block sum of squares is
dropped (release 0.7, biclust's default; biclust instead prunes in a separate phase after its membership updates
and divides each sum by its degrees of freedom, R/plaid.r, checked by cite audit r28). A layer is kept if its
importance |R| |C| mu^2 exceeds that of a layer fitted on
each of 3 shuffles of the residual; then mu is subtracted on the block and the next layer is fitted, up to 10. A route
may be in several layers or none; an axis is one layer's routes, in the order the layers were fitted.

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
    (all zero) from dividing by zero in the row and column scaling D_r^-1/2 X D_c^-1/2 (sklearn's _scale_normalize;
    named "bistochastic" here until cite audit r28, but bistochastic scaling is SpectralBiclustering's option)."""
    model = SpectralCoclustering(n_clusters=k, random_state=seed).fit(matrix + 1e-9)
    return model.row_labels_, model.column_labels_


def high_side(values: np.ndarray) -> np.ndarray:
    """Mask of the upper group of the best two-group split of one-dimensional values (exact 1-D 2-means)."""
    order = np.sort(values)
    costs = [order[:i].var() * i + order[i:].var() * (len(order) - i) for i in range(1, len(order))]
    return values >= order[1 + int(np.argmin(costs))]


def update(z: np.ndarray, members: np.ndarray, other: np.ndarray, release: float) -> np.ndarray:
    """One side's new members (rows of z; pass z.T for columns) given the other side: those whose mean over the
    other side's members exceeds mu / 2, then only those the layer fits to at least `release` of their sum of squares."""
    block = z[:, other]
    mu = z[np.ix_(members, other)].mean()
    joined = block.mean(1) > mu / 2
    fit = 1 - ((block - mu) ** 2).sum(1) / np.maximum((block ** 2).sum(1), 1e-12)
    return joined & (fit >= release)


def grow_layer(z: np.ndarray, rows: np.ndarray, cols: np.ndarray, release: float, iterations: int = 50):
    """Alternate the route and column updates from a start until stable. Returns (rows, cols, mu) or None."""
    for _ in range(iterations):
        if rows.sum() < 2 or cols.sum() < 2 or z[np.ix_(rows, cols)].mean() <= 0:
            return None
        new_rows = update(z, rows, cols, release)
        if new_rows.sum() < 2:
            return None
        new_cols = update(z.T, cols, new_rows, release)
        if np.array_equal(new_rows, rows) and np.array_equal(new_cols, cols):
            break
        rows, cols = new_rows, new_cols
    if rows.sum() < 2 or cols.sum() < 2:
        return None
    return rows, cols, float(z[np.ix_(rows, cols)].mean())


def fit_layer(z: np.ndarray, release: float):
    """The best layer, by importance |R| |C| mu^2, over one start per route: its high-side columns, and the routes whose
    mean over them exceeds half its own. Returns (layer or None, importance)."""
    best, best_importance = None, 0.0
    for i in range(len(z)):
        cols = high_side(z[i])
        rows = z[:, cols].mean(1) > z[i, cols].mean() / 2
        layer = grow_layer(z, rows, cols, release)
        if layer and layer[0].sum() * layer[1].sum() * layer[2] ** 2 > best_importance:
            best, best_importance = layer, layer[0].sum() * layer[1].sum() * layer[2] ** 2
    return best, best_importance


def plaid(matrix: np.ndarray, layers: int = 10, release: float = 0.7, shuffles: int = 3, seed: int = 0):
    """Plaid layers (rows mask, columns mask, mu) on the matrix minus its grand mean, each kept only while its
    importance beats every shuffle of the current residual."""
    rng = np.random.default_rng(seed)
    z = matrix - matrix.mean()
    out = []
    for _ in range(layers):
        layer, importance = fit_layer(z, release)
        null = max(fit_layer(rng.permutation(z.ravel()).reshape(z.shape), release)[1] for _ in range(shuffles))
        if layer is None or importance <= null:
            break
        rows, cols, mu = layer
        z[np.ix_(rows, cols)] -= mu
        out.append(layer)
    return out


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
    parser.add_argument("--method", choices=("cocluster", "plaid"), default="cocluster")
    parser.add_argument("--dims", type=int, default=32)
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--name")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    args.name = args.name or {"cocluster": "j65-cocluster", "plaid": "j66-plaid"}[args.method]
    ids, failing, points, _ = load("j59_topo").failing_clouds(args.cache, args.frames, args.dims, args.seed)
    failing_ids = [ids[i] for i in np.flatnonzero(failing)]
    matrix = split_signs(points)
    columns = {}

    def partition(k: int) -> np.ndarray:
        rows, cols = cocluster(matrix, k, args.seed)
        columns[k] = column_names(cols, points.shape[1])
        return rows

    cm = load("cache_methods")
    if args.method == "cocluster":
        axes = cm.axes_from_partitions(partition, failing, ids, args.name)[:10]
    else:
        layers = plaid(matrix, seed=args.seed)
        axes = [{"name": f"{args.name} layer {i + 1}", "rollouts": sorted(failing_ids[r] for r in np.flatnonzero(rows))}
                for i, (rows, _, _) in enumerate(layers)]
        columns = {f"layer {i + 1}": [column_names(cols.astype(int), points.shape[1])[1], round(mu, 3)]
                   for i, (_, cols, mu) in enumerate(layers)}
    tree = linkage(points, method="ward")
    ward = cm.axes_from_partitions(lambda k: fcluster(tree, t=k, criterion="maxclust"), failing, ids, "ward")[:10]
    mean_distance = pdist(points)
    rho = lambda a, b: round(float(spearmanr(a, b)[0]), 4)
    own, yardstick = comembership_distance(axes, failing_ids), comembership_distance(ward, failing_ids)
    diagnostics = {"spearman_comembership_with_mean_distance": rho(own, mean_distance),
                   "ward_yardstick_spearman_comembership_with_mean_distance": rho(yardstick, mean_distance),
                   "spearman_comembership_with_ward_comembership": rho(own, yardstick),
                   "routes_in_no_axis": int((membership(axes, failing_ids).sum(1) == 0).sum()),
                   "routes_in_several_axes": int((membership(axes, failing_ids).sum(1) > 1).sum()),
                   "columns_per_block": {k: [len(c) for c in v] if args.method == "cocluster" else len(v[0])
                                         for k, v in columns.items()}}
    out = {"method": args.name, "settings": vars(args) | {"cache": str(args.cache), "frames": str(args.frames),
                                                          "output": str(args.output)},
           "diagnostics": diagnostics, "column_blocks": columns, "axes": axes}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps({"method": args.name, "diagnostics": diagnostics, "axes": [len(a["rollouts"]) for a in axes]}))


if __name__ == "__main__":
    main()
