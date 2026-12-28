"""Code audit r57, part 2: can text length, failure counts, seeds, near-identical descriptions or the road make the rest follow the types?

    export OMP_NUM_THREADS=2 PYTHONPATH=src; A=results/h21/code-audit-20261228-r57
    /opt/miniconda3/bin/python $A/trivial.py first  > $A/trivial-first.txt    # about 3 minutes
    /opt/miniconda3/bin/python $A/trivial.py second > $A/trivial-second.txt
    for w in first second; do /opt/miniconda3/bin/python $A/trivial.py unnamed $w; done > $A/trivial-unnamed.txt
"""
import json
import sys
import xml.etree.ElementTree as ElementTree
from collections import Counter

import numpy as np
from sklearn.cluster import KMeans

import base
from base import d64

DEALS, DRAWS, NEAR = 10_000, 300, 300.0  # metres
SEED_SETS = {"0 to 5": d64.SEEDS, "6 to 11": d64.OTHER_SEEDS}


class Roads:
    """What the public route files say about each pair: the scenario that each of its two routes names, and its points on the map."""

    def __init__(self, pairs: list[str]):
        folder = base.REPO / "configs/rollout"
        manifest = json.loads((folder / "f2d-h27-s27.manifest.json").read_text())
        routes = {r.get("id"): r for r in ElementTree.parse(folder / "f2d-h27-s27.xml").getroot()}
        self.town, self.weather, by_pair = Counter(), Counter(), {}
        for entry in manifest:
            route, role = routes[entry["id"]], "object" if entry["role"] == "pilot_slice" else "twin"
            points = [(float(p.get("x")), float(p.get("y"))) for p in [*route.find("waypoints"), *route.iter("trigger_point")]]
            by_pair.setdefault(entry["pair"], {})[role] = (entry["scenario"], points)
            self.town[entry["town"]] += 1
            self.weather[str([sorted(w.attrib.items()) for w in route.find("weathers")])] += 1
        self.object = [by_pair[p]["object"][0] for p in pairs]
        self.twin = [by_pair[p]["twin"][0] for p in pairs]
        points = [np.array(by_pair[p]["twin"][1]) for p in pairs]
        self.middle = np.array([p.mean(axis=0) for p in points])
        self.apart = np.array([[np.sqrt(((a[:, None] - b) ** 2).sum(axis=2)).min() for b in points] for a in points])
        same = lambda names: np.array([[a is not None and a == b for b in names] for a in names])
        self.shared = {"scenario of the twin": same(self.twin), "scenario of the route with the object": same(self.object), f"a place within {NEAR:.0f} m": self.apart < NEAR}
        self.any = np.any(list(self.shared.values()), axis=0)


def ranked(label: np.ndarray) -> np.ndarray:
    """Group numbers by size, largest first."""
    names, first, sizes = np.unique(label, return_index=True, return_counts=True)
    place = {name: n for n, name in enumerate(names[np.lexsort((first, -sizes))])}
    return np.array([place[x] for x in label])


def from_numbers(x: np.ndarray) -> list[np.ndarray]:
    x = np.asarray(x, float).reshape(len(x), -1)
    if len(np.unique(x, axis=0)) <= d64.GROUPS:
        return base.one_hot([ranked(np.unique(x, axis=0, return_inverse=True)[1].ravel())])
    return base.one_hot([ranked(KMeans(d64.GROUPS, n_init=10, random_state=seed).fit_predict(x)) for seed in d64.SEEDS])


def from_names(names: list) -> list[np.ndarray]:
    return [groups[:d64.GROUPS] for groups in base.one_hot([ranked(np.array([str(n) for n in names]))])]


def line(name: str, cell: dict, more: str = "") -> str:
    return f"  {name:58s} score {cell['score']:.3f}, margin {cell['margin']:+.3f}, share {cell['share']:.4f}{more}"


def fixed_by_the_deal(src, count, dealt) -> None:
    print("What the matched deal holds fixed, on 2,000 of D64's own deals")
    labels, units, dealt = src.table.labels, len(src.units), dealt[:2000]
    of_unit = lambda x: np.array([[row[lab == u].sum() for u in range(units)] for lab, row in ((lab, x) for lab in dealt)])
    twins = np.array([np.sum((src.pair == p) & ~src.unseen) for p in range(len(labels))])
    length = np.array([np.mean([len(src.texts[d64.FULL][i]) for i in np.flatnonzero((src.pair == p) & src.unseen)]) for p in range(len(labels))])
    inside = labels >= 0
    for name, x in (("pairs in each unit", np.ones(len(labels))), ("failing drives with the object in each unit", count), ("failing base twins in each unit", twins), ("words per description, summed over the pairs", length)):
        same = np.mean(np.all(np.abs(of_unit(x) - np.array([x[labels == u].sum() for u in range(units)])) < 1e-9, axis=1))
        print(f"  {name}: equal to the real units in {same:.3f} of the deals")
    print(f"  the pairs in the units are always the same ones: {bool(np.all((dealt >= 0) == inside))}; all seeds of a pair move together: by construction, a pair is one card")
    print(f"  pairs that can change their unit: {base.can_move(labels, count)} of {inside.sum()}; on average {np.mean(dealt[:, inside] == labels[inside]):.2f} of the pairs keep it")


