"""Code audit r56: the auditor's own count of D63's null, written from its protocol. It imports numpy and nothing from the repository.

A Pool holds the failing pairs as cards and every list as (failing drives of each pair in each group, size of each group). Six ways to deal:
main, matched and wide are D63's. The last three are the audit's: `twins` also matches the number of failing base-twin drives, `matched wide`
shuffles the pairs of no unit in too, and `admitted` keeps the matched deals whose units would all still pass the unit rule.
"""
import json
from collections import defaultdict
from itertools import product
from math import factorial, prod
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[3]
RESULTS = REPO / "results"
FRESH = RESULTS / "savio/f2d-h27"
POOLS = {"h21b": (RESULTS / "h21/h21b", RESULTS / "h21/h21b/axes", None), "s27_28": (RESULTS / "h27", RESULTS / "h27/axes", None),
         "s27_29": (FRESH / "res3", RESULTS / "h27/axes3", "s27-29"), "s30_31": (FRESH / "res-s30-31", FRESH / "axes-s30-31", "s30-31"),
         "s27_31": (FRESH / "res-s27-31all", FRESH / "axes-s27-31all", "s27-31")}
STEMS = {"m23": "m23", "m40": "m40", "B3_infraction": "b3_infraction", "B3_behaviour": "b3_behaviour"}
KINDS = ("main", "matched", "wide", "twins", "matched wide")
PLACES, TIE = 10, 1e-12


def read_drives(folder: Path) -> list[dict]:
    """One dict per scored drive. A drive is scored if its record has an outcome that is not null."""
    outcome = {}
    for line in (folder / "routes.jsonl").read_text().splitlines():
        record = json.loads(line)
        if record.get("success") is not None:
            outcome[record["id"]] = bool(record["success"])
    drives = []
    for entry in json.loads((folder / "manifest.json").read_text()):
        if entry["id"] in outcome:
            stem, dash, tail = entry["pair"].rpartition("-s")
            unseen = entry["role"] == "pilot_slice"
            drives.append({"id": entry["id"], "pair": stem if dash and stem and tail.isdigit() else entry["pair"], "unseen": unseen,
                           "failed": not outcome[entry["id"]], "types": sorted(entry["practice_gaps" if unseen else "neighbourhood_of"])})
    return drives


def passes_rule(failing, drives, failing_twins, twins) -> bool:
    """At least 5 failing drives with the situation, and a failure rate at least 1.5 times that of the base twins. Whole numbers only."""
    return (failing >= 5) & (twins > 0) & (2 * failing * twins >= 3 * failing_twins * drives)


def units_by_rule(drives: list[dict]) -> list[str]:
    tally = defaultdict(lambda: [0, 0, 0, 0])
    for d in drives:
        for name in d["types"]:
            tally[name][0 if d["unseen"] else 2] += d["failed"]
            tally[name][1 if d["unseen"] else 3] += 1
    return sorted(name for name, counts in tally.items() if name != "F2D_Wall" and passes_rule(*counts))


def read_runs(path: Path) -> list[list[list[str]]]:
    data = json.loads(path.read_text())
    if "axes" in data:
        return [[axis["rollouts"] for axis in data["axes"]]]
    (runs,) = data.values()
    return [run["axes"] for run in runs]


def counted(run: list, scored: set) -> list[set]:
    """The places that count: groups cut to the scored drives, then the first ten distinct ones."""
    places = []
    for group in run:
        group = set(group) & scored
        if group not in places:
            places.append(group)
    return places[:PLACES]


