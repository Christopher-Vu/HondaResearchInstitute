"""D66 (post hoc for the test pools): five checks of Finding 1 on the three test pools, for whoever holds Chris's group files.

Protocol docs/research/experiments/d66-test-pool-checks/protocol.md (37f1aa7c), committed before this file and changed by a second reader before
any run on a test pool. Every check is an earlier program's own code, imported. This file writes nothing, opens no description, and prints totals
only: no route, group name or failure type.

    OMP_NUM_THREADS=2 PYTHONPATH=src python results/h21/d66-test-pool-checks/run.py HRI_TFPP_CLONE HRI_DEV_CLONE
"""
from __future__ import annotations

import importlib.util
import json
import os
import sys
from collections import Counter
from math import factorial, prod
from pathlib import Path
from unittest.mock import patch

import numpy as np

REPO = Path(__file__).resolve().parents[3]
_spec = importlib.util.spec_from_file_location("d66_d63_run", REPO / "results/h21/d63-dealt-units-null/run.py")
d63 = importlib.util.module_from_spec(_spec)
sys.modules[_spec.name] = d63
_spec.loader.exec_module(d63)
d62, real_pool, views, Stop = d63.d62, d63.real_pool, d63.views, d63.GateFailed
read, first_distinct = real_pool.read, views.first_distinct
r37 = d62.load_module("d66_r37", REPO / "results/h21/code-audit-20261224-r37/score_r37.py")

FAIR = 0.025
TRIES, FIRST = 1000, 200  # note of 2026-12-29 in the protocol: 1,000 tries, and the count of the plan's first 200 beside it
ROW, RIVAL = "caption", "B3_behaviour"
LINES = ("random captions, the rival's list with its routes shuffled", "both real lists, dealt units")


def test_pools(tfpp: Path, dev: Path) -> dict[str, tuple[dict, str]]:
    """Each pool's files, and its line in docs/research/comparison-table.md."""
    manifest, savio = REPO / "configs/rollout/f2d-test-simlingo.manifest.json", tfpp / "results/savio"
    uniad = dev / "results/savio/f2d-views/uniad-test-final-20261122-1744"
    return {
        "SimLingo": ({"manifest": manifest, "routes": savio / "f2d-test-simlingo/routes.jsonl", ROW: savio / "f2d-views/caption-c/axes.json",
                      RIVAL: savio / "f2d-dev/simlingo/sprint/a3/b3_behaviour.json"},
                     "1185 routes, 357 failing, 7 units, 0.169 vs 0.131, +0.038 [0.006, 0.077]"),
        "TF++": ({"manifest": manifest, "routes": savio / "f2d-test-tfpp/routes.jsonl", "keep": savio / "f2d-views/caption-d/routes.txt",
                  ROW: savio / "f2d-views/caption-d/axes.json", RIVAL: savio / "f2d-heldout/tfpp/b3_behaviour.json"},
                 "1071 routes, 230 failing, 6 units, 0.169 vs 0.066, +0.103 [0.033, 0.143]"),
        "UniAD": ({"manifest": uniad / "manifest.json", "routes": uniad / "merge/routes.jsonl", "keep": uniad / "caption/routes-uniad.txt",
                   ROW: uniad / "caption/axes.json", RIVAL: uniad / "rows/b3_behaviour.json"},
                  "1198 routes, 837 failing, 2 units, 0.077 vs 0.029, +0.048 [0.010, 0.114]"),
    }


def opened(path: Path, reader):
    """A file through an earlier program's reader. The reason names the file and nothing in it."""
    try:
        return reader(path)
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        raise Stop(f"{path} is missing or does not have the shape that the plan gives for it") from None


def groups(path: Path, known: set[str], reader=views.read_axes) -> list:
    runs = opened(path, reader)
    strangers = {route for run in runs for group in run for route in group} - known
    if strangers:
        raise Stop(f"{path} names {len(strangers)} routes that the pool's manifest does not have")
    return runs


