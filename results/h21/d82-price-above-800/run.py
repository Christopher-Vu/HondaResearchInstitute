"""D82 (post hoc): the price of a clean "no lead" for captions against a nested list above 800 failing pairs. On made-up pools only.

Plan docs/research/experiments/d82-price-above-800/protocol.md (bc82c3c8), committed before this file. D79's two programs count every cell, unchanged:
this file gives them the sizes, runs their own parts and reads their own counts. It opens what those programs open, D79's stored results, and no
drive file of any pool.

    export OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 PYTHONPATH=src; D=results/h21/d82-price-above-800
    python $D/run.py first FOLDER 0     # and 1, side by side: D79's first program, 800 pairs, the check, then the new sizes
    python $D/run.py second FOLDER      # D79's second program on two processes, in the same order
    python $D/run.py write FOLDER       # results.json, which names the cell of the break test, and the tables
    python $D/run.py again FOLDER 0     # and 1: the break test, then write again
    python $D/run.py read               # the tables from results.json

FOLDER lies outside the repository and holds one file a part.
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import sys
from multiprocessing import Pool as Workers
from pathlib import Path
from unittest.mock import patch

import numpy as np

HERE = Path(__file__).resolve().parent
D79 = HERE.parent / "d79-nested-lists-like-the-real-ones"
RESULTS = HERE / "results.json"


def module_at(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


first = module_at("d82_d79_run", D79 / "run.py")
second = module_at("d82_d79_second", D79 / "second.py")
d78, d77, d76, d63 = first.d78, first.d77, first.d76, first.d63

CHECKED, NEW_SIZES, DESIGNS = 800, (1000, 1200, 1600), (1, 6)  # 2,400 dropped before any of its counts, for the budget (plan, change 1)
SIZES = (CHECKED, *NEW_SIZES)
FORMS = {listing: own for listing, own in zip(d78.LISTINGS, (second.ONE_CUT, second.NESTED))}  # the first program's names, the second's
OTHER_NUMBERS = tuple([82, n] for n in range(11, 15))

# The second program makes its cells from D78's second grid and its own sizes, so both get D79's sizes and D82's.
second.d78.GRID = {seeds: tuple(sorted({*sizes, *SIZES})) for seeds, sizes in second.d78.GRID.items()}
second.PRICE_SIZES = {seeds: tuple(sorted({*sizes, *SIZES})) for seeds, sizes in second.PRICE_SIZES.items()}


def stored_first() -> dict:
    return json.loads(first.RESULTS.read_text())["part_2"]["price"]


def stored_second() -> dict:
    return json.loads(second.OUT.read_text())["cells"]


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


# ---------------------------------------------------------------- running D79's own parts, smallest size first

def pipelined(plants: list[list], counts: list[list]) -> list[list]:
    """The plantings of a size, then its counts together with the plantings of the next size."""
    return [plants[0], *([*count, *plant] for count, plant in zip(counts, plants[1:])), counts[-1], []]


def first_stages(sizes: tuple) -> list[list[str]]:
    parts = lambda of, pairs: [part for seeds in DESIGNS for part in of(seeds, pairs)]
    return pipelined([parts(d78.plant_parts, pairs) for pairs in sizes], [parts(d78.count_parts, pairs) for pairs in sizes])


def names_of(pairs: int) -> list[str]:
    return [f"{seeds}|{pairs}" for seeds in DESIGNS]


def second_stages(sizes: tuple) -> list[list[tuple]]:
    made = second.stages()
    parts = lambda stage, pairs: [part for part in made[stage] if part[1] in names_of(pairs)]
    return pipelined([parts("curves of the price", pairs) for pairs in sizes], [parts("price", pairs) for pairs in sizes])


def differences(mine, old, where: str = "") -> list[str]:
    """Where D78's `same_numbers` fails: every count exactly, every other number to 0.000000000001."""
    if isinstance(old, dict):
        return [gap for key, value in old.items() for gap in differences(mine[key], value, f"{where}/{key}")]
    if isinstance(old, list) and len(mine) == len(old):
        return [gap for n, (one, other) in enumerate(zip(mine, old)) for gap in differences(one, other, f"{where}/{n}")]
    return [] if d78.same_numbers(mine, old) else [f"{where}: {mine} here, {old} in D79"]