def main(which: str) -> None:
    src = base.source("s27_31", which)
    labels, units, table = src.table.labels, len(src.units), base.small_pair_table(src)
    count, inside, pairs = table.sum(axis=0).astype(int), labels >= 0, len(labels)
    dealt, rows = src.deals, np.arange(len(src.pair))
    rest = {name: base.Counts(table, base.one_hot(d64.ranked_groups(src.weights[d64.REST], seeds))) for name, seeds in SEED_SETS.items()}
    print(f"Measured. H28, seeds 27 to 31, {which} descriptions. Locked score, matched deal, {len(dealt):,} deals.\n")
    fixed_by_the_deal(src, count, dealt)

    by_id = {r["id"]: r for r in src.model.routes}
    keys = [d64.views.pair_key(by_id[route]) for route in src.routes]
    every = sorted(set(keys))
    of_text = np.array([every.index(k) for k in keys])  # also for the twins of pairs without a failing drive with the object
    roads = Roads(every)
    card_road = np.array([every.index(p) for p in src.table.pairs])
    print(f"\nThe road files: towns {len(roads.town)}, weathers {len(roads.weather)} (the commonest in {max(roads.weather.values())} of 200 routes). So the town and the weather cannot make a link")
    couples = [(a, b) for a in np.flatnonzero(inside) for b in np.flatnonzero(inside) if a < b]
    alike = np.array([labels[a] == labels[b] for a, b in couples])
    for name, shared in roads.shared.items():
        got = np.array([shared[card_road[a], card_road[b]] for a, b in couples])
        print(f"  two pairs share {name}: {got[alike].mean():.0%} of couples in one unit, {got[~alike].mean():.0%} of couples in two")

    full_words, rest_words = (np.array([len(t) for t in src.texts[name]], float) for name in (d64.FULL, d64.REST))
    of_pair = lambda x: np.array([x[(src.pair == p) & src.unseen].mean() for p in range(pairs)])
    twins = np.array([np.sum((of_text == card_road[p]) & ~src.unseen) for p in range(pairs)], float)
    seeds = np.array([by_id[route]["seed"] % 1000 if isinstance(by_id[route].get("seed"), int) else int(route[:2]) for route in src.routes], float)
    text_twins = np.array([np.sum((of_text == t) & ~src.unseen) for t in of_text], float)
    text_count = np.array([np.sum((of_text == t) & src.unseen) for t in of_text], float)
    place = roads.middle[of_text]

    print("\nA list from the trivial thing alone, beside the rest")
    for name, cell in rest.items():
        print(line(f"the rest, K-means seeds {name}", base.read(cell, labels, dealt, units)))
    lists = {"words in the full text": from_numbers(full_words), "words in the rest": from_numbers(rest_words), "failing drives with the object of the pair": from_numbers(text_count),
             "failing base twins of the pair": from_numbers(text_twins), "seed of the drive": from_numbers(seeds), "both failure counts": from_numbers(np.column_stack([text_count, text_twins])),
             "scenario of the twin": from_names([roads.twin[t] for t in of_text]), "place on the map": from_numbers(place)}
    for name, runs in lists.items():
        print(line(name, base.read(base.Counts(table, runs), labels, dealt, units), f", {len(runs[0])} groups"))

    print("\nThe rest under a stricter deal: pairs trade places only if they also agree in this thing")
    halves = lambda x: (x > np.median(x[inside])).astype(int)
    code = lambda names: np.array([sorted(set(map(str, names))).index(str(n)) for n in names])
    classes = {"nothing more (D64's deal)": 0 * count, "words in the full text": halves(of_pair(full_words)), "words in the rest": halves(of_pair(rest_words)),
               "failing base twins, in two halves": halves(twins), "failing base twins, the exact number": twins.astype(int), "mean failing seed": halves(of_pair(seeds)),
               "words, twins and seed, each in halves": halves(of_pair(rest_words)) * 4 + halves(twins) * 2 + halves(of_pair(seeds)),
               "scenario of the twin": code([roads.twin[c] for c in card_road]), "place, in quarters": halves(roads.middle[card_road, 0]) * 2 + halves(roads.middle[card_road, 1])}
    for n, (name, more) in enumerate(classes.items()):
        both = count * 1000 + more
        moves = base.can_move(labels, both)
        if moves < 10:
            print(f"  {name}: only {moves} pairs can change their unit, not read")
            continue
        strict = base.deal(labels, both, DEALS, base.rng(2, 0, n))
        for seed_name, cell in rest.items():
            print(line(f"{name}, seeds {seed_name}", base.read(cell, labels, strict, units), f", {moves} pairs can move"))
    scenario = code([roads.twin[c] for c in card_road])
    print("  added after the first output: other lists under the deal that holds the twin's scenario fixed, with and without the number of failures")
    others = {f"{name}, seeds {seed_name}": base.Counts(table, base.one_hot(d64.ranked_groups(src.weights[name], seeds)))
              for name in (d64.FULL, d64.OBJECT, d64.REST) for seed_name, seeds in SEED_SETS.items()}
    others |= {"caption row": base.Counts(table, [g[:, src.place] for g in src.table.lists[d64.CAPTION]]), "B3-behaviour": base.Counts(table, [g[:, src.place] for g in src.table.lists[d64.RIVAL]])}
    for n, (how, both) in enumerate({"scenario and number": count * 1000 + scenario, "scenario only": scenario}.items()):
        strict = base.deal(labels, both, DEALS, base.rng(2, 1, n))
        for name, cell in others.items():
            print(line(f"{how}: {name}", base.read(cell, labels, strict, units), f", {base.can_move(labels, both)} pairs can move"))

    print(f"\nOne text per route: {DRAWS} draws of one failing drive for each route. Every pair then has one drive, and all pairs in the units trade places")
    for name in (d64.FULL, d64.REST):
        cells, sizes = [], []
        for i in range(DRAWS):
            random = base.rng(2, 2, i)
            picked = np.sort([random.choice(np.flatnonzero((of_text == t) & (src.unseen == role))) for t in range(len(every)) for role in (True, False) if np.any((of_text == t) & (src.unseen == role))])
            counts = base.Counts(table[picked], base.groups_of_texts([src.texts[name][j] for j in picked]))
            cells.append(base.read(counts, labels, base.deal(labels, 0 * count, 1999, random), units))
            sizes.append(len(picked))
        shares = np.array([c["share"] for c in cells])
        print(f"  {name}: {sizes[0]} texts, mean margin {np.mean([c['margin'] for c in cells]):+.3f}, median share {np.median(shares):.4f}, a yes in {np.sum(shares <= 0.05 + base.TIE)} of {DRAWS}")

    print("\nNear-identical descriptions: couples of drives by the cosine of their word weights")
    for name in (d64.FULL, d64.REST):
        cosine = (src.weights[name] @ src.weights[name].T).toarray()
        a, b = np.triu_indices(len(rows), 1)
        unit = np.where((src.pair >= 0) & src.unseen, labels[src.pair], -1)
        kinds = {"one route": (of_text[a] == of_text[b]) & (src.unseen[a] == src.unseen[b]), "a route and its twin": (of_text[a] == of_text[b]) & (src.unseen[a] != src.unseen[b]),
                 "two pairs of one unit, with the object": (of_text[a] != of_text[b]) & (unit[a] >= 0) & (unit[a] == unit[b]),
                 "two pairs of two units, with the object": (of_text[a] != of_text[b]) & (unit[a] >= 0) & (unit[b] >= 0) & (unit[a] != unit[b])}
        print(f"  {name}: " + "; ".join(f"{k}: mean {cosine[a, b][m].mean():.2f}, {np.sum(cosine[a, b][m] >= 0.8)} of {m.sum()} at 0.8 or more" for k, m in kinds.items()))
        print(f"    identical texts in two drives: {np.sum(cosine[a, b] > 1 - 1e-9)}")

    the_road(src, roads, card_road, table, count, rest, dealt, of_text)


