#!/usr/bin/env python3
"""j108: failing routes as bags of quantised frames, grouped by the dominant topic of a topic model.

    PYTHONPATH=src python src/discovery/j108_topics.py CACHE_W50 FRAMES --m15 m15-source.json --output j108-source.json

Every earlier family summarises a route by a point, a trajectory or a distance between routes. A topic model asks
whether failure is instead a mix of recurring discrete states. Each valid frame of a failing route (frames.npz,
`driving_queries` L8) is put in m15's space: m15's projection, fitted on the route window means, applied to the frame
(j51's m15_frame_clouds, standardised PCA 32 scores; a route's window mean maps to its m15 point). k-means on every
frame of the failing routes quantises each frame to one codeword, and a route becomes a document of codeword counts.
Latent Dirichlet allocation (Blei, Ng and Jordan 2003, JMLR 3:993-1022; record and abstract verified 2026-12-19, body
not read, results/h21/cite-audit-neurips-20261219-r26.md; sklearn's batch variational version, which names Hoffman, Blei
and Bach 2010 as its source, default priors 1/k) models each document as a mix of k topics, each topic a distribution
over codewords. A route's group is its dominant topic. Axes follow m15's cut schedule
(cache_methods.axes_from_partitions): one LDA per cut k = 2, 3, 5, then 6, 7, ... until 10 distinct axes, largest first
within a cut. Topics at different k are separate fits, so they need not nest. `--group ward` (j109) drops the topic
model: Ward on the routes' bags, each the square root of its codeword frequencies (Euclidean distance there is the
Hellinger distance times sqrt 2), at the same cut schedule, so only the grouping changes.

The codebook size is chosen without labels from CODEBOOK_SIZES: the size whose frame assignments agree most across
k-means seeds 0, 1 and 2 (mean pairwise adjusted Rand index; ties go to the smaller size). The codebook used is seed 0
at that size. Reads activations and pass/fail only.

Diagnostics: the seed agreement per size; codeword use (frames per codeword, failing routes per codeword, codewords
held by one route, the share of a codeword's frames in its main route, run length in frames, distinct codewords per
route); the Spearman of the Hellinger distance between routes' codeword histograms with the distance between their m15
points (near 1 would mean the bag re-reads the mean); per cut 2 to 12 the dominant-topic group sizes and the median
largest topic weight (near 1 means each route is one topic, not a mix); axis sizes; stability over 5 random 80%
subsamples of the failing routes (codebook and LDA refitted); whether Ward on m15's points reproduces m15's source;
best-match Jaccard both ways to m15's axes; and j65's co-membership checks against m15.
"""
from __future__ import annotations

import argparse
import json
from itertools import combinations
from pathlib import Path

import numpy as np
from scipy.cluster.hierarchy import fcluster, linkage
from scipy.spatial.distance import pdist
from scipy.stats import spearmanr
from sklearn.cluster import KMeans
from sklearn.decomposition import LatentDirichletAllocation
from sklearn.metrics import adjusted_rand_score

from discovery.j76_sfa import BUDGET, load
from discovery.j91_affinity import failing_only, m15_points

CODEBOOK_SIZES = (32, 64, 128)
CODEBOOK_SEEDS = (0, 1, 2)
LDA_ITER = 200


def codebook(frames: np.ndarray, size: int, seed: int = 0) -> KMeans:
    return KMeans(n_clusters=size, n_init=4, random_state=seed).fit(frames)


def choose_size(frames: np.ndarray, sizes: tuple[int, ...] = CODEBOOK_SIZES,
                seeds: tuple[int, ...] = CODEBOOK_SEEDS) -> tuple[int, dict[int, float]]:
    """The codebook size whose frame assignments agree most across k-means seeds (mean pairwise adjusted Rand)."""
    agreement = {}
    for size in sizes:
        labels = [codebook(frames, size, seed).labels_ for seed in seeds]
        agreement[size] = float(np.mean([adjusted_rand_score(a, b) for a, b in combinations(labels, 2)]))
    return max(sizes, key=lambda s: (agreement[s], -s)), agreement


def documents(clouds: list[np.ndarray], size: int, seed: int = 0) -> tuple[np.ndarray, list[np.ndarray]]:
    """(routes, size) codeword counts and each route's codeword sequence, from one codebook fitted on every frame."""
    model = codebook(np.concatenate(clouds), size, seed)
    codes = np.split(model.labels_, np.cumsum([len(c) for c in clouds])[:-1])
    return np.stack([np.bincount(c, minlength=size) for c in codes]), codes


def topic_mix(counts: np.ndarray, topics: int, seed: int = 0) -> np.ndarray:
    """(routes, topics) document-topic weights of a batch LDA, each row summing to 1."""
    return LatentDirichletAllocation(n_components=topics, learning_method="batch", max_iter=LDA_ITER,
                                     random_state=seed).fit_transform(counts)


def hellinger_points(counts: np.ndarray) -> np.ndarray:
    return np.sqrt(counts / counts.sum(1, keepdims=True))


def grouping(counts: np.ndarray, group: str, seed: int = 0):
    """partition(k) -> one label per route: the dominant topic of an LDA with k topics, or Ward's k clusters on the
    Hellinger points. Also the LDA mixes, filled as partition is called (empty for Ward)."""
    mixes: dict[int, np.ndarray] = {}
    if group == "ward":
        tree = linkage(hellinger_points(counts), method="ward")
        return (lambda k: fcluster(tree, t=k, criterion="maxclust")), mixes

    def dominant(k: int) -> np.ndarray:
        if k not in mixes:
            mixes[k] = topic_mix(counts, k, seed)
        return mixes[k].argmax(1)

    return dominant, mixes


