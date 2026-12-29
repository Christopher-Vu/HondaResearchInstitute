"""D68: from one settled form to the words of one comparison (docs/research/experiments/d68-chance-audit/protocol.md, parts 3 to 6).

Part 4 gives the level of one list, part 5 the luck beside true finds, and part 6 the words. A shared number that is not known is taken at every
value that is possible, for both methods together. read_forms.py joins comparisons to papers and papers to the field.
"""
from __future__ import annotations

import sys
from collections import Counter
from dataclasses import dataclass, replace
from fractions import Fraction
from functools import lru_cache
from itertools import product
from math import sqrt
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import chance_level as chance  # noqa: E402

LINE, WORLDS, TOUCH, MARGIN, NARROW = 0.05, 50, 1e-9, 2, 0.1
KNOWN = ("class_samples", "class_errors", "size", "errors")
WORDS = ("gap", "gap_every", "order", "order_every")
PLAIN = ("number of groups", "pool", "k or group sizes")
FAMILY = {"precision_at_k": "precision at k", "precision": "precision of whole groups", "jaccard": "Jaccard", "f1": "F1"}


class Missing(Exception):
    """A number that the arithmetic needs is not in the form."""


class Contradiction(Exception):
    """This set of values cannot be true together."""


@dataclass(frozen=True)
class Shape:
    """A list of returned groups. `one_to_one` is the number of known groups that share the list one to one, 0 for the best match. `filled`: the
    sizes are k places a group, and nothing says that every group has so many. `known_overlap` is set only for a recovery rate over known groups."""
    score: object
    sizes: tuple | None
    count: int
    overlap: str
    smallest: int = 1
    covers: bool = False
    line: float | None = None
    strict: bool = False
    one_to_one: int = 0
    filled: bool = False
    known_overlap: str = ""


@dataclass(frozen=True)
class Place:
    """The pool, the known group's members in it, the size that the score divides by, and the members of the other known groups of a rate."""
    pool: int
    members: int
    known: int
    others: tuple = ()


@dataclass(frozen=True)
class Luck:
    """The chance level lies from `low` to `high`. `same` is set if nothing about the list is missing: two lists with the same `same` have equal
    levels. For a recovery rate, `fewer` and `denser` hold the chance of luck after 0, 1, 2 ... true finds, each as a range: the least luck, when
    each find uses up a returned group, and the most, when it does not and the found members leave the pool."""
    low: float
    high: float
    spread: float
    same: tuple | None = None
    crowded: bool = False
    fewer: tuple = ()
    denser: tuple = ()


def need(value, name: str):
    if value is None or value == "not said":
        raise Missing(name)
    return value


def spread_of(found) -> float:
    return sqrt(max(0.0, chance.mean([(v * v, p) for v, p in found]) - chance.mean(found) ** 2))


# Part 4: the level of one list for one known group.

def as_groups(sizes) -> tuple[chance.Group, ...]:
    return tuple(chance.Group(one) if isinstance(one, int) else chance.Group(one[0], as_groups(one[1])) for one in sizes)


def dealt(groups, shape: Shape, place: Place) -> tuple[float, float, float]:
    """Level, spread and four standard errors of the level, for separate or nested groups. Only a list that is too long to count is simulated."""
    sizes, noise, rest = chance.all_sizes(groups), 0.0, (place.pool, place.members, place.known, shape.score)
    if shape.line is not None and shape.overlap == "separate":
        level = chance.reaches(sizes, *rest, shape.line, shape.strict)
        return level, sqrt(level * (1 - level)), 0.0
    if max(sizes) <= 20 and len(sizes) <= 40:
        found = [(float(v), float(p)) for v, p in chance.exact(groups, *rest)]
    else:
        found, noise = chance.simulated(groups, *rest, [68, 4]), 4 / sqrt(chance.DRAWS)
    found = found if shape.line is None else chance.recovered(found, shape.line, shape.strict)
    return float(chance.mean(found)), spread_of(found), noise * spread_of(found)


