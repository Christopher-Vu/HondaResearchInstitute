"""D75's second program: the same numbers, written from the plan before run.py was opened. It shares no code with run.py.

Plan docs/research/experiments/d75-log-rival-test-pools/protocol.md. Own scorer on counts by pair, own lists, own deals. Only the word weights of
the descriptions (D64's `words` and `weigher`) are imported, because D73's second reader checked them. It reads one pool from a small file that
names its files, so it runs on made-up folders and on H28's stored pools. It prints totals only.

    OMP_NUM_THREADS=1 PYTHONPATH=src python results/h21/d75-log-rival-test-pools/second.py POOL.json [TRIES]

POOL.json: manifest, routes, keep (or null), caption, log, texts, pool, mapping.
"""
from __future__ import annotations

import importlib.util
import json
import re
import sys
from collections import defaultdict
from math import factorial
from pathlib import Path

import numpy as np
from scipy.cluster.hierarchy import fcluster, linkage
from scipy.stats import beta

REPO = Path(__file__).resolve().parents[3]
PLACES, DRAWS, DEALS = 10, 2000, 10_000


def d64():
    spec = importlib.util.spec_from_file_location("second_d64", next((REPO / "results/h21").glob("d64*/run.py")))
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


# ---------------------------------------------------------------- the pool

