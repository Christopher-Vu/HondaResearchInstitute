#!/usr/bin/env python3
"""j143: failing routes grouped by their mean responsibilities under a mixture of probabilistic PCA models.

    PYTHONPATH=src python src/discovery/j143_mppca.py CACHE_W50 FRAMES --m15 m15-source.json --m23 m23.json \
        --output j143-source.json

Every valid frame of every route (all 593, passing ones included; frames.npz `frames` at layer 8 of
`driving_queries`, the last `n_frames` of 50) is put in m15's space by j51's m15_frame_clouds, exactly as j123 does.
A mixture of K probabilistic PCA models (Tipping and Bishop 1999; M-step checked against their 1998 report in cite audit r19) is fitted
to all those frames by EM. Component i is a Gaussian with mean mu_i and covariance W_i W_i^T + sigma_i^2 I: a
q-dimensional linear subspace plus isotropic noise. The M-step is closed form: from the responsibility-weighted scatter
S_i, W_i spans the top q eigenvectors of S_i and sigma_i^2 is the mean of the other d - q eigenvalues. Initialisation is
k-means (seed 0, n_init 4) turned into hard responsibilities. Each failing route is its mean posterior responsibility
over its valid frames (the 50-frame window j123 reads, 21 to 50 frames); Ward on the square roots of those vectors
(Euclidean distance there is the Hellinger distance times sqrt 2, as j109) gives one tree, cut on m15's schedule
(cache_methods.axes_from_partitions: cuts 2, 3, 5, then 6, 7, ... until 10 distinct axes, largest first within a cut).
K and q are the pair of least BIC on the frames over a grid fixed before any output, unless --k and --q are given.
j144 (--select routes): the pair of least BIC with each route counted as one observation (route_bic); --grid reuses the
grid an earlier output saved, so the 54 fits are not repeated.
Reads activations and pass/fail only.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
from scipy.spatial.distance import pdist
from scipy.special import logsumexp
from scipy.stats import spearmanr
from sklearn.cluster import KMeans

from discovery import j123_aib
from discovery.j76_sfa import BUDGET, load
from discovery.j91_affinity import failing_only, m15_points
from discovery.j108_topics import grouping, hellinger_points, quantiles

GRID_K = (2, 3, 4, 6, 8, 12, 16, 24, 32)
GRID_Q = (1, 2, 3, 4, 6, 8)
NOISE_FLOOR = 1e-6
MAX_ITER = 500
TOL = 1e-6  # stop when the mean log-likelihood per frame rises by less than this


def ppca_from_scatter(scatter: np.ndarray, q: int) -> tuple[np.ndarray, np.ndarray, float]:
    """Maximum-likelihood PPCA of a covariance: the top q eigenvectors (d, q), their eigenvalues (the covariance's
    eigenvalues along the subspace) and sigma^2, the mean of the other d - q eigenvalues."""
    d = len(scatter)
    if not 1 <= q < d:
        raise ValueError(f"q must be in 1..{d - 1}, got {q}")
    values, vectors = np.linalg.eigh(scatter)
    values, vectors = values[::-1], vectors[:, ::-1]
    noise = max(float(values[q:].mean()), NOISE_FLOOR)
    return vectors[:, :q], np.maximum(values[:q], noise), noise


def m_step(x: np.ndarray, resp: np.ndarray, q: int) -> dict:
    mass = resp.sum(0)
    means = (resp.T @ x) / mass[:, None]
    params = {"weights": mass / len(x), "means": means, "bases": [], "tops": [], "noises": []}
    for i in range(resp.shape[1]):
        centred = x - means[i]
        basis, top, noise = ppca_from_scatter((resp[:, i, None] * centred).T @ centred / mass[i], q)
        params["bases"].append(basis)
        params["tops"].append(top)
        params["noises"].append(noise)
    return params


def joint_log(x: np.ndarray, params: dict) -> np.ndarray:
    """(frames, K) log pi_i + log N(x_n | mu_i, U_i diag(top_i) U_i^T + noise_i (I - U_i U_i^T)); that covariance equals
    W_i W_i^T + noise_i I for W_i = U_i (top_i - noise_i)^0.5. The squared distance off the subspace is the whole squared
    distance minus the part along it."""
    (n, d), means, bases = x.shape, params["means"], np.stack(params["bases"])
    k, q = bases.shape[0], bases.shape[2]
    tops, noises = np.stack(params["tops"]), np.asarray(params["noises"])
    along = (x @ bases.transpose(1, 0, 2).reshape(d, k * q)).reshape(n, k, q) - np.einsum("kd,kdq->kq", means, bases)
    squared = (x ** 2).sum(1)[:, None] - 2 * x @ means.T + (means ** 2).sum(1)
    along_squared = along ** 2
    mahalanobis = (along_squared / tops).sum(2) + (squared - along_squared.sum(2)) / noises
    log_det = np.log(tops).sum(1) + (d - q) * np.log(noises)
    return np.log(params["weights"]) - 0.5 * (d * np.log(2 * np.pi) + log_det + mahalanobis)


def e_step(x: np.ndarray, params: dict) -> tuple[np.ndarray, float]:
    joint = joint_log(x, params)
    total = logsumexp(joint, axis=1)
    return np.exp(joint - total[:, None]), float(total.sum())


def initial_responsibilities(x: np.ndarray, k: int, seed: int) -> np.ndarray:
    labels = KMeans(n_clusters=k, n_init=4, random_state=seed).fit_predict(x)
    return np.eye(k)[labels]


def fit_mppca(x: np.ndarray, k: int, q: int, seed: int = 0, max_iter: int = MAX_ITER, tol: float = TOL,
              resp: np.ndarray | None = None) -> dict:
    """EM from k-means hard responsibilities (or the given ones). Returns the parameters, the final responsibilities,
    the log-likelihood after each E-step and whether the per-frame rise fell under tol before max_iter."""
    resp = initial_responsibilities(x, k, seed) if resp is None else resp
    trace, converged = [], False
    for _ in range(max_iter):
        params = m_step(x, resp, q)
        resp, loglik = e_step(x, params)
        trace.append(loglik)
        if len(trace) > 1 and (trace[-1] - trace[-2]) / len(x) < tol:
            converged = True
            break
    return {"params": params, "resp": resp, "trace": trace, "converged": converged, "k": k, "q": q}


def parameter_count(d: int, k: int, q: int) -> int:
    """Free parameters: per component a mean, W up to rotation (dq - q(q - 1)/2) and sigma^2; and K - 1 weights."""
    return k * (d + d * q - q * (q - 1) // 2 + 1) + k - 1


def bic(fit: dict, n: int, d: int) -> float:
    return -2 * fit["trace"][-1] + parameter_count(d, fit["k"], fit["q"]) * np.log(n)


def route_mixtures(resp: np.ndarray, lengths: list[int]) -> np.ndarray:
    """Each route's mean responsibility over its frames, routes in the order the frames were stacked."""
    return np.stack([part.mean(0) for part in np.split(resp, np.cumsum(lengths)[:-1])])


