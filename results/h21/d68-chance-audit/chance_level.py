"""D68: the score that random groups would get, for the scores with which finders of failure groups are compared.

Plan: docs/research/experiments/d68-chance-audit/protocol.md. This file holds the plan's formulas and read_forms.py its reading rules. It
opens no file and holds no number from a paper. tests/test_d68_chance_level.py checks it against full enumeration and simulated deals.

A chance is a list of (value, probability) pairs in rising order: the best match of one list with one known group, when the members of the
known group lie at random in the pool that the method draws from.
"""
from __future__ import annotations

from bisect import bisect_right
from dataclasses import dataclass
from fractions import Fraction
from functools import lru_cache
from math import comb

import numpy as np
from scipy.stats import binom, hypergeom

DRAWS, GRID = 200_000, 1000
# Each score as (top, bottom) of a fraction, from the overlap x, the returned group's size n and the known group's size s. All rise with x.
# per_place divides by a fixed number, given in the place of s: by k when a group has fewer than k samples, or by the returned group's size
# when the best match is taken over the known groups.
SCORES = {"jaccard": lambda x, n, s: (x, n + s - x), "f1": lambda x, n, s: (2 * x, n + s), "precision": lambda x, n, s: (x, n),
          "per_place": lambda x, n, s: (x, s)}


@lru_cache(maxsize=None)
def two_lines(precision: Fraction, coverage: Fraction, places: int | None = None):
    """The score of a recovery rule with two lines. Both are reached when it is 1 or more. `places` is the fixed number that the precision
    divides by, None for the size of the group."""
    return lambda x, n, s: (x, max(precision * (places or n), coverage * s))


def scored(score, x: np.ndarray, n: int, s: int) -> np.ndarray:
    top, bottom = SCORES.get(score, score)(x, n, s)
    return np.divide(top, np.asarray(bottom, dtype=float))


@dataclass(frozen=True)
class Group:
    """A returned group, with the returned groups that lie inside it. Groups side by side share no sample."""
    size: int
    inside: tuple[Group, ...] = ()


def separate(sizes) -> tuple[Group, ...]:
    return tuple(Group(size) for size in sizes)


def all_sizes(groups) -> list[int]:
    return [size for group in groups for size in (group.size, *all_sizes(group.inside))]


def ways(groups, caps, most: int) -> list[int]:
    """In how many ways 0, 1, 2, ... members can lie in the groups when no group of size n, inner ones included, holds more than caps[n]."""
    found = [1]
    for group in groups:
        inner, free = ways(group.inside, caps, most), group.size - sum(child.size for child in group.inside)
        own = [sum(inner[y] * comb(free, x - y) for y in range(min(x + 1, len(inner)))) for x in range(min(caps[group.size], most) + 1)]
        found = [sum(found[y] * own[x - y] for y in range(max(0, x - len(own) + 1), min(x + 1, len(found))))
                 for x in range(min(most, len(found) + len(own) - 2) + 1)]
    return found


def from_below(values, below) -> list[tuple]:
    """A chance from its values and P(best <= value)."""
    return [(v, p - q) for v, p, q in zip(values, below, [0, *below]) if p > q]


def exact(groups, pool: int, members: int, known: int, score) -> list[tuple[Fraction, Fraction]]:
    """Separate and nested groups. `members` of the `known` samples lie in the pool."""
    rule = SCORES.get(score, score)
    steps = {n: [Fraction(*rule(x, n, known)) for x in range(min(n, members) + 1)] for n in all_sizes(groups)}
    values, free = sorted({v for step in steps.values() for v in step}), pool - sum(group.size for group in groups)
    below = []
    for value in values:
        place = ways(groups, {n: bisect_right(step, value) - 1 for n, step in steps.items()}, members)
        below.append(Fraction(sum(way * comb(free, members - x) for x, way in enumerate(place)), comb(pool, members)))
    return from_below(values, below)


def placed(groups, room: int, members, rng):
    """(size, members inside) of every group, for many deals at once."""
    for group in groups:
        inside = rng.hypergeometric(members, room - members, group.size)
        yield group.size, inside
        yield from placed(group.inside, group.size, inside, rng)
        room, members = room - group.size, members - inside


def simulated(groups, pool: int, members: int, known: int, score, seed, draws: int = DRAWS) -> list[tuple[float, float]]:
    """The same as exact, by deals."""
    best = np.zeros(draws)
    for size, inside in placed(groups, pool, np.full(draws, members), np.random.default_rng(seed)):
        best = np.maximum(best, scored(score, inside, size, known))
    values, counts = np.unique(best, return_counts=True)
    return list(zip(values.tolist(), (counts / draws).tolist()))


def reaches(sizes, pool: int, members: int, known: int, score, line: float, strict: bool = False) -> float:
    """How often at least one of several separate groups reaches the line. The members are taken as independent draws and then held to their true
    number. That gives the same odds as the count of all deals, for lists of any size and without simulation."""
    share, missed, under = members / pool, np.ones(1), {}
    for size in set(sizes):
        x = np.arange(min(size, members) + 1)
        value = scored(score, x, size, known)
        under[size] = binom.pmf(x, size, share) * (value <= line if strict else value < line)
    for size in sizes:
        missed = np.convolve(missed, under[size])[:members + 1]
    rest = binom.pmf(members - np.arange(len(missed)), pool - sum(sizes), share)
    return min(1.0, max(0.0, float(1 - missed @ rest / binom.pmf(members, pool, share))))


