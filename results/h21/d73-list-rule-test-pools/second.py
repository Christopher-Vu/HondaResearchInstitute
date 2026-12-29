"""D73's second program: the plan's main quantities again, written from the plan before run.py was opened, and sharing no code with it.

    PYTHONPATH=src python results/h21/d73-list-rule-test-pools/second.py MANIFEST ROUTES KEEP|- CAPTIONS BEHAVIOUR CACHE GROUPS MAPPING

It prints totals only. Its deals have their own random numbers, so chance levels agree to about 0.001 and not exactly.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import numpy as np
from scipy.cluster.hierarchy import linkage

TEN, DRAWS, DEALS = 10, 2000, 10_000
LOCKED, FREE = 0, 1
EDGE = 1e-12


# ---------------------------------------------------------------- the pool and the score

class Pool:
    """The scored failing drives. Types are admitted on all outcomes, before the keep list (as units_rule.py runs before --restrict)."""

    def __init__(self, manifest: Path, routes: Path, keep: Path | None):
        entries = {str(e["id"]): e for e in json.loads(manifest.read_text())}
        failed = {str(r["id"]): not r["success"] for r in map(json.loads, routes.read_text().split("\n")[:-1])}
        self.types = self.admitted(entries, failed)
        kept = set(failed) if keep is None else set(failed) & set(keep.read_text().split())
        pair_of = {r: re.sub(r"-s\d+$", "", entries[r]["pair"]) for r in kept}
        self.pairs, self.drives = sorted(set(pair_of.values())), len(kept)
        self.ids = sorted(r for r in kept if failed[r])
        self.at = {r: i for i, r in enumerate(self.ids)}
        self.pair = np.array([self.pairs.index(pair_of[r]) for r in self.ids])
        self.T = np.array([[entries[r]["role"] == "pilot_slice" and t in entries[r]["practice_gaps"] for r in self.ids] for t in self.types])

    @staticmethod
    def admitted(entries: dict, failed: dict) -> list[str]:
        out = []
        for kind in sorted({t for e in entries.values() for t in e["practice_gaps"]} - {"F2D_Wall"}):
            with_object = [failed[r] for r, e in entries.items() if r in failed and e["role"] == "pilot_slice" and kind in e["practice_gaps"]]
            twins = [failed[r] for r, e in entries.items() if r in failed and e["role"] != "pilot_slice" and kind in e["neighbourhood_of"]]
            if sum(with_object) >= 5 and 2 * sum(with_object) * max(len(twins), 1) >= 3 * sum(twins) * len(with_object):
                out.append(kind)
        return out

    def places(self, groups: list) -> np.ndarray:
        """Rows over the scored failing drives. The first ten different groups are taken before the cut to the scored drives."""
        distinct = []
        for group in map(frozenset, groups):
            if group not in distinct:
                distinct.append(group)
        out = np.zeros((min(TEN, len(distinct)), len(self.ids)))
        for row, group in zip(out, distinct):
            row[[self.at[r] for r in group if r in self.at]] = 1
        return out

    def draws(self, stream: int) -> np.ndarray:
        """(1 + DRAWS, failing drives): how often each drive counts. The first line is the pool itself."""
        rng, n = np.random.default_rng(stream), len(self.pairs)
        times = [np.ones(n)] + [np.bincount(rng.integers(0, n, n), minlength=n) for _ in range(DRAWS)]
        return np.array(times)[:, self.pair]

    def deal(self, rng: np.random.Generator) -> np.ndarray:
        """The types again, after pairs with equally many failing drives of a type have changed places."""
        inside = self.T.any(0)
        cards = np.unique(self.pair[inside])
        size = np.array([(inside & (self.pair == p)).sum() for p in cards])
        kind = np.array([self.T[:, inside & (self.pair == p)][:, 0].argmax() for p in cards])
        new = kind.copy()
        for s in np.unique(size):
            new[size == s] = rng.permutation(kind[size == s])
        of_pair = dict(zip(cards.tolist(), new.tolist()))
        T = np.zeros_like(self.T)
        for i in np.flatnonzero(inside):
            T[of_pair[self.pair[i]], i] = True
        return T


def score(lists: list[np.ndarray], T: np.ndarray, w: np.ndarray) -> np.ndarray:
    """(2, draws): the locked and the order-free score, median over the lists."""
    per_run = []
    for G in lists:
        best, total = np.zeros((len(w), len(T))), np.zeros((len(w), len(T)))
        for k in range(TEN):
            if k < len(G):
                both, either = w @ (T * G[k]).T, w @ np.maximum(T, G[k]).T
                best = np.maximum(best, np.where(either > 0, both / np.where(either > 0, either, 1), 0))
            total += best
        per_run.append([total.mean(1) / TEN, best.mean(1)])
    return np.median(per_run, axis=0)


def dealt_scores(pool: Pool, lists: list[np.ndarray], deals: list[np.ndarray]) -> np.ndarray:
    """(deals,): the locked score at the point, for each deal of the types."""
    stack = np.array(deals, float)
    size, per_run = stack.sum(2), []
    for G in lists:
        both = np.einsum("dtn,kn->dtk", stack, G)
        overlap = both / np.maximum(size[:, :, None] + G.sum(1)[None, None] - both, 1)
        best = np.maximum.accumulate(overlap, axis=2)
        per_run.append((best.sum(2) + (TEN - len(G)) * best[:, :, -1]).mean(1) / TEN)
    return np.median(per_run, axis=0)


# ---------------------------------------------------------------- behaviour's tree

def behaviour(cache: Path) -> tuple[list[str], np.ndarray, np.ndarray]:
    """b3_behaviour.py's features in words of my own: the last 6 saved frames before the failure, the whole drive, and the rule breaks."""
    with np.load(cache) as f:
        ids, meta, speeds, steps = [str(r) for r in f["route_id"]], [json.loads(m) for m in f["meta"]], f["ego_speed"], f["step"]
    kinds, rows = sorted(set().union(*(m["infractions"] for m in meta))), []
    for m, speed, step in zip(meta, speeds, steps):
        there = np.isfinite(speed)
        v, s = speed[there], step[there]
        end = len(v) if m["failure_step"] is None else int(np.searchsorted(s, m["failure_step"], side="left"))
        last_v, last_t = v[:max(end, 1)][-6:], (s / 20.0)[:max(end, 1)][-6:]
        push = np.diff(last_v) / np.maximum(np.diff(last_t), 1e-6) if len(last_v) > 1 else np.zeros(1)
        rows.append([last_v.mean(), last_v.min(), last_v.max(), last_v[-1], push.mean(), push.min(), v.mean(), np.mean(v < 0.5), np.log1p(10 * len(v)),
                     *(float(m["infractions"].get(k) or 0) for k in kinds)])
    X = np.array(rows)
    spread = X.std(0)
    return ids, (X - X.mean(0)) / np.where(spread > 0, spread, 1), np.array([not m["success"] for m in meta])


