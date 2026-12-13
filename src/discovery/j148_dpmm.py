#!/usr/bin/env python3
"""j148: failing routes grouped by their mean responsibility under a Dirichlet-process Gaussian mixture of frames.

    PYTHONPATH=src python src/discovery/j148_dpmm.py CACHE_W50 FRAMES --m15 m15-source.json --m23 m23.json \
        --output j148-source.json

Every valid frame of every route (all 593, passing ones included; frames.npz `frames` at layer 8 of
`driving_queries`, the last `n_frames` of 50) is put in m15's space by j51's m15_frame_clouds, as in j123. One
Dirichlet-process mixture of diagonal Gaussians (sklearn BayesianGaussianMixture, stick-breaking prior with
concentration gamma, truncated at T components, fitted by variational Bayes; Blei and Jordan 2006, not checked against
the citation ledger) is fitted on all those frames, so no failure label enters the fit. Each failing route is its mean
posterior responsibility over its valid frames (W = all of them, 21 to 50, as j123). Its point is the square root of
that vector (the Hellinger embedding: unit-length rows, Euclidean distance = sqrt 2 times Hellinger distance). Ward on
the 174 failing points, cut on m15's schedule (cuts 2, 3, 5, then 6, 7, ... until 10 distinct axes, largest first).

Label-free choice of T and gamma, fixed before any H21b output: at each T in 30, 60, 120, fit gamma in 0.1, 1, 10 and
keep the gamma with the highest evidence lower bound (ELBO, corrected as in `elbo`); accept the first T at which that
fit leaves at least 5 components at or below 1% weight (the truncation does not bind). Diagonal covariance stays unless
the within-component correlation check argues otherwise (reported; a later one-change try).

Gates (the script stops otherwise): the two files agree on routes and outcomes; the frame space's route points equal
m15's points; Ward on m15's points reproduces m15-source.json. Reads activations and pass/fail only.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
from joblib import Parallel, delayed
from scipy.spatial.distance import pdist
from scipy.stats import spearmanr
from sklearn.mixture import BayesianGaussianMixture

from discovery.j76_sfa import BUDGET, load, ward_axes
from discovery.j91_affinity import failing_only, m15_points
from discovery.j123_aib import comembership_with, route_clouds
from discovery.j128_hmm import cut_summary

TRUNCATIONS = (30, 60, 120)
CONCENTRATIONS = (0.1, 1.0, 10.0)
USED = 0.01  # a component is used when its expected weight is above 1%
SLACK = 5  # the truncation binds when fewer than 5 components are at or below 1%
N_INIT = 4
# sklearn's default tol (1e-3 on the bound summed over frames). A per-frame 1e-3 stops before redundant components are
# pruned: on the planted routes of the tests it left 9 components above 1% for 3 Gaussians; the default leaves 3.
MAX_ITER = 2000
JOBS = 4


def fit_mixture(frames: np.ndarray, truncation: int, concentration: float, seed: int = 0) -> BayesianGaussianMixture:
    return BayesianGaussianMixture(
        n_components=truncation, covariance_type="diag", weight_concentration_prior_type="dirichlet_process",
        weight_concentration_prior=concentration, n_init=N_INIT, max_iter=MAX_ITER, random_state=seed).fit(frames)


def fit_all(jobs: list[tuple]) -> list[BayesianGaussianMixture]:
    """fit_mixture on each (frames, truncation, concentration, seed), in parallel threads (numpy releases the GIL)."""
    return Parallel(n_jobs=JOBS, prefer="threads")(delayed(fit_mixture)(*job) for job in jobs)


def elbo(model: BayesianGaussianMixture) -> float:
    """sklearn's lower bound plus the term it drops that depends on gamma. Each of the T Beta(1, gamma) stick priors
    has normaliser B(1, gamma) = 1 / gamma, so the full bound is higher by T log gamma. Bounds at one T and different
    gamma then compare; bounds at different T do not, since other dropped constants scale with T."""
    return float(model.lower_bound_ + model.n_components * np.log(model.weight_concentration_prior_))


def used(model: BayesianGaussianMixture) -> int:
    return int((model.weights_ > USED).sum())


def fit_row(model: BayesianGaussianMixture) -> dict:
    return {"T": model.n_components, "gamma": float(model.weight_concentration_prior_), "elbo": round(elbo(model), 1),
            "sklearn_lower_bound": round(float(model.lower_bound_), 1), "used_above_1pct": used(model),
            "converged": bool(model.converged_), "n_iter": int(model.n_iter_)}


def choose(frames: np.ndarray, truncations=TRUNCATIONS, concentrations=CONCENTRATIONS, seed: int = 0):
    """The label-free rule above. Returns the chosen model, one row per fit, and whether the last T tried still binds."""
    grid = []
    for t in truncations:
        fits = fit_all([(frames, t, c, seed) for c in concentrations])
        grid += [fit_row(m) for m in fits]
        best = max(fits, key=elbo)
        if used(best) <= t - SLACK:
            return best, grid, False
    return best, grid, True


def route_vectors(clouds: list[np.ndarray], model: BayesianGaussianMixture) -> np.ndarray:
    """(routes, T): each route's mean posterior responsibility over its valid frames."""
    return np.stack([model.predict_proba(c).mean(0) for c in clouds])


