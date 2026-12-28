"""D63's second reader, after the report: numpy only, nothing imported from the repository, own random streams.

    OMP_NUM_THREADS=2 /opt/miniconda3/bin/python results/h21/d63-dealt-units-null/second_read.py > results/h21/d63-dealt-units-null/second-read.txt

1. Every lead and all 192 shares of results.json again. 2. Each row alone in the main and the matched deal, and how often a matched deal gets a
main share of 0.05 or less (C2, for one row). 3. Made-up lists of another design than C3's, on the real units.
"""
import json
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
RESULTS = HERE.parents[1]
FRESH = RESULTS / "savio/f2d-h27"
POOLS = {"h21b": (RESULTS / "h21/h21b", RESULTS / "h21/h21b/axes", None), "s27_28": (RESULTS / "h27", RESULTS / "h27/axes", None),
         "s27_29": (FRESH / "res3", RESULTS / "h27/axes3", "s27-29"), "s30_31": (FRESH / "res-s30-31", FRESH / "axes-s30-31", "s30-31"),
         "s27_31": (FRESH / "res-s27-31all", FRESH / "axes-s27-31all", "s27-31")}
FILES = {"m23": "m23", "m40": "m40", "B3_infraction": "b3_infraction", "B3_behaviour": "b3_behaviour"}
KINDS, TRIES, LEVEL, TIE = ("main", "matched", "wide"), 10_000, 0.05, 1e-12
LIST_PAIRS, OWN_DEALS = 400, 499


def pair_name(name: str) -> str:
    head, _, seed = name.rpartition("-s")
    return head if head and seed.isdigit() else name


def admitted(drives: list[dict]) -> list[str]:
    tally = defaultdict(Counter)
    for d in drives:
        for name in d["practice_gaps"] if d["new"] else d["neighbourhood_of"]:
            tally[name].update({"n" if d["new"] else "twins": 1, "bad" if d["new"] else "bad twins": int(d["bad"])})
    return sorted(name for name, c in tally.items() if name != "F2D_Wall" and c["bad"] >= 5 and c["twins"]
                  and c["bad"] / c["n"] >= 1.5 * c["bad twins"] / c["twins"] - TIE)


def counted(groups: list, scored: set) -> list[frozenset]:
    return list(dict.fromkeys(frozenset(g) & scored for g in groups))[:10]


def read_pool(folder: Path, axes: Path, captions: str | None):
    """The unit of each failing pair (-1: none), its number of failing drives, and each list as (drives shared with each pair, group size)."""
    lines = [json.loads(line) for line in (folder / "routes.jsonl").read_text().splitlines()]
    bad = {r["id"]: not r["success"] for r in lines if "success" in r}
    drives = [{**e, "bad": bad[e["id"]], "new": e["role"] == "pilot_slice"} for e in json.loads((folder / "manifest.json").read_text()) if e["id"] in bad]
    units, behind, types = admitted(drives), defaultdict(set), defaultdict(set)
    for d in drives:
        if d["bad"] and d["new"]:
            behind[pair_name(d["pair"])].add(d["id"])
            types[pair_name(d["pair"])].update(d["practice_gaps"])
    assert all(len(found) == 1 for found in types.values()), "a failing pair has more than one type"
    pairs = sorted(behind)
    labels = np.array([units.index(*types[p]) if types[p] <= set(units) else -1 for p in pairs])
    paths = {row: axes / f"{stem}.json" for row, stem in FILES.items()}
    if captions:
        paths |= {"caption": RESULTS / f"h28/axes-{captions}.json", "caption_round2": RESULTS / f"h28/round2/axes-{captions}.json"}
    lists = {}
    for row, path in paths.items():
        data = json.loads(path.read_text())
        runs = [[a["rollouts"] for a in data["axes"]]] if "axes" in data else [run["axes"] for run in next(iter(data.values()))]
        places = [counted(run, set(bad)) for run in runs]
        lists[row] = [(np.array([[len(g & behind[p]) for p in pairs] for g in run], float), np.array([len(g) for g in run], float)) for run in places]
    return labels, np.array([len(behind[p]) for p in pairs], float), lists


def scores(dealt: np.ndarray, sizes: np.ndarray, lists: dict) -> dict:
    out, units = {}, range(dealt.max() + 1)
    for row, runs in lists.items():
        locked, top = [], []
        for shared, size in runs:
            per_unit = []
            for unit in units:
                mine = (dealt == unit).astype(float)
                both = mine @ shared.T
                best = np.maximum.accumulate(both / (size + (mine @ sizes)[:, None] - both), axis=1)
                per_unit.append(((best.sum(1) + (10 - best.shape[1]) * best[:, -1]) / 10, best[:, -1]))
            locked.append(np.mean([a for a, _ in per_unit], axis=0))
            top.append(np.mean([b for _, b in per_unit], axis=0))
        out["rank_averaged", row], out["top10", row] = np.median(locked, axis=0), np.median(top, axis=0)
    return out


def deal(labels: np.ndarray, sizes: np.ndarray, kind: str, tries: int, rng) -> np.ndarray:
    dealt, real = np.tile(labels, (tries, 1)), labels >= 0
    alike = {"main": [real], "wide": [real | True], "matched": [real & (sizes == n) for n in np.unique(sizes[real])]}[kind]
    for cards in map(np.flatnonzero, alike):
        dealt[:, cards] = labels[cards][np.argsort(rng.random((tries, len(cards))), axis=1)]
    return dealt