class Tree:
    """Any tree of joins: members of a node, and the parts that are left when the last k - 1 joins are undone."""

    def __init__(self, leaves: list[frozenset], joins: list[tuple[int, int]]):
        self.leaves, self.nodes, self.joins = len(leaves), list(leaves), joins
        for a, b in joins:
            self.nodes.append(self.nodes[a] | self.nodes[b])

    def cut(self, k: int) -> list[frozenset]:
        """k parts, largest first. Equally large ones keep scipy's numbers: a walk from the top, first branch first, where a drive that stands alone
        gets its number after the branches beside it."""
        undone, found = len(self.nodes) - min(k, self.leaves) + 1, []

        def walk(node: int) -> None:
            if node < undone:
                return found.append(self.nodes[node])
            for child in sorted(self.joins[node - self.leaves], key=lambda c: len(self.nodes[c]) == 1):
                walk(child)
        walk(len(self.nodes) - 1)
        return sorted(found, key=len, reverse=True)

    def recipe(self) -> list[frozenset]:
        """Cuts into 2, 3, 5, 6, 7 ... parts until ten different groups stand in the list."""
        out: list = []
        for k in [2, 3, *range(5, self.leaves + 1)]:
            if k > 5 and len(out) >= TEN:
                break
            out += [g for g in self.cut(k) if g not in out]
        return out[:TEN]