def likeness(src, use: np.ndarray, allowed: np.ndarray, weights, dealt) -> dict | None:
    """D64's likeness, the mean over the couples in one unit, counting only the couples that `allowed` lets in."""
    speaks = [np.flatnonzero(use & (src.pair == p)) for p in range(len(src.table.labels))]
    has = np.array([len(s) > 0 for s in speaks]) & (src.table.labels >= 0)
    mean = np.array([np.asarray(weights[speaks[p]].mean(axis=0)).ravel() for p in np.flatnonzero(has)])
    ok = allowed[np.ix_(has, has)] & ~np.eye(has.sum(), dtype=bool)
    like = np.where(ok, mean @ mean.T, 0)

    def value(labels):
        held = (labels[:, None, has] == np.arange(len(src.units))[None, :, None]).astype(float)
        total, couples = (np.einsum("tup,pq,tuq->t", held, m, held, optimize=True) for m in (like, ok.astype(float)))
        return np.divide(total, couples, out=np.full(len(labels), np.inf), where=couples > 0), couples / 2
    (real, n), (null, _) = value(src.table.labels[None]), value(dealt)
    if not np.isfinite(real[0]):
        return None
    return {"value": real[0], "mean": null[np.isfinite(null)].mean(), "share": base.share(null, real[0]), "couples": int(n[0]), "pairs": int(has.sum())}