def share(null: np.ndarray, values) -> np.ndarray:
    return (len(null) - np.searchsorted(np.sort(null), np.asarray(values) - TIE) + 1) / (len(null) + 1)


def recount(key: str, stored: list[dict], real: dict, dealt: dict) -> list[float]:
    """Prints each share that gives another word than results.json, and returns how far each share lies from the stored one (z)."""
    apart = []
    for c in stored:
        a, b = (c["metric"], c["row"]), (c["metric"], c["rival"])
        lead = real[a][0] - real[b][0]
        assert abs(lead - c["lead"]["main"]["printed"]) < TIE
        for kind, found in dealt.items():
            mine, theirs = float(share(found[a] - found[b], lead)), c["lead"][kind]["share"]
            middle = (mine + theirs) / 2
            apart.append(abs(mine - theirs) / np.sqrt(max(middle * (1 - middle), TIE) * 2 / TRIES))
            if (mine <= LEVEL) != (theirs <= LEVEL):
                print(f"  another word: {key} {c['metric']} {c['row']} - {c['rival']}, {kind} deal, {mine:.4f} here, {theirs:.4f} stored")
    return apart


def made_up_runs(sizes: np.ndarray, runs: int, cuts: int, often_first: bool, blur: bool, rng) -> list:
    """Lists that keep the drives of a pair together and know no type. `often_first`: pairs that fail often tend to share a group."""
    out = []
    for _ in range(runs):
        place = rng.random(len(sizes)) * (0.6 if often_first else 1) - (sizes / sizes.max() if often_first else 0)
        groups = np.split(np.argsort(place), np.sort(rng.choice(np.arange(1, len(sizes)), cuts, replace=False)))
        shared = np.array([np.where(np.isin(np.arange(len(sizes)), g), sizes, 0) for g in groups])
        if blur:
            shared = np.where(rng.random(shared.shape) < 0.8, shared, np.floor(shared * rng.random(shared.shape)))
        shared = np.array(sorted((s for s in shared if s.any()), key=lambda s: -s.sum())[:10])
        out.append((shared, shared.sum(1)))
    return out


def made_up_rates(labels: np.ndarray, sizes: np.ndarray, often_first: bool, stream: list[int]) -> dict[str, float]:
    found = {"main": [], "matched": []}
    for i in range(LIST_PAIRS):
        rng = np.random.Generator(np.random.Philox([*stream, i]))
        lists = {"a": made_up_runs(sizes, 6, 9, often_first, False, rng), "b": made_up_runs(sizes, 1, 6, False, True, rng)}
        for kind, out in found.items():
            s = scores(np.vstack([labels, deal(labels, sizes, kind, OWN_DEALS, rng)]), sizes, lists)
            lead = s["rank_averaged", "a"] - s["rank_averaged", "b"]
            out.append(share(lead[1:], lead[0]) <= LEVEL)
    return {kind: float(np.mean(out)) for kind, out in found.items()}


def main() -> None:
    stored, apart, pools = json.loads((HERE / "results.json").read_text())["pools"], [], {}
    print(f"1. Leads and shares, {TRIES} deals of each kind")
    for number, (key, files) in enumerate(POOLS.items()):
        labels, sizes, lists = read_pool(*files)
        real, rng = scores(labels[None], sizes, lists), np.random.Generator(np.random.Philox([63, number]))
        dealt = {kind: scores(deal(labels, sizes, kind, TRIES, rng), sizes, lists) for kind in KINDS}
        pools[key] = labels, sizes, real, dealt
        apart += recount(key, stored[key]["cells"], real, dealt)
    print(f"  every lead equal within 1e-12; {len(apart)} shares, the furthest {max(apart):.1f} standard errors apart")
    print(f"2. Each row alone: deals of {TRIES} at or above its score in the main and the matched deal; its C2 rate")
    for key, (_, _, real, dealt) in pools.items():
        for metric, row in real:
            main_deal, matched = (dealt[kind][metric, row] for kind in ("main", "matched"))
            counts = [int(np.sum(d >= real[metric, row][0] - TIE)) for d in (main_deal, matched)]
            print(f"  {key:7s}{metric:14s}{row:15s}{counts[0]:5d} {counts[1]:5d}  {np.mean(share(main_deal, matched) <= LEVEL):.3f}")
    print(f"3. Made-up lists that know no type: rate of shares of 0.05 or less, {LIST_PAIRS} list pairs a pool, locked score")
    for often_first in (False, True):
        rates = {key: made_up_rates(labels, sizes, often_first, [64, number, often_first])
                 for number, (key, (labels, sizes, _, _)) in enumerate(pools.items())}
        print("  one list puts pairs that fail often together" if often_first else "  both lists know the route only")
        for kind in ("main", "matched"):
            print(f"    {kind:8s}" + ", ".join(f"{key} {r[kind]:.3f}" for key, r in rates.items()) + f"; all {np.mean([r[kind] for r in rates.values()]):.4f}")


if __name__ == "__main__":
    main()
