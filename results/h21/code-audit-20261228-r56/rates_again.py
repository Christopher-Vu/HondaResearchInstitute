"""Second reader of code audit r56: its calibration rates again, written from calibration-plan.md. Own loader, features, lists, deals, scores and random streams.

    export OMP_NUM_THREADS=2; A=results/h21/code-audit-20261228-r56; P=/opt/miniconda3/bin/python
    $P $A/rates_again.py L3:h29:8000:seed2 L1:s27_31:2000    # jobs, WAY:POOL:LIST PAIRS[:bare][:seedN]; each adds a line to rates-again.jsonl
    PYTHONPATH=src $P $A/rates_again.py c3                   # D63's C3 on seeds 27 to 31 with another random stream
    $P $A/rates_again.py show > $A/rates-again.txt           # gate and part 2 are computed here, a few minutes

L1 to L4 are the plan's. L3a is L3 with one count only, the failing drives with the situation, so the lists do not follow failing base twins.
`bare` takes the base twins out of the groups. H29's private drives are not read.
"""
import json
import sys
from pathlib import Path

import numpy as np
from scipy.cluster.hierarchy import cut_tree, linkage
from scipy.cluster.vq import kmeans2
from scipy.stats import binomtest

HERE = Path(__file__).resolve().parent
RESULTS = HERE.parents[1]
FRESH, LINES = RESULTS / "savio/f2d-h27", HERE / "rates-again.jsonl"
DRIVES = {"s27_28": RESULTS / "h27", "s27_29": FRESH / "res3", "s30_31": FRESH / "res-s30-31", "s27_31": FRESH / "res-s27-31all"}
AXES = {"s27_28": (RESULTS / "h27/axes", None), "s27_29": (RESULTS / "h27/axes3", "s27-29"), "s30_31": (FRESH / "axes-s30-31", "s30-31"), "s27_31": (FRESH / "axes-s27-31all", "s27-31")}
WAYS, TIMES = ("L1", "L2", "L3", "L4"), {"L1": (0, 0), "L2": (1, 1), "L3": (3, 1)}
DEALS, LEVELS, TIE, SEED, H29_LEAD = 1999, (0.05, 0.01, 0.001), 1e-12, 20261228, 0.0927


def scaled(x):
    spread = x.std(0)
    return (x - x.mean(0)) / np.where(spread > 0, spread, 1)


def components(x, k=32):
    x = x - x.mean(0)
    size, side = np.linalg.eigh(x @ x.T)
    return side[:, ::-1][:, :k] * np.sqrt(np.maximum(size[::-1][:k], 0))


def read_rows(key):
    records = map(json.loads, (DRIVES[key] / "routes.jsonl").read_text().splitlines())
    passed = {r["id"]: r["success"] for r in records if r.get("success") is not None}
    rows = []
    for entry in json.loads((DRIVES[key] / "manifest.json").read_text()):
        if entry["id"] in passed:
            unseen = entry["role"] == "pilot_slice"
            (kind,) = entry["practice_gaps"] if unseen else entry["neighbourhood_of"]
            rows.append({"id": entry["id"], "pair": entry["pair"].split("-s")[0], "unseen": unseen, "failed": not passed[entry["id"]], "kind": kind})
    return rows


def admitted(rows):
    units = []
    for kind in sorted({r["kind"] for r in rows} - {"F2D_Wall"}):
        with_it, twins = ([r["failed"] for r in rows if r["kind"] == kind and r["unseen"] == side] for side in (True, False))
        if sum(with_it) >= 5 and twins and np.mean(with_it) >= 1.5 * np.mean(twins) - TIE:
            units.append(kind)
    return units


def speeds(speed, step, record):
    logged = np.isfinite(speed)
    v, at = speed[logged], step[logged]
    before = v if record["failure_step"] is None else v[at < record["failure_step"]]
    last = before[-6:] if len(before) else v[:1]
    return [last.mean(), last.min(), last.max(), last[-1], last[-1] - last[0], v.mean(), v.max(), (v < 0.5).mean(), np.log(record["n_steps"])]


