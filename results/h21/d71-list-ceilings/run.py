"""D71: the highest score that each kind of list can reach. Arithmetic on printed sizes, post hoc.

Plan docs/research/experiments/d71-list-ceilings/protocol.md (1a681c23), committed before this file. No list of a real method is opened or
scored. The score, the recipe's scaling, its tree and its cuts are the study's own functions, imported.

    OMP_NUM_THREADS=1 PYTHONPATH=src python results/h21/d71-list-ceilings/run.py PART

PART is ceilings, tfpp-separate, tfpp, softer, split or d67, in this order. Each adds its numbers to results.json. PART read prints the tables and
the decision words.

Corrected in the second check (2026-12-29): TF++'s caption ceilings come from separate_exact. The first version used separate_list there, which
keeps the other drives in one part and misses better lists when they are few. The infraction log's limit now holds for 13 groups.
"""
from __future__ import annotations

import importlib.util
import json
import sys
from functools import lru_cache
from itertools import combinations
from multiprocessing import Pool
from pathlib import Path

import numpy as np
from scipy.stats import spearmanr

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
RESULTS = HERE / "results.json"
PLACES, COPY, LOG_GROUPS = 10, 0.8, 13  # the simulator logs 12 kinds of rule break, and failures without any are a group too


def load(name: str, path: str):
    spec = importlib.util.spec_from_file_location(name, REPO / path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


views = load("d71_score_views", "results/h21/rescore-final/score_views.py")
recipe = load("d71_cache_methods", "docs/research/experiments/f2d-dev-simlingo/cache_methods.py")

# types' failing drives, all failing drives, all scored drives. TF++'s sizes by type are not public, only their upper limits.
SIMLINGO = ((46, 24, 22, 17, 13, 7, 6), 357, 1185)
UNIAD = ((16, 11), 837, 1198)
TFPP_LIMITS, TFPP_FAILING, TFPP_DRIVES = (60, 23, 15, 30, 10, 30), 230, 1071
POOLS = {"SimLingo": SIMLINGO, "UniAD": UNIAD}
ROWS = {"caption": "separate", "query-mean": "tree", "img-mean": "tree", "m23": "two trees", "m40": "two trees", "B3-behaviour": "tree",
        "B3-infraction": "overlapping", "B7-pool": "free"}


# ---------------------------------------------------------------- a list as real sets, scored by the study's own functions

def as_sets(groups: list, types: tuple, failing: int) -> list[frozenset]:
    """A group is (the types that it holds whole, how many other drives, the first of them)."""
    starts = np.concatenate([[0], np.cumsum(types)]).tolist()
    return [frozenset(d for t in held for d in range(starts[t], starts[t + 1])) | frozenset(range(starts[-1] + first, starts[-1] + first + others))
            for held, others, first in groups]


def study_score(sets: list[frozenset], types: tuple) -> float:
    starts = np.concatenate([[0], np.cumsum(types)]).tolist()
    kept = views.first_distinct(sets)
    return float(np.mean([views.rank_averaged_best_match(kept, frozenset(range(a, b))) for a, b in zip(starts, starts[1:])]))


# ---------------------------------------------------------------- separate groups that cover everything, largest first (captions)

def subsets(mask: int):
    part = mask
    while True:
        yield part
        if not part:
            return
        part = (part - 1) & mask


def sums(types: tuple) -> list[int]:
    return [sum(s for t, s in enumerate(types) if mask >> t & 1) for mask in range(1 << len(types))]


def separate_exact(types: tuple, failing: int) -> float:
    """Every way to put whole types and any number of other drives into at most ten groups in size order, by dynamic programming."""
    others, size = failing - sum(types), sums(types)
    free, taken = np.arange(others + 1)[:, None], np.arange(others + 1)[None]
    after = {mask: np.full((others + 1, failing + 1), -np.inf) for mask in range(len(size))}
    after[0][0] = 0
    for place in range(PLACES, 0, -1):
        now = {}
        for mask in after:
            exact = np.full((others + 1, failing + 1), -np.inf)
            for held in subsets(mask):
                total = size[held] + taken
                gain = np.where(total > 0, size[held] / np.maximum(total, 1), -np.inf) * (PLACES + 1 - place) / PLACES
                value = np.where(free >= taken, gain + after[mask ^ held][np.maximum(free - taken, 0), total], -np.inf)
                at = slice(size[held], size[held] + others + 1)
                exact[:, at] = np.maximum(exact[:, at], value)
            now[mask] = np.maximum.accumulate(exact, axis=1)
        now[0][0] = np.maximum(now[0][0], 0)
        after = now
    return float(after[len(size) - 1][others, failing]) / len(types)


def partitions(items: list):
    if not items:
        yield []
        return
    first, *rest = items
    for parts in partitions(rest):
        yield [[first], *parts]
        for i in range(len(parts)):
            yield [*parts[:i], [first, *parts[i]], *parts[i + 1:]]


def separate_list(types: tuple, failing: int) -> tuple[float, list]:
    """The same, with the other drives in one part. Also gives the list. Too low if the other drives are not many more than the largest type."""
    blocks, best = [*types, failing - sum(types)], (-1.0, [])
    for parts in partitions([b for b, size in enumerate(blocks) if size]):
        ranked = sorted(parts, key=lambda part: -sum(blocks[b] for b in part))
        if len(ranked) <= PLACES:
            score = sum(blocks[b] / sum(blocks[c] for c in part) * (PLACES - place) / PLACES
                        for place, part in enumerate(ranked) for b in part if b < len(types)) / len(types)
            best = max(best, (score, [(tuple(b for b in part if b < len(types)), blocks[-1] * (len(types) in part), 0) for part in ranked]))
    return best


# ---------------------------------------------------------------- overlapping groups that cover everything, largest first (infraction log)

def overlapping_list(types: tuple, failing: int) -> tuple[float, list]:
    """The first group holds other drives and any types. Then each type alone. Other drives that are left fill the last places, in groups that are
    no larger than the smallest type, so that they come last."""
    others, least, best = failing - sum(types), min(types), (-1.0, [])
    alone = [((t,), 0, 0) for t in sorted(range(len(types)), key=lambda t: -types[t])]
    last = PLACES - len(types) - 1
    for count in range(len(types) + 1):
        for held in combinations(range(len(types)), count):
            inside = max(0, others - last * least, max(types) - sum(types[t] for t in held))
            if inside <= others:
                tail = [((), min(least, others - at), at) for at in range(inside, others, least)]
                groups = [(held, inside, 0), *alone, *tail]
                best = max(best, (study_score(as_sets(groups, types, failing), types), groups))
    if others <= (last + 1) * least:
        groups = [*alone, *(((), min(least, others - at), at) for at in range(0, others, least))]
        best = max(best, (study_score(as_sets(groups, types, failing), types), groups))
    return best


# ---------------------------------------------------------------- one tree, cut into 2, 3, 5, 6, 7 ... clusters (m03, B3-behaviour)

class Tree:
    """A cluster is (mask of types that it holds whole, how many other drives). A type that is found counts as other drives from then on."""

    def __init__(self, types: tuple, failing: int):
        self.types, self.failing, self.size = types, failing, sums(types)
        cuts = [k for k in recipe.CUTS if k <= failing] + list(range(max(recipe.CUTS) + 1, failing + 1))
        self.splits = [b - a for a, b in zip([1, *cuts], cuts)]
        self.value = lru_cache(None)(self._value)

    def total(self, cluster: tuple) -> int:
        return self.size[cluster[0]] + cluster[1]

    def level(self, mask: int, inside: tuple) -> float:
        return self.size[mask] / self.total(inside)

    @lru_cache(None)
    def shares(self, small: int, large: int, others: int) -> list[int]:
        """How many of the other drives go to the first part: none, all, or as many as make the two parts equal."""
        middle = (self.size[large] - self.size[small] + others) / 2
        return sorted({x for x in (0, 1 - bool(small), others, int(np.floor(middle)), int(np.ceil(middle))) if 0 <= x <= others})

    @lru_cache(None)
    def halves(self, cluster: tuple) -> list[tuple]:
        mask, others = cluster
        found = set()
        for held in subsets(mask):
            for share in self.shares(held, mask ^ held, others):
                a, b = (held, share), (mask ^ held, others - share)
                if self.total(a) and self.total(b):
                    found.add(tuple(sorted((a, b))))
        return sorted(found)

    def one_split(self, state: tuple):
        """New groups, each with the cluster that it lay in before, and the clusters that stay."""
        for i in range(len(state)):
            if i and state[i] == state[i - 1]:
                continue
            for a, b in self.halves(state[i]):
                yield [(a, state[i]), (b, state[i])], state[:i] + state[i + 1:], i

    def two_splits(self, state: tuple):
        for new, stay, i in self.one_split(state):
            for j in range(i, len(stay)):
                for a, b in self.halves(stay[j]):
                    yield [*new, (a, stay[j]), (b, stay[j])], stay[:j] + stay[j + 1:]
            for k, (part, parent) in enumerate(new):
                for a, b in self.halves(part):
                    yield [new[1 - k], (a, parent), (b, parent)], stay

    def options(self, state: tuple, step: int):
        return self.two_splits(state) if self.splits[step] == 2 else ((new, stay) for new, stay, _ in self.one_split(state))

    @lru_cache(None)
    def at_most(self, sum_now: float, place: int, step: int) -> float:
        """No later places can add more. A group's overlaps with all types add up to at most 1, so the sum rises by at most 1 a place. A split
        of one cluster into two raises it by at most 1 as well: the best is one part with nothing but a type, and x / (x + others) grows with x."""
        added = 0.0
        while place < PLACES and step < len(self.splits):
            top = min(sum_now + self.splits[step], len(self.types))
            for _ in range(min(self.splits[step] + 1, PLACES - place)):
                sum_now, place = min(sum_now + 1, top), place + 1
                added += sum_now
            step += 1
        return added + (PLACES - place) * sum_now

    def after_cut(self, new: list, stay: tuple, sum_now: float, place: int, step: int) -> tuple:
        """(the most that this cut and all later ones can add, what it adds itself, the new groups in order, the next state)"""
        ranked = sorted((-self.total(g), (self.level(g[0], old) if step else 0) - self.level(g[0], g), g, old) for g, old in new)
        earned = 0.0
        for _, loss, *_ in ranked[:PLACES - place]:
            sum_now, place = sum_now - loss, place + 1
            earned += sum_now
        state = tuple(sorted([*stay, *(self.found(g) for g, _ in new)]))
        sum_now = round(sum_now, 12)
        return earned + self.at_most(sum_now, place, step + 1), earned, tuple((g, old) for *_, g, old in ranked), (state, sum_now, place, step + 1)

    def _value(self, state: tuple, sum_now: float, place: int, step: int) -> tuple[float, tuple]:
        """The most that places place + 1 to 10 can add, and the cuts that do it. sum_now is the sum over types of the best overlap so far."""
        if place == PLACES or step == len(self.splits) or not any(mask for mask, _ in state):
            return (PLACES - place) * sum_now, ()
        best = (-1.0, ())
        for bound, earned, cut, then in sorted((self.after_cut(new, stay, sum_now, place, step) for new, stay in self.options(state, step)), reverse=True):
            if bound <= best[0] + 1e-9:
                break
            later, cuts = self.value(*then)
            if earned + later > best[0] + 1e-12:
                best = earned + later, (cut, *cuts)
        return best

    def found(self, cluster: tuple) -> tuple:
        return (0, self.total(cluster)) if cluster[1] == 0 and cluster[0].bit_count() == 1 else cluster

    def best_list(self) -> tuple[float, list[frozenset]]:
        """The highest score and a list that reaches it, as real sets."""
        everything = (len(self.size) - 1, self.failing - self.size[-1])
        score, cuts = self.value((everything,), 0.0, 0, 0)
        starts, clusters, groups = np.concatenate([[0], np.cumsum(self.types)]).tolist(), [(everything, frozenset(range(self.failing)))], []
        for cut in cuts:
            made = []
            for parent in dict.fromkeys(old for _, old in cut):
                at = next(i for i, (cluster, _) in enumerate(clusters) if cluster == parent)
                inside = clusters.pop(at)[1]
                own = {t: frozenset(range(starts[t], starts[t + 1])) for t in range(len(self.types)) if parent[0] >> t & 1}
                loose = sorted(inside.difference(*own.values()))
                for i, (g, old) in enumerate(cut):
                    if old == parent:
                        taken, loose = loose[:g[1]], loose[g[1]:]
                        made.append((i, g, frozenset(taken).union(*(own[t] for t in own if g[0] >> t & 1))))
            groups += [members for *_, members in sorted(made, key=lambda m: m[0])]
            clusters += [(self.found(g), members) for _, g, members in made]
        return score / PLACES / len(self.types), groups[:PLACES]


# ---------------------------------------------------------------- search: lists built from loose pieces of the types and of the other drives

def in_turn(ranked: list[list], overlap) -> list:
    """pool_axes.py's rule for m23 and m40: the first group of each tree, then the second of each. A near copy of a kept group is skipped."""
    kept: list = []
    for place in range(PLACES):
        for groups in ranked:
            if place < len(groups) and len(kept) < PLACES and all(overlap(groups[place], k) < COPY for k in kept):
                kept.append(groups[place])
    return kept


class Pieces:
    """Every group is a bit mask over pieces. A piece belongs to a type, or to the other drives (owner -1)."""

    def __init__(self, types: tuple, owners: list[int], sizes: list[int]):
        self.types, self.sizes, self.full = types, sizes, (1 << len(sizes)) - 1
        masks = np.arange(self.full + 1)
        bits = (masks[:, None] >> np.arange(len(sizes)) & 1) * np.array(sizes)
        self.total = bits.sum(1)
        inside = np.stack([bits[:, [i for i, owner in enumerate(owners) if owner == t]].sum(1) for t in range(len(types))], axis=1)
        self.overlaps = inside / (np.array(types) + self.total[:, None] - inside)

    def overlap(self, a: int, b: int) -> float:
        return self.total[a & b] / self.total[a | b]

    def score(self, groups: list[int]) -> float:
        running = np.maximum.accumulate(self.overlaps[groups[:PLACES]], axis=0)
        return float((running.sum() + (PLACES - len(running)) * running[-1].sum()) / PLACES / len(self.types))

    def in_order(self, groups: list[int]) -> list[int]:
        return sorted(groups, key=lambda g: (-self.total[g], -self.overlaps[g].sum()))

    def tree_list(self, splits: list[tuple[int, int]]) -> list[int]:
        """The recipe's cuts: after 1, 2, 4, 5, 6 ... splits. Inside a cut the largest new group comes first."""
        clusters, listed, new = {self.full}, [], []
        for done, (parent, part) in enumerate(splits, 1):
            clusters ^= {parent, part, parent ^ part}
            new = [g for g in [*new, part, parent ^ part] if g in clusters]
            if done != 3:
                listed, new = listed + self.in_order(new), []
        return (listed + self.in_order(new))[:PLACES]

    def tree(self, rng, old: list | None = None) -> list[tuple[int, int]]:
        """A random tree, or an old one that is changed from a random split on. Later splits stay where they still fit."""
        old = old or []
        change, clusters, splits = int(rng.integers(len(old) + 1)) if old else 0, {self.full}, []
        while len(splits) < 8:
            step = len(splits)
            parent, part = old[step] if step < len(old) and step != change and old[step][0] in clusters else self.split(rng, clusters)
            if not parent:
                break
            clusters ^= {parent, part, parent ^ part}
            splits.append((parent, part))
        return splits

    def split(self, rng, clusters: set[int]) -> tuple[int, int]:
        open_ones = sorted(c for c in clusters if c.bit_count() > 1)
        if not open_ones:
            return 0, 0
        parent = open_ones[rng.integers(len(open_ones))]
        bits, part = [1 << b for b in range(len(self.sizes)) if parent >> b & 1], 0
        while part in (0, parent):
            part = sum(b for b, take in zip(bits, rng.random(len(bits)) < rng.choice([0.2, 0.5])) if take)
        return parent, part


def climb(start, change, value, rng, steps: int) -> tuple[float, object]:
    """Take a random change if it is no worse. Now and then a slightly worse one, so that the search does not stay on a small hill."""
    now = start
    score = best = value(now)
    kept = now
    for step in range(steps):
        tried = change(now)
        new = value(tried)
        if new >= score - 0.01 * (1 - step / steps) * rng.random():
            now, score = tried, new
        if score > best:
            best, kept = score, now
    return best, kept


def whole_pieces(types: tuple, failing: int, singles: int = 0) -> Pieces:
    others = failing - sum(types)
    return Pieces(types, [*range(len(types)), *[-1] * (1 + singles)], [*types, others - singles, *[1] * singles])


def two_trees(types: tuple, failing: int, seed: int, restarts: int, steps: int) -> tuple[float, list[int], Pieces]:
    """m23 and m40: the best pair of trees that a random search finds."""
    rng, best = np.random.default_rng([71, seed]), (-1.0, None)
    pieces = whole_pieces(types, failing, singles=max(2, 8 - len(types)))

    def merged(pair):
        return in_turn([pieces.tree_list(tree) for tree in pair], pieces.overlap)

    def change(pair):
        which = rng.integers(2)
        return [pieces.tree(rng, tree) if i == which else tree for i, tree in enumerate(pair)]

    for _ in range(restarts):
        found = climb([pieces.tree(rng), pieces.tree(rng)], change, lambda pair: pieces.score(merged(pair)), rng, steps)
        best = max(best, (found[0], merged(found[1])), key=lambda f: f[0])
    return *best, pieces


def tree_limit(types: tuple, failing: int) -> float:
    """No list made of trees passes this: a group's overlaps add up to at most 1, and the first group holds at least half of the failing drives."""
    first = min(1.0, sum(types) / -(-failing // 2))
    return sum(min(len(types), first + k) for k in range(PLACES)) / PLACES / len(types)


def any_order(types: tuple) -> float:
    """B7-pool: the types alone at the first places. No list passes it, because a group's overlaps with all types add up to at most 1."""
    return sum(min(len(types), k) for k in range(1, PLACES + 1)) / PLACES / len(types)


# ---------------------------------------------------------------- check: may a list that splits types or moves single drives do better?

def loose_pieces(types: tuple, failing: int, rng, pieces: int = 13) -> Pieces:
    """Types and other drives cut at random into smaller pieces, single drives among them."""
    parts = [(t, size) for t, size in enumerate(types)] + [(-1, failing - sum(types))]
    while len(parts) < pieces:
        at = int(rng.integers(len(parts)))
        owner, size = parts[at]
        if size > 1:
            cut = int(rng.choice([1, size // 2, rng.integers(1, size)]))
            parts[at:at + 1] = [(owner, cut), (owner, size - cut)]
    return Pieces(types, [owner for owner, _ in parts], [size for _, size in parts])


def split_search(shape: str, types: tuple, failing: int, restarts: int, steps: int) -> float:
    rng, best = np.random.default_rng([71, 2, len(shape)]), -1.0
    for _ in range(restarts):
        pieces = loose_pieces(types, failing, rng)
        if shape == "overlapping":
            found = climb(rng.integers(1, pieces.full + 1, size=PLACES), lambda groups: flipped(groups, len(pieces.sizes), rng),
                          lambda groups: pieces.score(covering(pieces, groups)), rng, steps)
        elif shape == "tree":
            found = climb(pieces.tree(rng), lambda tree: pieces.tree(rng, tree), lambda tree: pieces.score(pieces.tree_list(tree)), rng, steps)
        else:
            found = climb(rng.integers(PLACES, size=len(pieces.sizes)), lambda at: moved(at, rng), lambda at: pieces.score(placed(pieces, at)), rng, steps)
        best = max(best, found[0])
    return best


def moved(places: np.ndarray, rng) -> np.ndarray:
    changed = places.copy()
    changed[rng.integers(len(changed), size=rng.integers(1, 3))] = rng.integers(PLACES)
    return changed


def flipped(groups: np.ndarray, pieces: int, rng) -> np.ndarray:
    changed = groups.copy()
    changed[rng.integers(PLACES)] ^= sum(1 << int(b) for b in set(rng.integers(pieces, size=rng.integers(1, 4)).tolist()))
    return changed


def covering(pieces: Pieces, groups: np.ndarray) -> list[int]:
    """Drives that no group holds go to the largest group."""
    ranked = pieces.in_order([g for g in dict.fromkeys(groups.tolist()) if g] or [pieces.full])
    ranked[0] |= pieces.full & ~int(np.bitwise_or.reduce(ranked))
    return pieces.in_order(list(dict.fromkeys(ranked)))


def placed(pieces: Pieces, places: np.ndarray) -> list[int]:
    return pieces.in_order([sum(1 << int(i) for i in np.flatnonzero(places == g)) for g in np.unique(places)])


# ---------------------------------------------------------------- the softer number: ten causes, a perfect signal, each row's own steps

def ten_causes(types: tuple, failing: int, parts: int | None = None) -> list[int]:
    parts = PLACES - len(types) if parts is None else parts
    return [*types, *(len(part) for part in np.array_split(np.arange(failing - sum(types)), parts))]


def one_group_each(types: tuple, causes: list[int]) -> float:
    ends = np.cumsum([0, *causes]).tolist()
    return study_score(sorted((frozenset(range(a, b)) for a, b in zip(ends, ends[1:])), key=len, reverse=True), types)


def recipe_list(causes: list[int], drives: int, rng, whiten: bool, noise: float) -> list[frozenset]:
    """The recipe on one feature for each cause. Drives that did not fail have none. The noise only breaks ties."""
    kind = np.repeat(np.arange(len(causes) + 1), [*causes, drives - sum(causes)])
    failing = kind < len(causes)
    features = recipe.standardise(np.eye(len(causes) + 1)[kind][:, :-1])
    if whiten:
        features = recipe.standardise(recipe.embed("m03", features, failing, len(causes), 0, 0))
    axes = recipe.axes_from(features + rng.normal(0, noise, features.shape), failing, list(range(drives)), "made up")
    return [frozenset(axis["rollouts"]) for axis in axes[:PLACES]]


def jaccard(a: frozenset, b: frozenset) -> float:
    return len(a & b) / len(a | b)


def softer_trees(types: tuple, failing: int, drives: int, runs: int, noise: float = 1e-4) -> dict:
    causes, rng, scores = ten_causes(types, failing), np.random.default_rng([71, 1]), {"one tree": [], "two trees": [], "B3-behaviour": []}
    for _ in range(runs):
        first, second = (recipe_list(causes, drives, rng, True, noise) for _ in range(2))
        scores["one tree"].append(study_score(first, types))
        scores["two trees"].append(study_score(in_turn([first, second], jaccard), types))
        scores["B3-behaviour"].append(study_score(recipe_list(causes, drives, rng, False, noise), types))
    return {name: {"mean": float(np.mean(s)), "middle 95%": np.quantile(s, [0.025, 0.975]).tolist()} for name, s in scores.items()}


def any_tree_of_causes(types: tuple, failing: int, restarts: int = 6, steps: int = 4000) -> list[float]:
    """The lowest and the highest score that a random search finds among all trees of the ten causes."""
    causes, rng = ten_causes(types, failing), np.random.default_rng([71, 3])
    pieces = Pieces(types, [*range(len(types)), *[-1] * (len(causes) - len(types))], causes)
    return [sign * max(climb(pieces.tree(rng), lambda tree: pieces.tree(rng, tree), lambda tree: sign * pieces.score(pieces.tree_list(tree)),
                             rng, steps)[0] for _ in range(restarts)) for sign in (-1, 1)]


# ---------------------------------------------------------------- the parts of the run

def ceilings_of(types: tuple, failing: int, restarts: int, steps: int) -> dict:
    separate, groups = separate_list(types, failing)
    tree, listed = Tree(types, failing).best_list()
    overlapping, over = overlapping_list(types, failing)
    pair, merged, pieces = two_trees(types, failing, 0, restarts, steps)
    assert abs(study_score(as_sets(groups, types, failing), types) - separate) < 1e-9 and abs(study_score(listed, types) - tree) < 1e-9
    return {"separate": separate, "tree": tree, "two trees": pair, "overlapping": overlapping, "free": any_order(types),
            "limit for two trees": tree_limit(types, failing), "limit for overlapping": overlapping_limit(types, failing),
            "lists, group sizes": {"separate": [len(s) for s in as_sets(groups, types, failing)], "tree": [len(g) for g in listed],
                                   "two trees": [int(pieces.total[g]) for g in merged], "overlapping": [len(s) for s in as_sets(over, types, failing)]}}


def overlapping_limit(types: tuple, failing: int) -> float:
    """Thirteen groups that cover everything: the largest holds at least a thirteenth of the drives, and it comes first."""
    first = min(1.0, sum(types) / -(-failing // LOG_GROUPS))
    return sum(min(len(types), first + k) for k in range(PLACES)) / PLACES / len(types)


def part_ceilings() -> dict:
    return {pool: ceilings_of(types, failing, 16, 25000) | {"separate, exact": separate_exact(types, failing)}
            for pool, (types, failing, _) in POOLS.items()}


def allowed_sizes(count: int) -> list[tuple]:
    """TF++: every mix of 1 and the limit, and random sizes between."""
    rng = np.random.default_rng([71, 4])
    corners = [tuple(limit if bits >> i & 1 else 1 for i, limit in enumerate(TFPP_LIMITS)) for bits in range(1 << len(TFPP_LIMITS))]
    return corners + [tuple(int(rng.integers(1, limit + 1)) for limit in TFPP_LIMITS) for _ in range(count)]


def span(values: list[float]) -> list[float]:
    return [min(values), max(values)]


def tfpp_separate(types: tuple) -> float:
    return separate_exact(types, TFPP_FAILING)


def part_tfpp_separate() -> list[float]:
    with Pool(2) as pool:
        return pool.map(tfpp_separate, allowed_sizes(136), chunksize=5)


def part_tfpp() -> dict:
    sizes, separate = allowed_sizes(136), json.loads(RESULTS.read_text())["tfpp-separate"]
    few = sizes[:64:9] + sizes[64:80]
    found = {"separate": separate, "overlapping": [max(overlapping_list(s, TFPP_FAILING)[0], one) for s, one in zip(sizes, separate)],
             "tree": [Tree(s, TFPP_FAILING).best_list()[0] for s in sizes], "two trees": [two_trees(s, TFPP_FAILING, 0, 3, 4000)[0] for s in few]}
    soft = [one_group_each(s, ten_causes(s, TFPP_FAILING)) for s in sizes]
    trees = [softer_trees(s, TFPP_FAILING, TFPP_DRIVES, 60) for s in few]
    lead = {"ceiling": span([a - b for a, b in zip(found["separate"], found["tree"])]),
            "softer number": span([one_group_each(s, ten_causes(s, TFPP_FAILING)) - t["one tree"]["mean"] for s, t in zip(few, trees)])}
    return {"one separate list minus one tree, same sizes": lead, "sizes tried": len(sizes), "sizes tried for two trees and softer trees": len(few),
            "free": any_order(TFPP_LIMITS),
            **{shape: span(values) for shape, values in found.items()}, "softer": {"one group each": span(soft), "free": 0.55,
            **{name: span([t[name]["mean"] for t in trees]) for name in trees[0]}}}


def part_softer() -> dict:
    out = {}
    for pool, (types, failing, drives) in POOLS.items():
        out[pool] = {"causes": ten_causes(types, failing), "one group each": one_group_each(types, ten_causes(types, failing)), "free": 0.55,
                     "one group each, by number of other causes": {parts: one_group_each(types, ten_causes(types, failing, parts))
                                                                   for parts in range(1, PLACES + 1 - len(types))},
                     **softer_trees(types, failing, drives, 1000), "lowest and highest of any tree": any_tree_of_causes(types, failing),
                     "noise ten times larger, 200 runs": softer_trees(types, failing, drives, 200, 1e-3)}
    return out


def part_split() -> dict:
    shapes = ("tree", "separate", "overlapping")
    return {pool: {shape: split_search(shape, types, failing, 40, 3000) for shape in shapes} for pool, (types, failing, _) in POOLS.items()}


def part_d67() -> list[dict]:
    d67 = load("d71_d67", "results/h21/d67-rule-by-pool-size/run.py")
    printed, rows = json.loads((REPO / "results/h21/d67-rule-by-pool-size/results.json").read_text()), []
    for row, shape in enumerate(d67.GRID):
        gaps = []
        for attempt in range(5):
            model, units = d67.made_up_pool(np.random.default_rng([67, 3, row, attempt]), *shape)
            types = tuple(sum(r["failed"] and r["practice_gaps"] == [unit] for r in model.routes) for unit in units)
            gaps.append((separate_list(types, shape[2])[0], Tree(types, shape[2]).best_list()[0]))
        separate, tree = np.mean(gaps, axis=0).tolist()
        rows.append({"types, pairs, failing": shape[:3], "separate": separate, "tree": tree, "gap": separate - tree,
                     "D67's mean lead without a link": printed[str(row)]["A"]["mean_lead"]})
    return rows


PARTS = {"ceilings": part_ceilings, "tfpp-separate": part_tfpp_separate, "tfpp": part_tfpp, "softer": part_softer, "split": part_split, "d67": part_d67}


def far_apart(values: dict) -> dict:
    spread = {"all eight": np.ptp(list(values.values())), "without B7-pool": np.ptp([v for row, v in values.items() if row != "B7-pool"])}
    return {rows: ["far apart" if gap > 0.10 else "close", float(gap)] for rows, gap in spread.items()}


def part_read(found: dict) -> dict:
    softer_key = {"separate": "one group each", "overlapping": "one group each", "free": "free", "tree": "one tree", "two trees": "two trees"}
    words = {}
    for pool in POOLS:
        ceiling = {row: found["ceilings"][pool][shape] for row, shape in ROWS.items()}
        soft = {row: found["softer"][pool]["B3-behaviour" if row == "B3-behaviour" else softer_key[shape]] for row, shape in ROWS.items()}
        soft = {row: v["mean"] if isinstance(v, dict) else v for row, v in soft.items()}
        words[pool] = {"ceilings": far_apart(ceiling), "softer numbers": far_apart(soft)}
        for row in ROWS:
            print(f"{pool:9} {row:14} ceiling {ceiling[row]:.3f}  softer {soft[row]:.3f}")
    gaps, leads = zip(*((r["gap"], r["D67's mean lead without a link"]) for r in found["d67"]))
    same = [bool(g > 0) == bool(lead > 0) for g, lead in zip(gaps, leads)]
    ranks = float(spearmanr(gaps, leads)[0])
    words["D67"] = {"signs that agree, of 9": sum(same), "rank correlation": ranks, "word": "explains" if all(same) and ranks >= 0.8 else "does not explain"}
    return words


def main() -> None:
    part = sys.argv[1]
    found = json.loads(RESULTS.read_text()) if RESULTS.exists() else {}
    if part == "read":
        found["words"] = part_read(found)
        print(json.dumps(found["words"], indent=1))
    else:
        found[part] = PARTS[part]()
        print(json.dumps(found[part], indent=1))
    RESULTS.write_text(json.dumps(found, indent=1) + "\n")


if __name__ == "__main__":
    main()