def unnamed(which: str) -> None:
    """Added after the results: some twins name no scenario, and the list above puts them all in one group. Does its margin come from that group?"""
    src = base.source("s27_31", which)
    labels, units, table = src.table.labels, len(src.units), base.small_pair_table(src)
    count, by_id = table.sum(axis=0).astype(int), {r["id"]: r for r in src.model.routes}
    keys = [d64.views.pair_key(by_id[route]) for route in src.routes]
    every = sorted(set(keys))
    roads, of_text, card = Roads(every), np.array([every.index(k) for k in keys]), np.array([every.index(p) for p in src.table.pairs])
    none = np.array([roads.twin[t] is None for t in range(len(every))])
    print(f"\nAdded after the results, {which} descriptions: twins that name no scenario, {none[card[labels >= 0]].sum()} of the {np.sum(labels >= 0)} pairs in units")
    print(f"  units in which either every twin names one or none does: {sum(len(set(none[card[labels == u]])) == 1 for u in range(units))} of {units}")
    own = [roads.twin[t] or f"unnamed {t}" for t in of_text]
    groups = ranked(np.array(own))
    whole = base.one_hot([ranked(np.array([str(roads.twin[t]) for t in of_text]))])[0]
    named = np.array([group for group in whole if not none[of_text[group]].any()])
    for name, runs in {"scenario of the twin, unnamed ones in one group (above)": whole, "each unnamed pair its own group": base.one_hot([groups])[0], "unnamed ones in no group": named}.items():
        print(line(name, base.read(base.Counts(table, [runs[:d64.GROUPS]]), labels, src.deals, units), f", {min(len(runs), d64.GROUPS)} groups"))
    alone = np.array([sorted(set(own)).index(roads.twin[c] or f"unnamed {c}") for c in card])
    rest = {name: base.Counts(table, base.one_hot(d64.ranked_groups(src.weights[d64.REST], seeds))) for name, seeds in SEED_SETS.items()}
    for n, (how, more) in enumerate({"scenario only": alone, "scenario and number": count * 1000 + alone}.items()):
        moves = base.can_move(labels, more)
        if moves < 10:
            print(f"  the rest, {how}, unnamed pairs stay in place: only {moves} pairs can change their unit, not read")
            continue
        strict = base.deal(labels, more, DEALS, base.rng(2, 7, n))
        for name, cell in rest.items():
            print(line(f"the rest, {how}, unnamed pairs stay in place, seeds {name}", base.read(cell, labels, strict, units), f", {moves} pairs can move"))
    kept = ~(roads.any | (none[:, None] & none))[np.ix_(card, card)]
    twin_fails = np.array([p >= 0 and np.any((src.pair == p) & ~src.unseen) for p in src.pair])
    for who, use in (("drives with the object", src.unseen), ("those of the pairs whose twin fails too", src.unseen & twin_fails), ("base twins", ~src.unseen)):
        found = likeness(src, use, kept, src.weights[d64.REST], src.deals)
        print(f"  rest likeness without couples that share a road by any of the three, or whose two twins name no scenario, {who}: " + ("no couple left" if found is None else f"{found['value']:.3f}, dealt mean {found['mean']:.3f}, share {found['share']:.4f}, {found['couples']} couples of {found['pairs']} pairs"))


