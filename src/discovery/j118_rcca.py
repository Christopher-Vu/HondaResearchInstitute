#!/usr/bin/env python3
"""j118: failing routes grouped on the vision-coupled canonical variates of `driving_queries` L8 (regularised CCA).

    PYTHONPATH=src python src/discovery/j118_rcca.py CACHE_W50 --m15 m15-source.json --output j118-source.json

j32 (2026-12-01, j28_scene.py cca) fit the same two sites with the same ridge, but on unstandardised PCA scores, kept a
fixed 8 pairs and grouped on the mean of both sides' variates, pooled behind whole-route L8. j118 keeps only the L8
side, on m15's exact points, a permutation-chosen count of pairs, and pools its source first.

Finding 1 says captions beat behaviour because they read the visible inserted objects. m15's points (`driving_queries`
L8) mix what the planner sees with how the car moves. Canonical correlation analysis (CCA; Hotelling 1936) finds pairs
of directions, one in each of two spaces, whose scores correlate most across routes. Here the two spaces are the
perception input to the language model (`vision_bridge`) and m15's own points, so the canonical variates of the L8 side
are the part of L8 that moves with what the camera shows. Grouping on them alone drops the L8 directions no vision
direction explains.

Inputs, fitted on all 593 routes (no outcome used): X is `vision_bridge`'s 50-frame window mean, standardised, PCA 32,
scores standardised (m15's code path, cache_methods m03; `vision_bridge` has one site vector, no layers, so the layer
argument is unused). Y is m15's points exactly (j91's m15_points). Ridge CCA as j32's (j28_scene.inverse_sqrt): with
C the covariances of the centred inputs, the SVD of (Cxx + rI)^-1/2 Cxy (Cyy + rI)^-1/2, r 0.1 times the mean variance.
Standardised PCA scores are uncorrelated with unit variance, so on these inputs Cxx = Cyy = I and the ridge only
divides every singular value by 1 + r: the directions, the score-pair correlations and the kept count are those of
plain CCA. The count k kept is every variate whose score-pair correlation is above the 95th percentile of the largest
correlation over 200 row permutations of X (seed 0), at least 1. The L8 scores on the k variates are standardised over
all routes, and the failing routes are grouped by Ward with m15's cut schedule (cache_methods.axes_from: cuts 2, 3, 5,
then more until 10 distinct axes). With k = 32 the scores are a rotation of m15's points and the source is m15's.
Reads activations, ego speed and pass/fail only.

Diagnostics: that Ward on m15's points reproduces m15-source.json (else it stops); the canonical correlations, the
permutation threshold and k; per variate the 5-fold R^2 of the nine B3-behaviour kinematic features on its L8 score
(is the kept part less about motion than the dropped part?); Ward group sizes at cuts 2 to 12 (near-singletons); axis
sizes; stability over 5 random 80% subsamples of all routes (CCA and k refitted, PCA kept; best-match Jaccard on the
kept failing routes); best-match Jaccard both ways to m15's axes; and j65's co-membership checks against m15's points.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
from scipy.cluster.hierarchy import fcluster, linkage
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import KFold, cross_val_predict

from discovery.j76_sfa import BUDGET, LAYER, load
from discovery.j91_affinity import failing_only, m15_points

RIDGE = 0.1
PERMUTATIONS = 200
NULL_QUANTILE = 0.95
CM, J28 = load("cache_methods"), load("j28_scene")
standardise = CM.standardise


def rcca(x: np.ndarray, y: np.ndarray, ridge: float = RIDGE) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Score-pair correlations, X weights and Y weights (columns, strongest first) of ridge CCA on centred inputs.
    The ridge is a share of each side's mean variance (j32's rule, j28_scene.inverse_sqrt)."""
    xc, yc = x - x.mean(0), y - y.mean(0)
    n = len(x)
    wx, wy = J28.inverse_sqrt(xc.T @ xc / n, ridge), J28.inverse_sqrt(yc.T @ yc / n, ridge)
    u, _, vt = np.linalg.svd(wx @ (xc.T @ yc / n) @ wy, full_matrices=False)
    a, b = wx @ u, wy @ vt.T
    sx, sy = standardise(xc @ a), standardise(yc @ b)
    return (sx * sy).mean(0), a, b


def permutation_threshold(x: np.ndarray, y: np.ndarray, ridge: float = RIDGE, permutations: int = PERMUTATIONS,
                          seed: int = 0) -> float:
    """The NULL_QUANTILE quantile of the largest canonical correlation after shuffling the rows of X."""
    rng = np.random.default_rng(seed)
    top = [rcca(x[rng.permutation(len(x))], y, ridge)[0].max() for _ in range(permutations)]
    return float(np.quantile(top, NULL_QUANTILE))


def coupled_scores(x: np.ndarray, y: np.ndarray, ridge: float = RIDGE, permutations: int = PERMUTATIONS) -> dict:
    """Y's standardised scores on the canonical variates whose correlation beats the permutation threshold."""
    correlations, _, b = rcca(x, y, ridge)
    threshold = permutation_threshold(x, y, ridge, permutations)
    k = max(1, int((correlations > threshold).sum()))
    return {"scores": standardise((y - y.mean(0)) @ b[:, :k]), "all_scores": (y - y.mean(0)) @ b,
            "correlations": correlations, "threshold": threshold, "k": k}


