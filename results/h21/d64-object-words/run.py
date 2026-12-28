"""D64 (post hoc, descriptive): do word groups of the stored descriptions follow the failure types without the words for things and vehicles?

Protocol docs/research/experiments/d64-object-words/protocol.md (56bcea3d), committed before this file. The word list is read from its table. Pools and
their gate are D62's, the matched deal and its random stream are D63's, scorer and pair bootstrap are score_views.py's. All imported.
Nothing is chosen, and no locked word changes. No description, leftover word, group name or number by failure type is written or printed.

    OMP_NUM_THREADS=2 PYTHONPATH=src /opt/miniconda3/bin/python results/h21/d64-object-words/run.py             # H28's three pools, writes results.json
    PYTHONPATH=src /opt/miniconda3/bin/python results/h21/d64-object-words/run.py --tables                      # markdown from results.json

On another pool it writes nothing and prints totals only (the protocol has the full command for H29's private drives, to be run once):

    run.py --pool MANIFEST ROUTES --texts GROUPS.json --mapping MAPPING.json --caption AXES.json --rival B3.json --known-words FOLDER

--check-line TEXT is for pools other than H29's. If the pool does not give that line, the program stops before any D64 number.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import re
import subprocess
import sys
import time
import warnings
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from multiprocessing import get_context
from pathlib import Path
from typing import NamedTuple

import numpy as np
from sklearn.cluster import KMeans
from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS, TfidfVectorizer
from sklearn.metrics import adjusted_rand_score
from sklearn.preprocessing import normalize

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


d63 = load_module("d64_d63_run", REPO / "results/h21/d63-dealt-units-null/run.py")
agents = load_module("d64_agents", REPO / "docs/research/experiments/f2d-views-caption/agents.py")
d62, views, h29_read, GateFailed = d63.d62, d63.views, d63.real_pool.read, d63.GateFailed

PROTOCOL = REPO / "docs/research/experiments/d64-object-words/protocol.md"
PROTOCOL_COMMIT = "56bcea3d"
LABEL = "post hoc, descriptive; a diagnosis of a fixed row; changes no locked word"
STORED = Path.home() / "autoresearch-local/data/results/h28-captions"
POOLS = {"s27_31": "f", "s27_29": "g", "s30_31": "h"}
DECIDES = "s27_31"
ROUNDS = {"first": ("caption", STORED), "second": ("caption_round2", STORED / "round2")}
H29_LINE = "1194 routes, 340 failing, 5 units, 16 failing pairs; captions 0.165; lead +0.093 [0.035, 0.146]; matched share 0.0005"

TRIES, CUTS, CHECK_TRIES = d63.TRIES, 1000, 1000
GROUPS, SEEDS, OTHER_SEEDS = 10, tuple(range(6)), tuple(range(6, 12))
LEVEL, TOL, LOCKED, METRICS = d63.LEVEL, d63.TOL, d63.LOCKED, d63.METRICS
RANDOM_CUTS, AS_TRUTH, HALF, ROAD = range(4)  # n of the streams [64, pool, n]
MOST_AS_TRUTH, HALF_FOUND, FEWEST_TWINS, MOST_NEW_WORDS = 0.07, 0.80, 10, 0.05

FULL, OBJECT, REST, TRAFFIC, CLAUSE = "full", "object words", "rest", "rest with traffic", "rest by clause"
TEXTS = (FULL, OBJECT, REST, TRAFFIC, CLAUSE)
CAPTION, RIVAL = "caption row", "B3-behaviour"
BOTH, FOLLOWS, VEHICLES, ONLY, UNKNOWN = "both", "rest follows", "vehicles or traffic", "object only", "cannot tell"
SENTENCES = {
    BOTH: "Groups made without the words for things and vehicles show a link to the failure types, and losing those words costs more than losing as much other text.",
    FOLLOWS: "Groups made without the words for things and vehicles show a link, and losing those words is not shown to cost more than losing as much other text.",
    VEHICLES: "The link shows only if the words for vehicles and words like \"stopped\" and \"oncoming\" beside a thing stay in. "
              "Nobody can say whether they mean the inserted object or the traffic.",
    ONLY: "Groups made without the words for things and vehicles show no link, and groups made from those words alone show one.",
    UNKNOWN: "This test cannot say.",
}
LEAD_WITHOUT, LEAD_LOST, LEAD_UNREAD = "lead without the object words", "lead not shown without them", "lead cannot be read"


# ---------------------------------------------------------------- the cut

class Word(NamedTuple):
    text: str
    stem: str
    after_mark: bool  # a punctuation mark, or the start of a field, stands before it


MARK, SPLITS = re.compile(r"[.,;:()]"), ("and", "but", "while")
FUNCTION_WORDS = (set(ENGLISH_STOP_WORDS) - set("fire bill side front back move".split())) | set("s t d ll re ve don doesn didn isn wasn aren".split())
FUNCTION_STEMS = {agents.stems(w)[0] for w in FUNCTION_WORDS}
NEVER_BEFORE_THE_NOUN = frozenset(
    "bad badly brake braking check dead double drive emerging end failed fully group hard hidden intersection junction lane lead low many obscured occluded of on "
    "oncoming opposite other over priority rear right road shoulder small solid stop stopped sudden to way yield "
    "adjacent approaching crossing following left merging moving overtaking passing slow slower static stationary traffic turning".split())


def word_table() -> dict[str, list[str]]:
    """The protocol's table, family by family."""
    block = PROTOCOL.read_text().split("| Family | Words |", 1)[1].split("\n\n", 1)[0]
    return {family: listed.split() for family, listed in re.findall(r"^\| ([a-z][a-z ]*) \| (.+?) \|$", block, flags=re.M)}


