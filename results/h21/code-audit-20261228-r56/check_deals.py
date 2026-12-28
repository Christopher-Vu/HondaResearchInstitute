"""Code audit r56, part 1: do run.py and second_read.py deal as D63's protocol says, and where can the two programs differ?

    OMP_NUM_THREADS=2 PYTHONPATH=src /opt/miniconda3/bin/python results/h21/code-audit-20261228-r56/check_deals.py > .../check_deals.txt

1. Every dealt unit of the five stored pools, rebuilt as a set of drives from the text. 2. Whether each distinct deal comes equally often.
3. Exact fractions on plain sets against all three programs. 4. Made-up pools with odd records, read by all three programs.
"""
import importlib.util
import json
import sys
import tempfile
from collections import Counter
from fractions import Fraction
from pathlib import Path
from statistics import median

import numpy as np
from scipy.stats import chi2

import own

D63 = own.RESULTS / "h21/d63-dealt-units-null"


def load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


run, second = load("r56_run", D63 / "run.py"), load("r56_second_read", D63 / "second_read.py")
KINDS = ("main", "matched", "wide")


def drives_of_units(table, dealt: np.ndarray) -> list[set]:
    """The drives that run.py's scorer puts in each unit of one deal."""
    unit_of_drive = np.append(dealt, run.NO_UNIT)[table.card]
    return [{d["id"] for d, u in zip(table.drives, unit_of_drive) if u == unit} for unit in range(len(table.units))]


def broken_rules(pool: own.Pool, kind: str, dealt: np.ndarray) -> list[str]:
    """The rules of the text that one deal breaks. `dealt` gives the unit of each of the pool's sorted pairs."""
    units, real = range(len(pool.units)), pool.unit
    wrong = [] if all((dealt == u).sum() == (real == u).sum() for u in units) else ["number of pairs"]
    if kind == "matched" and not all(np.array_equal(np.sort(pool.failing[dealt == u]), np.sort(pool.failing[real == u])) for u in units):
        wrong.append("number of drives")
    if kind != "wide" and not np.array_equal(dealt < 0, real < 0):
        wrong.append("a pair of no unit moved in")
    return wrong


def part_1() -> None:
    print("1. Deals of the two programs on the stored pools, 500 of each kind, against the text")
    for key in own.POOLS:
        pool, d62_pool = own.stored_pool(key), run.d62.Pool(key)
        table = run.Table(d62_pool.model, d62_pool.runs, d62_pool.units["primary"])
        labels, sizes, _ = second.read_pool(*second.POOLS[key])
        assert table.pairs == pool.pairs and table.units == pool.units and np.array_equal(table.labels, pool.unit)
        assert np.array_equal(labels, pool.unit) and np.array_equal(sizes, pool.failing)
        failing_twins = {d["id"] for d in pool.drives if d["failed"] and not d["unseen"]}
        found, rng = Counter(), np.random.default_rng(56)
        for kind in KINDS:
            for name, dealt in (("run.py", table.deal(kind, 500, rng)), ("second_read.py", second.deal(labels, sizes, kind, 500, rng))):
                for row in dealt:
                    found.update(f"{name} {kind}: {rule}" for rule in broken_rules(pool, kind, row))
                    if name == "run.py":
                        plain = [set().union(*(pool.behind[p] for p, u in zip(pool.pairs, row) if u == unit)) for unit in range(len(pool.units))]
                        held = drives_of_units(table, row)
                        found.update(["run.py: other drives in a unit"] * (held != plain) + ["run.py: a base twin in a unit"] * bool(set().union(*held) & failing_twins))
        seeds = Counter(int(n) for n in pool.failing[pool.unit >= 0])
        print(f"  {key}: units {len(pool.units)}, pairs in them {np.sum(pool.unit >= 0)}, outside {np.sum(pool.unit < 0)}, pairs by failing seeds {dict(sorted(seeds.items()))}, "
              f"rules broken: {dict(found) or 'none'}")