def rcca_axes(x: np.ndarray, y: np.ndarray, failing: np.ndarray, ids: list[str], name: str,
              permutations: int = PERMUTATIONS) -> tuple[list[dict], dict]:
    fit = coupled_scores(x, y, permutations=permutations)
    return CM.axes_from(fit["scores"], failing, ids, name)[:BUDGET], fit


def vision_points(cache_path: Path) -> np.ndarray:
    """`vision_bridge`'s window mean by m15's code path (standardised PCA 32 scores), on every route."""
    with np.load(cache_path) as cache:
        x = CM.activations(cache, "vision_bridge", [LAYER], "window")
    return standardise(CM.embed("m03", x, np.zeros(len(x), bool), 32, 16, 0))


def kinematic_features(cache_path: Path) -> np.ndarray:
    b3 = load("b3_behaviour")
    with np.load(cache_path) as cache:
        meta = [json.loads(m) for m in cache["meta"]]
        rows = [b3.kinematics(cache["ego_speed"][i], cache["step"][i], m["failure_step"]) for i, m in enumerate(meta)]
    return standardise(np.array(rows))


def kinematic_r2(kinematics: np.ndarray, scores: np.ndarray) -> list[float]:
    """5-fold cross-validated R^2 of a linear fit from the kinematic features to each score column."""
    folds = KFold(5, shuffle=True, random_state=0)
    predicted = cross_val_predict(LinearRegression(), kinematics, scores, cv=folds)
    return [round(float(v), 3) for v in 1 - ((scores - predicted) ** 2).sum(0) / ((scores - scores.mean(0)) ** 2).sum(0)]


def cut_sizes(points: np.ndarray, cuts=range(2, 13)) -> list[dict]:
    tree = linkage(points, method="ward")
    return [{"k": k, "sizes": sorted(np.bincount(fcluster(tree, t=k, criterion="maxclust"))[1:].tolist(),
                                     reverse=True)} for k in cuts]


def stability(x: np.ndarray, y: np.ndarray, failing: np.ndarray, ids: list[str], axes: list[dict],
              seeds: int = 5) -> dict:
    """Best-match Jaccard of the axes to those from random 80% subsamples of all routes, on the kept failing routes."""
    j71 = load("j71_motifs")
    sub, ks = [], []
    for seed in range(1, seeds + 1):
        keep = np.sort(np.random.default_rng(seed).choice(len(ids), int(0.8 * len(ids)), replace=False))
        again, fit = rcca_axes(x[keep], y[keep], failing[keep], [ids[i] for i in keep], "sub")
        ks.append(fit["k"])
        sub.append(j71.best_match(axes, again, {ids[i] for i in keep if failing[i]}))
    return {"subsample_k": ks, "subsample_per_axis_median": [round(float(v), 2) for v in np.median(sub, axis=0)],
            "subsample_median": round(float(np.median(sub)), 3)}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("cache", type=Path, help="cache-w50.npz (m15's input and vision_bridge)")
    parser.add_argument("--m15", type=Path, required=True, help="m15-source.json, which Ward on the points must reproduce")
    parser.add_argument("--name", default="j118-rcca")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    j71 = load("j71_motifs")
    ids, failing, y = m15_points(args.cache)
    ward = CM.axes_from(y, failing, ids, "ward")[:BUDGET]
    m15 = [set(a["rollouts"]) for a in json.loads(args.m15.read_text())["axes"]]
    if [set(a["rollouts"]) for a in ward] != m15:
        raise SystemExit("j118: Ward on m15's points does not reproduce m15-source.json")
    x = vision_points(args.cache)
    axes, fit = rcca_axes(x, y, failing, ids, args.name)
    r2 = kinematic_r2(kinematic_features(args.cache), fit["all_scores"])
    failing_scores, failing_ids = failing_only(fit["scores"], failing, ids)
    failing_y = failing_only(y, failing, ids)[0]
    checks = {"ward_reproduces_m15_source": True, "routes": len(ids), "failing": int(failing.sum()),
              "canonical_correlations": [round(float(v), 3) for v in fit["correlations"]],
              "permutation_threshold": round(fit["threshold"], 3), "k": fit["k"],
              "kinematic_r2_per_variate": r2, "kinematic_r2_median_kept": round(float(np.median(r2[:fit["k"]])), 3),
              "kinematic_r2_median_dropped": (round(float(np.median(r2[fit["k"]:])), 3) if fit["k"] < len(r2)
                                              else None),
              "cuts": cut_sizes(failing_scores), "axes": len(axes),
              "best_match_to_m15": [round(v, 2) for v in j71.best_match(axes, ward)],
              "m15_best_match_in_source": [round(v, 2) for v in j71.best_match(ward, axes)],
              "m15_axis_sizes": [len(a["rollouts"]) for a in ward]} | j71.comembership_checks(
        axes, ward, failing_ids, failing_y) | stability(x, y, failing, ids, axes)
    out = {"method": args.name, "settings": vars(args) | {"cache": str(args.cache), "m15": str(args.m15),
                                                         "output": str(args.output), "ridge": RIDGE,
                                                         "permutations": PERMUTATIONS, "null_quantile": NULL_QUANTILE},
           "diagnostics": checks, "axes": axes}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps({"method": args.name, "diagnostics": checks}))


if __name__ == "__main__":
    main()