def with_plurals(word: str) -> list[str]:
    forms = [word, word + "s"]
    if re.search(r"(s|x|ch|sh)$", word):
        forms.append(word + "es")
    if re.search(r"[^aeiou]y$", word):
        forms.append(word[:-1] + "ies")
    return forms


def listed_stems(leave_out: str | None = None) -> frozenset:
    return frozenset(agents.stems(form)[0] for family, listed in word_table().items() if family != leave_out for word in listed for form in with_plurals(word))


STRICT, LENIENT = listed_stems(), listed_stems("vehicles")


def words(description: dict) -> list[Word]:
    """The describer's three fields as one text. A field starts after a mark, so no cut runs from one field into the next."""
    text, end, found = " . ".join(str(description[field]) for field in ("scene", "reason", "mode")).lower(), 0, []
    for match in re.finditer(r"[a-z]+", text):
        found.append(Word(match.group(), agents.stems(match.group())[0], not found or bool(MARK.search(text[end:match.start()]))))
        end = match.end()
    return found


def taken(text: list[Word], listed: frozenset, never: frozenset = frozenset()) -> list[bool]:
    """Each listed word and up to two words directly before it. A word of `never` is left where it is, and the word before it is still looked at."""
    take = [False] * len(text)
    for i, word in enumerate(text):
        if word.stem not in listed:
            continue
        take[i] = True
        for before in (i - 1, i - 2):
            if before < 0 or text[before + 1].after_mark or text[before].text in FUNCTION_WORDS:
                break
            take[before] |= text[before].text not in never
    return take


def in_a_listed_clause(text: list[Word]) -> list[bool]:
    """True for every word of a stretch that holds a listed word, and for the words that split stretches."""
    stretch = np.cumsum([word.after_mark or word.text in SPLITS or (i > 0 and text[i - 1].text in SPLITS) for i, word in enumerate(text)])
    dropped = {n for n, word in zip(stretch, text) if word.stem in STRICT}
    return [n in dropped or word.text in SPLITS for n, word in zip(stretch, text)]


def five_texts(drives: list[list[Word]]) -> dict[str, list[list[str]]]:
    strict, lenient, clause = ([cut(text) for text in drives] for cut in (
        lambda t: taken(t, STRICT), lambda t: taken(t, LENIENT, NEVER_BEFORE_THE_NOUN), in_a_listed_clause))

    def kept(masks: list, want: bool) -> list[list[str]]:
        return [[word.stem for word, cut in zip(text, mask) if cut == want] for text, mask in zip(drives, masks)]
    texts = {FULL: [[word.stem for word in text] for text in drives], OBJECT: kept(strict, True), REST: kept(strict, False),
             TRAFFIC: kept(lenient, False), CLAUSE: kept(clause, False)}
    check_cut(texts)
    return texts


def is_part_of(part: list[str], whole: list[str]) -> bool:
    rest = iter(whole)
    return all(stem in rest for stem in part)


def check_cut(texts: dict[str, list[list[str]]]) -> None:
    for full, cut, *rests in zip(*(texts[name] for name in TEXTS)):
        if Counter(cut) + Counter(rests[0]) != Counter(full) or not all(is_part_of(part, full) for part in (cut, *rests)):
            raise GateFailed("taken and kept words do not make up the full text")
        if any(listed & set(rest) for listed, rest in zip((STRICT, LENIENT, STRICT), rests)):
            raise GateFailed("a listed word is left in a rest")


# ---------------------------------------------------------------- the groups

def weigher(norm: str | None = "l2") -> TfidfVectorizer:
    return TfidfVectorizer(analyzer=list, min_df=2, sublinear_tf=True, norm=norm)


def ranked_groups(weights, seeds: tuple) -> list[np.ndarray]:
    """One K-means run per seed: the place of every text's group, by size, ties by the smallest salted id (the texts are in that order)."""
    runs = []
    for seed in seeds:
        found = KMeans(GROUPS, n_init=10, random_state=seed).fit_predict(weights)
        names, first, sizes = np.unique(found, return_index=True, return_counts=True)
        place = np.empty(GROUPS, int)
        place[names[np.lexsort((first, -sizes))]] = np.arange(len(names))
        runs.append(place[found])
    return runs


