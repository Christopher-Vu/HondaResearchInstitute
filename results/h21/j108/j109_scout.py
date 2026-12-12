"""Label-free scout after j108's score: where j108's grouping moves, and whether the codebook rule has an interior peak.

    PYTHONPATH=src python results/h21/j108/j109_scout.py CACHE_W50 FRAMES J108_SOURCE

Reads activations and pass/fail only. Prints (1) seed agreement at codebook sizes beyond j108's candidates; (2) j108's
source refitted with the LDA seed changed (codebook fixed) and with the codebook seed changed (LDA fixed), as
best-match Jaccard to j108's source; (3) the dominant-topic partition at cut 5 for LDA seeds 0 to 2, as adjusted Rand.
"""
import json
import sys
from itertools import combinations

import numpy as np
from sklearn.metrics import adjusted_rand_score

from discovery import j108_topics as t
from discovery.j76_sfa import BUDGET, load

cache, frames, source = sys.argv[1:4]
ids, failing, _, clouds = load("j59_topo").failing_clouds(cache, frames, 32, 0)
failing_ids = [ids[i] for i in np.flatnonzero(failing)]
j108 = json.load(open(source))["axes"]
size = 128
best = lambda axes: [round(v, 2) for v in load("j71_motifs").best_match(j108, axes)]
_, agreement = t.choose_size(np.concatenate(clouds), (256, 512))
print("seed agreement beyond 128:", {k: round(v, 3) for k, v in agreement.items()})


def source_axes(codebook_seed: int, lda_seed: int) -> list[dict]:
    counts, _ = t.documents(clouds, size, codebook_seed)
    partition = lambda k: t.topic_mix(counts, k, lda_seed).argmax(1)
    return load("cache_methods").axes_from_partitions(partition, np.ones(len(failing_ids), bool), failing_ids,
                                                      "s", budget=BUDGET)[:BUDGET]


for seed in (1, 2):
    print(f"LDA seed {seed}, codebook seed 0: j108's axes matched at", best(source_axes(0, seed)))
    print(f"codebook seed {seed}, LDA seed 0: j108's axes matched at", best(source_axes(seed, 0)))
counts, _ = t.documents(clouds, size, 0)
labels = [t.topic_mix(counts, 5, seed).argmax(1) for seed in (0, 1, 2)]
print("cut 5 dominant topics, adjusted Rand across LDA seeds 0-2:",
      [round(adjusted_rand_score(a, b), 3) for a, b in combinations(labels, 2)])
