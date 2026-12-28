"""D63 (post hoc, descriptive): the lead two stored lists get when the failing pairs are dealt again into random units.

Protocol docs/research/experiments/d63-dealt-units-null/protocol.md (27d75982), committed before this file. Pools, lists and committed leads
come from D62's run.py, the scorer is score_views.py, and the gate runs results/h29/rehearsal-check/real_pool.py's own functions. All imported.
Nothing is refit or chosen, and no locked word changes. H21b chose m23: not evidence.

Added after the first run (e9517d04), and labelled so in the report: the matched deal's own calibration, and its count of cells in `answers`.

    OMP_NUM_THREADS=2 PYTHONPATH=src /opt/miniconda3/bin/python results/h21/d63-dealt-units-null/run.py
    PYTHONPATH=src /opt/miniconda3/bin/python results/h21/d63-dealt-units-null/run.py --tables   # markdown from results.json

On another pool it writes nothing, and prints totals only: no failure type, group name or route id.

    run.py --pool MANIFEST ROUTES [--keep ROUTE_IDS.txt] --row B3_behaviour=AXES.json --row caption=AXES.json [--row m23=AXES.json ...]
"""
from __future__ import annotations

import argparse
import contextlib
import hashlib
import importlib.util
import io
import json
import sys
import time
from pathlib import Path

import numpy as np
from scipy.stats import binomtest

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
REHEARSAL = REPO / "results/h29/rehearsal-check"

_spec = importlib.util.spec_from_file_location("d63_d62_run", REPO / "results/h21/d62-wasted-list-places/run.py")
d62 = importlib.util.module_from_spec(_spec)
sys.modules[_spec.name] = d62
_spec.loader.exec_module(d62)
sys.path.insert(0, str(REHEARSAL))
import made_up  # noqa: E402
import real_pool  # noqa: E402

views, GateFailed = d62.views, d62.GateFailed

PROTOCOL = REPO / "docs/research/experiments/d63-dealt-units-null/protocol.md"
PROTOCOL_COMMIT = "27d75982"
LABEL = "post hoc, descriptive; changes no locked word; H21b chose m23, not evidence"
TRIES, BATCH, LEVEL, TOL = 10_000, 1000, 0.05, 1e-12
MAIN, MATCHED, WIDE = "main", "matched", "wide"
STREAMS = {MAIN: 0, MATCHED: 1, WIDE: 2, "C1": 3, "C3": 4, "C1 matched": 5}
RIGHT = (0.04, 0.06)
LIST_PAIRS, OWN_DEALS, KIND_FROM_PAIR = 1000, 999, 0.74
LOCKED = "rank_averaged"
METRICS = d62.METRICS
CELLS = [(row, rival) for rival, rows in {"B3_behaviour": ("caption", "m23", "m40", "B3_infraction"), "B3_infraction": ("caption", "m23")}.items()
         for row in rows]
SECOND = [("caption_round2", rival) for rival in ("B3_behaviour", "B3_infraction")]
ABOVE, NOT_ABOVE = "above dealt units", "not above dealt units"
NO_UNIT = -1
LINE_2 = "2. Both real lists, the pairs dealt again into units of the real sizes"
REHEARSED = {"s27_31": ("27 to 31", 56), "s27_29": ("27 to 29", 16), "s30_31": ("30 and 31", 1)}


