"""Second reader of code audit r57: attacks on its findings, with this file's own scorer, deals and random streams (they start with 571). D64's loader is used, and nothing else of the audit but `base.source`, which stops if D64's stored margins do not come back.

    export OMP_NUM_THREADS=2 PYTHONPATH=src; A=results/h21/code-audit-20261228-r57; P=/opt/miniconda3/bin/python
    for part in roads likeness twins length cuts; do $P $A/second_read.py $part; done > $A/second-read.txt

Written after the audit's results were known. It prints counts and totals only: no text, word, route or failure type.
"""
import json
import sys

import numpy as np
from sklearn.cluster import KMeans
from sklearn.feature_extraction.text import TfidfVectorizer

import base
from base import d64

DEALS, KMEANS = 5000, {"0 to 5": range(6), "6 to 11": range(6, 12)}
MANIFEST = base.REPO / "configs/rollout/f2d-h27-s27.manifest.json"


def rng(*stream):
    return np.random.default_rng([571, *stream])


class Pool:
    def __init__(self, which: str):
        self.src = src = base.source("s27_31", which)
        self.which, self.labels, self.pairs = which, src.table.labels, list(src.table.pairs)
        self.inside = np.flatnonzero(self.labels >= 0)
        by_id = {r["id"]: r for r in src.model.routes}
        self.key = np.array([d64.views.pair_key(by_id[r]) for r in src.routes])
        self.seen = src.unseen
        self.mine = {p: np.flatnonzero((self.key == self.pairs[p]) & self.seen) for p in self.inside}
        self.twins = {p: np.flatnonzero((self.key == self.pairs[p]) & ~self.seen) for p in self.inside}
        self.count = np.array([len(self.mine[p]) for p in self.inside])
        self.unit = self.labels[self.inside]
        named = {}
        for entry in json.loads(MANIFEST.read_text()):
            named.setdefault(entry["pair"], {})["object" if entry["role"] == "pilot_slice" else "twin"] = entry["scenario"]
        self.scenario = {who: np.array([str(named[self.pairs[p]][who]) for p in self.inside]) for who in ("object", "twin")}
        self.every = named

    def deals(self, unit, classes, random, tries=DEALS):
        out = np.tile(unit, (tries, 1))
        for one in set(classes):
            cards = np.flatnonzero((classes == one) & (unit >= 0))
            for row in out:
                row[cards] = row[random.permutation(cards)]
        return out

    def score(self, runs, unit_rows):
        """The locked score, unit by unit and run by run, for every row of units."""
        units, per_run = range(unit_rows.max() + 1), []
        for run in runs:
            sizes = np.bincount(run)
            order = np.lexsort(([np.flatnonzero(run == g)[0] for g in range(len(sizes))], -sizes))
            held = np.array([[np.sum(run[self.mine[p]] == g) for g in order] for p in self.inside], float)
            total = np.zeros(len(unit_rows))
            for u in units:
                member = (unit_rows == u).astype(float)
                both, drives = member @ held, member @ self.count
                best = np.maximum.accumulate(both / (sizes[order] + drives[:, None] - both), axis=1)
                total += (best.sum(axis=1) + (10 - best.shape[1]) * best[:, -1]) / 10
            per_run.append(total / len(units))
        return np.median(per_run, axis=0)

    def read(self, runs, unit, dealt):
        real, null = self.score(runs, unit[None])[0], self.score(runs, dealt)
        return real - null.mean(), (np.sum(null >= real - 1e-12) + 1) / (len(null) + 1)


def groups(texts, seeds):
    weights = TfidfVectorizer(analyzer=list, min_df=2, sublinear_tf=True).fit_transform(texts)
    return [KMeans(10, n_init=10, random_state=s).fit_predict(weights) for s in seeds]


def renumbered(unit):
    names = sorted(set(unit[unit >= 0]))
    return np.array([names.index(u) if u >= 0 else -1 for u in unit])