def the_road(src, roads, card_road, table, count, rest, dealt, of_text) -> None:
    labels, units, inside = src.table.labels, len(src.units), src.table.labels >= 0
    print("\nThe road: rest likeness, counting only couples of pairs that do not share the thing named")
    shared = {name: found[np.ix_(card_road, card_road)] for name, found in (roads.shared | {"any of the three": roads.any}).items()}
    twin_fails = np.array([p >= 0 and np.any((src.pair == p) & ~src.unseen) for p in src.pair])
    for who, use in (("drives with the object", src.unseen), ("base twins", ~src.unseen), ("added later, drives with the object of the pairs whose twin fails too", src.unseen & twin_fails)):
        for name, kept in {"nothing left out (D64's read)": np.zeros_like(shared["any of the three"]), **shared}.items():
            found = likeness(src, use, ~kept, src.weights[d64.REST], dealt)
            print(f"  {who}, {name}: " + ("no couple left" if found is None else f"{found['value']:.3f}, dealt mean {found['mean']:.3f}, share {found['share']:.4f}, {found['couples']} couples of {found['pairs']} pairs"))

    print(f"\nThe rest's groups with no two pairs of a unit on a shared road: {DRAWS} draws")
    for definition in ("scenario of the twin", "any of the three"):
        for seed_name, cell in rest.items():
            cells, left, control = [], [], []
            for i in range(DRAWS):
                random, kept = base.rng(2, 3, i), []
                for p in random.permutation(np.flatnonzero(inside)):
                    if not any(labels[p] == labels[q] and shared[definition][p, q] for q in kept):
                        kept.append(p)
                thin = np.full(len(labels), -1)
                thin[kept] = labels[kept]
                cells.append(base.read(cell, thin, base.deal(thin, count, 1999, random), units))
                left.append(len(kept))
                same = np.full(len(labels), -1)
                for u in range(units):
                    same[random.choice(np.flatnonzero(labels == u), np.sum(thin == u), replace=False)] = u
                control.append(base.read(cell, same, base.deal(same, count, 1999, random), units))
            shares = np.array([c["share"] for c in cells])
            print(f"  by {definition}, seeds {seed_name}: {np.mean(left):.1f} pairs left of {inside.sum()}, mean margin {np.mean([c['margin'] for c in cells]):+.3f}, median share {np.median(shares):.4f}, a yes in {np.sum(shares <= 0.05 + base.TIE)} of {DRAWS}")
            print(f"    as many pairs of each unit left out at random (changed after the first output): mean margin {np.mean([c['margin'] for c in control]):+.3f}, "
                  f"median share {np.median([c['share'] for c in control]):.4f}, a yes in {np.sum([c['share'] <= 0.05 + base.TIE for c in control])} of {DRAWS}")

    print(f"\nPairs in units whose two routes both fail: each drive with the object gets a rest of its own base twin. {DRAWS} draws")
    twin_of = [np.flatnonzero((of_text == card_road[p]) & ~src.unseen) for p in range(len(labels))]
    both = np.array([inside[p] and len(twin_of[p]) > 0 for p in range(len(labels))])
    few = np.where(both, labels, -1)
    present = sorted(set(few[few >= 0]))
    few = np.array([present.index(u) if u >= 0 else -1 for u in few])
    print(f"  {both.sum()} pairs in {len(present)} units")
    for seed_name, cell in rest.items():
        print(line(f"their own rests, groups of all texts, seeds {seed_name}", base.read(cell, few, base.deal(few, count, DEALS, base.rng(2, 5)), len(present))))
    for name in (d64.OBJECT, d64.FULL):  # added after the first output
        for seed_name, seeds in SEED_SETS.items():
            own = base.Counts(table, base.one_hot(d64.ranked_groups(src.weights[name], seeds)))
            print(line(f"their own {name}, groups of all texts, seeds {seed_name}", base.read(own, few, base.deal(few, count, DEALS, base.rng(2, 5)), len(present))))
    for name in (d64.REST, d64.OBJECT):
        cells = []
        for i in range(DRAWS):
            random, whose = base.rng(2, 6, i), np.arange(len(src.pair))
            for p in np.flatnonzero(both):
                mine = np.flatnonzero((src.pair == p) & src.unseen)
                whose[mine] = random.choice(twin_of[p], len(mine))
            counts = base.Counts(table, base.groups_of_texts([src.texts[name][j] for j in whose]))
            cells.append(base.read(counts, few, base.deal(few, count, 1999, random), len(present)))
        shares = np.array([c["share"] for c in cells])
        print(f"  base twins' {name} in their place: mean margin {np.mean([c['margin'] for c in cells]):+.3f}, median share {np.median(shares):.4f}, a yes in {np.sum(shares <= 0.05 + base.TIE)} of {DRAWS}")


if __name__ == "__main__":
    unnamed(sys.argv[2]) if sys.argv[1] == "unnamed" else main(sys.argv[1])