def alone(size: int, pool: int, members: int, known: int, score) -> tuple[np.ndarray, np.ndarray]:
    """One group's scores, and how often it reaches each of them. The last entry of the second is 0, for a line above every score."""
    x = np.arange(min(size, members) + 1)
    return scored(score, x, size, known), np.append(np.cumsum(hypergeom.pmf(x, pool, members, size)[::-1])[::-1], 0)


def limits(sizes, pool: int, members: int, known: int, score, line: float | None = None) -> tuple[list[tuple], list[tuple]]:
    """Groups that overlap in an unknown way. Low: the one group with the highest mean, or for a recovery rate the one that reaches the line
    most often. High: the chances of all groups added up."""
    ones = [alone(size, pool, members, known, score) for size in sizes]
    values = np.unique(np.concatenate([value for value, _ in ones]))
    above = np.minimum(1, sum(reach[np.searchsorted(value, values, side="right")] for value, reach in ones))
    low = max(([*zip(value.tolist(), (-np.diff(reach)).tolist())] for value, reach in ones),
              key=mean if line is None else lambda one: at_least(one, line))
    return low, from_below(values.tolist(), (1 - above).tolist())


def limits_without_sizes(count: int, pool: int, members: int, known: int, score, smallest: int = 1, covers: bool = False,
                         line: float | None = None, largest: int | None = None) -> tuple[float, list[tuple]]:
    """The best match when only the number of groups is printed: its lowest mean and its highest chance over every size a group can have, for any
    overlap. `covers` says that the groups together hold the whole pool, so that the largest has at least pool / count samples. Sizes above
    100 are taken in blocks of one percent. In a block the largest size has the most members and the smallest the lowest hurdle, so a mix of
    both is a safe limit for all sizes between. For a recovery rate the values are 0 and 1, and the low limit is 0. `largest` is the pool, if
    nothing else is known."""
    least, largest = max(smallest, -(-pool // count)) if covers else smallest, min(largest or pool, pool)
    steps = np.arange(GRID) / GRID if line is None else np.array([line])
    x, size, low, high = np.arange(members + 1), smallest, 1.0, np.zeros(len(steps))
    while size <= largest:
        last = min(size + size // 100, largest)
        most, fewest = (hypergeom.pmf(x, pool, members, n) for n in (last, size))
        reach = np.append(np.cumsum(most[::-1])[::-1], 0)
        high = np.maximum(high, reach[np.searchsorted(scored(score, x, size, known), steps)])
        if last >= least:
            low = min(low, float(scored(score, x, last, known) @ fewest))
        size = last + 1
    above = np.minimum(1, count * high)
    if line is not None:
        return 0.0, recovered([(1.0, float(above[0]))], 1.0)
    return low, from_below([*steps.tolist(), 1.0], [*(1 - above).tolist(), 1.0])


def mean(chance) -> Fraction | float:
    return sum(value * weight for value, weight in chance)


def at_least(chance, line, strict: bool = False) -> Fraction | float:
    """How often the best match reaches the line, or goes above it if `strict`."""
    return sum(weight for value, weight in chance if value > line or (value == line and not strict))


def recovered(chance, line: float, strict: bool = False) -> list[tuple[float, float]]:
    """A recovery rate as a chance: 1 if the best match reaches the line and 0 if not."""
    rate = min(1.0, float(at_least(chance, line, strict)))
    return [(0.0, 1 - rate), (1.0, rate)]


def corrected(printed: float, level: float) -> float:
    """0 for random groups, 1 for a perfect score. Below 0 stays below 0. At a level of 1 there is nothing to divide by."""
    return (printed - level) / (1 - level) if level < 1 - 1e-9 else float("nan")


def rates(lucks, unlucky_left: bool) -> list[tuple[float, float]]:
    """A recovery rate over F known groups: for f = 0, 1, ... F true finds, the rate that finds and luck give together, and the share f / F.
    lucks[i][f] is the chance that known group i is reached by luck after f finds. The known groups that are left to luck are those with the
    least luck if `unlucky_left`, else those with the most."""
    count, points = len(lucks), []
    for finds in range(count + 1):
        luck = sorted(one[finds] for one in lucks)
        points.append(((finds + sum(luck[:count - finds] if unlucky_left else luck[finds:])) / count, finds / count))
    return points


def most_found(rate: float, points) -> float:
    """The highest share of true finds behind a printed rate. The rate may be the mean of several runs with different finds. 0 below chance."""
    x, y = np.array(points).T
    under = x <= rate + 1e-12
    if not under.any():
        return 0.0
    best = float(y[under].max())
    if not under.all():
        low, high = x[under][:, None], x[~under][None, :]
        best = max(best, float((y[under][:, None] + (rate - low) / (high - low) * (y[~under][None, :] - y[under][:, None])).max()))
    return best


def least_found(rate: float, points) -> float:
    """The lowest share of true finds behind a printed rate: the same question from the other side."""
    return 1 - most_found(1 - rate, [(1 - x, 1 - y) for x, y in points])
