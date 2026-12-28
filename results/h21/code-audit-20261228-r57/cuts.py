"""Code audit r57, part 4: does "losing the object's words costs more" hang on how the random cuts are drawn?

    export OMP_NUM_THREADS=2 PYTHONPATH=src; A=results/h21/code-audit-20261228-r57; P=/opt/miniconda3/bin/python
    $P $A/cuts.py run first; $P $A/cuts.py run second; $P $A/cuts.py seeds; $P $A/cuts.py keep; $P $A/cuts.py tie; $P $A/cuts.py sets    # about 80 minutes with one process; writes cuts/*.json
    $P $A/cuts.py show > $A/cuts.txt
"""
import json
import sys

import numpy as np
from scipy.sparse import csr_matrix
from sklearn.preprocessing import normalize

import base
from base import d64

OUT = base.HERE / "cuts"
KINDS = ("as stored", "by words", "any word", "as frequent", "as route-bound", "by the cut's own rule")
CUTS, NEAREST, FAST_DEALS = {"first": 1000, "second": 300}, 10, 2000
MANY = [tuple(range(200 + 6 * i, 206 + 6 * i)) for i in range(10)]


class Cutter:
    """The full texts of one pool as numbers, and ways to take words out of them at random. The weights are fitted on the full texts, as D64's random cuts."""

    def __init__(self, src, listed: frozenset = d64.STRICT):
        self.src, self.listed = src, listed
        self.fitted = d64.weigher(None).fit(src.texts[d64.FULL])
        self.stems, idf = self.fitted.get_feature_names_out(), self.fitted.idf_
        number = {s: i for i, s in enumerate(self.stems)}
        self.idf, words = idf, [w for text in src.words for w in text]
        self.text = np.repeat(np.arange(len(src.words)), [len(t) for t in src.words])
        self.stem = np.array([number.get(w.stem, -1) for w in words])
        starts = np.r_[True, self.text[1:] != self.text[:-1]]
        stop = np.array([w.after_mark for w in words]) | starts
        self.function = np.array([w.text in d64.FUNCTION_WORDS for w in words])
        self.never = np.array([w.stem in listed for w in words])
        one = ~stop & ~np.r_[True, self.function[:-1]]
        self.before = one, one & np.r_[False, one[:-1]]  # may the word one, or two, places before be taken with this one?
        self.squares = self.weights(np.ones(len(words), bool)).power(2)
        self.whole = np.asarray(self.squares.sum(axis=1)).ravel()
        self.share = np.asarray(self.squares.multiply(1 / self.whole[:, None]).mean(axis=0)).ravel()
        strict = np.concatenate([d64.taken(t, listed) for t in src.words])
        self.target, self.words_gone = self.lost(~strict), strict.sum() / len(src.words)
        self.tokens = np.bincount(self.stem[self.stem >= 0], minlength=len(self.stems)) / len(src.words)
        self.frequency = np.asarray((self.squares > 0).sum(axis=0)).ravel()
        content = {w.stem for w in words if w.text not in d64.FUNCTION_WORDS} - d64.FUNCTION_STEMS - listed
        self.free = np.flatnonzero([s in content for s in self.stems])
        self.unlisted = np.flatnonzero([s not in listed for s in self.stems])
        self.names = np.flatnonzero([s in listed for s in self.stems])
        self.bound = self.route_bound()

    def weights(self, keep: np.ndarray):
        ok = keep & (self.stem >= 0)
        size = len(self.stems)
        count = np.bincount(self.text[ok] * size + self.stem[ok], minlength=size * len(self.src.words)).reshape(-1, size).astype(float)
        np.log(count, out=count, where=count > 0)
        found = np.where(np.bincount(self.text[ok] * size + self.stem[ok], minlength=count.size).reshape(count.shape) > 0, count + 1, 0) * self.idf
        return csr_matrix(found)

    def lost(self, keep: np.ndarray) -> float:
        return float(np.mean(1 - np.asarray(self.weights(keep).power(2).sum(axis=1)).ravel() / self.whole))

    def route_bound(self) -> np.ndarray:
        """For each stem: how often it also stands in the other failing drives of the same route, given that it stands in one."""
        has = (self.squares > 0).toarray().astype(float)
        by_id = {r["id"]: r for r in self.src.model.routes}
        route = np.unique([f"{d64.views.pair_key(by_id[r])} {seen}" for r, seen in zip(self.src.routes, self.src.unseen)], return_inverse=True)[1]
        same = (route[:, None] == route) & ~np.eye(len(route), dtype=bool)
        others = same.sum(axis=1)
        some = others > 0
        also = (same[some] @ has) / others[some, None]
        stands = has[some].sum(axis=0)
        found = np.divide((has[some] * also).sum(axis=0), stands, out=np.full(has.shape[1], np.nan), where=stands > 0)
        return np.where(np.isnan(found), np.nanmedian(found), found)

    def enough(self, order: np.ndarray, size: np.ndarray, target: float) -> np.ndarray:
        gone = np.cumsum(size[order])
        assert gone[-1] >= target, "too few words are left to take"
        return order[:int(np.searchsorted(gone, target)) + 1]

    def like_the_listed(self, what: np.ndarray, random) -> np.ndarray:
        """Free stems that are each one of the ten nearest, not yet used, to a listed stem; the listed ones in random order, again and again."""
        spread = what.std(axis=0)
        left, out, gone = np.ones(len(self.free), bool), [], 0.0
        far = np.sqrt((((what[self.names][:, None] - what[self.free]) / spread) ** 2).sum(axis=2))
        while gone < self.target:
            for name in random.permutation(len(self.names)):
                near = np.flatnonzero(left)
                pick = near[random.choice(np.argsort(far[name, near], kind="stable")[:NEAREST])]
                left[pick] = False
                out.append(self.free[pick])
                gone += self.share[self.free[pick]]
                if gone >= self.target or not left.any():
                    break
            assert left.any() or gone >= self.target, "too few words are left to take"
        return np.array(out)

    def stems_out(self, kind: str, random) -> np.ndarray:
        if kind in ("as stored", "by words", "any word"):
            size, target = (self.tokens, self.words_gone) if kind == "by words" else (self.share, self.target)
            return self.enough(random.permutation(self.unlisted if kind == "any word" else self.free), size, target)
        often = np.log(self.frequency)[:, None].astype(float)
        return self.like_the_listed(often if kind == "as frequent" else np.column_stack([often, self.bound]), random)

    def by_rule(self, stems: np.ndarray) -> np.ndarray:
        """Which words stay if these stems go with up to two words before each. Listed words stay where they are."""
        hit = np.isin(self.stem, stems)
        gone = hit.copy()
        for back, may in enumerate(self.before, 1):
            gone[:-back] |= (hit & may)[back:]
        return ~(gone & ~self.never)

    def cut(self, kind: str, random):
        """The word weights that are left, each text scaled to length 1, and the share of the weight that is gone."""
        if kind != "by the cut's own rule":
            out = self.taken = self.stems_out(kind, random)
            left = np.ones(len(self.stems), bool)
            left[out] = False
            return normalize(self.weights(np.ones(len(self.stem), bool))[:, left]), float(self.share[out].sum())
        order, low, high = random.permutation(self.free), 0, len(self.free)
        while high - low > 1:  # the shortest start of the order that takes enough
            middle = (low + high) // 2
            low, high = (low, middle) if self.lost(self.by_rule(order[:middle])) >= self.target else (middle, high)
        keep, self.taken = self.by_rule(order[:high]), order[:high]
        return normalize(self.weights(keep)), self.lost(keep)

    def route_bound_of(self, stems: np.ndarray) -> float:
        """How route-bound these stems are, on average over their weight."""
        return float(np.average(self.bound[stems], weights=self.share[stems]))

    def only(self, kind: str, random):
        left = np.zeros(len(self.stems), bool)
        left[self.stems_out(kind, random)] = True
        return normalize(self.weights(np.ones(len(self.stem), bool))[:, left])