def means(sizes, shape: Shape, place: Place) -> list[float]:
    """The mean score of each group alone."""
    alone = {size: chance.alone(size, place.pool, place.members, place.known, shape.score) for size in set(sizes)}
    return [float(alone[size][0] @ -np.diff(alone[size][1])) for size in sizes]


def bounded(shape: Shape, place: Place, sizes) -> Luck:
    """Groups that overlap in an unknown way, or that are matched one to one."""
    least, most = chance.limits(sizes, place.pool, place.members, place.known, shape.score, shape.line)
    if shape.line is not None:
        least, most = (chance.recovered(one, shape.line, shape.strict) for one in (least, most))
    low, high = float(chance.mean(least)), min(1.0, float(chance.mean(most)))
    if shape.one_to_one:
        low = 0.0 if shape.line is not None or len(sizes) < shape.one_to_one else min(means(sizes, shape, place))
    return Luck(low, high, spread_of(most))


def without_sizes(shape: Shape, place: Place, largest: int | None = None) -> Luck:
    low, most = chance.limits_without_sizes(shape.count, place.pool, place.members, place.known, shape.score, shape.smallest, shape.covers, shape.line, largest)
    return Luck(0.0 if shape.one_to_one else low, min(1.0, float(chance.mean(most))), spread_of(most), crowded=largest is not None)


def level_of(shape: Shape, place: Place) -> Luck:
    if not 0 <= place.members <= place.pool or place.known < 1:
        raise Contradiction
    if shape.sizes is None:
        return without_sizes(shape, place)
    groups, apart = as_groups(shape.sizes), shape.overlap in ("separate", "nested")
    sizes = chance.all_sizes(groups)
    if max(sizes) > place.pool or (apart and sum(group.size for group in groups) > place.pool):
        if not shape.filled:
            raise Contradiction
        return without_sizes(replace(shape, sizes=None), place, largest=max(sizes))
    if apart and not shape.one_to_one:
        level, spread, noise = dealt(groups, shape, place)
        return Luck(level - noise, level + noise, spread, (shape, place))
    return replace(bounded(shape, place, sizes), same=(shape, place) if apart else None)


@lru_cache(maxsize=None)
def luck_of(shape: Shape, place: Place) -> Luck:
    luck = level_of(shape, place)
    if not shape.known_overlap:
        return luck
    fewer, denser = after_finds(shape, place, luck)
    return replace(luck, fewer=fewer, denser=denser)


# Part 5: luck beside true finds, for a recovery rate.

def after_finds(shape: Shape, place: Place, luck: Luck) -> tuple[tuple, tuple]:
    """The chance of luck for one known group that is not found, after 0, 1, 2 ... finds of the others. `own list`: each known group has its own
    samples and its own returned list, so a find changes nothing for the others."""
    now, finds = (luck.low, luck.high), len(place.others) + 1
    if shape.known_overlap == "own list":
        return (now,) * (finds + 1), (now,) * (finds + 1)
    rest = place.members, place.known, shape.score, shape.line, shape.strict
    rising = ()
    if shape.overlap == "separate" and luck.same is not None:
        rising = tuple(sorted(shape.sizes, key=lambda size: reached((size,), place.pool, *rest)))
    fewer = [now] + [(reached(rising[:max(0, len(rising) - find)], place.pool, *rest),) * 2 if rising else (0.0, luck.high) for find in range(1, finds + 1)]
    if shape.known_overlap == "overlapping":
        return tuple(fewer), (now,) * (finds + 1)
    denser, others = [now], sorted(place.others, reverse=True)
    for find in range(1, finds + 1):
        most = max(denser[-1][1], most_luck(shape, place, luck, rising, place.pool - sum(others[:find]), find))
        denser.append((most if rising and shape.known_overlap == "separate" else luck.low, most))
    return tuple(fewer), tuple(denser)