def check_at_800(folder: Path, program: str) -> dict:
    """Every number of the two 800-pair cells beside D79's stored ones."""
    if program == "first":
        found = {d77.title((seeds, 10), CHECKED): first.d78.size_reading(folder, seeds, CHECKED) for seeds in DESIGNS}
        stored = {where: stored_first()["sizes"][where] for where in found}
    else:
        found = {name: second.cell_counts(folder, name) for name in names_of(CHECKED)}
        stored = {name: stored_second()[name] for name in found}
    gaps = differences(found, stored)
    return {"holds": not gaps, "differences": gaps[:50], "number_of_differences": len(gaps)}


def stop_unless_it_holds(folder: Path, program: str) -> None:
    found = check_at_800(folder, program)
    (folder / f"check-800-{program}.json").write_text(json.dumps(found, indent=1) + "\n")
    if not found["holds"]:
        sys.exit(f"the {program} program does not give D79's counts at 800 pairs, so nothing further runs")


def run_first(folder: Path, half: int) -> None:
    d77.run_stages(folder, half, first_stages((CHECKED,)))
    stop_unless_it_holds(folder, "first")
    d77.run_stages(folder, half, first_stages(NEW_SIZES))


def run_second(folder: Path, sizes: tuple) -> None:
    with Workers(2) as workers:
        for stage in second_stages(sizes):
            missing = [(folder, part) for part in stage if not (folder / (" ".join(part) + ".npz")).exists()]
            for done in workers.imap_unordered(second.work, missing):
                print(done, flush=True)


def both_second(folder: Path) -> None:
    run_second(folder, (CHECKED,))
    stop_unless_it_holds(folder, "second")
    run_second(folder, NEW_SIZES)


def again(folder: Path, half: int) -> None:
    """The break test: one cell of the first program with streams that start with 82."""
    seeds, pairs = json.loads(RESULTS.read_text())["break_test"]["cell"]
    first.PRICE = OTHER_NUMBERS
    (folder / "again").mkdir(exist_ok=True)
    d77.run_stages(folder / "again", half, [d78.plant_parts(seeds, pairs), d78.count_parts(seeds, pairs), []])


# ---------------------------------------------------------------- the reading

def counted_sizes(folder: Path) -> list[int]:
    """The sizes whose parts are all there in both programs."""
    done = lambda pairs: (all(d77.file_of(folder, part).exists() for stage in first_stages((pairs,)) for part in stage)
                          and all((folder / (" ".join(part) + ".npz")).exists() for stage in second_stages((pairs,)) for part in stage))
    return [pairs for pairs in SIZES if done(pairs)]


def second_six(cells: dict, own: str, way: str = "as it is") -> list[int]:
    """The second program's six deciding counts of one form, as its `price_of` reads them: clean at the three strengths, then the lead of 0.05 found."""
    count = lambda strength, goal, what: cells[second.d78.column(own, strength, goal)].get(way, {}).get(what, 0)
    return [*(count(s, 0.0, "clean") for s in second.STRENGTHS), *(count(s, 0.05, "captions") for s in second.STRENGTHS)]


def n_and_mark(counts: dict, moved: dict) -> dict:
    """N over D79's sizes and D82's, each design's own N, and the mark `at the line`: a count from 775 to 824 at N or below it that, read the
    other way, gives another N (D78's test, with N in the place of its word), or another N with the leads moved."""
    n = d78.smallest_size(counts)
    with patch.object(d78, "price_word", lambda pairs: pairs):
        turns = d78.price_on_the_line(counts)
    return {"N": n, "N_by_design": {design[0]: d78.smallest_size({design: sizes}) for design, sizes in counts.items()}, "N_moved": d78.smallest_size(moved),
            d78.AT_LINE: bool(turns or n != d78.smallest_size(moved))}


