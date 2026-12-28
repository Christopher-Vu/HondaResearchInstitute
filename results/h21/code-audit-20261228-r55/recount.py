"""Code audit r55's own count of D61 and D62, written from their protocols. Imports nothing from this repository.

    R=results/h21/code-audit-20261228-r55
    OMP_NUM_THREADS=2 /opt/miniconda3/bin/python $R/recount.py d61 --pool h21b --rival B3_behaviour   # one of four; a sample of 400 pools
    OMP_NUM_THREADS=2 /opt/miniconda3/bin/python $R/recount.py d61-fresh --pool h21b --rival B3_infraction   # and two_seed B3_behaviour
    OMP_NUM_THREADS=2 /opt/miniconda3/bin/python $R/recount.py d61-summary > $R/d61.txt               # the four samples, and all 1,600 records
    OMP_NUM_THREADS=2 /opt/miniconda3/bin/python $R/recount.py d62 > $R/d62.txt                       # every count, score, lead and word

A group is a row of 0s and 1s over the pool's scored routes. Every sum over routes is first taken per pair, so one draw is one matrix product
with the 100 pair counts. A shuffle moves whole columns within a seed, so a route takes over all the groups of another route at once.
"""
import argparse
import json
import re
from fractions import Fraction
from pathlib import Path

import numpy as np
from scipy.stats import beta

HERE = Path(__file__).resolve().parent
R = HERE.parents[2]
F = R / "results/savio/f2d-h27"
POOLS = {"h21b": (R / "results/h21/h21b", R / "results/h21/h21b/axes", None),
         "s27_28": (R / "results/h27", R / "results/h27/axes", None),
         "s27_29": (F / "res3", R / "results/h27/axes3", "s27-29"),
         "s30_31": (F / "res-s30-31", F / "axes-s30-31", "s30-31"),
         "s27_31": (F / "res-s27-31all", F / "axes-s27-31all", "s27-31")}
D61, D62 = R / "results/h21/d61-d-interval-coverage", R / "results/h21/d62-wasted-list-places"
D60_RESULTS = R / "results/h21/d60-margin-d-interval/results.json"
D61_POOLS, RIVALS = {"h21b": "h21b", "two_seed": "s27_28"}, ("B3_behaviour", "B3_infraction")
PLACES, DRAWS, METRICS, LEVELS = 10, 2000, ("rank_averaged", "top10"), ("route", "any")
SIMULATED, INNER, BATCH, RANDOM_SAMPLE = 400, 500, 25, 60


