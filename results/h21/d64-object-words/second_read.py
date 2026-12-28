"""Second reader's own program for D64, written from the plan (56bcea3d) and the locked scoring rules. Nothing is imported from this repository.

Own here: the word rule, the tf-idf weights, the ranking of groups, the scorer, the deals, the pair draws, the random cuts, the likeness and the reading.
Shared with run.py: scikit-learn's KMeans and its stop-word list, because the plan names them. "plan's stream" repeats the plan's random numbers, so those
values must be equal and not only close. "fresh" uses other random numbers and more deals. It prints totals only, and no type, word, group or route.
`numbers` takes 10 minutes in two processes. `attack` and `rounding` were added after its first run, and `attack` was fixed before its first number.

    OMP_NUM_THREADS=2 /opt/miniconda3/bin/python results/h21/d64-object-words/second_read.py numbers > results/h21/d64-object-words/second-read.txt
    OMP_NUM_THREADS=2 /opt/miniconda3/bin/python results/h21/d64-object-words/second_read.py attack > results/h21/d64-object-words/second-read-attack.txt
    OMP_NUM_THREADS=2 /opt/miniconda3/bin/python results/h21/d64-object-words/second_read.py rounding > results/h21/d64-object-words/second-read-rounding.txt
"""
import contextlib
import io
import json
import re
import subprocess
import sys
import warnings
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
from scipy.stats import fisher_exact
from sklearn.cluster import KMeans
from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CAPTIONS = Path.home() / "autoresearch-local/data/results/h28-captions"
F2D = ROOT / "results/savio/f2d-h27"
POOLS = {  # stream number (D62's order), file letter, drives, behaviour list, name of the caption row's groups
    "s27_31": (4, "f", F2D / "res-s27-31all", F2D / "axes-s27-31all/b3_behaviour.json", "s27-31"),
    "s27_29": (2, "g", F2D / "res3", ROOT / "results/h27/axes3/b3_behaviour.json", "s27-29"),
    "s30_31": (3, "h", F2D / "res-s30-31", F2D / "axes-s30-31/b3_behaviour.json", "s30-31")}
NAMES = ("full", "object words", "rest", "rest with traffic", "rest by clause")
EPS = 1e-12


# ---- the words

def stem(word):
    if len(word) > 5:
        for tail in ("ing", "ed"):
            if word.endswith(tail):
                word = word[:-len(tail)]
                break
    return word[:-1] if len(word) > 3 and word.endswith("s") and not word.endswith("ss") else word


def families():
    lines = (ROOT / "docs/research/experiments/d64-object-words/protocol.md").read_text().splitlines()
    at = next(i for i, line in enumerate(lines) if line.startswith("| Family | Words |")) + 2
    table = {}
    while lines[at].startswith("|"):
        _, family, listed, _ = lines[at].split("|")
        table[family.strip()] = listed.split()
        at += 1
    return table


def entries(skip=()):
    found = set()
    for family, listed in families().items():
        if family in skip:
            continue
        for word in listed:
            forms = {word, word + "s"}
            if word.endswith(("s", "x", "ch", "sh")):
                forms.add(word + "es")
            if len(word) > 1 and word.endswith("y") and word[-2] not in "aeiou":
                forms.add(word[:-1] + "ies")
            found |= {stem(form) for form in forms}
    return found


FUNCTION = (set(ENGLISH_STOP_WORDS) - {"fire", "bill", "side", "front", "back", "move"}) | {
    "s", "t", "d", "ll", "re", "ve", "don", "doesn", "didn", "isn", "wasn", "aren"}
KEPT_BY_THE_LENIENT_CUT = set(
    "bad badly brake braking check dead double drive emerging end failed fully group hard hidden intersection junction lane lead low many obscured occluded of on "
    "oncoming opposite other over priority rear right road shoulder small solid stop stopped sudden to way yield".split()) | set(
    "adjacent approaching crossing following left merging moving overtaking passing slow slower static stationary traffic turning".split())
STRICT, LENIENT = entries(), entries(skip=("vehicles",))