def merged_first(found: dict, form: int, key: str) -> dict:
    """design -> pairs -> six: D79's stored counts below 800, then D82's."""
    stored = stored_first()["forms"][d78.LISTINGS[form]]["deciding_counts" + ("_moved" if key == "d76_moved" else "")]
    mine = d78.deciding_counts(d78.price_tables(found, form, key))
    return {design: {**{int(pairs): six for pairs, six in stored[d77.title(design)].items() if int(pairs) < CHECKED}, **mine[design]} for design in mine}


def merged_cells(found: dict) -> dict:
    """name -> cell of the second program: D79's stored ones below 800, then D82's."""
    below = {name: cell for name, cell in stored_second().items() if name.split("|")[0] in map(str, DESIGNS) and "|" in name and int(name.split("|")[1]) < CHECKED}
    return below | found


def merged_second(found: dict, own: str, way: str) -> dict:
    cells = merged_cells(found)
    return {(seeds, 10): {int(name.split("|")[1]): second_six(cell["leads"], own, way) for name, cell in sorted(cells.items(), key=lambda one: int(one[0].split("|")[1]))
                          if name.startswith(f"{seeds}|")} for seeds in DESIGNS}


def own_reading_of_second(found: dict, own: str) -> int | None:
    """The second program's own `price_of`, over the sizes that are there."""
    cells = merged_cells(found)
    sizes = {seeds: tuple(sorted(int(name.split("|")[1]) for name in cells if name.startswith(f"{seeds}|"))) for seeds in DESIGNS}
    with patch.object(second, "PRICE_SIZES", sizes):
        return min((n for n in (second.price_of(cells, own, seeds) for seeds in DESIGNS) if n), default=None)


def interval(count: int, tries: int) -> dict:
    low, high = d63.interval(count, tries)
    return {"count": count, "tries": tries, "interval": [low, high], "side": "above 800" if low > 0.8 else "below 800" if high < 0.8 else "holds 800"}


def beside_first(one: dict, form: int) -> dict:
    """What the plan prints beside the price at one size and design, first program."""
    cells, cell = one["cells"], one["d76"][form]
    same = cells[d78.name_of(form, 2, 0)]
    return {"six": d76.successes(cell, "review"), "intervals": [interval(count, d78.TRIES) for count in d76.successes(cell, "review")],
            "covered": d76.covered(cell), "lowest_covered": min(d76.covered(cell)), "found_0.05": [part["found"] for part in cell["lead"]],
            "named_at_60": {"as_is": same["as_is"], "moved": same["moved"], d78.LEANS: d78.leans(same["as_is"])},
            "spread_at_60": same["spread"], "half_width_at_60": same["half_width"], "mean_lead_at_60": same["mean_lead"]}


def beside_second(cells: dict, own: str) -> dict:
    six, column = second_six(cells, own), lambda s, goal: cells[second.d78.column(own, s, goal)]
    covered = [column(s, goal)["covered"] for goal in (0.0, 0.05) for s in second.STRENGTHS]
    same = column(0.6, 0.0)
    return {"six": six, "intervals": [interval(count, same["tries"]) for count in six], "covered": covered, "lowest_covered": min(covered),
            "found_0.05": six[3:], "named_at_60": {"as_is": {key: same["as it is"][key] for key in ("captions", "tree")}, "moved": {key: same["moved"][key] for key in ("captions", "tree")},
                                                  d78.LEANS: second.d78.leans(same, "as it is")}, "spread_at_60": same["spread"], "half_width_at_60": same["half"], "mean_lead_at_60": same["mean"]}


def word_of(n_first: int | None, n_second: int | None, largest: int) -> str:
    if n_first == n_second:
        return f"N = {n_first:,}" if n_first else f"no N up to {largest:,}"
    return "the programs differ: N = " + " and ".join(f"{n:,}" if n else "none" for n in (n_first, n_second))