@lru_cache(maxsize=None)
def reached(sizes: tuple, pool: int, members: int, known: int, score, line: float, strict: bool) -> float:
    return chance.reaches(sizes, pool, members, known, score, line, strict)


def most_luck(shape: Shape, place: Place, luck: Luck, rising: tuple, free: int, finds: int) -> float:
    """The members of the found groups have left the pool, and `free` samples stay. The finds can have used up some returned groups or none."""
    if rising:
        lists = [rising[used:] for used in range(min(finds, len(rising) - 1) + 1)]
        return max(reached(sizes, max(free, sum(sizes), place.members), place.members, place.known, shape.score, shape.line, shape.strict) for sizes in lists)
    if shape.sizes is None or luck.crowded:
        return 1.0
    pool = max(free, place.members)
    sizes = [min(size, pool) for size in chance.all_sizes(as_groups(shape.sizes))]
    return bounded(replace(shape, overlap="not said"), replace(place, pool=pool), sizes).high


# The form: worlds of values that both methods share, and options that belong to one method.

def between(span, place: float):
    return span[0] + round(place * (span[1] - span[0])) if isinstance(span, list) else span


def options(value, choices=()) -> list:
    return list(choices) if value == "not said" else sorted(set(value)) if isinstance(value, list) else [value]


def methods(form: dict) -> list[dict]:
    return [form["winner"], *form["runner_up"]]


def pools_of(form: dict) -> set[str]:
    return {pool for method in methods(form) for pool in options(method["pool"], ("all", "errors"))}


def wanted(form: dict) -> dict[str, bool]:
    """Which numbers of a known group does the arithmetic use at all?"""
    pools, by_size = pools_of(form), form["score"] in ("jaccard", "f1") or "coverage" in (form["recovery"] or {})
    return {"size": form["counts"] != "errors" and (by_size or bool(pools & {"all", "class"})),
            "errors": form["counts"] != "whole" or bool(pools & {"errors", "class errors"}) or any(method["error_share"] for method in methods(form))}


def possible_size(one: dict, samples, errors) -> list[int]:
    """At least the errors that are known to lie in it. Its other samples are correct ones."""
    inside = one["errors"] or 0
    return [max(1, inside), max(1, need(samples, "samples") - (max(0, errors - inside) if errors and one["errors"] is not None else 0))]


def possible_errors(one: dict, samples, errors) -> list[int]:
    size = one["size"] or errors
    return [max(0, errors + size - samples) if samples and one["size"] else 0, min(errors, size)]


def fits_together(one: dict, samples, errors) -> bool:
    size, wrong = one["size"], one["errors"]
    pairs = [(size, samples), (wrong, size), (wrong, errors), (errors, samples)]
    if None not in (size, wrong, samples, errors):
        pairs.append((size - wrong, samples - errors))
    return all(None in pair or pair[0] <= pair[1] for pair in pairs)


def world_at(form: dict, use: dict, at: dict) -> dict | None:
    """One set of values, or None if it cannot be true."""
    world = {key: between(form[key], at.get(key, 0)) for key in ("samples", "errors")} | {"known": []}
    for group in form["known"]:
        one = {key: between(group[key], at.get(f"known {key}", 0)) for key in KNOWN}
        samples, errors = one["class_samples"] or world["samples"], world["errors"] if one["class_errors"] is None else one["class_errors"]
        if one["size"] is None and use["size"]:
            one["size"] = between(possible_size(one, samples, errors), at["known size"])
        if one["errors"] is None and use["errors"] and errors is not None:
            one["errors"] = between(possible_errors(one, samples, errors), at["known errors"])
        if not fits_together(one, samples, errors):
            return None
        world["known"].append(one)
    return world