class Pool:
    def __init__(self, files: dict):
        manifest = json.loads(Path(files["manifest"]).read_text())
        known = {}
        for text in Path(files["routes"]).read_text().splitlines():
            item = json.loads(text)
            if item.get("success") is not None:
                known[str(item["id"])] = not item["success"]
        manifest = [entry for entry in manifest if str(entry["id"]) in known]
        self.types = self.admitted(manifest, known)
        if files.get("keep"):
            keep = set(Path(files["keep"]).read_text().split())
            manifest = [entry for entry in manifest if str(entry["id"]) in keep]
        name = lambda entry: re.sub(r"-s\d+$", "", entry["pair"])
        self.n_routes, self.pairs = len(manifest), sorted({name(entry) for entry in manifest})
        self.fails = [str(entry["id"]) for entry in manifest if known[str(entry["id"])]]
        spot = {pair: i for i, pair in enumerate(self.pairs)}
        self.pair_of = {str(entry["id"]): spot[name(entry)] for entry in manifest}
        self.unseen = {str(entry["id"]) for entry in manifest if entry["role"] == "pilot_slice"} & set(self.fails)
        self.type_of_pair = np.full(len(self.pairs), -1)
        for entry in manifest:
            if str(entry["id"]) in self.unseen:
                for i, unit in enumerate(self.types):
                    if unit in entry["practice_gaps"]:
                        self.type_of_pair[spot[name(entry)]] = i
        picks = np.random.default_rng(0).integers(0, len(self.pairs), size=(DRAWS, len(self.pairs)))
        self.weight = {0: self.weights(picks)}

    def weights(self, picks: np.ndarray) -> np.ndarray:
        """(pairs, 1 + draws): the first column is the pool as it is."""
        return np.vstack([np.ones(len(self.pairs)), *(np.bincount(row, minlength=len(self.pairs)) for row in picks)]).T

    def stream(self, seed: int) -> np.ndarray:
        if seed not in self.weight:
            self.weight[seed] = self.weights(np.random.default_rng(seed).integers(0, len(self.pairs), size=(DRAWS, len(self.pairs))))
        return self.weight[seed]

    @staticmethod
    def admitted(manifest: list, known: dict) -> list[str]:
        """A type counts with 5 failing drives or more and at least 1.5 times the twins' failure rate. The control type never counts."""
        tally = defaultdict(lambda: np.zeros(4, int))
        for entry in manifest:
            unseen = entry["role"] == "pilot_slice"
            for unit in entry["practice_gaps"] if unseen else entry["neighbourhood_of"]:
                tally[unit][[0, 1] if unseen else [2, 3]] += [known[str(entry["id"])], 1]
        return sorted(u for u, (a, n, b, m) in tally.items() if a >= 5 and m and 2 * a * m >= 3 * b * n and u != "F2D_Wall")

    # ---- scores

    def counts(self, run: list) -> tuple[np.ndarray, np.ndarray]:
        """For each group and pair: its failing drives with the object, and all of its failing drives."""
        seen, every = np.zeros((2, len(run), len(self.pairs)))
        for g, group in enumerate(run):
            for drive in group:
                every[g, self.pair_of[drive]] += 1
                seen[g, self.pair_of[drive]] += drive in self.unseen
        return seen, every

    def score(self, run: list, weight: np.ndarray) -> np.ndarray:
        """The mean over types of the mean over ten places of the best overlap so far, in every draw."""
        if not run:
            return np.zeros(weight.shape[1])
        seen, every = self.counts(run)
        whole, _ = self.counts([list(self.unseen)])
        total = np.zeros(weight.shape[1])
        for unit in range(len(self.types)):
            mine = self.type_of_pair == unit
            both = seen[:, mine] @ weight[mine]
            either = every @ weight + whole[0, mine] @ weight[mine] - both
            overlap = np.divide(both, either, out=np.zeros_like(both), where=either > 0)
            best = np.maximum.accumulate(overlap, axis=0)
            total += (best.sum(axis=0) + (PLACES - len(run)) * best[-1]) / PLACES
        return total / len(self.types)

    def row(self, runs: list, seed: int = 0) -> np.ndarray:
        return np.median([self.score(run[:PLACES], self.stream(seed)) for run in runs], axis=0)

    # ---- deals

    def cards(self) -> tuple[np.ndarray, list[np.ndarray]]:
        """The pairs with a failing drive of the object, and the sets of them that may trade places: as many failing drives, and a type that counts."""
        size = np.bincount([self.pair_of[drive] for drive in self.unseen], minlength=len(self.pairs))
        cards = np.flatnonzero(size)
        label = self.type_of_pair[cards]
        return cards, [np.flatnonzero((label >= 0) & (size[cards] == n)) for n in np.unique(size[cards][label >= 0])]

    def unread(self) -> bool:
        cards, trade = self.cards()
        label = self.type_of_pair[cards]
        behind = sum(map(len, trade))
        stuck = sum(len(some) for some in trade if len(set(label[some])) == 1)
        back = 1.0
        for some in trade:
            _, n = np.unique(label[some], return_counts=True)
            back *= np.prod([float(factorial(k)) for k in n]) / factorial(len(some))
        return 3 * stuck > behind or back >= 0.05

    def deals(self, stream: list[int], tries: int, matched: bool = True) -> np.ndarray:
        cards, trade = self.cards()
        rng, label = np.random.default_rng(stream), self.type_of_pair[cards]
        out = np.tile(label, (tries, 1))
        for some in trade if matched else [np.flatnonzero(label >= 0)]:
            out[:, some] = rng.permuted(out[:, some], axis=1)
        return out

    def dealt_score(self, runs: list, dealt: np.ndarray) -> np.ndarray:
        cards, _ = self.cards()
        whole = self.counts([list(self.unseen)])[0][0, cards]
        found = []
        for run in runs:
            seen, every = self.counts(run[:PLACES])
            total = np.zeros(len(dealt))
            for unit in range(len(self.types)):
                mine = (dealt == unit).astype(float)
                both = mine @ seen[:, cards].T
                overlap = both / np.maximum(every.sum(axis=1)[None] + (mine @ whole)[:, None] - both, 1e-300)
                best = np.maximum.accumulate(overlap, axis=1)
                total += (best.sum(axis=1) + (PLACES - len(seen)) * best[:, -1]) / PLACES
            found.append(total / len(self.types))
        return np.median(found, axis=0)


# ---------------------------------------------------------------- lists

def head(run: list, scored: set) -> list:
    """The first ten different groups, cut to the scored drives after that. A group that became a copy keeps its place."""
    kept = []
    for group in map(frozenset, run):
        if group not in kept:
            kept.append(group)
    return [sorted(group & scored) for group in kept[:PLACES]]


def separate(named: list[tuple[str, set]], smallest: bool = False) -> list[list[str]]:
    """Each drive stays in the largest (or the smallest) group that names it. Equal sizes go by name."""
    order = sorted(named, key=lambda item: ((1 if smallest else -1) * len(item[1]), item[0]))
    rank = {name: i for i, (name, _) in enumerate(order)}
    home = defaultdict(set)
    for drive in set().union(*(group for _, group in named)):
        home[min((name for name, group in named if drive in group), key=rank.get)].add(drive)
    return [sorted(group) for _, group in sorted(home.items(), key=lambda item: (-len(item[1]), item[0]))]