def coverage_word_second(by_size: dict, n: int | None, designs: list[int]) -> dict:
    where = [(seeds, n) for seeds in designs] if n else [(seeds, max(by_size)) for seeds in DESIGNS]
    lowest = min(by_size[pairs][seeds]["second"]["lowest_covered"] for seeds, pairs in where if pairs in by_size)
    return {"word": d78.KEEPS if lowest >= second.d78.COVERED else d78.KEEPS_NOT, "lowest": lowest}


def break_cell(reading: dict, by_size: dict) -> list[int]:
    """The nested list's cell on which the word turns: the design and size that give N (of two, the one nearer the bar), or without N the
    largest size with the design whose smallest deciding count is highest."""
    n, own = reading["N"], reading["N_by_design"]
    if n:
        return min(([seeds, n] for seeds in DESIGNS if own[seeds] == n), key=lambda cell: min(by_size[n][cell[0]]["first"]["six"]))
    largest = max(by_size)
    return max(([seeds, largest] for seeds in DESIGNS), key=lambda cell: min(by_size[largest][cell[0]]["first"]["six"]))


def read_break_test(folder: Path, cell: list[int], by_size: dict) -> dict | None:
    seeds, pairs = cell
    place = folder / "again"
    if not all(d77.file_of(place, part).exists() for part in [*d78.plant_parts(seeds, pairs), *d78.count_parts(seeds, pairs)]):
        return None
    form = d78.LISTINGS.index(d78.NESTED)
    six = d76.successes(d78.size_reading(place, seeds, pairs)["d76"][form], "review")
    before = by_size[pairs][seeds]["first"]["six"]
    crosses = (min(six) >= d76.ENOUGH) != (min(before) >= d76.ENOUGH)
    return {"six": six, "intervals": [interval(count, d78.TRIES) for count in six], "six_before": before, "marks": ["hangs on the random numbers"] * crosses}


def kept_tries(folder: Path) -> dict:
    """The first two tries at 800 pairs of both programs, for the test."""
    out = {}
    for seeds in DESIGNS:
        out[f"first {seeds}|{CHECKED}"] = d77.loaded(folder, d78.count_parts(seeds, CHECKED)[0])["leads"][:2].tolist()
        out[f"second {seeds}|{CHECKED}"] = second.d77.load(folder, f"try {seeds}|{CHECKED} 0")["leads"][:2].tolist()
    return out


def write(folder: Path) -> None:
    checks = {program: json.loads((folder / f"check-800-{program}.json").read_text()) for program in ("first", "second")}
    if not all(one["holds"] for one in checks.values()):
        sys.exit("the check at 800 pairs did not hold, so nothing is read")
    sizes = counted_sizes(folder)
    found_first = {(seeds, 10): {pairs: d78.size_reading(folder, seeds, pairs) for pairs in sizes} for seeds in DESIGNS}
    found_second = {name: second.cell_counts(folder, name) for pairs in sizes for name in names_of(pairs)}
    forms, by_size = {}, {}
    for form, listing in enumerate(d78.LISTINGS):
        own = FORMS[listing]
        readings = {"first": n_and_mark(merged_first(found_first, form, "d76"), merged_first(found_first, form, "d76_moved")),
                    "second": n_and_mark(merged_second(found_second, own, "as it is"), merged_second(found_second, own, "moved"))}
        readings["second"]["N_by_its_own_reading"] = own_reading_of_second(found_second, own)
        by_size[listing] = {pairs: {seeds: {"first": beside_first(found_first[(seeds, 10)][pairs], form), "second": beside_second(found_second[f"{seeds}|{pairs}"]["leads"], own)}
                                    for seeds in DESIGNS} for pairs in sizes}
        for pairs in sizes:
            for seeds, both in by_size[listing][pairs].items():
                together = [a + b for a, b in zip(both["first"]["six"], both["second"]["six"])]
                both["together"] = {"six": together, "intervals": [interval(count, 2 * d78.TRIES) for count in together]}
        n1, n2 = readings["first"]["N"], readings["second"]["N"]
        table = d78.price_tables(found_first, form)
        with patch.object(d78, "READ_AT", tuple(sizes)):
            coverage = d78.coverage_reading(table, n1)
        forms[listing] = {"word": word_of(n1, n2, max(sizes)), "price_word_of_d78": sorted({d78.price_word(n1), d78.price_word(n2)}),
                          "marks": [d78.AT_LINE] * any(one[d78.AT_LINE] for one in readings.values()), "readings": readings,
                          "coverage": {"first": coverage, "second": coverage_word_second(by_size[listing], n2, [s for s, n in readings["second"]["N_by_design"].items() if n == n2])}}
    nested = d78.NESTED
    cell = break_cell(forms[nested]["readings"]["first"], by_size[nested])
    broken = read_break_test(folder, cell, by_size[nested])
    if broken and broken["marks"]:
        forms[nested]["marks"] += broken["marks"]
    result = {"plan": "docs/research/experiments/d82-price-above-800/protocol.md", "plan_commit": "bc82c3c8", "label": "post hoc, on made-up pools only",
              "programs": {"first": sha(D79 / "run.py"), "second": sha(D79 / "second.py"), "this": sha(Path(__file__))},
              "sizes": {"counted": sizes, "not reached in budget": [pairs for pairs in SIZES if pairs not in sizes]}, "check_at_800": checks,
              "forms": forms, "by_size": by_size, "break_test": {"cell": cell, "streams": OTHER_NUMBERS, "counts": broken}, "kept_tries": kept_tries(folder)}
    RESULTS.write_text(json.dumps(result, default=lambda value: value.tolist()) + "\n")
    print(tables(json.loads(RESULTS.read_text())))


