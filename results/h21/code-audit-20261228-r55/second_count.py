"""The second reader's count of D61 for code audit r55: all 1,600 simulated pools, on outer pair draws 0 and 1, by lists of routes and whole-number
pair counts. Written from D61's protocol. Imports nothing from the repository or from recount.py. Units are the committed lists of the locked reads.

    R=results/h21/code-audit-20261228-r55; P=/opt/miniconda3/bin/python
    c++ -O3 -march=native -shared -fPIC -o $TMPDIR/second.so $R/second_count.cpp
    for p in h21b two_seed; do for r in B3_behaviour B3_infraction; do $P $R/second_count.py count $TMPDIR/second.so $p $r $TMPDIR/$p-$r.jsonl; done; done   # about 10 minutes each
    ($P $R/second_count.py compare $TMPDIR/*-B3_*.jsonl; $P $R/second_count.py stored $TMPDIR/second.so) > $R/second_count.txt
"""
import ctypes
import json
import math
import re
import statistics
import sys
from pathlib import Path

import numpy as np
from scipy.stats import binomtest

REPO = Path(__file__).resolve().parents[3]
D61 = REPO / "results/h21/d61-d-interval-coverage"
POOLS, RIVALS, METRICS = ["h21b", "two_seed"], ["B3_behaviour", "B3_infraction"], ["rank_averaged", "top10"]
FOLDER = {"h21b": REPO / "results/h21/h21b", "two_seed": REPO / "results/h27"}
FILES = {"m23": "m23", "B3_behaviour": "b3_behaviour", "B3_infraction": "b3_infraction"}
SIMULATED, SHUFFLES, DRAWS = 400, 500, 2000


def base_pair(route):
    return re.sub(r"-s\d+$", "", route["pair"])


def pointer(array, kind):
    return array.ctypes.data_as(ctypes.POINTER(kind))


def pair_draws(n):
    """One count per pair: the pool itself, 2,000 draws of outer seed 0, then 2,000 of outer seed 1."""
    out = [[1] * n]
    for seed in (0, 1):
        for picks in np.random.default_rng(seed).integers(0, n, size=(DRAWS, n)).tolist():
            out.append([0] * n)
            for p in picks:
                out[-1][p] += 1
    return out


class Pool:
    def __init__(self, name):
        folder = FOLDER[name]
        records = [json.loads(line) for line in (folder / "routes.jsonl").read_text().splitlines()]
        success = {r["id"]: r["success"] for r in records if "success" in r}
        routes = [r for r in json.loads((folder / "manifest.json").read_text()) if r["id"] in success]
        self.pairs = sorted({base_pair(r) for r in routes})
        self.failing = [r for r in routes if not success[r["id"]]]
        self.ids = [r["id"] for r in self.failing]
        self.pair = [self.pairs.index(base_pair(r)) for r in self.failing]
        seeds = [r.get("seed") or int((re.findall(r"-s(\d+)$", r["base_id"]) or [24])[0]) for r in self.failing]
        self.by_seed = [[i for i, s in enumerate(seeds) if s == seed] for seed in sorted(set(seeds))]
        if name == "h21b":
            units = json.loads((REPO / "results/h21/rescore-final/h21b-check/score-seed0.json").read_text())["unit_sets"]["primary"]["units"]["h21b"]
        else:
            units = json.loads((REPO / "results/h27/read.json").read_text())["scores"]["units"]["h27"]
        self.rows = {row: [set(a["rollouts"]) for a in json.loads((folder / f"axes/{file}.json").read_text())["axes"]] for row, file in FILES.items()}
        assert len(self.pairs) == 100 and all(group <= set(self.ids) for row in self.rows.values() for group in row)
        draws = pair_draws(len(self.pairs))
        self.levels = {level: Level(self, level, units, draws) for level in ("route", "any")}

    def shuffles(self, seed, n):
        """n rows of places: the route at each place takes over every group of the route named there, within its seed."""
        rng, out = np.random.default_rng(seed), np.empty((n, len(self.ids)), dtype=np.int32)
        for row in out:
            for members in self.by_seed:
                row[members] = rng.permutation(np.array(members))
        return out

    def swapped(self, rival, bits):
        """D61's two swapped rows, as sets of routes, place by place."""
        moved = {r for r, p in zip(self.ids, self.pair) if bits[p]}
        places = max(len(self.rows["m23"]), len(self.rows[rival]))
        first, second = (self.rows[row] + [set()] * (places - len(self.rows[row])) for row in ("m23", rival))
        return [[(a - moved) | (b & moved) for a, b in zip(x, y)] for x, y in ((first, second), (second, first))]