class Pool:
    """Scored routes in manifest order, their pairs, seeds and failures, the primary units and every row's stored groups."""

    def __init__(self, key: str):
        res, axes, caption = POOLS[key]
        outcome = {r["id"]: r["success"] for r in map(json.loads, (res / "routes.jsonl").read_text().splitlines()) if "success" in r}
        entries = [e for e in json.loads((res / "manifest.json").read_text()) if e["id"] in outcome]
        self.ids = [e["id"] for e in entries]
        self.column = {r: i for i, r in enumerate(self.ids)}
        failed = np.array([not outcome[r] for r in self.ids])
        scenario = [re.sub(r"-s\d+$", "", e["pair"]) for e in entries]
        self.pairs = sorted(set(scenario))
        self.pair = np.array([self.pairs.index(p) for p in scenario])
        own_seed = [re.search(r"-s(\d+)$", e["base_id"]) for e in entries]
        self.seed = np.array([int(m.group(1)) if m else 24 for m in own_seed])
        self.shuffled = [np.flatnonzero(failed & (self.seed == s)) for s in sorted(set(self.seed[failed]))]
        self.failed, self.slice = failed, np.array([e["role"] == "pilot_slice" for e in entries])
        self.item = np.unique(np.stack([self.pair, self.slice]), axis=1, return_inverse=True)[1].ravel()
        self.item_pair = np.array([self.pair[np.flatnonzero(self.item == i)[0]] for i in range(self.item.max() + 1)])
        self.units = {"primary": self.admitted(entries)}
        if key == "h21b":
            self.units["named"] = {t: self.of_type(entries, t) for t in json.loads((res / "report-m23.json").read_text())["gaps"]}
        files = {"m23": axes / "m23.json", "m40": axes / "m40.json", "B3_infraction": axes / "b3_infraction.json",
                 "B3_behaviour": axes / "b3_behaviour.json"}
        if caption:
            files |= {"caption": R / f"results/h28/axes-{caption}.json", "caption_round2": R / f"results/h28/round2/axes-{caption}.json"}
        self.rows = {row: [self.matrix(run) for run in stored_runs(path)] for row, path in files.items()}

    def matrix(self, run: list) -> np.ndarray:
        out = np.zeros((len(run), len(self.ids)), dtype=bool)
        for place, group in enumerate(run):
            out[place, [self.column[r] for r in group if r in self.column]] = True
        return out

    def of_type(self, entries: list, kind: str) -> np.ndarray:
        return self.failed & self.slice & np.array([kind in e["practice_gaps"] for e in entries])

    def admitted(self, entries: list) -> dict:
        """Types with 5 or more failing slice routes, failing at 1.5 times their twins' rate or more, not Wall."""
        out = {}
        for kind in sorted({k for e in entries for k in e["practice_gaps"]} - {"F2D_Wall"}):
            on_slice = self.slice & np.array([kind in e["practice_gaps"] for e in entries])
            on_twin = ~self.slice & np.array([kind in e["neighbourhood_of"] for e in entries])
            fails, twin_fails = int((on_slice & self.failed).sum()), int((on_twin & self.failed).sum())
            if fails >= 5 and on_twin.any() and Fraction(fails, int(on_slice.sum())) >= Fraction(3, 2) * Fraction(twin_fails, int(on_twin.sum())):
                out[kind] = on_slice & self.failed
        return out


def stored_runs(path: Path) -> list:
    data = json.loads(path.read_text())
    data = data.get("directive", data)
    if "axes" not in data:
        [runs] = data.values()
        return [run["axes"] for run in runs]
    return [[a.get("rollouts") or [e["episode_id"] for e in a["supporting_episodes"]] for a in data["axes"]]]


def pair_counts(n_pairs: int, seed: int, draws: int = DRAWS) -> np.ndarray:
    """(draws + 1, pairs): how often each pair is drawn. Draw 0 is the pool itself."""
    picks = np.random.default_rng(seed).integers(0, n_pairs, size=(draws, n_pairs))
    return np.vstack([np.ones(n_pairs), *((np.bincount(p, minlength=n_pairs) for p in picks))]).astype(np.float32)


def counted(groups: np.ndarray) -> np.ndarray:
    """The first ten distinct groups that hold anything."""
    kept: dict[bytes, np.ndarray] = {}
    for g in groups:
        if g.any():
            kept.setdefault(g.tobytes(), g)
    return np.array(list(kept.values())[:PLACES]).reshape(-1, groups.shape[1])


def per_pair(sets: np.ndarray, pair: np.ndarray, n_pairs: int) -> np.ndarray:
    """(..., columns) booleans -> (..., pairs) counts."""
    return sets.astype(np.float32) @ np.eye(n_pairs, dtype=np.float32)[pair]


def score(groups: np.ndarray, units: np.ndarray, pair: np.ndarray, counts: np.ndarray) -> dict:
    """groups (batch, ten places, columns), empty places last -> metric -> (batch, draws), the mean over units."""
    n = counts.shape[1]
    drawn = counts.T
    held, wanted = per_pair(groups, pair, n) @ drawn, per_pair(units, pair, n) @ drawn
    total = {m: np.zeros((len(groups), counts.shape[0])) for m in METRICS}
    for unit, size in zip(units, wanted):
        shared = (per_pair(groups & unit, pair, n) @ drawn).astype(np.float64)
        either = held + size - shared
        best = np.maximum.accumulate(np.divide(shared, either, out=np.zeros_like(shared), where=either > 0), axis=1)
        total["rank_averaged"] += best.mean(axis=1) / len(units)
        total["top10"] += best[:, -1] / len(units)
    return total


def filled(groups: np.ndarray) -> np.ndarray:
    return np.vstack([groups, np.zeros((PLACES - len(groups), groups.shape[1]), dtype=bool)])


