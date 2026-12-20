#!/usr/bin/env python3
"""j38: group, then verify on the other view (exploratory, H21b; family B, held-out evidence for an axis).

    PYTHONPATH=src python docs/research/experiments/f2d-dev-simlingo/j38_verify.py CACHE CACHE_W50 --output j38.json

Candidates: m03-like clusterings (standardise, PCA 32 on all routes, Ward on the failing routes; unlike m03, the PCA
scores are not standardised before Ward, see the audit note below) of eight views, the route
mean and the 50-frame window mean at `driving_queries` L5, L8, L10 and L20; every cluster at cuts 2 to 10 with at
least MIN_SIZE routes. Verification: can a classifier tell the group from the other failing routes on held-out folds,
reading only the other summary? A group formed on a route view is verified on the four window views, and the
reverse, because a classifier on the features that formed a Ward cluster separates it by construction. Verifier
features: each of the four views standardised, PCA 16 on all routes, then standardised over the failing routes;
classifier a balanced L2 logistic regression (C 0.1); 5 repeats of stratified 5-fold over the failing routes (seeds
0 to 4); out-of-fold AUROC averaged over repeats. Rank by that AUROC minus its Hanley-McNeil standard error, so a
small group needs more evidence; a candidate within Jaccard 0.8 of one kept is skipped (pool_axes.py's rule). Top 10.
`--verifier early` (j39) verifies every group on the early-route summary (`cache.npz` slot 2) at the same four
layers instead, which shares no frames with the 50-frame approach window.
Label-free: reads activations and the pass/fail flag only.

Audit note (2026-12-20, `results/h21/cite-audit-neurips-20261220-r30.md`; code and scores unchanged): m03
(`cache_methods.py`) standardises the PCA scores before Ward and this script does not, so the candidates are not m03's
groups. Measured on H21b: of whole-route L8's 9 axes with 5 or more routes, 1 is a candidate (best-match Jaccard of
the others 0.56 to 0.86; the 12-route axis 0.857); with standardised scores all 9 would be, and the candidate count
would be 107, not 123. The Hanley-McNeil (1982) standard error pairs Q1 with the group's count (the paper's body was
not read); under the exponential model behind Q1 and Q2 it matches a Monte Carlo SD within 0.0004, and swapping the
two counts would not (measured).
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
from scipy.cluster.hierarchy import fcluster, linkage
from sklearn.decomposition import PCA
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import StratifiedKFold

LAYERS = (5, 8, 10, 20)
FAMILIES = ("route", "window50")
FORM_DIMS = 32
VERIFY_DIMS = 16
CUTS = tuple(range(2, 11))
MIN_SIZE = 5
REPEATS = 5
FOLDS = 5
SKIP = 0.8
BUDGET = 10


def standardise(x: np.ndarray) -> np.ndarray:
    sd = x.std(0)
    return (x - x.mean(0)) / np.where(sd > 0, sd, 1.0)


def jaccard(a: set, b: set) -> float:
    return len(a & b) / len(a | b) if a | b else 0.0


def candidates(z: np.ndarray, min_size: int = MIN_SIZE) -> list[frozenset]:
    """Ward clusters of the rows of z (failing routes) at every cut, as index sets, without repeats."""
    tree = linkage(z, "ward")
    found = []
    for k in CUTS:
        labels = fcluster(tree, k, "maxclust")
        for c in np.unique(labels):
            g = frozenset(np.flatnonzero(labels == c).tolist())
            if len(g) >= min_size and len(g) < len(z) and g not in found:
                found.append(g)
    return found


def hanley_mcneil_se(auc: float, n_pos: int, n_neg: int) -> float:
    q1, q2 = auc / (2 - auc), 2 * auc ** 2 / (1 + auc)
    var = (auc * (1 - auc) + (n_pos - 1) * (q1 - auc ** 2) + (n_neg - 1) * (q2 - auc ** 2)) / (n_pos * n_neg)
    return float(np.sqrt(max(var, 0.0)))


def held_out_auroc(x: np.ndarray, member: np.ndarray) -> float:
    aucs = []
    for seed in range(REPEATS):
        score = np.empty(len(x))
        for train, test in StratifiedKFold(FOLDS, shuffle=True, random_state=seed).split(x, member):
            model = LogisticRegression(C=0.1, class_weight="balanced", max_iter=2000).fit(x[train], member[train])
            score[test] = model.decision_function(x[test])
        aucs.append(roc_auc_score(member, score))
    return float(np.mean(aucs))


def verified(groups: list[tuple[str, frozenset]], verifiers: dict[str, np.ndarray], n: int,
             verifier: str = "other") -> list[dict]:
    rows = []
    for family, g in groups:
        other = FAMILIES[1 - FAMILIES.index(family)] if verifier == "other" else verifier
        member = np.zeros(n, bool)
        member[list(g)] = True
        auc = held_out_auroc(verifiers[other], member)
        rows.append({"family": family, "members": g, "auroc": auc,
                     "evidence": auc - hanley_mcneil_se(auc, len(g), n - len(g))})
    return rows


def ranked(rows: list[dict]) -> list[dict]:
    kept = []
    for row in sorted(rows, key=lambda r: (-r["evidence"], -len(r["members"]), sorted(r["members"]))):
        if all(jaccard(set(row["members"]), set(k["members"])) < SKIP for k in kept):
            kept.append(row)
        if len(kept) == BUDGET:
            break
    return kept


def load(cache_path: Path, w50_path: Path) -> tuple[list[str], np.ndarray, dict[str, list[np.ndarray]]]:
    with np.load(cache_path) as cache, np.load(w50_path) as w50:
        ids = cache["route_id"].tolist()
        if w50["route_id"].tolist() != ids:
            raise ValueError("cache and 50-frame cache rows differ")
        failing = np.array([not json.loads(m)["success"] for m in cache["meta"]])
        views = {"route": [standardise(cache["driving_queries"][:, 0, layer].astype(np.float32)) for layer in LAYERS],
                 "window50": [standardise(w50["driving_queries"][:, 1, layer].astype(np.float32)) for layer in LAYERS],
                 "early": [standardise(cache["driving_queries"][:, 2, layer].astype(np.float32)) for layer in LAYERS]}
    return ids, failing, views


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("cache", type=Path)
    parser.add_argument("cache_w50", type=Path)
    parser.add_argument("--verifier", choices=("other", "early"), default="other")
    parser.add_argument("--name", default="j38-verify")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    ids, failing, views = load(args.cache, args.cache_w50)
    fail_ids = [ids[i] for i in np.flatnonzero(failing)]
    groups, verifiers = [], {}
    for family, blocks in views.items():
        if family in FAMILIES:
            for x in blocks:
                z = PCA(n_components=FORM_DIMS, random_state=0).fit_transform(x)
                groups += [(family, g) for g in candidates(z[failing])]
        verifiers[family] = standardise(np.hstack(
            [PCA(n_components=VERIFY_DIMS, random_state=0).fit_transform(x)[failing] for x in blocks]))
    seen, unique = set(), []
    for family, g in groups:
        if (family, g) not in seen:
            seen.add((family, g))
            unique.append((family, g))
    kept = ranked(verified(unique, verifiers, len(fail_ids), args.verifier))
    out = {"method": args.name, "settings": vars(args) | {k: str(getattr(args, k)) for k in ("cache", "cache_w50", "output")},
           "candidates": len(unique),
           "axes": [{"name": f"{args.name} axis {i + 1}", "rollouts": sorted(fail_ids[j] for j in r["members"]),
                     "formed_on": r["family"], "auroc": round(r["auroc"], 4), "evidence": round(r["evidence"], 4)}
                    for i, r in enumerate(kept)]}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps({"method": args.name, "candidates": len(unique),
                      "axes": [(len(a["rollouts"]), a["formed_on"], a["auroc"]) for a in out["axes"]]}))


if __name__ == "__main__":
    main()
