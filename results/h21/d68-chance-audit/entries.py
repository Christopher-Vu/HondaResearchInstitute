"""D68: what each entry of a settled form may hold (docs/research/experiments/d68-chance-audit/protocol.md, part 3).

`problems` lists every entry that is missing, unknown, or holds something that the program would have to guess about. A form with such an entry
goes back to settling. It never reaches a word. The list names places in the file and no title, place or score of a paper.
"""
from __future__ import annotations

import re

SCORES, POOLS = ("precision_at_k", "precision", "jaccard", "f1"), ("all", "errors", "class", "class errors", "not said")


def one_of(*allowed):
    return lambda value: any(type(value) is type(one) and value == one for one in allowed)


def whole(least: int = 0):
    return lambda value: type(value) is int and value >= least


def span(least: int = 0):
    """A whole number, null, or [lowest, highest]."""
    single = whole(least)
    return lambda value: value is None or single(value) or (isinstance(value, list) and len(value) == 2 and all(map(single, value)) and value[0] <= value[1])


def or_null(rule):
    return lambda value: value is None or rule(value)


def share(value) -> bool:
    return type(value) in (int, float) and 0 < value <= 1


def text(value) -> bool:
    return isinstance(value, str) and bool(value.strip())


def digits(value) -> bool:
    return isinstance(value, str) and re.fullmatch(r"\d+(\.\d+)?", value) is not None


def listed(value) -> bool:
    return isinstance(value, list)


def tree(value) -> bool:
    """A list of sizes. A group that holds others is [size, [the groups inside it]], and they fit into it."""
    return isinstance(value, list) and bool(value) and all(whole(1)(one) or (
        isinstance(one, list) and len(one) == 2 and whole(1)(one[0]) and tree(one[1]) and sum(map(outer, one[1])) <= one[0]) for one in value)


def outer(one) -> int:
    return one if isinstance(one, int) else one[0]


def count_of(sizes) -> int:
    return sum(1 if isinstance(one, int) else 1 + count_of(one[1]) for one in sizes)


def recovery(value) -> bool:
    if isinstance(value, dict) and set(value) == {"line", "strict"}:
        return or_null(share)(value["line"]) and one_of(True, False, "not said")(value["strict"])
    return value is None or (isinstance(value, dict) and set(value) == {"precision", "coverage"} and all(map(or_null(share), value.values())))


FLAG, SAID = one_of(True, False), one_of("yes", "no", "not said")
PAPER = {"paper": text, "source": text, "older_version": FLAG, "seen": FLAG, "reviewed": FLAG, "prints_chance": FLAG, "chosen_by_score": SAID, "clumps": SAID,
         "evidence": listed, "comparisons": listed}
COMPARISON = {"id": text, "main_score": FLAG, "control": FLAG, "percent": FLAG, "tie": FLAG, "score": one_of(*SCORES), "k": or_null(whole(1)),
              "divided_by": one_of("k", "size", "not said", None), "recovery": recovery, "side": one_of("known", "returned", "not said"),
              "match": one_of("best", "one_to_one", "not said", None), "weighting": one_of("equal", "size", "not said", None), "samples": span(1),
              "errors": span(0), "counts": one_of("whole", "errors", "not said"), "known": or_null(listed),
              "known_overlap": one_of("separate", "overlapping", "own list", "not said"), "mixed": FLAG, "same_shape": FLAG,
              "winner": lambda value: isinstance(value, dict), "runner_up": lambda value: isinstance(value, list) and bool(value),
              "random_row": or_null(lambda value: isinstance(value, dict)), "evidence": listed}
KNOWN = {"size": span(1), "errors": span(0), "weight": or_null(lambda value: type(value) in (int, float) and value > 0), "class_samples": span(1),
         "class_errors": span(0), "count": or_null(whole(1))}