def places(runs: list, scored: set[str]) -> list[list[list[str]]]:
    """The places that view_score.py counts: a run's first ten distinct groups, cut to the scored routes after that."""
    return [[sorted(group & scored) for group in first_distinct([frozenset(group) for group in run])] for run in runs]


def unread(table) -> str | None:
    """Why the matched deal gives a pool no word: too few pairs can change places, or its smallest possible share is 0.05 or more. The smallest
    share is the chance that a deal hands every pair back to its own unit."""
    together = [Counter(table.labels[cards].tolist()) for cards in table.shuffled_together[d63.MATCHED]]
    if 3 * sum(pairs.total() for pairs in together if len(pairs) == 1) > sum(pairs.total() for pairs in together):
        return "more than a third of the pairs cannot move"
    if prod(prod(map(factorial, pairs.values())) / factorial(pairs.total()) for pairs in together) >= d63.LEVEL:
        return "it has too few different deals for a share below 0.05"
    return None


def rule_fires(pool: tuple, captions: list, rival: list, units: list[str], routes: int) -> dict[str, list[dict]]:
    """Lines 1 and 2 of real_pool.py, with its functions and its random stream. Its own main() takes no keep list."""
    model, weights = pool
    pair = {r["id"]: views.pair_key(r) for r in model.routes}
    counts = [len({pair[route] for route in model.failing_slice(unit)}) for unit in units]
    found: dict[str, list] = {line: [] for line in LINES}
    for attempt in range(TRIES):
        rng = np.random.default_rng([3, attempt])
        by_chance = [real_pool.fill([len(group) for group in run], rng.permutation(sorted(model.ids))) for run in captions]
        rng.random(routes)  # real_pool.py draws one speed a route here, for a line that the plan leaves out
        found[LINES[0]].append(read.lead(pool, by_chance, [real_pool.shuffled(rival, rng)], units))
        dealt, names = real_pool.dealt(model, units, pair, counts, rng)
        found[LINES[1]].append(read.lead((dealt, weights), captions, [rival], names))
    return found


def read_pool(files: dict[str, Path], table_line: str, stream: int = len(d62.POOLS)) -> dict:
    """The five checks as numbers. Units are admitted on every scored route, and the keep list drops routes after that, as for the table."""
    known = opened(files["manifest"], lambda path: {r["id"] for r in json.loads(path.read_text())})
    full = opened(files["routes"], lambda path: read.load_pool(files["manifest"], path))
    units = read.primary_units(full)
    if "keep" in files:
        kept = opened(files["keep"], lambda path: set(path.read_text().split()))
        full = read.subset(full, lambda r: r["id"] in kept)
    lists = groups(files[ROW], known), groups(files[ROW], known, r37.flip_ties), groups(files[RIVAL], known)
    if not units:
        raise Stop(f"{len(full.ids)} routes and no unit")
    pool = model, _ = read.weighted(full)
    captions, other_order, (rival,) = (places(runs, set(model.ids)) for runs in lists)
    # A group that the cut turned into a copy keeps its place, so nothing may drop it a second time.
    with patch.object(views, "first_distinct", lambda groups: groups):
        as_read = read.lead(pool, captions, [rival], units)
        line = (f"{len(full.ids)} routes, {len(model.ids)} failing, {len(units)} units, {as_read['caption']:.3f} vs {as_read['rival']:.3f}, "
                f"{shown(as_read)}")
        if line != table_line:
            raise Stop(f"these files give {line}, and the comparison table has {table_line}")
        table = d63.Table(model, {ROW: captions, RIVAL: [rival]}, units)
        cells, real, dealt = d63.cells_of(table, stream)
        tidy, tidy_rival = ([d62.tidy(run, *d62.RULES[d62.MAIN]) for run in runs] for runs in (captions, [rival]))
        return {
            "line": line, "as_read": as_read, "dealt": cells[0], "unread": unread(table),
            "alone": {row: d63.beside(dealt[d63.MATCHED][d63.LOCKED, row], float(real[d63.LOCKED, row][0])) for row in (ROW, RIVAL)},
            "fires": rule_fires(pool, captions, rival, units, len(full.ids)),
            "wasted": (len(rival) - len(tidy_rival[0]), len(rival)), "tidy": read.lead(pool, tidy, tidy_rival, units),
            "other_order": read.lead(pool, other_order, [rival], units), "top10": read.lead(pool, captions, [rival], units, "top10")}