class Table:
    """One pool: its lists as matrices over the failing drives, and its failing pairs as cards."""

    def __init__(self, model, runs: dict, units: list[str]):
        listed = {route for row in runs.values() for run in row for group in run for route in group}
        self.drives = [r for r in model.routes if r["failed"] or r["id"] in listed]
        self.index = {r["id"]: i for i, r in enumerate(self.drives)}
        self.units = units
        self.lists = {row: self.matrices(row_runs) for row, row_runs in runs.items()}
        unit_of = self.unit_of_each_pair()
        self.pairs = sorted(unit_of)
        self.labels = np.array([unit_of[p] for p in self.pairs])
        place = {p: i for i, p in enumerate(self.pairs)}
        self.card = np.array([place[views.pair_key(r)] if in_play(r) else len(place) for r in self.drives])
        sizes, behind = np.bincount(self.card, minlength=len(place))[:len(place)], self.labels != NO_UNIT
        self.shuffled_together = {MAIN: [np.flatnonzero(behind)], WIDE: [np.arange(len(place))],
                                  MATCHED: [np.flatnonzero(behind & (sizes == n)) for n in np.unique(sizes[behind])]}

    def matrices(self, runs: list) -> list[np.ndarray]:
        """The scorer's counted groups of every run: cut to the scored drives, then the first ten distinct ones."""
        cut = [[frozenset(r for r in group if r in self.index) for group in run] for run in runs]
        return [views.membership(views.first_distinct(run), self.index) for run in cut]

    def unit_of_each_pair(self) -> dict[str, int]:
        found: dict[str, set] = {}
        for r in filter(in_play, self.drives):
            mine = {self.units.index(gap) for gap in r["practice_gaps"] if gap in self.units} or {NO_UNIT}
            found.setdefault(views.pair_key(r), set()).update(mine)
        if any(len(units) > 1 for units in found.values()):
            raise GateFailed("a failing pair belongs to more than one unit, which the protocol does not cover")
        return {pair: units.pop() for pair, units in found.items()}

    def deal(self, kind: str, tries: int, rng: np.random.Generator) -> np.ndarray:
        """(tries, pairs): the unit of every pair, shuffled among the pairs that this kind of deal shuffles together."""
        dealt = np.tile(self.labels, (tries, 1))
        for cards in self.shuffled_together[kind]:
            dealt[:, cards] = rng.permuted(dealt[:, cards], axis=1)
        return dealt

    def scores(self, dealt: np.ndarray, lists: dict | None = None) -> dict:
        """(metric, row) -> the row's score in every try, by the locked scorer. A caption row is the median of its runs."""
        lists = lists or self.lists
        parts: dict = {(m, row): [] for m in METRICS for row in lists}
        once = np.ones((1, len(self.drives)))
        labels = np.column_stack([dealt, np.full(len(dealt), NO_UNIT)])  # the last column: drives in no card
        for start in range(0, len(dealt), BATCH):
            unit_of_drive = labels[start:start + BATCH][:, self.card]
            units = (unit_of_drive[:, None, :] == np.arange(len(self.units))[None, :, None])
            flat = units.reshape(-1, len(self.drives))
            for row, runs in lists.items():
                per_run = [views.run_unit_scores(groups, flat, once) for groups in runs]
                for m in METRICS:
                    parts[m, row].append(np.median([s[m].reshape(units.shape[:2]).mean(axis=1) for s in per_run], axis=0))
        return {key: np.concatenate(found) for key, found in parts.items()}


def in_play(route: dict) -> bool:
    return bool(route["failed"]) and route["role"] == "pilot_slice"


def at_or_above(null: np.ndarray, values) -> np.ndarray:
    return len(null) - np.searchsorted(np.sort(null), np.asarray(values) - TOL, side="left")


def shares(null: np.ndarray, values) -> np.ndarray:
    return (at_or_above(null, values) + 1) / (len(null) + 1)


def beside(null: np.ndarray, printed: float) -> dict:
    return {"printed": printed, "dealt_mean": float(null.mean()), "dealt_95th": float(np.percentile(null, 95)), "dealt_highest": float(null.max()),
            "at_or_above": int(at_or_above(null, printed)), "share": float(shares(null, printed))}


def word(share: float) -> str:
    return ABOVE if share <= LEVEL else NOT_ABOVE


def interval(count: int, tries: int) -> list[float]:
    found = binomtest(int(count), tries).proportion_ci(0.95, method="exact")
    return [float(found.low), float(found.high)]


def rate_word(rate: float) -> str:
    return "about right" if RIGHT[0] <= rate <= RIGHT[1] else "too many" if rate > RIGHT[1] else "too few"


def cell(real: dict, dealt: dict, metric: str, row: str, rival: str) -> dict:
    """One comparison: its printed lead beside the leads of each deal, and each row alone beside its own dealt scores."""
    lead = {kind: beside(s[metric, row] - s[metric, rival], float(real[metric, row][0] - real[metric, rival][0])) for kind, s in dealt.items()}
    tries = len(dealt[MAIN][metric, row])
    at_edge = interval(lead[MAIN]["at_or_above"], tries)
    words = {kind: word(found["share"]) for kind, found in lead.items()}
    notes = [n for n, on in (("edge", at_edge[0] <= LEVEL <= at_edge[1]), ("deal", len(set(words.values())) > 1)) if on]
    return {"metric": metric, "row": row, "rival": rival, "lead": lead, "word": words[MAIN], "words": words, "notes": notes,
            "share_interval": at_edge,
            "alone": {name: beside(dealt[MAIN][metric, name], float(real[metric, name][0])) for name in (row, rival)}}