def failing_axes(vectors: np.ndarray, failing: np.ndarray, ids: list[str], name: str):
    """Ward on the Hellinger embedding of the failing routes' vectors, m15's cut schedule, first 10."""
    rows = np.flatnonzero(failing)
    points = np.sqrt(vectors[rows])
    return ward_axes(points, [ids[i] for i in rows], name), points


def sources(runs: list[tuple], concentration: float) -> list[tuple]:
    """For each run (clouds, failing, ids, name, truncation, seed): one mixture on the run's frames (fitted in
    parallel), then (axes, failing points, model)."""
    models = fit_all([(np.concatenate(c), t, concentration, seed) for c, _, _, _, t, seed in runs])
    return [failing_axes(route_vectors(c, m), f, i, n) + (m,) for (c, f, i, n, _, _), m in zip(runs, models)]


def source(clouds, failing, ids, name, truncation: int, concentration: float, seed: int = 0):
    return sources([(clouds, failing, ids, name, truncation, seed)], concentration)[0]


def within_component_correlation(frames: np.ndarray, model: BayesianGaussianMixture) -> dict:
    """Diagonal-covariance check: per used component, the mean absolute off-diagonal correlation of the frames,
    weighted by responsibility."""
    resp, out = model.predict_proba(frames), []
    for k in np.flatnonzero(model.weights_ > USED):
        w = resp[:, k] / resp[:, k].sum()
        centred = frames - w @ frames
        cov = (centred * w[:, None]).T @ centred
        corr = cov / np.sqrt(np.outer(np.diag(cov), np.diag(cov)))
        out.append(np.abs(corr[~np.eye(len(corr), dtype=bool)]).mean())
    return {"within_component_mean_abs_corr_median": round(float(np.median(out)), 3),
            "within_component_mean_abs_corr_max": round(float(np.max(out)), 3)}


def stability(clouds, failing, ids, axes, truncation, concentration, seeds: int = 5) -> dict:
    """Best-match Jaccard of the axes to those from random 80% subsamples of the failing routes (passing routes kept,
    mixture refitted at the chosen T and gamma on the kept routes' frames), on the kept failing routes."""
    j71, rows, runs = load("j71_motifs"), np.flatnonzero(failing), []
    for seed in range(1, seeds + 1):
        drop = set(np.random.default_rng(seed).choice(rows, len(rows) - int(0.8 * len(rows)), replace=False).tolist())
        keep = [i for i in range(len(ids)) if i not in drop]
        runs.append(([clouds[i] for i in keep], failing[keep], [ids[i] for i in keep], "sub", truncation, 0))
    sub = [j71.best_match(axes, again, {i for i, f in zip(run[2], run[1]) if f})
           for run, (again, _, _) in zip(runs, sources(runs, concentration))]
    return {"subsample_per_axis_median": [round(float(v), 2) for v in np.median(sub, axis=0)],
            "subsample_median": round(float(np.median(sub)), 3)}