class Pool:
    def __init__(self, drives: list[dict], runs: dict[str, list], units: list[str] | None = None):
        self.drives, scored = drives, {d["id"] for d in drives}
        self.units = units_by_rule(drives) if units is None else units
        type_of, behind, twins = {}, defaultdict(set), defaultdict(set)
        for d in drives:
            if d["failed"]:
                (behind if d["unseen"] else twins)[d["pair"]].add(d["id"])
            if d["unseen"]:
                assert len(d["types"]) == 1 and type_of.setdefault(d["pair"], d["types"][0]) == d["types"][0], "a pair has more than one type"
        self.pairs, self.behind = sorted(behind), behind
        self.unit = np.array([self.units.index(type_of[p]) if type_of[p] in self.units else -1 for p in self.pairs])
        self.failing = np.array([len(behind[p]) for p in self.pairs])
        self.failing_twins = np.array([len(twins[p]) for p in self.pairs])
        self.scored = np.array([[sum(d["pair"] == p and d["unseen"] == kind for d in drives) for kind in (True, False)] for p in self.pairs])
        self.quiet = np.zeros((len(self.units), 3), int)  # per unit, its pairs with no failing drive: scored drives, failing twins, twins
        for d in drives:
            if d["pair"] not in behind and d["types"] and d["types"][0] in self.units:
                self.quiet[self.units.index(d["types"][0])] += (1, 0, 0) if d["unseen"] else (0, d["failed"], 1)
        self.lists = {row: [self.as_counts(counted(run, scored)) for run in row_runs] for row, row_runs in runs.items()}

    def as_counts(self, places: list[set]) -> tuple[np.ndarray, np.ndarray]:
        return np.array([[len(g & self.behind[p]) for p in self.pairs] for g in places], float), np.array([len(g) for g in places], float)

    def classes(self, kind: str) -> np.ndarray:
        """The class of each pair: pairs trade units only inside a class. -1: the pair stays where it is."""
        inside = np.where(self.unit >= 0, 0, -1)
        return {"main": inside, "wide": 0 * inside, "matched": np.where(inside < 0, -1, self.failing), "matched wide": self.failing,
                "twins": np.where(inside < 0, -1, self.failing * 100 + self.failing_twins)}[kind]

    def deal(self, kind: str, tries: int, rng) -> np.ndarray:
        """(tries, pairs): sort the pairs by class with random ties, and hand out the real units, sorted by class only, in that order."""
        classes = self.classes(kind).astype(float)
        order = np.argsort(np.where(classes < 0, np.arange(len(classes)) / len(classes) - 1, classes + rng.random((tries, len(classes)))), axis=1)
        by_class = np.argsort(np.where(classes < 0, np.arange(len(classes)) / len(classes) - 1, classes), kind="stable")
        dealt = np.empty((tries, len(classes)), int)
        np.put_along_axis(dealt, order, np.tile(self.unit[by_class], (tries, 1)), axis=1)
        return dealt

    def every_deal(self, kind: str, chunk: int = 20_000):
        """Every distinct deal once, in chunks. For small pools."""
        classes, options = self.classes(kind), []
        for c in np.unique(classes[classes >= 0]):
            cards = np.flatnonzero(classes == c)
            options.append((cards, sorted(orders(tuple(sorted(self.unit[cards]))))))
        rows = []
        for picked in product(*(found for _, found in options)):
            row = self.unit.copy()
            for (cards, _), labels in zip(options, picked):
                row[cards] = labels
            rows.append(row)
            if len(rows) == chunk:
                yield np.array(rows)
                rows = []
        if rows:
            yield np.array(rows)

    def structure(self, kind: str) -> dict:
        """How many distinct deals there are, the chance that one gives the real units back, and how many pairs keep their unit on average."""
        classes = self.classes(kind)
        table = np.array([[np.sum((classes == c) & (self.unit == u)) for u in range(-1, len(self.units))] for c in np.unique(classes[classes >= 0])])
        distinct = prod(factorial(int(row.sum())) // prod(factorial(int(n)) for n in row) for row in table)
        alike = prod(factorial(int(n)) for n in np.unique(table.T[1:], axis=0, return_counts=True)[1])
        return {"distinct": distinct, "real_units_back": alike / distinct, "cannot_move": int(sum(row.sum() for row in table if (row > 0).sum() == 1)),
                "stay_on_average": float(sum((row ** 2).sum() / row.sum() for row in table))}

    def gives_back(self, dealt: np.ndarray) -> np.ndarray:
        """Which deals hold the real units again, under any names."""
        same = np.ones(len(dealt), bool)
        for u in range(len(self.units)):
            cards = np.flatnonzero(self.unit == u)
            same &= (dealt[:, cards] == dealt[:, cards[:1]]).all(axis=1)
        return same

    def admitted(self, dealt: np.ndarray) -> np.ndarray:
        """Which deals have units that would all pass the unit rule, if every pair brings its base twin along."""
        good = np.ones(len(dealt), bool)
        for u in range(len(self.units)):
            mine = dealt == u
            good &= passes_rule(mine @ self.failing, mine @ self.scored[:, 0] + self.quiet[u, 0], mine @ self.failing_twins + self.quiet[u, 1],
                                mine @ self.scored[:, 1] + self.quiet[u, 2])
        return good

    def scores(self, dealt: np.ndarray, lists: dict | None = None) -> dict:
        """(metric, row) -> the row's score for every deal: mean over units, then the median over the row's runs."""
        cards = (dealt[:, None, :] == np.arange(len(self.units))[None, :, None]).astype(np.float32)
        in_unit = cards @ self.failing.astype(np.float32)
        out = {}
        for row, runs in (lists or self.lists).items():
            ranked, top = [], []
            for shared, size in runs:
                both = (cards @ shared.T.astype(np.float32)).astype(float)
                match = np.maximum.accumulate(both / (size + in_unit[..., None] - both), axis=2)
                ranked.append(((match.sum(axis=2) + (PLACES - len(size)) * match[..., -1]) / PLACES).mean(axis=1))
                top.append(match[..., -1].mean(axis=1))
            out["rank_averaged", row], out["top10", row] = np.median(ranked, axis=0), np.median(top, axis=0)
        return out


def orders(labels: tuple) -> set[tuple]:
    """Every distinct order of these labels."""
    if len(labels) < 2:
        return {labels}
    return {(first, *rest) for i, first in enumerate(labels) if first not in labels[:i] for rest in orders(labels[:i] + labels[i + 1:])}


def reached(null: np.ndarray, value: float) -> int:
    return int(np.sum(np.asarray(null) >= value - TIE))


def share(null: np.ndarray, value: float) -> float:
    return (reached(null, value) + 1) / (len(null) + 1)


def stored_pool(key: str) -> Pool:
    folder, axes, captions = POOLS[key]
    paths = {row: axes / f"{stem}.json" for row, stem in STEMS.items()}
    if captions:
        paths |= {"caption": RESULTS / f"h28/axes-{captions}.json", "caption_round2": RESULTS / f"h28/round2/axes-{captions}.json"}
    return Pool(read_drives(folder), {row: read_runs(path) for row, path in paths.items()})