def segments(description):
    """The description as stretches of words between punctuation marks. A field ends a stretch too."""
    out = []
    for field in ("scene", "reason", "mode"):
        for stretch in re.split(r"[.,;:()]", str(description[field]).lower()):
            words = re.findall(r"[a-z]+", stretch)
            if words:
                out.append(words)
    return out


def split_stretch(words, listed, never=frozenset()):
    """True for each word that goes: a listed word and up to two words before it, up to a function word."""
    goes = [False] * len(words)
    for i, word in enumerate(words):
        if stem(word) in listed:
            goes[i] = True
            for back in range(1, 3):
                if i - back < 0 or words[i - back] in FUNCTION:
                    break
                if words[i - back] not in never:
                    goes[i - back] = True
    return goes


def clause_rest(words):
    parts, out = [[]], []
    for word in words:
        if word in ("and", "but", "while"):
            parts.append([])
        else:
            parts[-1].append(word)
    for part in parts:
        if not any(stem(w) in STRICT for w in part):
            out += part
    return out


def five(description):
    cut = {name: [] for name in NAMES}
    for words in segments(description):
        strict, lenient = split_stretch(words, STRICT), split_stretch(words, LENIENT, KEPT_BY_THE_LENIENT_CUT)
        cut["full"] += words
        cut["object words"] += [w for w, go in zip(words, strict) if go]
        cut["rest"] += [w for w, go in zip(words, strict) if not go]
        cut["rest with traffic"] += [w for w, go in zip(words, lenient) if not go]
        cut["rest by clause"] += clause_rest(words)
    return {name: [stem(w) for w in words] for name, words in cut.items()}


# ---- the groups

def raw_weights(texts):
    """(1 + ln count) * (ln((1 + texts) / (1 + texts with the stem)) + 1), for stems in two texts or more. Not normed."""
    vocabulary = sorted({s for text in texts for s in text})
    column = {s: j for j, s in enumerate(vocabulary)}
    count = np.zeros((len(texts), len(vocabulary)))
    for i, text in enumerate(texts):
        for s in text:
            count[i, column[s]] += 1
    spread = (count > 0).sum(axis=0)
    keep = spread >= 2
    count, spread = count[:, keep], spread[keep]
    weights = np.where(count > 0, 1 + np.log(np.maximum(count, 1)), 0) * (np.log((1 + len(texts)) / (1 + spread)) + 1)
    return weights, [s for s, k in zip(vocabulary, keep) if k]


def normed(weights):
    length = np.sqrt((weights ** 2).sum(axis=1, keepdims=True))
    return np.divide(weights, length, out=np.zeros_like(weights), where=length > 0)


def group(weights, seeds, k=10):
    """One 0/1 matrix (groups in rank order, texts) per seed."""
    runs = []
    for seed in seeds:
        label = KMeans(k, n_init=10, random_state=seed).fit_predict(weights)
        members = sorted((np.flatnonzero(label == g) for g in np.unique(label)), key=lambda m: (-len(m), m[0]))
        runs.append(np.array([np.isin(np.arange(len(weights)), m) for m in members], float))
    return runs


# ---- the pool

def bare(pair):
    return re.sub(r"-s\d+$", "", pair)


