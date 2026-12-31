"""D81, second program. Written from the plan's text alone (docs/research/experiments/d81-false-winners-on-digits/
protocol.md). The first program and its numbers were not read.

What is done in another way than the plan's shortest one, with the same result by the plan's own definitions:

- The groups of a tree cut are read off the merge table by undoing the last k - 1 merges, and not with fcluster.
- Nodes and leaves of the decision tree are found by walking its splits, and not with apply or decision_path.
- Overlaps are summed one type at a time. Failures of digits that do not count form one more kind, so that the
  weight of a group is the sum of its parts.
- The paper's score is added up from the gain of each place in the list: a gain at place j counts for 10 - j places.
- The ends of an interval come from a partial sort, and the exact interval of a rate from quantiles of the beta
  distribution.

The locked scorer (results/h21/rescore-final/score_views.py) is loaded in the part `check` only, to compare with it.

    python second.py WORK lists                 failures, sureness and lists
    python second.py WORK check                 the gate; every later part refuses to run without it
    python second.py WORK tries SEED POOL BLOCK SEED is 81 (the plan) or 8181 (this writer's own streams)
    python second.py WORK real POOL             section 7
    python second.py WORK write                 reads the counts for the first time, writes second.json
"""
from __future__ import annotations

import hashlib
import importlib.util
import inspect
import itertools
import json
import math
import platform
import sys
import time
from collections import Counter
from fractions import Fraction
from pathlib import Path

import numpy as np
import scipy
import sklearn
from scipy.cluster.hierarchy import fcluster, linkage
from scipy.stats import beta, binomtest, fisher_exact, rankdata, spearmanr
from sklearn.cluster import KMeans
from sklearn.datasets import load_digits
from sklearn.discriminant_analysis import LinearDiscriminantAnalysis
from sklearn.model_selection import StratifiedKFold
from sklearn.naive_bayes import GaussianNB, MultinomialNB
from sklearn.tree import DecisionTreeRegressor

HERE = Path(__file__).resolve().parent
PLAN_SEED, OWN_SEED, TEST_SEED = 81, 8181, 8100
IMAGES, DRAWS, TRIES, BLOCK, SHUFFLES, PLACES = 1797, 2000, 2000, 500, 10_000, 10
TINY, CLOSE = 1e-12, 1e-9
POOLS = (("Gaussian naive Bayes", GaussianNB, "predict_joint_log_proba"),
         ("Multinomial naive Bayes", MultinomialNB, "predict_joint_log_proba"),
         ("Linear discriminant analysis", LinearDiscriminantAnalysis, "decision_function"))
PLAN_FAILURES = ([2, 30, 62, 39, 28, 14, 4, 3, 26, 60], [3, 43, 19, 23, 8, 26, 4, 2, 24, 22],
                 [1, 13, 7, 12, 8, 8, 3, 5, 17, 14])
SEPARATE_NESTED = ("1-2", "1-4", "2-3", "3-4")
DIFFERENT_FORM = SEPARATE_NESTED + ("1-5", "3-5", "2-5", "4-5")
SAME_FORM = ("1-3", "2-4")
MAKER_PAIRS = tuple(f"{a}-{b}" for a, b in itertools.combinations(range(1, 6), 2))
EQUAL_LISTS = ("6-7",) + tuple(f"{m}-{m}t" for m in range(1, 6))
PAIRS = MAKER_PAIRS + EQUAL_LISTS
LISTS = tuple("1234567") + tuple(f"{m}t" for m in range(1, 6))
SCORES = ("paper", "simpler")


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


# ---------------------------------------------------------------- failures

def judge(pixels: np.ndarray, digits: np.ndarray, classifier, scorer: str) -> tuple[np.ndarray, np.ndarray]:
    """The answer for every image and the gap between its two highest scores, by a model that did not see it."""
    answer, gap = np.full(len(digits), -1), np.full(len(digits), np.nan)
    for seen, unseen in StratifiedKFold(n_splits=5, shuffle=True, random_state=0).split(pixels, digits):
        assert not set(seen) & set(unseen) and (answer[unseen] == -1).all()
        model = classifier().fit(pixels[seen], digits[seen])
        answer[unseen] = model.predict(pixels[unseen])
        scores = getattr(model, scorer)(pixels[unseen])
        highest = scores.max(axis=1)
        without = scores.copy()
        without[np.arange(len(scores)), scores.argmax(axis=1)] = -np.inf
        gap[unseen] = highest - without.max(axis=1)
    assert (answer >= 0).all()
    return answer, gap


# ---------------------------------------------------------------- makers: functions of X and c alone

def by_size(groups: list[tuple]) -> list[tuple]:
    return sorted(groups, key=lambda g: (-len(g), g))


