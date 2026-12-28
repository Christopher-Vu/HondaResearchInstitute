"""Code audit r57, part 1: how often does a list that cannot know the failure types get a yes?

    export OMP_NUM_THREADS=2 PYTHONPATH=src; A=results/h21/code-audit-20261228-r57; P=/opt/miniconda3/bin/python
    $P $A/alarms.py run     # about 45 minutes with two processes; writes alarms/*.json
    $P $A/alarms.py show > $A/alarms.txt
"""
import json
import sys

import numpy as np

import base
from base import d64

OUT = base.HERE / "alarms"
WAYS, POOLS = ("S0", "S1", "S2"), ("s27_31", "s27_29", "s30_31", "h29_shape")
TEXTS, DEALS, CHUNK = (d64.REST, d64.FULL), 1999, 200
TRIES = {"S0": (400, 400), "S1": (1000, 2000), "S2": (1000, 2000)}  # a stored pool, H29's shape
MORE = {("S0", "s27_31"): 2000}  # added after the first 400 read 0.077, where the deal itself must give 0.05
SETS, SET_LISTS = [tuple(range(12 + 6 * i, 18 + 6 * i)) for i in range(20)], 300


class Shuffler:
    """Which text every drive gets. Pairs are the failing pairs, in a unit or not; twins of no failing pair keep their text."""

    def __init__(self, src):
        self.pairs = len(src.table.pairs)
        self.mine = [[np.flatnonzero((src.pair == p) & (src.unseen == role)) for role in (True, False)] for p in range(self.pairs)]
        self.count = np.array([len(m[0]) for m in self.mine])
        self.twins = np.flatnonzero((src.pair >= 0) & ~src.unseen)
        self.texts = len(src.pair)

    def swapped(self, random) -> np.ndarray:
        """Every pair takes the texts of another pair with equally many failing drives."""
        donor = np.arange(self.pairs)
        for n in np.unique(self.count):
            cards = np.flatnonzero(self.count == n)
            donor[cards] = random.permutation(cards)
        return donor

    def texts_of(self, way: str, random) -> np.ndarray:
        found = np.arange(self.texts)
        donor = random.integers(self.pairs, size=self.pairs) if way == "S2" else self.swapped(random)
        for pair, (seen, twins) in enumerate(self.mine):
            theirs, their_twins = self.mine[donor[pair]]
            found[seen] = random.choice(theirs, len(seen)) if way == "S2" else random.permutation(theirs)
            if way == "S0" or not len(twins):
                continue
            pool = their_twins if len(their_twins) else self.twins
            again = way == "S2" or len(pool) != len(twins)
            found[twins] = random.choice(pool, len(twins), replace=again) if again else random.permutation(pool)
        return found


def types_of(src) -> np.ndarray:
    by_id = {r["id"]: r for r in src.model.routes}
    kind = {int(p): by_id[route]["practice_gaps"][0] for route, p, seen in zip(src.routes, src.pair, src.unseen) if seen}
    return np.array([kind[p] for p in range(len(src.table.pairs))])


def like_h29(types: np.ndarray, count: np.ndarray, random) -> np.ndarray:
    """Units of 16 failing pairs: 5 types other than Wall, each with at least 5 failing drives, exactly one pair stuck in the matched deal."""
    names = sorted(set(types) - {"F2D_Wall"})
    while True:
        picked = random.choice(names, 5, replace=False)
        cards = np.flatnonzero(np.isin(types, picked))
        if len(cards) < 16:
            continue
        cards, labels = random.choice(cards, 16, replace=False), np.full(len(types), -1)
        labels[cards] = [list(picked).index(t) for t in types[cards]]
        if all(count[labels == u].sum() >= 5 for u in range(5)) and base.can_move(labels, count) == 15:
            return labels