def cells_of(table: Table, stream: int | None, tries: int = TRIES) -> tuple[list[dict], dict, dict]:
    real = table.scores(table.labels[None])
    dealt = {kind: table.scores(table.deal(kind, tries, np.random.default_rng([63, stream, STREAMS[kind]]))) for kind in (MAIN, MATCHED, WIDE)}
    cells = [cell(real, dealt, m, row, rival) for m in METRICS for row, rival in CELLS + SECOND if {row, rival} <= set(table.lists)]
    return cells, real, dealt


# ---------------------------------------------------------------- is the share calibrated?

def rate(found: np.ndarray) -> dict:
    count = int(np.sum(found <= LEVEL))
    return {"tries": len(found), "at_or_below": count, "rate": count / len(found), "interval": interval(count, len(found)),
            "word": rate_word(count / len(found))}


def dealt_as_truth(table: Table, stream: int, dealt: dict, cells: list[dict]) -> None:
    """C1 and C2: other deals stand in for the truth and get their share from the stored main deals. "C1 matched" is C1 for the matched deal."""
    fresh = {name: table.scores(table.deal(kind, TRIES, np.random.default_rng([63, stream, STREAMS[name]])))
             for name, kind in (("C1", MAIN), ("C1 matched", MATCHED))}
    for c in cells:
        a, b = (c["metric"], c["row"]), (c["metric"], c["rival"])
        c["calibration"] = {name: rate(shares(null[a] - null[b], truth[a] - truth[b])) for name, null, truth in (
            ("C1", dealt[MAIN], fresh["C1"]), ("C2", dealt[MAIN], dealt[MATCHED]), ("C1 matched", dealt[MATCHED], fresh["C1 matched"]))}


def route_lists(model, rng) -> dict:
    """Two lists that follow routes and know no failure type (protocol, C3). `model` names every seed of a pair alike."""
    speed, pair_kind = ({p: draw() for p in sorted({r["pair"] for r in model.routes})} for draw in (lambda: rng.random() * 8, lambda: rng.integers(3)))
    speeds = {r["id"]: speed[r["pair"]] + rng.normal(0, 0.5) for r in model.routes}
    kinds = {r["id"]: int(pair_kind[r["pair"]] if rng.random() < KIND_FROM_PAIR else rng.integers(3)) for r in model.routes if r["failed"]}
    return {"captions": made_up.route_captions(model, rng), "rival": [made_up.behaviour_groups(model, speeds, kinds)]}


def made_up_lists(model, table: Table, stream: int, list_pairs: int = LIST_PAIRS) -> dict:
    alike = views.Model(model.name, [{**r, "pair": views.pair_key(r)} for r in model.routes])
    found = {m: {"share": [], "matched": [], "lead": [], "own": []} for m in METRICS}
    for i in range(list_pairs):
        rng = np.random.default_rng([63, stream, STREAMS["C3"], i])
        lists = {row: table.matrices(runs) for row, runs in route_lists(alike, rng).items()}
        tries = table.scores(np.vstack([table.labels[None], table.deal(MAIN, OWN_DEALS, rng), table.deal(MATCHED, OWN_DEALS, rng)]), lists)
        for m, out in found.items():
            lead = tries[m, "captions"] - tries[m, "rival"]
            main_deal, matched = lead[1:OWN_DEALS + 1], lead[OWN_DEALS + 1:]
            out["share"].append(float(shares(main_deal, lead[0])))
            out["matched"].append(float(shares(matched, lead[0])))
            out["lead"].append(float(lead[0]))
            out["own"].append(float(main_deal.mean()))
    return {m: rate(np.array(out["share"])) | {"mean_lead_on_the_real_units": float(np.mean(out["lead"])),
                                               "mean_lead_on_dealt_units": float(np.mean(out["own"])),
                                               "matched": rate(np.array(out["matched"]))} for m, out in found.items()}


# ---------------------------------------------------------------- the gate