class RandomCuts:
    """The null for "less text": whole stems go from every text, in random order, until as much weight is gone as the strict cut takes."""

    def __init__(self, drives: list[list[Word]], texts: dict, rng: np.random.Generator, tries: int):
        fitted = weigher(None).fit(texts[FULL])
        self.weights = fitted.transform(texts[FULL]).tocsc()
        squares, left = self.weights.power(2), fitted.transform(texts[REST]).power(2)
        whole = np.asarray(squares.sum(axis=1)).ravel()
        self.target = float(np.mean(1 - np.asarray(left.sum(axis=1)).ravel() / whole))
        share = np.asarray(squares.multiply(1 / whole[:, None]).mean(axis=0)).ravel()
        content = {word.stem for text in drives for word in text if word.text not in FUNCTION_WORDS} - FUNCTION_STEMS - STRICT
        self.stems = fitted.get_feature_names_out()
        free = np.flatnonzero([stem in content for stem in self.stems])
        self.kept, self.gone = [], []
        for _ in range(tries):
            order = rng.permutation(free)
            out = order[:int(np.searchsorted(np.cumsum(share[order]), self.target)) + 1]
            keep = np.ones(len(share), bool)
            keep[out] = False
            self.kept.append(keep)
            self.gone.append(float(share[out].sum()))
            if self.gone[-1] < self.target - TOL or STRICT & set(self.stems[out]):
                raise GateFailed("a random cut takes too little weight or a listed word")

    def __iter__(self):
        return (normalize(self.weights[:, keep].tocsr()) for keep in self.kept)


# ---------------------------------------------------------------- one pool with one set of descriptions

