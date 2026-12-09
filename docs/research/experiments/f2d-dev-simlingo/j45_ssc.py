#!/usr/bin/env python3
"""j45: sparse subspace clustering of the failing routes' window activations (exploratory, H21b).

    PYTHONPATH=src python docs/research/experiments/f2d-dev-simlingo/j45_ssc.py CACHE_W50 --output j45-source.json

Input is m15's (m23's window source): `driving_queries` L8, 50-frame window mean, standardised over all routes, PCA 32
fitted on all routes, scores standardised (cache_methods m03); j46 (--unwhitened) skips that last standardisation. Ward groups routes that sit near each other. Sparse
subspace clustering (Elhamifar and Vidal 2013) groups routes that lie on the same low-dimensional subspace through the
pool mean, however far apart they are along it. Each failing route, scaled to unit length, is written as a sparse
combination of the other failing routes (Lasso, no intercept; penalty 1/--ratio of the value that zeroes every
coefficient for that route). Each column of the coefficient matrix C is divided by its largest |value|, the affinity
is |C| + |C|^T, and spectral clustering on it (precomputed affinity, `random_state` seed) gives the partition at
k = 2, 3, 5, continued 6, 7, ... to 10 distinct axes (cache_methods.axes_from_partitions, A2), largest first within
a k. Label-free: reads activations and the pass/fail flag only.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import warnings
from pathlib import Path

import numpy as np
from sklearn.cluster import SpectralClustering
from sklearn.exceptions import ConvergenceWarning
from sklearn.linear_model import Lasso

LAYER = 8
SPEC = importlib.util.spec_from_file_location("cache_methods", Path(__file__).with_name("cache_methods.py"))
cache_methods = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(cache_methods)


def self_expression(x: np.ndarray, ratio: float) -> np.ndarray:
    """C[:, i] holds the sparse weights that rebuild row i of x from the other rows; the diagonal is zero."""
    n, d = x.shape
    coef = np.zeros((n, n))
    for i in range(n):
        others = np.delete(np.arange(n), i)
        basis = x[others].T
        alpha = np.max(np.abs(basis.T @ x[i])) / d / ratio
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", ConvergenceWarning)
            coef[others, i] = Lasso(alpha=alpha, fit_intercept=False, max_iter=20000, tol=1e-6).fit(basis, x[i]).coef_
    return coef


def subspace_affinity(coef: np.ndarray) -> np.ndarray:
    scaled = np.abs(coef) / np.maximum(np.abs(coef).max(0, keepdims=True), 1e-12)
    return scaled + scaled.T


def unit_rows(x: np.ndarray) -> np.ndarray:
    return x / np.maximum(np.linalg.norm(x, axis=1, keepdims=True), 1e-12)


def subspace_partition(affinity: np.ndarray, seed: int):
    return lambda k: SpectralClustering(n_clusters=k, affinity="precomputed", random_state=seed).fit_predict(affinity)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("cache", type=Path)
    parser.add_argument("--ratio", type=float, default=20.0, help="Lasso penalty = (value that zeroes all) / ratio")
    parser.add_argument("--dims", type=int, default=32)
    parser.add_argument("--unwhitened", action="store_true", help="j46: PCA scores kept at their own variance")
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--name", default="j45-ssc")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    with np.load(args.cache) as cache:
        ids = cache["route_id"].tolist()
        failing = np.array([not json.loads(m)["success"] for m in cache["meta"]])
        x = cache["driving_queries"][:, 1, LAYER].astype(np.float32)
    z = cache_methods.embed("m03", x, failing, args.dims, 16, args.seed)
    z = z if args.unwhitened else cache_methods.standardise(z)
    coef = self_expression(unit_rows(z[failing]), args.ratio)
    partition = subspace_partition(subspace_affinity(coef), args.seed)
    axes = cache_methods.axes_from_partitions(partition, failing, ids, args.name)[:10]
    nonzero = (np.abs(coef) > 1e-8).sum(0)
    out = {"method": args.name, "settings": vars(args) | {"cache": str(args.cache), "output": str(args.output)},
           "nonzero_per_route": {"median": float(np.median(nonzero)), "min": int(nonzero.min()),
                                 "max": int(nonzero.max())},
           "axes": axes}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps({"method": args.name, "nonzero_median": out["nonzero_per_route"]["median"],
                      "axes": [len(a["rollouts"]) for a in axes]}))


if __name__ == "__main__":
    main()