def gate_real_units(table: Table, scores: dict) -> float:
    """The real units through this file's dealing code, against the scores that D62's gate has checked."""
    mine = table.scores(table.labels[None])
    gap = max(abs(float(mine[m, row][0]) - float(v[0])) for (units, m, row), v in scores.items() if units == "primary")
    if gap > TOL:
        raise GateFailed(f"the real units score differently, by {gap:.1e}")
    return gap


def rehearsed(pool) -> tuple[dict, list[dict], list[dict]]:
    """real_pool.py's line 2 with its own functions and random stream: the real lead, 200 dealt leads and the dealt unit of every pair."""
    read = real_pool.read
    full = read.load_pool(pool.spec["res"] / "manifest.json", pool.spec["res"] / "routes.jsonl")
    failing, pair = sorted(read.failing_ids(full)), {r["id"]: views.pair_key(r) for r in full.routes}
    seen = set(failing) & {m["route"] for m in json.loads((d62.H28 / "mapping.json").read_text())["mapping"].values()}
    units = read.primary_units(full)
    model, weights = read.weighted(read.subset(full, lambda r: r["id"] not in set(failing) - seen))
    captions, (rival,) = pool.runs["caption"], pool.runs["B3_behaviour"]
    counts = [len({pair[route] for route in model.failing_slice(unit)}) for unit in units]
    leads, unit_of = [], []
    for attempt in range(real_pool.TRIES):
        rng = np.random.default_rng([3, attempt])
        for _ in captions:  # real_pool.main draws these first, for its line 1 and its line 4
            rng.permutation(sorted(seen))
        for _ in full.ids:
            rng.random()
        real_pool.shuffled(rival, rng)
        dealt, names = real_pool.dealt(model, units, pair, counts, rng)
        leads.append(read.lead((dealt, weights), captions, [rival], names))
        unit_of.append({pair[r["id"]]: names.index(r["practice_gaps"][0]) for r in dealt.routes if in_play(r) and r["practice_gaps"][0] in names})
    return read.lead((model, weights), captions, [rival], units), leads, unit_of


def gate_rehearsal(pool, table: Table) -> dict:
    """The committed h28-pools.txt, line 2, character for character, and this file's scorer on the same dealt units."""
    seeds, count = REHEARSED[pool.key]
    real, leads, unit_of = rehearsed(pool)
    with contextlib.redirect_stdout(io.StringIO()) as out:
        real_pool.show({LINE_2: leads}, real["delta"])
    block = (REHEARSAL / "h28-pools.txt").read_text().split(f"H28, seeds {seeds}\n")[1].split("H28, seeds")[0]
    if out.getvalue() not in block or f"lead at or above this pool's: {count}\n" not in out.getvalue():
        raise GateFailed(f"{pool.key}: real_pool.py's line 2 is not reproduced")
    mine = table.scores(np.array([[units.get(p, NO_UNIT) for p in table.pairs] for units in unit_of]))
    gap = float(np.abs(mine[LOCKED, "caption"] - mine[LOCKED, "B3_behaviour"] - [found["delta"] for found in leads]).max())
    if gap > TOL:
        raise GateFailed(f"{pool.key}: this scorer differs from real_pool.py's by {gap:.1e}")
    return {"at_or_above_of_200": count, "interval": interval(count, real_pool.TRIES), "largest_difference": gap, "printed_lines_equal": True}


# ---------------------------------------------------------------- the reads

def read_pool(key: str) -> dict:
    stream, pool = list(d62.POOLS).index(key), d62.Pool(key)
    table, stored = Table(pool.model, pool.runs, pool.units["primary"]), pool.scores(d62.STORED)
    checked = {"committed": d62.gate(pool, stored), "real_units": gate_real_units(table, stored)}
    if key in REHEARSED:
        checked["real_pool_line_2"] = gate_rehearsal(pool, table)
    print(f"{key}: gate passed, {checked['committed']['values_checked']} committed values", flush=True)
    cells, _, dealt = cells_of(table, stream)
    dealt_as_truth(table, stream, dealt, cells)
    made = made_up_lists(pool.model, table, stream)
    behind = table.labels != NO_UNIT
    return {"name": pool.spec["name"], "units": pool.units["primary"], "pairs_per_unit": np.bincount(table.labels[behind]).tolist(),
            "failing_pairs_behind_the_units": int(behind.sum()), "failing_pairs_in_no_unit": int((~behind).sum()), "gate": checked,
            "cells": cells, "made_up_lists": made,
            "inputs_sha256": {str(f.relative_to(REPO)): hashlib.sha256(f.read_bytes()).hexdigest()
                              for f in [pool.spec["res"] / "manifest.json", pool.spec["res"] / "routes.jsonl", *pool.paths.values()]}}