class Source:
    """The failing drives in the order of their salted ids, their descriptions, the pool's two stored rows and its matched deals."""

    def __init__(self, stream: int, model, units: list[str], caption: list, rival: list, texts: Path, mapping: Path):
        self.stream, self.model, self.units = stream, model, units
        route_of = {salted: found["route"] for salted, found in json.loads(mapping.read_text())["mapping"].items()}
        (stored,) = json.loads(texts.read_text()).values()
        items = sorted(stored["captions"], key=lambda item: item["id"])
        self.routes, self.words = [route_of[item["id"]] for item in items], [words(item) for item in items]
        if len(set(self.routes)) != len(items) or set(self.routes) != h29_read.failing_ids(model):
            raise GateFailed("the descriptions and the failing drives are not the same drives")
        self.sorted_as_stored = [groups_of([[route_of[m] for m in mode["members"]] for mode in run["modes"]]) for run in stored["runs"]] == [
            groups_of(run) for run in caption]
        self.lists = {CAPTION: caption, RIVAL: rival}
        self.table = d63.Table(model, self.lists, units)
        self.place = np.array([self.table.index[route] for route in self.routes])
        by_id = {r["id"]: r for r in model.routes}
        self.unseen = np.array([by_id[route]["role"] == "pilot_slice" for route in self.routes])
        self.pair = np.array([self.table.pairs.index(p) if p in self.table.pairs else -1 for p in (views.pair_key(by_id[route]) for route in self.routes)])
        self.boot = h29_read.weighted(model)
        self.behind = np.flatnonzero(self.table.labels != d63.NO_UNIT)
        self.in_pair = (self.table.card[:, None] == self.behind).astype(np.float32)
        self.real = self.cards(self.table.labels[None])
        self.deals = self.table.deal(d63.MATCHED, TRIES, np.random.default_rng([63, stream, d63.STREAMS[d63.MATCHED]]))
        self.dealt = self.cards(self.deals)

    def rng(self, n: int) -> np.random.Generator:
        return np.random.default_rng([64, self.stream, n])

    def cards(self, labels: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        """For each try and unit: which failing pairs it holds, and how many failing drives. Tries and units share the first axis."""
        held = (labels[:, None, self.behind] == np.arange(len(self.units))[None, :, None]).reshape(-1, len(self.behind)).astype(np.float32)
        return held, held @ self.in_pair.sum(axis=0)

    def matrices(self, runs: list[np.ndarray]) -> list[np.ndarray]:
        out = []
        for run in runs:
            groups = np.zeros((run.max() + 1, len(self.table.drives)), bool)
            groups[run, self.place] = True
            out.append(groups)
        return out

    def as_routes(self, runs: list[np.ndarray]) -> list[list[list[str]]]:
        return [[[self.routes[i] for i in np.flatnonzero(run == g)] for g in range(run.max() + 1)] for run in runs]

    def scores(self, runs: list[np.ndarray], cards: tuple) -> dict[str, np.ndarray]:
        """D63's Table.scores, counted by pair and not by drive, so that thousands of lists can be scored. `gate_scorer` holds the two together."""
        (held, drives), found = cards, []
        for groups in runs:
            both = (held @ (groups @ self.in_pair).T.astype(np.float32)).astype(float)
            match = np.maximum.accumulate(both / (groups.sum(axis=1) + drives[:, None] - both), axis=1)
            unit_scores = np.array([(match.sum(axis=1) + (views.AXIS_BUDGET - len(groups)) * match[:, -1]) / views.AXIS_BUDGET, match[:, -1]])
            found.append(unit_scores.reshape(2, -1, len(self.units)).mean(axis=2))
        return dict(zip(METRICS, np.median(found, axis=0)))


def groups_of(run: list) -> set[frozenset]:
    return {frozenset(group) for group in run if group}


def gate_scorer(source: Source) -> float:
    """This file's scorer against D63's on both stored rows and every matched deal."""
    theirs = source.table.scores(source.deals)
    gap = max(float(np.abs(source.scores(runs, source.dealt)[m] - theirs[m, row]).max()) for row, runs in source.table.lists.items() for m in METRICS)
    if gap > TOL:
        raise GateFailed("this file's scorer differs from D63's")
    return gap


class Row:
    """One list: its score on the real units, on every matched deal and in every pair draw."""

    def __init__(self, source: Source, matrices: list[np.ndarray], routes: list):
        real, self.dealt = source.scores(matrices, source.real), source.scores(matrices, source.dealt)
        self.real = {m: float(v[0]) for m, v in real.items()}
        drawn = views.model_row_scores(*source.boot, routes, source.units)
        self.boot = {m: drawn[m]["score"] for m in METRICS}
        if max(abs(self.boot[m][0] - self.real[m]) for m in METRICS) > TOL:
            raise GateFailed("the locked scorer gives another score")

    def beside(self, metric: str = LOCKED) -> dict:
        mean = float(self.dealt[metric].mean())
        return {"score": self.real[metric], "dealt_mean": mean, "margin": self.real[metric] - mean, "share": float(d63.shares(self.dealt[metric], self.real[metric]))}

    def lead(self, rival: "Row", metric: str = LOCKED) -> dict:
        share = d63.shares(self.dealt[metric] - rival.dealt[metric], self.real[metric] - rival.real[metric])
        return views.contrast(self.boot[metric], rival.boot[metric]) | {"share": float(share)}

    def numbers(self, rows: dict) -> dict:
        out = self.beside() | {"top10": self.beside("top10")}
        if self is not rows[RIVAL]:
            out |= {"lead": self.lead(rows[RIVAL]), "top10_lead": self.lead(rows[RIVAL], "top10")}
        if self not in (rows[FULL], rows[RIVAL], rows[CAPTION]):
            out["minus_full"] = views.contrast(self.boot[LOCKED], rows[FULL].boot[LOCKED])
        return out


def check_line(source: Source, rows: dict) -> str:
    """The pool and its known caption lead in one line, to compare with a published one."""
    lead, failing = rows[CAPTION].lead(rows[RIVAL]), sum(r["failed"] for r in source.model.routes)
    return (f"{len(source.model.ids)} routes, {failing} failing, {len(source.units)} units, {len(source.behind)} failing pairs; "
            f"captions {rows[CAPTION].real[LOCKED]:.3f}; lead {lead['delta']:+.3f} [{lead['interval'][0]:.3f}, {lead['interval'][1]:.3f}]; "
            f"matched share {lead['share']:.4f}")


# ---------------------------------------------------------------- the checks

def deals_as_truth(source: Source, matrices: list, null: np.ndarray) -> float:
    fresh = source.table.deal(d63.MATCHED, CHECK_TRIES, source.rng(AS_TRUTH))
    return float(np.mean(d63.shares(null, source.scores(matrices, source.cards(fresh))[LOCKED]) <= LEVEL))


def half_dealt(source: Source, tries: int, rng: np.random.Generator) -> np.ndarray:
    """In each try a random half of the pairs in the units takes part in a matched deal of its own. The other half keeps its unit."""
    labels, drives = source.table.labels, np.bincount(source.table.card, minlength=len(source.table.pairs))
    out = np.tile(labels, (tries, 1))
    for row in out:
        half = rng.choice(source.behind, len(source.behind) // 2, replace=False)
        for n in np.unique(drives[half]):
            cards = half[drives[half] == n]
            row[cards] = rng.permutation(row[cards])
    return out


def half_strength(source: Source, matrices: list, row: Row) -> dict:
    tries = half_dealt(source, CHECK_TRIES, source.rng(HALF))
    found, null = source.scores(matrices, source.cards(tries))[LOCKED], row.dealt[LOCKED]
    return {"found": float(np.mean(d63.shares(null, found) <= LEVEL)), "mean_margin": float(found.mean() - null.mean()),
            "pairs_that_change_unit": float(np.mean((tries != source.table.labels)[:, source.behind]))}


def road_visible(source: Source, runs: list[np.ndarray]) -> dict:
    """How often a drive with the object and a base-twin drive of its pair share a group, beside the same groups with the drives shuffled."""
    unseen, twin = np.nonzero((source.pair[:, None] == source.pair) & (source.pair[:, None] >= 0) & source.unseen[:, None] & ~source.unseen)
    labels, rng = np.array(runs), source.rng(ROAD)

    def together(found: np.ndarray) -> float:
        return float(np.mean(found[:, unseen] == found[:, twin]))
    real = together(labels)
    null = np.array([together(labels[:, rng.permutation(labels.shape[1])]) for _ in range(CHECK_TRIES)])
    below = float(np.mean(null < real - TOL))
    return {"together": real, "shuffled_mean": float(null.mean()), "above_this_share_of_random": below, "passes": below > 0.95}


def alike(a: np.ndarray, b: np.ndarray) -> float:
    """Adjusted Rand index over the drives that both runs place."""
    both = (a >= 0) & (b >= 0)
    return float(adjusted_rand_score(a[both], b[both]))


def list_likeness(source: Source, runs: list[np.ndarray]) -> dict:
    caption = [np.where(groups.any(axis=0), groups.argmax(axis=0), -1)[source.place] for groups in source.table.lists[CAPTION]]
    own = [alike(caption[i], caption[j]) for i in range(len(caption)) for j in range(i)]
    return {"full_text_and_caption_row": float(np.mean([alike(a, b) for a in runs for b in caption])), "caption_row_with_itself": float(np.mean(own))}


def pair_likeness(source: Source, weights, rows: np.ndarray, fewest: int = 0) -> dict:
    """The mean likeness of all couples of pairs in one unit, on the real units and on every matched deal. `rows` says which drives speak for a pair."""
    speaks = [np.flatnonzero(rows & (source.pair == pair)) for pair in source.behind]
    has = np.array([len(mine) > 0 for mine in speaks])
    if has.sum() < max(fewest, 2):
        return {"read": False}
    mean = np.array([np.asarray(weights[mine].mean(axis=0)).ravel() for mine in speaks if len(mine)])
    like = mean @ mean.T
    np.fill_diagonal(like, 0)

    def value(cards: tuple) -> np.ndarray:
        held = cards[0][:, has].astype(float)
        couples = held.sum(axis=1) * (held.sum(axis=1) - 1)
        total, count = (x.reshape(-1, len(source.units)).sum(axis=1) for x in (((held @ like) * held).sum(axis=1), couples))
        return np.divide(total, count, out=np.full(len(total), np.inf), where=count > 0)  # a deal without a couple counts against a small share
    real, null = float(value(source.real)[0]), value(source.dealt)
    if not np.isfinite(real):
        return {"read": False}
    return {"read": True, "pairs": int(has.sum()), "value": real, "dealt_mean": float(null[np.isfinite(null)].mean()), "share": float(d63.shares(null, real))}


# ---------------------------------------------------------------- the reading

def follows(cell: dict) -> bool:
    return cell["share"] <= LEVEL


def reading(rows: dict, cut_share: float, half: dict, road: dict) -> dict:
    """The protocol's table, as numbers in and one word out. `failed` names the conditions that keep `object only` or any word away."""
    full, rest = rows[FULL], rows[REST]
    anchor = {"the full text does not follow the types": not follows(full),
              "the full text's margin is under half of the caption row's": full["margin"] < rows[CAPTION]["margin"] / 2}
    if any(anchor.values()):
        return {"word": UNKNOWN, "anchor": False, "failed": [name for name, on in anchor.items() if on]}
    if follows(rest):
        return {"word": BOTH if cut_share <= LEVEL else FOLLOWS, "anchor": True, "failed": []}
    if follows(rows[TRAFFIC]):
        return {"word": VEHICLES, "anchor": True, "failed": []}
    failed = {"the rest's margin is a third of the full text's or more": rest["margin"] >= full["margin"] / 3,
              "losing the object words is not shown to cost more than losing as much other text": cut_share > LEVEL,
              "the object words do not follow the types": not follows(rows[OBJECT]),
              "a link about half as strong would often be missed": half["found"] < HALF_FOUND,
              "the grouping sees too little of the road": not road["passes"]}
    return {"word": UNKNOWN if any(failed.values()) else ONLY, "anchor": True, "failed": [name for name, on in failed.items() if on]}


def lead_word(rows: dict) -> str:
    shown = {name: rows[name]["lead"]["interval"][0] > 0 and follows(rows[name]["lead"]) for name in (FULL, REST)}
    if not shown[FULL]:
        return LEAD_UNREAD
    return LEAD_WITHOUT if shown[REST] else LEAD_LOST


def additions(found: dict) -> list[str]:
    """The protocol's fixed additions. They change no word."""
    word, rows, twins, out = found["word"], found["first_seeds"]["rows"], found["twin_likeness"], []
    if word in (BOTH, FOLLOWS):
        out += [f"The rest's margin is {rows[REST]['margin']:.3f} and B3-behaviour's is {rows[RIVAL]['margin']:.3f}. "
                + ("A list that uses no words follows the types too." if follows(rows[RIVAL]) else "B3-behaviour, which uses no words, is not shown to follow the types here."),
                "Descriptions of the same routes without the object are also alike within a type. So the road, the traffic or what the car did there can make such a "
                "link without a trace of the object." if twins["read"] and follows(twins) else "Nothing here tells the road from a trace of the object."]
        if follows(rows[CLAUSE]):
            out.append("The rest by clause follows the types as well, so the link does not hang on words that stand beside the object.")
    if word == ONLY and follows(found["rest_likeness"]):
        out.append("The rest still holds a link, but ten word groups do not pick it up.")
    if word != UNKNOWN and rows[REST]["minus_full"]["interval"][1] >= 0:
        out.append("The fall from the full text to the rest is not shown for other pairs.")
    return out


def look(source: Source, weights: dict, cuts: RandomCuts, seeds: tuple, stored: dict) -> tuple[dict, dict]:
    """Everything that hangs on the K-means seeds."""
    runs = {name: ranked_groups(weights[name], seeds) for name in TEXTS}
    matrices = {name: source.matrices(found) for name, found in runs.items()}
    rows = stored | {name: Row(source, matrices[name], source.as_routes(runs[name])) for name in TEXTS}
    numbers = {name: row.numbers(rows) for name, row in rows.items()}
    margins = []
    for cut in cuts:
        lists = source.matrices(ranked_groups(cut, seeds))
        margins.append(source.scores(lists, source.real)[LOCKED][0] - source.scores(lists, source.dealt)[LOCKED].mean())
    margins = np.array(margins)
    cut_share = float((np.sum(margins <= numbers[REST]["margin"] + TOL) + 1) / (len(margins) + 1))
    half, road = half_strength(source, matrices[FULL], rows[FULL]), road_visible(source, runs[REST])
    return {"rows": numbers, "random_cuts": {"mean_margin": float(margins.mean()), "sd": float(margins.std()), "cut_share": cut_share},
            "full_minus_caption_row": views.contrast(rows[FULL].boot[LOCKED], rows[CAPTION].boot[LOCKED]), "lists_alike": list_likeness(source, runs[FULL]),
            "half_strength": half, "road": road, "reading": reading(numbers, cut_share, half, road),
            "deals_as_truth": deals_as_truth(source, matrices[REST], rows[REST].dealt[LOCKED])}, runs


def fingerprint(source: Source) -> str:
    """One number for all groups of both seed sets and of the first ten random cuts."""
    texts = five_texts(source.words)
    weights = [weigher().fit_transform(texts[name]) for name in TEXTS] + list(RandomCuts(source.words, texts, source.rng(RANDOM_CUTS), min(10, CUTS)))
    return hashlib.sha256(b"".join(run.astype(np.int64).tobytes() for w in weights for run in ranked_groups(w, SEEDS + OTHER_SEEDS))).hexdigest()


def stored_rows(source: Source) -> dict:
    return {name: Row(source, source.table.lists[name], source.lists[name]) for name in (CAPTION, RIVAL)}


def read(source: Source, stored: dict) -> dict:
    texts = five_texts(source.words)
    weights = {name: weigher().fit_transform(texts[name]) for name in TEXTS}
    cuts = RandomCuts(source.words, texts, source.rng(RANDOM_CUTS), CUTS)
    first, other = (look(source, weights, cuts, seeds, stored)[0] for seeds in (SEEDS, OTHER_SEEDS))
    if first["deals_as_truth"] > MOST_AS_TRUTH:
        raise GateFailed("deals that stand in for the truth get a small share too often")
    word, failed = first["reading"]["word"], list(first["reading"]["failed"])
    if other["reading"]["word"] != word:
        failed.append(f"K-means seeds 6 to 11 give `{other['reading']['word']}` and seeds 0 to 5 `{word}`")
        word = UNKNOWN
    twins = (source.table.labels != d63.NO_UNIT)[source.pair] & (source.pair >= 0) & ~source.unseen
    found = {"word": word, "failed": failed, "first_seeds": first, "other_seeds": other,
             "rest_likeness": pair_likeness(source, weights[REST], source.unseen),
             "twin_likeness": pair_likeness(source, weights[REST], twins, FEWEST_TWINS),
             "random_cut_weight": {"strict_cut": cuts.target, "random_mean": float(np.mean(cuts.gone))},
             "words_per_text": {name: float(np.mean([len(text) for text in texts[name]])) for name in TEXTS},
             "empty_texts": {name: sum(not text for text in texts[name]) for name in TEXTS}}
    return found | {"additions": additions(found), "lead_word": lead_word(first["rows"])}


def new_word_share(drives: list[list[Word]], known: set[str]) -> float:
    """The share of the content words whose stem is neither listed nor known."""
    content = [word.stem for text in drives for word in text if word.text not in FUNCTION_WORDS]
    return sum(stem not in known and stem not in STRICT for stem in content) / len(content)


def known_stems(folder: Path) -> set[str]:
    files = sorted(folder.rglob("groups-*.json"))
    return {word.stem for path in files for pool in json.loads(path.read_text()).values() for item in pool["captions"] for word in words(item)}


# ---------------------------------------------------------------- H28's pools

def stored_source(key: str, which: str) -> tuple[Source, dict]:
    pool, (row, folder) = d62.Pool(key), ROUNDS[which]
    source = Source(list(d62.POOLS).index(key), pool.model, pool.units["primary"], pool.runs[row], pool.runs["B3_behaviour"],
                    folder / f"groups-{POOLS[key]}.json", STORED / "mapping.json")
    return source, {"pool": pool, "row": row}


def gate(source: Source, pool, row: str, rows: dict) -> dict:
    """D62's committed values, D63's stored matched shares, and the caption row's own groups come back."""
    if not source.sorted_as_stored:
        raise GateFailed("the caption row did not sort these descriptions")
    committed = d62.gate(pool, pool.scores(d62.STORED))
    cells = json.loads((d63.HERE / "results.json").read_text())["pools"][pool.key]["cells"]
    (theirs,) = [c["lead"][d63.MATCHED]["share"] for c in cells if (c["metric"], c["row"], c["rival"]) == (LOCKED, row, "B3_behaviour")]
    mine = rows[CAPTION].lead(rows[RIVAL])["share"]
    if abs(mine - theirs) > TOL:
        raise GateFailed("D63's matched share of the caption lead is not reproduced")
    return {"committed_values": committed["values_checked"], "largest_difference": committed["largest_difference"], "matched_share_of_the_caption_lead": mine,
            "scorer_gap": gate_scorer(source)}


def stored_task(job: tuple[str, str, str]) -> tuple:
    key, which, what = job
    warnings.simplefilter("ignore")
    source, at = stored_source(key, which)
    if what == "again":
        return job, fingerprint(source)
    rows, start = stored_rows(source), time.time()
    checked = gate(source, at["pool"], at["row"], rows)
    return job, {"gate": checked, "layout": check_line(source, rows)} | read(source, rows) | {"fingerprint": fingerprint(source), "seconds": round(time.time() - start, 1)}


def run_stored() -> dict:
    """Every pool and set of descriptions, and its groups again in a process of their own."""
    jobs, start = [(key, which, what) for what in ("read", "again") for key in POOLS for which in ROUNDS], time.time()
    with ProcessPoolExecutor(2, mp_context=get_context("spawn"), max_tasks_per_child=1) as workers:
        done = {}
        for job, found in workers.map(stored_task, jobs):
            done[job] = found
            print(f"{time.time() - start:6.0f} s  {' '.join(job)}: {found['word'] if job[2] == 'read' else 'groups made again'}", flush=True)
    pools = {key: {which: done[key, which, "read"] for which in ROUNDS} for key in POOLS}
    for key, sets in pools.items():
        for which, found in sets.items():
            found["same_groups_in_a_second_process"] = found["fingerprint"] == done[key, which, "again"]
            if not found["same_groups_in_a_second_process"]:
                raise GateFailed("a second process gives other groups")
    first, second = (pools[DECIDES][which]["word"] for which in ROUNDS)
    files = [folder / f"groups-{POOLS[key]}.json" for _, folder in ROUNDS.values() for key in POOLS] + [STORED / "mapping.json"]
    return {"protocol": str(PROTOCOL.relative_to(REPO)), "protocol_commit": PROTOCOL_COMMIT, "protocol_sha256": hashlib.sha256(PROTOCOL.read_bytes()).hexdigest(),
            "label": LABEL, "deals": TRIES, "random_cuts": CUTS, "word": first, "word_from_the_second_descriptions": second, "same_word": first == second,
            "pools": pools, "descriptions_sha256": {str(path.relative_to(STORED)): hashlib.sha256(path.read_bytes()).hexdigest() for path in files},
            "seconds": round(time.time() - start, 1)}


# ---------------------------------------------------------------- output

def exact(share: float) -> str:
    return f"{share:.4f}"


def cut_off(share: float) -> str:
    return "0.001 or less" if share <= 0.001 else f"{share:.3f}"


def shown(cell: dict | None) -> str:
    return "" if cell is None else f"{cell['delta']:+.3f} [{cell['interval'][0]:.3f}, {cell['interval'][1]:.3f}]"


def row_line(name: str, c: dict, show) -> str:
    lead = c.get("lead")
    return (f"| {name} | {c['score']:.3f} | {c['margin']:+.3f} | {show(c['share'])} | {shown(c.get('minus_full'))} | {shown(lead)} | {show(lead['share']) if lead else ''} | "
            f"{c['top10']['score']:.3f}, {c['top10']['margin']:+.3f}, {show(c['top10']['share'])} |")


def likeness_line(name: str, cell: dict, show) -> str:
    """For a private pool the share alone, as the protocol says."""
    if not cell["read"]:
        return f"{name}: not read"
    return f"{name}: " + (f"{cell['value']:.3f}, dealt mean {cell['dealt_mean']:.3f}, " if show is exact else "") + f"share {show(cell['share'])}"


def seed_lines(found: dict, show) -> list[str]:
    cuts, alike_, half, road, back = (found[k] for k in ("random_cuts", "lists_alike", "half_strength", "road", "full_minus_caption_row"))
    return ["| Text | Score | Margin | Matched share | Minus full text | Lead over B3-behaviour | Lead's matched share | Top-10: score, margin, share |",
            "|---|---:|---:|---:|---|---|---:|---|", *(row_line(name, c, show) for name, c in found["rows"].items()), "",
            f"word of these seeds: {found['reading']['word']}; anchor {'holds' if found['reading']['anchor'] else 'fails'}",
            f"random cuts: mean margin {cuts['mean_margin']:+.3f}, cut share {cuts['cut_share']:.3f}",
            f"full text minus caption row {shown(back)}; lists alike {alike_['full_text_and_caption_row']:.2f}, caption row with itself {alike_['caption_row_with_itself']:.2f}",
            f"half strength: found in {half['found']:.1%} of tries, mean margin {half['mean_margin']:+.3f}",
            f"road: same group {road['together']:.2f}, shuffled {road['shuffled_mean']:.2f}, {'passes' if road['passes'] else 'fails'}"]


def lines(found: dict, show) -> list[str]:
    """One pool and one set of descriptions. The same lines for H28's pools and, with `cut_off`, for a private one."""
    return [f"word: {found['word']}. {SENTENCES[found['word']]}", *(f"  failed: {name}" for name in found["failed"]), *(f"  {text}" for text in found["additions"]),
            f"lead: {found['lead_word']}", "", "K-means seeds 0 to 5", "", *seed_lines(found["first_seeds"], show),
            likeness_line("rest likeness", found["rest_likeness"], show), likeness_line("twin likeness", found["twin_likeness"], show), "",
            "K-means seeds 6 to 11", "", *seed_lines(found["other_seeds"], show)]


def tables(result: dict) -> str:
    out = []
    for key, sets in result["pools"].items():
        for which, found in sets.items():
            out += ["", f"## {d62.POOLS[key]['name']}, {which} descriptions", "", found["layout"], *lines(found, exact),
                    f"deals as the truth: {found['first_seeds']['deals_as_truth']:.3f}; pairs that change unit at half strength "
                    f"{found['first_seeds']['half_strength']['pairs_that_change_unit']:.2f}; pairs in the twin read {found['twin_likeness'].get('pairs')}"]
    return "\n".join(out)


# ---------------------------------------------------------------- another pool

def private_source(args: argparse.Namespace) -> Source:
    model = h29_read.load_pool(*args.pool)
    return Source(len(d62.POOLS), model, h29_read.primary_units(model), views.read_axes(args.caption), views.read_axes(args.rival), args.texts, args.mapping)


def with_new_words(found: dict, share: float) -> dict:
    """If synonyms may have passed the cut, a yes becomes `cannot tell`."""
    if share <= MOST_NEW_WORDS:
        return found
    failed = found["failed"] + ["more than 5% of the content words are new"]
    if found["word"] in (BOTH, FOLLOWS):
        found = found | {"word": UNKNOWN, "failed": failed, "additions": []}
    return found | {"lead_word": UNKNOWN} if found["lead_word"] == LEAD_WITHOUT else found


def private(args: argparse.Namespace) -> str:
    """Totals only, and all of them at the end: a run that stops early has printed no D64 number."""
    source = private_source(args)
    rows = stored_rows(source)
    if check_line(source, rows) != args.check_line:
        return "check line: not equal. Stopped, no number was made."
    gate_scorer(source)
    again = subprocess.run([sys.executable, str(Path(__file__).resolve()), *sys.argv[1:], "--fingerprint"], capture_output=True, text=True)
    if again.stdout.strip() != fingerprint(source):
        return "a second process gives other groups. Stopped, no number was made."
    share = new_word_share(source.words, known_stems(args.known_words))
    found = with_new_words(read(source, rows), share)
    return "\n".join(["check line: equal", "a second process gives the same groups: yes", "deals as the truth: passes",
                      f"the caption row sorted these descriptions: {'yes' if source.sorted_as_stored else 'no'}", f"new words: {share:.1%}", *lines(found, cut_off)])


def parsed() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--tables", action="store_true", help="print the tables from results.json")
    parser.add_argument("--pool", nargs=2, type=Path, metavar=("MANIFEST", "ROUTES"))
    for name in ("--texts", "--mapping", "--caption", "--rival", "--known-words"):
        parser.add_argument(name, type=Path)
    parser.add_argument("--check-line", default=H29_LINE)
    parser.add_argument("--fingerprint", action="store_true", help="print one number for the groups and nothing else")
    return parser.parse_args()


def main() -> None:
    args = parsed()
    if args.tables:
        print(tables(json.loads((HERE / "results.json").read_text())))
    elif args.pool:
        sys.excepthook = d63.real_pool.quiet_crash
        warnings.simplefilter("ignore")
        print(fingerprint(private_source(args)) if args.fingerprint else private(args))
    else:
        try:
            result = run_stored()
        except GateFailed as failure:
            raise SystemExit(f"a check failed, nothing reported: {failure}")
        (HERE / "results.json").write_text(json.dumps(result, indent=1) + "\n")
        print(f"word: {result['word']}; second descriptions: {result['word_from_the_second_descriptions']}; {result['seconds']:.0f} s")


if __name__ == "__main__":
    main()