class Level:
    """Items to count: failing routes, or (pair, side) with seed copies counted once."""

    def __init__(self, pool, name, units, draws):
        keys = [r["id"] if name == "route" else (base_pair(r), r["role"]) for r in pool.failing]
        items = list(dict.fromkeys(keys))
        pair_of = dict(zip(keys, pool.pair))
        self.item_of = np.array([items.index(k) for k in keys], dtype=np.int32)
        self.count = np.array([[d[pair_of[i]] for d in draws] for i in items], dtype=np.int16)
        members = [{k for k, r in zip(keys, pool.failing) if r["role"] == "pilot_slice" and u in r["practice_gaps"]} for u in units]
        self.unit = np.array([[i in m for i in items] for m in members], dtype=np.uint8)
        self.unit_size = np.ascontiguousarray((self.unit.astype(np.int64) @ self.count.astype(np.int64)).astype(np.int16))


def margins(lib, pool, level, row, shuffles):
    """(metric, draw): the row's score minus its null's median, and that median's order-statistic error."""
    held = np.array([[r in group for r in pool.ids] for group in row], dtype=np.uint8)
    n_items, n_draws = level.count.shape
    real, median, error = (np.empty((2, n_draws)) for _ in range(3))
    half, n = 1.96 * math.sqrt(len(shuffles)) / 2, len(shuffles)
    lib.margins(pointer(held, ctypes.c_uint8), len(row), len(pool.ids), pointer(shuffles, ctypes.c_int), n, pointer(level.item_of, ctypes.c_int), n_items,
                pointer(level.count, ctypes.c_int16), pointer(level.unit, ctypes.c_uint8), len(level.unit), pointer(level.unit_size, ctypes.c_int16), n_draws,
                math.floor(n / 2 - half), math.ceil(n / 2 + half), *(pointer(a, ctypes.c_double) for a in (real, median, error)))
    return real - median, error


def ends(x):
    ordered, out = sorted(x), []
    for share in (0.025, 0.975):
        at = share * (len(ordered) - 1)
        below = math.floor(at)
        out.append(ordered[below] + (at - below) * (ordered[below + 1] - ordered[below]))
    return out


def count(library, name, rival, target, last=SIMULATED):
    lib, pool = ctypes.CDLL(library), Pool(name)
    p, f = POOLS.index(name), RIVALS.index(rival)
    with open(target, "w") as out:
        for k in range(int(last)):
            bits = np.random.default_rng((61, p, f, k, 0)).integers(0, 2, size=100).tolist()
            rows, shuffles, cells = pool.swapped(rival, bits), pool.shuffles((61, p, f, k, 1), SHUFFLES), {}
            for level_name, level in pool.levels.items():
                (a, a_error), (b, b_error) = (margins(lib, pool, level, row, shuffles) for row in rows)
                for m, metric in enumerate(METRICS):
                    d = (a[m] - b[m]).tolist()
                    old = d[1:DRAWS + 1]
                    mean = math.fsum(old) / DRAWS
                    cells[f"{level_name} {metric}"] = {
                        "point": d[0], "interval": ends(old), "sd": math.sqrt(math.fsum((x - mean) ** 2 for x in old) / DRAWS),
                        "largest_median_se": float(max(a_error[m][:DRAWS + 1].max(), b_error[m][:DRAWS + 1].max())),
                        "identity_median_se": [float(a_error[m][0]), float(b_error[m][0])], "seed1": ends(d[DRAWS + 1:])}
            out.write(json.dumps({"pool": name, "rival": rival, "k": k, "swapped_pairs": sum(bits), "cells": cells}) + "\n")


def seven(cell):
    return [cell["point"], *cell["interval"], cell["sd"], cell["largest_median_se"], *cell["identity_median_se"]]


def holds(interval):
    return interval[0] <= 0 <= interval[1]