def mppca_axes(mixtures: np.ndarray, failing: np.ndarray, ids: list[str], name: str):
    """Ward on the Hellinger points of the failing routes' mixtures, cut on m15's schedule; also partition(k)."""
    partition, _ = grouping(mixtures[np.flatnonzero(failing)], "ward")
    axes = load("cache_methods").axes_from_partitions(partition, failing, ids, name, budget=BUDGET)
    return axes[:BUDGET], partition


def source(clouds: list[np.ndarray], failing: np.ndarray, ids: list[str], name: str, k: int, q: int, seed: int = 0):
    """MPPCA on every route's frames, then the failing routes' mean responsibilities grouped by Ward."""
    fit = fit_mppca(np.concatenate(clouds), k, q, seed)
    mixtures = route_mixtures(fit["resp"], [len(c) for c in clouds])
    return mppca_axes(mixtures, failing, ids, name), mixtures, fit


def bic_grid(x: np.ndarray, grid_k=GRID_K, grid_q=GRID_Q, seed: int = 0) -> list[dict]:
    n, d = x.shape
    rows = []
    for k in grid_k:
        for q in grid_q:
            fit = fit_mppca(x, k, q, seed)
            rows.append({"k": k, "q": q, "loglik": round(fit["trace"][-1], 1), "params": parameter_count(d, k, q),
                         "bic": round(bic(fit, n, d), 1), "iterations": len(fit["trace"]),
                         "converged": fit["converged"]})
    return rows


