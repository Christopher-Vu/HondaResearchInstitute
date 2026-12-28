"""Second reader's recount of D62. Imports nothing from this repository: own unit rule, drop rule (exact fractions), metric and pair counts.

    OMP_NUM_THREADS=2 /opt/miniconda3/bin/python results/h21/d62-wasted-list-places/recount.py > results/h21/d62-wasted-list-places/recount.txt

First it compares every count, score, lead, shift and word with results.json. Then it asks whether 2,000 draws are enough for the words:
every lead again in five streams of 40,000 draws, as stored and under the main rule. It prints the leads whose word differs in any of them,
and those that results.json marks `depends_on_the_draws`.
"""
import json
import re
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
R = HERE.parents[2]
F = R / "results/savio/f2d-h27"
POOLS = {"h21b": (R / "results/h21/h21b", R / "results/h21/h21b/axes", None),
         "s27_28": (R / "results/h27", R / "results/h27/axes", None),
         "s27_29": (F / "res3", R / "results/h27/axes3", "s27-29"),
         "s30_31": (F / "res-s30-31", F / "axes-s30-31", "s30-31"),
         "s27_31": (F / "res-s27-31all", F / "axes-s27-31all", "s27-31")}
# rule -> (cut-off as a fraction, smallest group, drop at the cut-off too)
RULES = {"as stored": (None, 1, False), "0.95 and 2": ((19, 20), 2, False), "0.80 and 2": ((4, 5), 2, False),
         "0.96 and 2": ((24, 25), 2, False), "near copies only": ((19, 20), 1, False), "one-route only": (None, 2, False),
         "0.95 or more, and 2": ((19, 20), 2, True)}
STORED, MAIN = "as stored", "0.95 and 2"


def read_runs(path):
    data = json.loads(path.read_text())
    data = data.get("directive", data)
    if "axes" not in data:
        (runs,) = data.values()
        return [run["axes"] for run in runs]
    return [[a["rollouts"] if "rollouts" in a else [e["episode_id"] for e in a["supporting_episodes"]] for a in data["axes"]]]


def load(key):
    res, axes, caption = POOLS[key]
    records = [json.loads(line) for line in (res / "routes.jsonl").read_text().splitlines()]
    success = {r["id"]: r["success"] for r in records if "success" in r}
    entries = [e for e in json.loads((res / "manifest.json").read_text()) if e["id"] in success]
    pair = {e["id"]: re.sub(r"-s\d+$", "", e["pair"]) for e in entries}
    failing, all_routes = {}, {}
    for e in entries:
        side = "slice" if e["role"] == "pilot_slice" else "twin"
        for kind in e["practice_gaps"] if side == "slice" else e["neighbourhood_of"]:
            all_routes.setdefault((kind, side), set()).add(e["id"])
            failing.setdefault((kind, side), set()).update(set() if success[e["id"]] else {e["id"]})
    kinds = sorted({k for k, side in all_routes if side == "slice" and (k, "twin") in all_routes} - {"F2D_Wall"})
    primary = {k: failing[k, "slice"] for k in kinds if len(failing[k, "slice"]) >= 5 and
               2 * len(failing[k, "slice"]) * len(all_routes[k, "twin"]) >= 3 * len(failing[k, "twin"]) * len(all_routes[k, "slice"])}
    units = {"primary": primary}
    if key == "h21b":
        units["named"] = {k: failing[k, "slice"] for k in json.loads((res / "report-m23.json").read_text())["gaps"]}
    files = {"m23": axes / "m23.json", "m40": axes / "m40.json", "B3_infraction": axes / "b3_infraction.json",
             "B3_behaviour": axes / "b3_behaviour.json"}
    if caption:
        files |= {"caption": R / f"results/h28/axes-{caption}.json", "caption_round2": R / f"results/h28/round2/axes-{caption}.json"}
    return pair, units, {row: read_runs(path) for row, path in files.items()}


def drop(run, ids, rule):
    """(kept groups, [(place, routes)] of the dropped ones)."""
    cut_off, smallest, at_edge = RULES[rule]
    places = []
    for group in run:
        group = set(group) & ids
        if group not in places and len(places) < 10:
            places.append(group)
    kept, dropped = [], []
    for i, g in enumerate(places):
        excess = [len(g & k) * cut_off[1] - cut_off[0] * len(g | k) for k in kept] if cut_off else []
        if len(g) < smallest or any(x > 0 or (at_edge and x == 0) for x in excess):
            dropped.append((i + 1, len(g)))
        else:
            kept.append(g)
    return kept, dropped