class Pool:
    def __init__(self, key, second=False):
        self.stream, letter, drives, rival, caption = POOLS[key]
        outcome = {}
        for line in (drives / "routes.jsonl").read_text().splitlines():
            record = json.loads(line)
            if "success" in record:
                outcome[record["id"]] = not record["success"]
        plan = {e["id"]: e for e in json.loads((drives / "manifest.json").read_text()) if e["id"] in outcome}
        self.units = self.admitted(plan, outcome)
        self.scored = sorted(plan)
        self.pairs = sorted({bare(e["pair"]) for e in plan.values()})
        folder = CAPTIONS / "round2" if second else CAPTIONS
        salted = {name: m["route"] for name, m in json.loads((CAPTIONS / "mapping.json").read_text())["mapping"].items()}
        items = sorted(json.loads((folder / f"groups-{letter}.json").read_text())[letter]["captions"], key=lambda c: c["id"])
        self.routes = [salted[c["id"]] for c in items]
        assert sorted(self.routes) == sorted(i for i, failed in outcome.items() if failed)
        self.texts = [five(c) for c in items]
        self.words = [[w for words in segments(c) for w in words] for c in items]
        self.unseen = np.array([plan[r]["role"] == "pilot_slice" for r in self.routes])
        place = {p: n for n, p in enumerate(self.pairs)}
        self.pair = np.array([place[bare(plan[r]["pair"])] for r in self.routes])
        unit_of = np.full(len(self.pairs), -1)
        for r, p, u in zip(self.routes, self.pair, self.unseen):
            mine = [self.units.index(g) for g in plan[r]["practice_gaps"] if g in self.units] if u else []
            assert len(mine) < 2 and (not mine or unit_of[p] in (-1, mine[0]))
            if mine:
                unit_of[p] = mine[0]
        self.behind = np.flatnonzero(unit_of >= 0)
        self.real = unit_of[self.behind]
        self.unseen_of = self.by_pair(self.unseen)      # (texts, pairs in the units): the failing drives with the object
        self.all_of = self.one_hot(self.pair, len(self.pairs))
        self.unseen_all = self.all_of * self.unseen[:, None]
        self.size = self.unseen_of.sum(axis=0)
        self.caption = [self.as_matrix(run["axes"]) for run in next(iter(json.loads((ROOT / "results/h28" / ("round2" if second else "") / f"axes-{caption}.json").read_text()).values()))]
        found = json.loads(rival.read_text())
        found = found.get("directive", found)["axes"]
        self.behaviour = [self.as_matrix([a["rollouts"] if "rollouts" in a else [e["episode_id"] for e in a["supporting_episodes"]] for a in found])]

    @staticmethod
    def admitted(plan, outcome):
        tally = {}
        for i, e in plan.items():
            twin = e["role"] != "pilot_slice"
            for kind in e["neighbourhood_of"] if twin else e["practice_gaps"]:
                cell = tally.setdefault(kind, np.zeros((2, 2), int))
                cell[int(twin)] += (int(outcome[i]), 1)
        return sorted(kind for kind, ((bad, n), (twin_bad, twin_n)) in tally.items()
                      if bad >= 5 and twin_n and 2 * bad * twin_n >= 3 * twin_bad * n and kind != "F2D_Wall")

    @staticmethod
    def one_hot(at, n):
        return (np.asarray(at)[:, None] == np.arange(n)).astype(float)

    def by_pair(self, rows):
        return (self.pair[:, None] == self.behind) * rows[:, None].astype(float)

    def as_matrix(self, groups):
        """The first ten distinct groups over the failing drives. A drive that did not fail would count in a group's size: there is none."""
        place, kept = {r: i for i, r in enumerate(self.routes)}, []
        scored = set(self.scored)
        for members in groups:
            mine = frozenset(m for m in members if m in scored)
            assert mine <= set(place)
            if mine not in kept:
                kept.append(mine)
        return np.array([[r in g for r in self.routes] for g in kept[:10]], float)

    def score(self, runs, dealt, top10=False):
        """Locked score of a list for each row of `dealt` (tries, pairs in the units): the median over the runs of the mean over the units."""
        found = []
        for groups in runs:
            hold = groups @ self.unseen_of
            total = np.zeros(len(dealt))
            for unit in range(len(self.units)):
                mine = (dealt == unit).astype(float)
                both = mine @ hold.T
                match = both / (groups.sum(axis=1) + (mine @ self.size)[:, None] - both)
                best = match[:, 0].copy()
                for place in range(10):
                    if place < len(groups):
                        best = np.maximum(best, match[:, place])
                    total += best if top10 and place == 9 else 0 if top10 else best / 10
            found.append(total / len(self.units))
        return np.median(found, axis=0)

    def drawn(self, runs, times):
        """The locked score for each pair draw. `times` (draws, pairs of the pool) says how often each pair was drawn."""
        found = []
        for groups in runs:
            size, total = times @ (groups @ self.all_of).T, np.zeros(len(times))
            for unit in range(len(self.units)):
                pairs = np.isin(np.arange(len(self.pairs)), self.behind[self.real == unit])
                both, whole = times[:, pairs] @ (groups @ self.unseen_all[:, pairs]).T, times[:, pairs] @ self.unseen_all[:, pairs].sum(axis=0)
                either = size + whole[:, None] - both
                match = np.maximum.accumulate(np.divide(both, either, out=np.zeros_like(both), where=either > 0), axis=1)
                total += (match.sum(axis=1) + (10 - len(groups)) * match[:, -1]) / 10
            found.append(total / len(self.units))
        return np.median(found, axis=0)

    def deal(self, tries, rng, base=None):
        out = np.tile(self.real if base is None else base, (tries, 1))
        for n in np.unique(self.size):
            cards = np.flatnonzero(self.size == n)
            out[:, cards] = rng.permuted(out[:, cards], axis=1)
        return out

    def draws(self, rng, n=2000):
        picks = rng.integers(0, len(self.pairs), size=(n, len(self.pairs)))
        return np.array([np.bincount(p, minlength=len(self.pairs)) for p in picks], float)