def worlds(form: dict) -> list[dict]:
    """Every set of values that the shared numbers can take. A missing size or number of errors of the known group runs over all values that are
    possible, if the arithmetic uses it. The ranges of several known groups run from low to high together."""
    use = wanted(form)
    loose = [key for key in ("samples", "errors") if isinstance(form[key], list)]
    loose += [f"known {key}" for key in KNOWN if any(isinstance(group[key], list) or (group[key] is None and use.get(key, False)) for group in form["known"])]
    steps = np.linspace(0, 1, max(2, int(WORLDS ** (1 / max(1, len(loose))) + TOUCH)))
    found = [world_at(form, use, dict(zip(loose, places))) for places in product(steps, repeat=len(loose))]
    return [world for world in found if world is not None]


def place_of(world: dict, group: dict, kind: str, counts: str, share: float | None = None) -> Place:
    """A pool of errors holds only the known group's errors. If a printed `share` of the list's samples are errors, the list is dealt from a
    smaller pool, in which the known group is as common as it is among samples with that share of errors."""
    by_class, whole = "class" in kind, counts == "whole"
    samples, errors = (group["class_samples"], group["class_errors"]) if by_class else (world["samples"], world["errors"])
    if "errors" in kind:
        pool = need(errors, "errors of the class" if by_class else "errors")
    else:
        pool = need(samples, "samples of the class" if by_class else "samples")
    members = group["size"] if whole and "errors" not in kind else need(group["errors"], "errors of the known group")
    if share is not None and members:
        wrong, known_wrong = need(errors, "errors"), need(group["errors"], "errors of the known group")
        common = share * known_wrong / max(1, wrong) + (1 - share) * (members - known_wrong) / max(1, pool - wrong)
        pool = max(members, round(members / common)) if common else pool
    known = group["size"] if whole else group["errors"]
    return Place(pool, members, max(1, members) if known is None else known)


def rule_of(form: dict) -> dict:
    """Score, line and match of a comparison, as Shape takes them."""
    by_k, line = form["score"] == "precision_at_k", form["recovery"]
    if by_k:
        need(form["k"], "k")
    need(form["match"], "match")
    for part in ("line", "precision", "coverage"):
        need((line or {}).get(part, 0), "line")
    score = "precision" if by_k else form["score"]
    if line and "coverage" in line:
        places = form["k"] if by_k and form["divided_by"] == "k" else None
        score, line = chance.two_lines(Fraction(str(line["precision"])), Fraction(str(line["coverage"])), places), {"line": 1.0, "strict": False}
    return {"score": score, "line": line and float(line["line"]), "strict": bool(line and line["strict"]),
            "one_to_one": len(form["known"]) if form["match"] == "one_to_one" else 0}


def frozen(sizes) -> tuple:
    return tuple(sorted((one if isinstance(one, int) else (one[0], frozen(one[1])) for one in sizes), key=str))


def for_known(form: dict, method: dict, world: dict, kind: str, share: float | None) -> list[tuple[Luck, float]]:
    """The best match is taken for each known group, over the returned groups."""
    sizes, by_k, overlap = method["sizes"], form["score"] == "precision_at_k", method["overlap"]
    count, rule = need(method["groups"], "groups"), rule_of(form)
    filled = by_k and sizes is None
    if count == 1:
        overlap = "separate"
    elif filled and overlap == "nested":
        overlap = "overlapping"
    places = [place_of(world, group, kind, form["counts"], share) for group in world["known"]]
    if by_k and form["divided_by"] == "k" and not callable(rule["score"]):
        rule["score"], places = "per_place", [replace(one, known=form["k"]) for one in places]
    if rule["line"] is not None and not rule["one_to_one"]:
        rule["known_overlap"], members = form["known_overlap"], [one.members for one in places]
        places = [replace(one, others=tuple(sorted(members[:i] + members[i + 1:]))) for i, one in enumerate(places)]
    shape = Shape(sizes=(form["k"],) * count if filled else sizes and frozen(sizes), count=count, overlap=overlap, smallest=method["smallest"] or 1,
                  covers=method["covers"] is True, filled=filled, **rule)
    return [(luck_of(shape, place), group["weight"] or 1) for place, group in zip(places, form["known"])]