def by_size(labels: np.ndarray, ids: list[str]) -> list[list[str]]:
    return sorted(([ids[i] for i in np.flatnonzero(labels == n)] for n in sorted(set(labels))), key=len, reverse=True)


def nested(run: list, points: np.ndarray, ids: list[str], to_the_end: bool = False) -> list[tuple[int, ...]]:
    """Whole groups joined step by step (Ward, each group at the middle of its drives). The list as numbers of the groups that are joined.
    `to_the_end` is the log's rule: its last cut is the number of its groups, also if that is 4 (the plan's note on 4 groups)."""
    where = {drive: i for i, drive in enumerate(ids)}
    home = {drive: g for g, group in enumerate(run) for drive in group}
    placed = [drive for drive in ids if drive in home]
    middle = np.array([points[[where[d] for d in group]].mean(axis=0) for group in run])
    tree = linkage(np.array([middle[home[drive]] for drive in placed]), "ward")
    found, cuts = [], [k for k in (2, 3, 5) if k <= len(run)] + list(range(6, len(run) + 1))
    for cut in sorted({*cuts, len(run)}) if to_the_end else cuts:
        if cut > 5 and len(found) >= PLACES:
            break
        for group in by_size(fcluster(tree, cut, "maxclust"), placed):
            parts = tuple(sorted({home[drive] for drive in group}))
            if parts not in found:
                found.append(parts)
    return found[:PLACES]


def union(run: list, parts: list[tuple]) -> list:
    return [[drive for g in some for drive in run[g]] for some in parts]


def kind_points(named: list[tuple[str, set]], ids: list[str]) -> np.ndarray:
    return np.array([[drive in group for _, group in named] for drive in ids], float)


def text_points(files: dict, ids: list[str]) -> np.ndarray:
    module = d64()
    found = json.loads(Path(files["texts"]).read_text())[files["pool"]]
    route = {str(key): str(item["route"]) for key, item in json.loads(Path(files["mapping"]).read_text())["mapping"].items()}
    texts = {route[str(item["id"])]: [word.stem for word in module.words(item)] for item in found["captions"]}
    return np.asarray(module.weigher().fit_transform([texts[drive] for drive in ids]).todense())


# ---------------------------------------------------------------- numbers

def cell(lead: np.ndarray) -> list[float]:
    return [float(lead[0]), *map(float, np.percentile(lead[1:], [2.5, 97.5]))]


def share(printed: float, dealt: np.ndarray) -> float:
    return (int(np.sum(dealt >= printed - 1e-12)) + 1) / (len(dealt) + 1)