class Pool:
    """Failing drives (`pair`, `unseen`), and per pair its failing drives with the situation (`n`), its failing base twins (`twins`), type and unit."""

    def __init__(self, key, sites=False):
        self.rows = read_rows(key)
        failing = [r for r in self.rows if r["failed"]]
        self.ids, self.names = [r["id"] for r in failing], sorted({r["pair"] for r in failing})
        self.place = {name: i for i, name in enumerate(self.names)}
        self.pair, self.unseen = np.array([self.place[r["pair"]] for r in failing]), np.array([r["unseen"] for r in failing])
        self.n, self.twins = (np.bincount(self.pair[side], minlength=len(self.names)) for side in (self.unseen, ~self.unseen))
        kind, units = {r["pair"]: r["kind"] for r in self.rows if r["unseen"]}, admitted(self.rows)
        self.kinds = np.array([kind[name] for name in self.names])
        self.unit = np.array([units.index(k) if k in units and n else -1 for k, n in zip(self.kinds, self.n)])
        self.failed = np.array([r["failed"] for r in self.rows])
        self.read_features(sites)

    def read_features(self, sites):
        want, moves, logs = {r["id"]: i for i, r in enumerate(self.rows)}, {}, {}
        self.pictures, self.sites = np.full((len(self.rows), 896), np.nan, np.float32), {}
        for folder in ("pooled3", "pooled-s30-31"):
            with np.load(FRESH / folder / "cache.npz") as cache:
                mine = [i for i, name in enumerate(cache["route_id"]) if name in want]
                if not mine:
                    continue
                to = [want[cache["route_id"][i]] for i in mine]
                bridge = cache["vision_bridge"][mine]
                self.pictures[to] = bridge[:, 1]
                if sites:
                    for name, block in (("v", bridge[:, :, None]), ("d", cache["driving_queries"][mine]), ("a", cache["all_tokens"][mine])):
                        self.sites.setdefault(name, np.zeros((len(self.rows), *block.shape[1:]), np.float16))[to] = block
                for i, v, step, record in zip(to, cache["ego_speed"][mine], cache["step"][mine], map(json.loads, cache["meta"][mine])):
                    assert record["success"] != self.failed[i]
                    moves[i], logs[i] = speeds(v, step, record), record["infractions"]
        assert not np.isnan(self.pictures).any()
        kinds = sorted({k for log in logs.values() for k in log})
        self.moves = np.array([moves[i] + [float(logs[i].get(k) or 0) for k in kinds] for i in range(len(self.rows))])


def shrunk(means, noise):
    means = means - means.mean(0)
    return means * np.sqrt(max(0, 1 - noise / ((means ** 2).sum() / (len(means) - 1))))


def split(x, pool, often):
    """Real features as a part for the role, for how often the pair fails, for the pair, for its two roles, and the rest."""
    pairs, role = len(pool.names), np.where(pool.unseen, 0.5, -0.5)
    known = np.column_stack([np.ones(len(x)), role, often[pool.pair]])
    slopes = np.linalg.lstsq(known, x, rcond=None)[0]
    left, cell = x - known @ slopes, 2 * pool.pair + pool.unseen

    def mean_of(label, many):
        size = np.bincount(label, minlength=many)
        return np.stack([np.bincount(label, column, many) for column in left.T], 1) / np.maximum(size, 1)[:, None], size
    (cells, size), (pair_means, pair_size) = mean_of(cell, 2 * pairs), mean_of(pool.pair, pairs)
    several, both = size[cell] > 1, (size[::2] > 0) & (size[1::2] > 0)
    rest = (left - cells[cell])[several] * np.sqrt(size[cell][several] / (size[cell][several] - 1))[:, None]
    noise = rest.var(0).sum()
    return {"role": slopes[1], "often": often @ slopes[2:], "pair": shrunk(pair_means, noise * np.mean(1 / pair_size)), "rest": rest,
            "gap": shrunk(cells[1::2][both] - cells[::2][both], noise * np.mean(1 / size[1::2][both] + 1 / size[::2][both]))}


def some_rest(parts, pool, rng):
    return parts["rest"][rng.integers(len(parts["rest"]), size=len(pool.pair))]