def shown(lead: dict) -> str:
    return f"{lead['delta']:+.3f} [{lead['interval'][0]:.3f}, {lead['interval'][1]:.3f}]"


def dealt_lines(found: dict) -> list[str]:
    """Check 1. With two units a finer share could tell how each type's failures split over its pairs, so it is rounded."""
    digits = 4 if found["as_read"]["units"] > 2 else 2
    matched, main_deal = (found["dealt"]["lead"][kind] for kind in (d63.MATCHED, d63.MAIN))
    beside = f"main share {main_deal['share']:.{digits}f} (mean lead {main_deal['dealt_mean']:+.3f})"
    if found["unread"]:
        return [f"1. Dealt units, read first: no reading of the matched deal, because {found['unread']}; {beside}, on which no word rests"]
    return [f"1. Dealt units, read first: {found['dealt']['words'][d63.MATCHED]}. Matched share {matched['share']:.{digits}f} "
            f"(mean lead {matched['dealt_mean']:+.3f}), {beside}",
            *(f"   {row} alone: {'follows the types' if own['share'] <= d63.LEVEL else 'not shown to follow the types'}, share "
              f"{own['share']:.{digits}f}, score {own['printed']:.3f}, dealt mean {own['dealt_mean']:.3f}" for row, own in found["alone"].items())]


def fires_line(line: str, leads: list[dict]) -> str:
    """Only the first line has a word: a real link to the types raises the second count too."""
    count, first = (sum(lead["interval"][0] > 0 for lead in some) for some in (leads, leads[:FIRST]))
    delta = [lead["delta"] for lead in leads]
    word = ", more often than 2.5%" if d63.interval(count, len(leads))[0] > FAIR else ", not shown to be more often than 2.5%"
    return (f"   {line}: {count} of {len(leads):,} tries ({first} of the first {FIRST}){word if line == LINES[0] else ''}; "
            f"mean lead {np.mean(delta):+.3f}, highest {max(delta):+.3f}")


def report(name: str, found: dict) -> str:
    leads = {"3. Without wasted places (the rival loses {} of {})".format(*found["wasted"]): "tidy",
             "4. Equally large caption groups in the other order": "other_order", "5. Top-10 score": "top10"}
    return "\n".join([
        f"{name}: {found['line']}, as in the comparison table", *dealt_lines(found),
        "2. How often the rule shows a lead", *(fires_line(*item) for item in found["fires"].items()),
        *(f"{label}: {shown(found[key])}, {d62.lead_word(found[key]['interval'])}" for label, key in leads.items())])


def paths_of(files: dict) -> list[str]:
    return [str(path) for entry in files.values() for path in (entry if isinstance(entry, list) else [entry]) if isinstance(path, Path)]


def with_gone(text: str, files: dict) -> str:
    """A stop names the first file that fails. The pool's other files that are not there follow, so that one run finds them all."""
    gone = [path for path in paths_of(files) if path not in text and not os.path.exists(path)]
    return f"{text}. Also not there: {', '.join(gone)}" if gone else text


def with_files(text: str, files: dict) -> str:
    """A stop that names none of the pool's files gets all of them, so that nobody has to ask where to look."""
    paths = paths_of(files)
    return with_gone(text if any(path in text for path in paths) else f"{text}. This pool's files: {', '.join(paths)}", files)


def main(tfpp: Path, dev: Path) -> None:
    for name, (files, table_line) in test_pools(tfpp, dev).items():
        try:
            text = report(name, read_pool(files, table_line))
        except Stop as reason:
            text = with_files(f"{name}: stopped, no check is printed. {reason}", files)
        except Exception as error:  # its message could hold a route or a name
            text = with_files(f"{name}: stopped, no check is printed. {type(error).__name__}, its message is withheld because it could hold a name", files)
        print(text, end="\n\n", flush=True)


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    main(*map(Path, sys.argv[1:]))