def likeness(pool: Pool) -> None:
    """Does the base twins' likeness go away because the roads are taken out, or because half of the couples are?"""
    weights = pool.src.weights[d64.REST]
    print(f"\n{pool.which} descriptions. Likeness of the rests, and what is left without couples that share the scenario of either route")
    same = np.zeros((len(pool.inside),) * 2, bool)
    for names in pool.scenario.values():
        same |= (names[:, None] == names) & (names != "None")[:, None]
    fails = np.array([len(pool.twins[p]) > 0 for p in pool.inside])
    for who, rows, use in (("base twins", pool.twins, fails), ("drives with the object, the same pairs", pool.mine, fails), ("drives with the object, all pairs", pool.mine, np.ones(len(fails), bool))):
        cards = np.flatnonzero(use)
        mean = np.array([np.asarray(weights[rows[pool.inside[c]]].mean(axis=0)).ravel() for c in cards])
        like, unit = mean @ mean.T, pool.unit[cards]
        a, b = np.triu_indices(len(cards), 1)
        value, shared = like[a, b], same[np.ix_(cards, cards)][a, b]
        dealt = pool.deals(pool.unit, pool.count, rng(1))[:, cards]
        real_in, null_in = unit[a] == unit[b], dealt[:, a] == dealt[:, b]

        def excess(kept):
            null = np.array([value[kept & row].mean() if (kept & row).any() else np.inf for row in null_in])
            real = value[kept & real_in].mean()
            return real - null[np.isfinite(null)].mean(), (np.sum(null >= real - 1e-12) + 1) / (len(null) + 1)
        every, apart = excess(np.ones(len(a), bool)), excess(~shared)
        n_all, n_apart = real_in.sum(), (real_in & ~shared).sum()
        print(f"  {who}: all {n_all} couples: {every[0]:+.3f} above dealt, share {every[1]:.4f}; without a shared scenario {n_apart}: {apart[0]:+.3f}, share {apart[1]:.4f}")
        random, in_unit, yes, low = rng(2), np.flatnonzero(real_in), 0, 0
        for _ in range(400):
            kept = np.ones(len(a), bool)
            kept[random.choice(in_unit, n_all - n_apart, replace=False)] = False
            kept[random.choice(np.flatnonzero(~real_in), np.sum(shared & ~real_in), replace=False)] = False
            got = excess(kept)
            yes, low = yes + (got[1] <= 0.05), low + (got[0] <= apart[0])
        print(f"    as many couples left out at random, 400 draws: a yes in {yes}, an excess as low as without the shared scenarios in {low}")


def twins(pool: Pool) -> None:
    """The twins' texts in place of the pairs' own are copies: several drives of a pair get one text. The pairs' own texts are copied in the same way here."""
    few = renumbered(np.where([len(pool.twins[p]) > 0 for p in pool.inside], pool.unit, -1))
    both = np.flatnonzero(few >= 0)
    dealt = pool.deals(few, pool.count, rng(3), 2000)
    print(f"\n{pool.which} descriptions. {len(both)} pairs whose two routes fail, 150 draws. 'Copied' draws as many different texts of the pair as its twin has, and then copies them")
    for name in (d64.REST, d64.OBJECT, d64.FULL):
        texts, found = pool.src.texts[name], {"the pairs' own, not copied": [], "the pairs' own, copied": [], "the twins', copied": [], "another pair's twins', copied": []}
        for i in range(150):
            random = rng(4, i)
            seeds = random.integers(10**6, size=6)
            swap = dict(zip(both, random.permutation(both)))
            whose = {k: np.arange(len(texts)) for k in found}
            for c in both:
                mine, twin = pool.mine[pool.inside[c]], pool.twins[pool.inside[c]]
                few_own = random.choice(mine, min(len(twin), len(mine)), replace=False)
                whose["the pairs' own, copied"][mine] = random.choice(few_own, len(mine))
                whose["the twins', copied"][mine] = random.choice(twin, len(mine))
                whose["another pair's twins', copied"][mine] = random.choice(pool.twins[pool.inside[swap[c]]], len(mine))
            for k, pick in whose.items():
                found[k].append(pool.read(groups([texts[j] for j in pick], seeds), few, dealt))
        for k, cells in found.items():
            margin, share = np.array(cells).T
            print(f"  {name}, {k}: margin mean {margin.mean():+.3f}, middle 80% {np.quantile(margin, 0.1):+.3f} to {np.quantile(margin, 0.9):+.3f}; a yes in {np.sum(share <= 0.05)} of 150")
        gap = np.array(found["the twins', copied"])[:, 0] - np.array(found["the pairs' own, copied"])[:, 0]
        print(f"    twins' minus own, both copied: {gap.mean():+.3f}, the twins' as high or higher in {np.sum(gap >= 0)} of 150")