def for_returned(form: dict, method: dict, world: dict, kind: str) -> list[tuple[Luck, float]]:
    """The best match is taken for each returned group, over the known groups. So the known groups are the tries. Both methods share them, so
    two groups of one size in one pool have the same level, even if nobody says how the known groups overlap."""
    rule, by_k = rule_of(form), form["score"] == "precision_at_k"
    if rule["one_to_one"] or callable(rule["score"]) or form["known_overlap"] == "own list":
        raise Missing("a formula for this match")
    places = [place_of(world, group, kind, form["counts"]) for group in world["known"]]
    if rule["score"] == "precision":
        rule["score"] = "per_place"
    elif any(place.members != place.known for place in places):
        raise Missing("a formula for known groups that lie partly outside the pool")
    pool, tries, sizes = places[0].pool, tuple(sorted(place.members for place in places if place.members)), method["sizes"] or (by_k and [form["k"]])
    if any(place.pool != pool for place in places):
        raise Missing("a formula for known groups in different pools")
    if not sizes:
        if rule["score"] != "per_place" or rule["line"] is not None:
            raise Missing("sizes")
        return [(Luck(max(tries, default=0) / pool, min(1.0, sum(tries) / pool), 0.5), 1)]
    shape = Shape(sizes=tries or (1,), count=len(tries), overlap=form["known_overlap"], **rule)
    by_place = by_k and form["divided_by"] == "k"
    spots = [(Place(pool, size if tries else 0, form["k"] if by_place else size), size if form["weighting"] == "size" else 1) for size in sizes]
    return [(replace(luck_of(shape, spot), same=(shape, spot)), weight) for spot, weight in spots]


def units(form: dict, method: dict, world: dict, kind: str, share: float | None = None) -> list[tuple[Luck, float]]:
    """The luck behind each part of the printed average, with weights that add up to 1."""
    known = need(form["side"], "side") == "known"
    found = for_known(form, method, world, kind, share) if known else for_returned(form, method, world, kind)
    total = sum(weight for _, weight in found)
    return [(luck, weight / total) for luck, weight in found]


# Two methods in one reading.

def printed(method: dict, percent: bool) -> tuple[float, float, float]:
    """The printed score with the lowest and the highest value that rounds to it, on a scale from 0 to 1."""
    scale = 100 if percent else 1
    value, half = float(method["printed"]) / scale, 0.5 * 10.0 ** -len(method["printed"].partition(".")[2]) / scale
    return value, max(0.0, value - half), min(1.0, value + half)


def behind(first: tuple[float, float], second: tuple[float, float]) -> str:
    """Does the first range lie fully below the second? A value that does not exist leaves it open."""
    return "yes" if first[1] < second[0] - TOUCH else "no" if first[0] >= second[1] - TOUCH else "open"


def margin(lucks: list[Luck], runs: int, widest: bool) -> float:
    """Two standard errors of the luck in a printed rate, for the widest or the narrowest spread that the range of the level allows."""
    ends = [[sqrt(rate * (1 - rate)) for rate in (luck.low, luck.high)] for luck in lucks]
    spreads = [0.5 if luck.low < 0.5 < luck.high else max(pair) for luck, pair in zip(lucks, ends)] if widest else [min(pair) for pair in ends]
    return MARGIN * sqrt(sum(spread ** 2 for spread in spreads) / runs) / len(lucks)


