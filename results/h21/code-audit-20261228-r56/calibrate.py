"""Code audit r56, part 3: is the matched share right for lists that follow routes, or how often a route fails, and no failure type?

Plan: calibration-plan.md (e1807bb9), committed before this file. Real features of H27's and H28's drives, own list building, own counting (own.py).

    export OMP_NUM_THREADS=2; A=results/h21/code-audit-20261228-r56; P=/opt/miniconda3/bin/python
    $P $A/calibrate.py L1 s27_31          # one job: L1 to L4 on s27_28, s27_29, s30_31, s27_31 or h29_shape; writes calibration/L1-s27_31.json
    PYTHONPATH=src $P $A/calibrate.py c3  # D63's own made-up lists again, with and without the failing base twins
    $P $A/calibrate.py show > $A/calibration.txt
"""
import copy
import json
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
from scipy.cluster.hierarchy import fcluster, linkage
from scipy.stats import binomtest
from sklearn.cluster import KMeans

import own

HERE = Path(__file__).resolve().parent
OUT = HERE / "calibration"
CACHES = [own.FRESH / "pooled3/cache.npz", own.FRESH / "pooled-s30-31/cache.npz"]
WAYS = ("L1", "L2", "L3", "L4")
SHAPES = ("s27_28", "s27_29", "s30_31", "s27_31", "h29_shape")
LIST_PAIRS = {"L4": (1000, 2000)}  # on a stored pool, of H29's shape
KINDS, DEALS, LEVELS = ("main", "matched", "twins"), 1999, (0.05, 0.01, 0.001)
GROUPS, CUTS, DIMS = (8, 9, 10, 8, 9, 10), (2, 3, *range(5, 60)), 32
WINDOW, H29_LEAD = 1, 0.0927  # the summary of the approach window; results/h29/read.json
METRICS, PARTS = ("rank_averaged", "top10"), ("lead", "caption-like", "rival-like")


def scaled(x: np.ndarray) -> np.ndarray:
    spread = x.std(0)
    return (x - x.mean(0)) / np.where(spread > 0, spread, 1)


def components(x: np.ndarray) -> np.ndarray:
    """The first 32 principal components."""
    x = x - x.mean(0)
    left, size, _ = np.linalg.svd(x, full_matrices=False)
    return left[:, :DIMS] * size[:DIMS]


def motion(speed: np.ndarray, step: np.ndarray, failure_step: int | None) -> list[float]:
    """Speeds in the last six frames before the failure, or before the end, and over the drive."""
    logged = ~np.isnan(speed)
    v, step = speed[logged], step[logged]
    before = v if failure_step is None else v[step < failure_step]
    last = (before if len(before) else v[:1])[-6:]
    change = np.diff(last) if len(last) > 1 else np.zeros(1)
    return [last.mean(), last.min(), last.max(), last[-1], change.mean(), change.min(), v.mean(), np.mean(v < 0.5), np.log(len(v))]


