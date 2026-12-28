"""D67, second part (post hoc): the numbers of wasted places that the grid left out, H29's shape, and why the rule names a winner without a link.

Protocol docs/research/experiments/d67-rule-by-pool-size/protocol.md, "Second part", committed before this file. Pools, lists and words are run.py's.

    OMP_NUM_THREADS=1 PYTHONPATH=src python results/h21/d67-rule-by-pool-size/second.py ROW    # 0 to 12, adds its counts to second.json
    ... second.py read                                                                         # the tables and the words
"""
from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
RESULTS = HERE / "second.json"
spec = importlib.util.spec_from_file_location("d67_first_part", HERE / "run.py")
first = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = first
spec.loader.exec_module(first)

SHAPES = [*first.GRID, *((5, 16 * c, 340 * c, 6, c) for c in (1, 2, 4, 8))]
KINDS = {"nothing": False, "routes": True}
NO_LINK = [f"{kind} {peels}" for kind in KINDS for peels in range(4)]
OLD = {"nothing 0": "A", "nothing 3": "B", "routes 0": "C", "routes 3": "D", "E": "E"}
COLUMNS = {**{f"{kind} {peels}": (0, 0, routes, peels) for kind, routes in KINDS.items() for peels in range(4)},
           "E": first.COLUMNS["E"], "F, 0 peels": (0.3, 0.3, True, 0), "F, 1 peel": (0.3, 0.3, True, 1)}
COUNTS = ("as it is", "without the shift", "without both")
WORDS = {"above 0": 0, "below 0": 1}


def one_try(row: int, attempt: int) -> dict:
    model, units = first.made_up_pool(np.random.default_rng([67, 3, row, attempt]), *SHAPES[row])
    pool, rows, found = first.read.weighted(model), {}, {}
    for number, (column, made) in enumerate(COLUMNS.items()):
        stream = [67, 4, row, list(first.COLUMNS).index(OLD[column]), attempt] if column in OLD else [67, 5, row, number, attempt]
        captions, rival = first.both_lists(model, np.random.default_rng(stream), made)
        rows |= {f"{column} captions": captions, f"{column} rival": [rival]}
        scores = [first.views.model_row_scores(*pool, runs, units)[first.d63.LOCKED]["score"] for runs in (captions, [rival])]
        lead = scores[0] - scores[1]
        found[column] = {"lead": float(lead[0]), "shift": float(lead[1:].mean() - lead[0]), "interval": first.views.contrast(*scores)["interval"]}
    table = first.d63.Table(pool[0], rows, units)
    dealt = table.scores(table.deal(first.d63.MAIN, first.DEALS, np.random.default_rng([67, 6, row, attempt])))
    for column, cell in found.items():
        cell["chance"] = float(np.mean(dealt[first.d63.LOCKED, f"{column} captions"] - dealt[first.d63.LOCKED, f"{column} rival"]))
        cell["words"] = [first.d62.lead_word([end - moved for end in cell["interval"]])
                         for moved in (0, cell["shift"], cell["shift"] + cell["chance"])]
    return found


def row_counts(row: int) -> dict:
    tries = first.side_by_side(one_try, [(row, attempt) for attempt in range(first.TRIES)])
    return {column: {**{count: [sum(t[column]["words"][n] == word for t in tries) for word in WORDS] for n, count in enumerate(COUNTS)},
                     **{name: float(np.mean([t[column][name] for t in tries])) for name in ("lead", "shift", "chance")}} for column in COLUMNS}


def check_first_part(row: int, found: dict) -> None:
    """A to E keep their pools and lists, so their counts must be the first part's."""
    before = json.loads(first.RESULTS.read_text()).get(str(row))
    for column, old in OLD.items():
        if before and found[column]["as it is"] != [before[old]["captions"], before[old]["rival"]]:
            sys.exit(f"row {row}, column {old}: the first part's counts do not come out again")


def by_size(found: dict, shapes: range, columns: list[str]) -> str:
    return first.more_routes([{column: first.fair(sum(found[str(row)][column]["as it is"])) for column in columns} for row in shapes])


def cause(found: dict) -> str:
    left = {first.fair(sum(found[str(row)][column]["without both"])) for row in range(len(SHAPES)) for column in NO_LINK}
    return "the two parts do not explain it" if "not fair" in left else "the two parts explain it"


def tables(found: dict) -> str:
    lines = ["| Types, pairs, failing | Column | As it is | Without the shift | Without both | Lead | Shift | Chance level |", "|---|---|---|---|---|---:|---:|---:|"]
    for row, (units, pairs, failing, *_) in enumerate(SHAPES):
        for column in COLUMNS:
            cell = found[str(row)][column]
            lines.append(f"| {units}, {pairs}, {failing} | {column} | " + " | ".join(f"{a}, {b}" for a, b in (cell[count] for count in COUNTS))
                         + f" | {cell['lead']:+.4f} | {cell['shift']:+.4f} | {cell['chance']:+.4f} |")
    words = {}
    for types, shapes in ((7, range(4)), (5, range(9, 13)), (2, range(4, 8))):
        for peels in range(4):
            for name, columns in (("both kinds", [f"{kind} {peels}" for kind in KINDS]), *((kind, [f"{kind} {peels}"]) for kind in KINDS)):
                words[types, peels, name] = by_size(found, shapes, columns)
    lines += ["", "| Types | Peels | Both kinds | Lists that follow nothing | Lists that follow routes |", "|---:|---:|---|---|---|"]
    lines += [f"| {types} | {peels} | " + " | ".join(words[types, peels, name] for name in ("both kinds", *KINDS)) + " |"
              for types in (7, 5, 2) for peels in range(4)]
    in_all = "it depends on the lists" if len(set(words.values())) > 1 else next(iter(words.values()))
    return "\n".join([*lines, "", f"more routes, in all: {in_all}", f"the cause: {cause(found)}"])


def main(part: str) -> None:
    found = json.loads(RESULTS.read_text()) if RESULTS.exists() else {}
    if part == "read":
        print(tables(found))
        return
    found[part] = row_counts(int(part))
    check_first_part(int(part), found[part])
    RESULTS.write_text(json.dumps(found) + "\n")


if __name__ == "__main__":
    main(sys.argv[1])
