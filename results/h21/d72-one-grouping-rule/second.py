"""D72, second program by a second reader: the one-rule lists, their scores and both kinds of chance again, from the plan alone.

Plan: docs/research/experiments/d72-one-grouping-rule/protocol.md (bde311b6). The parts lists, main, chance and side were written, committed and
run before their writer opened run.py, results.json or report.md. They import neither run.py nor the study's scorer: units, score, bootstrap,
features, trees and shuffles are written again here. The parts compare and open came after the reading.

    OMP_NUM_THREADS=2 PYTHONPATH=src python results/h21/d72-one-grouping-rule/second.py PART

PART is lists (needed first, kept outside the clone), main, chance, side, compare or open. Each part adds its numbers to second.json. Nothing by
failure type, no drive, no group name and no word of a description is printed or stored. compare holds results.json against second.json. open
tries choices that the plan left open or decided one way, over B3-behaviour only. Its words are the plan's rule used outside the plan.
"""
from __future__ import annotations

import hashlib
import json
import os
import pickle
import re
import sys
from itertools import groupby
from pathlib import Path

import numpy as np
from scipy.cluster.hierarchy import fcluster, linkage
from sklearn.cluster import AgglomerativeClustering, KMeans
from sklearn.decomposition import PCA
from sklearn.feature_extraction.text import TfidfVectorizer

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
RESULTS = HERE / "second.json"
KEPT = Path(os.environ.get("D72_SECOND_TMP", "/tmp")) / "d72-second-lists.pkl"
TEXTS = Path.home() / "autoresearch-local/data/results/h28-captions"
F2D, H28 = REPO / "results/savio/f2d-h27", REPO / "results/h28"
POOLS = {"P5": {"res": F2D / "res-s27-31all", "axes": F2D / "axes-s27-31all", "seeds": "s27-31", "texts": "f", "parts": ("pooled3", "pooled-s30-31")},
         "P3": {"res": F2D / "res3", "axes": REPO / "results/h27/axes3", "seeds": "s27-29", "texts": "g", "parts": ("pooled3",)},
         "P2": {"res": F2D / "res-s30-31", "axes": F2D / "axes-s30-31", "seeds": "s30-31", "texts": "h", "parts": ("pooled-s30-31",)}}
SETS = {"first": "", "second": "round2"}
ROWS = {"B3-behaviour": "b3_behaviour", "B3-infraction": "b3_infraction", "query-mean": "query-mean", "m23": "m23", "m40": "m40",
        "img-mean-allseq": "img-mean-allseq"}
SOURCES = {"m23 window": "m15-source", "m23 whole": "route-L8", "m40 window": "m39-source", "m40 whole": "route-L20"}
TREES = ("B3-behaviour", "query-mean", "img-mean-allseq")
TEN, DRAWS, DEALS, BATCH = 10, 2000, 10_000, 500
OWN_STREAMS = tuple(range(7200, 7220))
METRICS = ("locked", "order-free")
NO_LEAD, GOES, GOES_LEFT, STAYS, UNSURE = ("no lead to read", "most of the lead goes", "most of the lead goes, and a lead is left",
                                           "most of the lead stays", "cannot tell")


# ---------------------------------------------------------------- pools

class Pool:
    """The failing drives of one pool with their pair, seed and type. Only failing drives stand in any group or type."""

    def __init__(self, key: str):
        spec = POOLS[key]
        failed = {r["id"]: not r["success"] for r in map(json.loads, (spec["res"] / "routes.jsonl").read_text().splitlines()) if "success" in r}
        drives = [m for m in json.loads((spec["res"] / "manifest.json").read_text()) if m["id"] in failed]
        pair = {m["id"]: re.sub(r"-s\d+$", "", m["pair"]) for m in drives}
        self.key, self.drives, self.pairs = key, len(drives), sorted(set(pair.values()))
        self.types = self.admitted(drives, failed)
        fallen = [m for m in drives if failed[m["id"]]]
        self.ids = [m["id"] for m in fallen]
        self.at = {route: i for i, route in enumerate(self.ids)}
        self.pair = np.array([self.pairs.index(pair[route]) for route in self.ids])
        self.seed = np.array([m["seed"] for m in fallen])
        unseen = np.array([m["role"] == "pilot_slice" for m in fallen])
        self.type_sets = np.array([[u and t in m["practice_gaps"] for u, m in zip(unseen, fallen)] for t in self.types], bool)
        self.in_play = unseen
        self.by_pair = np.zeros((len(self.ids), len(self.pairs)))
        self.by_pair[np.arange(len(self.ids)), self.pair] = 1

    @staticmethod
    def admitted(drives: list, failed: dict) -> list[str]:
        """At least five failing drives with the object, and at least 1.5 times the base twins' failure rate. Wall is no primary unit."""
        count: dict = {}
        for m in drives:
            side = m["role"] == "pilot_slice"
            for kind in m["practice_gaps"] if side else m["neighbourhood_of"]:
                cell = count.setdefault(kind, {True: [0, 0], False: [0, 0]})[side]
                cell[0] += failed[m["id"]]
                cell[1] += 1
        return sorted(kind for kind, c in count.items() if kind != "F2D_Wall" and c[True][0] >= 5 and c[False][1]
                      and 2 * c[True][0] * c[False][1] >= 3 * c[False][0] * c[True][1])

    def matrix(self, groups: list) -> np.ndarray:
        """The first ten different groups as rows over the failing drives."""
        kept = list(dict.fromkeys(frozenset(g) for g in groups))[:TEN]
        out = np.zeros((len(kept), len(self.ids)), bool)
        for row, group in zip(out, kept):
            row[[self.at[route] for route in group]] = True
        return out

    def weights(self, stream: int, locked: bool = False) -> np.ndarray:
        """How often each pair is drawn: the pool itself first, then the draws. The locked stream draws places, the own ones draw counts."""
        rng, n = np.random.default_rng(stream), len(self.pairs)
        drawn = (np.stack([np.bincount(row, minlength=n) for row in rng.integers(0, n, size=(DRAWS, n))]) if locked
                 else rng.multinomial(n, np.full(n, 1 / n), size=DRAWS))
        return np.vstack([np.ones(n), drawn])