def own_matches(first: list[Luck], second: list[Luck], score: tuple, rival: tuple, runs: tuple[int, int]) -> str:
    """Is the highest own match of the first list below the lowest one of the second? Its printed rate is moved up and the other one down by the
    margin of luck. Each end is a range, because a printed number is rounded and a level can be a range."""
    def rates(lucks, side, end):
        return chance.rates([[one[end] for one in getattr(luck, side)] for luck in lucks], side == "fewer")
    highest = [chance.most_found(min(1.0, score[1 + i] + margin(first, runs[0], widest=i == 1)), rates(first, "fewer", 1 - i)) for i in (0, 1)]
    lowest = [chance.least_found(max(0.0, rival[1 + i] - margin(second, runs[1], widest=i == 0)), rates(second, "denser", 1 - i)) for i in (0, 1)]
    return behind(tuple(highest), tuple(lowest))


def sure_change(first: list, second: list, score: tuple, rival: tuple, runs: tuple[int, int], recovery: bool, main: str) -> str:
    """The order for every own match. The highest own match behind an average is the printed score itself, so an average never changes for sure.
    If the main correction keeps the order, there are own matches that keep it. The ends are known only for a plain rate over known groups."""
    if not recovery or main == "no":
        return "no"
    lucks = [[luck for luck, _ in one] for one in (first, second)]
    if any(not luck.fewer for one in lucks for luck in one) or any(len({round(weight, 12) for _, weight in one}) > 1 for one in (first, second)):
        return "open"
    return own_matches(*lucks, score, rival, runs)


def list_of(one: list) -> dict | None:
    """What the levels of a list rest on, with the weight of each part. None if anything is missing."""
    found = Counter()
    for luck, weight in one:
        found[luck.same] += weight
    return None if None in found else {same: round(weight, 9) for same, weight in found.items()}


def compare(first: list, second: list, score: tuple, rival: tuple, runs: tuple[int, int], recovery: bool) -> dict:
    """One reading of one world: the sign of the gap (0: nearer than the line, None: open), the main order and the order for every own match."""
    (low, high), (rival_low, rival_high) = levels = [[sum(weight * getattr(luck, end) for luck, weight in one) for end in ("low", "high")]
                                                     for one in (first, second)]
    if list_of(first) and list_of(first) == list_of(second):
        return {"sign": 0, "main": "no", "every": "no", "from": 0.0, "to": 0.0, "levels": levels}
    start, stop = low - rival_high, high - rival_low
    sign = 1 if start >= LINE else -1 if -stop >= LINE else 0 if max(-start, stop) < LINE else None
    main = behind((chance.corrected(score[1], high), chance.corrected(score[2], low)),
                  (chance.corrected(rival[1], rival_high), chance.corrected(rival[2], rival_low)))
    return {"sign": sign, "main": main, "every": sure_change(first, second, score, rival, runs, recovery, main), "from": start, "to": stop, "levels": levels}


def one_pool(pair: list[dict]) -> dict:
    """Both methods in the first pool, and both in the second. If the two disagree, the reading is open."""
    first, second = pair
    return {"sign": first["sign"] if first["sign"] == second["sign"] else None} | {
        key: first[key] if first[key] == second[key] else "open" for key in ("main", "every")}


def join(signs: list):
    """The gap holds in every reading only if it has the same direction in all of them."""
    return 0 if 0 in signs or {1, -1} <= set(signs) else None if None in signs else signs[0]


def every(words: list) -> str:
    return "no" if "no" in words else "open" if "open" in words else "yes"