def new_routes(pool, way):
    """L1 to L3: a function that draws (pictures, motion) for the failing drives."""
    counts = np.stack([pool.n, pool.twins], 1)[:, :1 if way.endswith("a") else 2].astype(float)
    blocks = [x / np.sqrt(x.var(0).sum()) for x in (components(scaled(pool.pictures[pool.failed])), scaled(pool.moves[pool.failed]))]
    parts, pairs = split(np.hstack(blocks), pool, scaled(counts)), len(pool.names)
    times = np.concatenate([np.full(x.shape[1], t) for x, t in zip(blocks, TIMES[way[:2]])])
    role, gaps = np.where(pool.unseen, 0.5, -0.5)[:, None], len(parts["gap"])

    def draw(rng):
        new_pair = rng.standard_normal((pairs, pairs)) @ parts["pair"] / np.sqrt(pairs - 1)
        new_gap = rng.standard_normal((pairs, gaps)) @ parts["gap"] / np.sqrt(gaps - 1)
        x = (parts["often"] * times + new_pair)[pool.pair] + role * (parts["role"] + new_gap[pool.pair]) + some_rest(parts, pool, rng)
        return x[:, :blocks[0].shape[1]], x[:, blocks[0].shape[1]:]
    return draw


def real_roads(pool):
    """L4: the features of the pair's base twins, plus the rest of a random drive."""
    is_twin = np.array([not r["unseen"] for r in pool.rows])
    twins = [np.array([i for i, r in enumerate(pool.rows) if r["pair"] == name and not r["unseen"]], int) for name in pool.names]
    twins = [t if len(t) else np.flatnonzero(is_twin) for t in twins]
    often, moves = scaled(np.stack([pool.n, pool.twins], 1).astype(float)), scaled(pool.moves)
    move_parts = split(moves[pool.failed], pool, often)

    def draw(rng):
        site, dims = pool.sites["vda"[rng.integers(3)]], rng.permutation(896)[:448]
        x = scaled(site[:, rng.integers(3), rng.integers(site.shape[2])][:, dims].astype(np.float32))
        seeds = [rng.choice(t, len(t)) for t in twins]
        road, road_moves = (np.array([y[s].mean(0) for s in seeds])[pool.pair] for y in (x, moves))
        return components(road + some_rest(split(x[pool.failed], pool, often), pool, rng)), road_moves + some_rest(move_parts, pool, rng)
    return draw


def largest_first(label):
    return sorted((label == g for g in np.unique(label)), key=lambda group: -group.sum())


def caption_like(x, rng):
    return [np.array(largest_first(kmeans2(x, k, iter=50, minit="++", seed=rng)[1])) for k in (8, 9, 10, 8, 9, 10)]


def rival_like(x):
    listed = {}
    for label in cut_tree(linkage(scaled(x), "ward"), n_clusters=[2, 3, *range(5, 40)]).T:
        for group in largest_first(label):
            listed.setdefault(group.tobytes(), group)
        if len(listed) >= 10:
            break
    return [np.array(list(listed.values())[:10])]


def as_counts(runs, pool, bare):
    """Each run as (failing drives of each pair in each group, size of each group)."""
    card = np.eye(len(pool.names))[pool.pair] * pool.unseen[:, None]
    counts = [(groups.astype(float) @ card, groups.sum(1).astype(float)) for groups in runs]
    return [(shared, shared.sum(1)) for shared, _ in counts] if bare else counts


def h29_shape(pool, rng):
    """5 types and 16 of their failing pairs, at least 5 failing drives a type, exactly one pair that the matched deal cannot move."""
    kinds = sorted(set(pool.kinds[pool.n > 0]) - {"F2D_Wall"})
    while True:
        picked = list(rng.choice(kinds, 5, replace=False))
        cards = np.flatnonzero(np.isin(pool.kinds, picked) & (pool.n > 0))
        if len(cards) < 16:
            continue
        cards, unit = rng.choice(cards, 16, replace=False), np.full(len(pool.names), -1)
        unit[cards] = [picked.index(k) for k in pool.kinds[cards]]
        alike = [unit[cards][pool.n[cards] == n] for n in np.unique(pool.n[cards])]
        if min(pool.n[unit == u].sum() for u in range(5)) >= 5 and sum(len(units) for units in alike if len(set(units)) == 1) == 1:
            return unit


def classes(pool, unit):
    return {kind: np.where(unit >= 0, label, -1) for kind, label in (("main", 0), ("matched", pool.n), ("twins", 100 * pool.n + pool.twins))}