class Margins:
    """The margin of the groups that one table of weights gives, over the first of D64's own deals."""

    def __init__(self, src, deals: int = FAST_DEALS):
        self.table, self.labels, self.units, self.dealt = base.small_pair_table(src), src.table.labels, len(src.units), src.deals[:deals]

    def __call__(self, weights, seeds) -> float:
        return base.read(base.Counts(self.table, base.one_hot(d64.ranked_groups(weights, seeds))), self.labels, self.dealt, self.units)["margin"]


def save(name: str, found: dict) -> None:
    OUT.mkdir(exist_ok=True)
    (OUT / f"{name}.json").write_text(json.dumps(found) + "\n")


def run(which: str) -> None:
    src = base.source("s27_31", which)
    cutter, margin = Cutter(src), Margins(src)
    assert abs(cutter.target - src.stored["random_cut_weight"]["strict_cut"]) < 1e-9, "the strict cut takes another weight"
    rest = [margin(src.weights[d64.REST], seeds) for seeds in (d64.SEEDS, d64.OTHER_SEEDS)]
    for k, kind in enumerate(KINDS):
        found = []
        for i in range(CUTS[which]):
            weights, gone = cutter.cut(kind, base.rng(4, which == "second", k, i))
            found.append([margin(weights, d64.SEEDS), margin(weights, d64.OTHER_SEEDS), gone, cutter.route_bound_of(cutter.taken)])
        save(f"{which}-{k}", {"kind": kind, "rest": rest, "target": cutter.target, "listed_route_bound": cutter.route_bound_of(cutter.names), "cuts": found})


