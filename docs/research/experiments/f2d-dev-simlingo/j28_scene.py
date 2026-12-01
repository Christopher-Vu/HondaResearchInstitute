#!/usr/bin/env python3
"""j28-j33 (exploratory, H21b only): label-free ways to read scene content from the pooled cache.

    PYTHONPATH=src python docs/research/experiments/f2d-dev-simlingo/j28_scene.py coassoc CACHE CACHE_W50 --output j28.json
    ... matched CACHE CACHE_W50 --output j30.json
    ... cca CACHE CACHE_W50 --output j32.json

Views (each standardised over all routes, then PCA 32 fit on all routes, as m03's embedding):
- `route-dq8`: whole-route mean of `driving_queries` layer 8 (CACHE, route slot);
- `win-dq8`: 50-frame approach-window mean of `driving_queries` layer 8 (CACHE_W50, window slot; m15's input);
- `win-vb`: 50-frame approach-window mean of `vision_bridge`, the image tokens after the projector, before the LLM.

Mechanisms:
- `coassoc` (evidence accumulation): per view, R k-means runs on the failing routes with k drawn from 2..20; one-hot
  memberships of every run, scaled by 1/sqrt(total runs), so squared Euclidean distance = 2 (1 - co-association);
  Ward on that.
- `matched`: each failing route minus the mean `win-vb` score of its K nearest passing routes in behaviour space
  (B3-behaviour's nine kinematic features plus log window-end step, standardised over all routes); Ward on residuals.
- `cca`: ridge CCA between `win-vb` and `win-dq8` fit on all routes; per route the mean of the two views'
  standardised canonical variates over the top D pairs; Ward.

Axes: Ward on the failing routes, cuts 2/3/5 continued under A2 (`cache_methods.axes_from`), cut order and largest
first. Reads only cache arrays and the pass/fail flag and failure step in `meta`; never routes.jsonl or a manifest.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
from pathlib import Path

import numpy as np
from scipy.cluster.hierarchy import linkage, to_tree
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
from sklearn.linear_model import Ridge

HERE = Path(__file__).parent
DIMS = 32


def _load(name: str):
    spec = importlib.util.spec_from_file_location(name, HERE / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


cache_methods = _load("cache_methods")


def pca_scores(x: np.ndarray, dims: int = DIMS, seed: int = 0) -> np.ndarray:
    return PCA(n_components=dims, random_state=seed).fit_transform(cache_methods.standardise(x.astype(np.float32)))


def read_views(cache_path: Path, w50_path: Path) -> dict:
    with np.load(cache_path) as cache, np.load(w50_path) as w50:
        ids = cache["route_id"].tolist()
        if ids != w50["route_id"].tolist():
            raise ValueError("cache and cache-w50 rows differ")
        meta = [json.loads(m) for m in cache["meta"]]
        raw = {"route-dq8": cache["driving_queries"][:, 0, 8], "win-dq8": w50["driving_queries"][:, 1, 8],
               "win-vb": w50["vision_bridge"][:, 1]}
        behaviour = behaviour_block(cache, meta)
    failing = np.array([not m["success"] for m in meta])
    return {"ids": ids, "failing": failing, "views": {k: pca_scores(v) for k, v in raw.items()},
            "behaviour": behaviour}


def behaviour_block(cache, meta: list[dict]) -> np.ndarray:
    """B3-behaviour's nine kinematic features plus log of the window-end step (failure step, or the route end)."""
    b3 = _load("b3_behaviour")
    rows = []
    for i, m in enumerate(meta):
        end = m["failure_step"] if m["failure_step"] is not None else np.nanmax(cache["step"][i])
        rows.append(b3.kinematics(cache["ego_speed"][i], cache["step"][i], m["failure_step"]) + [np.log1p(end)])
    return cache_methods.standardise(np.array(rows, dtype=float))


def coassoc_features(views: list[np.ndarray], failing: np.ndarray, runs: int, k_range: tuple[int, int],
                     seed: int) -> np.ndarray:
    """One-hot memberships of `runs` k-means partitions per view, scaled so that squared distance between two routes
    is 2 (1 - their co-association). Passing rows stay zero; only failing rows are clustered."""
    rng = np.random.default_rng(seed)
    blocks = []
    for z in views:
        for r in range(runs):
            k = int(rng.integers(k_range[0], k_range[1] + 1))
            labels = KMeans(n_clusters=k, n_init=1, random_state=int(rng.integers(2**31))).fit_predict(z[failing])
            block = np.zeros((len(failing), k))
            block[np.flatnonzero(failing), labels] = 1.0
            blocks.append(block)
    return np.hstack(blocks) / np.sqrt(len(blocks))


def cohesion_axes(features: np.ndarray, failing: np.ndarray, ids: list[str], label: str, min_size: int = 5,
                  budget: int = 10) -> list[dict]:
    """j29: every node of the Ward tree on the co-association map with at least `min_size` failing routes, ranked by
    cohesion = mean co-association inside the node minus mean co-association to the other failing routes (larger
    first, then larger size). A node whose Jaccard with one already kept is 0.8 or more is skipped (pool_axes rule)."""
    rows = np.flatnonzero(failing)
    f = features[rows]
    co = f @ f.T
    nodes = [sorted(n.pre_order()) for n in _all_nodes(to_tree(linkage(f, "ward")))]
    scored = []
    for members in nodes:
        if min_size <= len(members) < len(rows):
            inside = co[np.ix_(members, members)]
            within = (inside.sum() - len(members)) / (len(members) * (len(members) - 1))
            rest = np.setdiff1d(np.arange(len(rows)), members)
            scored.append((within - co[np.ix_(members, rest)].mean(), len(members), members))
    kept: list[set] = []
    for _, _, members in sorted(scored, key=lambda s: (-s[0], -s[1])):
        group = {ids[rows[i]] for i in members}
        if all(len(group & k) / len(group | k) < 0.8 for k in kept):
            kept.append(group)
        if len(kept) == budget:
            break
    return [{"name": f"{label} cohesion {i + 1}", "rollouts": sorted(g)} for i, g in enumerate(kept)]