def part_2() -> None:
    print("2. Does every distinct deal come equally often? A made-up pool of 9 pairs in 3 units and 2 outside, 60,000 deals, chi-square p")
    unit, failing = np.array([0, 0, 1, 1, 2, 2, 0, 1, 2, -1, -1]), np.array([1, 1, 1, 2, 2, 2, 3, 3, 3, 1, 2])
    drives = [{"id": f"{p}-{s}", "pair": f"p{p:02d}", "unseen": True, "failed": True, "types": ["ABCZ"[u]]} for p, (u, n) in enumerate(zip(unit, failing)) for s in range(n)]
    pool = own.Pool(drives, {"a": [[[d["id"] for d in drives]]]}, list("ABC"))
    model = run.views.Model("toy", [{"id": d["id"], "pair": d["pair"], "practice_gaps": d["types"], "failed": True, "role": "pilot_slice"} for d in drives])
    table = run.Table(model, {"a": [[[d["id"] for d in drives]]]}, list("ABC"))
    assert np.array_equal(table.labels, unit) and np.array_equal(pool.unit, unit)
    for kind in KINDS:
        distinct = pool.structure(kind)["distinct"]
        words = []
        for name, deal in (("run.py", lambda rng: table.deal(kind, 60_000, rng)), ("second_read.py", lambda rng: second.deal(unit, failing.astype(float), kind, 60_000, rng)),
                           ("own.py", lambda rng: pool.deal(kind, 60_000, rng))):
            counts = np.unique(deal(np.random.default_rng([56, 2])), axis=0, return_counts=True)[1]
            missing = distinct - len(counts)
            statistic = ((counts - 60_000 / distinct) ** 2).sum() / (60_000 / distinct) + missing * 60_000 / distinct
            words.append(f"{name} {len(counts)} seen, p {chi2.sf(statistic, distinct - 1):.2f}")
        print(f"  {kind}: {distinct} distinct deals; " + "; ".join(words))


def exact(runs: list, units: list[set]) -> tuple[Fraction, Fraction]:
    """Both scores of one row on plain sets, in whole-number fractions."""
    ranked, top = [], []
    for places in runs:
        per_unit = [[Fraction(len(g & unit), len(g | unit)) for g in places] for unit in units]
        ranked.append(sum(sum(max(m[:k + 1]) for k in range(own.PLACES)) for m in per_unit) / (own.PLACES * len(units)))
        top.append(sum(map(max, per_unit)) / len(units))
    return median(ranked), median(top)


def part_3() -> None:
    print("3. Exact fractions on plain sets against the three programs, 10 deals of each kind and the real units, every row")
    for key in own.POOLS:
        pool, d62_pool = own.stored_pool(key), run.d62.Pool(key)
        table = run.Table(d62_pool.model, d62_pool.runs, d62_pool.units["primary"])
        labels, sizes, lists = second.read_pool(*second.POOLS[key])
        scored, rng, furthest, checked = {d["id"] for d in pool.drives}, np.random.default_rng([56, 3]), Counter(), 0
        dealt = np.vstack([pool.unit[None]] + [pool.deal(kind, 10, rng) for kind in KINDS])
        by = {"run.py": table.scores(dealt), "second_read.py": second.scores(dealt, sizes, lists), "own.py": pool.scores(dealt)}
        for row, runs in d62_pool.runs.items():
            places = [own.counted(r, scored) for r in runs]
            for i, deal in enumerate(dealt):
                units = [set().union(*(pool.behind[p] for p, u in zip(pool.pairs, deal) if u == unit)) for unit in range(len(pool.units))]
                for metric, value in zip(("rank_averaged", "top10"), exact(places, units)):
                    checked += 1
                    for name, found in by.items():
                        furthest[name] = max(furthest[name], abs(float(found[metric, row][i]) - float(value)))
        print(f"  {key}: {checked} scores, largest difference " + ", ".join(f"{name} {gap:.0e}" for name, gap in furthest.items()))


ODD = ("a null outcome", "a repeated group", "a group with no scored drive", "passing drives in a group", "unknown ids in a group", "more than ten groups")