def deal(unit, label, rng, tries=DEALS):
    dealt = np.repeat(unit[None], tries, 0)
    for c in np.unique(label[label >= 0]):
        cards = np.flatnonzero(label == c)
        dealt[:, cards] = rng.permuted(dealt[:, cards], axis=1)
    return dealt


def score(dealt, n, runs):
    cards = np.stack([dealt == u for u in range(dealt.max() + 1)], 1).astype(float)
    in_unit, found = cards @ n, []
    for shared, size in runs:
        both = cards @ shared.T
        best = np.maximum.accumulate(both / (size + in_unit[..., None] - both), 2)
        found.append(((best.sum(2) + (10 - len(size)) * best[..., -1]) / 10).mean(1))
    return np.median(found, 0)


def lead(dealt, pool, a, b):
    return score(dealt, pool.n.astype(float), a) - score(dealt, pool.n.astype(float), b)


def share(leads):
    return (int((leads[1:] >= leads[0] - TIE).sum()) + 1) / len(leads)


def job(spec):
    way, shape, list_pairs, *more = spec.split(":")
    bare, seed = "bare" in more, next((int(m[4:]) for m in more if m.startswith("seed")), SEED)
    pool = Pool("s27_31" if shape == "h29" else shape, sites=way == "L4")
    draw = real_roads(pool) if way == "L4" else new_routes(pool, way)
    shares, leads = {"main": [], "matched": [], "twins": []}, []
    for i in range(int(list_pairs)):
        rng = np.random.default_rng([seed, 7919, WAYS.index(way[:2]), len(way), int(bare), i])
        unit = h29_shape(pool, rng) if shape == "h29" else pool.unit
        pictures, moves = draw(rng)
        a, b = as_counts(caption_like(pictures, rng), pool, bare), as_counts(rival_like(moves), pool, bare)
        for kind, label in classes(pool, unit).items():
            found = lead(np.vstack([unit[None], deal(unit, label, rng)]), pool, a, b)
            shares[kind].append(share(found))
        leads.append(found[0])
    out = {"way": way, "shape": shape, "bare": bare, "seed": seed, "pairs": int(list_pairs), "highest": max(leads), "h29": int(np.sum(np.array(leads) >= H29_LEAD))}
    with LINES.open("a") as lines:
        lines.write(json.dumps(out | {kind: [int(np.sum(np.array(s) <= level + TIE)) for level in LEVELS] for kind, s in shares.items()}) + "\n")


def stored_runs(path):
    data = json.loads(path.read_text())
    return [[a["rollouts"] for a in data["axes"]]] if "axes" in data else [run["axes"] for run in next(iter(data.values()))]


def stored(pool, path):
    scored, at = {r["id"] for r in pool.rows}, {name: pool.pair[i] for i, name in enumerate(pool.ids) if pool.unseen[i]}
    runs = [list(dict.fromkeys(frozenset(g) & scored for g in run))[:10] for run in stored_runs(path)]
    return [(np.array([np.bincount([at[d] for d in g if d in at], minlength=len(pool.names)) for g in run], float), np.array([len(g) for g in run], float)) for run in runs]


def big_shares():
    print("1. Captions over B3-behaviour on the stored lists, 400,000 deals of each kind")
    for key in ("s27_29", "s30_31", "s27_31"):
        pool, (folder, captions) = Pool(key), AXES[key]
        a, b = stored(pool, RESULTS / f"h28/axes-{captions}.json"), stored(pool, folder / "b3_behaviour.json")
        real, text = lead(pool.unit[None], pool, a, b)[0], []
        for k, kind in enumerate(("matched", "main")):
            reached = [(lead(deal(pool.unit, classes(pool, pool.unit)[kind], np.random.default_rng([31, k, i]), 20_000), pool, a, b) >= real - TIE).sum() for i in range(20)]
            text.append(f"{kind} {sum(reached) / 400_000:.4f}")
        print(f"  {key}: lead {real:+.4f}, " + ", ".join(text))