def read_world(form: dict, winner: dict, rival: dict, world: dict) -> dict:
    """Own pools, then one pool for both if the pools differ, then own pools with the printed share of errors in the groups if it is known. If one of
    the later readings cannot be computed, it is open. Only the first one is needed."""
    pair, pools = (winner, rival), [winner["pool"], rival["pool"]]
    scores, runs = [printed(method, form["percent"]) for method in pair], tuple(method["runs"] or 1 for method in pair)

    def reading(kinds, shares=(None, None)):
        lists = [units(form, method, world, kind, share) for method, kind, share in zip(pair, kinds, shares)]
        return compare(*lists, *scores, runs, bool(form["recovery"])) | {"crowded": any(luck.crowded for one in lists for luck, _ in one)}

    def further(kinds, shares=(None, None)):
        try:
            return reading(kinds, shares)
        except (Missing, Contradiction):
            return {"sign": None, "main": "open", "every": "open"}

    own = reading(pools)
    found, lead = [own], scores[0][0] - scores[1][0]
    if pools[0] != pools[1]:
        found.append(one_pool([further([kind, kind]) for kind in pools]))
    shares = [None if "errors" in method["pool"] else method["error_share"] for method in pair]
    if form["side"] == "known" and any(shares) and all(share or "errors" in kind for share, kind in zip(shares, pools)):
        found.append(further(pools, shares))
    return {"gap": own["sign"], "gap_every": join([one["sign"] for one in found]), "order": own["main"], "order_every": every([one["every"] for one in found]),
            "order_pools": every([one["main"] for one in found]), "crowded": own["crowded"], "levels": own["levels"],
            "higher": "winner" if own["from"] > TOUCH else "runner-up" if own["to"] < -TOUCH else "not told",
            "beyond_lead": max(own["from"], -own["to"]) > lead + TOUCH}


# One comparison.

def spelled(method: dict) -> list[dict]:
    """A method once for each pool and each number of groups that it can have."""
    return [{**method, "pool": pool, "groups": count} for pool in options(method["pool"], ("all", "errors")) for count in options(method["groups"])]


def settled_choices(form: dict) -> list[dict]:
    """The form once for each way to read a choice that the text does not settle."""
    line = form["recovery"]
    lines = [{**line, "strict": strict} for strict in options(line["strict"], (True, False))] if line and "strict" in line else [line]
    return [{**form, "counts": counts, "divided_by": by, "weighting": weighting, "recovery": one} for counts, by, weighting, one in product(
        options(form["counts"], ("whole", "errors")), options(form["divided_by"], ("k", "size")), options(form["weighting"], ("equal", "size")), lines)]


def every_world(form: dict) -> list[dict]:
    found = []
    for one, world in ((one, world) for one in settled_choices(form) for world in worlds(one)):
        for winner, rival in product(spelled(form["winner"]), [method for rival in form["runner_up"] for method in spelled(rival)]):
            try:
                found.append(read_world(one, winner, rival, world))
            except Contradiction:
                continue
    if not found:
        raise Missing("numbers that can be true together")
    return found


def row_fits(form: dict) -> str | None:
    """Does a printed row of random groups fit the computed level, within its rounding and four standard deviations of its mean? A window that
    reaches further than 0.1 to each side tests nothing."""
    row, windows = form["random_row"], []
    if not row:
        return None
    _, low, high = printed(row, form["percent"])
    try:
        for one, method in product(settled_choices(form), spelled(row)):
            for world in worlds({**one, "winner": method, "runner_up": []}):
                try:
                    found = units(one, method, world, method["pool"])
                except Contradiction:
                    continue
                reach = 4 * sqrt(sum((weight * luck.spread) ** 2 for luck, weight in found) / (row["runs"] or 1))
                windows.append((sum(w * luck.low for luck, w in found) - reach, sum(w * luck.high for luck, w in found) + reach))
    except Missing:
        return "not testable"
    if not windows:
        return "not testable"
    start, stop = min(one[0] for one in windows), max(one[1] for one in windows)
    return "does not fit" if start > high or stop < low else "fits" if stop - start <= 2 * NARROW else "not testable"


def errors_overlap(form: dict) -> bool:
    """Is the printed lead no larger than the two printed errors together?"""
    pair = form["winner"], form["runner_up"][0]
    return all(one["error"] for one in pair) and float(pair[0]["printed"]) - float(pair[1]["printed"]) <= sum(float(one["error"]) for one in pair)


