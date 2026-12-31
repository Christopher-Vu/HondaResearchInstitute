"""D81 (post hoc): does the interval rule name false winners on handwritten digits?

Plan: docs/research/experiments/d81-false-winners-on-digits/protocol.md, committed before this file. The only data is scikit-learn's own copy of the digits.
The group makers are ours, in the manner of common families, and not the published programs. One small data set can show that the problem is not special to
driving. It cannot show how common the problem is. The locked scorer is written again here for speed, and the gate holds it against the original.

TEMP is a folder outside the repository. Every part writes one file there and prints that it is done, and no count. `write` reads the counts first.

    export PYTHONPATH=src OMP_NUM_THREADS=1; D81="/opt/miniconda3/bin/python results/h21/d81-false-winners-on-digits/run.py --temp TEMP"
    $D81 lists; $D81 check          # failures and lists, then the gate. Every later part asks for the gate's file
    $D81 tries POOL BLOCK           # POOL 0 to 2, BLOCK 0 to 3: 500 tries each. Blocks can run side by side
    $D81 real POOL                  # the digits as they are, and 10,000 further shuffles
    $D81 write                      # results.json
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import inspect
import itertools
import json
import os
import platform
import sys
from pathlib import Path

import numpy as np
import scipy
import sklearn
from scipy.cluster.hierarchy import fcluster, linkage
from scipy.stats import binomtest, rankdata, spearmanr
from sklearn.cluster import KMeans
from sklearn.datasets import load_digits
from sklearn.discriminant_analysis import LinearDiscriminantAnalysis
from sklearn.model_selection import StratifiedKFold
from sklearn.naive_bayes import GaussianNB, MultinomialNB
from sklearn.tree import DecisionTreeRegressor

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
PLAN = REPO / "docs/research/experiments/d81-false-winners-on-digits/protocol.md"
PLAN_COMMITS = "1372c35d, repaired in 93a79507"
LOCKED = REPO / "results/h21/rescore-final/score_views.py"
RESULTS = HERE / "results.json"


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


views = load_module("d81_score_views", LOCKED)

IMAGES, MIN_FAILING, TEN = 1797, 5, 10
DRAWS, TRIES, BLOCK, SHUFFLES = 2000, 2000, 500, 10_000
STREAM, TEST_STREAM = 81, 8100
DRAW, DEAL, TWIN, FURTHER = range(4)
TOL, NEAR = 1e-12, 1e-9
LINE, NEARLY_ALWAYS = 0.05, 0.95
SCORES = ("paper's score", "simpler score")

CLASSIFIERS = (("Gaussian naive Bayes", GaussianNB, "predict_joint_log_proba"),
               ("Multinomial naive Bayes", MultinomialNB, "predict_joint_log_proba"),
               ("Linear discriminant analysis", LinearDiscriminantAnalysis, "decision_function"))
POOLS = range(len(CLASSIFIERS))
WRONG = ((2, 30, 62, 39, 28, 14, 4, 3, 26, 60), (3, 43, 19, 23, 8, 26, 4, 2, 24, 22), (1, 13, 7, 12, 8, 8, 3, 5, 17, 14))

SEPARATE_NESTED = ((1, 2), (1, 4), (2, 3), (3, 4))
EIGHT = (*SEPARATE_NESTED, (1, 5), (3, 5), (2, 5), (4, 5))
ONE_FORM = ((1, 3), (2, 4))
TWINNED = (1, 2, 3, 4, 5)
EQUAL = ((6, 7), *((maker, 7 + maker) for maker in TWINNED))  # rows 8 to 12 are the twins of makers 1 to 5
TEN_PAIRS = EIGHT + ONE_FORM
PAIRS = TEN_PAIRS + EQUAL
FIRST, SECOND = (np.array(side) - 1 for side in zip(*PAIRS))

SHOWN, NOT_SHOWN, NOT_MEASURED = "shown on one public data set outside driving", "not shown", "not measured"
GOES, NO_READING, DOES_NOT_GO = "goes with the chance level", "no reading", "not shown to go with it"
NEAR_FIVE, TOO_MANY, TOO_FEW = "near 5%", "too many", "too few"
ROW_SHOWN, ROW_SOME, ROW_HALF, ROW_OTHER = (SHOWN, "not shown, and one or two pools meet the bar",
                                            "not shown, and on every pool at least four of the eight pairs end at or below 5%", "not shown, any other case")
READINGS = {(True, True): "named, but inside", (True, False): "named, and outside", (False, True): "not named, inside", (False, False): "not named, outside"}


class Stop(Exception):
    """A gate line failed or a part is missing. The text names lines and parts only."""


# ---------------------------------------------------------------- files

def program_sha() -> str:
    return hashlib.sha256(Path(__file__).read_bytes()).hexdigest()


def put(path: Path, content: dict) -> None:
    """Written under another name first, so that a stopped part leaves no half file."""
    half = path.with_name(f"half-{path.name}")
    if path.suffix == ".json":
        half.write_text(json.dumps(content | {"program": program_sha()}))
    else:
        np.savez_compressed(half, program=program_sha(), **content)
    os.replace(half, path)


def get(temp: Path, name: str) -> dict:
    path = temp / name
    if path.exists():
        if path.suffix == ".json":
            found = json.loads(path.read_text())
        else:
            with np.load(path) as archive:
                found = dict(archive)
        if str(found["program"]) == program_sha():
            return found
    raise Stop(f"{name} is missing, or another version of the program made it")


def hash_of(value) -> str:
    return hashlib.sha256(json.dumps(value).encode("utf-8")).hexdigest()


# ---------------------------------------------------------------- the failures

def digits() -> tuple[np.ndarray, np.ndarray]:
    found = load_digits()
    return found.data.astype(np.float64) / 16, found.target


def judge(images: np.ndarray, answers: np.ndarray, pool: int) -> dict:
    """Every image is judged by a model that did not see it. The gap is the highest score of a digit minus the second highest."""
    _, classifier, score = CLASSIFIERS[pool]
    given, gap, times, apart = np.full(len(answers), -1), np.full(len(answers), np.nan), np.zeros(len(answers), int), True
    for fitting, judged in StratifiedKFold(n_splits=5, shuffle=True, random_state=0).split(images, answers):
        model = classifier().fit(images[fitting], answers[fitting])
        given[judged] = model.predict(images[judged])
        highest = np.sort(getattr(model, score)(images[judged]), axis=1)
        gap[judged] = highest[:, -1] - highest[:, -2]
        times[judged] += 1
        apart &= not np.intersect1d(fitting, judged).size
    return {"failures": np.flatnonzero(given != answers), "gap": gap, "judged_once": bool((times == 1).all() and apart)}


def sureness(gap: np.ndarray) -> np.ndarray:
    return rankdata(gap, method="average") / len(gap)


def types_of(true_digits: np.ndarray) -> tuple[np.ndarray, list[int]]:
    """The type of every failure as 0, 1, ... in the order of the digits, -1 for a digit that does not count, and the digits that count."""
    counting = [digit for digit in range(10) if (true_digits == digit).sum() >= MIN_FAILING]
    labels = np.full(len(true_digits), -1)
    for t, digit in enumerate(counting):
        labels[true_digits == digit] = t
    return labels, counting


# ---------------------------------------------------------------- the group makers. Failures carry their row numbers, in the order of the image numbers

def placed(groups: list[list[int]], strengths: list[float] | None = None) -> list[list[int]]:
    """Highest strength first if there is one, then the larger group, then dictionary order. Repeated groups go, and ten stay."""
    strengths = strengths or [0.0] * len(groups)
    order = sorted((-strength, -len(group), sorted(group)) for strength, group in zip(strengths, groups))
    return ten_different([group for _, _, group in order])


def ten_different(groups: list[list[int]]) -> list[list[int]]:
    return [sorted(group) for group in views.first_distinct([frozenset(group) for group in groups], TEN)]


def groups_of(labels: np.ndarray) -> list[list[int]]:
    return [np.flatnonzero(labels == label).tolist() for label in np.unique(labels)]


def clusters(x: np.ndarray) -> list[list[int]]:
    return placed(groups_of(KMeans(n_clusters=10, n_init=10, random_state=0).fit(x).labels_))


def cluster_tree(x: np.ndarray) -> list[list[int]]:
    tree, listed = linkage(x, method="ward"), []
    for k in itertools.chain((2, 3, 5), range(6, len(x) + 1)):
        cut = groups_of(fcluster(tree, k, criterion="maxclust"))
        listed = ten_different(listed + sorted(cut, key=lambda group: (-len(group), group)))
        if len(listed) == TEN:
            break
    return listed


def fitted_tree(x: np.ndarray, c: np.ndarray) -> DecisionTreeRegressor:
    return DecisionTreeRegressor(max_leaf_nodes=10, min_samples_leaf=5, random_state=0).fit(x, c)


def leaves(x: np.ndarray, c: np.ndarray) -> list[list[int]]:
    return placed(groups_of(fitted_tree(x, c).apply(x)))


def all_nodes(x: np.ndarray, c: np.ndarray) -> list[list[int]]:
    path = fitted_tree(x, c).decision_path(x).toarray()
    return placed([np.flatnonzero(path[:, node]).tolist() for node in range(1, path.shape[1])])


def strength(inside: np.ndarray, c: np.ndarray) -> float:
    n, many = len(c), int(inside.sum())
    return round(float((c[inside].mean() - c[~inside].mean()) * np.sqrt(many * (n - many) / n)), 9)


def conditions(x: np.ndarray, c: np.ndarray) -> list[list[int]]:
    blocks = x.reshape(-1, 4, 2, 4, 2).mean(axis=(2, 4)).reshape(-1, 16)
    dark = blocks > np.median(blocks, axis=0)
    single = [(block, dark[:, block] == shade) for block in range(16) for shade in (True, False)]
    both = [one & other for (block, one), (rest, other) in itertools.combinations(single, 2) if block != rest]
    kept = [inside for inside in [one for _, one in single] + both if MIN_FAILING <= inside.sum() < len(x)]
    return placed([np.flatnonzero(inside).tolist() for inside in kept], [strength(inside, c) for inside in kept])


def slices(values: np.ndarray) -> list[list[int]]:
    """Highest value first, equal ones by the lower row number, cut into ten. The order of the cut stays."""
    return [sorted(part.tolist()) for part in np.array_split(np.argsort(-values, kind="stable"), TEN)]


def by_ink(x: np.ndarray) -> list[list[int]]:
    return slices(x.sum(axis=1))


def by_sureness(c: np.ndarray) -> list[list[int]]:
    return slices(c)


MAKERS = (("Clusters", "separate", clusters), ("Cluster tree", "nested", cluster_tree), ("Decision tree, cut once", "separate", leaves),
          ("Decision tree, all nodes", "nested", all_nodes), ("Conditions", "overlapping", conditions), ("Slices by ink", "separate", by_ink),
          ("Slices by sureness", "separate", by_sureness))


def make(maker, x: np.ndarray, c: np.ndarray) -> list[list[int]]:
    """A maker gets what its function asks for by name: x, c or both. There is nothing else to ask for."""
    given = {"x": x, "c": c}
    return maker(**{name: given[name].copy() for name in inspect.signature(maker).parameters})


def pool_and_lists(images: np.ndarray, answers: np.ndarray, pool: int) -> dict:
    judged = judge(images, answers, pool)
    failures = judged["failures"]
    x, c = images[failures], sureness(judged["gap"][failures])
    return {"failures": failures.tolist(), "digits": answers[failures].tolist(), "judged_once": judged["judged_once"],
            "lists": [make(maker, x, c) for _, _, maker in MAKERS]}


def in_image_numbers(found: dict, one: list[list[int]]) -> list[list[int]]:
    return [sorted(found["failures"][row] for row in group) for group in one]


# ---------------------------------------------------------------- the score and the rule

def draw_counts(rng: np.random.Generator, failures: list[int], images: int = IMAGES, draws: int = DRAWS) -> np.ndarray:
    """(failures, 1 + draws): how often each failure was drawn when all judged images are drawn. The first column is the full pool."""
    picks = rng.integers(0, images, size=(draws, images))
    return np.vstack([np.ones(len(failures)), *(np.bincount(row, minlength=images)[failures] for row in picks)]).T.astype(float)


def matrix(one: list[list[int]], n: int) -> np.ndarray:
    """(ten places, failures). An empty place overlaps nothing, so the best value stays from the last group on."""
    held = np.zeros((TEN, n))
    for place, group in enumerate(one):
        held[place, group] = 1
    return held


def scores(held: np.ndarray, size: np.ndarray, labels: np.ndarray, types: int, drawn: np.ndarray) -> np.ndarray:
    """(paper's score and simpler score, lists, draws). All counts are whole numbers, so a union below 1 is 0 and then the shared part is 0 too."""
    total = np.zeros((2, len(held), drawn.shape[1]))
    for t in range(types):
        behind = np.flatnonzero(labels == t)
        both = held[:, :, behind] @ drawn[behind]
        union = np.maximum(size + drawn[behind].sum(axis=0) - both, 1)
        best = np.maximum.accumulate(both / union, axis=1)
        total[0] += best.mean(axis=1)
        total[1] += best[:, -1]
    return total / types


def compare(first: np.ndarray, second: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """The lead on the full pool and the two ends of its interval over the draws. The last axis holds the full pool and then the draws."""
    lead = first - second
    low, high = np.percentile(lead[..., 1:], [2.5, 97.5], axis=-1)
    return lead[..., 0], low, high


def named(low, high) -> np.ndarray:
    """1 if the rule names the first maker, 2 if the second, 0 if nobody."""
    return np.where(np.asarray(low) > TOL, 1, np.where(np.asarray(high) < -TOL, 2, 0))


# ---------------------------------------------------------------- what is shuffled

def deal(labels: np.ndarray, order: np.ndarray) -> np.ndarray:
    """Failure i gets the type of failure order[i]."""
    return labels[order]


def twin(held: np.ndarray, order: np.ndarray) -> np.ndarray:
    """The same list with failure i replaced by failure order[i]."""
    replaced = np.empty_like(held)
    replaced[:, order] = held
    return replaced


class Bench:
    """One pool as numbers: the types, the seven lists and the draws."""

    def __init__(self, pool: int, labels: np.ndarray, lists: list, drawn: np.ndarray):
        self.pool, self.labels, self.lists, self.drawn = pool, labels, lists, drawn
        self.n, self.types = len(labels), int(labels.max()) + 1
        self.held = np.stack([matrix(one, self.n) for one in lists])
        self.size = self.held @ drawn

    def at_full_pool(self) -> Bench:
        return Bench(self.pool, self.labels, self.lists, self.drawn[:, :1].copy())

    def rng(self, stream: int, *rest: int) -> np.random.Generator:
        return np.random.default_rng([stream, self.pool, *rest])

    def dealt(self, stream: int, attempt: int) -> np.ndarray:
        return deal(self.labels, self.rng(stream, DEAL, attempt).permutation(self.n))

    def twin_orders(self, stream: int, attempt: int) -> list[np.ndarray]:
        rng = self.rng(stream, TWIN, attempt)
        return [rng.permutation(self.n) for _ in TWINNED]

    def twins(self, orders: list[np.ndarray]) -> np.ndarray:
        return np.stack([twin(self.held[maker - 1], order) for maker, order in zip(TWINNED, orders)])

    def score(self, labels: np.ndarray, twins: np.ndarray | None = None) -> np.ndarray:
        held, size = self.held, self.size
        if twins is not None:
            held, size = np.concatenate([held, twins]), np.concatenate([size, twins @ self.drawn])
        return scores(held, size, labels, self.types, self.drawn)


def one_try(bench: Bench, stream: int, attempt: int) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Lead, lower end and upper end, each (two scores, sixteen pairs)."""
    found = bench.score(bench.dealt(stream, attempt), bench.twins(bench.twin_orders(stream, attempt)))
    return compare(found[:, FIRST], found[:, SECOND])


# ---------------------------------------------------------------- the parts

def lists_part(temp: Path) -> None:
    images, answers = digits()
    put(temp / "lists.json", {"pools": [pool_and_lists(images, answers, pool) for pool in POOLS]})


def bench_of(found: dict, pool: int) -> Bench:
    labels, _ = types_of(np.array(found["digits"]))
    return Bench(pool, labels, found["lists"], draw_counts(np.random.default_rng([STREAM, pool, DRAW]), found["failures"]))


def disjoint(groups: list[set]) -> bool:
    return sum(map(len, groups)) == len(set().union(*groups))


def fits_a_tree(groups: list[set]) -> bool:
    return all(not a & b or a <= b or b <= a for a, b in itertools.combinations(groups, 2))


def line_a(images: np.ndarray, found: list[dict]) -> bool:
    by_digit = [tuple(np.bincount(pool["digits"], minlength=10).tolist()) for pool in found]
    return images.shape == (IMAGES, 64) and by_digit == list(WRONG) and all(pool["judged_once"] for pool in found)


def forms_hold(pool: dict) -> bool:
    lists = [[set(group) for group in one] for one in pool["lists"]]
    separate = all(disjoint(lists[maker - 1]) and set().union(*lists[maker - 1]) == set(range(len(pool["failures"]))) for maker in (1, 3, 6, 7))
    sizes = [[len(group) for group in one] for one in lists]
    different = all(1 <= len(one) <= TEN and len({frozenset(group) for group in one}) == len(one) for one in lists)
    return separate and fits_a_tree(lists[1]) and fits_a_tree(lists[3]) and sizes[5] == sizes[6] and different


def shares_a_part(one: list[list[int]]) -> bool:
    return not fits_a_tree([set(group) for group in one])


def line_c(images: np.ndarray, answers: np.ndarray, found: list[dict]) -> bool:
    asked = all(set(inspect.signature(maker).parameters) <= {"x", "c"} for _, _, maker in MAKERS)
    return asked and all(pool_and_lists(images, answers, pool) == found[pool] for pool in POOLS)


def locked_scores(one: list[list[int]], labels: np.ndarray, drawn: np.ndarray) -> np.ndarray:
    """(two scores, draws) by the locked file, from sets of failures."""
    index = {row: row for row in range(len(labels))}
    kinds = [frozenset(np.flatnonzero(labels == t).tolist()) for t in range(labels.max() + 1)]
    groups = views.first_distinct([frozenset(group) for group in one])
    found = views.run_unit_scores(views.membership(groups, index), views.membership(kinds, index), drawn.T)
    return np.stack([found["rank_averaged"].mean(axis=0), found["top10"].mean(axis=0)])


def replaced_in(one: list[list[int]], order: np.ndarray) -> list[list[int]]:
    return [[int(order[row]) for row in group] for group in one]


def scorer_agrees(bench: Bench, shuffles: int = 5) -> bool:
    worst = 0.0
    for attempt in range(shuffles):
        labels, orders = bench.dealt(TEST_STREAM, attempt), bench.twin_orders(TEST_STREAM, attempt)
        mine = bench.score(labels, bench.twins(orders))
        lists = bench.lists + [replaced_in(bench.lists[maker - 1], order) for maker, order in zip(TWINNED, orders)]
        worst = max(worst, *(np.abs(mine[:, row] - locked_scores(one, labels, bench.drawn)).max() for row, one in enumerate(lists)))
    return bool(worst <= TOL)


# the worked example of the plan, section 4: S and N, types A and B, and one draw in which image 0 came twice
EXAMPLE = {"lists": [[[0, 1, 3], [2, 4], [5, 6, 7]], [[0, 1, 2, 3, 4, 5], [0, 1, 2], [6, 7]]], "labels": [0, 0, 0, 1, 1, -1, -1, -1],
           "drawn": [[1, 1, 1, 1, 1, 1, 1, 1], [2, 0, 1, 0, 0, 1, 1, 0], [0, 0, 0, 0, 0, 0, 1, 0]],
           "printed": [[[0.4125, 0.333333, 0], [0.641667, 0.4875, 0]], [[0.416667, 0.333333, 0], [0.666667, 0.5, 0]]], "lead": [-0.229167, -0.154167]}


def example_comes_out() -> bool:
    labels, drawn = np.array(EXAMPLE["labels"]), np.array(EXAMPLE["drawn"], float).T
    mine = Bench(0, labels, EXAMPLE["lists"], drawn).score(labels)
    locked = np.stack([locked_scores(one, labels, drawn) for one in EXAMPLE["lists"]], axis=1)
    lead = (mine[0, 0] - mine[0, 1])[:2]
    return all(np.abs(found - np.array(EXAMPLE["printed"])).max() < 5.1e-7 for found in (mine, locked)) and np.abs(lead - EXAMPLE["lead"]).max() < 5.1e-7


def turns_round(bench: Bench, shuffles: int = 20) -> bool:
    good, before, after = True, FIRST[:len(TEN_PAIRS)], SECOND[:len(TEN_PAIRS)]
    for attempt in range(shuffles):
        found = bench.score(bench.dealt(TEST_STREAM, attempt))
        lead, low, high = compare(found, found.copy())
        good &= not lead.any() and not named(low, high).any()
        (lead, low, high), (back, low_back, high_back) = compare(found[:, before], found[:, after]), compare(found[:, after], found[:, before])
        good &= max(np.abs(lead + back).max(), np.abs(low + high_back).max(), np.abs(high + low_back).max()) <= TOL
        good &= bool((named(low, high) == np.array([0, 2, 1])[named(low_back, high_back)]).all())
    return bool(good)


def twins_keep(bench: Bench, permutations: int = 20) -> bool:
    good = True
    for attempt in range(permutations):
        for maker, held in zip(TWINNED, bench.twins(bench.twin_orders(TEST_STREAM, attempt))):
            own = bench.held[maker - 1]
            good &= np.array_equal(held @ held.T, own @ own.T)  # sizes on the diagonal, overlaps beside it
    return bool(good)


def check(temp: Path) -> None:
    images, answers = digits()
    found = [{key: pool[key] for key in ("failures", "digits", "judged_once", "lists")} for pool in get(temp, "lists.json")["pools"]]
    benches = [bench_of(pool, number) for number, pool in enumerate(found)]
    lines = {"a": line_a(images, found), "b": all(map(forms_hold, found)), "c": line_c(images, answers, found),
             "d": example_comes_out() and all(map(scorer_agrees, benches)), "e": all(map(turns_round, benches)), "f": all(map(twins_keep, benches))}
    overlapping = [shares_a_part(pool["lists"][4]) for pool in found]
    failed = [line for line, holds in lines.items() if not holds]
    put(temp / "check.json", {"lines": {line: bool(holds) for line, holds in lines.items()}, "b2": overlapping, "failed": failed})
    if failed:
        raise Stop(f"gate lines that failed: {', '.join(failed)}")


def passed_gate(temp: Path) -> dict:
    gate = get(temp, "check.json")
    if gate["failed"]:
        raise Stop("a gate line failed")
    return gate


def open_bench(temp: Path, pool: int) -> Bench:
    passed_gate(temp)
    return bench_of(get(temp, "lists.json")["pools"][pool], pool)


def tries_part(temp: Path, pool: int, block: int) -> None:
    bench = open_bench(temp, pool)
    lead, low, high = (np.stack(side) for side in zip(*(one_try(bench, STREAM, t) for t in range(block * BLOCK, (block + 1) * BLOCK))))
    put(temp / f"tries-{pool}-{block}.npz", {"lead": lead, "low": low, "high": high})


def real_part(temp: Path, pool: int) -> None:
    bench = open_bench(temp, pool)
    found, at_point, rng = bench.score(bench.labels), bench.at_full_pool(), bench.rng(STREAM, FURTHER)
    lead, low, high = compare(found[:, FIRST[:len(TEN_PAIRS)]], found[:, SECOND[:len(TEN_PAIRS)]])
    shuffled = np.stack([at_point.score(deal(bench.labels, rng.permutation(bench.n)))[:, :, 0] for _ in range(SHUFFLES)])
    put(temp / f"real-{pool}.npz", {"score": found[:, :, 0], "lead": lead, "low": low, "high": high, "shuffled": shuffled})


# ---------------------------------------------------------------- counts and words

def exact(count: int, tries: int = TRIES) -> tuple[float, float]:
    interval = binomtest(int(count), tries).proportion_ci(0.95, method="exact")
    return float(interval.low), float(interval.high)


def starts_above(count: int) -> bool:
    return exact(count)[0] > LINE


def ends_at_or_below(count: int) -> bool:
    return exact(count)[1] <= LINE


def meets_the_bar(eight: list[int]) -> bool:
    return sum(map(starts_above, eight)) >= 4


def word_of(pools: list[list[int]]) -> str:
    """From the counts of the eight pairs of different form on every pool."""
    return SHOWN if all(map(meets_the_bar, pools)) else NOT_SHOWN


def few_on_every_pool(pools: list[list[int]]) -> bool:
    return all(sum(map(ends_at_or_below, eight)) >= 4 for eight in pools)


def paper_row(pools: list[list[int]]) -> str:
    """The first row of the plan's section 9 that holds, read from the top."""
    if word_of(pools) == SHOWN:
        return ROW_SHOWN
    if any(map(meets_the_bar, pools)):
        return ROW_SOME
    return ROW_HALF if few_on_every_pool(pools) else ROW_OTHER


def rank_correlation(differences: list[float], rates: list[int]) -> float | None:
    if len(set(differences)) == 1 or len(set(rates)) == 1:
        return None
    return float(spearmanr(differences, rates).statistic)


def part_a(pools: list[dict]) -> str:
    """Each pool brings its rank correlation (None without a value), and of the winners in the pairs that start above 5% all and those toward the higher chance level."""
    if any(pool["winners"] == 0 for pool in pools):
        return NO_READING
    good = all(pool["rank_correlation"] is not None and pool["rank_correlation"] >= 0.6 - TOL and 10 * pool["toward_higher"] >= 8 * pool["winners"] for pool in pools)
    return GOES if good else DOES_NOT_GO


def part_b(counts: list[int]) -> str:
    if max(counts) > 150:
        return TOO_MANY
    return TOO_FEW if min(counts) < 50 else NEAR_FIVE


def what_may_be_said(a: str, b: str) -> str:
    if b == TOO_MANY:
        return "Unequal lists are not the whole reason. Equal lists alone do not make the rule safe"
    if a != GOES:
        return "What moves the rate from pair to pair was not found. The rates stand without a reason"
    if b == NEAR_FIVE:
        return "The false winners go with the difference in chance level, and with equal lists the rule is about right"
    return ("The false winners go with the difference in chance level. With equal lists the rule names fewer than a fair one. "
            "So it is too careful there, and not right")


def stands(lead: float, shuffled: np.ndarray) -> dict:
    """Where the real lead lies among the shuffled ones. Below 0 the pair is turned round for the share."""
    low, high = np.percentile(shuffled, [2.5, 97.5])
    turned = np.sign(lead) or 1.0
    return {"shuffled_mean": float(shuffled.mean()), "shuffled_middle_95": [float(low), float(high)], "inside": bool(low - TOL <= lead <= high + TOL),
            "share_at_or_above": float(((turned * shuffled >= turned * lead - TOL).sum() + 1) / (len(shuffled) + 1))}


def habit(first: np.ndarray, second: np.ndarray) -> dict:
    """The higher score wins, without an interval: how often that is the maker with the higher chance level, ties, and the size of the lead."""
    lead, ahead = first - second, np.sign(first.mean() - second.mean())
    tied = np.abs(lead) < TOL
    return {"higher_chance_level_has_higher_score": int(((np.sign(lead) == ahead) & ~tied).sum()), "ties": int(tied.sum()),
            "lead_size_median": float(np.median(np.abs(lead))), "lead_size_95th_percentile": float(np.percentile(np.abs(lead), 95))}


def pair_name(pair: tuple[int, int]) -> str:
    return f"{pair[0]}-{pair[1]}" if pair[1] <= len(MAKERS) else f"{pair[0]}-twin"


def rate_cell(lead: np.ndarray, low: np.ndarray, high: np.ndarray) -> dict:
    who = named(low, high)
    first, second = int((who == 1).sum()), int((who == 2).sum())
    count, half = first + second, float((high - low).mean() / 2)
    near = (np.minimum(np.abs(low), np.abs(high)) <= NEAR).sum()
    return {"tries": len(who), "winners": count, "percent": round(100 * count / len(who), 2), "exact_95_interval": list(exact(count, len(who))),
            "names_first": first, "names_second": second, "starts_above_5": starts_above(count), "ends_at_or_below_5": ends_at_or_below(count),
            "nearly_always": max(first, second) >= NEARLY_ALWAYS * len(who), "mean_lead": float(lead.mean()), "mean_half_width": half,
            "half_width_over_1.96_spreads": float(half / (1.96 * lead.std())), "tries_with_an_end_near_0": int(near),
            "winner_by_try_sha256": hashlib.sha256("".join(map(str, who)).encode()).hexdigest()}


def read_tries(temp: Path, pool: int) -> dict:
    blocks = [get(temp, f"tries-{pool}-{block}.npz") for block in range(TRIES // BLOCK)]
    return {side: np.concatenate([block[side] for block in blocks]) for side in ("lead", "low", "high")}


def rates_of(found: dict, score: int) -> dict[str, dict]:
    return {pair_name(pair): rate_cell(*(found[side][:, score, p] for side in ("lead", "low", "high"))) for p, pair in enumerate(PAIRS)}


def real_cells(real: dict, score: int) -> dict[str, dict]:
    cells, chance = {}, real["shuffled"][:, score].mean(axis=0)
    for p, (first, second) in enumerate(TEN_PAIRS):
        lead, low, high = (float(real[side][score, p]) for side in ("lead", "low", "high"))
        who = int(named(low, high))
        cell = {"scores": real["score"][score, [first - 1, second - 1]].tolist(), "chance_levels": chance[[first - 1, second - 1]].tolist(), "lead": lead,
                "interval": [low, high], "rule_names": (None, first, second)[who]}
        cell |= stands(lead, real["shuffled"][:, score, first - 1] - real["shuffled"][:, score, second - 1])
        cells[pair_name((first, second))] = cell | {"reading": READINGS[who > 0, cell["inside"]]}
    return cells


def with_chance(rates: dict, chance: np.ndarray) -> dict:
    """What part A needs from one pool."""
    names = [pair_name(pair) for pair in TEN_PAIRS]
    differences = [float(chance[a - 1] - chance[b - 1]) for a, b in TEN_PAIRS]
    above = [(difference, rates[name]) for name, difference in zip(names, differences) if rates[name]["starts_above_5"]]
    winners = sum(cell["winners"] for _, cell in above)
    toward = sum(cell["names_first"] if difference > 0 else cell["names_second"] for difference, cell in above if difference)
    return {"differences_in_chance_level": dict(zip(names, differences)), "rank_correlation": rank_correlation([abs(d) for d in differences], [rates[name]["winners"] for name in names]),
            "winners": winners, "toward_higher": toward, "direction_share": toward / winners if winners else None}


def pool_cell(temp: Path, found: dict, pool: int) -> dict:
    tried, real = read_tries(temp, pool), get(temp, f"real-{pool}.npz")
    true_digits = np.array(found["digits"])
    _, counting = types_of(true_digits)
    makers = {}
    for row, (name, form, _) in enumerate(MAKERS):
        one = found["lists"][row]
        makers[str(row + 1)] = {"maker": name, "form": form, "group_sizes": [len(group) for group in one], "list_sha256": hash_of(in_image_numbers(found, one)),
                                "real_score": dict(zip(SCORES, real["score"][:, row].tolist())), "chance_level": dict(zip(SCORES, real["shuffled"][:, :, row].mean(axis=0).tolist()))}
    cell = {"classifier": CLASSIFIERS[pool][0], "failures": len(true_digits), "failures_by_digit": np.bincount(true_digits, minlength=10).tolist(), "digits_that_count": counting,
            "failures_sha256": hash_of(found["failures"]), "makers": makers}
    for score, name in enumerate(SCORES):
        rates, shuffled = rates_of(tried, score), real["shuffled"][:, score]
        cell[name] = {"rates": rates, "part_a": with_chance(rates, shuffled.mean(axis=0)), "real_comparison": real_cells(real, score),
                      "higher_score_habit": {pair_name(pair): habit(shuffled[:, pair[0] - 1], shuffled[:, pair[1] - 1]) for pair in (*TEN_PAIRS, EQUAL[0])}}
    return cell


def counts_of(cells: list[dict], score: str, pairs: tuple) -> list[list[int]]:
    return [[cell[score]["rates"][pair_name(pair)]["winners"] for pair in pairs] for cell in cells]


def above_in(cell: dict, score: str, pairs: tuple) -> list[str]:
    return [name for name in map(pair_name, pairs) if cell[score]["rates"][name]["starts_above_5"]]


def beside_the_word(cells: list[dict], score: str) -> dict:
    eight, one_form, equal = (counts_of(cells, score, pairs) for pairs in (EIGHT, ONE_FORM, EQUAL))
    above = [above_in(cell, score, EIGHT) for cell in cells]
    always = [[name for name in map(pair_name, TEN_PAIRS) if cell[score]["rates"][name]["nearly_always"]] for cell in cells]
    seen = set().union(*above)
    readings = [real["reading"] for cell in cells for real in cell[score]["real_comparison"].values()]
    return {"word": word_of(eight), "eight_pairs_that_start_above_5_by_pool": list(map(len, above)), "eight_pairs_that_end_at_or_below_5_by_pool": [sum(map(ends_at_or_below, pool)) for pool in eight],
            "lowest_of_the_eight_by_pool": list(map(min, eight)), "highest_of_the_eight_by_pool": list(map(max, eight)),
            "eight_pairs_that_start_above_5_on_every_pool": [name for name in above[0] if all(name in pool for pool in above)],
            "only_separate_against_nested_starts_above_5": bool(seen) and seen <= {pair_name(pair) for pair in SEPARATE_NESTED},
            "nearly_always_by_pool": always, "one_form_counts_by_pool": one_form, "one_form_counts_that_start_above_5": sum(starts_above(count) for pool in one_form for count in pool),
            "equal_form_and_sizes_counts_by_pool": equal, "real_readings": {reading: readings.count(reading) for reading in READINGS.values()}}


def words(cells: list[dict]) -> dict:
    paper, simpler = (beside_the_word(cells, score) for score in SCORES)
    eight, equal = counts_of(cells, SCORES[0], EIGHT), counts_of(cells, SCORES[0], EQUAL)
    a, b = part_a([cell[SCORES[0]]["part_a"] for cell in cells]), part_b(sum(equal, []))
    low = [cell[SCORES[0]]["rates"][pair_name(pair)] for cell in cells for pair in EQUAL]
    wide = [cell["half_width_over_1.96_spreads"] > 1 for cell in low if cell["winners"] < 50]
    return {"word": paper["word"], "word_by_the_simpler_score": simpler["word"], "row_of_the_paper_table": paper_row(eight), "limit_on_the_abstract_holds": few_on_every_pool(eight),
            "part_a": a, "part_b": b, "what_may_be_said": what_may_be_said(a, b), "its_interval_is_too_wide_may_be_added": a == GOES and b == TOO_FEW and all(wide),
            "beside_the_word": dict(zip(SCORES, (paper, simpler)))}


def settings(images: np.ndarray, answers: np.ndarray) -> dict:
    return {"python": platform.python_version(), "numpy": np.__version__, "scipy": scipy.__version__, "scikit-learn": sklearn.__version__, "machine": platform.machine(),
            "images_sha256": hashlib.sha256(images.tobytes()).hexdigest(), "digits_sha256": hashlib.sha256(answers.astype(np.int64).tobytes()).hexdigest(),
            "tries": TRIES, "draws": DRAWS, "further_shuffles": SHUFFLES}


HASHES = {"list_sha256": "json.dumps([sorted(group) for group in list]) with image numbers from 0 to 1796", "failures_sha256": "json.dumps(image numbers in order)",
          "winner_by_try_sha256": "one figure for each try in order, joined: 1 if the first maker is named, 2 if the second, 0 if nobody",
          "images_sha256": "the 1797 by 64 pixels divided by 16, as 64-bit numbers", "digits_sha256": "the 1797 digits, as 64-bit whole numbers"}
DEPARTURES = []  # from the plan. Each one gets its reason here
READ_AS = ["Rank correlation of 0.6 or more: a value that is below 0.6 by less than 0.000000000001 counts as 0.6.",
           "Only separate against nested lists start above 5%: asked of the eight pairs, since pairs 1-3 and 2-4 are not of different form.",
           "Nearly always: listed for the ten pairs of makers 1 to 5. The word uses only the eight.",
           "Real comparison and the habit of naming the higher score: given for both scores, the paper's first. The habit is also given for pair 6-7.",
           "Chance levels: given for all seven makers, from the 10,000 further shuffles."]
LIMITS = ["One small data set. It can show that the problem is not special to driving. It cannot show how common the problem is.",
          "The group makers are written by us, in the manner of common families. They are not the published programs.",
          "Step 10 of review r73 stays open. It asks for at least three published methods on several data sets, and that needs Jerry."]


def write(temp: Path) -> None:
    gate, found = passed_gate(temp), get(temp, "lists.json")["pools"]
    cells = [pool_cell(temp, found[pool], pool) for pool in POOLS]
    shared = {f"{a} and {b}": len(set(found[a]["failures"]) & set(found[b]["failures"])) for a, b in itertools.combinations(POOLS, 2)}
    result = {"study": "D81, post hoc", "limits": LIMITS, **words(cells), "departures_from_the_plan": DEPARTURES, "open_spots_read_as": READ_AS, "plan": str(PLAN.relative_to(REPO)), "plan_commits": PLAN_COMMITS,
              "plan_sha256": hashlib.sha256(PLAN.read_bytes()).hexdigest(), "program_sha256": program_sha(), "locked_scorer_sha256": hashlib.sha256(LOCKED.read_bytes()).hexdigest(),
              "settings": settings(*digits()), "how_the_hashes_are_made": HASHES, "gate": {"lines": gate["lines"], "b2_conditions_overlap_by_pool": gate["b2"]}, "images_shared_by_pools": shared, "pools": cells}
    RESULTS.write_text(json.dumps(result, indent=1) + "\n")


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--temp", type=Path, required=True)
    parser.add_argument("part", choices=("lists", "check", "tries", "real", "write"))
    parser.add_argument("pool", nargs="?", type=int, choices=POOLS)
    parser.add_argument("block", nargs="?", type=int, choices=range(TRIES // BLOCK))
    args = parser.parse_args(argv)
    if args.temp.resolve().is_relative_to(REPO):
        raise Stop("the temporary folder has to lie outside the repository")
    parts = {"lists": lists_part, "check": check, "tries": tries_part, "real": real_part, "write": write}
    wanted = {"tries": 2, "real": 1}.get(args.part, 0)
    given = [value for value in (args.pool, args.block) if value is not None]
    if len(given) != wanted:
        parser.error(f"{args.part} takes {wanted} numbers")
    parts[args.part](args.temp, *given)
    print(*(args.part, *given), "done", flush=True)


if __name__ == "__main__":
    main()
