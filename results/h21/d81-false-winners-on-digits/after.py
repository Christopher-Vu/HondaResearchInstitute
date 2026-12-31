"""D81, a look after the counts (not planned, no word comes from it): why does the middle of the interval not lie on the lead, and what do other cluster seeds do?

Asked for by the critic of the report on 2026-12-31. It uses the failures, lists, scorer, shuffles and draws of run.py, so the counts of the study must come
back here before anything new is written. `held`: the best group of each type and each k is the one of the full pool (equal ones: the earlier place) in all
draws, as in D79. `centred`: both ends are moved by the same amount, so that their middle lies on the lead. Neither is a method. They are probes.

    export PYTHONPATH=src OMP_NUM_THREADS=1; AFTER="/opt/miniconda3/bin/python results/h21/d81-false-winners-on-digits/after.py"
    $AFTER TEMP 0; $AFTER TEMP 1; $AFTER TEMP 2     # one pool each, can run side by side. TEMP lies outside the repository
    $AFTER TEMP write                               # after.json
"""
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np
from scipy.stats import spearmanr
from sklearn.cluster import KMeans

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("d81_run_again", HERE / "run.py")
run = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = run
spec.loader.exec_module(run)

STORED = HERE / "results.json"
SEEDS = (1, 2, 3)
WITH_CLUSTERS = [pair for pair in run.TEN_PAIRS if pair[0] == 1]
NAMES = [run.pair_name(pair) for pair in run.PAIRS]


def free_and_held(held: np.ndarray, size: np.ndarray, labels: np.ndarray, types: int, drawn: np.ndarray) -> np.ndarray:
    """(free or held, lists, draws), the paper's score."""
    total, lists = np.zeros((2, len(held), drawn.shape[1])), np.arange(len(held))[:, None]
    for t in range(types):
        behind = np.flatnonzero(labels == t)
        both = held[:, :, behind] @ drawn[behind]
        overlap = both / np.maximum(size + drawn[behind].sum(axis=0) - both, 1)
        total[0] += np.maximum.accumulate(overlap, axis=1).mean(axis=1)
        full = overlap[:, :, 0]
        best = np.array([[np.argmax(one[:k + 1]) for k in range(run.TEN)] for one in full])
        total[1] += overlap[lists, best].mean(axis=1)
    return total / types


def shifts(bench) -> dict:
    """Lead, both ends, and both ends with the best group held, each (tries, pairs)."""
    found = []
    for attempt in range(run.TRIES):
        twins = bench.twins(bench.twin_orders(run.STREAM, attempt))
        held, size = np.concatenate([bench.held, twins]), np.concatenate([bench.size, twins @ bench.drawn])
        both = free_and_held(held, size, bench.dealt(run.STREAM, attempt), bench.types, bench.drawn)
        lead, low, high = run.compare(both[:, run.FIRST], both[:, run.SECOND])
        found.append([lead[0], low[0], high[0], low[1], high[1]])
    lead, low, high, held_low, held_high = np.moveaxis(np.array(found), 1, 0)
    middle = (low + high) / 2 - lead
    winners = lambda lower, upper: (run.named(lower, upper) > 0).sum(axis=0).tolist()
    return {"as it is": winners(low, high), "centred": winners(low - middle, high - middle), "held": winners(held_low, held_high),
            "shift": middle.mean(axis=0).tolist(), "shift held": ((held_low + held_high) / 2 - lead).mean(axis=0).tolist()}


def other_seeds(bench, x: np.ndarray) -> dict:
    """Maker 1 with another start of k-means: winners of the four pairs that hold it."""
    counts = {}
    for seed in SEEDS:
        labels = KMeans(n_clusters=10, n_init=10, random_state=seed).fit(x).labels_
        changed = run.Bench(bench.pool, bench.labels, [run.placed(run.groups_of(labels)), *bench.lists[1:]], bench.drawn)
        total = np.zeros(len(WITH_CLUSTERS), int)
        for attempt in range(run.TRIES):
            score = changed.score(bench.dealt(run.STREAM, attempt))[0]
            _, low, high = run.compare(score[[a - 1 for a, _ in WITH_CLUSTERS]], score[[b - 1 for _, b in WITH_CLUSTERS]])
            total += run.named(low, high) > 0
        counts[seed] = dict(zip(map(run.pair_name, WITH_CLUSTERS), total.tolist()))
    return counts


def one_pool(temp: Path, pool: int) -> None:
    images, answers = run.digits()
    found = run.pool_and_lists(images, answers, pool)
    bench = run.bench_of(found, pool)
    (temp / f"after-{pool}.json").write_text(json.dumps({"shift": shifts(bench), "seeds": other_seeds(bench, images[found["failures"]])}))


def eight(counts: dict) -> dict:
    some = [counts[run.pair_name(pair)] for pair in run.EIGHT]
    return {"start above 5%": sum(map(run.starts_above, some)), "end at or below 5%": sum(map(run.ends_at_or_below, some))}


def write(temp: Path) -> None:
    stored, pools = json.loads(STORED.read_text())["pools"], []
    for pool in run.POOLS:
        new, old = json.loads((temp / f"after-{pool}.json").read_text()), stored[pool][run.SCORES[0]]
        printed = {name: cell["winners"] for name, cell in old["rates"].items()}
        shift = {way: dict(zip(NAMES, values)) for way, values in new["shift"].items()}
        if shift["as it is"] != printed:
            sys.exit(f"pool {pool}: the counts of the study did not come back, so nothing is written")
        gaps = [abs(gap) for gap in old["part_a"]["differences_in_chance_level"].values()]
        ten = [run.pair_name(pair) for pair in run.TEN_PAIRS]
        pools.append({"pairs": shift, "eight pairs, centred": eight(shift["centred"]), "eight pairs, held": eight(shift["held"]),
                      "rank correlation of part A": {way: float(spearmanr(gaps, [shift[way][name] for name in ten]).statistic) for way in ("as it is", "centred", "held")},
                      "k-means seeds": {seed: {"winners": counts, "eight pairs": eight(printed | counts)} for seed, counts in new["seeds"].items()}})
    note = "D81, not planned, after the counts. Winners of 2,000 tries, the paper's score, shuffled digits. No word comes from it, and neither `held` nor `centred` is a method"
    (HERE / "after.json").write_text(json.dumps({"note": note, "pools": pools}, indent=1) + "\n")


if __name__ == "__main__":
    folder, part = Path(sys.argv[1]), sys.argv[2]
    if folder.resolve().is_relative_to(run.REPO):
        sys.exit("the temporary folder has to lie outside the repository")
    write(folder) if part == "write" else one_pool(folder, int(part))
    print(part, "done")