def length(pool: Pool) -> None:
    """The audit held length fixed only as 'above or below the median'. Here every rest is cut to equally many random words, and the length is split in finer classes."""
    texts, words = pool.src.texts[d64.REST], np.array([len(t) for t in pool.src.texts[d64.REST]])
    dealt = pool.deals(pool.unit, pool.count, rng(5), 2000)
    print(f"\n{pool.which} descriptions. The rest has {words.min()} to {words.max()} words, median {np.median(words):.0f}")
    for size in (words.min(), 40):
        cells = []
        for i in range(100):
            random = rng(6, i)
            cut = [[t[j] for j in np.sort(random.choice(len(t), min(size, len(t)), replace=False))] for t in texts]
            cells.append(pool.read(groups(cut, random.integers(10**6, size=6)), pool.unit, dealt))
        margin, share = np.array(cells).T
        print(f"  every rest cut to {size} random words: margin {margin.mean():+.3f}, a yes in {np.sum(share <= 0.05)} of 100")
    mean = np.array([words[pool.mine[p]].mean() for p in pool.inside])
    third = np.digitize(mean, np.quantile(mean, [1 / 3, 2 / 3]))
    for name, more in (("length in thirds", third), ("the twin's scenario and nothing else", np.unique(pool.scenario["twin"], return_inverse=True)[1]), ("no more than D64's deal", 0 * third)):
        classes = more if "nothing else" in name else pool.count * 100 + more
        strict = pool.deals(pool.unit, classes, rng(7))
        cells = [pool.read(groups(texts, seeds), pool.unit, strict) for seeds in KMEANS.values()]
        print(f"  deal that holds {name}: " + "; ".join(f"seeds {k}: margin {c[0]:+.3f}, share {c[1]:.4f}" for k, c in zip(KMEANS, cells)))


def cuts(pool: Pool) -> None:
    """The strongest cut that the audit names and does not make: the unlisted words that are most tied to their route, as much weight as the strict cut takes. And 20 other sets of K-means seeds."""
    full = pool.src.texts[d64.FULL]
    plain = TfidfVectorizer(analyzer=list, min_df=2, sublinear_tf=True, norm=None).fit(full)
    square, stems = plain.transform(full).toarray() ** 2, plain.get_feature_names_out()
    share = (square / square.sum(axis=1, keepdims=True)).mean(axis=0)
    has = square > 0
    group = np.array([f"{k} {s}" for k, s in zip(pool.key, pool.seen)])
    other = (group[:, None] == group) & ~np.eye(len(group), dtype=bool)
    some = other.any(axis=1)
    again = (other[some].astype(float) @ has) / other[some].sum(axis=1)[:, None]
    with np.errstate(invalid="ignore"):
        tie = np.nan_to_num((again * has[some]).sum(axis=0) / has[some].sum(axis=0)) - has.mean(axis=0)
    listed = np.array([s in d64.STRICT for s in stems])
    content = {w.stem for t in pool.src.words for w in t if w.text not in d64.FUNCTION_WORDS} - d64.FUNCTION_STEMS
    free = np.flatnonzero([s in content and not l for s, l in zip(stems, listed)])
    rest = plain.transform(pool.src.texts[d64.REST]).toarray() ** 2
    target = np.mean(1 - rest.sum(axis=1) / square.sum(axis=1))
    order = free[np.argsort(-tie[free])]
    out = order[:np.searchsorted(np.cumsum(share[order]), target) + 1]
    weigh = lambda s: np.average(tie[s], weights=share[s])
    print(f"\n{pool.which} descriptions. Tie to the route beyond chance: listed words {weigh(np.flatnonzero(listed)):.2f}, the most tied unlisted words of the strict cut's weight ({target:.3f}) {weigh(out):.2f}")
    dealt, gone = pool.deals(pool.unit, pool.count, rng(8)), set(stems[out])
    texts = {"full": full, "rest": pool.src.texts[d64.REST], "without the most tied unlisted words": [[w for w in t if w not in gone] for t in full]}
    for name, found in texts.items():
        cells = [pool.read(groups(found, seeds), pool.unit, dealt) for seeds in [*KMEANS.values(), *(range(500 + 6 * i, 506 + 6 * i) for i in range(20))]]
        margin, share_of = np.array(cells).T
        print(f"  {name}: seeds 0 to 5 {margin[0]:+.3f}, 6 to 11 {margin[1]:+.3f}; 20 fresh sets: {margin[2:].min():+.3f} to {margin[2:].max():+.3f}, median {np.median(margin[2:]):+.3f}, a yes in {np.sum(share_of[2:] <= 0.05)} of 20")