class Drives:
    """The failing drives of one stored pool with their real features, and the features of every scored drive for L4."""

    def __init__(self, key: str, sites: bool):
        self.pool = own.stored_pool(key)
        drives = self.pool.drives
        self.pictures, moves, meta, self.sites = [], [], [], defaultdict(list)
        place = {}
        for path in CACHES:
            with np.load(path) as cache:
                rows = {name: i for i, name in enumerate(cache["route_id"].tolist())}
                mine = [rows[d["id"]] for d in drives if d["id"] in rows]
                place |= {d["id"]: len(place) + n for n, d in enumerate([d for d in drives if d["id"] in rows])}
                if not mine:
                    continue
                self.pictures.append(cache["vision_bridge"][mine][:, WINDOW].astype(np.float32))
                records, speed, step = [json.loads(cache["meta"][i]) for i in mine], cache["ego_speed"], cache["step"]
                moves += [motion(speed[i], step[i], m["failure_step"]) for i, m in zip(mine, records)]
                meta += records
                if sites:
                    for site in ("vision_bridge", "driving_queries", "all_tokens"):
                        block = cache[site][mine]
                        self.sites[site].append(block[:, :, None] if block.ndim == 3 else block)
        kinds = sorted({k for m in meta for k in m["infractions"]})
        logged = np.array([[float(m["infractions"].get(k, 0) or 0) for k in kinds] for m in meta])
        order = [place[d["id"]] for d in drives]
        self.pictures = np.vstack(self.pictures)[order]
        self.moves = np.hstack([np.array(moves), logged])[order]
        self.sites = {site: np.concatenate(blocks)[order] for site, blocks in self.sites.items()}
        self.failed = np.array([d["failed"] for d in drives])
        assert [not meta[i]["success"] for i in order] == self.failed.tolist(), "features and outcomes are not in the same order"
        self.unseen = np.array([d["unseen"] for d in drives])
        names = sorted({d["pair"] for d, bad in zip(drives, self.failed) if bad})
        self.names, number = names, {p: i for i, p in enumerate(names)}
        self.pair_of_all = np.array([number.get(d["pair"], -1) for d in drives])
        self.pair, self.role = self.pair_of_all[self.failed], self.unseen[self.failed]
        counts = np.array([[np.sum((self.pair == p) & (self.role == r)) for r in (True, False)] for p in range(len(names))], float)
        self.often = scaled(counts)
        card = {p: i for i, p in enumerate(self.pool.pairs)}
        self.cards = np.zeros((len(self.pair), len(card)))  # failing drives with the situation, by the pool's cards
        for i, (p, r) in enumerate(zip(self.pair, self.role)):
            if r:
                self.cards[i, card[names[p]]] = 1


class Parts:
    """Real features split into how often the pair fails, the pair, the pair's two roles and the rest, and new drives made from them."""

    def __init__(self, x: np.ndarray, d: Drives):
        self.d, pairs = d, len(d.names)
        known = np.column_stack([np.ones(len(x)), d.role - 0.5, d.often[d.pair]])
        slopes = np.linalg.lstsq(known, x, rcond=None)[0]
        self.often, self.by_role, rest = d.often @ slopes[2:], slopes[1], x - known @ slopes
        cell = d.pair * 2 + d.role
        size = np.bincount(cell, minlength=2 * pairs)
        mean = np.zeros((2 * pairs, x.shape[1]))
        np.add.at(mean, cell, rest)
        mean /= np.maximum(size, 1)[:, None]
        own_rest = rest - mean[cell]
        many = size[cell] >= 2
        self.rest = own_rest[many] * np.sqrt(size[cell][many] / (size[cell][many] - 1))[:, None]
        noise = self.rest.var(0).sum()
        both = (size[::2] > 0) & (size[1::2] > 0)
        gap = mean[1::2][both] - mean[::2][both]
        self.gap = self.shrunk(gap, noise * np.mean(1 / size[1::2][both] + 1 / size[::2][both]))
        pair_size = np.bincount(d.pair, minlength=pairs)
        pair_mean = np.zeros((pairs, x.shape[1]))
        np.add.at(pair_mean, d.pair, rest)
        self.of_pair = self.shrunk(pair_mean / pair_size[:, None], noise * np.mean(1 / pair_size))

    @staticmethod
    def shrunk(means: np.ndarray, noise: float) -> np.ndarray:
        """Centred, and scaled down by the part of their spread that the few drives behind each mean explain."""
        means = means - means.mean(0)
        return means * np.sqrt(max(0.0, 1 - noise / means.var(0, ddof=1).sum())) / np.sqrt(len(means) - 1)

    def drive_rest(self, rng) -> np.ndarray:
        return self.rest[rng.integers(len(self.rest), size=len(self.d.pair))]

    def made_up(self, times: np.ndarray, rng) -> np.ndarray:
        pairs = len(self.d.names)
        new_pair = rng.normal(size=(pairs, len(self.of_pair))) @ self.of_pair
        new_gap = rng.normal(size=(pairs, len(self.gap))) @ self.gap
        role = (self.d.role - 0.5)[:, None]
        return (self.often * times + new_pair)[self.d.pair] + role * (self.by_role + new_gap[self.d.pair]) + self.drive_rest(rng)