def seeds() -> None:
    src = base.source()
    cutter, margin = Cutter(src), Margins(src)
    many = lambda weights: [margin(weights, s) for s in MANY]
    out = {"rest": many(src.weights[d64.REST]), "full": many(src.weights[d64.FULL]), "object words": many(src.weights[d64.OBJECT])}
    for k in (0, 4):
        out[KINDS[k]] = [many(cutter.cut(KINDS[k], base.rng(4, 2, k, i))[0]) for i in range(300)]
    save("many-seeds", out)


def keep() -> None:
    src = base.source()
    cutter, margin = Cutter(src), Margins(src)
    out = {"object words": margin(src.weights[d64.OBJECT], d64.SEEDS)}
    for k in (0, 4):
        out[KINDS[k]] = [margin(cutter.only(KINDS[k], base.rng(4, 3, k, i)), d64.SEEDS) for i in range(1000)]
    save("keep", out)


def sets() -> None:
    """Added after the results: the main pool with the 20 other sets of six K-means seeds that H29's recount used, with every deal."""
    out = {}
    for which in CUTS:
        src = base.source("s27_31", which)
        table = base.small_pair_table(src)
        half = src.stored["first_seeds"]["rows"][d64.CAPTION]["margin"] / 2
        out[which] = {"half of the caption row's margin": half} | {name: [base.read(base.Counts(table, base.one_hot(d64.ranked_groups(src.weights[name], tuple(range(12 + 6 * i, 18 + 6 * i))))), src.table.labels, src.deals, len(src.units))
                                                                          for i in range(20)] for name in (d64.FULL, d64.OBJECT, d64.REST, d64.TRAFFIC)}
    save("sets", out)


def show_sets() -> None:
    print("\nAdded after the results: 20 other sets of six K-means seeds (12 to 131), all 10,000 deals")
    for which, found in json.loads((OUT / "sets.json").read_text()).items():
        half = found.pop("half of the caption row's margin")
        print(f"  {which} descriptions; the full text's margin is at least half of the caption row's in {sum(c['margin'] >= half for c in found[d64.FULL])} of 20")
        for name, cells in found.items():
            margins, shares = (np.array([c[k] for c in cells]) for k in ("margin", "share"))
            print(f"    {name}: margin {margins.min():+.3f} to {margins.max():+.3f}, median {np.median(margins):+.3f}; share {shares.min():.4f} to {shares.max():.4f}, a yes in {np.sum(shares <= 0.05)} of 20")
        fall = np.array([a["margin"] - b["margin"] for a, b in zip(found[d64.FULL], found[d64.REST])])
        print(f"    full minus rest: {fall.min():+.3f} to {fall.max():+.3f}, median {np.median(fall):+.3f}; the rest keeps {np.median([b['margin'] / a['margin'] for a, b in zip(found[d64.FULL], found[d64.REST])]):.0%} of the full text's margin (median)")


def tie() -> None:
    """Added after the results: the tie to the route beyond chance of the words that each cut took (the same random numbers again, no groups)."""
    out = {}
    for which in CUTS:
        cutter = Cutter(base.source("s27_31", which))
        beyond = cutter.bound - cutter.frequency / len(cutter.src.words)
        mean = lambda stems: float(np.average(beyond[stems], weights=cutter.share[stems]))
        best = cutter.enough(cutter.free[np.argsort(-beyond[cutter.free])], cutter.share, cutter.target)
        cuts = []
        for k, kind in enumerate(KINDS):
            for i in range(CUTS[which]):
                cutter.cut(kind, base.rng(4, which == "second", k, i))
                cuts.append(mean(cutter.taken))
        out[which] = {"listed": mean(cutter.names), "highest": mean(best), "cuts": np.reshape(cuts, (len(KINDS), -1)).tolist()}
    save("tie", out)