def topic_axes(clouds: list[np.ndarray], ids: list[str], name: str, size: int, seed: int = 0, group: str = "lda"):
    """Groups at m15's cut schedule; also the counts, the codeword sequences and partition(k) with its LDA mixes."""
    counts, codes = documents(clouds, size, seed)
    partition, mixes = grouping(counts, group, seed)
    axes = load("cache_methods").axes_from_partitions(partition, np.ones(len(ids), bool), ids, name, budget=BUDGET)
    return axes[:BUDGET], counts, codes, (partition, mixes)


def quantiles(values) -> list[float]:
    return [round(float(v), 2) for v in np.quantile(values, (0, 0.1, 0.25, 0.5, 0.75, 0.9, 1))]


def codeword_use(counts: np.ndarray, codes: list[np.ndarray]) -> dict:
    used = counts[:, counts.sum(0) > 0]
    runs = [np.diff(np.flatnonzero(np.diff(np.r_[-1, c, -1]) != 0)) for c in codes]
    return {"frames_per_codeword": quantiles(used.sum(0)), "routes_per_codeword": quantiles((used > 0).sum(0)),
            "codewords_in_one_route": int(((used > 0).sum(0) == 1).sum()),
            "main_route_share_per_codeword": quantiles(used.max(0) / used.sum(0)),
            "run_length_frames": quantiles(np.concatenate(runs)),
            "distinct_codewords_per_route": quantiles((counts > 0).sum(1))}


def hellinger_vs_m15(counts: np.ndarray, points: np.ndarray) -> float:
    return round(float(spearmanr(pdist(hellinger_points(counts)), pdist(points))[0]), 4)


def cut_summary(partition, mixes: dict[int, np.ndarray], cuts=range(2, 13)) -> list[dict]:
    """Group sizes per cut (the near-singleton check) and, for LDA, the median largest topic weight."""
    out = []
    for k in cuts:
        labels = np.asarray(partition(k))
        row = {"k": k, "sizes": sorted(np.unique(labels, return_counts=True)[1].tolist(), reverse=True)}
        if k in mixes:
            row["median_largest_weight"] = round(float(np.median(mixes[k].max(1))), 3)
        out.append(row)
    return out


def stability(clouds: list[np.ndarray], ids: list[str], axes: list[dict], size: int, group: str,
              seeds: int = 5) -> dict:
    """Best-match Jaccard of the axes to those from random 80% subsamples of the failing routes, on the kept routes."""
    j71 = load("j71_motifs")
    sub = []
    for seed in range(1, seeds + 1):
        keep = np.sort(np.random.default_rng(seed).choice(len(ids), int(0.8 * len(ids)), replace=False))
        kept = [ids[i] for i in keep]
        again = topic_axes([clouds[i] for i in keep], kept, "sub", size, group=group)[0]
        sub.append(j71.best_match(axes, again, set(kept)))
    return {"subsample_per_axis_median": [round(float(v), 2) for v in np.median(sub, axis=0)],
            "subsample_median": round(float(np.median(sub)), 3)}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("cache", type=Path, help="cache-w50.npz (m15's input; fits the frame projection)")
    parser.add_argument("frames", type=Path, help="frames.npz (per-frame L8, last 50 frames)")
    parser.add_argument("--m15", type=Path, required=True, help="m15-source.json, which Ward on the points must reproduce")
    parser.add_argument("--group", choices=("lda", "ward"), default="lda",
                        help="dominant LDA topic per cut (j108) or Ward on the Hellinger points of the bags (j109)")
    parser.add_argument("--name", default="j108-topics")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    cm, j71 = load("cache_methods"), load("j71_motifs")
    ids, failing, points = m15_points(args.cache)
    failing_points, failing_ids = failing_only(points, failing, ids)
    cloud_ids, cloud_failing, _, clouds = load("j59_topo").failing_clouds(args.cache, args.frames, 32, 0)
    if cloud_ids != ids or not np.array_equal(cloud_failing, failing):
        raise SystemExit("j108: frames.npz and the window cache disagree on routes or outcomes")
    ward = cm.axes_from(points, failing, ids, "ward")[:BUDGET]
    m15 = [set(a["rollouts"]) for a in json.loads(args.m15.read_text())["axes"]]
    if [set(a["rollouts"]) for a in ward] != m15:
        raise SystemExit("j108: Ward on these points does not reproduce m15-source.json")
    size, agreement = choose_size(np.concatenate(clouds))
    axes, counts, codes, (partition, mixes) = topic_axes(clouds, failing_ids, args.name, size, group=args.group)
    checks = {"ward_reproduces_m15_source": True, "frames": int(sum(len(c) for c in clouds)),
              "codebook_seed_agreement": {str(s): round(v, 3) for s, v in agreement.items()}, "codebook_size": size,
              "lda_cuts_fitted": sorted(mixes)} | codeword_use(counts, codes) | {
        "spearman_hellinger_with_m15_distance": hellinger_vs_m15(counts, failing_points),
        "cuts": cut_summary(partition, mixes), "axes": len(axes),
        "best_match_to_m15": [round(v, 2) for v in j71.best_match(axes, ward)],
        "m15_best_match_in_source": [round(v, 2) for v in j71.best_match(ward, axes)],
        "m15_axis_sizes": [len(a["rollouts"]) for a in ward]} | j71.comembership_checks(
        axes, ward, failing_ids, failing_points) | stability(clouds, failing_ids, axes, size, args.group)
    out = {"method": args.name, "settings": vars(args) | {"cache": str(args.cache), "frames": str(args.frames),
                                                         "m15": str(args.m15), "output": str(args.output),
                                                         "codebook_sizes": CODEBOOK_SIZES, "lda_iter": LDA_ITER},
           "diagnostics": checks, "axes": axes}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps({"method": args.name, "diagnostics": checks}))


if __name__ == "__main__":
    main()