def from_parts(d: Drives, way: str):
    """L1 to L3: (pictures, motion) for one new list pair."""
    pictures, moves = components(scaled(d.pictures[d.failed])), scaled(d.moves[d.failed])
    pictures, moves = (x / np.sqrt(x.var(0).sum()) for x in (pictures, moves))
    parts = Parts(np.hstack([pictures, moves]), d)
    times = {"L1": (0, 0), "L2": (1, 1), "L3": (3, 1)}[way]
    times = np.concatenate([np.full(pictures.shape[1], float(times[0])), np.full(moves.shape[1], float(times[1]))])
    return lambda rng: np.split(parts.made_up(times, rng), [pictures.shape[1]], axis=1)


def from_the_road(d: Drives):
    """L4: every failing drive gets the real features of its pair's base twins, plus the rest of a random drive."""
    twins = [np.flatnonzero((d.pair_of_all == p) & ~d.unseen) for p in range(len(d.names))]
    twins = [t if len(t) else np.flatnonzero(~d.unseen) for t in twins]
    moves = scaled(d.moves)
    move_parts = Parts(moves[d.failed], d)

    def draw(rng):
        site = d.sites[str(rng.choice(sorted(d.sites)))]
        dims = rng.choice(site.shape[3], site.shape[3] // 2, replace=False)
        x = scaled(site[:, rng.integers(site.shape[1]), rng.integers(site.shape[2])][:, dims].astype(np.float32))
        seeds = [rng.choice(t, len(t)) for t in twins]
        road, road_moves = (np.array([y[s].mean(0) for s in seeds]) for y in (x, moves))
        pictures = road[d.pair] + Parts(x[d.failed], d).drive_rest(rng)
        return components(pictures), road_moves[d.pair] + move_parts.drive_rest(rng)
    return draw


def caption_like(x: np.ndarray, rng) -> list[np.ndarray]:
    """Six runs of k-means, each a (groups, drives) matrix, largest group first."""
    runs = []
    for k in GROUPS:
        label = KMeans(k, n_init=1, random_state=int(rng.integers(2 ** 31))).fit_predict(x)
        groups = np.array([label == g for g in np.unique(label)])
        runs.append(groups[np.argsort(-groups.sum(1), kind="stable")])
    return runs


def rival_like(x: np.ndarray) -> list[np.ndarray]:
    """One Ward tree, cut into more and more groups, until ten distinct groups are listed."""
    tree, listed, seen = linkage(scaled(x), "ward"), [], set()
    for k in CUTS:
        label = fcluster(tree, k, "maxclust")
        groups = [label == g for g in np.unique(label)]
        for group in sorted(groups, key=lambda g: -g.sum()):
            if group.tobytes() not in seen:
                seen.add(group.tobytes())
                listed.append(group)
        if len(listed) >= own.PLACES:
            break
    return [np.array(listed[:own.PLACES])]


def as_counts(runs: list, d: Drives) -> list:
    return [(groups.astype(float) @ d.cards, groups.sum(1).astype(float)) for groups in runs]


def together(groups: np.ndarray, pair: np.ndarray) -> tuple[float, float]:
    """How often two failing drives share their last listed group: two of one pair, and two of different pairs."""
    last = np.where(groups.any(0), len(groups) - 1 - np.argmax(groups[::-1], axis=0), -1)
    a, b = np.triu_indices(len(pair), 1)
    same, one_pair = (last[a] == last[b]) & (last[a] >= 0), pair[a] == pair[b]
    return float(same[one_pair].mean()), float(same[~one_pair].mean())


def h29_shape(pool: own.Pool, types: np.ndarray, rng) -> own.Pool:
    """16 failing pairs of 5 types, each type with at least 5 failing drives, exactly one pair stuck in the matched deal."""
    names = sorted(set(types) - {"F2D_Wall"})
    while True:
        picked = rng.choice(names, 5, replace=False)
        cards = np.flatnonzero(np.isin(types, picked))
        if len(cards) < 16:
            continue
        cut = copy.copy(pool)
        cut.units, cut.unit = list(picked), np.full(len(types), -1)
        cards = rng.choice(cards, 16, replace=False)
        cut.unit[cards] = [list(picked).index(t) for t in types[cards]]
        if all(pool.failing[cut.unit == u].sum() >= 5 for u in range(5)) and cut.structure("matched")["cannot_move"] == 1:
            return cut


def tally(shares: dict, leads: list[float]) -> dict:
    out = {"list_pairs": len(leads), "highest_lead": max(leads), "mean_lead": float(np.mean(leads)), "leads_at_or_above_h29": int(np.sum(np.array(leads) >= H29_LEAD))}
    return out | {"|".join(cell): {str(level): int(np.sum(np.array(found) <= level + own.TIE)) for level in LEVELS} for cell, found in shares.items()}


def job(way: str, shape: str) -> None:
    d = Drives("s27_31" if shape == "h29_shape" else shape, sites=way == "L4")
    pool, list_pairs = d.pool, LIST_PAIRS.get(way, (2000, 4000))[shape == "h29_shape"]
    type_of = {x["pair"]: x["types"][0] for x in pool.drives if x["unseen"]}
    types = np.array([type_of[p] for p in pool.pairs])
    draw = from_the_road(d) if way == "L4" else from_parts(d, way)
    kinds = KINDS[:2] if shape == "h29_shape" else KINDS
    shares, leads, dealt_means, close, cuts = defaultdict(list), [], [], [], []
    for i in range(list_pairs):
        rng = np.random.default_rng([56, 3, WAYS.index(way), SHAPES.index(shape), i])
        here = h29_shape(pool, types, rng) if shape == "h29_shape" else pool
        pictures, moves = draw(rng)
        runs, rival = caption_like(pictures, rng), rival_like(moves)
        dealt = np.vstack([here.unit] + [here.deal(kind, DEALS, rng) for kind in kinds])
        found = here.scores(dealt, {"caption-like": as_counts(runs, d), "rival-like": as_counts(rival, d)})
        for metric in METRICS:
            a, b = found[metric, "caption-like"], found[metric, "rival-like"]
            for part, score in zip(PARTS, (a - b, a, b)):
                for n, kind in enumerate(kinds):
                    shares[metric, part, kind].append(own.share(score[1 + n * DEALS:1 + (n + 1) * DEALS], score[0]))
        lead = found["rank_averaged", "caption-like"] - found["rank_averaged", "rival-like"]
        leads.append(float(lead[0]))
        dealt_means.append([float(lead[1 + n * DEALS:1 + (n + 1) * DEALS].mean()) for n in range(len(kinds))])
        close.append(together(runs[0], d.pair) + together(rival[0], d.pair))
        if shape == "h29_shape":
            cuts.append([here.structure("matched")[k] for k in ("distinct", "real_units_back", "stay_on_average")])
    out = {"way": way, "shape": shape, **tally(shares, leads), "mean_dealt_lead": dict(zip(kinds, np.mean(dealt_means, axis=0).tolist())),
           "together": dict(zip(("caption-like, one pair", "caption-like, two pairs", "rival-like, one pair", "rival-like, two pairs"), np.mean(close, axis=0).tolist()))}
    if cuts:
        out["cuts"] = {name: np.percentile(column, [5, 25, 50, 75, 95]).tolist() for name, column in zip(("distinct", "real_units_back", "stay_on_average"), np.array(cuts).T)}
    OUT.mkdir(exist_ok=True)
    (OUT / f"{way}-{shape}.json").write_text(json.dumps(out, indent=1) + "\n")


def c3(list_pairs: int = 4000) -> None:
    """D63's own C3 on seeds 27 to 31, by its own code and new random numbers, as it is and with no failing base twin in the lists."""
    from check_deals import run as d63
    pool, out = d63.d62.Pool("s27_31"), {}
    bare = d63.views.Model("no failing twins", [{**r, "failed": r["failed"] and r["role"] == "pilot_slice"} for r in pool.model.routes])
    for name, model in (("as it is", pool.model), ("no failing base twins", bare)):
        found = d63.made_up_lists(model, d63.Table(model, pool.runs, pool.units["primary"]), 560, list_pairs)
        out[name] = {m: {"tries": v["tries"], "main": v["at_or_below"], "matched": v["matched"]["at_or_below"]} for m, v in found.items()}
    OUT.mkdir(exist_ok=True)
    (OUT / "c3.json").write_text(json.dumps(out, indent=1) + "\n")


def rate(count: int, tries: int) -> str:
    low, high = binomtest(count, tries).proportion_ci(0.95, method="exact")
    word = "too many" if count / tries > 0.06 else "too few" if count / tries < 0.04 else "about right"
    return f"{count / tries:.4f} [{low:.4f}, {high:.4f}] {word}"


def total(found: list[dict], cell: str, level: float = 0.05) -> tuple[int, int]:
    return sum(f[cell][str(level)] for f in found), sum(f["list_pairs"] for f in found)


def show() -> None:
    by = {(f["way"], f["shape"]): f for f in map(json.loads, (p.read_text() for p in sorted(OUT.glob("L*.json"))))}
    print("1. Rate of shares of 0.05 or less for the lead, locked score. Primary: the matched deal")
    for way in WAYS:
        for name, shapes in (("four stored pools", SHAPES[:4]), ("pools of H29's shape", SHAPES[4:])):
            found = [by[way, s] for s in shapes if (way, s) in by]
            print(f"  {way}, {name}, {sum(f['list_pairs'] for f in found)} list pairs: matched {rate(*total(found, 'rank_averaged|lead|matched'))}; "
                  f"main {rate(*total(found, 'rank_averaged|lead|main'))}")
            low = {kind: [total(found, f"rank_averaged|lead|{kind}", level) for level in LEVELS[1:]] for kind in KINDS[:2]}
            print("      0.01 or less, 0.001 or less: " + "; ".join(f"{kind} {a[0] / a[1]:.4f}, {b[0] / b[1]:.4f}" for kind, (a, b) in low.items())
                  + f"; leads of +{H29_LEAD} or more: {sum(f['leads_at_or_above_h29'] for f in found)}, highest {max(f['highest_lead'] for f in found):+.3f}")
    print("2. By pool: the same rate. Lead: main, matched, twins; caption-like alone: main, matched; rival-like alone: main, matched; top-10 lead: main, matched, twins")
    for (way, shape), f in by.items():
        def r(cell):
            return f"{f[cell]['0.05'] / f['list_pairs']:.3f}" if cell in f else "  -  "
        print(f"  {way} {shape:10s}" + " | ".join(" ".join(r(f"{m}|{part}|{k}") for k in kinds) for m, part, kinds in (
            ("rank_averaged", "lead", KINDS), ("rank_averaged", "caption-like", KINDS[:2]), ("rank_averaged", "rival-like", KINDS[:2]), ("top10", "lead", KINDS))))
    print("3. Mean lead on the real units and on dealt ones, and how often two failing drives share a group (one pair, two pairs)")
    for (way, shape), f in by.items():
        print(f"  {way} {shape:10s}{f['mean_lead']:+.4f} | " + ", ".join(f"{k} {v:+.4f}" for k, v in f["mean_dealt_lead"].items()) + " | " + ", ".join(f"{k} {v:.2f}" for k, v in f["together"].items()))
    for key in SHAPES[:4]:
        d = Drives(key, sites=False)
        ids = [x["id"] for x in d.pool.drives if x["failed"]]
        rows = {row: own.read_runs(path) for row, path in (("captions", own.RESULTS / f"h28/axes-{own.POOLS[key][2]}.json"), ("B3-behaviour", own.POOLS[key][1] / "b3_behaviour.json")) if path.exists()}
        real = {row: np.mean([together(np.array([[i in set(g) for i in ids] for g in run[:own.PLACES]]), d.pair) for run in runs], axis=0) for row, runs in rows.items()}
        print(f"  stored lists, {key}: " + "; ".join(f"{row} {v[0]:.2f}, {v[1]:.2f}" for row, v in real.items()))
    print("4. The matched deal on pools of H29's shape: 5th, 25th, 50th, 75th and 95th percentile")
    for name, values in by["L1", "h29_shape"]["cuts"].items():
        print(f"  {name}: " + ", ".join(f"{v:.2g}" for v in values))
    print("5. D63's own C3 on seeds 27 to 31, new random numbers")
    for name, found in json.loads((OUT / "c3.json").read_text()).items():
        for metric, v in found.items():
            print(f"  {name}, {metric}: main {rate(v['main'], v['tries'])}; matched {rate(v['matched'], v['tries'])}")


if __name__ == "__main__":
    {"show": show, "c3": c3}[sys.argv[1]]() if sys.argv[1] in ("show", "c3") else job(*sys.argv[1:])