def first_ten(groups: list[tuple]) -> list[tuple]:
    return list(dict.fromkeys(groups))[:PLACES]


def by_label(labels: np.ndarray) -> list[tuple]:
    return [tuple(np.flatnonzero(labels == value).tolist()) for value in set(labels.tolist())]


def clusters(X):
    return first_ten(by_size(by_label(KMeans(n_clusters=10, n_init=10, random_state=0).fit(X).labels_)))


def merge_members(merges: np.ndarray) -> list[tuple]:
    members = [(i,) for i in range(len(merges) + 1)]
    for left, right in merges[:, :2].astype(int):
        members.append(tuple(sorted(members[left] + members[right])))
    return members


def cut_of(merges: np.ndarray, members: list[tuple], parts: int) -> list[tuple]:
    """The groups that are left when the last parts - 1 merges are undone."""
    n = len(merges) + 1
    kept = 2 * n - parts
    used = set(merges[:n - parts, :2].astype(int).ravel().tolist())
    return [members[node] for node in range(kept) if node not in used]


def cluster_tree(X):
    merges = linkage(X, method="ward")
    members, listed = merge_members(merges), []
    for parts in itertools.chain((2, 3, 5), range(6, len(X) + 1)):
        listed += by_size(cut_of(merges, members, parts))
        if len(set(listed)) >= PLACES:
            break
    return first_ten(listed)


def tree_nodes(X, c) -> tuple[list[tuple], list[tuple]]:
    """Members of the leaves, and of every node but the root."""
    tree = DecisionTreeRegressor(max_leaf_nodes=10, min_samples_leaf=5, random_state=0).fit(X, c).tree_
    pixels, leaves, nodes = X.astype(np.float32), [], []
    waiting = [(0, np.arange(len(X)))]
    while waiting:
        node, rows = waiting.pop()
        if node:
            nodes.append(tuple(rows.tolist()))
        if tree.children_left[node] == -1:
            leaves.append(tuple(rows.tolist()))
            continue
        goes_left = pixels[rows, tree.feature[node]] <= tree.threshold[node]
        waiting += [(tree.children_left[node], rows[goes_left]), (tree.children_right[node], rows[~goes_left])]
    return leaves, nodes


def leaves_only(X, c):
    return first_ten(by_size(tree_nodes(X, c)[0]))


def all_nodes(X, c):
    return first_ten(by_size(tree_nodes(X, c)[1]))


def strength(inside: np.ndarray, c: np.ndarray) -> float:
    n, k = len(c), int(inside.sum())
    return round(float((c[inside].mean() - c[~inside].mean()) * math.sqrt(k * (n - k) / n)), 9)


def conditions(X, c):
    pictures = X.reshape(-1, 8, 8)
    blocks = np.stack([pictures[:, r:r + 2, s:s + 2].mean(axis=(1, 2)) for r in range(0, 8, 2) for s in range(0, 8, 2)])
    dark = blocks > np.median(blocks, axis=1)[:, None]
    single = [(block, side) for block in range(16) for side in (dark[block], ~dark[block])]
    double = [a & b for (p, a), (q, b) in itertools.combinations(single, 2) if p != q]
    assert (len(single), len(double)) == (32, 480)
    kept = [group for group in [side for _, side in single] + double if 5 <= group.sum() < len(c)]
    ranked = sorted((-strength(g, c), -int(g.sum()), tuple(np.flatnonzero(g).tolist())) for g in kept)
    return first_ten([members for _, _, members in ranked])


def ten_slices(values: np.ndarray) -> list[tuple]:
    order = sorted(range(len(values)), key=lambda i: (-values[i], i))
    return [tuple(sorted(part.tolist())) for part in np.array_split(np.array(order), 10)]


def slices_by_ink(X):
    return ten_slices(X.sum(axis=1))


def slices_by_sureness(c):
    return ten_slices(c)


def build_lists(X, c) -> dict[str, list[tuple]]:
    return {"1": clusters(X), "2": cluster_tree(X), "3": leaves_only(X, c), "4": all_nodes(X, c),
            "5": conditions(X, c), "6": slices_by_ink(X), "7": slices_by_sureness(c)}