def ward_of_drives(ids: list[str], X: np.ndarray) -> Tree:
    return Tree([frozenset([r]) for r in ids], [(int(min(a, b)), int(max(a, b))) for a, b in linkage(X, "ward")[:, :2]])


# ---------------------------------------------------------------- captions in a nested list

def stem(word: str) -> str:
    if len(word) > 5:
        word = re.sub(r"(ing|ed)$", "", word)
    return word[:-1] if len(word) > 3 and word[-1] == "s" and word[-2] != "s" else word


def word_weights(captions: list[dict]) -> tuple[dict, np.ndarray]:
    """1 + log(count), times log((1 + n) / (1 + texts with the word)) + 1, for words in two texts or more, each text to length 1."""
    texts = [[stem(w) for w in re.findall(r"[a-z]+", " . ".join(str(c[f]) for f in ("scene", "reason", "mode")).lower())] for c in captions]
    held = {}
    for text in texts:
        for w in set(text):
            held[w] = held.get(w, 0) + 1
    column = {w: i for i, w in enumerate(sorted(w for w, n in held.items() if n >= 2))}
    X = np.zeros((len(texts), len(column)))
    for row, text in zip(X, texts):
        for w in text:
            if w in column:
                row[column[w]] += 1
    X[X > 0] = 1 + np.log(X[X > 0])
    X *= np.log((1 + len(texts)) / (1 + np.array([held[w] for w in column]))) + 1
    return {str(c["id"]): i for i, c in enumerate(captions)}, X / np.maximum(np.linalg.norm(X, axis=1, keepdims=True), 1e-300)


def join_groups(groups: list[frozenset], middles: np.ndarray) -> Tree:
    """Ward's rule on whole groups: always join the two whose union raises the spread least."""
    live, joins = {i: (len(g), m) for i, (g, m) in enumerate(zip(groups, middles))}, []
    while len(live) > 1:
        keys = list(live)
        _, a, b = min((live[a][0] * live[b][0] / (live[a][0] + live[b][0]) * float(((live[a][1] - live[b][1]) ** 2).sum()), a, b)
                      for i, a in enumerate(keys) for b in keys[i + 1:])
        (na, ma), (nb, mb) = live.pop(a), live.pop(b)
        live[len(groups) + len(joins)] = (na + nb, (na * ma + nb * mb) / (na + nb))
        joins.append((a, b))
    return Tree(groups, joins)


def nested(groups: list[frozenset], where: dict, X: np.ndarray) -> list[frozenset]:
    return join_groups(groups, np.array([X[[where[m] for m in sorted(g)]].mean(0) for g in groups])).recipe()


# ---------------------------------------------------------------- the reading

def shape(point: float, tries: np.ndarray) -> tuple[float, float, float]:
    return float(point), *map(float, np.percentile(tries, [2.5, 97.5]))


def above(lead: tuple) -> bool:
    return lead[1] > EDGE


def size_word(L0: tuple, L1: tuple, C: tuple) -> str:
    if not above(L0):
        return "no lead to read"
    if C[0] >= L0[0] / 2 and above(C):
        return "most of the lead goes, and a lead is left" if above(L1) else "most of the lead goes"
    return "most of the lead stays" if C[0] < L0[0] / 2 and above(L1) else "cannot tell"