def odd_pool(folder: Path, rng, odd: str | None) -> None:
    """A made-up pool of 14 pairs, 5 types and up to 4 seeds, some drives lost, with one kind of odd record."""
    entries, records = [], []
    for p in range(14):
        kind, often = "ABCDW"[p % 5], rng.random()
        for s in range(4):
            for unseen in (True, False):
                name = f"{p:02d}{s}{int(unseen)}"
                gaps = ["F2D_Wall" if kind == "W" else kind]
                entries.append({"id": name, "pair": f"q-{p}" + (f"-s{s}" if rng.random() < 0.9 else ""), "role": "pilot_slice" if unseen else "pilot_neighbourhood",
                                "practice_gaps": gaps if unseen else [], "neighbourhood_of": [] if unseen else gaps})
                if rng.random() < 0.93:
                    records.append({"id": name, "success": bool(rng.random() > (0.2 + 0.7 * often if unseen else 0.15))})
    if odd == ODD[0]:
        records[rng.integers(len(records))]["success"] = None
    failing = [r["id"] for r in records if r["success"] is False]
    (folder / "manifest.json").write_text(json.dumps(entries))
    (folder / "routes.jsonl").write_text("\n".join(map(json.dumps, records + [{"id": "lost", "status": "Failed"}])))
    for stem in ("caption", "b3_behaviour"):
        groups = [list(rng.choice(failing, rng.integers(1, len(failing) // 2), replace=False)) for _ in range(12 if odd == ODD[5] else 7)]
        if odd == ODD[1]:
            groups[3] = groups[1][::-1]
        if odd == ODD[2]:
            groups[2] = ["nobody"]
        if odd == ODD[3]:
            groups[0] += [r["id"] for r in records if r["success"]][:5]
        if odd == ODD[4]:
            groups[4] += ["nobody", "no one"]
        (folder / f"{stem}.json").write_text(json.dumps({"axes": [{"rollouts": g} for g in groups]}))


def three_reads(folder: Path):
    """Each program's units, pair sizes and scores on the real units and on one matched deal of the pool in `folder`."""
    read = run.real_pool.read
    model = read.load_pool(folder / "manifest.json", folder / "routes.jsonl")
    table = run.Table(model, {row: run.views.read_axes(folder / f"{row}.json") for row in ("caption", "b3_behaviour")},
                      run.views.unit_sets(run.views.units_rule(model)["admitted"], [])["primary"])
    pool = own.Pool(own.read_drives(folder), {row: own.read_runs(folder / f"{row}.json") for row in ("caption", "b3_behaviour")})
    second.FILES = {"caption": "caption", "b3_behaviour": "b3_behaviour"}
    labels, sizes, lists = second.read_pool(folder, folder, None)
    if not pool.units:
        return None
    dealt = np.vstack([pool.unit, pool.deal("matched", 5, np.random.default_rng(1))])
    out = {"run.py": (table.pairs, table.labels, table.scores(dealt) if len(table.pairs) == dealt.shape[1] else None),
           "own.py": (pool.pairs, pool.unit, pool.scores(dealt)), "second_read.py": (None, labels, second.scores(dealt, sizes, lists) if len(labels) == dealt.shape[1] else None)}
    return out


def same(a, b) -> bool:
    return np.array_equal(a[1], b[1]) and None not in (a[2], b[2]) and all(np.abs(a[2][k] - b[2][k]).max() < 1e-12 for k in a[2])


def part_4() -> None:
    print("4. Made-up pools with one kind of odd record, 200 of each: pools on which a program differs from own.py")
    for odd in (None, *ODD):
        rng, differ, pools = np.random.default_rng([56, 4]), Counter(), 0
        for _ in range(200):
            with tempfile.TemporaryDirectory() as name:
                odd_pool(Path(name), rng, odd)
                found = three_reads(Path(name))
            if found:
                pools += 1
                differ.update(name for name in ("run.py", "second_read.py") if not same(found[name], found["own.py"]))
        print(f"  {odd or 'nothing odd'}: of {pools} pools, run.py {differ['run.py']}, second_read.py {differ['second_read.py']}")


if __name__ == "__main__":
    part_1()
    part_2()
    part_3()
    part_4()