def best_so_far(both: np.ndarray, size: np.ndarray, kind: np.ndarray) -> np.ndarray:
    """(2, tries): the locked and the order-free score. `both` is (tries, groups, types), `size` (tries, groups), `kind` (tries, types)."""
    union = size[:, :, None] + kind[:, None, :] - both
    best = np.maximum.accumulate(np.divide(both, union, out=np.zeros_like(both), where=union > 0), axis=1)
    late = TEN - best.shape[1]
    return np.stack([(best.sum(axis=1) + late * best[:, -1]).mean(axis=1) / TEN, best[:, -1].mean(axis=1)])


def drawn_scores(pool: Pool, weights: np.ndarray, runs: list[np.ndarray]) -> np.ndarray:
    """(2, tries): the median over the runs in every draw of pairs."""
    kinds, out = pool.type_sets.astype(float), []
    for groups in runs:
        g = groups.astype(float)
        both = np.einsum("gn,tn,np->pgt", g, kinds, pool.by_pair, optimize=True)
        tries = weights @ both.reshape(len(pool.pairs), -1)
        out.append(best_so_far(tries.reshape(len(weights), len(g), -1), weights @ (g @ pool.by_pair).T, weights @ (kinds @ pool.by_pair).T))
    return np.median(out, axis=0)


# ---------------------------------------------------------------- features, by the recipe's description

def scaled(x: np.ndarray) -> np.ndarray:
    sd = x.std(axis=0)
    return (x - x.mean(axis=0)) / np.where(sd > 0, sd, 1.0)


def joined(key: str, name: str) -> dict:
    """Seeds one after the other, speeds padded on the right, then every drive in salted order."""
    parts = []
    for folder in POOLS[key]["parts"]:
        with np.load(F2D / folder / name) as found:
            parts.append({k: found[k] for k in ("route_id", "meta", "ego_speed", "step", "all_tokens", "driving_queries")})
    wide = max(p["ego_speed"].shape[1] for p in parts)
    for p in parts:
        for k in ("ego_speed", "step"):
            p[k] = np.pad(p[k], ((0, 0), (0, wide - p[k].shape[1])), constant_values=np.nan)
    whole = {k: np.concatenate([p[k] for p in parts]) for k in parts[0]}
    order = np.argsort([hashlib.sha256(("f2d-cache-v1" + str(route)).encode()).hexdigest() for route in whole["route_id"]])
    return {k: v[order] for k, v in whole.items()}


def behaviour(cache: dict, meta: list) -> np.ndarray:
    """Speeds before the failure and over the drive, and one count for each kind of rule break."""
    kinds, rows = sorted({k for m in meta for k in m["infractions"]}), []
    for speed, step, m in zip(cache["ego_speed"], cache["step"], meta):
        ok = ~np.isnan(speed)
        v, at = speed[ok], step[ok]
        before = np.ones(len(v), bool) if m["failure_step"] is None else at < m["failure_step"]
        if not before.any():
            before[0] = True
        w, t = v[before][-6:], at[before][-6:] / 20.0
        gain = np.diff(w) / np.maximum(np.diff(t), 1e-6) if len(w) > 1 else np.zeros(1)
        rows.append([w.mean(), w.min(), w.max(), w[-1], gain.mean(), gain.min(), v.mean(), (v < 0.5).mean(), np.log1p(len(v) * 10)]
                    + [float(m["infractions"].get(k, 0) or 0) for k in kinds])
    return scaled(np.array(rows))


def activations(cache: dict, site: str, layer: int, summary: int, dims: int = 32, **solver) -> np.ndarray:
    x = scaled(cache[site][:, summary, layer].astype(np.float32))
    return scaled(PCA(n_components=dims, random_state=0, **solver).fit_transform(scaled(x)))