def fit_summary(fit: dict, x: np.ndarray) -> dict:
    p, resp = fit["params"], fit["resp"]
    total = np.array([t.sum() + (x.shape[1] - len(t)) * s for t, s in zip(p["tops"], p["noises"])])
    entropy = -(resp * np.log(np.clip(resp, 1e-300, None))).sum(1)
    return {"weights": [round(float(w), 3) for w in sorted(p["weights"], reverse=True)],
            "noise_variance": quantiles(p["noises"]),
            "subspace_variance_share": quantiles([t.sum() / v for t, v in zip(p["tops"], total)]),
            "iterations": len(fit["trace"]), "converged": fit["converged"],
            "least_loglik_step": round(float(np.diff(fit["trace"]).min()), 6) if len(fit["trace"]) > 1 else None,
            "frame_max_responsibility": quantiles(resp.max(1)), "frame_entropy_nats": quantiles(entropy)}


def mixture_summary(mixtures: np.ndarray) -> dict:
    entropy = -(mixtures * np.log(np.clip(mixtures, 1e-300, None))).sum(1)
    return {"route_max_share": quantiles(mixtures.max(1)), "route_effective_components": quantiles(np.exp(entropy)),
            "components_leading_a_route": int(len(np.unique(mixtures.argmax(1))))}


def cut_summary(partition, cuts=range(2, 13)) -> list[dict]:
    out = []
    for k in cuts:
        sizes = sorted(np.bincount(np.asarray(partition(k)))[1:].tolist(), reverse=True)
        sizes = [s for s in sizes if s]
        out.append({"k": k, "sizes": sizes, "groups_of_1_or_2": sum(s <= 2 for s in sizes)})
    return out


def hellinger_vs_m15(mixtures: np.ndarray, points: np.ndarray) -> float:
    return round(float(spearmanr(pdist(hellinger_points(mixtures)), pdist(points))[0]), 4)


def stability(clouds, failing, ids, axes, k: int, q: int, seeds: int = 5) -> dict:
    """Best-match Jaccard of the axes to those from random 80% subsamples of the failing routes (passing routes kept,
    mixture refitted on the kept routes' frames), on the kept failing routes; and to those from fit seeds 1 and 2."""
    j71, rows = load("j71_motifs"), np.flatnonzero(failing)
    sub = []
    for seed in range(1, seeds + 1):
        drop = set(np.random.default_rng(seed).choice(rows, len(rows) - int(0.8 * len(rows)), replace=False).tolist())
        keep = [i for i in range(len(ids)) if i not in drop]
        again = source([clouds[i] for i in keep], failing[keep], [ids[i] for i in keep], "sub", k, q)[0][0]
        sub.append(j71.best_match(axes, again, {ids[i] for i in keep if failing[i]}))
    by_seed = [j71.best_match(axes, source(clouds, failing, ids, "seed", k, q, seed)[0][0]) for seed in (1, 2)]
    return {"subsample_per_axis_median": [round(float(v), 2) for v in np.median(sub, axis=0)],
            "subsample_median": round(float(np.median(sub)), 3),
            "fit_seed_per_axis": [[round(float(v), 2) for v in s] for s in by_seed],
            "fit_seed_median": round(float(np.median(by_seed)), 3)}


def route_bic(row: dict, frames: int, routes: int) -> float:
    """BIC with each route as one observation: the frames' log-likelihood scaled by routes / frames and the penalty
    log(routes). Frames within a route are serially dependent, so the frame BIC counts each route's evidence about
    frames / routes times over."""
    return -2 * row["loglik"] * routes / frames + row["params"] * np.log(routes)


def choose(grid: list[dict], frames: int | None = None, routes: int | None = None) -> dict:
    """The grid pair of least frame BIC, or of least route BIC when routes is given."""
    best = min(grid, key=lambda r: r["bic"] if routes is None else route_bic(r, frames, routes))
    return {"k": best["k"], "q": best["q"], "criterion": "frame BIC" if routes is None else "route BIC",
            "at_grid_edge_k": best["k"] in (GRID_K[0], GRID_K[-1]), "at_grid_edge_q": best["q"] in (GRID_Q[0], GRID_Q[-1])}


