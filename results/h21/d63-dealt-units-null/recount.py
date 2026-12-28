"""A second count of D63's 26 main cells: plain Python, nothing imported from the repository, and its own random stream.

    /opt/miniconda3/bin/python results/h21/d63-dealt-units-null/recount.py > results/h21/d63-dealt-units-null/recount.txt

Per cell: the lead, then for the main and the matched deal the dealt mean and share here, the same from results.json, and how far the two shares lie
apart in standard errors of the difference (z).
"""
import json
import random
import re
from collections import defaultdict
from math import sqrt
from pathlib import Path
from statistics import mean, median

HERE = Path(__file__).resolve().parent
RESULTS = HERE.parents[1]
FRESH = RESULTS / "savio/f2d-h27"
TRIES, SEED = 10_000, 7
POOLS = {
    "h21b": (RESULTS / "h21/h21b", RESULTS / "h21/h21b/axes", None),
    "s27_28": (RESULTS / "h27", RESULTS / "h27/axes", None),
    "s27_29": (FRESH / "res3", RESULTS / "h27/axes3", "s27-29"),
    "s30_31": (FRESH / "res-s30-31", FRESH / "axes-s30-31", "s30-31"),
    "s27_31": (FRESH / "res-s27-31all", FRESH / "axes-s27-31all", "s27-31"),
}
FILES = {"m23": "m23", "m40": "m40", "B3_infraction": "b3_infraction", "B3_behaviour": "b3_behaviour"}


def outcomes(folder: Path) -> list[dict]:
    drives = {}
    for line in (folder / "routes.jsonl").read_text().splitlines():
        record = json.loads(line)
        if "success" in record:
            drives[record["id"]] = not record["success"]
    return [{"id": e["id"], "pair": re.sub(r"-s\d+$", "", e["pair"]), "new": e["role"] == "pilot_slice", "failed": drives[e["id"]],
             "types": e["practice_gaps"] if e["role"] == "pilot_slice" else e["neighbourhood_of"]}
            for e in json.loads((folder / "manifest.json").read_text()) if e["id"] in drives]


def units_of(drives: list[dict]) -> list[str]:
    tally = defaultdict(lambda: [0, 0, 0, 0])
    for d in drives:
        for name in d["types"]:
            tally[name][0 if d["new"] else 2] += d["failed"]
            tally[name][1 if d["new"] else 3] += 1
    return sorted(name for name, (bad, n, bad_twin, twin) in tally.items()
                  if name != "F2D_Wall" and bad >= 5 and twin and 2 * bad * twin >= 3 * bad_twin * n)


def first_ten(groups: list, scored: set) -> list[frozenset]:
    places = []
    for group in groups:
        group = frozenset(group) & scored
        if group not in places and len(places) < 10:
            places.append(group)
    return places


def runs_in(path: Path, scored: set) -> list[list[frozenset]]:
    data = json.loads(path.read_text())
    stored = [[axis["rollouts"] for axis in data["axes"]]] if "axes" in data else [run["axes"] for run in next(iter(data.values()))]
    return [first_ten(groups, scored) for groups in stored]


class Pool:
    def __init__(self, folder: Path, axes: Path, captions: str | None):
        drives, scored = outcomes(folder), set()
        scored.update(d["id"] for d in drives)
        units = units_of(drives)
        self.n_units, self.unit_of, self.behind = len(units), {}, defaultdict(set)
        for d in drives:
            if d["failed"] and d["new"] and d["types"][0] in units:
                self.unit_of[d["pair"]] = units.index(d["types"][0])
                self.behind[d["pair"]].add(d["id"])
        self.pairs = sorted(self.behind)
        self.size = {p: len(self.behind[p]) for p in self.pairs}
        paths = {row: axes / f"{stem}.json" for row, stem in FILES.items()}
        paths |= {"caption": RESULTS / f"h28/axes-{captions}.json"} if captions else {}
        self.lists = {row: [[(len(group), {p: len(group & self.behind[p]) for p in self.pairs}) for group in run] for run in runs_in(path, scored)]
                      for row, path in paths.items()}

    def score(self, row: str, unit_of: dict) -> float:
        units = [[p for p in self.pairs if unit_of[p] == u] for u in range(self.n_units)]
        per_run = []
        for run in self.lists[row]:
            total = 0.0
            for unit in units:
                size, best, places = sum(self.size[p] for p in unit), 0.0, []
                for group, shared in run:
                    both = sum(shared[p] for p in unit)
                    best = max(best, both / (group + size - both))
                    places.append(best)
                total += sum(places + [best] * (10 - len(places))) / 10
            per_run.append(total / self.n_units)
        return median(per_run)

    def deal(self, matched: bool, rng: random.Random) -> dict:
        alike = defaultdict(list)
        for p in self.pairs:
            alike[self.size[p] if matched else 0].append(p)
        dealt = {}
        for pairs in alike.values():
            units = [self.unit_of[p] for p in pairs]
            rng.shuffle(units)
            dealt |= dict(zip(pairs, units))
        return dealt


def main() -> None:
    stored, furthest = json.loads((HERE / "results.json").read_text())["pools"], 0.0
    print(f"{TRIES} deals of each kind, seed {SEED}. Per deal: mean and share here, mean and share in results.json, z")
    for key, files in POOLS.items():
        pool, rng = Pool(*files), random.Random(SEED)
        cells = [c for c in stored[key]["cells"] if c["metric"] == "rank_averaged" and c["row"] != "caption_round2"]
        real = {row: pool.score(row, pool.unit_of) for row in pool.lists}
        dealt = {kind: [{row: pool.score(row, unit_of) for row in pool.lists} for unit_of in (pool.deal(kind == "matched", rng) for _ in range(TRIES))]
                 for kind in ("main", "matched")}
        for c in cells:
            lead, text = real[c["row"]] - real[c["rival"]], ""
            for kind, tries in dealt.items():
                leads = [t[c["row"]] - t[c["rival"]] for t in tries]
                share, theirs = (sum(x >= lead - 1e-12 for x in leads) + 1) / (TRIES + 1), c["lead"][kind]["share"]
                both = (share + theirs) / 2
                z = (share - theirs) / sqrt(max(both * (1 - both), 1e-12) * 2 / TRIES)
                furthest = max(furthest, abs(z))
                text += f" | {kind} {mean(leads):+.4f} {share:.4f}, {c['lead'][kind]['dealt_mean']:+.4f} {theirs:.4f}, z {z:+.1f}"
            print(f"{key:7s}{c['row']:14s}- {c['rival']:14s}{lead:+.4f} (gap {abs(lead - c['lead']['main']['printed']):.0e}){text}")
    print(f"furthest apart: z {furthest:.1f} over 52 shares")


if __name__ == "__main__":
    main()