def number_shared(first, second) -> str:
    if None in (first, second):
        return "not printed"
    one, two = (value if isinstance(value, list) else [value, value] for value in (first, second))
    return "different" if one[1] < two[0] or two[1] < one[0] else "equal" if one == two and one[0] == one[1] else "not printed"


def sizes_shared(form: dict, first: dict, second: dict) -> str:
    by_k, pair = form["score"] == "precision_at_k", [one["sizes"] and frozen(one["sizes"]) for one in (first, second)]
    if (by_k and form["k"] is None) or (not by_k and None in pair):
        return "not printed"
    return "equal" if pair[0] == pair[1] else "different"


def plain(form: dict) -> dict:
    """What the top two share, as printed. This needs no chance level."""
    first = form["winner"]
    if form["same_shape"]:
        return dict.fromkeys(PLAIN, "equal")
    answers = [(number_shared(first["groups"], one["groups"]),
                "not said" if "not said" in (first["pool"], one["pool"]) else "equal" if first["pool"] == one["pool"] else "different",
                sizes_shared(form, first, one)) for one in form["runner_up"]]
    return {key: "different" if "different" in said else max(said, key=lambda one: one != "equal") for key, said in zip(PLAIN, zip(*answers))}


def alike(values: list):
    """The one value that holds in every world, else None."""
    return values[0] if all(value == values[0] for value in values) else None


def with_every_group(form: dict) -> dict:
    """One entry for each known group. If their number is not printed, an average is computed for one, and a rate has no known ends."""
    known = need(form["known"], "known groups")
    if any(group["count"] is None for group in known):
        if form["side"] != "known" or form["match"] == "one_to_one":
            raise Missing("number of known groups")
        form = {**form, "ends": False}
    return {**form, "known": [group for group in known for _ in range(group["count"] or 1)]}


def read(form: dict, as_separate: bool = False) -> dict:
    """The words of one comparison. `as_separate` takes every list whose overlap is not said as separate groups."""
    result = {"family": "recovery rate" if form["recovery"] else FAMILY[form["score"]], "main_score": form["main_score"], "plain": plain(form),
              "fits": None, "errors_overlap": errors_overlap(form)}
    if as_separate:
        said = [{**method, "overlap": "separate"} if method["overlap"] == "not said" else method for method in methods(form)]
        form = {**form, "winner": said[0], "runner_up": said[1:]}
    if form["same_shape"]:
        words = dict.fromkeys((*WORDS, "order_pools"), "no") | {"higher": "not told", "beyond_lead": False, "crowded": False, "both_low": False}
    else:
        try:
            form = with_every_group(form)
            result["fits"] = row_fits(form)
            found = every_world(form)
        except Missing as cause:
            return {**result, "missing": str(cause)}
        levels = [one.pop("levels") for one in found]
        result["levels"] = [[min(one[i][0] for one in levels), max(one[i][1] for one in levels)] for i in (0, 1)]
        words = joined_words(form, found) | {"both_low": max(level[1] for level in result["levels"]) < LINE}
    if form["tie"]:
        words |= {"order": None, "order_every": None, "order_pools": None}
    return {**result, **words}


def joined_words(form: dict, found: list[dict]) -> dict:
    """One word for all worlds, if they agree. An average over a span of sizes, or a rate over an unknown number of known groups, can say `no`, but
    never that an order changes for sure."""
    words = {key: alike([one[key] for one in found]) for key in found[0]}
    words |= {"higher": words["higher"] or "not told", "beyond_lead": bool(words["beyond_lead"]), "crowded": any(one["crowded"] for one in found)}
    words |= {key: {0: "no", None: "open"}.get(words[key], "yes") for key in ("gap", "gap_every")}
    words |= {key: words[key] or "open" for key in ("order", "order_every", "order_pools")}
    if words["order_every"] == "yes" and (form["mixed"] or not form.get("ends", True)):
        words["order_every"] = "open"
    return words