# ---------------------------------------------------------------- D61

class Level:
    """One counting level: seed copies of a route on their own, or any copy of (pair, side) as one item."""

    def __init__(self, pool: Pool, level: str, counts: np.ndarray):
        self.item = np.arange(len(pool.ids)) if level == "route" else pool.item
        self.pair, self.counts = pool.pair if level == "route" else pool.item_pair, counts
        self.units = self.squash(np.array(list(pool.units["primary"].values())))

    def squash(self, sets: np.ndarray) -> np.ndarray:
        out = np.zeros((len(sets), self.item.max() + 1), dtype=bool)
        for row, one in zip(out, sets):
            row[self.item[one]] = True
        return out

    def scores(self, batch: list) -> dict:
        return score(np.array([filled(counted(self.squash(g))) for g in batch]), self.units, self.pair, self.counts)


def shuffles(pool: Pool, seed: tuple, inner: int) -> list:
    """Column orders: within each seed, ascending, one permutation of its failing routes."""
    rng, out = np.random.default_rng(seed), []
    for _ in range(inner):
        order = np.arange(len(pool.ids))
        for members in pool.shuffled:
            order[members] = members[rng.permutation(len(members))]
        out.append(order)
    return out


def swap(pool: Pool, first: np.ndarray, second: np.ndarray, bits: np.ndarray) -> tuple:
    """Place by place, the routes of pairs with bit 1 change sides."""
    a, b = (np.vstack([x, np.zeros((max(len(first), len(second)) - len(x), x.shape[1]), dtype=bool)]) for x in (first, second))
    moves = bits[pool.pair].astype(bool)
    return np.where(moves, b, a), np.where(moves, a, b)


