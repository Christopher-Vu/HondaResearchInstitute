#!/usr/bin/env python3
"""Sprint methods that read only the cache (cache_pool.py): m03, m04, m06, m07 (VARIANTS.md batch 1).

    PYTHONPATH=src python docs/research/experiments/f2d-dev-simlingo/cache_methods.py CACHE --method m03 \
        --site driving_queries --layer 10 --output m03.json

Inputs are one site and layer of the cache: `--summary window` (the approach window, default), `route` or `early`.
- m03: failing-route clustering. Standardise over all routes, PCA (fitted on all routes) to --dims, then Ward
  clustering of the failing routes.
- m04: error-aware embedding. A balanced logistic pass/fail probe on the PCA components; the failing routes are
  clustered on the --keep components with the largest |coefficient|, each scaled by its coefficient.
- m07: change before failure. The window minus the route's own early mean, then m03.
- m06: --base m03|m04|m07 plus fleet-observable kinematics (B3-behaviour's features), both blocks standardised and
  weighted equally.
Axes, as B3-behaviour: the clusters at cuts k = 2, 3 and 5, in that order, largest first within a cut. Under
amendment A2 a group already listed is not listed again and the cuts continue until 10 distinct axes (axes_from).
Batch 2 options: several --layer values are concatenated, each layer standardised and weighted equally (m08);
--cluster average|complete|spectral replaces Ward (m12); --cuts replaces 2 3 5 (m13). Only the first 10 axes score.
Batch 3: --auto-layers N (m19) keeps the N layers whose 5-fold pass/fail probe AUROC is highest, weighting each by
AUROC - 0.5; it uses the outcome only, as a fleet could.
Batch 4: --also-summary concatenates more summaries (m22), --minus subtracts one (m26), --extra adds another site's
layer (m27).
Route order is the cache's salted order; route ids are only written to the output.

Audit note (2026-12-20, code audit r32, results/h21/code-audit-20261220-r32.md; no code changed): m03's features are
the PCA scores standardised a second time (`standardise(embed(...))` in main), so each kept component weighs the same.
`PCA(n_components=dims, random_state=seed)` leaves sklearn's solver on "auto", which picks the randomized solver for
these shapes (593 x 896) with 7 power iterations at 32 components and 4 at 64; it is an approximation, and --seed
moves it. Measured label-free: every converged solver (full, arpack, covariance_eigh, randomized with 20 iterations at
any seed) agrees with each other, and on H27's two-seed pool differs from the stored window source (m15-source) in 6
of 10 axes and from the stored m23 in 3 of 10.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
from pathlib import Path

import numpy as np
from scipy.cluster.hierarchy import fcluster, linkage
from sklearn.cluster import SpectralClustering
from sklearn.decomposition import PCA
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import cross_val_score

CUTS = (2, 3, 5)
SUMMARY = {"route": 0, "window": 1, "early": 2}


def standardise(x: np.ndarray) -> np.ndarray:
    sd = x.std(0)
    return (x - x.mean(0)) / np.where(sd > 0, sd, 1.0)


def axes_from(features: np.ndarray, failing: np.ndarray, ids: list[str], label: str, cluster: str = "ward",
              cuts: tuple[int, ...] = CUTS, seed: int = 0, budget: int = 10) -> list[dict]:
    """Clusters of the failing routes at each cut, in order, largest first within a cut.

    Amendment A2 (2026-11-16): a group already listed at an earlier cut is not listed again, so a cut that does not
    split a cluster adds no axis. When the scheduled cuts give fewer than `budget` distinct axes, the cuts continue
    one at a time (max(cuts) + 1, + 2, ...) until they do or every failing route is its own group.
    """
    tree = None if cluster == "spectral" else linkage(features[failing], method=cluster)
    partition = ((lambda k: SpectralClustering(n_clusters=k, random_state=seed, affinity="nearest_neighbors")
                  .fit_predict(features[failing])) if tree is None
                 else (lambda k: fcluster(tree, t=k, criterion="maxclust")))
    return axes_from_partitions(partition, failing, ids, label, cuts, budget)


def axes_from_partitions(partition, failing: np.ndarray, ids: list[str], label: str,
                         cuts: tuple[int, ...] = CUTS, budget: int = 10) -> list[dict]:
    """axes_from's cut schedule for any partition(k) -> one label per failing route (j45 passes subspace clusters).
    A negative label leaves the route out of every group (j50: routes near no archetype)."""
    rows = np.flatnonzero(failing)
    n = len(rows)
    scheduled = [k for k in cuts if k <= n]
    schedule = scheduled + list(range(max(cuts) + 1, n + 1))
    axes, seen = [], set()
    for i, k in enumerate(schedule):
        if i >= len(scheduled) and len(axes) >= budget:
            break
        labels = partition(k)
        groups = sorted(({ids[rows[j]] for j in np.flatnonzero(labels == c)} for c in set(labels) if c >= 0), key=len,
                        reverse=True)
        for g in groups:
            if frozenset(g) not in seen:
                seen.add(frozenset(g))
                axes.append({"name": f"{label} cut {k} group {len(axes) + 1}", "rollouts": sorted(g)})
    return axes


FRACTION = lambda text: float(text.split("/")[0]) / float(text.split("/")[1]) if "/" in text else float(text)


def depth_layers(depth: int, fractions: list[float]) -> list[int]:
    """Transfer spec: the layer at fraction f of a stack of `depth` layers is floor(f * (depth - 1) + 0.5).
    SimLingo's layer L (depth 24) is f = L / 23, so on SimLingo the rule gives back L."""
    return [min(depth - 1, max(0, int(np.floor(f * (depth - 1) + 0.5)))) for f in fractions]