def _all_nodes(root) -> list:
    stack, out = [root], []
    while stack:
        node = stack.pop()
        out.append(node)
        stack += [c for c in (node.get_left(), node.get_right()) if c is not None]
    return out


def matched_residual(view: np.ndarray, behaviour: np.ndarray, failing: np.ndarray, k: int,
                     against: str = "passing") -> np.ndarray:
    """Each failing route minus the mean view of its k nearest routes in behaviour space, drawn from the passing
    routes (j30) or from the other failing routes (j31)."""
    out = np.zeros_like(view)
    for i in np.flatnonzero(failing):
        pool = np.flatnonzero(~failing if against == "passing" else failing)
        pool = pool[pool != i]
        nearest = pool[np.argsort(((behaviour[pool] - behaviour[i]) ** 2).sum(1), kind="stable")[:k]]
        out[i] = view[i] - view[nearest].mean(0)
    return out


def inverse_sqrt(cov: np.ndarray, ridge: float) -> np.ndarray:
    cov = cov + ridge * np.trace(cov) / len(cov) * np.eye(len(cov))
    values, vectors = np.linalg.eigh(cov)
    return vectors @ np.diag(values ** -0.5) @ vectors.T


def cca_shared(x: np.ndarray, y: np.ndarray, dims: int, ridge: float) -> tuple[np.ndarray, np.ndarray]:
    """Mean of the two views' standardised canonical variates over the top `dims` pairs, and the correlations."""
    x, y = x - x.mean(0), y - y.mean(0)
    n = len(x)
    wx, wy = inverse_sqrt(x.T @ x / n, ridge), inverse_sqrt(y.T @ y / n, ridge)
    u, s, vt = np.linalg.svd(wx @ (x.T @ y / n) @ wy)
    a, b = x @ wx @ u[:, :dims], y @ wy @ vt[:dims].T
    return (cache_methods.standardise(a) + cache_methods.standardise(b)) / 2, s[:dims]


def behaviour_residual(view: np.ndarray, behaviour: np.ndarray) -> np.ndarray:
    """j33: the view minus its ridge prediction (alpha 1) from the behaviour block, fit on all routes, no labels."""
    return view - Ridge(alpha=1.0).fit(behaviour, view).predict(behaviour)


def build(args, data: dict) -> tuple[np.ndarray, dict]:
    views, failing = data["views"], data["failing"]
    if args.mechanism == "coassoc":
        chosen = [views[v] for v in args.views]
        return coassoc_features(chosen, failing, args.runs, (2, 20), args.seed), {"views": args.views, "runs": args.runs}
    if args.mechanism == "matched":
        residual = matched_residual(views["win-vb"], data["behaviour"], failing, args.k, args.against)
        return residual, {"k": args.k, "against": args.against}
    x, y = views["win-vb"], views["win-dq8"]
    if args.partial:
        x, y = behaviour_residual(x, data["behaviour"]), behaviour_residual(y, data["behaviour"])
    shared, corr = cca_shared(x, y, args.dims, args.ridge)
    return shared, {"dims": args.dims, "ridge": args.ridge, "partial": args.partial,
                    "canonical_correlations": np.round(corr, 4).tolist()}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("mechanism", choices=("coassoc", "matched", "cca"))
    parser.add_argument("cache", type=Path)
    parser.add_argument("cache_w50", type=Path)
    parser.add_argument("--views", nargs="+", default=["route-dq8", "win-vb"], help="coassoc only")
    parser.add_argument("--runs", type=int, default=100, help="coassoc: k-means runs per view")
    parser.add_argument("--k", type=int, default=10, help="matched: passing neighbours")
    parser.add_argument("--against", choices=("passing", "failing"), default="passing",
                        help="matched: draw behaviour matches from passing routes (j30) or other failing routes (j31)")
    parser.add_argument("--dims", type=int, default=8, help="cca: canonical pairs kept")
    parser.add_argument("--partial", action="store_true",
                        help="cca (j33): remove each view's ridge prediction from the behaviour block first")
    parser.add_argument("--ridge", type=float, default=0.1, help="cca: ridge as a share of the mean variance")
    parser.add_argument("--rank", choices=("cuts", "cohesion"), default="cuts",
                        help="cohesion (j29, coassoc only): Ward-tree nodes ranked by co-association cohesion")
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--name", default=None)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    data = read_views(args.cache, args.cache_w50)
    features, settings = build(args, data)
    name = args.name or f"j28-{args.mechanism}"
    if args.rank == "cohesion":
        axes = cohesion_axes(features, data["failing"], data["ids"], name)
    else:
        axes = cache_methods.axes_from(features, data["failing"], data["ids"], name)[:10]
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps({"method": name, "settings": settings, "axes": axes}, indent=1) + "\n")
    print(json.dumps({"method": name, **settings, "axes": [len(a["rollouts"]) for a in axes]}))


if __name__ == "__main__":
    main()
