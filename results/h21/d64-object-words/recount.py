"""D64's numbers again, by the same author but with nothing imported from this repository: own cut, scorer, deals and pair draws, other random streams.

    OMP_NUM_THREADS=2 /opt/miniconda3/bin/python results/h21/d64-object-words/recount.py > results/h21/d64-object-words/recount.txt

It is not the second reader's program. Only scikit-learn's weights and K-means are shared with run.py, because they are the rule itself. It prints totals only.
"""
import json
import re
from collections import defaultdict
from pathlib import Path

import numpy as np
from sklearn.cluster import KMeans
from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS, TfidfVectorizer

REPO = Path(__file__).resolve().parents[3]
TEXTS, FRESH = Path.home() / "autoresearch-local/data/results/h28-captions", REPO / "results/savio/f2d-h27"
POOLS = {"s27_31": ("f", "res-s27-31all", FRESH / "axes-s27-31all"), "s27_29": ("g", "res3", REPO / "results/h27/axes3"),
         "s30_31": ("h", "res-s30-31", FRESH / "axes-s30-31")}
FUNCTION = set(ENGLISH_STOP_WORDS).difference("fire bill side front back move".split()).union("s t d ll re ve don doesn didn isn wasn aren".split())
STAY = set("""bad badly brake braking check dead double drive emerging end failed fully group hard hidden intersection junction lane lead low many obscured occluded of on oncoming
opposite other over priority rear right road shoulder small solid stop stopped sudden to way yield adjacent approaching crossing following left merging moving overtaking passing
slow slower static stationary traffic turning""".split())
DEALS, DRAWS, STREAMS, CUTS = 20_000, 2_000, 4, 300


def stem(w: str) -> str:
    if len(w) > 5:
        w = w[:-3] if w.endswith("ing") else w[:-2] if w.endswith("ed") else w
    return w[:-1] if len(w) > 3 and w[-1] == "s" and w[-2] != "s" else w


def listed(without: str = "") -> set[str]:
    table = (REPO / "docs/research/experiments/d64-object-words/protocol.md").read_text().split("| Family | Words |")[1].split("\n\n")[0]
    out = set()
    for line in table.splitlines()[2:]:
        _, family, found, _ = (cell.strip() for cell in line.split("|"))
        for w in found.split() if family != without else ():
            out |= {stem(w), stem(w + "s")} | ({stem(w + "es")} if w[-1] in "sx" or w[-2:] in ("ch", "sh") else set())
            out |= {stem(w[:-1] + "ies")} if w[-1] == "y" and w[-2] not in "aeiou" else set()
    return out


ALL, NO_VEHICLES = listed(), listed("vehicles")


def cut(tokens: list[str], names: set[str], stay: set[str]) -> tuple[list[str], list[str]]:
    """Tokens are words and marks ("."). Gives the stems that go and the stems that stay."""
    gone = set()
    for i, token in enumerate(tokens):
        if token != "." and stem(token) in names:
            gone.add(i)
            for j in range(i - 1, max(i - 3, -1), -1):
                if tokens[j] == "." or tokens[j] in FUNCTION:
                    break
                if tokens[j] not in stay or stem(tokens[j]) in names:
                    gone.add(j)
    return [stem(t) for i, t in enumerate(tokens) if i in gone], [stem(t) for i, t in enumerate(tokens) if i not in gone and t != "."]


def clauses(tokens: list[str]) -> list[str]:
    parts = " ".join("." if t in ("and", "but", "while") else t for t in tokens).split(".")
    return [stem(w) for part in parts if not any(stem(w) in ALL for w in part.split()) for w in part.split()]


def grouped(texts: list[list[str]], seeds) -> tuple[list, np.ndarray]:
    weights, runs = TfidfVectorizer(analyzer=lambda t: t, min_df=2, sublinear_tf=True).fit_transform(texts), []
    for seed in seeds:
        label = KMeans(n_clusters=10, n_init=10, random_state=seed).fit_predict(weights).tolist()
        groups = [[i for i, found in enumerate(label) if found == g] for g in range(10)]
        runs.append([set(g) for g in sorted(filter(None, groups), key=lambda g: (-len(g), g[0]))])
    return runs, weights.toarray()


