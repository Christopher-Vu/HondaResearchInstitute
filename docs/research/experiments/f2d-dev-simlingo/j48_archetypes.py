#!/usr/bin/env python3
"""j48: archetypal analysis of the failing routes' window activations (exploratory, H21b).

    PYTHONPATH=src python docs/research/experiments/f2d-dev-simlingo/j48_archetypes.py CACHE_W50 --output j48-source.json

Input is m15's (m23's window source): `driving_queries` L8, 50-frame window mean, standardised over all routes, PCA 32
fitted on all routes, scores standardised (cache_methods m03); --unwhitened skips that last standardisation.
Archetypal analysis (Cutler and Breiman 1994) is fitted on the failing routes only: X ~ A Z with Z = B X, where every
row of A and of B is a convex weight vector, so each route is a convex mix of k archetypes and each archetype is a
convex mix of failing routes. The archetypes sit on the corners of the failing set, not at its centres. The fit
alternates simplex-constrained least squares (non-negative least squares with a heavily weighted sum-to-one row): all
mixing weights A, then each archetype in turn (its least-squares point projected onto the failing set's hull; with A
fixed the error is isotropic in one archetype, so this step never raises it), from a deterministic FurthestSum start, so
it has no random seed. A route joins the group of its dominant archetype (largest weight in A); with --corner T (j50) only routes whose
largest weight is at least T join, and mixed routes are left out. k = 2, 3, 5, continued 6, 7, ... to
10 distinct axes (cache_methods.axes_from_partitions, A2), largest first within a k. Label-free: reads activations
and the pass/fail flag only.

Audit note (2026-12-20, results/h21/cite-audit-neurips-20261220-r29.md; no code changed):
- As written, `archetypes` stops after its first sweep: `previous` starts at inf and inf - rss <= tol * inf is true, so
  the convergence test passes at once. The j48-j50 fits are one sweep from the start. Run to convergence with the same
  steps (measured on H21b's 174 failing routes), the whitened share of variance left is 0.930 / 0.868 / 0.736 at
  k 2 / 3 / 5 (one sweep: 0.959 / 0.922 / 0.832), the median largest weight at k 5 is 0.90 (one sweep: 0.39) and the
  dominant-archetype partitions agree with the scored ones at adjusted Rand 0.56 / 0.38 / 0.25.
- The one-archetype-at-a-time step is not the step of the R archetypes package, which cites Cutler and Breiman 1994
  (Technometrics 36(4):338-347) and refits all archetypes at once by least squares before fitting each with convex
  weights (`qrsolve.zalphasfn`, `nnls.betasfn`); Cutler and Breiman's own text was not read. It never raised the error
  in 484 steps of six converged fits (measured).
- Morup and Hansen's FurthestSum (Neurocomputing 80:54-63, 2012), as their released code runs it, starts from a random
  route and then drops that route and takes 10 more replacement steps. Here the first route is the one furthest from the
  mean and nothing is dropped, a deterministic variant of it.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
from pathlib import Path

import numpy as np
from scipy.optimize import nnls

LAYER = 8
SUM_WEIGHT = 200.0
SPEC = importlib.util.spec_from_file_location("cache_methods", Path(__file__).with_name("cache_methods.py"))
cache_methods = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(cache_methods)


def simplex_weights(basis: np.ndarray, targets: np.ndarray) -> np.ndarray:
    """Row i: the convex weights over the rows of `basis` that best rebuild targets[i]."""
    scale = SUM_WEIGHT * max(1.0, float(np.abs(basis).max()))
    lhs = np.vstack([basis.T, np.full(len(basis), scale)])
    weights = np.array([nnls(lhs, np.append(t, scale), maxiter=50 * lhs.shape[1])[0] for t in targets])
    return weights / np.maximum(weights.sum(1, keepdims=True), 1e-12)


def furthest_sum(x: np.ndarray, k: int) -> list[int]:
    """Deterministic start: the route furthest from the mean, then each next route furthest in summed distance."""
    chosen = [int(np.argmax(np.linalg.norm(x - x.mean(0), axis=1)))]
    total = np.zeros(len(x))
    while len(chosen) < k:
        total += np.linalg.norm(x - x[chosen[-1]], axis=1)
        total[chosen] = -np.inf
        chosen.append(int(np.argmax(total)))
    return chosen


def archetypes(x: np.ndarray, k: int, max_iter: int = 500, tol: float = 1e-7) -> tuple[np.ndarray, np.ndarray, float]:
    """Return (A, B, relative residual): x ~ A @ (B @ x), rows of A and B convex."""
    b = np.zeros((k, len(x)))
    b[np.arange(k), furthest_sum(x, k)] = 1.0
    z, previous = b @ x, np.inf
    for _ in range(max_iter):
        a = simplex_weights(z, x)
        for j in range(k):
            share = float(a[:, j] @ a[:, j])
            if share > 0:
                target = a[:, j] @ (x - a @ z + np.outer(a[:, j], z[j])) / share
                b[j] = simplex_weights(x, target[None])[0]
                z[j] = b[j] @ x
        rss = float(np.sum((x - a @ z) ** 2))
        if previous - rss <= tol * previous:
            break
        previous = rss
    a = simplex_weights(z, x)
    return a, b, float(np.sum((x - a @ z) ** 2) / np.sum((x - x.mean(0)) ** 2))


def archetype_partition(x: np.ndarray, fits: dict, corner: float = 0.0):
    def partition(k: int) -> np.ndarray:
        fits[k] = archetypes(x, k)
        a = fits[k][0]
        return np.where(a.max(1) >= corner, a.argmax(1), -1)
    return partition


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("cache", type=Path)
    parser.add_argument("--dims", type=int, default=32)
    parser.add_argument("--unwhitened", action="store_true", help="PCA scores kept at their own variance")
    parser.add_argument("--corner", type=float, default=0.0, help="j50: least largest weight for a route to join")
    parser.add_argument("--name", default="j48-archetypes")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    with np.load(args.cache) as cache:
        ids = cache["route_id"].tolist()
        failing = np.array([not json.loads(m)["success"] for m in cache["meta"]])
        x = cache["driving_queries"][:, 1, LAYER].astype(np.float32)
    z = cache_methods.embed("m03", x, failing, args.dims, 16, 0)
    z = (z if args.unwhitened else cache_methods.standardise(z))[failing].astype(np.float64)
    fits: dict = {}
    axes = cache_methods.axes_from_partitions(archetype_partition(z, fits, args.corner), failing, ids, args.name)[:10]
    fit_summary = {str(k): {"relative_residual": round(r, 4), "median_top_weight": round(float(np.median(a.max(1))), 3),
                            "routes_per_archetype_mix": round(float(np.median((b > 1e-6).sum(1))), 1)}
                   for k, (a, b, r) in fits.items()}
    out = {"method": args.name, "settings": vars(args) | {"cache": str(args.cache), "output": str(args.output)},
           "fits": fit_summary, "axes": axes}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps({"method": args.name, "fits": fit_summary, "axes": [len(a["rollouts"]) for a in axes]}))


if __name__ == "__main__":
    main()