def activations(cache, site: str, layers: list[int], summary: str) -> np.ndarray:
    block = cache[site][:, SUMMARY[summary]]
    if block.ndim == 2:
        return block.astype(np.float32)
    parts = [standardise(block[:, layer].astype(np.float32)) for layer in layers]
    return np.hstack(parts) / np.sqrt(len(parts))


def auto_layers(cache, site: str, summary: str, failing: np.ndarray, n: int, seed: int) -> tuple[np.ndarray, list]:
    block = cache[site][:, SUMMARY[summary]]
    picks = []
    for layer in range(block.shape[1]):
        z = PCA(n_components=32, random_state=seed).fit_transform(standardise(block[:, layer].astype(np.float32)))
        auc = cross_val_score(LogisticRegression(class_weight="balanced", max_iter=2000, C=0.1), z, failing, cv=5,
                              scoring="roc_auc").mean()
        picks.append((auc, layer))
    top = sorted(picks, reverse=True)[:n]
    parts = [standardise(block[:, layer].astype(np.float32)) * max(auc - 0.5, 1e-3) for auc, layer in top]
    return np.hstack(parts), [(layer, round(float(auc), 3)) for auc, layer in top]


def kinematic_block(cache, meta) -> np.ndarray:
    path = Path(__file__).with_name("b3_behaviour.py")
    spec = importlib.util.spec_from_file_location("b3_behaviour", path)
    b3 = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(b3)
    kinds = sorted({k for m in meta for k in m["infractions"]})
    return np.array([b3.kinematics(cache["ego_speed"][i], cache["step"][i], m["failure_step"]) +
                     [float(m["infractions"].get(k, 0) or 0) for k in kinds] for i, m in enumerate(meta)])


def embed(method: str, x: np.ndarray, failing: np.ndarray, dims: int, keep: int, seed: int) -> np.ndarray:
    z = PCA(n_components=dims, random_state=seed).fit_transform(standardise(x))
    if method in ("m03", "m07"):
        return z
    probe = LogisticRegression(class_weight="balanced", max_iter=2000, C=0.1).fit(standardise(z), failing)
    coef = probe.coef_[0]
    top = np.argsort(-np.abs(coef))[:keep]
    return standardise(z)[:, top] * coef[top]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("cache", type=Path)
    parser.add_argument("--method", choices=("m03", "m04", "m06", "m07"), required=True)
    parser.add_argument("--base", choices=("m03", "m04", "m07"), default="m03", help="m06 only")
    parser.add_argument("--site", default="driving_queries")
    parser.add_argument("--layer", type=int, nargs="+", default=[10])
    parser.add_argument("--layer-fraction", type=FRACTION, nargs="+", default=None,
                        help="transfer spec: layers as fractions of the site's depth, replacing --layer (8/23 = SimLingo L8)")
    parser.add_argument("--summary", choices=tuple(SUMMARY), default="window")
    parser.add_argument("--dims", type=int, default=32)
    parser.add_argument("--keep", type=int, default=16)
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--cluster", choices=("ward", "average", "complete", "spectral"), default="ward")
    parser.add_argument("--cuts", type=int, nargs="+", default=list(CUTS))
    parser.add_argument("--auto-layers", type=int, default=0)
    parser.add_argument("--also-summary", choices=tuple(SUMMARY), nargs="*", default=[],
                        help="batch 4: more summaries of the same site and layers, concatenated (m22)")
    parser.add_argument("--minus", choices=tuple(SUMMARY), default=None,
                        help="batch 4: subtract this summary of the same site and layers (m26)")
    parser.add_argument("--extra", nargs="*", default=[], metavar="SITE:LAYER",
                        help="batch 4: more blocks from other sites in the same summary, concatenated (m27)")
    parser.add_argument("--name", help="method name in the output; default from the settings")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    with np.load(args.cache) as cache:
        ids = cache["route_id"].tolist()
        meta = [json.loads(m) for m in cache["meta"]]
        failing = np.array([not m["success"] for m in meta])
        if args.layer_fraction:
            args.layer = depth_layers(cache[args.site].shape[2], args.layer_fraction)
        core = args.base if args.method == "m06" else args.method
        chosen = None
        if args.auto_layers:
            x, chosen = auto_layers(cache, args.site, args.summary, failing, args.auto_layers, args.seed)
        else:
            x = activations(cache, args.site, args.layer, args.summary)
        if core == "m07":
            x = x - activations(cache, args.site, args.layer, "early")
        if args.minus:
            x = x - activations(cache, args.site, args.layer, args.minus)
        blocks = [x] + [activations(cache, args.site, args.layer, s) for s in args.also_summary]
        blocks += [activations(cache, site, [int(layer)], args.summary)
                   for site, layer in (spec.split(":") for spec in args.extra)]
        x = np.hstack(blocks)  # every block is 896 wide and embed() standardises columns, so blocks weigh equally
        features = standardise(embed(core, x, failing, args.dims, args.keep, args.seed))
        if args.method == "m06":
            kin = standardise(kinematic_block(cache, meta))
            features = np.hstack([features / np.sqrt(features.shape[1]), kin / np.sqrt(kin.shape[1])])
    name = args.name or f"{args.method}{'-' + args.base if args.method == 'm06' else ''}-{args.site}-L{'+'.join(map(str, args.layer))}-{args.summary}"
    out = {"method": name, "settings": vars(args) | {"cache": str(args.cache), "output": str(args.output), "auto_layers_chosen": chosen},
           "axes": axes_from(features, failing, ids, name, args.cluster, tuple(args.cuts), args.seed)[:10]}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps({"method": name, "axes": [len(a["rollouts"]) for a in out["axes"]]}))


if __name__ == "__main__":
    main()