def sensitivity(clouds, failing, ids, axes, ward, truncation, concentration) -> list[dict]:
    """Report only: the source at mixture seeds 1 and 2, and at twice the truncation."""
    j71, out = load("j71_motifs"), []
    runs = [(clouds, failing, ids, label, t, seed)
            for label, t, seed in (("seed 1", truncation, 1), ("seed 2", truncation, 2), ("2T", 2 * truncation, 0))]
    for run, (other, _, model) in zip(runs, sources(runs, concentration)):
        out.append({"run": run[3]} | fit_row(model) | {
            "axis_sizes": [len(a["rollouts"]) for a in other],
            "chosen_axes_best_match_here": [round(v, 2) for v in j71.best_match(axes, other)],
            "m15_best_match_here": [round(v, 2) for v in j71.best_match(ward, other)]})
    return out


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("cache", type=Path, help="cache-w50.npz (m15's input; fits the frame projection)")
    parser.add_argument("frames", type=Path, help="frames.npz (per-frame layers 5, 8, 10, 20, last 50 frames)")
    parser.add_argument("--m15", type=Path, required=True, help="m15-source.json, which Ward on the points must reproduce")
    parser.add_argument("--m23", type=Path, required=True, help="m23.json, for the co-membership check")
    parser.add_argument("--name", default="j148-dpmm")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    cm, j71 = load("cache_methods"), load("j71_motifs")
    ids, failing, points = m15_points(args.cache)
    cloud_ids, cloud_failing, cloud_points, clouds = route_clouds(args.cache, args.frames)
    if cloud_ids != ids or not np.array_equal(cloud_failing, failing):
        raise SystemExit("j148: frames and the window cache disagree on routes or outcomes")
    gap = float(np.abs(cloud_points - points).max())
    if gap > 1e-3:
        raise SystemExit(f"j148: the frame space's route points are not m15's points (max gap {gap})")
    ward = cm.axes_from(points, failing, ids, "ward")[:BUDGET]
    if [set(a["rollouts"]) for a in ward] != [set(a["rollouts"]) for a in json.loads(args.m15.read_text())["axes"]]:
        raise SystemExit("j148: Ward on these points does not reproduce m15-source.json")
    frames = np.concatenate(clouds)
    model, grid, binds = choose(frames)
    t, gamma = model.n_components, float(model.weight_concentration_prior_)
    vectors = route_vectors(clouds, model)
    axes, hellinger = failing_axes(vectors, failing, ids, args.name)
    m15_failing, failing_ids = failing_only(points, failing, ids)
    rows = np.flatnonzero(failing)
    effective = np.exp(-np.sum(np.where(vectors[rows] > 0, vectors[rows] * np.log(vectors[rows]), 0), axis=1))
    checks = {"ward_reproduces_m15_source": True, "frame_space_max_gap_to_m15_points": round(gap, 6),
              "frames_all_routes": len(frames), "frames_failing": int(sum(len(clouds[i]) for i in rows)),
              "fits": grid, "chosen": fit_row(model), "truncation_binds_at_largest_T": binds,
              "weights_sorted": [round(float(w), 4) for w in np.sort(model.weights_)[::-1]],
              "weight_at_or_below_1pct_total": round(float(model.weights_[model.weights_ <= USED].sum()), 4)} | (
        within_component_correlation(frames, model)) | {
        "failing_components_above_1pct_in_any_route": int((vectors[rows].max(0) > USED).sum()),
        "failing_effective_components_quantiles": [round(float(v), 2) for v in
                                                   np.quantile(effective, [0, 0.1, 0.5, 0.9, 1])],
        "failing_dominant_component_counts": sorted(np.bincount(vectors[rows].argmax(1)).tolist(), reverse=True),
        "spearman_hellinger_with_m15_distance": round(float(spearmanr(pdist(hellinger), pdist(m15_failing))[0]), 4),
        "cuts": cut_summary(hellinger), "axes": len(axes),
        "best_match_to_m15": [round(v, 2) for v in j71.best_match(axes, ward)],
        "m15_best_match_in_source": [round(v, 2) for v in j71.best_match(ward, axes)],
        "m15_axis_sizes": [len(a["rollouts"]) for a in ward]} | j71.comembership_checks(
        axes, ward, failing_ids, m15_failing) | {
        "spearman_comembership_with_m23_comembership": comembership_with(
            axes, json.loads(args.m23.read_text())["axes"], failing_ids)} | stability(
        clouds, failing, ids, axes, t, gamma) | {
        "sensitivity_report_only": sensitivity(clouds, failing, ids, axes, ward, t, gamma)}
    out = {"method": args.name, "settings": vars(args) | {
        "cache": str(args.cache), "frames": str(args.frames), "m15": str(args.m15), "m23": str(args.m23),
        "output": str(args.output), "T": t, "gamma": gamma, "covariance": "diag", "mixture_seed": 0, "n_init": N_INIT,
        "max_iter": MAX_ITER, "tol": "sklearn default",
        "cache_keys": "cache-w50.npz route_id, meta (success), driving_queries[:, 1 (window), 8]; frames.npz route_id, "
                      "meta, site, layers, n_frames, frames[:, layers.index(8), 50 - n_frames:]"},
        "diagnostics": checks, "axes": axes}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps({"method": args.name, "diagnostics": checks}))


if __name__ == "__main__":
    main()