def show_tie() -> None:
    found = json.loads((OUT / "tie.json").read_text())
    print("\nAdded after the results: how tied to their route the taken words are, beyond chance (mean over their weight)")
    for which, tied in found.items():
        margins = [json.loads((OUT / f"{which}-{k}.json").read_text()) for k in range(len(KINDS))]
        print(f"  {which} descriptions: listed words {tied['listed']:.2f}; the highest that unlisted words of that weight can reach {tied['highest']:.2f}; " + ", ".join(f"{kind} {np.mean(t):.2f}" for kind, t in zip(KINDS, tied["cuts"])))
        for s, name in enumerate(("0 to 5", "6 to 11")):
            x, y = np.concatenate(tied["cuts"]), np.concatenate([np.array(m["cuts"])[:, s] for m in margins])
            fits = [np.polyval(np.polyfit(x[pick], y[pick], 1), tied["listed"]) for pick in base.rng(4, 5, s).integers(len(x), size=(2000, len(x)))]
            slope = np.polyfit(x, y, 1)
            print(f"    seeds {name}: margin falls by {-slope[0] / 10:.4f} for each 0.1 of tie; the line read at the listed words' value (an extrapolation) {np.polyval(slope, tied['listed']):+.3f} "
                  f"[{np.percentile(fits, 2.5):+.3f}, {np.percentile(fits, 97.5):+.3f}], the rest {margins[0]['rest'][s]:+.3f}")


def show() -> None:
    print("Measured. H28, seeds 27 to 31, locked score, margins over the first 2,000 of D64's deals. 'as low': the cut's margin is at or below the rest's\n")
    for which in CUTS:
        print(f"{which} descriptions")
        for k in range(len(KINDS)):
            path = OUT / f"{which}-{k}.json"
            if not path.exists():
                continue
            found = json.loads(path.read_text())
            cuts, n = np.array(found["cuts"]), len(found["cuts"])
            parts = []
            for s, name in enumerate(("0 to 5", "6 to 11")):
                low = int(np.sum(cuts[:, s] <= found["rest"][s] + base.TIE))
                parts.append(f"seeds {name}: mean {cuts[:, s].mean():+.3f} (rest {found['rest'][s]:+.3f}), {low} of {n} as low, cut share {(low + 1) / (n + 1):.3f}")
            print(f"  {found['kind']:22s} weight gone {cuts[:, 2].mean():.3f} (strict cut {found['target']:.3f}), route-bound {cuts[:, 3].mean():.2f} (listed words {found['listed_route_bound']:.2f}); " + "; ".join(parts))
    if (OUT / "many-seeds.json").exists():
        found = json.loads((OUT / "many-seeds.json").read_text())
        print("\nMean over ten other sets of six K-means seeds, first descriptions: " + ", ".join(f"{k} {np.mean(found[k]):+.3f}" for k in ("full", "object words", "rest")))
        for k in (0, 4):
            got = np.mean(found[KINDS[k]], axis=1)
            print(f"  {KINDS[k]}: mean {got.mean():+.3f}, lowest {got.min():+.3f}; {np.sum(got <= np.mean(found['rest']) + base.TIE)} of {len(got)} as low as the rest")
    if (OUT / "keep.json").exists():
        found = json.loads((OUT / "keep.json").read_text())
        print(f"\nTexts that keep only random unlisted words of the object words' weight; the object words' margin is {found['object words']:+.3f}")
        for k in (0, 4):
            got = np.array(found[KINDS[k]])
            print(f"  {KINDS[k]}: mean {got.mean():+.3f}, highest {got.max():+.3f}; {np.sum(got >= found['object words'] - base.TIE)} of {len(got)} as high as the object words")
    if (OUT / "tie.json").exists():
        show_tie()
    if (OUT / "sets.json").exists():
        show_sets()


if __name__ == "__main__":
    {"run": lambda: run(sys.argv[2]), "seeds": seeds, "keep": keep, "tie": tie, "sets": sets, "show": show}[sys.argv[1]]()