def share(null, value):
    return (np.count_nonzero(null >= value - EPS) + 1) / (len(null) + 1)


def ends(row):
    return [float(x) for x in np.percentile(row, [2.5, 97.5])]


# ---- the other numbers of the plan

def free_stems(pool, stems):
    """What a random cut may take: content words whose stem is not listed and is not a function word's."""
    content = set()
    for text in pool.words:
        content |= {stem(w) for w in text if w not in FUNCTION}
    return np.array([j for j, s in enumerate(stems) if s in content - STRICT - {stem(w) for w in FUNCTION}])


class Cuts:
    """Stems at random until the texts have lost as much squared weight as the strict cut takes."""

    def __init__(self, pool):
        full = [t["full"] for t in pool.texts]
        self.weights, self.stems = raw_weights(full)
        squares, column = self.weights ** 2, {s: j for j, s in enumerate(self.stems)}
        spread = (self.weights > 0).sum(axis=0)
        left = np.zeros_like(squares)
        for i, text in enumerate(pool.texts):
            for s in set(text["rest"]) & set(column):
                left[i, column[s]] = ((1 + np.log(text["rest"].count(s))) * (np.log((1 + len(full)) / (1 + spread[column[s]])) + 1)) ** 2
        whole = squares.sum(axis=1)
        self.goal, self.cost, self.free = float(np.mean(1 - left.sum(axis=1) / whole)), (squares / whole[:, None]).mean(axis=0), free_stems(pool, self.stems)

    def one(self, rng):
        order, gone, n = rng.permutation(self.free), 0.0, 0
        while gone < self.goal:
            gone += self.cost[order[n]]
            n += 1
        keep = np.ones(len(self.stems), bool)
        keep[order[:n]] = False
        return normed(self.weights[:, keep]), gone


def cut_margins(pool, cuts, seeds, dealt, rng, tries):
    out, gone = [], []
    for _ in range(tries):
        weights, lost = cuts.one(rng)
        runs = group(weights, seeds)
        out.append(pool.score(runs, pool.real[None])[0] - pool.score(runs, dealt).mean())
        gone.append(lost)
    return np.array(out), float(np.mean(gone))


def likeness(pool, weights, rows, dealt):
    speaks = [np.flatnonzero(rows & (pool.pair == p)) for p in pool.behind]
    has = [n for n, mine in enumerate(speaks) if len(mine)]
    near = np.array([[np.mean(weights[speaks[a]] @ weights[speaks[b]].T) for b in has] for a in has])
    first, second = np.triu_indices(len(has), 1)

    def value(units):
        same = units[:, has][:, first] == units[:, has][:, second]
        with np.errstate(invalid="ignore"):
            found = (same * near[first, second]).sum(axis=1) / same.sum(axis=1)
        return np.where(np.isnan(found), np.inf, found)
    real, null = value(pool.real[None])[0], value(dealt)
    return len(has), real, null[np.isfinite(null)].mean(), share(null, real)