def part_lists(work: Path) -> None:
    data = load_digits()
    pixels, digits = data.data / 16, data.target
    stored = {"images": len(digits), "images_per_digit": np.bincount(digits).tolist(),
              "sha256_images": sha(data.images.tobytes()), "sha256_digits": sha(data.target.tobytes()),
              "bytes_of": [str(data.images.dtype), str(data.target.dtype)], "pools": []}
    for name, classifier, scorer in POOLS:
        answer, gap = judge(pixels, digits, classifier, scorer)
        failed = np.flatnonzero(answer != digits)
        c = rankdata(gap[failed], method="average") / len(failed)
        X = np.ascontiguousarray(pixels[failed])
        lists, again = build_lists(X, c), build_lists(X.copy(), c.copy())
        numbered = {m: [[int(failed[i]) for i in g] for g in groups] for m, groups in lists.items()}
        stored["pools"].append({
            "name": name, "failed": failed.tolist(), "digits": digits[failed].tolist(), "c": c.tolist(),
            "X": X.tolist(), "lists": lists, "same_when_built_twice": lists == again,
            "sha256_failures": sha(json.dumps(failed.tolist()).encode()),
            "sha256_lists": {m: sha(json.dumps([sorted(g) for g in groups]).encode()) for m, groups in numbered.items()}})
    (work / "lists.json").write_text(json.dumps(stored))
    print("lists done")


# ---------------------------------------------------------------- pool, score and rule

class Pool:
    def __init__(self, work: Path, number: int, seed: int):
        raw = json.loads((work / "lists.json").read_text())["pools"][number]
        self.number, self.seed, self.raw = number, seed, raw
        self.failed, digits = np.array(raw["failed"]), np.array(raw["digits"])
        self.n = len(self.failed)
        sizes = np.bincount(digits, minlength=10)
        self.counting = np.flatnonzero(sizes >= 5)
        self.types = len(self.counting)
        kind_of_digit = np.full(10, self.types)
        kind_of_digit[self.counting] = np.arange(self.types)
        self.kinds = kind_of_digit[digits]
        self.lists = {m: [tuple(g) for g in groups] for m, groups in raw["lists"].items()}
        self.member = {m: self.matrix(groups) for m, groups in self.lists.items()}

    def matrix(self, groups: list[tuple]) -> np.ndarray:
        inside = np.zeros((self.n, len(groups)))
        for place, group in enumerate(groups):
            inside[list(group), place] = 1
        return inside

    def stream(self, *last: int) -> np.random.Generator:
        return np.random.default_rng([self.seed, self.number, *last])

    def weights(self) -> np.ndarray:
        """Row 0 is the full pool, rows 1 to 2,000 say how often each failure was drawn."""
        picks = self.stream(0).integers(0, IMAGES, size=(DRAWS, IMAGES))
        flat = (picks + IMAGES * np.arange(DRAWS)[:, None]).ravel()
        drawn = np.bincount(flat, minlength=DRAWS * IMAGES).reshape(DRAWS, IMAGES)
        return np.vstack([np.ones(self.n), drawn[:, self.failed]])

    def dealt_kinds(self, t: int) -> np.ndarray:
        return self.kinds[self.stream(1, t).permutation(self.n)]

    def twins(self, t: int) -> dict[str, np.ndarray]:
        stream, out = self.stream(2, t), {}
        for maker in "12345":
            moved = np.empty_like(self.member[maker])
            moved[stream.permutation(self.n)] = self.member[maker]
            out[maker + "t"] = moved
        return out


def overlaps(shared: np.ndarray, type_weight: np.ndarray, group_weight: np.ndarray) -> np.ndarray:
    """(row, type, group), 0 where neither set has a drawn image."""
    either = type_weight[:, :, None] + group_weight[:, None, :] - shared
    return np.divide(shared, either, out=np.zeros_like(shared), where=either > 0)


def list_scores(overlap: np.ndarray) -> np.ndarray:
    """(2, row): the paper's score and the simpler one of one list, each the mean over the types."""
    best, total = np.zeros(overlap.shape[:2]), np.zeros(overlap.shape[:2])
    for place in range(overlap.shape[2]):
        gain = np.maximum(overlap[:, :, place] - best, 0)
        best += gain
        total += gain * (PLACES - place)
    return np.stack([total.mean(axis=1) / PLACES, best.mean(axis=1)])


def score_lists(weights: np.ndarray, kinds: np.ndarray, types: int, member: dict[str, np.ndarray]) -> dict[str, np.ndarray]:
    together = np.hstack(list(member.values()))
    parts, type_weight = [], []
    for kind in range(types + 1):
        rows = np.flatnonzero(kinds == kind)
        mine = weights[:, rows]
        parts.append(mine @ together[rows])
        type_weight.append(mine.sum(axis=1))
    shared = np.stack(parts, axis=1)
    overlap = overlaps(shared[:, :types], np.stack(type_weight[:types], axis=1), shared.sum(axis=1))
    ends = np.cumsum([m.shape[1] for m in member.values()])
    return {name: list_scores(overlap[:, :, end - m.shape[1]:end]) for (name, m), end in zip(member.items(), ends)}


