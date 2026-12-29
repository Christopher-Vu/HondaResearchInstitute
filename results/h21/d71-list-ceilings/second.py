"""D71, second program by a second writer: the ceilings and softer numbers again, by other ways. It does not import run.py.

Plan: "Second check by a second writer" in docs/research/experiments/d71-list-ceilings/protocol.md (5af381a1), committed before this file.
No list of a real method is opened or scored. Only sizes that are printed in public files are used.

    OMP_NUM_THREADS=1 PYTHONPATH=src python results/h21/d71-list-ceilings/second.py PART

PART is small, small-trees, separate, tree, equal, infraction, softer, tfpp, tfpp-softer or d67. Each adds its numbers to second.json.
"""
from __future__ import annotations

import importlib.util
import json
import sys
from functools import lru_cache
from itertools import groupby, permutations, product
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
RESULTS = HERE / "second.json"
TEN, CUTS = 10, (2, 3, 5, 6, 7, 8, 9, 10, 11, 12)
SIMLINGO, UNIAD = ((46, 24, 22, 17, 13, 7, 6), 357, 1185), ((16, 11), 837, 1198)
TFPP_LIMITS, TFPP_FAILING, TFPP_DRIVES = (60, 23, 15, 30, 10, 30), 230, 1071


def load(name: str, path: str):
    spec = importlib.util.spec_from_file_location(name, REPO / path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


recipe = load("d71b_cache_methods", "docs/research/experiments/f2d-dev-simlingo/cache_methods.py")


def score(sets: list, kinds: list[int], places: int = TEN) -> float:
    """The study's score, written again. A group and a type are bit masks over drives. A list keeps its last best if it has under ten groups."""
    total, best = 0.0, [0.0] * len(kinds)
    kept = list(dict.fromkeys(sets))[:places]
    for place in range(places):
        if place < len(kept):
            best = [max(b, (kept[place] & kind).bit_count() / (kept[place] | kind).bit_count()) for b, kind in zip(best, kinds)]
        total += sum(best)
    return total / places / len(kinds)


def masks_of(types: tuple) -> list[int]:
    kinds, at = [], 0
    for size in types:
        kinds.append((1 << size) - 1 << at)
        at += size
    return kinds


# ---------------------------------------------------------------- small pools: every list, as real sets of drives

def set_partitions(items: list[int]):
    if not items:
        yield []
        return
    for parts in set_partitions(items[1:]):
        yield [items[0], *parts]
        for i, part in enumerate(parts):
            yield [*parts[:i], part | items[0], *parts[i + 1:]]


def tie_orders(groups: list[int], kinds: list[int]):
    """All orders of groups that tie in size, for groups that are already sorted by size. Groups that look alike to the score are swapped once."""
    classes = [list(same) for _, same in groupby(groups, key=int.bit_count)]
    look = lambda g: tuple((g & kind).bit_count() for kind in kinds)
    choices = [list({tuple(map(look, order)): order for order in permutations(same)}.values()) if len(same) < 6 else [sorted(same, key=look, reverse=True)]
               for same in classes]
    for order in product(*choices):
        yield [g for part in order for g in part]


def small_separate(types: tuple, failing: int, may_stay_out: bool, places: int = TEN) -> float:
    """Every way to put the drives into groups. With may_stay_out one extra mark is dealt too, and the group that gets it is not listed."""
    kinds, mark, best, seen = masks_of(types), 1 << failing, 0.0, set()
    for parts in set_partitions([1 << d for d in range(failing + may_stay_out)]):
        listed = sorted((p for p in parts if not p & mark), key=int.bit_count, reverse=True)
        looks = tuple(sorted(tuple((g & kind).bit_count() for kind in [*kinds, (1 << failing) - 1]) for g in listed))
        if len(listed) <= places and looks not in seen:
            seen.add(looks)
            best = max([best, *(score(order, kinds, places) for order in tie_orders(listed, kinds))])
    return best


def merge_histories(clusters: tuple):
    """Every order in which the clusters can be merged two by two, as the list of partitions from one cluster up to all single drives."""
    if len(clusters) == 1:
        yield [clusters]
        return
    for i in range(len(clusters)):
        for j in range(i):
            rest = tuple(c for k, c in enumerate(clusters) if k not in (i, j))
            for later in merge_histories((*rest, clusters[i] | clusters[j])):
                yield [*later, clusters]


@lru_cache(None)
def tree_lists(failing: int) -> list[tuple]:
    """The recipe's own cuts (axes_from_partitions) on every tree. Each list comes as one tuple of groups for each cut."""
    ids, found = [str(d) for d in range(failing)], set()
    for history in merge_histories(tuple(1 << d for d in range(failing))):
        partition = lambda k: np.array([next(i for i, c in enumerate(history[k - 1]) if c >> d & 1) for d in range(failing)])
        axes = recipe.axes_from_partitions(partition, np.ones(failing, bool), ids, "tree")[:TEN + 3]
        by_cut = groupby(axes, key=lambda axis: axis["name"].split(" group")[0])
        found.add(tuple(tuple(sum(1 << int(d) for d in axis["rollouts"]) for axis in cut) for _, cut in by_cut))
    return sorted(found)


def all_orders(cuts: tuple, kinds: list[int]):
    for order in product(*(list(tie_orders(list(cut), kinds)) for cut in cuts)):
        yield [g for part in order for g in part]


def small_tree(types: tuple, failing: int) -> float:
    kinds = masks_of(types)
    return max(score(order, kinds) for cuts in tree_lists(failing) for order in all_orders(cuts, kinds))


def drives_swapped(kinds: list[int], failing: int) -> list[list[int]]:
    """For each way to swap drives of the same kind: where each group goes. The score does not see such a swap, so one tree of each family is enough."""
    rest = (1 << failing) - 1 - sum(kinds)
    inside = [[d for d in range(failing) if kind >> d & 1] for kind in [*kinds, rest]]
    images = []
    for swap in product(*(permutations(drives) for drives in inside)):
        to = dict(zip(sum(inside, []), sum(map(list, swap), [])))
        images.append([sum(1 << to[d] for d in range(failing) if g >> d & 1) for g in range(1 << failing)])
    return images


def small_two_trees(types: tuple, failing: int) -> float:
    """Every pair of trees, merged by m23's rule: first of each, second of each, and no group with an overlap of 0.8 or more with a kept one."""
    kinds, every = masks_of(types), np.arange(1 << failing)
    common = np.array([[(a & b).bit_count() / max(1, (a | b).bit_count()) for b in every.tolist()] for a in every.tolist()])
    level = np.array([[(a & kind).bit_count() / (a | kind).bit_count() for a in every.tolist()] for kind in kinds])
    lists = sorted({tuple((*order, *[0] * TEN)[:TEN]) for cuts in tree_lists(failing) for order in all_orders(cuts, [1 << d for d in range(failing)])})
    lists, best = np.array(lists), 0.0
    images = drives_swapped(kinds, failing)
    for first in (row for row in lists.tolist() if all(row <= [image[g] for g in row] for image in images)):
        kept, count = np.zeros((len(lists), TEN), int), np.zeros(len(lists), int)
        for place in range(TEN):
            for groups in (np.full(len(lists), first[place]), lists[:, place]):
                fresh = (groups > 0) & (count < TEN) & (common[groups[:, None], kept].max(1) < 0.8)
                kept[np.flatnonzero(fresh), count[fresh]] = groups[fresh]
                count += fresh
        best = max(best, float(np.maximum.accumulate(level[:, kept], axis=2).mean(axis=(0, 2)).max()))
    return best


def small_overlapping(types: tuple, failing: int) -> float:
    """Every list of at most ten groups in size order that covers all drives. A drive may be in several groups."""
    kinds, full = masks_of(types), (1 << failing) - 1
    level = {g: tuple((g & kind).bit_count() / (g | kind).bit_count() for kind in kinds) for g in range(1, full + 1)}

    @lru_cache(None)
    def rest(place: int, largest: int, covered: int, best: tuple) -> float:
        end = (TEN - place) * sum(best) if covered == full else -1.0
        if place == TEN or sum(best) == len(kinds) and covered == full:
            return end
        for g, now in level.items():
            if g.bit_count() <= largest:
                then = tuple(map(max, best, now))
                end = max(end, sum(then) + rest(place + 1, g.bit_count(), covered | g, then))
        return end

    return rest(0, failing, 0, (0.0,) * len(kinds)) / TEN / len(kinds)


def on_pools(search, pools: list, *more) -> dict:
    return {str(pool): search(*pool, *more) for pool in pools}


def on_pools(search, pools: list, *more) -> dict:
    return {str(pool): search(*pool, *more) for pool in pools}


def part_small() -> dict:
    """Ten places are more than so few drives can fill, so the separate lists are also tried with three and four places."""
    pools, tight = [((3,), 8), ((2, 1), 8), ((3, 2), 8), ((2, 2, 1), 7)], {}
    for places in (3, 4):
        for types, failing in pools:
            tight[f"{types}, {failing}, {places} places"] = {
                "all placed": small_separate(types, failing, False, places), "drives may stay out": small_separate(types, failing, True, places),
                "types whole, all placed": float(whole_types(types, failing, places)[0]), "types whole, may stay out": float(whole_types(types, failing, places)[-1]),
                "limit, all placed": float(price_limit(types, failing, price_sets(types), places)[0])}
    return {"separate, ten places": on_pools(small_separate, pools, False), "separate, few places": tight,
            "overlapping": on_pools(small_overlapping, [((2,), 5), ((2, 1), 5), ((1, 1), 5), ((2, 2), 5)])}


def part_small_trees() -> dict:
    return {"one tree": on_pools(small_tree, [((2,), 6), ((2, 1), 6), ((3,), 7), ((2, 1), 7), ((3, 2), 7), ((2, 2, 1), 7)]),
            "two trees": on_pools(small_two_trees, [((2,), 5), ((2, 1), 5), ((1, 1), 5), ((2, 2), 5), ((3,), 6)])}


# ---------------------------------------------------------------- real sizes, separate lists: a limit with prices, and a walk with whole types

def paid(weight: int, failing: int, T: np.ndarray, own: np.ndarray) -> np.ndarray:
    """[s, d]: the most that a group of s drives earns at this place if d of them belong to types. The drives that pay most go in first."""
    sizes = np.arange(failing + 1)
    gain = weight / np.maximum(T[None], np.maximum(sizes, 1)[:, None]) - own / T
    order = np.argsort(-gain, axis=1)
    gain, room = np.take_along_axis(gain, order, 1), T[order]
    before = np.cumsum(room, axis=1) - room
    taken = np.clip(np.arange(int(T.sum()) + 1)[None, :, None] - before[:, None, :], 0, room[:, None, :])
    return (gain[:, None, :] * taken).sum(2)


def price_limit(types: tuple, failing: int, prices: list, places: int = TEN) -> np.ndarray:
    """[m]: no separate list in size order that leaves m or fewer other drives out scores more than this. Types may be split in any way.

    A group of s drives with a of them from a type of T overlaps it by at most a / max(T, s), and a type's best overlap so far is at most the sum
    of its overlaps so far. So a list earns at most the sum of (11 - place) * a / max(T, s). That each type's drives are dealt only once becomes
    a price: all drives of a type together cost its price, and the price is handed back at the start. Every set of prices gives a limit for each
    size of the first group, and the lowest one counts. The other drives are counted one by one."""
    T, others = np.array(types, float), failing - sum(types)
    limit = np.full((failing + 1, others + 1), np.inf)
    for own in prices:
        after = np.full((failing + 1, others + 1), -np.inf)
        after[:, 0] = 0
        for place in range(1, places + 1)[::-1]:
            earned, now = paid(places + 1 - place, failing, T, own), np.full_like(after, -np.inf)
            now[0] = after[0]
            for s in range(1, failing + 1):
                for d in range(max(0, s - others), min(sum(types), s) + 1):
                    np.maximum(now[s, s - d:], earned[s, d] + after[s, :others + 1 - s + d], out=now[s, s - d:])
            after = np.maximum.accumulate(now, axis=0)
        limit = np.minimum(limit, own.sum() + now)
    return np.maximum.accumulate(limit.max(0)[::-1]) / places / len(T)


def price_sets(types: tuple) -> list[np.ndarray]:
    """The same price for all types, or a higher one for the large types."""
    T = np.array(types)
    return [np.full(len(T), float(c)) for c in range(11)] + [c + e * (T >= edge) for edge in sorted(set(types))[len(set(types)) // 2:] for e in (1.0, 2.0, 3.0, 5.0, 7.0)
                                                            for c in range(4)]


def whole_types(types: tuple, failing: int, places: int = TEN) -> np.ndarray:
    """[m]: the ceiling of separate lists in size order if types stay whole and m or fewer other drives stay out. The walk goes from the last place
    to the first and keeps, for each set of types and number of other drives that are still to come, the best sum."""
    others, sets = failing - sum(types), 1 << len(types)
    size = [sum(T for t, T in enumerate(types) if held >> t & 1) for held in range(sets)]
    after = np.full((sets, failing + 1, others + 1), -np.inf)
    after[0, :, 0] = 0
    for place in range(1, places + 1)[::-1]:
        now = np.full_like(after, -np.inf)
        now[:, 0] = after[:, 0]
        for left, held in ((left, held) for left in range(sets) for held in range(left + 1) if held & left == held):
            for o in range(not held, others + 1):
                s = size[held] + o
                np.maximum(now[left, s, o:], (places + 1 - place) * size[held] / s + after[left ^ held, s, :others + 1 - o], out=now[left, s, o:])
        after = np.maximum.accumulate(now, axis=1)
    return np.maximum.accumulate(after[-1, failing][::-1]) / places / len(types)


def part_separate() -> dict:
    found = {}
    for pool, (types, failing, _) in {"SimLingo": SIMLINGO, "UniAD": UNIAD}.items():
        walk, limit = whole_types(types, failing), price_limit(types, failing, price_sets(types))
        found[pool] = {"all placed, types whole": walk[0], "all placed, limit for every list": limit[0], "1 left out, limit": limit[1],
                       "15 left out, limit": limit[15], "most drives left out with the same limit": int(np.sum(limit <= walk[0] + 1e-9)) - 1,
                       "fewest left out for a higher score, types whole": int(np.sum(walk <= walk[0] + 1e-9)), "all other drives out": walk[-1]}
    return found


# ---------------------------------------------------------------- real sizes, one tree: walk through all partitions of the blocks

class Blocks:
    """Blocks of drives that stay whole. A block is a type, a piece of a type (owner = its type) or other drives (owner -1)."""

    def __init__(self, types: tuple, blocks: list[tuple[int, int]], equal_costs: bool = False):
        self.types, self.equal, self.full = types, equal_costs, (1 << len(blocks)) - 1
        self.total = [sum(size for i, (_, size) in enumerate(blocks) if mask >> i & 1) for mask in range(self.full + 1)]
        held = [[sum(size for i, (owner, size) in enumerate(blocks) if owner == t and mask >> i & 1) for t in range(len(types))]
                for mask in range(self.full + 1)]
        self.level = [tuple(h / (T + self.total[mask] - h) for h, T in zip(held[mask], types)) for mask in range(self.full + 1)]

    @lru_cache(None)
    def finer(self, partition: tuple, more: int) -> frozenset:
        """All partitions with `more` clusters more that lie inside this one."""
        if not more:
            return frozenset([partition])
        once = set()
        for i, whole in enumerate(partition):
            low = whole & -whole
            part = (whole - 1) & whole
            while part:
                if part & low:
                    once.add(tuple(sorted((*partition[:i], *partition[i + 1:], part, whole ^ part))))
                part = (part - 1) & whole
        return frozenset(once) if more == 1 else frozenset(q for p in once for q in self.finer(p, more - 1))

    def next_partitions(self, partition: tuple, step: int):
        """The partition at the next cut. With equal costs a cut may show nothing new, and then a later cut shows more clusters at once."""
        cut, before = CUTS[step], CUTS[step - 1] if step else 1
        yield from self.finer(partition, cut - len(partition)) if not self.equal else ()
        if self.equal:
            yield partition
            for clusters in range(before + 1, min(cut, self.full.bit_count()) + 1):
                yield from self.finer(partition, clusters - len(partition))

    def orders(self, new: list[int]):
        """New groups by size. Ties in every order."""
        classes = [list(same) for _, same in groupby(sorted(new, key=lambda g: -self.total[g]), key=lambda g: self.total[g])]
        return ([g for part in order for g in part] for order in product(*(permutations(same) for same in classes)))

    @lru_cache(None)
    def value(self, partition: tuple, place: int, step: int, best: tuple) -> float:
        blocks = self.full.bit_count()
        if place == TEN or step == len(CUTS) or len(partition) == blocks or not self.equal and CUTS[step] > blocks:
            return (TEN - place) * sum(best)
        old, top = set(partition) if step else set(), 0.0
        for finer in self.next_partitions(partition, step):
            new = [g for g in finer if g not in old]
            top = max(top, max(self.shown(order, finer, place, step, best) for order in self.orders(new)))
        return top

    def shown(self, order: list[int], partition: tuple, place: int, step: int, best: tuple) -> float:
        earned = 0.0
        for g in order[:TEN - place]:
            best = tuple(map(max, best, self.level[g]))
            earned += sum(best)
        return earned + self.value(partition, min(TEN, place + len(order)), step + 1, best)

    def ceiling(self) -> float:
        return self.value((self.full,), 0, 0, (0.0,) * len(self.types)) / TEN / len(self.types)


def tree_ceiling(types: tuple, failing: int, pieces: list[int] = (), split: dict | None = None, equal_costs: bool = False) -> float:
    """`pieces` are cut off from the other drives. `split` gives, for a type, how many of its drives form a block of their own."""
    split, blocks = split or {}, []
    for t, size in enumerate(types):
        blocks += [(t, split[t]), (t, size - split[t])] if t in split else [(t, size)]
    others = [*pieces, failing - sum(types) - sum(pieces)]
    return Blocks(types, [*blocks, *((-1, size) for size in others if size)], equal_costs).ceiling()


def part_tree() -> dict:
    """UniAD: every cut of the other drives in two, and types in two pieces beside a coarse cut. SimLingo: cuts of the other drives in two."""
    types, failing, _ = UNIAD
    uniad = {"other drives whole": tree_ceiling(types, failing), "other drives in two, every cut": max(tree_ceiling(types, failing, [x]) for x in range(1, 406)),
             "types in two pieces, others in two": max(tree_ceiling(types, failing, [x], {0: a, 1: b}) for a in (1, 5, 8) for b in (1, 5) for x in (1, 11, 16, 27, 200, 405)),
             "one type in two pieces, others in three": max(tree_ceiling(types, failing, [x, y], {t: a}) for t in (0, 1) for a in (1, 5) for x, y in ((1, 1), (11, 16), (27, 270), (270, 270)))}
    types, failing, _ = SIMLINGO
    cuts = range(1, 112, 3)
    return {"UniAD": uniad, "SimLingo": {"other drives whole": tree_ceiling(types, failing), "other drives in two, 37 cuts": max(tree_ceiling(types, failing, [x]) for x in cuts),
                                        "a type in two pieces, others whole": max(tree_ceiling(types, failing, [], {t: types[t] // 2}) for t in range(len(types)))}}


def part_equal() -> dict:
    """The tree's ceiling if merges may cost exactly the same, so that a cut may skip a step."""
    return {pool: {"other drives whole": tree_ceiling(types, failing, equal_costs=True)} for pool, (types, failing, _) in {"SimLingo": SIMLINGO, "UniAD": UNIAD}.items()}


# ---------------------------------------------------------------- infraction log on UniAD: a limit for up to 13 groups

def infraction_limit(types: tuple, failing: int, groups: int) -> float:
    """Two types, `groups` groups in size order that cover everything, first ten count. Every size of the first three groups is tried. The groups
    after them are no larger than the third, so together they must be able to hold the rest. After the third place both types are taken as matched
    as well as groups of that size or less allow."""
    s = np.arange(1, failing + 1)
    fit = np.array([np.minimum(s, T) / np.maximum(s, T) for T in types])
    ever = np.maximum.accumulate(fit, axis=1)
    one = np.array([max(a / (size + types[0] - a) + min(size - a, types[1]) / (size + types[1] - min(size - a, types[1]))
                        for a in range(min(size, types[0]) + 1)) for size in s.tolist()])
    best = 0.0
    for third in range(1, failing + 1):
        second = s[third - 1:]
        first = np.maximum(second, failing - second - (groups - 2) * third)
        b1 = one[first - 1]
        two = np.maximum(fit[:, first - 1], fit[:, second - 1])
        b2 = np.minimum(b1 + one[second - 1], two.sum(0))
        b3 = np.minimum(b2 + one[third - 1], np.maximum(two, fit[:, [third - 1]]).sum(0))
        end = np.maximum(two, ever[:, [third - 1]]).sum(0)
        rest = sum(np.minimum(b3 + more, end) for more in range(1, TEN - 2))
        best = max(best, float((b1 + b2 + b3 + rest).max()))
    return best / TEN / len(types)


def infraction_list(types: tuple, failing: int, groups: int) -> float:
    """First group: all types and the other drives that do not fit into the last groups. Then each type alone. Then small groups of other drives."""
    others, least = failing - sum(types), min(types)
    first = failing - (groups - len(types) - 1) * least
    assert others >= (groups - len(types) - 1) * least
    return sum((size / first * (t + 1) + TEN - 1 - t) / TEN for t, size in enumerate(sorted(types, reverse=True))) / len(types)


def part_infraction() -> dict:
    return {"UniAD": {f"{groups} groups": {"list found": infraction_list(UNIAD[0], UNIAD[1], groups), "limit": infraction_limit(UNIAD[0], UNIAD[1], groups)}
                      for groups in (10, 13)},
            "SimLingo": {f"{groups} groups": {"list found": infraction_list(SIMLINGO[0], SIMLINGO[1], groups)} for groups in (10, 13)}}


# ---------------------------------------------------------------- softer numbers: an own Ward tree on ten weighted points

def causes_of(types: tuple, failing: int) -> list[int]:
    rest, parts = failing - sum(types), TEN - len(types)
    return [*types, *(rest // parts + (i < rest % parts) for i in range(parts))]


def points(causes: list[int], drives: int, whiten: bool) -> np.ndarray:
    """Where the recipe puts each cause. Whitening (m03) divides by the full spread, B3-behaviour divides each feature by its own spread."""
    p = np.array(causes) / drives
    centred = np.eye(TEN) - p
    if not whiten:
        return centred / np.sqrt(p * (1 - p))
    values, vectors = np.linalg.eigh(np.diag(p) - np.outer(p, p))
    return centred @ vectors / np.sqrt(values)


def merge_costs(where: np.ndarray, weight: np.ndarray) -> np.ndarray:
    apart = ((where[:, None] - where[None]) ** 2).sum(2)
    cost = apart * weight[:, None] * weight[None] / (weight[:, None] + weight[None])
    return np.where(np.eye(len(where), dtype=bool), np.inf, cost)


def own_ward(where: np.ndarray, weight: np.ndarray) -> list[list[int]]:
    """Merges the cheapest pair until one is left. Gives the clusters (masks over causes) when there are 1, 2, 3 ... of them."""
    clusters, where, weight, levels = [1 << i for i in range(len(where))], where.copy(), weight.astype(float), []
    while True:
        levels.append(list(clusters))
        if len(clusters) == 1:
            return levels[::-1]
        a, b = sorted(np.unravel_index(np.argmin(merge_costs(where, weight)), (len(clusters),) * 2))
        where[a] = (where[a] * weight[a] + where[b] * weight[b]) / (weight[a] + weight[b])
        weight[a] += weight[b]
        clusters[a] |= clusters[b]
        clusters.pop(b)
        where, weight = np.delete(where, b, 0), np.delete(weight, b)


def drawn_tree(rng) -> list[list[int]]:
    clusters, levels = [1 << i for i in range(TEN)], []
    while len(clusters) > 1:
        levels.append(list(clusters))
        a, b = rng.choice(len(clusters), 2, replace=False)
        clusters = [c for i, c in enumerate(clusters) if i not in (a, b)] + [clusters[a] | clusters[b]]
    return [clusters, *levels[::-1]]


def cut_list(levels: list[list[int]], causes: list[int]) -> list[int]:
    size = lambda g: sum(c for i, c in enumerate(causes) if g >> i & 1)
    listed: list[int] = []
    for k in CUTS:
        if k <= len(levels):
            listed += [g for g in sorted(levels[k - 1], key=size, reverse=True) if g not in listed]
    return listed[:TEN]


def score_causes(groups: list[int], causes: list[int], count: int) -> float:
    """The score for lists whose groups are whole causes. The first `count` causes are the types."""
    size = {g: sum(c for i, c in enumerate(causes) if g >> i & 1) for g in groups}
    level = np.array([[causes[t] / size[g] if g >> t & 1 else 0.0 for t in range(count)] for g in groups])
    running = np.maximum.accumulate(level, axis=0)
    return float((running.sum() + (TEN - len(groups)) * running[-1].sum()) / TEN / count)


def merged(first: list[int], second: list[int], causes: list[int]) -> list[int]:
    size = lambda g: sum(c for i, c in enumerate(causes) if g >> i & 1)
    kept: list[int] = []
    for pair in zip(first, second):
        for g in pair:
            if len(kept) < TEN and all(size(g & k) / size(g | k) < 0.8 for k in kept):
                kept.append(g)
    return kept


def softer(types: tuple, failing: int, drives: int, runs: int, rng, noise: float = 1e-4) -> dict:
    causes = causes_of(types, failing)
    weight, count = np.array(causes), len(types)
    m03, b3 = points(causes, drives, True), points(causes, drives, False)
    shaken = lambda where: where + rng.normal(0, noise, where.shape) / np.sqrt(weight)[:, None]
    trees = [[cut_list(own_ward(shaken(m03), weight), causes) for _ in range(2)] for _ in range(runs)]
    largest_first = sorted((1 << i for i in range(TEN)), key=lambda g: -causes[g.bit_length() - 1])
    equal = merge_costs(m03, weight)[~np.eye(TEN, dtype=bool)]
    return {"one group each": score_causes(largest_first, causes, count), "one tree": float(np.mean([score_causes(t[0], causes, count) for t in trees])),
            "two trees": float(np.mean([score_causes(merged(*t, causes), causes, count) for t in trees])),
            "B3-behaviour": score_causes(cut_list(own_ward(shaken(b3), weight), causes), causes, count),
            "merges drawn at random": float(np.mean([score_causes(cut_list(drawn_tree(rng), causes), causes, count) for _ in range(runs)])),
            "costs exactly equal, so the cuts 2 to 9 show one group": score_causes([(1 << TEN) - 1, *largest_first][:TEN], causes, count),
            "first merge costs, largest over smallest minus 1": float(equal.max() / equal.min() - 1)}


def part_softer() -> dict:
    rng = np.random.default_rng([7102, 1])
    return {pool: softer(types, failing, drives, 3000, rng) for pool, (types, failing, drives) in {"SimLingo": SIMLINGO, "UniAD": UNIAD}.items()}


def tfpp_mixes(rng, count: int) -> list[tuple]:
    return [tuple(int(rng.integers(1, limit + 1)) for limit in TFPP_LIMITS) for _ in range(count)]


def part_tfpp() -> dict:
    """Ceilings on the 64 mixes of 1 and the limit and on 6 new random mixes."""
    corners = [tuple(limit if bits >> i & 1 else 1 for i, limit in enumerate(TFPP_LIMITS)) for bits in range(64)]
    mixes, top = [*corners, *tfpp_mixes(np.random.default_rng([7102, 2]), 6)], TFPP_LIMITS
    separate, trees = [float(whole_types(types, TFPP_FAILING)[0]) for types in mixes], [tree_ceiling(types, TFPP_FAILING) for types in mixes[::3]]
    return {"captions, ceiling": [min(separate), max(separate)], "captions, ceiling if all types have their limit": separate[63],
            "the same, limit for every list": float(price_limit(top, TFPP_FAILING, price_sets(top))[0]),
            "one tree, ceiling with other drives whole": [min(trees), max(trees)],
            "one tree, all types at their limit, best cut of the other drives in two": max(tree_ceiling(top, TFPP_FAILING, [x]) for x in range(1, 32))}


def part_tfpp_softer() -> dict:
    """Softer numbers on 200 new mixes, 40 trees each."""
    rng = np.random.default_rng([7102, 3])
    soft = [softer(types, TFPP_FAILING, TFPP_DRIVES, 40, rng) for types in tfpp_mixes(rng, 200)]
    lead = [now["one group each"] - now["one tree"] for now in soft]
    equal = [now["one group each"] - now["costs exactly equal, so the cuts 2 to 9 show one group"] for now in soft]
    return {"captions minus one tree": [min(lead), max(lead)], "mixes where one tree is ahead, of 200": sum(gap < 0 for gap in lead),
            "captions minus one tree with equal costs": [min(equal), max(equal)],
            **{name: [f([now[name] for now in soft]) for f in (min, max)] for name in ("one group each", "one tree", "two trees", "B3-behaviour")}}


# ---------------------------------------------------------------- D67's nine pool shapes

def part_d67() -> list[dict]:
    d67 = load("d71b_d67", "results/h21/d67-rule-by-pool-size/run.py")
    printed, rows = json.loads((REPO / "results/h21/d67-rule-by-pool-size/results.json").read_text()), []
    for row, shape in enumerate(d67.GRID):
        model, units = d67.made_up_pool(np.random.default_rng([67, 3, row, 0]), *shape)
        types = tuple(sum(r["failed"] and r["practice_gaps"] == [unit] for r in model.routes) for unit in units)
        first = sum(range(TEN - len(types), TEN)) / TEN / len(types)  # the other drives in one group, then each type
        gap = first - tree_ceiling(types, shape[2])
        rows.append({"shape": shape[:3], "gap, first made-up pool, others whole": gap, "D67's mean lead": printed[str(row)]["A"]["mean_lead"]})
    return rows + [{"signs that agree": sum((r["gap, first made-up pool, others whole"] > 0) == (r["D67's mean lead"] > 0) for r in rows)}]


PARTS = {"small": part_small, "small-trees": part_small_trees, "separate": part_separate, "tree": part_tree, "equal": part_equal, "infraction": part_infraction, "softer": part_softer,
         "tfpp": part_tfpp, "tfpp-softer": part_tfpp_softer, "d67": part_d67}


def main() -> None:
    part = sys.argv[1]
    found = json.loads(RESULTS.read_text()) if RESULTS.exists() else {}
    found[part] = PARTS[part]()
    print(json.dumps(found[part], indent=1))
    RESULTS.write_text(json.dumps(found, indent=1) + "\n")


if __name__ == "__main__":
    main()