def half_strength(pool, runs, null, rng, tries=1000):
    trial = np.tile(pool.real, (tries, 1))
    for row in trial:
        half = rng.permutation(len(pool.behind))[:len(pool.behind) // 2]
        for n in np.unique(pool.size[half]):
            cards = half[pool.size[half] == n]
            row[cards] = row[rng.permutation(cards)]
    found, ordered = pool.score(runs, trial), np.sort(null)
    shares = (len(null) - np.searchsorted(ordered, found - EPS) + 1) / (len(null) + 1)
    return float(np.mean(shares <= 0.05)), float(found.mean() - null.mean())


def road(pool, runs, rng, tries=1000):
    a, b = np.nonzero((pool.pair[:, None] == pool.pair) & pool.unseen[:, None] & ~pool.unseen & np.isin(pool.pair, pool.pair[pool.unseen])[:, None])
    label = np.array([r.argmax(axis=0) for r in runs])
    real = np.mean(label[:, a] == label[:, b])
    null = [np.mean(m[:, a] == m[:, b]) for m in (label[:, rng.permutation(label.shape[1])] for _ in range(tries))]
    return float(real), float(np.mean(null)), float(np.mean(np.array(null) < real - EPS))


def alike(a, b):
    """Adjusted Rand index of two sets of groups, over the drives that both place."""
    table = (a @ b.T)
    pairs = lambda x: float((x * (x - 1) / 2).sum())  # noqa: E731
    both, one, other, every = pairs(table), pairs(table.sum(axis=1)), pairs(table.sum(axis=0)), pairs(table.sum(keepdims=True))
    return (both - one * other / every) / ((one + other) / 2 - one * other / every)


def deals_as_truth(pool, runs, null, rng, tries=1000):
    found = pool.score(runs, pool.deal(tries, rng))
    return float(np.mean([share(null, value) <= 0.05 for value in found]))


def word_of(rows, cut_share, half, road_above):
    """The plan's table."""
    margin, p = {n: r[1] for n, r in rows.items()}, {n: r[2] for n, r in rows.items()}
    if p["full"] > 0.05 or margin["full"] < margin["caption row"] / 2:
        return "cannot tell"
    if p["rest"] <= 0.05:
        return "both" if cut_share <= 0.05 else "rest follows"
    if p["rest with traffic"] <= 0.05:
        return "vehicles or traffic"
    only = margin["rest"] < margin["full"] / 3 and cut_share <= 0.05 and p["object words"] <= 0.05 and half >= 0.80 and road_above > 0.95
    return "object only" if only else "cannot tell"


# ---- the main numbers

class Gap:
    """The largest difference from results.json, for the clause text and for everything else."""
    worst = {True: 0.0, False: 0.0}

    @classmethod
    def of(cls, here, there, name=""):
        pairs = list(zip(np.atleast_1d(here), np.atleast_1d(there)))
        far = max(abs(float(a) - float(b)) for a, b in pairs)
        cls.worst[name == NAMES[-1]] = max(cls.worst[name == NAMES[-1]], far)
        return "=" if far < 1e-9 else "DIFFERS (" + ", ".join(f"{b:.4f}" for _, b in pairs) + ")"


def one_read(pool, second, seeds, stored, fresh_cuts):
    block = stored["first_seeds" if seeds[0] == 0 else "other_seeds"]
    dealt, times = pool.deal(10_000, np.random.default_rng([63, pool.stream, 1])), pool.draws(np.random.default_rng(0))
    own = np.random.default_rng([2026, 1228, pool.stream, second, seeds[0]])
    fresh, fresh_times = pool.deal(100_000, own), pool.draws(own, 10_000)
    lists = {"caption row": pool.caption, "B3-behaviour": pool.behaviour}
    lists |= {name: group(normed(raw_weights([t[name] for t in pool.texts])[0]), seeds) for name in NAMES}
    null, value, boot = {n: pool.score(r, dealt) for n, r in lists.items()}, {n: pool.score(r, pool.real[None])[0] for n, r in lists.items()}, {n: pool.drawn(r, times) for n, r in lists.items()}
    other, other_boot = {n: pool.score(r, fresh) for n, r in lists.items()}, {n: pool.drawn(r, fresh_times) for n, r in lists.items()}
    rows = {n: (value[n], value[n] - null[n].mean(), share(null[n], value[n])) for n in lists}
    for name, (score, margin, p) in rows.items():
        there = block["rows"][name]
        same = [Gap.of(a, there[b], name) for a, b in ((score, "score"), (margin, "margin"), (p, "share"))]
        line = f"  {name:18s} score {score:.4f} {same[0]}  margin {margin:+.4f} {same[1]}  share {p:.4f} {same[2]}  fresh share {share(other[name], value[name]):.5f}"
        if name in NAMES[1:]:
            here = ends(boot[name] - boot["full"])
            marks = Gap.of(here, there["minus_full"]["interval"], name)
            far = ends(other_boot[name] - other_boot["full"])
            line += f"  minus full {score - value['full']:+.4f} [{here[0]:.4f}, {here[1]:.4f}] {marks}  fresh [{far[0]:.4f}, {far[1]:.4f}]"
        print(line)
        if name != "B3-behaviour":
            here, p = ends(boot[name] - boot["B3-behaviour"]), share(null[name] - null["B3-behaviour"], value[name] - value["B3-behaviour"])
            marks = Gap.of((*here, p), (*there["lead"]["interval"], there["lead"]["share"]), name)
            print(f"  {'':18s} lead over B3-behaviour {value[name] - value['B3-behaviour']:+.4f} [{here[0]:.4f}, {here[1]:.4f}], matched share {p:.4f} {marks}")
        best, against = pool.score(lists[name], pool.real[None], True)[0], pool.score(lists[name], dealt, True)
        print(f"  {'':18s} top-10 margin {best - against.mean():+.4f}, share {share(against, best):.4f} "
              + Gap.of((best - against.mean(), share(against, best)), (there["top10"]["margin"], there["top10"]["share"]), name))
    back, there = ends(boot["full"] - boot["caption row"]), block["lists_alike"]
    close = np.mean([alike(a, b) for a in lists["full"] for b in pool.caption]), np.mean([alike(a, b) for n, a in enumerate(pool.caption) for b in pool.caption[:n]])
    print(f"  full minus caption row {value['full'] - value['caption row']:+.4f} [{back[0]:.4f}, {back[1]:.4f}] {Gap.of(back, block['full_minus_caption_row']['interval'])}; "
          f"lists alike {close[0]:.3f}, caption row with itself {close[1]:.3f} {Gap.of(close, (there['full_text_and_caption_row'], there['caption_row_with_itself']))}")
    cuts = Cuts(pool)
    margins, gone = cut_margins(pool, cuts, seeds, dealt, np.random.default_rng([64, pool.stream, 0]), 1000)
    below, mine = int(np.sum(margins <= rows["rest"][1] + EPS)), None
    cut_share = (below + 1) / (len(margins) + 1)
    there = block["random_cuts"]
    note = Gap.of((margins.mean(), cut_share), (there["mean_margin"], there["cut_share"]))
    print(f"  random cuts: strict cut takes {cuts.goal:.4f} of the weight, random ones {gone:.4f}; mean margin {margins.mean():+.4f}, sd {margins.std():.4f}, {below} at or below the rest's, cut share {cut_share:.4f} {note}")
    if fresh_cuts:
        mine, _ = cut_margins(pool, cuts, seeds, dealt, own, fresh_cuts)
        print(f"  {fresh_cuts} fresh random cuts: mean margin {mine.mean():+.4f}, {int(np.sum(mine <= rows['rest'][1] + EPS))} at or below the rest's")
    found, tries_margin = half_strength(pool, lists["full"], null["full"], own)
    together, shuffled, above = road(pool, lists["rest"], own)
    print(f"  half strength found in {found:.1%} (there {block['half_strength']['found']:.1%}), mean margin {tries_margin:+.3f}; road {together:.3f} against {shuffled:.3f} shuffled "
          f"(there {block['road']['together']:.3f}, {block['road']['shuffled_mean']:.3f}); deals as the truth {deals_as_truth(pool, lists['rest'], null['rest'], own):.1%} (there {block['deals_as_truth']:.1%})")
    return word_of(rows, cut_share, found, above), rows, lists


def one_pool(key, second):
    """Everything printed for one pool and one set of descriptions, and the largest differences."""
    there = json.loads((HERE / "results.json").read_text())["pools"][key]["second" if second else "first"]
    with contextlib.redirect_stdout(io.StringIO()) as out:
        pool = Pool(key, second)
        length = ", ".join(f"{np.mean([len(t[n]) for t in pool.texts]):.1f}" for n in NAMES)
        print(f"\n{key}, {'second' if second else 'first'} descriptions: {len(pool.scored)} routes, {len(pool.texts)} texts, {len(pool.units)} units, "
              f"{len(pool.behind)} pairs; words per text {length}")
        weights, dealt = normed(raw_weights([t["rest"] for t in pool.texts])[0]), pool.deal(10_000, np.random.default_rng([63, pool.stream, 1]))
        for label, rows in (("rest_likeness", pool.unseen), ("twin_likeness", ~pool.unseen)):
            n, real, mean, p = likeness(pool, weights, rows, dealt)
            print(f"  {label}: {n} pairs, {real:.4f}, dealt mean {mean:.4f}, share {p:.4f} {Gap.of((real, mean, p), (there[label]['value'], there[label]['dealt_mean'], there[label]['share']))}")
        words = []
        for block, seeds in (("first_seeds", list(range(6))), ("other_seeds", list(range(6, 12)))):
            print(f" K-means seeds {seeds[0]} to {seeds[-1]}")
            words.append(one_read(pool, second, seeds, there, 1000 if (key, second) == ("s27_31", False) and seeds[0] == 0 else 0)[0])
            print(f"  word of these seeds: {words[-1]} (there {there[block]['reading']['word']})")
        print(f" word: {words[0] if words[0] == words[1] else 'cannot tell'} (there {there['word']})")
    return json.dumps([out.getvalue(), Gap.worst[False], Gap.worst[True]])


def numbers():
    """Two pools at a time, each in a process of its own."""
    print("\"=\" means equal to results.json within 1e-9, on the plan's random streams. \"fresh\": 100,000 other deals, 10,000 other pair draws.")
    jobs = [[sys.executable, __file__, "pool", key, which] for key in POOLS for which in ("first", "second")]
    with ThreadPoolExecutor(2) as two:
        found = [json.loads(done.stdout) for done in two.map(lambda job: subprocess.run(job, stdout=subprocess.PIPE, text=True, check=True), jobs)]
    print("".join(text for text, _, _ in found))
    print(f"largest difference from results.json on the plan's streams: {max(f[1] for f in found):.1e} without the rest by clause, "
          f"{max(f[2] for f in found):.1e} for the rest by clause (see second-read-rounding.txt)")


# ---- one try to break "it is not only the object's name"

def traces(pool, level):
    """Stems of the rest that are more frequent in drives with the object than in base-twin drives, where the describer never saw it. No type is used.
    level 0.05: one-sided Fisher test. level 1: any stem with a higher share of texts, however small the difference."""
    seen, with_object, twins = [set(t["rest"]) for t in pool.texts], int(pool.unseen.sum()), int((~pool.unseen).sum())
    found = set()
    for s in set().union(*seen):
        a = sum(s in text for text, u in zip(seen, pool.unseen) if u)
        b = sum(s in text for text, u in zip(seen, pool.unseen) if not u)
        if a / with_object > b / twins and (level == 1 or fisher_exact([[a, with_object - a], [b, twins - b]], alternative="greater")[1] <= level):
            found.add(s)
    return found


def attack():
    """Fixed before its first number: both levels, both seed sets, both sets of descriptions, 200 random cuts, the deciding pool only."""
    print("The rest without every stem that is more frequent when the object is there (type-blind). Seeds 27 to 31. Post hoc, chooses nothing.")
    for second in (False, True):
        pool = Pool("s27_31", second)
        dealt, rng = pool.deal(10_000, np.random.default_rng([63, pool.stream, 1])), np.random.default_rng([2026, 1228, 99, second])
        rest = [t["rest"] for t in pool.texts]
        weights, stems = raw_weights(rest)
        cost = (weights ** 2 / (weights ** 2).sum(axis=1, keepdims=True)).mean(axis=0)
        print(f"\n{'second' if second else 'first'} descriptions, {np.mean([len(t) for t in rest]):.1f} words per text in the rest")
        for level, name in ((0.05, "clearly more frequent (Fisher, 0.05)"), (1, "more frequent at all")):
            out = traces(pool, level)
            gone = np.array([s in out for s in stems])
            left = [[s for s in t if s not in out] for t in rest]
            print(f" {name}: {len(out)} of {len(set().union(*map(set, rest)))} stems go, {cost[gone].sum():.2f} of the rest's weight; {np.mean([len(t) for t in left]):.1f} words per text stay, {sum(not t for t in left)} texts empty")
            kept = normed(weights[:, ~gone])
            n, real, mean, p = likeness(pool, kept, pool.unseen, dealt)
            print(f"   likeness of pairs in one unit {real:.3f}, dealt mean {mean:.3f}, share {p:.4f}")
            for seeds in (range(6), range(6, 12)):
                runs = group(kept, seeds)
                null, value = pool.score(runs, dealt), pool.score(runs, pool.real[None])[0]
                margins = []
                for _ in range(200):
                    order = rng.permutation(len(stems))
                    keep = np.ones(len(stems), bool)
                    keep[order[:int(np.searchsorted(np.cumsum(cost[order]), cost[gone].sum())) + 1]] = False
                    other = group(normed(weights[:, keep]), seeds)
                    margins.append(pool.score(other, pool.real[None])[0] - pool.score(other, dealt).mean())
                print(f"   seeds {seeds[0]} to {seeds[-1]}: score {value:.3f}, margin {value - null.mean():+.3f}, share {share(null, value):.4f}; random cuts of equal weight: mean margin "
                      f"{np.mean(margins):+.3f}, {int(np.sum(np.array(margins) <= value - null.mean() + EPS))} of 200 at or below", flush=True)


# ---- how much hangs on the last digit of the weights

def rounding():
    """Added after `numbers` gave other groups for the clause text from equal texts: each weight times 1 +- 1e-15, 20 times."""
    print("Lowest and highest value of 20 groupings whose weights differ by 1e-15 of their size. No text, deal or seed changes.")
    for key in POOLS:
        for second in (False, True):
            pool = Pool(key, second)
            dealt, rng = pool.deal(10_000, np.random.default_rng([63, pool.stream, 1])), np.random.default_rng([2026, 1228, 15])
            for seeds in (range(6), range(6, 12)):
                print(f"\n{key}, {'second' if second else 'first'} descriptions, seeds {seeds[0]} to {seeds[-1]}")
                for name in NAMES:
                    weights, found = normed(raw_weights([t[name] for t in pool.texts])[0]), []
                    for _ in range(20):
                        runs = group(weights * (1 + 1e-15 * rng.choice([-1, 1], weights.shape)), seeds)
                        null, value = pool.score(runs, dealt), pool.score(runs, pool.real[None])[0]
                        found.append((value, value - null.mean(), share(null, value)))
                    low, high = np.min(found, axis=0), np.max(found, axis=0)
                    print(f"  {name:18s} score {low[0]:.4f} to {high[0]:.4f}, margin {low[1]:+.4f} to {high[1]:+.4f}, share {low[2]:.4f} to {high[2]:.4f}, "
                          f"at 0.05 or less in {sum(f[2] <= 0.05 for f in found)} of 20", flush=True)


if __name__ == "__main__":
    warnings.simplefilter("ignore")
    if sys.argv[1] == "pool":
        print(one_pool(sys.argv[2], sys.argv[3] == "second"))
    else:
        {"numbers": numbers, "attack": attack, "rounding": rounding}[sys.argv[1]]()