def one_try(src, shuffler, way: str, shape: bool, types, random, seed_sets) -> dict:
    labels = like_h29(types, shuffler.count, random) if shape else src.table.labels
    units, table = int(labels.max()) + 1, base.small_pair_table(src)
    whose = shuffler.texts_of(way, random)
    dealt = base.deal(labels, shuffler.count, DEALS, random)
    (behaviour,) = src.table.lists[d64.RIVAL]
    rival = base.Counts(table, [behaviour[:, src.place][:, whose]])
    rival_real, rival_null = rival.scores(labels[None], units)[0], rival.scores(dealt, units)
    out = {}
    for name in TEXTS[:1] if len(seed_sets) > 2 else TEXTS:
        weights = d64.weigher().fit_transform([src.texts[name][i] for i in whose])
        for n, seeds in enumerate(seed_sets):
            counts = base.Counts(table, base.one_hot(d64.ranked_groups(weights, seeds)))
            real, null = counts.scores(labels[None], units)[0], counts.scores(dealt, units)
            out[f"{name}|{n}"] = [base.share(null, real), base.share(null - rival_null, real - rival_real)]
    return out


def job(task) -> None:
    way, pool, chunk, tries = task
    src = base.source("s27_31" if pool == "h29_shape" else pool)
    assert sum(b.sum() for b in src.table.lists[d64.RIVAL]) == sum(b[:, src.place].sum() for b in src.table.lists[d64.RIVAL]), "a listed drive has no text"
    shuffler, types = Shuffler(src), types_of(src)
    sets = SETS if way == "sets" else [d64.SEEDS, d64.OTHER_SEEDS]
    code = 9 if way == "sets" else WAYS.index(way)
    found = [one_try(src, shuffler, "S1" if way == "sets" else way, pool == "h29_shape", types, base.rng(1, code, POOLS.index(pool), chunk, i), sets) for i in range(tries)]
    (OUT / f"{way}-{pool}-{chunk}.json").write_text(json.dumps(found) + "\n")


def run() -> None:
    OUT.mkdir(exist_ok=True)
    jobs = [(way, pool, c, CHUNK) for pool in POOLS for way in WAYS for c in range(MORE.get((way, pool), TRIES[way][pool == "h29_shape"]) // CHUNK)]
    jobs += [("sets", "h29_shape", c, 100) for c in range(SET_LISTS // 100)]
    base.side_by_side(job, [j for j in jobs if not (OUT / f"{j[0]}-{j[1]}-{j[2]}.json").exists()], processes=2)


def load(way: str, pool: str) -> list[dict]:
    return [x for path in sorted(OUT.glob(f"{way}-{pool}-*.json")) for x in json.loads(path.read_text())]


def show() -> None:
    print("Measured. Rate of a yes (matched share of 0.05 or less) for word groups of texts that were handed to other routes. 1,999 deals a try. Exact 95% intervals.\n")
    for way in WAYS:
        for pool in POOLS:
            found = load(way, pool)
            if not found:
                continue
            tries = len(found)
            print(f"{way}, {base.NAMES[pool]}, {tries} tries")
            for name in TEXTS:
                yes = np.array([[[f[f"{name}|{n}"][k] <= 0.05 + base.TIE for k in (0, 1)] for n in (0, 1)] for f in found])
                low = np.mean([f[f"{name}|0"][0] <= 0.001 + base.TIE for f in found])
                print(f"  {name:5s} alone {base.rate(yes[:, 0, 0].sum(), tries)}; both sets of K-means seeds {base.rate(yes[:, :, 0].all(axis=1).sum(), tries, False)}; "
                      f"share of 0.001 or less {low:.4f}; lead over behaviour {base.rate(yes[:, 0, 1].sum(), tries)}")
    found = load("sets", "h29_shape")
    alone, lead = (np.array([sum(f[f"{d64.REST}|{n}"][k] <= 0.05 + base.TIE for n in range(20)) for f in found]) for k in (0, 1))
    print(f"\nRest, S1, H29's shape, {len(found)} lists without a link, each grouped with 20 sets of six K-means seeds")
    for name, got, seen in (("alone", alone, 10), ("lead over behaviour", lead, 8)):
        some = np.mean((got > 0) & (got < 20))
        print(f"  {name}: some sets say yes and some do not in {some:.3f} of lists; no yes at all in {np.mean(got == 0):.3f}; "
              f"at least {seen} of 20 (H29's recount) in {base.rate((got >= seen).sum(), len(got), False)}")


if __name__ == "__main__":
    {"run": run, "show": show}[sys.argv[1]]()
