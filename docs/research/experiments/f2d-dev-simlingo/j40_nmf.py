#!/usr/bin/env python3
"""j40: non-negative matrix factorisation of window activations, routes grouped by dominant atom (exploratory, H21b).

    PYTHONPATH=src python docs/research/experiments/f2d-dev-simlingo/j40_nmf.py CACHE_W50 --output j40-source.json

Input is m15's: `driving_queries` L8, 50-frame window mean, standardised over all routes, PCA 32 fitted on all
routes, scores standardised (cache_methods.py m03). NMF needs non-negative data, so each score is split into its
positive and negative parts (64 columns, a signed direction becomes two parts). For each K, NMF (`nndsvda` init, `random_state` seed) is fitted on all routes, blind to
pass/fail. Each atom is scaled to unit length and its loadings rescaled to match, so a route's loading on an atom is
how much of that atom it holds; a route's dominant atom is its largest loading. An axis is the failing routes whose
dominant atom is k. K runs 2, 3, 5 (the Ward cuts) and continues 6, 7, ... until 10 distinct axes (A2); within a K,
largest group first. Label-free: reads activations and the pass/fail flag only.

Audit note (2026-12-20, `results/h21/cite-audit-neurips-20261220-r30.md`; code and scores unchanged): the seed is
not inert. PCA here uses sklearn's randomized solver, and `nndsvda` starts from a randomized SVD (sklearn 1.9.0
`_initialize_nmf`), both seeded by `random_state`. Measured on H21b: `--seed 1` and `--seed 2` give different axis
files for j40 (at K 2, 3 and 5 at most one failing route changes atom, adjusted Rand 0.98 or more) and for j41
(adjusted Rand 0.45 to 0.71 at K 10 with only the NMF seed changed). Of K 2, 3, 5, 8, 10 and 12, only K 10 hit the
5000-iteration cap (the others stop after 246 to 684). NNDSVD is Boutsidis and Gallopoulos (2008); NMF, Lee and
Seung (1999) and Paatero and Tapper (1994). None of the three is cited in the j40 rows.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
from sklearn.decomposition import NMF, PCA

LAYER = 8
DIMS = 32
KS = (2, 3, 5)
BUDGET = 10


def standardise(x: np.ndarray) -> np.ndarray:
    sd = x.std(0)
    return (x - x.mean(0)) / np.where(sd > 0, sd, 1.0)


def signed_parts(z: np.ndarray) -> np.ndarray:
    return np.hstack([np.maximum(z, 0), np.maximum(-z, 0)])


def dominant_atoms(x: np.ndarray, k: int, seed: int) -> np.ndarray:
    model = NMF(n_components=k, init="nndsvda", random_state=seed, max_iter=5000, tol=1e-6)
    loadings = model.fit_transform(x)
    return np.argmax(loadings * np.linalg.norm(model.components_, axis=1), axis=1)


def axes_from_atoms(x: np.ndarray, failing: np.ndarray, ids: list[str], label: str, seed: int = 0,
                    ks: tuple[int, ...] = KS, budget: int = BUDGET) -> list[dict]:
    rows = np.flatnonzero(failing)
    schedule = list(ks) + list(range(max(ks) + 1, len(rows) + 1))
    axes, seen = [], set()
    for i, k in enumerate(schedule):
        if i >= len(ks) and len(axes) >= budget:
            break
        atom = dominant_atoms(x, k, seed)[rows]
        groups = sorted(({ids[rows[j]] for j in np.flatnonzero(atom == a)} for a in set(atom)), key=len, reverse=True)
        for g in groups:
            if frozenset(g) not in seen:
                seen.add(frozenset(g))
                axes.append({"name": f"{label} K {k} atom group {len(axes) + 1}", "rollouts": sorted(g)})
    return axes[:budget]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("cache", type=Path)
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--ks", type=int, nargs="+", default=list(KS), help="atom counts in order (j41: 10)")
    parser.add_argument("--name", default="j40-nmf-dominant-atom")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    with np.load(args.cache) as cache:
        ids = cache["route_id"].tolist()
        failing = np.array([not json.loads(m)["success"] for m in cache["meta"]])
        x = standardise(cache["driving_queries"][:, 1, LAYER].astype(np.float32))
    z = standardise(PCA(n_components=DIMS, random_state=args.seed).fit_transform(x))
    axes = axes_from_atoms(signed_parts(z), failing, ids, args.name, args.seed, tuple(args.ks))
    out = {"method": args.name, "settings": vars(args) | {"cache": str(args.cache), "output": str(args.output)},
           "axes": axes}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps({"method": args.name, "axes": [len(a["rollouts"]) for a in axes]}))


if __name__ == "__main__":
    main()