def pair_counts(pair, draws, seed):
    names = sorted(set(pair.values()))
    picks = np.random.default_rng(seed).integers(0, len(names), size=(draws, len(names)))
    return names, np.vstack([np.ones(len(names)), *(np.bincount(p, minlength=len(names)) for p in picks)])


def scores(kept_runs, units, pair, names, counts):
    """{metric: score in every draw}, draw 0 the point: median over runs of the mean over units."""
    def mass(routes):
        per_pair = np.zeros(len(names))
        for r in routes:
            per_pair[names.index(pair[r])] += 1
        return counts @ per_pair

    out = {"rank_averaged": [], "top10": []}
    for kept in kept_runs:
        total = {"rank_averaged": 0, "top10": 0}
        for unit in units.values():
            best, area = np.zeros(len(counts)), np.zeros(len(counts))
            for k in range(10):
                if k < len(kept):
                    union = mass(kept[k] | unit)
                    best = np.maximum(best, np.divide(mass(kept[k] & unit), union, out=np.zeros_like(union), where=union > 0))
                area += best / 10
            total["rank_averaged"] += area / len(units)
            total["top10"] += best / len(units)
        for metric, value in total.items():
            out[metric].append(value)
    return {metric: np.median(runs, axis=0) for metric, runs in out.items()}


def read(lead):
    return [lead[0], *np.percentile(lead[1:], [2.5, 97.5])]


def word(cell):
    return "above 0" if cell[1] > 0 else "below 0" if cell[2] < 0 else "includes 0"


def all_scores(pool, rules, draws, seed):
    pair, units, rows = pool
    names, counts = pair_counts(pair, draws, seed)
    return {(rule, u, metric, row): s for rule in rules for u in units for row, runs in rows.items()
            for metric, s in scores([drop(r, set(pair), rule)[0] for r in runs], units[u], pair, names, counts).items()}


def compare(key, pool, stored):
    """The number of values compared and the largest difference. Counts and words must be equal."""
    mine, differences = all_scores(pool, RULES, 2000, 0), []
    assert stored["units"] == {name: sorted(u) for name, u in pool[1].items()}, key
    for row, runs in pool[2].items():
        for rule, wasted in stored["places"][row]["wasted"].items():
            assert wasted == [len(drop(r, set(pool[0]), rule)[1]) for r in runs], (key, row, rule)
        assert [[(x["place"], x["routes"]) for x in w] for w in stored["places"][row]["which"]] == [drop(r, set(pool[0]), MAIN)[1] for r in runs]
    for rule, cells in stored["scores"].items():
        differences += [abs(mine[rule, c["units"], c["metric"], c["row"]][0] - c["score"]) for c in cells]
    for c in stored["cells"]:
        lead = {rule: mine[rule, c["units"], c["metric"], c["row"]] - mine[rule, c["units"], c["metric"], c["rival"]] for rule in RULES}
        for rule, there in c["leads"].items():
            assert word(read(lead[rule])) == there["word"], (key, c["row"], rule)
            pairs = [(lead[rule], there)] + ([(lead[rule] - lead[STORED], there["shift"])] if rule != STORED else [])
            differences += [abs(a - b) for x, y in pairs for a, b in zip(read(x), [y["point"], *y["interval"]])]
    return len(differences), max(differences)


def main():
    stored = json.loads((HERE / "results.json").read_text())["pools"]
    pools = {key: load(key) for key in POOLS}
    for key, pool in pools.items():
        print("{}: {} values, counts and words equal, largest difference {:.1e}".format(key, *compare(key, pool, stored[key])))
    print("\nFive streams (seeds 101 to 105) of 40,000 draws. Leads with another word than in the locked 2,000 draws, or marked `depends_on_the_draws`:")
    for key, pool in pools.items():
        streams = [all_scores(pool, (STORED, MAIN), 40000, seed) for seed in range(101, 106)]
        for c in stored[key]["cells"]:
            for rule in (STORED, MAIN):
                reads = [read(s[rule, c["units"], c["metric"], c["row"]] - s[rule, c["units"], c["metric"], c["rival"]]) for s in streams]
                changed = {word(x) for x in reads} != {c["leads"][rule]["word"]}
                if changed or c.get("depends_on_the_draws"):
                    print(f"{'ANOTHER WORD' if changed else 'same word'}: {key}, {c['units']}, {c['metric']}, {c['row']} minus {c['rival']}, {rule}: locked draws "
                          f"{c['leads'][rule]['point']:+.3f} [{c['leads'][rule]['interval'][0]:+.4f}, {c['leads'][rule]['interval'][1]:+.4f}]; lower ends "
                          + " ".join(f"{x[1]:+.4f}" for x in reads) + "; upper ends " + " ".join(f"{x[2]:+.4f}" for x in reads))


if __name__ == "__main__":
    main()