class Pool:
    def __init__(self, key: str, second: bool):
        letter, folder, self.axes = POOLS[key]
        plan = {e["id"]: e for e in json.loads((FRESH / folder / "manifest.json").read_text())}
        passed = {r["id"]: r["success"] for r in map(json.loads, (FRESH / folder / "routes.jsonl").read_text().splitlines()) if r.get("success") is not None}
        tally = defaultdict(lambda: [0, 0, 0, 0])
        for i, ok in passed.items():
            twin = not plan[i]["practice_gaps"]
            for name in plan[i]["practice_gaps"] or plan[i]["neighbourhood_of"]:
                tally[name][2 * twin] += not ok
                tally[name][2 * twin + 1] += 1
        units = [n for n, (a, b, c, d) in sorted(tally.items()) if a >= 5 and 2 * a * d >= 3 * b * c and n != "F2D_Wall"]
        route = {salted: m["route"] for salted, m in json.loads((TEXTS / "mapping.json").read_text())["mapping"].items()}
        items = json.loads((TEXTS / ("round2" if second else ".") / f"groups-{letter}.json").read_text())[letter]["captions"]
        self.items = sorted(items, key=lambda c: c["id"])
        self.routes = [route[c["id"]] for c in self.items]
        self.every = sorted({re.sub(r"-s\d+$", "", plan[i]["pair"]) for i in passed})
        pair = [re.sub(r"-s\d+$", "", plan[i]["pair"]) for i in self.routes]
        unseen = [bool(plan[i]["practice_gaps"]) for i in self.routes]
        kind = {p: units.index(plan[i]["practice_gaps"][0]) for i, p, u in zip(self.routes, pair, unseen) if u and plan[i]["practice_gaps"][0] in units}
        self.pairs, self.units = sorted(kind), len(units)
        self.unit = np.array([kind[p] for p in self.pairs])
        self.of_pair = {u: [[i for i, (q, v) in enumerate(zip(pair, unseen)) if q == p and v == u] for p in self.pairs] for u in (True, False)}
        self.drives = np.array([len(mine) for mine in self.of_pair[True]])
        self.in_every = np.array([self.every.index(p) for p in pair])
        tokens = [re.findall(r"[a-z]+|\.", re.sub(r"[,;:()]", ".", f"{c['scene']} . {c['reason']} . {c['mode']}".lower())) for c in self.items]
        taken, rest = zip(*(cut(t, ALL, set()) for t in tokens))
        self.texts = {"full": [[stem(w) for w in t if w != "."] for t in tokens], "object words": taken, "rest": rest,
                      "rest with traffic": [cut(t, NO_VEHICLES, STAY)[1] for t in tokens], "rest by clause": [clauses(t) for t in tokens]}

    def deal(self, tries: int, rng) -> np.ndarray:
        out = np.tile(self.unit, (tries, 1))
        for n in set(self.drives):
            cards = np.flatnonzero(self.drives == n)
            for row in out:
                row[cards] = row[rng.permutation(cards)]
        return out

    def scores(self, runs: list, units: np.ndarray, weight: np.ndarray | None = None) -> np.ndarray:
        """units: (tries, pairs). weight: (tries, drives), how often each drive's pair was drawn."""
        found = []
        for groups in runs:
            member = np.array([[i in g for i in range(len(self.routes))] for g in groups], float)
            table = np.zeros((len(units), 10))
            for u in range(self.units):
                inside = np.zeros((len(units), len(self.routes)))
                for p, mine in enumerate(self.of_pair[True]):
                    inside[:, mine] = (units[:, p] == u)[:, None]
                w = np.ones_like(inside) if weight is None else weight
                both, size = (inside * w) @ member.T, w @ member.T
                either = size + (inside * w).sum(axis=1, keepdims=True) - both
                best = np.maximum.accumulate(np.divide(both, either, out=np.zeros_like(both), where=either > 0), axis=1)
                table += np.hstack([best, np.repeat(best[:, -1:], 10 - len(groups), axis=1)])
            found.append(table.mean(axis=1) / self.units)
        return np.median(found, axis=0)

    def likeness(self, weights: np.ndarray, unseen: bool, units: np.ndarray) -> np.ndarray:
        has = [n for n, mine in enumerate(self.of_pair[unseen]) if mine]
        near = np.array([[(weights[self.of_pair[unseen][a]] @ weights[self.of_pair[unseen][b]].T).mean() for b in has] for a in has])
        a, b = np.triu_indices(len(has), 1)
        together = units[:, has][:, a] == units[:, has][:, b]
        return (together * near[a, b]).sum(axis=1) / together.sum(axis=1)