def middle95(values: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """The 2.5% and 97.5% points along axis 0, on the straight line between the two neighbours."""
    places = [q * (len(values) - 1) for q in (0.025, 0.975)]
    whole = [int(p) for p in places]
    part = np.partition(values, sorted({w + s for w in whole for s in (0, 1)}), axis=0)
    low, high = (part[w] + (p - w) * (part[w + 1] - part[w]) for p, w in zip(places, whole))
    return low, high


def names(low: np.ndarray, high: np.ndarray) -> np.ndarray:
    return np.where(low > TINY, 1, 0) - np.where(high < -TINY, 1, 0)


def leads_of(scores: dict[str, np.ndarray], pairs=PAIRS) -> np.ndarray:
    """(row, score, pair)"""
    return np.stack([scores[a] - scores[b] for a, b in (p.split("-") for p in pairs)], axis=2).transpose(1, 0, 2)


def one_try(pool: Pool, weights: np.ndarray, t: int) -> dict[str, np.ndarray]:
    return score_lists(weights, pool.dealt_kinds(t), pool.types, {**pool.member, **pool.twins(t)})


# ---------------------------------------------------------------- gate

def locked_scorer():
    path = HERE.parent / "rescore-final" / "score_views.py"
    spec = importlib.util.spec_from_file_location("locked_score_views", path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def by_hand(group_list: list[tuple], members_of_types: list[set], drawn: Counter) -> tuple[Fraction, Fraction]:
    """Both scores with sets and whole-number fractions."""
    paper = simpler = Fraction(0)
    for of_type in members_of_types:
        best, total = Fraction(0), Fraction(0)
        for place in range(PLACES):
            if place < len(group_list):
                group = set(group_list[place])
                both = sum(drawn[i] for i in group & of_type)
                either = sum(drawn[i] for i in group | of_type)
                best = max(best, Fraction(both, either) if either else Fraction(0))
            total += best
        paper += total / PLACES
        simpler += best
    return paper / len(members_of_types), simpler / len(members_of_types)


def related(a: set, b: set) -> str:
    if not a & b:
        return "apart"
    return "inside" if a <= b or b <= a else "crossing"


def relations(groups: list[tuple]) -> set[str]:
    return {related(set(a), set(b)) for a, b in itertools.combinations(groups, 2)}


def check_example(locked) -> bool:
    kinds = np.array([0, 0, 0, 1, 1, 2, 2, 2])
    lists = {"S": [(0, 1, 3), (2, 4), (5, 6, 7)], "N": [(0, 1, 2, 3, 4, 5), (0, 1, 2), (6, 7)]}
    member = {name: np.array([[float(i in g) for g in groups] for i in range(8)]) for name, groups in lists.items()}
    weights = np.array([[1.0] * 8, [2, 0, 1, 0, 0, 1, 1, 0], [0, 0, 0, 0, 0, 0, 1, 0]])
    wanted = {"S": [[0.4125, 0.333333, 0], [0.416667, 0.333333, 0]], "N": [[0.641667, 0.4875, 0], [0.666667, 0.5, 0]]}
    ours = score_lists(weights, kinds, 2, member)
    gaps = np.array([kinds == 0, kinds == 1])
    fine = True
    for name in lists:
        theirs = locked.run_unit_scores(member[name].T.astype(bool), gaps, weights)
        theirs = np.stack([theirs["rank_averaged"].mean(axis=0), theirs["top10"].mean(axis=0)])
        fine &= bool(np.allclose(ours[name], wanted[name], atol=1e-6) and np.abs(ours[name] - theirs).max() < TINY)
    lead = ours["S"][0] - ours["N"][0]
    return fine and bool(np.allclose(lead, [-0.229167, -0.154167, 0], atol=1e-6))


def check_scorer(pool: Pool, weights: np.ndarray, locked) -> tuple[float, float]:
    """The largest gap to the locked scorer (all draws) and to fractions worked with sets (the full pool, 3 draws)."""
    worst = worst_hand = 0.0
    for t in range(5):
        kinds = pool.dealt_kinds(t)
        member = {**pool.member, **pool.twins(t)}
        ours = score_lists(weights, kinds, pool.types, member)
        gaps = np.array([kinds == k for k in range(pool.types)])
        members_of_types = [set(np.flatnonzero(g).tolist()) for g in gaps]
        for name, inside in member.items():
            theirs = locked.run_unit_scores(inside.T.astype(bool), gaps, weights)
            theirs = np.stack([theirs["rank_averaged"].mean(axis=0), theirs["top10"].mean(axis=0)])
            worst = max(worst, float(np.abs(ours[name] - theirs).max()))
            groups = [tuple(np.flatnonzero(column).tolist()) for column in inside.T]
            for row in (0, 1, 1000, 2000):
                hand = by_hand(groups, members_of_types, Counter(dict(enumerate(weights[row].astype(int).tolist()))))
                worst_hand = max(worst_hand, *(abs(float(h) - float(ours[name][s, row])) for s, h in enumerate(hand)))
    return worst, worst_hand


def check_forms(pool: Pool) -> dict[str, bool]:
    everyone = list(range(pool.n))
    separate = all(sorted(i for g in pool.lists[m] for i in g) == everyone for m in "1367")
    nested = all("crossing" not in relations(pool.lists[m]) for m in "24")
    sizes = [[len(g) for g in pool.lists[m]] for m in "67"]
    count = all(1 <= len(g) <= PLACES and len(set(g)) == len(g) for g in pool.lists.values())
    return {"b": separate and nested and sizes[0] == sizes[1] and count, "b2": "crossing" in relations(pool.lists["5"])}


def check_library(pool: Pool) -> bool:
    """The tree cuts and the walk of the decision tree against the library calls that the plan names."""
    X, c = np.array(pool.raw["X"]), np.array(pool.raw["c"])
    merges = linkage(X, method="ward")
    members = merge_members(merges)
    cuts = all(sorted(cut_of(merges, members, k)) == sorted(by_label(fcluster(merges, k, criterion="maxclust")))
               for k in (2, 3, 5, 6, 7, 8, 9, 10))
    tree = DecisionTreeRegressor(max_leaf_nodes=10, min_samples_leaf=5, random_state=0).fit(X, c)
    leaves, nodes = tree_nodes(X, c)
    path = tree.decision_path(X).toarray().T[1:]
    return (cuts and sorted(leaves) == sorted(by_label(tree.apply(X)))
            and sorted(nodes) == sorted(tuple(np.flatnonzero(row).tolist()) for row in path))


def check_turning(pool: Pool, weights: np.ndarray) -> bool:
    turned = tuple("-".join(reversed(p.split("-"))) for p in PAIRS)
    itself = tuple(f"{m}-{m}" for m in LISTS)
    for t in range(20):
        scores = one_try(pool, weights, t)
        ahead, back, same = (leads_of(scores, pairs) for pairs in (PAIRS, turned, itself))
        (low, high), (low_back, high_back) = middle95(ahead[1:]), middle95(back[1:])
        library = np.percentile(ahead[1:], [2.5, 97.5], axis=0)
        fine = (not same.any() and not names(*middle95(same[1:])).any() and (ahead == -back).all()
                and np.abs(low + high_back).max() < TINY and np.abs(high + low_back).max() < TINY
                and (names(low, high) == -names(low_back, high_back)).all()
                and np.abs(library - np.stack([low, high])).max() < TINY)
        if not fine:
            return False
    return True


def check_twins(pool: Pool) -> bool:
    for t in range(20):
        for name, moved in pool.twins(t).items():
            own = pool.member[name[0]]
            if not np.array_equal(moved.T @ moved, own.T @ own):
                return False
    return True


def exact_interval(count: int, tries: int) -> tuple[float, float]:
    low = 0.0 if count == 0 else float(beta.ppf(0.025, count, tries - count + 1))
    high = 1.0 if count == tries else float(beta.ppf(0.975, count + 1, tries - count))
    return low, high


def check_bars() -> bool:
    wanted = {120: (5.00, 7.13), 121: (5.05, 7.19), 80: (3.18, 4.95)}
    printed = all(np.allclose(np.array(exact_interval(k, TRIES)) * 100, v, atol=0.0051) for k, v in wanted.items())
    library = all(np.allclose(exact_interval(k, TRIES), binomtest(k, TRIES).proportion_ci(0.95, method="exact"), atol=1e-10)
                  for k in (0, 1, 80, 81, 120, 121, 1999, 2000))
    return (printed and library and exact_interval(120, TRIES)[0] <= 0.05 < exact_interval(121, TRIES)[0]
            and exact_interval(80, TRIES)[1] <= 0.05 < exact_interval(81, TRIES)[1])


def part_check(work: Path) -> None:
    locked = locked_scorer()
    stored = json.loads((work / "lists.json").read_text())
    only_given = all(set(inspect.signature(f).parameters) <= {"X", "c"} for f in
                     (clusters, cluster_tree, leaves_only, all_nodes, conditions, slices_by_ink, slices_by_sureness))
    lines = {"example": check_example(locked), "bars": check_bars(), "c_signature": only_given, "pools": []}
    for number in range(3):
        pool = Pool(work, number, TEST_SEED)
        weights = Pool(work, number, PLAN_SEED).weights()
        worst, worst_hand = check_scorer(pool, weights, locked)
        lines["pools"].append({
            "a": stored["images"] == IMAGES and np.bincount(pool.raw["digits"], minlength=10).tolist() == PLAN_FAILURES[number],
            **check_forms(pool), "c": pool.raw["same_when_built_twice"],
            "d": worst < TINY, "d_largest_gap": worst, "d_by_hand": worst_hand < TINY, "d_by_hand_largest_gap": worst_hand,
            "e": check_turning(pool, weights), "f": check_twins(pool), "library": check_library(pool)})
    must = [lines["example"], lines["bars"], only_given] + [p[k] for p in lines["pools"] for k in
                                                          ("a", "b", "c", "d", "d_by_hand", "e", "f", "library")]
    lines["passed"], lines["program_sha256"] = all(must), sha(Path(__file__).read_bytes())
    (work / "gate.json").write_text(json.dumps(lines, indent=1))
    print("gate", "passed" if lines["passed"] else "FAILED", json.dumps(lines, indent=1))


def require_gate(work: Path) -> dict:
    path = work / "gate.json"
    gate = json.loads(path.read_text()) if path.exists() else {}
    if not gate.get("passed") or gate["program_sha256"] != sha(Path(__file__).read_bytes()):
        sys.exit("the gate was not passed by this very program")
    return gate


# ---------------------------------------------------------------- counts

def part_tries(work: Path, seed: int, number: int, block: int) -> None:
    require_gate(work)
    began = time.time()
    pool = Pool(work, number, seed)
    weights = pool.weights()
    lead, low, high = (np.empty((BLOCK, len(SCORES), len(PAIRS))) for _ in range(3))
    for row, t in enumerate(range(block * BLOCK, (block + 1) * BLOCK)):
        leads = leads_of(one_try(pool, weights, t))
        lead[row] = leads[0]
        low[row], high[row] = middle95(leads[1:])
    np.savez(work / f"tries-{seed}-{number}-{block}.npz", lead=lead, low=low, high=high, seconds=time.time() - began)
    print("tries done", seed, number, block)


def shuffled_scores(pool: Pool) -> dict[str, np.ndarray]:
    """(2, 10,000) for each maker: the shuffle takes the place of the draw, on the full pool."""
    stream = pool.stream(3)
    dealt = pool.kinds[np.stack([stream.permutation(pool.n) for _ in range(SHUFFLES)])]
    sizes = np.tile(np.bincount(pool.kinds, minlength=pool.types + 1)[:pool.types].astype(float), (SHUFFLES, 1))
    masks = [(dealt == kind).astype(float) for kind in range(pool.types)]
    out = {}
    for maker, inside in pool.member.items():
        shared = np.stack([mask @ inside for mask in masks], axis=1)
        out[maker] = list_scores(overlaps(shared, sizes, np.tile(inside.sum(axis=0), (SHUFFLES, 1))))
    return out


def habit(difference: np.ndarray, level_gap: float) -> dict:
    turned = difference if level_gap > 0 else -difference
    size = np.abs(difference)
    return {"higher_score_has_higher_chance_level": int((turned >= TINY).sum()), "ties": int((size < TINY).sum()),
            "median_size_of_lead": float(np.median(size)), "95th_percentile_of_size": float(np.percentile(size, 95))}


def real_pair(real: np.ndarray, shuffled: np.ndarray) -> dict:
    """`real` holds the leads of the full pool and the draws, `shuffled` those of the 10,000 shuffles."""
    (low, high), sign = middle95(real[1:]), (-1 if real[0] < 0 else 1)
    lead, dealt = sign * real[0], sign * shuffled
    band = [float(v) for v in middle95(dealt)]
    return {"real_lead": float(real[0]), "interval": [float(low), float(high)], "named": int(names(low, high)),
            "turned_round": sign < 0, "shuffled_mean_after_turning": float(dealt.mean()),
            "shuffled_middle95_after_turning": band,
            "inside": bool(band[0] - TINY <= lead <= band[1] + TINY),
            "share_at_or_above": float(((dealt >= lead - TINY).sum() + 1) / (SHUFFLES + 1))}


def part_real(work: Path, number: int) -> None:
    require_gate(work)
    pool = Pool(work, number, PLAN_SEED)
    real = score_lists(pool.weights(), pool.kinds, pool.types, pool.member)
    shuffled = shuffled_scores(pool)
    out = {}
    for s, score in enumerate(SCORES):
        level = {m: float(v[s].mean()) for m, v in shuffled.items()}
        pairs, habits = {}, {}
        for name in MAKER_PAIRS + ("6-7",):
            a, b = name.split("-")
            pairs[name] = real_pair(real[a][s] - real[b][s], shuffled[a][s] - shuffled[b][s])
            habits[name] = habit(shuffled[a][s] - shuffled[b][s], level[a] - level[b])
        out[score] = {"real_score": {m: float(v[s, 0]) for m, v in real.items()}, "chance_level": level,
                      "pairs": pairs, "habit": habits}
    (work / f"real-{number}.json").write_text(json.dumps(out))
    print("real done", number)


# ---------------------------------------------------------------- reading

def pair_summary(lead: np.ndarray, low: np.ndarray, high: np.ndarray) -> dict:
    named = names(low, high)
    first, second = int((named == 1).sum()), int((named == -1).sum())
    interval = exact_interval(first + second, TRIES)
    half = float(((high - low) / 2).mean())
    return {"count": first + second, "first": first, "second": second, "rate_percent": round((first + second) / 20, 2),
            "interval_percent": [round(100 * v, 4) for v in interval], "starts_above_5": interval[0] > 0.05,
            "ends_at_or_below_5": interval[1] <= 0.05, "nearly_always": max(first, second) >= 1900,
            "mean_lead": float(lead.mean()), "mean_half_width": half,
            "half_width_over_scatter": half / (1.96 * float(np.std(lead))),
            "tries_with_an_end_near_0": int((np.minimum(np.abs(low), np.abs(high)) < CLOSE).sum())}


def read_tries(work: Path, seed: int) -> list[dict[str, np.ndarray]]:
    pools = []
    for number in range(3):
        blocks = [np.load(work / f"tries-{seed}-{number}-{block}.npz") for block in range(4)]
        pools.append({key: np.concatenate([b[key] for b in blocks]) for key in ("lead", "low", "high")})
    return pools


def word_block(pools: list[dict]) -> dict:
    """The word and what is printed beside it, from the pair summaries of three pools."""
    above = [[p for p in DIFFERENT_FORM if pool[p]["starts_above_5"]] for pool in pools]
    below = [[p for p in DIFFERENT_FORM if pool[p]["ends_at_or_below_5"]] for pool in pools]
    counts = [pool[p]["count"] for pool in pools for p in DIFFERENT_FORM]
    return {"word": "shown on one public data set outside driving" if min(map(len, above)) >= 4 else "not shown",
            "pairs_above_5": above, "number_above_5": [len(a) for a in above],
            "pairs_at_or_below_5": below, "number_at_or_below_5": [len(b) for b in below],
            "lowest_and_highest_count_of_24": [min(counts), max(counts)],
            "lowest_and_highest_count_per_pool": [[f(pool[p]["count"] for p in DIFFERENT_FORM) for f in (min, max)] for pool in pools],
            "above_5_on_all_pools": [p for p in DIFFERENT_FORM if all(p in a for a in above)],
            "all_above_5_are_separate_against_nested": all(p in SEPARATE_NESTED for a in above for p in a),
            "nearly_always": [[p for p in DIFFERENT_FORM if pool[p]["nearly_always"]] for pool in pools],
            "one_form_counts": [{p: pool[p]["count"] for p in SAME_FORM} for pool in pools],
            "one_form_above_5": sum(pool[p]["starts_above_5"] for pool in pools for p in SAME_FORM)}


def part_a(pools: list[dict], real: list[dict]) -> dict:
    out = []
    for pool, measured in zip(pools, real):
        level = measured["paper"]["chance_level"]
        gap = {p: level[p[0]] - level[p[2]] for p in MAKER_PAIRS}
        x, y = [abs(gap[p]) for p in MAKER_PAIRS], [pool[p]["count"] / TRIES for p in MAKER_PAIRS]
        rho = float(spearmanr(x, y).statistic) if len(set(x)) > 1 and len(set(y)) > 1 else None
        high = [p for p in MAKER_PAIRS if pool[p]["starts_above_5"]]
        winners = sum(pool[p]["count"] for p in high)
        right = sum(pool[p]["first" if gap[p] > 0 else "second"] for p in high)
        out.append({"rank_correlation": rho, "pairs_above_5": high, "winners_there": winners, "named_the_higher_level": right,
                    "direction_share_percent": 100 * right / winners if winners else None})
    if any(not o["pairs_above_5"] for o in out):
        word = "no reading"
    else:
        good = all((o["rank_correlation"] or 0) >= 0.6 and 10 * o["named_the_higher_level"] >= 8 * o["winners_there"] for o in out)
        word = "goes with the chance level" if good else "not shown to go with it"
    return {"word": word, "pools": out}


def part_b(pools: list[dict]) -> dict:
    counts = [{p: pool[p]["count"] for p in EQUAL_LISTS} for pool in pools]
    flat = [c for pool in counts for c in pool.values()]
    word = "too many" if max(flat) > 150 else "too few" if min(flat) < 50 else "near 5%"
    low = [pool[p]["half_width_over_scatter"] for pool in pools for p in EQUAL_LISTS if pool[p]["count"] < 50]
    return {"word": word, "counts": counts, "lowest_and_highest": [min(flat), max(flat)],
            "below_50": len(low), "width_above_1_for_every_count_below_50": all(v > 1 for v in low)}


def readings(real: list[dict]) -> dict:
    tally = Counter()
    for pool in real:
        for p in MAKER_PAIRS:
            pair = pool["paper"]["pairs"][p]
            tally[("named" if pair["named"] else "not named") + ", " + ("inside" if pair["inside"] else "outside")] += 1
    return {f"{a}, {b}": tally[f"{a}, {b}"] for a in ("named", "not named") for b in ("inside", "outside")}


def summaries(raw: list[dict], score: int) -> list[dict]:
    return [{p: pair_summary(*(pool[k][:, score, j] for k in ("lead", "low", "high"))) for j, p in enumerate(PAIRS)} for pool in raw]


def compare_streams(plan: list[dict], own: list[dict]) -> dict:
    out = []
    for number in range(3):
        for p in DIFFERENT_FORM + SAME_FORM + EQUAL_LISTS:
            a, b = plan[number][p]["count"], own[number][p]["count"]
            out.append({"pool": number, "pair": p, "plan": a, "own": b,
                        "fisher_p": float(fisher_exact([[a, TRIES - a], [b, TRIES - b]]).pvalue)})
    return {"lowest_p": min(o["fisher_p"] for o in out), "below_0.001": [o for o in out if o["fisher_p"] < 0.001], "all": out}


def signs(raw: list[dict]) -> list[dict]:
    """Try by try: + the first maker is named, - the second, 0 nobody."""
    return [{score: {p: "".join("0+-"[v] for v in names(pool["low"][:, s, j], pool["high"][:, s, j]))
                     for j, p in enumerate(PAIRS)} for s, score in enumerate(SCORES)} for pool in raw]


def stream_report(raw: list[dict]) -> dict:
    out = {}
    for s, score in enumerate(SCORES):
        pools = summaries(raw, s)
        out[score] = {"beside_the_word": word_block(pools), "pairs": pools}
    out["part_b"] = part_b(out["paper"]["pairs"])
    return out


def part_write(work: Path) -> None:
    gate = require_gate(work)
    stored = json.loads((work / "lists.json").read_text())
    raw = {seed: read_tries(work, seed) for seed in (PLAN_SEED, OWN_SEED)}
    real = [json.loads((work / f"real-{number}.json").read_text()) for number in range(3)]
    plan, own = stream_report(raw[PLAN_SEED]), stream_report(raw[OWN_SEED])
    failed = [set(p["failed"]) for p in stored["pools"]]
    result = {
        "settings": {"numpy": np.__version__, "scipy": scipy.__version__, "scikit-learn": sklearn.__version__,
                     "python": platform.python_version(), "machine": platform.machine(),
                     "sha256_images": stored["sha256_images"], "sha256_digits": stored["sha256_digits"],
                     "bytes_of": stored["bytes_of"], "program_sha256": gate["program_sha256"]},
        "pools": [{"name": p["name"], "failures": len(p["failed"]), "by_digit": np.bincount(p["digits"], minlength=10).tolist(),
                   "sha256_failures": p["sha256_failures"], "sha256_lists": p["sha256_lists"],
                   "group_sizes": {m: [len(g) for g in groups] for m, groups in p["lists"].items()}} for p in stored["pools"]],
        "images_in_two_pools": {f"{a}-{b}": len(failed[a] & failed[b]) for a, b in ((0, 1), (0, 2), (1, 2))},
        "images_in_all_pools": len(set.intersection(*failed)),
        "gate": gate, "plan_streams": plan, "own_streams": own,
        "part_a": part_a(plan["paper"]["pairs"], real), "real": real, "readings_of_30": readings(real),
        "plan_against_own_streams": {score: compare_streams(plan[score]["pairs"], own[score]["pairs"]) for score in SCORES},
        "winners_try_by_try": signs(raw[PLAN_SEED])}
    (HERE / "second.json").write_text(json.dumps(result, indent=1) + "\n")
    np.savez_compressed(HERE / "second-tries.npz", pairs=PAIRS, scores=SCORES,
                        **{f"{k}_{n}": raw[PLAN_SEED][n][k] for n in range(3) for k in ("lead", "low", "high")})
    print("written")


if __name__ == "__main__":
    folder, part, *numbers = sys.argv[1:]
    {"lists": part_lists, "check": part_check, "tries": part_tries, "real": part_real,
     "write": part_write}[part](Path(folder), *map(int, numbers))