def explained(label, y):
    """Omega squared: the part of the spread of y between groups, corrected for luck."""
    label, y = label[label >= 0], y[label >= 0].astype(float)
    groups = [y[label == g] for g in np.unique(label)]
    total, between = ((y - y.mean()) ** 2).sum(), sum(len(g) * (g.mean() - y.mean()) ** 2 for g in groups)
    within = (total - between) / (len(y) - len(groups))
    return (between - (len(groups) - 1) * within) / (total + within)


def follows(runs, pool):
    last = [np.where(g.any(0), len(g) - 1 - np.argmax(g[::-1], 0), -1) for g in runs]
    return "{:.2f} {:.2f}".format(*(np.mean([explained(label, count[pool.pair]) for label in last]) for count in (pool.n, pool.twins)))


def realism():
    print("2. How much of the spread in how often a drive's pair fails lies between the groups: with the situation, base twins")
    for key in ("s27_29", "s30_31", "s27_31"):
        pool, (folder, captions) = Pool(key), AXES[key]
        paths = {"captions": RESULTS / f"h28/axes-{captions}.json", "second captions": RESULTS / f"h28/round2/axes-{captions}.json", "B3-behaviour": folder / "b3_behaviour.json"}
        text = [f"{row} {follows([np.array([[i in set(g) for i in pool.ids] for g in run[:10]]) for run in stored_runs(path)], pool)}" for row, path in paths.items()]
        for way in WAYS[:3]:
            draw = new_routes(pool, way)
            first = [caption_like(draw(rng)[0], rng)[0] for rng in (np.random.default_rng([4, i]) for i in range(60))]
            text.append(f"{way} caption-like {follows(first, pool)}")
        print(f"  {key}: " + ", ".join(text))


def rate(count, tries):
    low, high = binomtest(int(count), int(tries)).proportion_ci(0.95, method="exact")
    return f"{count / tries:.4f} [{low:.4f}, {high:.4f}]"


def c3():
    from check_deals import run as d63
    pool = d63.d62.Pool("s27_31")
    bare = d63.views.Model("no failing twins", [{**r, "failed": r["failed"] and r["role"] == "pilot_slice"} for r in pool.model.routes])
    for name, model in (("as it is", pool.model), ("no failing base twins", bare)):
        found = d63.made_up_lists(model, d63.Table(model, pool.runs, pool.units["primary"]), 9156, 4000)["top10"]["matched"]
        with LINES.open("a") as lines:
            lines.write(json.dumps({"c3_top10_matched": name, "tries": found["tries"], "at_or_below": found["at_or_below"]}) + "\n")


def show():
    big_shares()
    realism()
    found, by = [json.loads(line) for line in LINES.read_text().splitlines()], {}
    for f in found:
        if "way" in f:
            shape = "H29's shape" if f["shape"] == "h29" else "stored pools"
            by.setdefault((f["way"], shape, "base twins taken out of the groups" if f["bare"] else ""), []).append(f)
    print("3. Matched shares of the lead, locked score: 0.05 or less; 0.01; 0.001; the main deal's 0.05; leads of +0.0927 or more, highest")
    for (way, shape, bare), jobs in sorted(by.items()):
        tries = sum(f["pairs"] for f in jobs)
        cells = [rate(sum(f["matched"][k] for f in jobs), tries) for k in range(3)] + [rate(sum(f["main"][0] for f in jobs), tries)]
        print(f"  {way}, {shape}{', ' + bare if bare else ''}, {tries}: " + "; ".join(cells) + f"; {sum(f['h29'] for f in jobs)}, {max(f['highest'] for f in jobs):+.3f}")
    print("4. By stored pool, 0.05 or less: matched, main, matched on base twins too")
    for f in sorted((f for f in found if f.get("shape", "h29") != "h29"), key=lambda f: (f["way"], f["shape"])):
        print(f"  {f['way']} {f['shape']}: " + " ".join(f"{f[kind][0] / f['pairs']:.3f}" for kind in ("matched", "main", "twins")))
    print("5. D63's own C3 on seeds 27 to 31, top-10, matched deal, a third random stream")
    for f in found:
        if "c3_top10_matched" in f:
            print(f"  {f['c3_top10_matched']}: {rate(f['at_or_below'], f['tries'])}")


if __name__ == "__main__":
    for argument in sys.argv[1:]:
        {"show": show, "c3": c3}.get(argument, lambda: job(argument))()