def read(manifest: Path, routes: Path, keep: Path | None, captions: Path, rival: Path, cache: Path, groups: Path, mapping: Path) -> dict:
    pool = Pool(manifest, routes, keep)
    runs = [[frozenset(map(str, g)) for g in run["axes"]] for run in next(iter(json.loads(captions.read_text()).values()))]
    stored = [frozenset(map(str, a["rollouts"])) for a in json.loads(rival.read_text())["axes"]]
    as_read = [pool.places(run) for run in runs]
    K = [int((G.sum(1) > 0).sum()) for G in as_read]

    ids, X, fell = behaviour(cache)
    whole = ward_of_drives([r for r, f in zip(ids, fell) if f], X[fell])
    scored = np.array([r in pool.at for r in ids])
    assert set(pool.at) == {r for r, s, f in zip(ids, scored, fell) if s and f}
    versions = {"b": (whole, stored)}
    if scored.sum() < fell.sum():
        own = ward_of_drives([r for r, s in zip(ids, scored) if s], X[scored])
        versions["a"] = (own, own.recipe())
    trimmed = lambda parts: sorted((g for g in (part & pool.at.keys() for part in parts) if g), key=len, reverse=True)

    (texts,) = json.loads(groups.read_text()).values()
    route = {salted: str(m["route"]) for salted, m in json.loads(mapping.read_text())["mapping"].items()}
    where, W = word_weights(texts["captions"])
    named = [[frozenset(m["members"]) for m in sorted(run["modes"], key=lambda m: (-len(m["members"]), m["name"]))[:TEN] if m["members"]] for run in texts["runs"]]
    same_runs = [[frozenset(route[m] for m in g) for g in run] for run in named] == runs
    way2 = [pool.places([frozenset(route[m] for m in g) for g in nested(run, where, W)]) for run in named]

    lists = {"captions": as_read, "nested captions": way2}
    for name, (tree, original) in versions.items():
        lists[f"behaviour {name}"] = [pool.places(original)]
        lists[f"one cut {name}"] = [pool.places(trimmed(tree.cut(k))) for k in K]
    rng = np.random.default_rng(730)
    deals = [pool.deal(rng) for _ in range(DEALS)]
    drawn = {stream: {name: score(G, pool.T, pool.draws(stream)) for name, G in lists.items()} for stream in range(11)}
    dealt = {name: dealt_scores(pool, G, deals) for name, G in lists.items()}

    out = {"routes": pool.drives, "failing": len(pool.ids), "types": len(pool.types), "K": [min(K), max(K)], "stored list comes back": whole.recipe() == stored,
           "groups.json gives the runs": same_runs, "scores": {n: [float(drawn[0][n][m][0]) for m in (LOCKED, FREE)] for n in lists},
           "chance": {n: float(d.mean()) for n, d in dealt.items()}}
    for name in versions:
        for way, (up, down) in {"1": ("captions", f"one cut {name}"), "2": ("nested captions", f"behaviour {name}")}.items():
            cell = {}
            for metric, label in ((LOCKED, "locked"), (FREE, "free")):
                s = {n: drawn[0][n][metric] for n in lists}
                before, after = s["captions"] - s[f"behaviour {name}"], s[up] - s[down]
                L0, L1, C = (shape(d[0], d[1:]) for d in (before, after, before - after))
                cell[label] = {"L0": L0, "L1": L1, "C": C, "word": size_word(L0, L1, C)}
            ends = [np.percentile((drawn[n][up] - drawn[n][down])[LOCKED][1:], 2.5) for n in range(11)]
            gap = dealt[up] - dealt[down]
            out[f"way {way}{name}"] = cell | {"streams above 0": int(sum(e > EDGE for e in ends)), "near": bool(abs(ends[0]) <= 0.003),
                                              "share": float((1 + (gap >= cell["locked"]["L1"][0] - EDGE).sum()) / (1 + DEALS))}
    return out


if __name__ == "__main__":
    print(json.dumps(read(*(None if a == "-" else Path(a) for a in sys.argv[1:])), indent=1))