def d_of(levels: dict, rows: tuple, orders: list) -> dict:
    """(level, metric) -> d in every draw, both rows' median errors, and d at the point from each half of the shuffles."""
    low, high = (int(np.floor(len(orders) / 2 - 1.96 * np.sqrt(len(orders)) / 2)), int(np.ceil(len(orders) / 2 + 1.96 * np.sqrt(len(orders)) / 2)))
    margin, error, halves = {}, {}, {}
    for i, row in enumerate(rows):
        for name, level in levels.items():
            real = level.scores([row])
            parts = [level.scores([row[:, order] for order in orders[k:k + BATCH]]) for k in range(0, len(orders), BATCH)]
            for m in METRICS:
                null = np.concatenate([p[m] for p in parts])
                halves[name, m, i] = [real[m][0, 0] - np.median(null[h::2, 0]) for h in (0, 1)]
                null.sort(axis=0)
                margin[name, m, i] = real[m][0] - (null[(len(orders) - 1) // 2] + null[len(orders) // 2]) / 2
                error[name, m, i] = (null[high - 1] - null[low - 1]) / 3.92
    return {(name, m): {"d": margin[name, m, 0] - margin[name, m, 1], "se": [error[name, m, i] for i in (0, 1)],
                        "halves": [halves[name, m, 0][h] - halves[name, m, 1][h] for h in (0, 1)]} for name in levels for m in METRICS}


def ends(x: np.ndarray) -> list:
    """The 2.5th and 97.5th percentiles of draws 1 on, by hand: linear between order statistics."""
    ordered = np.sort(x[1:])
    out = []
    for share in (0.025, 0.975):
        at = share * (len(ordered) - 1)
        i = int(at)
        out.append(float(ordered[i] + (at - i) * (ordered[min(i + 1, len(ordered) - 1)] - ordered[i])))
    return out


def stored_records() -> dict:
    out: dict = {}
    for r in map(json.loads, (D61 / "records.jsonl").read_text().splitlines()):
        out.setdefault((r["pool"], r["rival"]), {})[r["k"]] = r
    return out


def sample(records: dict, p: int, f: int) -> dict:
    """60 random simulated pools, and every other one whose interval misses 0 in some cell."""
    picked = sorted(np.random.default_rng((55, p, f)).choice(SIMULATED, RANDOM_SAMPLE, replace=False).tolist())
    misses = [k for k, r in records.items() if any(not c["interval"][0] <= 0 <= c["interval"][1] for c in r["cells"].values())]
    return {"random": picked, "missing_0": sorted(set(misses) - set(picked))}


def d61(name: str, rival: str) -> None:
    pool, p, f = Pool(D61_POOLS[name]), list(D61_POOLS).index(name), RIVALS.index(rival)
    [m23], [other] = pool.rows["m23"], pool.rows[rival]
    outer = {seed: {lv: Level(pool, lv, pair_counts(100, seed)) for lv in LEVELS} for seed in (0, 1)}
    records = stored_records()[name, rival]
    chosen, out = sample(records, p, f), []
    for k in chosen["random"] + chosen["missing_0"]:
        bits = np.random.default_rng((61, p, f, k, 0)).integers(0, 2, size=100)
        rows, orders = swap(pool, m23, other, bits), shuffles(pool, (61, p, f, k, 1), INNER)
        cells = {}
        fresh = d_of(outer[1], rows, orders)
        for (lv, m), x in d_of(outer[0], rows, orders).items():
            there = records[k]["cells"][f"{lv} {m}"]
            mine = [x["d"][0], *ends(x["d"]), x["d"][1:].std(), max(se.max() for se in x["se"]), x["se"][0][0], x["se"][1][0]]
            theirs = [there["point"], *there["interval"], there["sd"], there["largest_median_se"], *there["identity_median_se"]]
            cells[f"{lv} {m}"] = {"largest_difference": float(np.max(np.abs(np.subtract(mine, theirs)))), "interval": mine[1:3],
                                  "point": mine[0], "halves": x["halves"], "interval_outer_seed_1": ends(fresh[lv, m]["d"])}
        out.append({"k": k, "random": k in chosen["random"], "swapped_pairs_equal": int(bits.sum()) == records[k]["swapped_pairs"], "cells": cells})
        print(k, max(c["largest_difference"] for c in cells.values()), flush=True)
    (HERE / f"d61-{name}-{rival}.json").write_text(json.dumps({"pool": name, "rival": rival, "records": out}, indent=1) + "\n")


def d61_fresh(name: str, rival: str) -> None:
    """All 400 simulated pools with the same masks and shuffles, but the outer pair draws of seed 1 in place of the locked seed 0."""
    pool, p, f = Pool(D61_POOLS[name]), list(D61_POOLS).index(name), RIVALS.index(rival)
    [m23], [other] = pool.rows["m23"], pool.rows[rival]
    levels, out = {lv: Level(pool, lv, pair_counts(100, 1)) for lv in LEVELS}, []
    for k in range(SIMULATED):
        rows = swap(pool, m23, other, np.random.default_rng((61, p, f, k, 0)).integers(0, 2, size=100))
        out.append({f"{lv} {m}": ends(x["d"]) for (lv, m), x in d_of(levels, rows, shuffles(pool, (61, p, f, k, 1), INNER)).items()})
    (HERE / f"d61-outer-seed-1-{name}-{rival}.json").write_text(json.dumps({"pool": name, "rival": rival, "intervals": out}) + "\n")


def exact(hits: int, n: int) -> tuple:
    return (float(beta.ppf(0.025, hits, n - hits + 1)) if hits else 0.0, float(beta.ppf(0.975, hits + 1, n - hits)) if hits < n else 1.0)


def d61_summary() -> None:
    parts = [json.loads((HERE / f"d61-{name}-{rival}.json").read_text()) for name in D61_POOLS for rival in RIVALS]
    print("1. Records recounted from the protocol (7 numbers in each of 4 cells per record)")
    for part in parts:
        rs = part["records"]
        assert all(r["swapped_pairs_equal"] for r in rs)
        print(f"{part['pool']} {part['rival']}: {sum(r['random'] for r in rs)} random and {sum(not r['random'] for r in rs)} other records that miss 0; "
              f"largest difference {max(c['largest_difference'] for r in rs for c in r['cells'].values()):.1e}")
    print("\n2. The same records with the outer pair draws of seed 1: intervals that hold 0, random records, then the misses that stay misses")
    holds = lambda i: i[0] <= 0 <= i[1]  # noqa: E731
    for part in parts:
        for cell in part["records"][0]["cells"]:
            rand = [r["cells"][cell] for r in part["records"] if r["random"]]
            miss = [r["cells"][cell] for r in part["records"] if not holds(r["cells"][cell]["interval"])]
            both = [r["cells"][cell] for r in part["records"]]
            halves = np.array([np.subtract(*c["halves"]) / 2 for c in both])
            print(f"{part['pool']} {part['rival']} {cell}: seed 0 {sum(holds(c['interval']) for c in rand)}, seed 1 {sum(holds(c['interval_outer_seed_1']) for c in rand)} "
                  f"of {len(rand)}; misses kept {sum(not holds(c['interval_outer_seed_1']) for c in miss)} of {len(miss)}, "
                  f"new misses {sum(holds(c['interval']) and not holds(c['interval_outer_seed_1']) for c in both)} of {len(both) - len(miss)}; "
                  f"inner-draw error of d's point {np.sqrt(np.mean(halves ** 2)):.4f}")
    print("\n3. All 400 simulated pools with the outer pair draws of seed 1, where a word could change")
    for path in sorted(HERE.glob("d61-outer-seed-1-*.json")):
        fresh = json.loads(path.read_text())
        records = stored_records()[fresh["pool"], fresh["rival"]]
        for cell in fresh["intervals"][0]:
            before = [holds(records[k]["cells"][cell]["interval"]) for k in range(SIMULATED)]
            after = [holds(i[cell]) for i in fresh["intervals"]]
            ci = exact(sum(after), SIMULATED)
            print(f"{fresh['pool']} {fresh['rival']} {cell}: seed 0 {sum(before)}, seed 1 {sum(after)} [{ci[0]:.4f}, {ci[1]:.4f}]"
                  f"{'' if ci[0] > 0.95 else ' NOT ABOVE 0.95'}; verdict differs on {sum(a != b for a, b in zip(before, after))} pools")
    print("\n4. All 1,600 records: the summaries again, and why each cell overcovers")
    stored, d60 = json.loads((D61 / "results.json").read_text())["cells"], json.loads(D60_RESULTS.read_text())["pools"]
    left_all = right_all = 0
    for (name, rival), records in stored_records().items():
        assert sorted(records) == list(range(SIMULATED))
        for cell in next(iter(records.values()))["cells"]:
            lv, m = cell.split()
            x = [r["cells"][cell] for r in records.values()]
            point, sd = np.array([c["point"] for c in x]), np.array([c["sd"] for c in x])
            low, high = np.array([c["interval"] for c in x]).T
            left, right = int((low > 0).sum()), int((high < 0).sum())
            left_all, right_all = left_all + left, right_all + right
            hits, there = SIMULATED - left - right, stored[name][rival][lv][m]
            ci = exact(hits, SIMULATED)
            assert (hits, left, right) == tuple(there[key]["count"] for key in ("coverage", "left_miss", "right_miss"))
            assert there["word"] == ("undercovers" if ci[1] < 0.95 else "overcovers" if ci[0] > 0.95 else "not distinguishable from 0.95")
            mine = [*ci, (high - low).mean(), np.median(high - low), point.mean(), point.std(ddof=1), sd.mean(), max(c["largest_median_se"] for c in x)]
            theirs = [*there["coverage"]["interval"], there["width"]["mean"], there["width"]["median"], there["point"]["mean"], there["point"]["sd"],
                      there["outer_sd_mean"], there["monte_carlo"]["largest_median_se"]]
            assert np.allclose(mine, theirs, rtol=0, atol=1e-12)
            real = d60[name]["cells"][lv][m]["contrasts"][rival]["d"]
            shift, real_shift = (low + high) / 2 - point, sum(real["interval"]) / 2 - real["point"]
            print(f"{name} {rival} {cell}: holds 0 in {hits} [{ci[0]:.4f}, {ci[1]:.4f}]; outer spread {sd.mean() / point.std(ddof=1):.2f} of d's; "
                  f"same width centred on the point holds 0 in {int((np.abs(point) <= (high - low) / 2).sum())}; middle = {np.sum(point * (low + high) / 2) / np.sum(point ** 2):.2f} of the point; "
                  f"middle minus point {shift.min():+.4f} to {shift.max():+.4f}, stored rows {real_shift:+.4f}; width {(high - low).min():.4f} to {(high - low).max():.4f}, stored rows {real['width']:.4f}")
    print(f"left misses {left_all}, right misses {right_all} of {16 * SIMULATED}")


# ---------------------------------------------------------------- D62

RULES = {"as stored": (None, 1, False), "0.95 and 2": (Fraction(19, 20), 2, False), "0.80 and 2": (Fraction(4, 5), 2, False),
         "0.96 and 2": (Fraction(24, 25), 2, False), "near copies only": (Fraction(19, 20), 1, False), "one-route only": (None, 2, False),
         "0.95 or more, and 2": (Fraction(19, 20), 2, True)}
STORED, MAIN = "as stored", "0.95 and 2"


def drop(places: np.ndarray, rule: str) -> tuple:
    """(kept places, dropped places): each place against the kept ones before it."""
    cut_off, smallest, at_the_edge = RULES[rule]
    kept, dropped = [], []
    for i, group in enumerate(places):
        overlaps = [Fraction(int((group & places[j]).sum()), int((group | places[j]).sum())) for j in kept] if cut_off else []
        copy = any(o > cut_off or (at_the_edge and o == cut_off) for o in overlaps)
        (dropped if group.sum() < smallest or copy else kept).append(i)
    return kept, dropped


def row_scores(pool: Pool, counts: np.ndarray, rule: str, unit_set: str) -> dict:
    """(metric, row) -> score per draw: the median over the row's runs."""
    units, out = np.array(list(pool.units[unit_set].values())), {}
    for row, runs in pool.rows.items():
        lists = [counted(run) for run in runs]
        scored = score(np.array([filled(places[drop(places, rule)[0]]) for places in lists]), units, pool.pair, counts)
        out |= {(m, row): np.median(scored[m], axis=0) for m in METRICS}
    return out


def word(cell: list) -> str:
    return "above 0" if cell[1] > 0 else "below 0" if cell[2] < 0 else "includes 0"


def d62_pool(key: str, there: dict) -> None:
    pool, differences = Pool(key), []
    assert (len(pool.ids), int(pool.failed.sum())) == (there["routes"], there["failing"])
    assert {u: sorted(kinds) for u, kinds in pool.units.items()} == {u: sorted(kinds) for u, kinds in there["units"].items()}
    for row, runs in pool.rows.items():
        lists = [counted(run) for run in runs]
        assert [len(p) for p in lists] == there["places"][row]["places_counted"]
        for rule, wasted in there["places"][row]["wasted"].items():
            assert wasted == [len(drop(p, rule)[1]) for p in lists], (key, row, rule)
        shown = [[(w["place"] - 1, w["routes"]) for w in run] for run in there["places"][row]["which"]]
        assert shown == [[(i, int(p[i].sum())) for i in drop(p, MAIN)[1]] for p in lists]
    counts = pair_counts(len(pool.pairs), 0)
    mine = {(rule, u): row_scores(pool, counts, rule, u) for rule in RULES for u in pool.units}
    for rule, cells in there["scores"].items():
        differences += [abs(mine[rule, c["units"]][c["metric"], c["row"]][0] - c["score"]) for c in cells]
    for c in there["cells"]:
        lead = {rule: mine[rule, c["units"]][c["metric"], c["row"]] - mine[rule, c["units"]][c["metric"], c["rival"]] for rule in RULES}
        for rule, stored in c["leads"].items():
            reads = [(lead[rule], stored)] + ([(lead[rule] - lead[STORED], stored["shift"])] if rule != STORED else [])
            assert word([lead[rule][0], *ends(lead[rule])]) == stored["word"], (key, c["row"], rule)
            differences += [abs(a - b) for x, y in reads for a, b in zip([x[0], *ends(x)], [y["point"], *y["interval"]])]
    print(f"{key}: units, places, drops and words equal; {len(differences)} values, largest difference {max(differences):.1e}")
    streams = {rule: [row_scores(pool, pair_counts(len(pool.pairs), s), rule, "primary") for s in range(1, 11)] for rule in (STORED, MAIN)}
    for c in there["cells"]:
        if "other_streams_with_the_same_word" not in c:
            continue
        for rule in (STORED, MAIN):
            reads = [[0, *ends(s["rank_averaged", c["row"]] - s["rank_averaged", c["rival"]])] for s in streams[rule]]
            lows = [r[1] for r in reads]
            assert sum(word(r) == c["leads"][rule]["word"] for r in reads) == c["other_streams_with_the_same_word"][rule]
            assert np.allclose([min(lows), max(lows)], c["other_streams_lower_end_range"][rule], rtol=0, atol=1e-12)
    print(f"{key}: the ten other streams' words and lower ends equal")
    perfect_draws(pool, counts, there, mine)


def perfect_draws(pool: Pool, counts: np.ndarray, there: dict, mine: dict) -> None:
    """Report section 6: draws where a unit has one drawn failing route and a one-route group holds just that route."""
    for row, stored in there["one_route_matches"].items():
        places = counted(pool.rows[row][0])
        ones = [int(np.flatnonzero(g)[0]) for g in places if g.sum() == 1]
        hit = np.zeros(DRAWS, dtype=bool)
        for unit in pool.units["primary"].values():
            for r in ones:
                if unit[r]:
                    others = np.flatnonzero(unit & (np.arange(len(unit)) != r))
                    hit |= (counts[1:, pool.pair[r]] > 0) & (counts[1:, pool.pair[others]].sum(axis=1) == 0)
        change = (mine["one-route only", "primary"]["rank_averaged", row] - mine[STORED, "primary"]["rank_averaged", row])[1:][hit]
        assert (len(ones), hit.mean()) == (stored["one_route_groups"], stored["share_of_draws_with_a_perfect_match"])
        shown = f", the row's change there {change.min():+.3f} to {change.max():+.3f}" if hit.any() else ""
        assert not hit.any() or np.allclose([change.min(), change.max()], stored["change_there"], rtol=0, atol=1e-12)
        print(f"  {row}: {len(ones)} one-route groups, a perfect match in {hit.mean():.2%} of draws{shown}")


def long_streams() -> None:
    """The second reader's printed ends (recount.txt, five streams of 40,000 draws), again to its four decimals."""
    pattern = r"(?:ANOTHER WORD|same word): (\w+), primary, rank_averaged, (\w+) minus (\w+), (.+?): .*; lower ends (.+); upper ends (.+)"
    lines = re.findall(pattern, (D62 / "recount.txt").read_text())
    pools = {key: Pool(key) for key in dict.fromkeys(line[0] for line in lines)}
    streams = {(key, rule, seed): row_scores(pools[key], pair_counts(len(pools[key].pairs), seed, 40_000), rule, "primary")
               for key, rule in dict.fromkeys((line[0], line[3]) for line in lines) for seed in range(101, 106)}
    for key, row, rival, rule, lows, highs in lines:
        mine = [ends(streams[key, rule, seed]["rank_averaged", row] - streams[key, rule, seed]["rank_averaged", rival]) for seed in range(101, 106)]
        assert [f"{low:+.4f}" for low, _ in mine] == lows.split() and [f"{high:+.4f}" for _, high in mine] == highs.split(), (key, row, rule)
    print(f"the five streams of 40,000 draws: all {len(lines)} printed leads equal at both ends")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("what", choices=("d61", "d61-fresh", "d61-summary", "d62"))
    parser.add_argument("--pool", choices=tuple(D61_POOLS))
    parser.add_argument("--rival", choices=RIVALS)
    args = parser.parse_args()
    if args.what == "d61":
        d61(args.pool, args.rival)
    elif args.what == "d61-fresh":
        d61_fresh(args.pool, args.rival)
    elif args.what == "d61-summary":
        d61_summary()
    else:
        there = json.loads((D62 / "results.json").read_text())["pools"]
        for key in POOLS:
            d62_pool(key, there[key])
        long_streams()


if __name__ == "__main__":
    main()