def pick(pools: dict, metric: str, rival: str, second: bool = False) -> list[tuple[str, dict]]:
    return [(key, c) for key, p in pools.items() for c in p["cells"]
            if (c["metric"], c["rival"], c["row"] == "caption_round2") == (metric, rival, second)]


def answer(pools: dict, metric: str, rival: str) -> dict:
    cells = pick(pools, metric, rival)
    above, matched = ([(key, c["row"]) for key, c in cells if c["words"][kind] == ABOVE] for kind in (MAIN, MATCHED))
    return {"cells": len(cells), "above": [f"{key} {row}" for key, row in above], "without_h21b": [
        sum(key != "h21b" for key, _ in above), sum(key != "h21b" for key, _ in cells)],
        "above_in_the_matched_deal": [f"{key} {row}" for key, row in matched]}


def calibration(pools: dict) -> dict:
    main_cells = [c for p in pools.values() for c in p["cells"] if c["row"] != "caption_round2"]
    out = {}
    for m in METRICS:
        out[m] = {}
        for name in ("C1", "C2", "C1 matched"):
            rates = [c["calibration"][name] for c in main_cells if c["metric"] == m]
            out[m][name] = {"cells": len(rates), "lowest": min(r["rate"] for r in rates), "highest": max(r["rate"] for r in rates),
                            "words": {w: sum(r["word"] == w for r in rates) for w in ("about right", "too many", "too few")}}
        made = [p["made_up_lists"][m] for p in pools.values()]
        for name, rates in (("C3", made), ("C3 matched", [r["matched"] for r in made])):
            count, tries = (sum(r[k] for r in rates) for k in ("at_or_below", "tries"))
            out[m][name] = {"tries": tries, "at_or_below": count, "rate": count / tries, "interval": interval(count, tries),
                            "word": rate_word(count / tries)}
    return out


# ---------------------------------------------------------------- output

def cell_line(name: str, c: dict) -> str:
    at, own = c["lead"], c["alone"]
    main_deal = at[MAIN]
    rows = " | ".join(f"{own[r]['printed']:.3f}, {own[r]['dealt_mean']:.3f}, {own[r]['share']:.4f}" for r in (c["row"], c["rival"]))
    return (f"| {name} | {c['row']} | {main_deal['printed']:+.3f} | {main_deal['dealt_mean']:+.3f} | {main_deal['dealt_95th']:+.3f} | "
            f"{main_deal['dealt_highest']:+.3f} | {main_deal['at_or_above']} | {main_deal['share']:.4f} | {c['word']} | {', '.join(c['notes'])} | "
            f"{at[MATCHED]['dealt_mean']:+.3f}, {at[MATCHED]['share']:.4f} | {at[WIDE]['dealt_mean']:+.3f}, {at[WIDE]['share']:.4f} | {rows} |")


HEAD = ("| Pool | Row | Printed lead | Dealt mean | 95th | Highest | At or above | Share | Word | Notes | Matched: mean, share | Wide: mean, share | "
        "Row alone: score, dealt mean, share | Rival alone |\n|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")


def tables(result: dict) -> str:
    pools, lines = result["pools"], []
    for metric in METRICS:
        for second in (False, True):
            for rival in ("B3_behaviour", "B3_infraction"):
                lines += ["", f"minus {rival}, {metric}" + (", second descriptions" if second else ""), "", HEAD]
                lines += [cell_line(pools[key]["name"], c) for key, c in pick(pools, metric, rival, second)]
    for metric in METRICS:
        lines += ["", f"calibration, {metric}", "", "| Pool | Row | Rival | C1 | C2 | C1, matched deal |", "|---|---|---|---|---|---|"]
        for p in pools.values():
            lines += [f"| {p['name']} | {c['row']} | {c['rival']} | {c['calibration']['C1']['rate']:.4f} | {c['calibration']['C2']['rate']:.4f} "
                      f"{c['calibration']['C2']['word']} | {c['calibration']['C1 matched']['rate']:.4f} |" for c in p["cells"] if c["metric"] == metric]
        lines += ["", "| Pool | C3 rate | 95% | C3, matched deal | Mean lead, real units | Mean lead, dealt units |", "|---|---|---|---|---|---|"]
        for p in pools.values():
            c = p["made_up_lists"][metric]
            lines.append(f"| {p['name']} | {c['rate']:.3f} | [{c['interval'][0]:.3f}, {c['interval'][1]:.3f}] | {c['matched']['rate']:.3f} | "
                         f"{c['mean_lead_on_the_real_units']:+.4f} | {c['mean_lead_on_dealt_units']:+.4f} |")
    return "\n".join(lines)