METHOD = {"name": text, "printed": digits, "error": or_null(digits), "runs": or_null(whole(1)), "pool": one_of(*POOLS), "groups_allowed": span(1),
          "groups_returned": span(1), "groups": span(1), "sizes": or_null(tree), "smallest": or_null(whole(1)), "covers": one_of(True, False, "not said"),
          "overlap": one_of("separate", "nested", "overlapping", "not said"), "error_share": or_null(share)}


def wrong(entry, rules: dict, place: str) -> list[str]:
    if not isinstance(entry, dict):
        return [f"{place}: is no set of entries"]
    said = [f"{place}, {name}: is missing" for name in rules if name not in entry]
    said += [f"{place}, {name}: is not an entry" for name in entry if name not in rules]
    return said + [f"{place}, {name}: holds a value that is not allowed" for name, rule in rules.items() if name in entry and not rule(entry[name])]


def clashes_in_method(form: dict, method: dict) -> list[str]:
    sizes, groups = method["sizes"], method["groups"]
    trees, by_k = bool(sizes) and any(isinstance(one, list) for one in sizes), form["score"] == "precision_at_k"
    top = 100 if form["percent"] else 1
    return [said for said, bad in (
        ("printed: is above the highest score, so percent may be wrong", float(method["printed"]) > top),
        ("groups: is not the number of the sizes", bool(sizes) and groups != count_of(sizes)),
        ("sizes: nested groups are written as a tree, and only they", bool(sizes) and trees != (method["overlap"] == "nested")),
        ("sizes: for precision at k this holds only scored places, at most k in a group", by_k and bool(sizes) and form["k"] is not None and (
            trees or max(sizes) > form["k"]))) if bad]


def clashes(form: dict) -> list[str]:
    """Entries that are allowed alone and not together."""
    first, others = form["winner"], form["runner_up"]
    printed, by_k = [float(one["printed"]) for one in (first, *others)], form["score"] == "precision_at_k"
    return [said for said, bad in (
        ("k, divided_by: go with precision_at_k and with no other score", by_k != (form["divided_by"] is not None) or (not by_k and form["k"] is not None)),
        ("weighting: goes with side returned and with no other side", (form["side"] == "returned") != (form["weighting"] is not None)),
        ("runner_up: is printed above the winner", max(printed[1:]) > printed[0]),
        ("runner_up: holds methods with different scores", len(set(printed[1:])) > 1),
        ("tie: does not fit the printed scores", form["tie"] != (printed[0] == printed[1])),
        ("percent: is true, but no score is above 1", form["percent"] and printed[0] <= 1),
        ("same_shape: is true, but the lists differ in an entry", form["same_shape"] and any(
            first[key] != one[key] and None not in (first[key], one[key]) for one in others for key in ("pool", "groups", "sizes", "overlap"))),
        ("known: is an empty list", form["known"] == []),
        ("known: holds a group with more errors than samples", any(
            type(one["size"]) is int and type(one["errors"]) is int and one["errors"] > one["size"] for one in form["known"] or []))) if bad]


def in_comparison(form, place: str) -> list[str]:
    found = wrong(form, COMPARISON, place)
    if found:
        return found
    methods = [("winner", form["winner"]), *((f"runner_up {i}", one) for i, one in enumerate(form["runner_up"], 1)), ("random_row", form["random_row"])]
    methods = [(name, one) for name, one in methods if one is not None]
    found = [said for name, one in methods for said in wrong(one, METHOD, f"{place}, {name}")]
    found += [said for i, one in enumerate(form["known"] or [], 1) for said in wrong(one, KNOWN, f"{place}, known {i}")]
    if found:
        return found
    return [f"{place}, {name}, {said}" for name, one in methods for said in clashes_in_method(form, one)] + [f"{place}, {said}" for said in clashes(form)]


def problems(settled) -> list[str]:
    found = wrong(settled, {"papers": listed, "reason_4b": whole()}, "file")
    for i, paper in enumerate([] if found else settled["papers"], 1):
        bad = wrong(paper, PAPER, f"paper {i}")
        found += bad or [said for j, form in enumerate(paper["comparisons"], 1) for said in in_comparison(form, f"paper {i}, comparison {j}")]
    return found