def random_run(sizes: list[int], order: np.ndarray) -> list:
    ends = np.cumsum([size * len(order) // sum(sizes) for size in sizes])
    return [list(part) for part in np.split(order, ends)[:-1]]


def too_often(count: int, tries: int) -> bool:
    return count > 0 and beta.ppf(0.025, count, tries - count + 1) > 0.025


class Read:
    def __init__(self, files: dict):
        self.pool = pool = Pool(files)
        scored, self.ids = set(pool.fails), sorted(pool.fails)
        (runs,) = json.loads(Path(files["caption"]).read_text()).values()
        self.captions = [head(run["axes"], scored) for run in runs]
        axes = json.loads(Path(files["log"]).read_text())["axes"]
        self.printed = head([axis["rollouts"] for axis in axes], scored)
        named = [(axis["name"], set(axis["rollouts"]) & scored) for axis in axes]
        self.named = sorted(((name, group) for name, group in named if group), key=lambda item: (-len(item[1]), item[0]))
        self.same = head([group for _, group in self.named], scored)
        self.two = {drive for axis in axes for drive in axis["rollouts"]} != scored
        self.way1, kinds = separate(self.named), kind_points(self.named, self.ids)
        self.parts_log = nested(self.way1, kinds, self.ids, to_the_end=True)
        words = text_points(files, self.ids)
        self.parts = [nested(run, words, self.ids) for run in self.captions]
        self.other = {"smallest": [separate(self.named, smallest=True)],
                      "kinds cut into K": [by_size(fcluster(linkage(kinds, "ward"), len(run), "maxclust"), self.ids) for run in self.captions]}
        self.forms = {"printed": (self.captions, [self.printed]), "way 1": (self.captions, [self.way1]),
                      "way 2": ([union(run, parts) for run, parts in zip(self.captions, self.parts)], [union(self.way1, self.parts_log)])}

    def leads(self) -> dict:
        row = self.pool.row
        found = {name: cell(row(a) - row(b)) for name, (a, b) in self.forms.items()}
        if self.two:
            found["same failures"] = cell(row(self.captions) - row([self.same]))
        return found | {name: cell(row(self.captions) - row(runs)) for name, runs in self.other.items()}

    def dealt(self) -> dict:
        if self.pool.unread():
            return {}
        deals, found = self.pool.deals([63, 5, 1], DEALS), {}
        for name, (a, b) in self.forms.items():
            printed = float(self.pool.row(a)[0] - self.pool.row(b)[0])
            leads = self.pool.dealt_score(a, deals) - self.pool.dealt_score(b, deals)
            side = 1 if printed > 0 or name == "printed" else -1
            found[name] = (share(side * printed, side * leads), float(leads.mean()))
        own = self.pool.dealt_score([self.printed], deals)
        return found | {"log alone": (share(float(self.pool.row([self.printed])[0]), own), float(own.mean()))}

    def no_signal(self, tries: int) -> dict:
        """How often each row is named, with random drives in the captions' groups and the log's drives swapped."""
        count = {name: [0, 0] for name in self.forms}
        drives = sorted({drive for group in self.printed for drive in group})
        for attempt in range(tries):
            rng = np.random.default_rng([3, attempt])
            runs = [random_run([len(group) for group in run], rng.permutation(self.ids)) for run in self.captions]
            swap = dict(zip(drives, np.random.default_rng([75, 1, attempt]).permutation(drives)))
            log, way1 = ([[swap[drive] for drive in group] for group in run] for run in (self.printed, self.way1))
            rows = {"printed": (runs, log), "way 1": (runs, way1),
                    "way 2": ([union(run, parts) for run, parts in zip(runs, self.parts)], union(way1, self.parts_log))}
            for name, (a, b) in rows.items():
                _, low, high = cell(self.pool.row(a) - self.pool.row([b]))
                count[name][0] += low > 1e-12
                count[name][1] += high < -1e-12
        return count

    def shuffled_types(self, tries: int) -> dict:
        """The real lists, with the failing pairs dealt to the types by D63's main deal."""
        count, own, cards = {name: [0, 0] for name in self.forms}, self.pool.type_of_pair.copy(), self.pool.cards()[0]
        for attempt in range(tries):
            self.pool.type_of_pair = own
            dealt = self.pool.deals([75, 2, attempt], 1, matched=False)[0]
            self.pool.type_of_pair = own.copy()
            self.pool.type_of_pair[cards] = dealt
            for name, (a, b) in self.forms.items():
                _, low, high = cell(self.pool.row(a) - self.pool.row(b))
                count[name][0] += low > 1e-12
                count[name][1] += high < -1e-12
        self.pool.type_of_pair = own
        return count


def main() -> None:
    files, tries = json.loads(Path(sys.argv[1]).read_text()), int(sys.argv[2]) if len(sys.argv) > 2 else 1000
    read = Read(files)
    pool = read.pool
    print(f"{pool.n_routes} routes, {len(pool.fails)} failing, {len(pool.types)} types; two versions: {read.two}; matched deal unread: {pool.unread()}")
    print("log's score", round(float(pool.row([read.printed])[0]), 6), "groups", len(read.printed), len(read.way1), len(read.parts_log))
    for name, (point, low, high) in read.leads().items():
        print(f"{name}: {point:+.6f} [{low:.6f}, {high:.6f}]")
    for name, (part, mean) in read.dealt().items():
        print(f"deal, {name}: share {part:.4f}, mean {mean:+.6f}")
    for title, found in (("no signal", read.no_signal(tries)), ("shuffled types", read.shuffled_types(tries))):
        print(title, {name: tuple(two) for name, two in found.items()}, "too often:", [name for name, two in found.items() if any(too_often(n, tries) for n in two)])


if __name__ == "__main__":
    main()