def side_by_side(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    return np.hstack([a / np.sqrt(a.shape[1]), b / np.sqrt(b.shape[1])])


def features(key: str, **solver) -> tuple[dict, list, list]:
    """Row or source -> the features of its failing drives, with their ids and logs, all in salted order."""
    late = joined(key, "cache-w50.npz")
    whole = joined(key, "cache.npz")
    meta = [json.loads(str(m)) for m in whole["meta"]]
    fell = np.array([not m["success"] for m in meta])
    assert (late["route_id"] == whole["route_id"]).all()
    found = {"B3-behaviour": behaviour(whole, meta),
             "query-mean": activations(late, "driving_queries", 10, 1, **solver), "img-mean-allseq": activations(late, "all_tokens", 10, 1, **solver),
             "m23 window": activations(late, "driving_queries", 8, 1, **solver), "m23 whole": activations(whole, "driving_queries", 8, 0, **solver),
             "m40 window": activations(late, "driving_queries", 8, 1, 64, **solver), "m40 whole": activations(whole, "driving_queries", 20, 0, **solver)}
    for row in ("m23", "m40"):
        found[row] = side_by_side(found[row + " window"], found[row + " whole"])
    return ({k: v[fell] for k, v in found.items()}, [str(r) for r, f in zip(whole["route_id"], fell) if f], [m for m, f in zip(meta, fell) if f])


# ---------------------------------------------------------------- lists

def ranked(labels: np.ndarray, ids: list) -> list[list[str]]:
    """Largest first, equal sizes by cluster number. A negative label is in no group."""
    groups = [[ids[i] for i in np.flatnonzero(labels == c)] for c in sorted(set(labels.tolist())) if c >= 0]
    return sorted(groups, key=len, reverse=True)


def flipped(groups: list) -> list:
    """Largest first, equal sizes in the opposite order."""
    return [g for _, same in groupby(groups, key=len) for g in reversed(list(same))]


def one_cut(tree: np.ndarray, ids: list, k: int) -> list[list[str]]:
    return ranked(fcluster(tree, t=k, criterion="maxclust"), ids)


def cut_without_singles(tree: np.ndarray, ids: list, k: int) -> list[list[str]] | None:
    for n in range(k, len(ids) + 1):
        full = [g for g in one_cut(tree, ids, n) if len(g) > 1]
        if len(full) >= k:
            return full
    return None


def nested(tree: np.ndarray, ids: list, first=(2, 3, 5)) -> list[list[str]]:
    """The recipe: cuts at 2, 3, 5 and then one by one until ten different groups stand."""
    kept: list = []
    for n in (*first, *range(first[-1] + 1, len(ids) + 1)):
        if n > first[-1] and len(kept) >= TEN:
            break
        kept += [g for g in one_cut(tree, ids, n) if not any(set(g) == set(o) for o in kept)]
    return kept[:TEN]


def log_groups(ids: list, meta: list) -> list[tuple[str, set]]:
    groups: dict = {}
    for route, m in zip(ids, meta):
        for kind in [k for k, v in m["infractions"].items() if v] or ["no_recorded_infraction"]:
            groups.setdefault(kind, set()).add(route)
    return sorted(groups.items(), key=lambda cell: (-len(cell[1]), cell[0]))


def separate_log(stored: list[tuple[str, set]], rarest: bool = False) -> list[list[str]]:
    """Each drive stays in the largest (or the smallest) kind that names it. Equal sizes: the first by name."""
    home: dict = {}
    for kind, members in sorted(stored, key=lambda cell: (len(cell[1]) if rarest else -len(cell[1]), cell[0])):
        for route in members:
            home.setdefault(route, kind)
    left = {kind: sorted(r for r, k in home.items() if k == kind) for kind in set(home.values())}
    return [members for _, members in sorted(left.items(), key=lambda cell: (-len(cell[1]), cell[0]))]


def stored_runs(path: Path) -> list[list[list[str]]]:
    found = json.loads(path.read_text())
    if "axes" in found:
        return [[a["rollouts"] for a in found["axes"]]]
    (runs,) = found.values()
    return [run["axes"] for run in runs]


def caption_paths(key: str) -> dict[str, Path]:
    return {name: H28 / folder / f"axes-{POOLS[key]['seeds']}.json" for name, folder in SETS.items()}


def checked_list(groups: list, ids: list, k: int | None) -> None:
    sizes = [len(g) for g in groups]
    assert sizes == sorted(sizes, reverse=True) and sorted(r for g in groups for r in g) == sorted(ids) and (k is None or len(groups) == k)


def build(key: str) -> dict:
    """Every list of one pool. `features` stay in the kept file for `open`, which cuts them in other ways."""
    x, ids, meta = features(key)
    trees = {name: linkage(v, method="ward") for name, v in x.items()}
    log = log_groups(ids, meta)
    stored = {row: stored_runs(POOLS[key]["axes"] / f"{stem}.json")[0] for row, stem in ROWS.items()}
    back = {name: nested(trees[name], ids) == [sorted(g, key=ids.index) for g in stored_runs(POOLS[key]["axes"] / f"{stem}.json")[0]]
            for name, stem in ({row: ROWS[row] for row in TREES} | SOURCES).items()}
    captions = {name: stored_runs(path) for name, path in caption_paths(key).items()}
    counts = sorted({len(run) for runs in captions.values() for run in runs} | {TEN})
    same = {name: all(partition(fcluster(trees[name], t=k, criterion="maxclust"))
                      == partition(AgglomerativeClustering(n_clusters=k, linkage="ward").fit_predict(x[name])) for k in counts)
            for name in (*TREES, "m23", "m40")}
    rebuilt, a1, a3 = {}, {}, {}
    for row in (*TREES, "m23", "m40"):
        rebuilt[row] = {k: one_cut(trees[row], ids, k) for k in counts}
        a3[row] = {k: cut_without_singles(trees[row], ids, k) for k in counts}
        for k, groups in rebuilt[row].items():
            checked_list(groups, ids, k)
    for row in ("m23", "m40"):
        a1[row] = {k: one_cut(trees[row + " window"], ids, k) for k in counts}
    whole, rare = separate_log(log), separate_log(log, rarest=True)
    checked_list(whole, ids, None)
    checked_list(rare, ids, None)
    rebuilt["B3-infraction"] = dict.fromkeys(counts, whole)
    a3["B3-infraction"] = dict.fromkeys(counts, [g for g in whole if len(g) > 1])
    return {"ids": ids, "features": x, "stored": stored, "captions": captions, "rebuilt": rebuilt, "A1": a1, "A3": a3,
            "A2": {"B3-infraction": dict.fromkeys(counts, rare)}, "stored_trees_come_back": back, "sklearn_cuts_the_same": same,
            "log_comes_back": [set(g) for _, g in log] == [set(g) for g in stored["B3-infraction"]]}


def partition(labels: np.ndarray) -> set[frozenset]:
    return {frozenset(np.flatnonzero(labels == c).tolist()) for c in np.unique(labels)}


# ---------------------------------------------------------------- the reading

def cell(draws: np.ndarray) -> dict:
    low, high = np.percentile(draws[1:], [2.5, 97.5])
    return {"point": float(draws[0]), "low": float(low), "high": float(high), "middle": float(np.median(draws[1:]))}


def word(l0: dict, l1: dict, c: dict) -> str:
    if l0["low"] <= 0:
        return NO_LEAD
    half = c["point"] >= l0["point"] / 2
    if half and c["low"] > 0:
        return GOES_LEFT if l1["low"] > 0 else GOES
    return STAYS if not half and l1["low"] > 0 else UNSURE


def four(caption: np.ndarray, stored: np.ndarray, rebuilt: np.ndarray, caption_after: np.ndarray | None = None) -> dict:
    """L0, L1, C and G. A4 changes the captions' own list too, and then L0 is read with the changed one, as L1 is."""
    caption = caption if caption_after is None else caption_after
    return before_and_after(caption - stored, caption - rebuilt)


def before_and_after(l0: np.ndarray, l1: np.ndarray) -> dict:
    out = {"L0": cell(l0), "L1": cell(l1), "C": cell(l0 - l1), "G": cell(l0 - 2 * l1)}
    return out | {"word": word(out["L0"], out["L1"], out["C"])}


def one_drive_matches(pool: Pool, weights: np.ndarray, groups: np.ndarray) -> float:
    """The share of draws in which a group of one drive is the whole failing part of a type."""
    alone = groups[groups.sum(axis=1) == 1]
    if not len(alone):
        return 0.0
    size = weights @ (pool.type_sets @ pool.by_pair).T
    hit = np.zeros(len(weights), bool)
    for i in alone.argmax(axis=1):
        for t in np.flatnonzero(pool.type_sets[:, i]):
            mine = weights[:, pool.pair[i]]
            hit |= (mine > 0) & (size[:, t] == mine)
    return float(hit[1:].mean())


class Scored:
    """The rows of one pool in one stream of draws. Lists that are equal are scored once."""

    def __init__(self, pool: Pool, weights: np.ndarray):
        self.pool, self.weights, self.seen = pool, weights, {}

    def row(self, runs: list) -> np.ndarray:
        name = tuple(tuple(tuple(sorted(g)) for g in run) for run in runs)
        if name not in self.seen:
            self.seen[name] = drawn_scores(self.pool, self.weights, [self.pool.matrix(run) for run in runs])
        return self.seen[name]


def matched(captions: list, lists: dict) -> list:
    """One rebuilt list for each caption run, with that run's number of groups."""
    return [lists[len(run)] for run in captions]


def main_cells(scored: Scored, lists: dict, alternatives: bool = True) -> dict:
    out: dict = {}
    for which, captions in lists["captions"].items():
        caption, turned = scored.row(captions), scored.row([flipped(run) for run in captions])
        for row in ROWS:
            stored = scored.row([lists["stored"][row]])
            made = {"main": lists["rebuilt"][row]}
            made |= {a: lists[a][row] for a in ("A1", "A2", "A3") if row in lists[a]} if alternatives else {}
            for name, by_count in made.items():
                runs = matched(captions, by_count)
                if any(run is None for run in runs):
                    continue
                after = scored.row(runs)
                out[which, row, name] = {m: four(caption[i], stored[i], after[i]) for i, m in enumerate(METRICS)}
            after = scored.row([flipped(run) for run in matched(captions, lists["rebuilt"][row])])
            out[which, row, "A4"] = {m: four(caption[i], stored[i], after[i], turned[i]) for i, m in enumerate(METRICS)}
    return out


def flat(cells: dict) -> dict:
    return {" | ".join(key): value for key, value in cells.items()}


# ---------------------------------------------------------------- chance

def dealt_scores(pool: Pool, runs: list[np.ndarray], owner: np.ndarray) -> np.ndarray:
    """(2, deals). `owner` is (deals, pairs): the type of every pair, -1 for none. Only failing drives with the object belong to a type."""
    kinds, out = np.arange(len(pool.types)), []
    play = pool.by_pair * pool.in_play[:, None]
    for groups in runs:
        inside, size, parts = groups.astype(float) @ play, groups.sum(axis=1).astype(float), []
        for at in range(0, len(owner), BATCH):
            held = (owner[at:at + BATCH][:, :, None] == kinds).astype(float)
            both = np.einsum("gp,dpt->dgt", inside, held, optimize=True)
            kind = np.einsum("p,dpt->dt", play.sum(axis=0), held)
            parts.append(best_so_far(both, np.tile(size, (len(held), 1)), kind))
        out.append(np.concatenate(parts, axis=1))
    return np.median(out, axis=0)


def owners(pool: Pool) -> np.ndarray:
    owner = np.full(len(pool.pairs), -1)
    for t, members in enumerate(pool.type_sets):
        for i in np.flatnonzero(members):
            assert owner[pool.pair[i]] in (-1, t)
            owner[pool.pair[i]] = t
    return owner


def deals(pool: Pool, rng: np.random.Generator, tries: int) -> tuple[np.ndarray, float]:
    """Pairs change types only with pairs of equally many failing drives. Also the share of pairs that cannot change places."""
    owner, load = owners(pool), (pool.by_pair * pool.in_play[:, None]).sum(axis=0)
    out, stuck, behind = np.tile(owner, (tries, 1)), 0, np.flatnonzero(owner >= 0)
    for n in np.unique(load[behind]):
        cards = behind[load[behind] == n]
        stuck += len(cards) if len(set(owner[cards])) == 1 else 0
        out[:, cards] = rng.permuted(out[:, cards], axis=1)
    return out, stuck / len(behind)


def shuffled_scores(pool: Pool, runs: list[np.ndarray], rng: np.random.Generator, tries: int) -> np.ndarray:
    """(2, tries). Inside each seed the drives change places, all groups of a list together, so sizes and overlaps stay."""
    kinds, out, memory = pool.type_sets.astype(float), [], {}
    for groups in runs:
        name = groups.tobytes()
        if name not in memory:
            parts = []
            for at in range(0, tries, BATCH):
                many = min(BATCH, tries - at)
                order = np.tile(np.arange(len(pool.ids)), (many, 1))
                for seed in np.unique(pool.seed):
                    mine = np.flatnonzero(pool.seed == seed)
                    order[:, mine] = rng.permuted(order[:, mine], axis=1)
                both = np.stack([groups[:, order[:, members > 0]].sum(axis=2).T for members in kinds], axis=2).astype(float)
                parts.append(best_so_far(both, np.tile(groups.sum(axis=1).astype(float), (many, 1)), np.tile(kinds.sum(axis=1), (many, 1))))
            memory[name] = np.concatenate(parts, axis=1)
        out.append(memory[name])
    return np.median(out, axis=0)


def chance_of(pool: Pool, runs: list, owner: np.ndarray, rng: np.random.Generator) -> dict:
    made = [pool.matrix(run) for run in runs]
    both = dealt_scores(pool, made, owner)
    loose = shuffled_scores(pool, made, rng, DEALS)
    return {m: {"pairs kept": float(both[i].mean()), "drives shuffled": float(np.median(loose[i]))} for i, m in enumerate(METRICS)}


# ---------------------------------------------------------------- the two side reads on the captions

def stem(w: str) -> str:
    w = re.sub(r"(ing|ed)$", "", w) if len(w) > 5 else w
    return w[:-1] if len(w) > 3 and w.endswith("s") and not w.endswith("ss") else w


def described(key: str, which: str) -> tuple[list[str], object]:
    """The described drives in the order of their salted ids, and the word weights of their texts. Nothing of a text leaves this function."""
    (found,) = json.loads((TEXTS / SETS[which] / f"groups-{POOLS[key]['texts']}.json").read_text()).values()
    real = {salted: m["route"] for salted, m in json.loads((TEXTS / "mapping.json").read_text())["mapping"].items()}
    items = sorted(found["captions"], key=lambda item: item["id"])
    words = [[stem(w) for w in re.findall("[a-z]+", " . ".join(str(item[f]) for f in ("scene", "reason", "mode")).lower())] for item in items]
    return [real[item["id"]] for item in items], TfidfVectorizer(analyzer=list, min_df=2, sublinear_tf=True).fit_transform(words)


def nested_captions(run: list, routes: list, weights) -> list[list[str]]:
    dense, at = weights.toarray(), {r: i for i, r in enumerate(routes)}
    points, ids = [], []
    for group in run:
        points += [dense[[at[r] for r in group]].mean(axis=0)] * len(group)
        ids += list(group)
    order = np.argsort([at[r] for r in ids])
    return nested(linkage(np.array(points)[order], method="ward"), [ids[i] for i in order])


def program_captions(routes: list, weights) -> list[list[list[str]]]:
    """Ten K-means groups for each of the seeds 0 to 5, largest first, equal sizes by the smallest salted id."""
    runs = []
    for seed in range(6):
        labels = KMeans(TEN, n_init=10, random_state=seed).fit_predict(weights)
        groups = [np.flatnonzero(labels == c) for c in np.unique(labels)]
        runs.append([[routes[i] for i in g] for g in sorted(groups, key=lambda g: (-len(g), g[0]))])
    return runs


# ---------------------------------------------------------------- parts

def add(part: str, found: dict) -> None:
    whole = json.loads(RESULTS.read_text()) if RESULTS.exists() else {}
    RESULTS.write_text(json.dumps(whole | {part: found}, indent=1) + "\n")


def kept_lists() -> dict:
    return pickle.loads(KEPT.read_bytes())


def part_lists() -> None:
    lists = {key: build(key) for key in POOLS}
    KEPT.write_bytes(pickle.dumps(lists))
    out = {}
    for key, found in lists.items():
        pool = Pool(key)
        out[key] = {"drives": pool.drives, "failing": len(pool.ids), "types": len(pool.types), "pairs": len(pool.pairs),
                    "groups in the caption runs": {n: [len(r) for r in runs] for n, runs in found["captions"].items()},
                    "smallest caption group": min(len(g) for runs in found["captions"].values() for r in runs for g in r),
                    "drives left out by the caption runs": {n: [len(pool.ids) - len(set().union(*r)) for r in runs] for n, runs in found["captions"].items()},
                    "sizes stored": {row: [len(g) for g in groups] for row, groups in found["stored"].items()},
                    "sizes rebuilt": {row: [len(g) for g in groups[TEN]] for row, groups in found["rebuilt"].items()},
                    "sizes rebuilt, A3": {row: groups[TEN] and [len(g) for g in groups[TEN]] for row, groups in found["A3"].items()},
                    **{k: found[k] for k in ("stored_trees_come_back", "sklearn_cuts_the_same", "log_comes_back")}}
    add("lists", out)


def printed_lead(key: str, which: str) -> dict:
    found = json.loads((H28 / SETS[which] / f"read-{POOLS[key]['seeds']}.json").read_text())["caption_minus"]
    return {"B3-behaviour": found["B3_behaviour"], "B3-infraction": found["B3_infraction"], "m23": found["m23"], "query-mean": found["query-mean"]}


def part_main() -> None:
    out = {}
    for key, lists in kept_lists().items():
        pool = Pool(key)
        locked = Scored(pool, pool.weights(0, locked=True))
        cells = main_cells(locked, lists)
        gap = max(abs(a - b) for which in SETS for row, lead in printed_lead(key, which).items()
                  for a, b in zip((lead["delta"], *lead["interval"]), [cells[which, row, "main"]["locked"]["L0"][k] for k in ("point", "low", "high")]))
        assert gap < 1e-9, "a printed lead does not come back"
        own = [main_cells(Scored(pool, pool.weights(stream)), lists) for stream in OWN_STREAMS]
        words = {name: {m: dict(sorted(count_words([o[name][m]["word"] for o in own]).items())) for m in METRICS} for name in cells}
        ends = {name: {m: {q: {e: [float(f([o[name][m][q][e] for o in own])) for f in (min, np.mean, max)] for e in ("low", "high")} for q in ("L0", "L1", "C", "G")}
                       for m in METRICS} for name in cells}
        scores = {row: {m: float(locked.row([lists["stored"][row]])[i][0]) for i, m in enumerate(METRICS)} for row in ROWS}
        alone = {row: {"stored": one_drive_matches(pool, locked.weights, pool.matrix(lists["stored"][row])),
                       "rebuilt": one_drive_matches(pool, locked.weights, pool.matrix(lists["rebuilt"][row][TEN]))} for row in ROWS}
        out[key] = {"largest gap to a printed lead": gap, "stream 0": flat(cells), "words in 20 own streams": flat(words), "ends in 20 own streams": flat(ends),
                    "stored scores": scores, "share of draws with a perfect match of one drive": alone,
                    "caption scores": {w: {m: float(locked.row(runs)[i][0]) for i, m in enumerate(METRICS)} for w, runs in lists["captions"].items()}}
    add("main", out)


def count_words(words: list[str]) -> dict:
    return {w: words.count(w) for w in set(words)}


def part_chance() -> None:
    out = {}
    for n, (key, lists) in enumerate(kept_lists().items()):
        pool = Pool(key)
        owner, stuck = deals(pool, np.random.default_rng([7272, n]), DEALS)
        rng = np.random.default_rng([7273, n])
        found = {f"captions {which}": chance_of(pool, runs, owner, rng) for which, runs in lists["captions"].items()}
        for row in ROWS:
            found[f"{row} stored"] = chance_of(pool, [lists["stored"][row]], owner, rng)
            for which, captions in lists["captions"].items():
                found[f"{row} rebuilt for {which}"] = chance_of(pool, matched(captions, lists["rebuilt"][row]), owner, rng)
        out[key] = {"share of pairs that cannot move": stuck, "levels": found}
    add("chance", out)


def part_side() -> None:
    out = {}
    for n, (key, lists) in enumerate(kept_lists().items()):
        pool = Pool(key)
        scored = Scored(pool, pool.weights(0, locked=True))
        owner, _ = deals(pool, np.random.default_rng([7272, n]), DEALS)
        for which, captions in lists["captions"].items():
            routes, weights = described(key, which)
            assert set(routes) == set(pool.ids)
            tall = [nested_captions(run, routes, weights) for run in captions]
            sorted_by_program = program_captions(routes, weights)
            a, b, c = scored.row(tall), scored.row(captions), scored.row(sorted_by_program)
            made = {row: scored.row(matched(captions, lists["rebuilt"][row])) for row in ROWS}
            stored = {row: scored.row([lists["stored"][row]]) for row in ROWS}
            out[f"{key} | {which}"] = {m: {
                "nested minus stored captions": cell(a[i] - b[i]), "nested captions minus stored row": {row: cell(a[i] - stored[row][i]) for row in TREES},
                "program captions minus rebuilt row": {row: cell(c[i] - made[row][i]) for row in ROWS},
                "program captions minus stored row": {row: cell(c[i] - stored[row][i]) for row in ROWS},
                "score of nested captions": float(a[i][0]), "score of program captions": float(c[i][0])} for i, m in enumerate(METRICS)}
            out[f"{key} | {which}"]["chance of nested captions"] = chance_of(pool, tall, owner, np.random.default_rng([7274, n]))
    add("side", out)


# ---------------------------------------------------------------- after the reading: run.py's numbers beside these

THEIR_ROWS = {"B3_behaviour": "B3-behaviour", "B3_infraction": "B3-infraction"}
THEIR_METRICS = {"rank_averaged": "locked", "top10": "order-free"}


def three(theirs: dict, mine: dict) -> list[float]:
    return [abs(theirs["point"] - mine["point"]), abs(theirs["interval"][0] - mine["low"]), abs(theirs["interval"][1] - mine["high"])]


def side_gaps(theirs: dict, mine: dict) -> list[float]:
    gaps = []
    for at, by_metric in theirs["nested_captions"].items():
        for m, found in by_metric.items():
            own = mine[at.replace(" ", " | ")][THEIR_METRICS[m]]
            gaps += three(found["minus_captions"], own["nested minus stored captions"])
            for key, theirs_ in found.items():
                if key.startswith("minus_stored_"):
                    row = key.removeprefix("minus_stored_")
                    gaps += three(theirs_, own["nested captions minus stored row"][THEIR_ROWS.get(row, row)])
    for at, by_metric in theirs["word_groups"].items():
        for m, found in by_metric.items():
            own = mine[at.replace(" ", " | ")][THEIR_METRICS[m]]["program captions minus rebuilt row"]
            for key, theirs_ in found.items():
                if key.startswith("minus_rebuilt_"):
                    row = key.removeprefix("minus_rebuilt_")
                    gaps += three(theirs_, own[THEIR_ROWS.get(row, row)])
    return gaps


def chance_gaps(cells: list, mine: dict) -> dict:
    gaps: dict = {"pairs kept": [], "drives shuffled": []}
    for c in cells:
        row, which, level = THEIR_ROWS.get(c["row"], c["row"]), c["descriptions"], mine[c["pool"]]["levels"]
        names = {"captions": f"captions {which}", "stored": f"{row} stored", "rebuilt": f"{row} rebuilt for {which}"}
        for kind, found in c.get("chance", {}).items():
            kind = kind.replace("_", " ")
            gaps[kind] += [abs(found[key] - level[name][THEIR_METRICS[c["metric"]]][kind]) for key, name in names.items()]
    return {kind: {"numbers": len(found), "largest gap": max(found)} for kind, found in gaps.items()}


def part_compare() -> None:
    theirs, mine = (json.loads((HERE / name).read_text()) for name in ("results.json", "second.json"))
    gaps, other_words = [], 0
    for c in theirs["cells"]:
        own = mine["main"][c["pool"]]["stream 0"][" | ".join((c["descriptions"], THEIR_ROWS.get(c["row"], c["row"]), c["rule"]))][THEIR_METRICS[c["metric"]]]
        for q in ("L0", "L1", "C", "G"):
            gaps += [*three(c[q], own[q]), abs(c[q]["middle_of_draws"] - own[q]["middle"])]
        other_words += "word" in c and c["word"] != own["word"]
    sides = side_gaps(theirs["side_reads"], mine["side"])
    add("compare", {"cells": len(theirs["cells"]), "cells with a word": sum("word" in c for c in theirs["cells"]), "words that differ": other_words,
                    "numbers in the same stream": len(gaps), "largest gap": max(gaps), "numbers in the side reads": len(sides), "largest gap in the side reads": max(sides),
                    "chance, other random streams": chance_gaps(theirs["cells"], mine["chance"])})


# ---------------------------------------------------------------- open choices, over B3-behaviour

def joined_small(x: np.ndarray, ids: list, tree: np.ndarray, k: int, least: int) -> list[list[str]] | None:
    """Cut until k groups hold `least` drives. Every other drive joins the group with the nearest mean, so no drive is lost."""
    for n in range(k, len(ids) + 1):
        labels = fcluster(tree, t=n, criterion="maxclust")
        big = [c for c in np.unique(labels) if (labels == c).sum() >= least]
        if len(big) == k:
            means = np.stack([x[labels == c].mean(axis=0) for c in big])
            for i in np.flatnonzero(~np.isin(labels, big)):
                labels[i] = big[int(((means - x[i]) ** 2).sum(axis=1).argmin())]
            return ranked(labels, ids)
    return None


def k_means_runs(x: np.ndarray, ids: list, counts: list[int]) -> list[list[list[str]]]:
    """One run for each caption run, with its number of groups and its own seed, so that both sides have a median over six."""
    return [ranked(KMeans(k, n_init=10, random_state=seed).fit_predict(x), ids) for seed, k in enumerate(counts)]


def other_rebuilt(x: np.ndarray, ids: list, captions: list) -> dict[str, list]:
    """Other ways to put behaviour's failing drives into one separate list. The captions stay as they are."""
    ward, counts = linkage(x, method="ward"), [len(run) for run in captions]
    out = {f"one cut into {k} groups": [one_cut(ward, ids, k)] for k in (6, 7, 8, 9, 10, 11, 12, 15, 20)}
    out |= {f"groups under {least} drives join the nearest one": [joined_small(x, ids, ward, k, least) for k in counts] for least in (2, 3, 4)}
    out |= {f"{kind} linkage": [one_cut(linkage(x, method=kind), ids, k) for k in counts] for kind in ("average", "complete")}
    again = linkage(scaled(x), method="ward")
    out |= {"scaled on the failing drives only": [one_cut(again, ids, k) for k in counts], "K-means, six seeds": k_means_runs(x, ids, counts)}
    return {name: runs for name, runs in out.items() if all(run is not None for run in runs)}


def tie_orders(run: list, rng: np.random.Generator) -> list:
    return sorted((run[i] for i in rng.permutation(len(run))), key=len, reverse=True)


def joined_captions(run: list, routes: list, weights, how: str) -> list[list[str]]:
    """5a with another way to measure how near two caption groups are."""
    dense, at = weights.toarray(), {r: i for i, r in enumerate(routes)}
    means = np.stack([dense[[at[r] for r in group]].mean(axis=0) for group in run])
    return nested_union(run, linkage(means, method=how))


def nested_union(run: list, tree: np.ndarray) -> list[list[str]]:
    """The recipe's cuts of a tree whose leaves are whole groups. A deeper cut than the number of groups adds nothing."""
    names = [str(i) for i in range(len(run))]
    kept: list = []
    for n in (2, 3, 5, *range(6, len(run) + 1)):
        if n > 5 and len(kept) >= TEN:
            break
        found = sorted(([r for i in part for r in run[int(i)]] for part in one_cut(tree, names, n)), key=len, reverse=True)
        kept += [g for g in found if not any(set(g) == set(o) for o in kept)]
    return kept[:TEN]


def random_tree(leaves: int, rng: np.random.Generator) -> np.ndarray:
    """A linkage table that joins two parts at random in every step."""
    alive, size, rows = list(range(leaves)), dict.fromkeys(range(leaves), 1), []
    for step in range(leaves - 1):
        a, b = sorted(rng.choice(len(alive), 2, replace=False), reverse=True)
        one, two = alive.pop(a), alive.pop(b)
        size[leaves + step] = size[one] + size[two]
        rows.append([min(one, two), max(one, two), step + 1.0, size[leaves + step]])
        alive.append(leaves + step)
    return np.array(rows, float)


def reflected(draws: np.ndarray) -> dict:
    """The basic bootstrap interval: the percentile ends mirrored at the point."""
    c = cell(draws)
    return c | {"low": 2 * c["point"] - c["high"], "high": 2 * c["point"] - c["low"]}


def both(found: np.ndarray, l1: np.ndarray) -> dict:
    return {m: before_and_after(found[i], l1[i]) for i, m in enumerate(METRICS)}


def random_joins(pool: Pool, captions: list, stored: np.ndarray, tries: int = 300) -> dict:
    """The captions' own groups joined at random into a nested list: the lead over stored behaviour at the point."""
    rng, once = np.random.default_rng([7275, len(pool.ids)]), np.ones((1, len(pool.pairs)))
    leads = np.array([drawn_scores(pool, once, [pool.matrix(nested_union(run, random_tree(len(run), rng))) for run in captions])[:, 0]
                      for _ in range(tries)]) - stored[:, 0]
    return {m: {"tries": tries, "5th": float(np.percentile(leads[:, i], 5)), "middle": float(np.median(leads[:, i])), "95th": float(np.percentile(leads[:, i], 95)),
                "highest": float(leads[:, i].max())} for i, m in enumerate(METRICS)}


def open_cells(key: str, lists: dict, which: str) -> dict:
    pool = Pool(key)
    scored, captions, row = Scored(pool, pool.weights(0, locked=True)), lists["captions"][which], "B3-behaviour"
    caption, stored, x = scored.row(captions), scored.row([lists["stored"][row]]), lists["features"][row]
    l0, main_runs = caption - stored, matched(captions, lists["rebuilt"][row])
    rebuilt = scored.row(main_runs)
    others = other_rebuilt(x, lists["ids"], captions)
    out = {"captions separate as they are": {name: both(l0, caption - scored.row(runs)) for name, runs in others.items()},
           "shape of behaviour's other lists": {name: {"largest group": max(len(run[0]) for run in runs),
                                                       "failing drives outside the first ten groups": max(len(lists["ids"]) - sum(len(g) for g in run[:TEN]) for run in runs)}
                                                for name, runs in others.items()}}
    rng = np.random.default_rng([7276, len(pool.ids)])
    turned = [[np.mean([scored.row([tie_orders(run, rng) for run in runs]) for _ in range(40)], axis=0)] for runs in (captions, main_runs)]
    out["captions separate as they are"]["equal sizes in 40 random orders, averaged"] = both(turned[0][0] - stored, turned[0][0] - turned[1][0])
    out["each caption run alone"] = [both(scored.row([run]) - stored, scored.row([run]) - scored.row([made])) for run, made in zip(captions, main_runs)]
    routes, weights = described(key, which)
    ways = {"by the plan's 5a": [nested_captions(run, routes, weights) for run in captions]}
    ways |= {f"group means, {how} linkage": [joined_captions(run, routes, weights, how) for run in captions] for how in ("ward", "average", "complete")}
    dense = weights.toarray()
    ways["no language model: one Ward tree of the descriptions"] = [nested(linkage(dense, method="ward"), routes)]
    out["captions nested, behaviour as stored"] = {name: both(l0, scored.row(runs) - stored) for name, runs in ways.items()}
    out["captions joined at random, minus stored behaviour"] = random_joins(pool, captions, stored)
    one = scored.row([one_cut(linkage(dense, method="ward"), routes, TEN)])
    out["one Ward tool on both sides, one cut each"] = both(l0, one - scored.row([lists["rebuilt"][row][TEN]]))
    out["mirrored interval"] = {}
    for i, m in enumerate(METRICS):
        found = {"L0": reflected(l0[i]), "L1": reflected(caption[i] - rebuilt[i]), "C": reflected(rebuilt[i] - stored[i])}
        out["mirrored interval"][m] = found | {"word": word(found["L0"], found["L1"], found["C"])}
    return out


def part_open() -> None:
    found = kept_lists()
    out = {f"{key} | {which}": open_cells(key, lists, which) for key, lists in found.items() for which in SETS}
    for key, lists in found.items():
        pool = Pool(key)
        scored = Scored(pool, pool.weights(0, locked=True))
        stored, rebuilt = scored.row([lists["stored"]["B3-behaviour"]]), lists["rebuilt"]["B3-behaviour"]
        runs = [run for captions in lists["captions"].values() for run in captions]
        caption = scored.row(runs)
        out[f"{key} | both sets as twelve runs"] = both(caption - stored, caption - scored.row(matched(runs, rebuilt)))
    add("open", out)


PARTS = {"lists": part_lists, "main": part_main, "chance": part_chance, "side": part_side, "compare": part_compare, "open": part_open}

if __name__ == "__main__":
    PARTS[sys.argv[1]]()