def saved_grid(path: Path, frames: int, dims: int) -> list[dict]:
    """The BIC grid an earlier output of this script saved, if it was fitted on the same frames over the same grid."""
    saved = json.loads(path.read_text())["diagnostics"]
    cells = {(r["k"], r["q"]) for r in saved["bic_grid"]}
    if (saved["frames_all_routes"], saved["dims"]) != (frames, dims) or cells != {(k, q) for k in GRID_K for q in GRID_Q}:
        raise SystemExit(f"j143: {path} holds a grid for other frames or another grid")
    return saved["bic_grid"]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("cache", type=Path, help="cache-w50.npz (m15's input; fits the frame projection)")
    parser.add_argument("frames", type=Path, help="frames.npz (per-frame layers 5, 8, 10, 20, last 50 frames)")
    parser.add_argument("--m15", type=Path, required=True, help="m15-source.json, which Ward on the points must reproduce")
    parser.add_argument("--m23", type=Path, required=True, help="m23.json, for the co-membership check")
    parser.add_argument("--k", type=int, help="components; with --q, skips the BIC choice (the grid is still reported)")
    parser.add_argument("--q", type=int, help="latent dimensions per component")
    parser.add_argument("--select", choices=("frames", "routes"), default="frames",
                        help="choose K and q by frame BIC (j143) or by route BIC, each route one observation (j144)")
    parser.add_argument("--grid", type=Path, help="an earlier output whose BIC grid is reused instead of refitted")
    parser.add_argument("--name", default="j143-mppca")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    cm, j71 = load("cache_methods"), load("j71_motifs")
    ids, failing, points = m15_points(args.cache)
    cloud_ids, cloud_failing, cloud_points, clouds = j123_aib.route_clouds(args.cache, args.frames)
    if cloud_ids != ids or not np.array_equal(cloud_failing, failing):
        raise SystemExit("j143: frames and the window cache disagree on routes or outcomes")
    gap = float(np.abs(cloud_points - points).max())
    if gap > 1e-3:
        raise SystemExit(f"j143: the frame space's route points are not m15's points (max gap {gap})")
    ward = cm.axes_from(points, failing, ids, "ward")[:BUDGET]
    if [set(a["rollouts"]) for a in ward] != [set(a["rollouts"]) for a in json.loads(args.m15.read_text())["axes"]]:
        raise SystemExit("j143: Ward on these points does not reproduce m15-source.json")
    x = np.concatenate(clouds)
    grid = saved_grid(args.grid, *x.shape) if args.grid else bic_grid(x)
    for row in grid:
        row["route_bic"] = round(route_bic(row, len(x), len(clouds)), 1)
    chosen = choose(grid, len(x), len(clouds) if args.select == "routes" else None)
    chosen |= {"k": args.k, "q": args.q, "overridden": True} if args.k and args.q else {}
    (axes, partition), mixtures, fit = source(clouds, failing, ids, args.name, chosen["k"], chosen["q"])
    rows = np.flatnonzero(failing)
    failing_points, failing_ids = failing_only(points, failing, ids)
    m23 = json.loads(args.m23.read_text())["axes"]
    checks = {"ward_reproduces_m15_source": True, "frame_space_max_gap_to_m15_points": round(gap, 6),
              "frames_all_routes": int(len(x)), "frames_failing": int(sum(len(clouds[i]) for i in rows)),
              "dims": int(x.shape[1]), "bic_grid": grid, "chosen": chosen} | {
        "fit": fit_summary(fit, x), "failing_mixtures": mixture_summary(mixtures[rows]),
        "spearman_hellinger_with_m15_distance": hellinger_vs_m15(mixtures[rows], failing_points),
        "cuts": cut_summary(partition), "axes": len(axes),
        "best_match_to_m15": [round(v, 2) for v in j71.best_match(axes, ward)],
        "m15_best_match_in_source": [round(v, 2) for v in j71.best_match(ward, axes)],
        "m15_axis_sizes": [len(a["rollouts"]) for a in ward]} | j71.comembership_checks(
        axes, ward, failing_ids, failing_points) | {
        "spearman_comembership_with_m23_comembership": j123_aib.comembership_with(axes, m23, failing_ids)} | stability(
        clouds, failing, ids, axes, chosen["k"], chosen["q"])
    out = {"method": args.name, "settings": vars(args) | {
        "cache": str(args.cache), "frames": str(args.frames), "m15": str(args.m15), "m23": str(args.m23),
        "output": str(args.output), "grid": str(args.grid) if args.grid else None, "fit_seed": 0,
        "init": "k-means n_init 4, hard responsibilities",
        "max_iter": MAX_ITER, "tol_per_frame": TOL, "noise_floor": NOISE_FLOOR, "grid_k": GRID_K, "grid_q": GRID_Q,
        "route_descriptor": "mean responsibility over all valid frames (window 50, 21 to 50 frames)",
        "cache_keys": "cache-w50.npz route_id, meta (success), driving_queries[:, 1 (window), 8]; frames.npz route_id, "
                      "meta, site, layers, frames[:, layers.index(8), 50 - n_frames:]"},
        "diagnostics": checks, "axes": axes}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps({"method": args.name, "diagnostics": checks}))


if __name__ == "__main__":
    main()