# ---------------------------------------------------------------- the tables

def tables(result: dict) -> str:
    sizes, out = result["sizes"]["counted"], []
    for listing, one in result["forms"].items():
        out.append(f"## {listing}: {one['word']} {', '.join(one['marks'])} ({' / '.join(one['price_word_of_d78'])})\n\n" + json.dumps(one["readings"]))
        rows = []
        for seeds in DESIGNS:
            cells = [result["by_size"][listing][str(pairs)][str(seeds)] for pairs in sizes]
            for what, get in (("clean at 60%", lambda c, p: c[p]["six"][2]), ("smallest of six", lambda c, p: min(c[p]["six"])), ("lowest covered", lambda c, p: c[p]["lowest_covered"]),
                              ("found 0.05 at 60%", lambda c, p: c[p]["six"][5]), ("named captions/tree at 60%", lambda c, p: "{captions}/{tree}".format(**c[p]["named_at_60"]["as_is"])),
                              ("spread, half width at 60%", lambda c, p: f"{c[p]['spread_at_60']:.4f}, {c[p]['half_width_at_60']:.4f}")):
                rows.append([f"{seeds} seed(s)", what, *(f"{get(c, 'first')}, {get(c, 'second')}" for c in cells)])
            rows.append([f"{seeds} seed(s)", "60% clean, both (of 2,000)", *(str(c["together"]["six"][2]) for c in cells)])
        out.append(d76.markdown(["Design", "Count", *(f"{pairs:,}" for pairs in sizes)], rows))
        out.append("coverage: " + json.dumps(one["coverage"]))
    out.append("break test: " + json.dumps(result["break_test"]))
    return "\n\n".join(out)


def main(part: str, folder: str = "", which: str = "0") -> None:
    if part == "read":
        print(tables(json.loads(RESULTS.read_text())))
        return
    place = Path(folder).resolve()
    if not folder or place.is_relative_to(HERE.parents[2]):
        sys.exit("name a folder outside the repository for the parts")
    place.mkdir(parents=True, exist_ok=True)
    commands = {"first": lambda: run_first(place, int(which)), "second": lambda: both_second(place), "again": lambda: again(place, int(which)), "write": lambda: write(place)}
    if part not in commands:
        sys.exit(__doc__)
    commands[part]()


if __name__ == "__main__":
    main(*sys.argv[1:])