def roads(pool: Pool) -> None:
    """How often two pairs share a named scenario, whether that goes with the units, and how many units still have couples when such couples are left out."""
    print("\nCouples of pairs that share a named scenario")
    a, b = np.triu_indices(len(pool.inside), 1)
    one, dealt, left = pool.unit[a] == pool.unit[b], pool.deals(pool.unit, pool.count, rng(9)), {}
    for who, names in pool.scenario.items():
        shared = (names[a] == names[b]) & (names[a] != "None")
        left[who], null = ~shared, np.array([np.sum(shared & (row[a] == row[b])) for row in dealt])
        print(f"  route {who}, {len(names)} pairs in units: {shared[one].sum()} of {one.sum()} in one unit ({shared[one].mean():.0%}), {shared[~one].sum()} of {(~one).sum()} in two ({shared[~one].mean():.0%}); "
              f"in one unit when dealt: {null.mean():.1f} on average, share {(np.sum(null >= shared[one].sum()) + 1) / (DEALS + 1):.4f}")
    fails = np.array([len(pool.twins[p]) > 0 for p in pool.inside])
    for who, use in (("all pairs", np.ones(len(a), bool)), ("pairs whose twin fails too", fails[a] & fails[b])):
        for how, kept in (("nothing left out", use), ("without a shared scenario of the twin", use & left["twin"]), ("without a shared scenario of the route with the object", use & left["object"])):
            print(f"  {who}, {how}: {np.sum(kept & one)} couples in one unit, from {len(set(pool.unit[a][kept & one]))} of 7 units")
    twin = np.array([e["twin"] is None for e in pool.every.values()])
    print(f"  twins that name no scenario: {np.sum(pool.scenario['twin'] == 'None')} of {len(pool.inside)} in units, {twin.sum()} of {len(twin)} in all")
    print("\nThe audit's own stored cuts, first descriptions, mean over ten sets of K-means seeds: a line through the first and the fifth kind")
    many, tie = (json.loads((base.HERE / f"cuts/{name}.json").read_text()) for name in ("many-seeds", "tie"))
    x, y = ([np.mean(v) for v in pair] for pair in ((tie["first"]["cuts"][0], tie["first"]["cuts"][4]), (many["as stored"], many["as route-bound"])))
    at = tie["first"]["listed"]
    print(f"  tie {x[0]:.2f} margin {y[0]:+.3f}, tie {x[1]:.2f} margin {y[1]:+.3f}; read at the listed words' {at:.2f}: {y[0] + (y[1] - y[0]) / (x[1] - x[0]) * (at - x[0]):+.3f}; the rest {np.mean(many['rest']):+.3f}")


if __name__ == "__main__":
    part = {"likeness": likeness, "twins": twins, "length": length, "cuts": cuts, "roads": roads}[sys.argv[1]]
    for which in ("first",) if sys.argv[1] == "roads" else sys.argv[2:] or ("first", "second"):
        part(Pool(which))