def random_cuts(pool: Pool, dealt: np.ndarray, rng) -> tuple[float, int]:
    """Whole words leave every text at random until the texts have lost as much weight as the strict cut takes. The mean margin, and how many are at or below the rest's."""
    full, rest = pool.texts["full"], pool.texts["rest"]
    fitted = TfidfVectorizer(analyzer=lambda t: t, min_df=2, sublinear_tf=True, norm=None).fit(full)

    def squares(texts: list) -> np.ndarray:
        return fitted.transform(texts).toarray() ** 2
    whole, names = squares(full), fitted.get_feature_names_out()
    goal = np.mean(1 - squares(rest).sum(axis=1) / whole.sum(axis=1))
    free = [n for n, name in enumerate(names) if name not in ALL and name not in FUNCTION]
    lost, margins = (whole / whole.sum(axis=1, keepdims=True)).mean(axis=0), []

    def margin(texts: list) -> float:
        runs, _ = grouped(texts, range(6))
        return pool.scores(runs, pool.unit[None])[0] - pool.scores(runs, dealt).mean()
    for _ in range(CUTS):
        out, gone = set(), 0.0
        for n in rng.permutation(free):
            if gone >= goal:
                break
            out.add(names[n])
            gone += lost[n]
        margins.append(margin([[w for w in t if w not in out] for t in full]))
    return float(np.mean(margins)), int(np.sum(np.array(margins) <= margin(rest)))


def share(null: np.ndarray, value: float) -> float:
    return (np.sum(null >= value - 1e-12) + 1) / (len(null) + 1)


def main() -> None:
    stored = json.loads((Path(__file__).parent / "results.json").read_text())["pools"]
    print("score here and in results.json; margin and matched share here (own deals) and there; largest score gap at the end")
    gap = 0.0
    for key in POOLS:
        for second in (False, True):
            pool, theirs, rng = Pool(key, second), stored[key]["second" if second else "first"], np.random.Generator(np.random.Philox([6464, second]))
            dealt, real = pool.deal(DEALS, rng), pool.unit[None]
            print(f"\n{key}, {'second' if second else 'first'} descriptions: {len(pool.routes)} texts, {pool.units} units, {len(pool.pairs)} pairs")
            for block, seeds in (("first_seeds", range(6)), ("other_seeds", range(6, 12))):
                lists = {}
                for name, texts in pool.texts.items():
                    lists[name], weights = grouped(texts, seeds)
                    value, null, there = pool.scores(lists[name], real)[0], pool.scores(lists[name], dealt), theirs[block]["rows"][name]
                    gap = max(gap, abs(value - there["score"]))
                    print(f"  {block} {name:18s}{value:.4f} {there['score']:.4f}   {value - null.mean():+.4f} {there['margin']:+.4f}   {share(null, value):.4f} {there['share']:.4f}")
                    if name == "rest" and block == "first_seeds":
                        for label, unseen in (("rest_likeness", True), ("twin_likeness", False)):
                            here, null = pool.likeness(weights, unseen, real)[0], pool.likeness(weights, unseen, dealt)
                            gap = max(gap, abs(here - theirs[label]["value"]))
                            print(f"  {label:30s}{here:.4f} {theirs[label]['value']:.4f}   {'':15s}{share(null, here):.4f} {theirs[label]['share']:.4f}")
                ends = []
                for _ in range(STREAMS):
                    times = np.array([np.bincount(rng.integers(0, len(pool.every), len(pool.every)), minlength=len(pool.every)) for _ in range(DRAWS)])[:, pool.in_every].astype(float)
                    same = np.repeat(real, DRAWS, axis=0)
                    ends.append(np.percentile(pool.scores(lists["rest"], same, times) - pool.scores(lists["full"], same, times), [2.5, 97.5]))
                there = theirs[block]["rows"]["rest"]["minus_full"]["interval"]
                print(f"  {block} rest minus full, 95% in {STREAMS} other streams: " + ", ".join(f"[{a:.4f}, {b:.4f}]" for a, b in ends) + f"; there [{there[0]:.4f}, {there[1]:.4f}]", flush=True)
            if key == "s27_31":
                mean, below = random_cuts(pool, dealt[:2_000], rng)
                print(f"  {CUTS} own random cuts: mean margin {mean:+.4f} (there {theirs['first_seeds']['random_cuts']['mean_margin']:+.4f}); "
                      f"{below} of them at or below the rest's (there a share of {theirs['first_seeds']['random_cuts']['cut_share']:.4f})", flush=True)
    print(f"\nlargest gap between a score or likeness here and there: {gap:.1e}")


if __name__ == "__main__":
    main()