def compare(*files):
    stored = {(r["pool"], r["rival"], r["k"]): r for r in map(json.loads, (D61 / "records.jsonl").read_text().splitlines())}
    mine = {(r["pool"], r["rival"], r["k"]): r for file in files for r in map(json.loads, Path(file).read_text().splitlines())}
    assert mine.keys() <= stored.keys() and all(r["swapped_pairs"] == stored[key]["swapped_pairs"] for key, r in mine.items())
    gaps = [abs(x - y) for key, r in mine.items() for cell, c in r["cells"].items() for x, y in zip(seven(c), seven(stored[key]["cells"][cell]))]
    print(f"{len(mine)} of {len(stored)} records, {len(gaps)} numbers, largest difference {max(gaps):.1e}")
    print("Intervals that hold 0, of 400: outer pair draws of seed 0 (as stored), then of seed 1 with its exact 95% interval")
    for name in POOLS:
        for rival in RIVALS:
            for cell in next(iter(stored.values()))["cells"]:
                cells = [r["cells"][cell] for (p, f, _), r in mine.items() if (p, f) == (name, rival)]
                if not cells:
                    continue
                old, new = [holds(c["interval"]) for c in cells], [holds(c["seed1"]) for c in cells]
                ci = binomtest(sum(new), len(new)).proportion_ci(0.95, "exact")
                word = "overcovers" if ci.low > 0.95 else "undercovers" if ci.high < 0.95 else "not distinguishable from 0.95"
                print(f"{name} {rival} {cell}: {sum(old)}, {sum(new)} of {len(new)} [{ci.low:.4f}, {ci.high:.4f}] {word}; verdict differs on {sum(a != b for a, b in zip(old, new))}")


def stored_rows(library):
    """Rank-averaged: the stored rows' interval beside the 400 simulated ones, then H27's again without the one-route groups."""
    d60 = json.loads((REPO / "results/h21/d60-margin-d-interval/results.json").read_text())["pools"]
    records = [json.loads(line) for line in (D61 / "records.jsonl").read_text().splitlines()]
    print("\nStored rows beside the simulated pools, rank-averaged. Lean = middle of the interval minus the point")
    for name in POOLS:
        for rival in RIVALS:
            for level in ("route", "any"):
                cells = [r["cells"][f"{level} rank_averaged"] for r in records if (r["pool"], r["rival"]) == (name, rival)]
                widths, leans = [c["interval"][1] - c["interval"][0] for c in cells], [sum(c["interval"]) / 2 - c["point"] for c in cells]
                d = d60[name]["cells"][level]["rank_averaged"]["contrasts"][rival]["d"]
                width, lean = d["interval"][1] - d["interval"][0], sum(d["interval"]) / 2 - d["point"]
                flags = [text for text, off in (("WIDER THAN ALL", width > max(widths)), ("LEAN OUTSIDE ALL", not min(leans) <= lean <= max(leans))) if off]
                print(f"{name} {rival} {level}: width {width:.4f}, simulated {min(widths):.4f} to {max(widths):.4f}; "
                      f"lean {lean:+.4f}, simulated {min(leans):+.4f} to {max(leans):+.4f} {', '.join(flags)}".rstrip())
    lib, pool = ctypes.CDLL(library), Pool("two_seed")
    print("\nH27 two-seed, rank-averaged, outer seed 0, 2,000 shuffles on each of three streams: d with its interval, width and lean")
    for rival in RIVALS:
        for level_name, level in pool.levels.items():
            for label, smallest in (("as stored", 1), ("without one-route groups", 2)):
                reads = []
                for seed in (1, 2, 3):
                    shuffles = pool.shuffles(seed, DRAWS)
                    a, b = (margins(lib, pool, level, [g for g in pool.rows[row] if len(g) >= smallest], shuffles)[0][0] for row in ("m23", rival))
                    d = (a - b).tolist()
                    low, high = ends(d[1:DRAWS + 1])
                    reads.append((d[0], low, high, high - low, (low + high) / 2 - d[0]))
                point, low, high, width, lean = map(statistics.median, zip(*reads))
                spread = max(max(x) - min(x) for x in zip(*reads))
                print(f"{rival} {level_name}, {label}: {point:+.4f} [{low:+.4f}, {high:+.4f}], width {width:.4f}, lean {lean:+.4f} (medians; streams differ by {spread:.4f} at most)")
    for f, rival in enumerate(RIVALS):
        alone = [g for g in pool.rows[rival] if len(g) == 1]
        kept = sum(any(g in row for g in alone for row in pool.swapped(rival, np.random.default_rng((61, 1, f, k, 0)).integers(0, 2, size=100).tolist()))
                   for k in range(SIMULATED))
        print(f"{rival}: {len(alone)} one-route group; it is still a group of its own in {kept} of {SIMULATED} simulated pools")


if __name__ == "__main__":
    {"count": count, "compare": compare, "stored": stored_rows}[sys.argv[1]](*sys.argv[2:])
