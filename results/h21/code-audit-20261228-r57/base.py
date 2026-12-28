"""Code audit r57, shared parts. Loader, cut, grouping and scorer are D64's own (run.py, already recounted by another program); the deals here are the audit's.

Plan: plan.md (c9e27a10), committed before this file. Prints and writes counts and totals only: no text, word, route or failure type.
"""
from __future__ import annotations

import importlib.util
import json
import sys
import warnings
from concurrent.futures import ProcessPoolExecutor
from multiprocessing import get_context
from pathlib import Path

import numpy as np
from scipy.stats import binomtest

warnings.simplefilter("ignore")
HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
_spec = importlib.util.spec_from_file_location("r57_d64", REPO / "results/h21/d64-object-words/run.py")
d64 = importlib.util.module_from_spec(_spec)
sys.modules["r57_d64"] = d64
_spec.loader.exec_module(d64)

LOCKED, TIE = d64.LOCKED, 1e-12
NAMES = {"s27_31": "seeds 27 to 31", "s27_29": "seeds 27 to 29", "s30_31": "seeds 30 and 31", "h29_shape": "H29's shape"}


def source(key: str = "s27_31", which: str = "first"):
    """D64's Source, after its stored margins have come back for all five texts and both sets of K-means seeds."""
    found, _ = d64.stored_source(key, which)
    stored = json.loads((REPO / "results/h21/d64-object-words/results.json").read_text())["pools"][key][which]
    found.texts = d64.five_texts(found.words)
    found.weights = {name: d64.weigher().fit_transform(text) for name, text in found.texts.items()}
    found.stored = stored
    for part, seeds in (("first_seeds", d64.SEEDS), ("other_seeds", d64.OTHER_SEEDS)):
        for name in d64.TEXTS:
            lists = found.matrices(d64.ranked_groups(found.weights[name], seeds))
            real, dealt = found.scores(lists, found.real)[LOCKED][0], found.scores(lists, found.dealt)[LOCKED]
            assert abs(real - dealt.mean() - stored[part]["rows"][name]["margin"]) < TIE, f"stored margin not reproduced: {name}"
    return found


def rng(*stream: int) -> np.random.Generator:
    return np.random.default_rng([57, *stream])


def deal(labels: np.ndarray, classes: np.ndarray, tries: int, random: np.random.Generator) -> np.ndarray:
    """(tries, pairs): the units handed out again among pairs of one class. Class -1, or a pair in no unit: it stays."""
    out = np.tile(labels, (tries, 1))
    for one in np.unique(classes[(labels >= 0) & (classes >= 0)]):
        cards = np.flatnonzero((classes == one) & (labels >= 0))
        out[:, cards] = random.permuted(out[:, cards], axis=1)
    return out


def can_move(labels: np.ndarray, classes: np.ndarray) -> int:
    """Pairs whose class holds more than one unit."""
    inside = labels >= 0
    return int(sum(np.sum(inside & (classes == c)) for c in np.unique(classes[inside]) if c >= 0 and len(set(labels[inside & (classes == c)])) > 1))


class Counts:
    """What the locked score needs of one list: failing drives of each pair in each group, and the size of each group."""

    def __init__(self, in_pair: np.ndarray, runs: list[np.ndarray]):
        self.runs = [((groups.astype(np.float32) @ in_pair).astype(np.float32), groups.sum(axis=1).astype(float)) for groups in runs]
        self.drives = in_pair.sum(axis=0)

    def scores(self, labels: np.ndarray, units: int) -> np.ndarray:
        """The locked (rank-averaged) score in every row of labels: the median over the runs."""
        held = (labels[:, None, :] == np.arange(units)[None, :, None]).reshape(-1, labels.shape[1]).astype(np.float32)
        drives, found = held @ self.drives, []
        for in_group, sizes in self.runs:
            both = (held @ in_group.T).astype(float)
            match = np.maximum.accumulate(both / (sizes + drives[:, None] - both), axis=1)
            value = (match.sum(axis=1) + (d64.views.AXIS_BUDGET - len(sizes)) * match[:, -1]) / d64.views.AXIS_BUDGET
            found.append(value.reshape(-1, units).mean(axis=1))
        return np.median(found, axis=0)


def pair_table(src) -> np.ndarray:
    """(drives of the table, pairs): 1 where a failing drive with the object belongs to the pair."""
    pairs = len(src.table.pairs)
    return (src.table.card[:, None] == np.arange(pairs)).astype(np.float32)


def small_pair_table(src, rows: np.ndarray | None = None) -> np.ndarray:
    """The same over the texts, in their order. `rows` keeps some texts only."""
    table = ((src.pair[:, None] == np.arange(len(src.table.pairs))) & src.unseen[:, None]).astype(np.float32)
    return table if rows is None else table[rows]


def one_hot(runs: list[np.ndarray]) -> list[np.ndarray]:
    return [np.arange(run.max() + 1)[:, None] == run for run in runs]


def groups_of_texts(texts: list, seeds=d64.SEEDS) -> list[np.ndarray]:
    return one_hot(d64.ranked_groups(d64.weigher().fit_transform(texts), seeds))


def share(null: np.ndarray, value: float) -> float:
    return float((np.sum(null >= value - TIE) + 1) / (len(null) + 1))


def read(counts: Counts, labels: np.ndarray, dealt: np.ndarray, units: int) -> dict:
    real, null = float(counts.scores(labels[None], units)[0]), counts.scores(dealt, units)
    return {"score": real, "margin": real - float(null.mean()), "share": share(null, real)}


def rate(count: int, tries: int, words: bool = True) -> str:
    low, high = binomtest(int(count), int(tries)).proportion_ci(0.95, method="exact")
    at = count / tries
    return f"{at:.3f} [{low:.3f}, {high:.3f}]" + ("" if not words else " too many" if at > 0.06 else " too few" if at < 0.04 else " about right")


def side_by_side(work, jobs: list, processes: int = 3) -> list:
    with ProcessPoolExecutor(processes, mp_context=get_context("spawn")) as workers:
        return list(workers.map(work, jobs))


if __name__ == "__main__":
    import time
    start = time.time()
    src = source()
    print("margins come back", round(time.time() - start, 1), "s")
    table, labels = small_pair_table(src), src.table.labels
    counts = Counts(table, groups_of_texts(src.texts[d64.REST]))
    print(read(counts, labels, src.deals, len(src.units)), src.stored["first_seeds"]["rows"]["rest"]["margin"])
    start = time.time()
    for _ in range(10):
        Counts(table, groups_of_texts(src.texts[d64.REST])).scores(src.deals[:2000], len(src.units))
    print("one list", (time.time() - start) / 10, "s")