def another_pool(manifest: Path, routes: Path, keep: Path | None, rows: dict[str, Path], tries: int = TRIES) -> str:
    """The same null on files that are not stored here: totals only. A drive without an outcome is not scored. Units are admitted on every
    scored route and --keep drops routes after that, as in units_rule.py and view_score.py --restrict."""
    model = real_pool.read.load_pool(manifest, routes)
    units = views.unit_sets(views.units_rule(model)["admitted"], [])["primary"]
    if keep:
        kept = set(keep.read_text().split())
        model = real_pool.read.subset(model, lambda r: r["id"] in kept)
    table = Table(model, {row: views.read_axes(path) for row, path in rows.items()}, units)
    cells, _, _ = cells_of(table, len(d62.POOLS), tries)
    counts = np.bincount(table.labels[table.labels != NO_UNIT], minlength=len(units)).tolist()
    stuck = sum(len(cards) for cards in table.shuffled_together[MATCHED] if len(set(table.labels[cards])) == 1)
    lines = [f"routes {len(model.ids)}, failing {sum(r['failed'] for r in model.routes)}, units {len(units)}, failing pairs behind them "
             f"{sum(counts)} ({', '.join(map(str, sorted(counts)))}), {tries} deals. "
             f"Pairs that the matched deal cannot move to another unit: {stuck}"]
    for metric in METRICS:
        for rival in ("B3_behaviour", "B3_infraction"):
            mine = [cell_line("this pool", c) for c in cells if (c["metric"], c["rival"]) == (metric, rival)]
            lines += ["", f"minus {rival}, {metric}", "", HEAD, *mine] if mine else []
    return "\n".join(lines)


def parsed() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--tables", action="store_true", help="print the tables from results.json")
    parser.add_argument("--pool", nargs=2, type=Path, metavar=("MANIFEST", "ROUTES"))
    parser.add_argument("--keep", type=Path, help="score only the listed routes")
    parser.add_argument("--row", action="append", default=[], metavar="ROW=AXES.json", help="B3_behaviour, B3_infraction, caption, m23 or m40")
    return parser.parse_args()


def main() -> None:
    args = parsed()
    if args.tables:
        print(tables(json.loads((HERE / "results.json").read_text())))
        return
    if args.pool:
        sys.excepthook = real_pool.quiet_crash
        print(another_pool(*args.pool, args.keep, {row: Path(path) for row, path in (spec.split("=", 1) for spec in args.row)}))
        return
    start = time.time()
    try:
        pools = {key: read_pool(key) for key in d62.POOLS}
    except GateFailed as failure:
        raise SystemExit(f"gate failed, nothing reported: {failure}")
    result = {"protocol": str(PROTOCOL.relative_to(REPO)), "protocol_commit": PROTOCOL_COMMIT,
              "protocol_sha256": hashlib.sha256(PROTOCOL.read_bytes()).hexdigest(), "label": LABEL, "tries": TRIES, "level": LEVEL,
              "answers": {m: {rival: answer(pools, m, rival) for rival in ("B3_behaviour", "B3_infraction")} for m in METRICS},
              "calibration": calibration(pools),
              "added_after_the_first_run": ["C1 matched", "C3 matched", "above_in_the_matched_deal"], "pools": pools, "seconds": round(time.time() - start, 1)}
    (HERE / "results.json").write_text(json.dumps(result, indent=1) + "\n")
    print(json.dumps({k: result[k] for k in ("answers", "calibration", "seconds")}, indent=1))


if __name__ == "__main__":
    main()
