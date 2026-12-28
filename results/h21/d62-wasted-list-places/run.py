"""D62 (post hoc, descriptive): how many counted places each list wastes on the SimLingo pools, and what the leads do without them.

Protocol docs/research/experiments/d62-wasted-list-places/protocol.md (7a91cbdc), committed before this file. The drop rule is H29's
`tidy` (results/h29/rival_places.py); loading, units, scoring and the pair bootstrap are H27's read.py and score_views. All imported.
Nothing is refit or chosen, and no locked word changes. H21b chose m23: not evidence.

Added after the first run (96e784fd), and labelled so in the report: the rule EDGE, the lower ends in the other streams, and one_route_matches.

    OMP_NUM_THREADS=2 PYTHONPATH=src nice -n 10 /opt/miniconda3/bin/python results/h21/d62-wasted-list-places/run.py
    PYTHONPATH=src /opt/miniconda3/bin/python results/h21/d62-wasted-list-places/run.py --tables   # markdown from results.json
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


sys.path.insert(0, str(REPO / "results/h29"))
h27 = load_module("d62_h27_read", REPO / "docs/research/experiments/h27-fresh-seeds/read.py")
views = sys.modules["score_views"]
rival_places = load_module("d62_rival_places", REPO / "results/h29/rival_places.py")
tidy, overlap = rival_places.tidy, rival_places.overlap

PROTOCOL = REPO / "docs/research/experiments/d62-wasted-list-places/protocol.md"
PROTOCOL_COMMIT = "7a91cbdc"
LABEL = "post hoc, descriptive; not a test; changes no locked word; H21b chose m23, not evidence"
H21B, H27, H28, F2D = REPO / "results/h21/h21b", REPO / "results/h27", REPO / "results/h28", REPO / "results/savio/f2d-h27"
POOLS = {
    "h21b": {"name": "H21b (dev, chose m23)", "res": H21B, "axes": H21B / "axes", "caption": None, "layout": (593, 174)},
    "s27_28": {"name": "Seeds 27, 28", "res": H27, "axes": H27 / "axes", "caption": None, "layout": (393, 126),
               "read": H27 / "read.json"},
    "s27_29": {"name": "Seeds 27 to 29", "res": F2D / "res3", "axes": H27 / "axes3", "caption": "s27-29", "layout": (589, 188),
               "read": H27 / "read3.json"},
    "s30_31": {"name": "Seeds 30, 31", "res": F2D / "res-s30-31", "axes": F2D / "axes-s30-31", "caption": "s30-31",
               "layout": (374, 127), "read": REPO / "results/h27b/read-s30-31.json"},
    "s27_31": {"name": "Seeds 27 to 31", "res": F2D / "res-s27-31all", "axes": F2D / "axes-s27-31all", "caption": "s27-31",
               "layout": (963, 315), "read": REPO / "results/h27b/read-s27-31all.json"},
}
SCORE_SEED0 = REPO / "results/h21/rescore-final/h21b-check/score-seed0.json"
TOP10 = REPO / "results/h21/top10-secondary/top10.json"
STEMS = {"m23": "m23", "m40": "m40", "B3_infraction": "b3_infraction", "B3_behaviour": "b3_behaviour"}
CAPTIONS = {"caption": H28, "caption_round2": H28 / "round2"}
METRICS = ("rank_averaged", "top10")
RIVALS = {"B3_behaviour": ("m23", "m40", "B3_infraction", "caption", "caption_round2"),
          "B3_infraction": ("m23", "m40", "caption", "caption_round2")}
STORED, MAIN = "as stored", "0.95 and 2"
RULES = {STORED: (1, 1), MAIN: (0.95, 2), "0.80 and 2": (0.80, 2), "0.96 and 2": (0.96, 2),
         "near copies only": (0.95, 1), "one-route only": (1, 2)}
CUT_OFFS = ("0.80 and 2", MAIN, "0.96 and 2")
EDGE = "0.95 or more, and 2"  # after the first run: one overlap is exactly 19/20, and the checker had dropped that copy
RULES[EDGE] = (0.95 - 1e-9, 2)
OTHER_STREAMS = range(1, 11)
TOL = 1e-12
ABOVE = "above 0"
CHECKER_POINTS = {"s27_29": 0.037, "s27_31": 0.007, "s30_31": 0.052}
HAND_COUNTS = {"h21b": (2, 1, 1), "s27_28": (3, 1, 1), "s27_31": (5, 4, 4)}


class GateFailed(Exception):
    pass


def lead_word(interval: list[float]) -> str:
    if interval[0] > 0:
        return ABOVE
    return "below 0" if interval[1] < 0 else "includes 0"


def cell_word(before: str, after: str) -> str:
    if before == after:
        return "kept"
    if before == ABOVE:
        return "lost"
    return "gained" if after == ABOVE else "changed"


def shift_word(shift: np.ndarray, interval: list[float]) -> str:
    if np.abs(shift).max() <= TOL:
        return "same"
    return {ABOVE: "grows", "below 0": "shrinks", "includes 0": "no clear move"}[lead_word(interval)]


def counted(run: list, ids: set[str]) -> list[frozenset]:
    """The scorer's counted places: groups cut to the scored routes, then the first ten distinct ones."""
    return views.first_distinct([frozenset(r for r in group if r in ids) for group in run])


def keep(run: list, ids: set[str], rule: str) -> list[list[str]]:
    return tidy([sorted(g) for g in counted(run, ids)], *RULES[rule])


def wasted(run: list, ids: set[str], rule: str) -> list[dict]:
    """Each dropped place, 1-based, with the reason. A near copy names the earlier kept place it repeats."""
    places = counted(run, ids)
    kept = {frozenset(g) for g in keep(run, ids, rule)}
    out = []
    for i, group in enumerate(places):
        if group in kept:
            continue
        cell = {"place": i + 1, "routes": len(group)}
        if len(group) < RULES[rule][1]:
            out.append(cell | {"why": "one route"})
            continue
        nearest = max((j for j in range(i) if places[j] in kept), key=lambda j: overlap(places[j], group))
        out.append(cell | {"why": "near copy", "of_place": nearest + 1, "overlap": overlap(places[nearest], group)})
    return out


class Pool:
    def __init__(self, key: str):
        self.key, self.spec = key, POOLS[key]
        self.model = views.load_model(key, self.spec["res"] / "manifest.json", self.spec["res"] / "routes.jsonl", None)
        self.ids = set(self.model.ids)
        self.paths = {row: self.spec["axes"] / f"{stem}.json" for row, stem in STEMS.items()}
        if self.spec["caption"]:
            self.paths |= {row: folder / f"axes-{self.spec['caption']}.json" for row, folder in CAPTIONS.items()}
        self.runs = {row: views.read_axes(path) for row, path in self.paths.items()}
        named = list(json.loads((H21B / "report-m23.json").read_text())["gaps"]) if key == "h21b" else []
        sets = views.unit_sets(views.units_rule(self.model)["admitted"], named)
        self.units = {name: sets[name] for name in (("primary", "named") if named else ("primary",))}

    def scores(self, rule: str, seed: int = 0, unit_sets: tuple = ()) -> dict:
        """(unit set, metric, row) -> the row's score in every draw, draw 0 being the point."""
        weights = views.build_pool({self.key: self.model}, h27.DRAWS, seed).weights[self.key]
        out = {}
        for units in unit_sets or self.units:
            for row, runs in self.runs.items():
                scored = views.model_row_scores(self.model, weights, [keep(r, self.ids, rule) for r in runs], self.units[units])
                out |= {(units, m, row): scored[m]["score"] for m in METRICS}
        return out


def leads(scores: dict) -> dict:
    """(unit set, metric, row, rival) -> the lead in every draw."""
    return {(u, m, row, rival): scores[u, m, row] - scores[u, m, rival] for u, m, rival in scores if rival in RIVALS
            for row in RIVALS[rival] if (u, m, row) in scores}


def summary(lead: np.ndarray) -> dict:
    c = views.contrast(lead, 0)
    return {"point": c["delta"], "interval": c["interval"], "word": lead_word(c["interval"])}


# ---------------------------------------------------------------- the gate

def flat(cell: dict) -> tuple:
    return (cell["delta"], *cell["interval"])


def from_table(rows: dict, units: str, metrics=METRICS, rename=None) -> dict:
    """Committed scores and leads over B3-behaviour from one table of score_views.score_unit_set."""
    out = {}
    for row, cell in rows.items():
        name = (rename or {}).get(row, row)
        out |= {(units, m, name): (cell[m],) for m in metrics}
        if "minus_B3_behaviour" in cell:
            out[units, "rank_averaged", name, "B3_behaviour"] = flat(cell["minus_B3_behaviour"])
    return out


def from_metric_blocks(blocks: dict, rename=None) -> dict:
    """The same from a file laid out as metric -> row, H28's order_free.py."""
    out = {}
    for m, rows in blocks.items():
        for row, cell in rows.items():
            name = (rename or {}).get(row, row)
            out["primary", m, name] = (cell["score"],)
            if name != "B3_behaviour":
                out["primary", m, name, "B3_behaviour"] = flat(cell["minus_B3_behaviour"])
    return out


def from_top10(block: dict) -> dict:
    """top10-secondary's rows and pairs, on H21b and on seeds 27 and 28."""
    out = from_metric_blocks({m: {row: cells[m] for row, cells in block["rows"].items()} for m in METRICS})
    for pair in block["pairs"]:
        out |= {("primary", m, pair["a"], pair["b"]): flat(pair[m]) for m in METRICS}
    return out


def committed(pool: Pool) -> dict:
    """Every committed score (1 value) and lead (point and both ends) for this pool, by source file."""
    read, name = (lambda path: json.loads(path.read_text())), pool.spec["caption"]
    if pool.key == "h21b":
        sets = read(SCORE_SEED0)["unit_sets"]
        return {"score-seed0.json": from_table(sets["primary"]["rows"], "primary") | from_table(sets["named"]["rows"], "named"),
                "top10.json": from_top10(read(TOP10)["h21b"])}
    out = {pool.spec["read"].name: from_table(read(pool.spec["read"])["scores"]["rows"], "primary")}
    if pool.key == "s27_28":
        out["top10.json"] = from_top10(read(TOP10)["h27"])
    for row, folder in CAPTIONS.items() if name else ():
        locked, free = read(folder / f"read-{name}.json"), read(folder / f"order-free-{name}.json")
        table = from_table(locked["rows"], "primary", rename={"caption": row})
        table["primary", "rank_averaged", row, "B3_infraction"] = flat(locked["caption_minus"]["B3_infraction"])
        out[f"{folder.name}/read-{name}.json"] = table
        out[f"{folder.name}/order-free-{name}.json"] = from_metric_blocks({m: free[m]["rows"] for m in METRICS}, {"caption": row})
    return out


def committed_layout(pool: Pool) -> list[tuple]:
    """(routes, failing, units) as the committed reads give them."""
    if pool.key == "h21b":
        d = json.loads(SCORE_SEED0.read_text())
        return [(*d["coverage"]["h21b"].values(), {s: d["unit_sets"][s]["units"]["h21b"] for s in ("primary", "named")})]
    files = [pool.spec["read"]] + [f / f"read-{pool.spec['caption']}.json" for f in CAPTIONS.values() if pool.spec["caption"]]
    return [(d["routes"], d["failing"], {"primary": d["primary_units"]}) for d in (json.loads(f.read_text()) for f in files)]


def gate(pool: Pool, scores: dict) -> dict:
    mine = (len(pool.model.ids), sum(r["failed"] for r in pool.model.routes), pool.units)
    if mine[:2] != pool.spec["layout"] or any(mine != want for want in committed_layout(pool)):
        raise GateFailed(f"{pool.key}: layout {mine}")
    for row, runs in pool.runs.items():
        if any([set(g) for g in keep(run, pool.ids, STORED)] != [set(g) for g in counted(run, pool.ids)] for run in runs):
            raise GateFailed(f"{pool.key}: the rule with nothing to drop changes {row}")
    values = {k: (float(v[0]),) for k, v in scores.items()} | {k: flat(views.contrast(v, 0)) for k, v in leads(scores).items()}
    differences, by_file = [], {}
    for source, cells in committed(pool).items():
        shared = [k for k in cells if k in values]
        diffs = [abs(a - b) for k in shared for a, b in zip(values[k], cells[k], strict=True)]
        by_file[source] = {"scores": sum(len(k) == 3 for k in shared), "leads": sum(len(k) == 4 for k in shared),
                           "largest_difference": max(diffs)}
        differences += diffs
    if max(differences) > TOL:
        raise GateFailed(f"{pool.key}: {by_file}")
    return {"values_checked": len(differences), "largest_difference": max(differences), "by_file": by_file}


# ---------------------------------------------------------------- the reads

def counts(pool: Pool) -> dict:
    out = {}
    for row, runs in pool.runs.items():
        out[row] = {"places_counted": [len(counted(r, pool.ids)) for r in runs],
                    "wasted": {rule: [len(wasted(r, pool.ids, rule)) for r in runs] for rule in RULES if rule != STORED},
                    "which": [wasted(r, pool.ids, MAIN) for r in runs]}
    return out


def lead_cells(scores: dict) -> list[dict]:
    """One cell per unit set, metric, row and rival, with the lead under every rule and the shift from the stored lists."""
    by_rule = {rule: leads(s) for rule, s in scores.items()}
    out = []
    for key, before in by_rule[STORED].items():
        units, metric, row, rival = key
        under = {}
        for rule in RULES:
            lead = by_rule[rule][key]
            cell = summary(lead)
            if rule != STORED:
                shift = summary(lead - before)
                own = {who: float(scores[rule][units, metric, name][0] - scores[STORED][units, metric, name][0])
                       for who, name in (("row", row), ("rival", rival))}
                cell |= {"shift": shift | {"word": shift_word(lead - before, shift["interval"])}, "change_at_point": own}
            under[rule] = cell
        words = [under[rule]["word"] for rule in CUT_OFFS]
        out.append({"units": units, "metric": metric, "row": row, "rival": rival, "leads": under,
                    "word": cell_word(under[STORED]["word"], under[MAIN]["word"]),
                    "depends_on_the_cut_off": len(set(words)) > 1})
    return out


def stream_words(pool: Pool) -> dict:
    """(row, rival) -> for each rule, the lead's word and lower end in each of the ten other streams (primary units, locked metric)."""
    out: dict = {}
    for seed in OTHER_STREAMS:
        for rule in (STORED, MAIN):
            for (_, metric, row, rival), lead in leads(pool.scores(rule, seed, ("primary",))).items():
                if metric == "rank_averaged":
                    out.setdefault((row, rival), {}).setdefault(rule, []).append(summary(lead))
    return out


def add_streams(cells: list[dict], words: dict) -> None:
    for cell in cells:
        if (cell["units"], cell["metric"]) == ("primary", "rank_averaged"):
            other = words[cell["row"], cell["rival"]]
            same = {rule: sum(x["word"] == cell["leads"][rule]["word"] for x in other[rule]) for rule in (STORED, MAIN)}
            ends = {rule: [f(x["interval"][0] for x in other[rule]) for f in (min, max)] for rule in (STORED, MAIN)}
            cell |= {"other_streams_with_the_same_word": same, "depends_on_the_draws": min(same.values()) < len(OTHER_STREAMS),
                     "other_streams_lower_end_range": ends}


def one_route_matches(pool: Pool, scores: dict) -> dict:
    """After the first run. A draw that takes one of a unit's failing routes and none of the others makes a one-route group a perfect match
    for that unit. Per row: the share of draws where that happens, and the row's own change without its one-route groups there."""
    index = {r: i for i, r in enumerate(pool.model.ids)}
    weights = views.build_pool({pool.key: pool.model}, h27.DRAWS, 0).weights[pool.key]
    units = views.membership([pool.model.failing_slice(u) for u in pool.units["primary"]], index)
    out = {}
    for row, runs in pool.runs.items():
        singles = [g for g in counted(runs[0], pool.ids) if len(g) == 1]
        if len(runs) > 1 or not singles:
            continue
        perfect = (views.weighted_jaccard(views.membership(singles, index), units, weights).max(axis=(0, 1)) > 1 - TOL)[1:]
        key = ("primary", "rank_averaged", row)
        change = (scores["one-route only"][key] - scores[STORED][key])[1:]
        out[row] = {"one_route_groups": len(singles), "share_of_draws_with_a_perfect_match": float(perfect.mean()),
                    "change_there": [float(change[perfect].min()), float(change[perfect].max())] if perfect.any() else None}
    return out


def read_pool(key: str) -> dict:
    pool = Pool(key)
    scores = {STORED: pool.scores(STORED)}
    checked = gate(pool, scores[STORED])
    print(f"{key}: gate passed, {checked['values_checked']} values, largest difference {checked['largest_difference']:.1e}", flush=True)
    scores |= {rule: pool.scores(rule) for rule in RULES if rule != STORED}
    cells = lead_cells(scores)
    matches = one_route_matches(pool, scores)
    add_streams(cells, stream_words(pool))
    files = [pool.spec["res"] / "manifest.json", pool.spec["res"] / "routes.jsonl", *pool.paths.values()]
    return {"name": pool.spec["name"], "routes": len(pool.ids), "failing": pool.spec["layout"][1], "units": pool.units,
            "gate": checked, "places": counts(pool),
            "scores": {rule: [{"units": u, "metric": m, "row": row, "score": float(v[0])} for (u, m, row), v in s.items()]
                       for rule, s in scores.items()},
            "cells": cells, "one_route_matches": matches, "inputs_sha256": {str(f.relative_to(REPO)): hashlib.sha256(f.read_bytes()).hexdigest() for f in files}}


def table_cells(pools: dict, rival: str, units="primary", metric="rank_averaged", round2=False) -> list[tuple[str, dict]]:
    return [(key, c) for key, p in pools.items() for c in p["cells"]
            if (c["units"], c["metric"], c["rival"]) == (units, metric, rival) and (c["row"] == "caption_round2") == round2]


def answer(pools: dict, rival: str) -> dict:
    cells = table_cells(pools, rival)
    moved = [{"pool": key, "row": c["row"], "word": c["word"]} for key, c in cells if c["word"] != "kept"]
    return {"cells": len(cells), "words_that_change": moved,
            "above_0_as_stored": sum(c["leads"][STORED]["word"] == ABOVE for _, c in cells),
            "above_0_under_the_rule": sum(c["leads"][MAIN]["word"] == ABOVE for _, c in cells),
            "shift_words": {w: sum(c["leads"][MAIN]["shift"]["word"] == w for _, c in cells)
                            for w in ("shrinks", "grows", "same", "no clear move")}}


def known_before(pools: dict) -> dict:
    """The checker's three points and the hand counts of the protocol, against this run."""
    points = {key: {rule: c["leads"][rule]["point"] for rule in (MAIN, EDGE)} for key, c in table_cells(pools, "B3_behaviour")
              if c["row"] == "caption"}
    hand = {key: tuple(pools[key]["places"]["B3_behaviour"]["wasted"][rule][0] for rule in CUT_OFFS) for key in HAND_COUNTS}
    return {"checker_points": {k: {"checker": CHECKER_POINTS[k], "here": v, "agree": {rule: round(x, 3) == CHECKER_POINTS[k] for rule, x in v.items()}}
                               for k, v in points.items()},
            "hand_counts": {k: {"here": v, "by_hand": HAND_COUNTS[k], "agree": v == HAND_COUNTS[k]} for k, v in hand.items()}}


# ---------------------------------------------------------------- markdown

def show(cell: dict) -> str:
    return f"{cell['point']:+.3f} [{cell['interval'][0]:.3f}, {cell['interval'][1]:.3f}]"


def span(values: list[int]) -> str:
    return str(values[0]) if len(set(values)) == 1 else f"{min(values)} to {max(values)}"


def tables(result: dict) -> str:
    pools, lines = result["pools"], []
    lines += ["| Pool | Row | Places counted | Wasted, 0.95 | 0.80 | 0.96 | Near copies | One route |", "|---|---|---|---|---|---|---|---|"]
    for p in pools.values():
        for row, c in p["places"].items():
            w = c["wasted"]
            why = [[sum(x["why"] == kind for x in run) for run in c["which"]] for kind in ("near copy", "one route")]
            lines.append(f"| {p['name']} | {row} | {span(c['places_counted'])} | {span(w[MAIN])} | {span(w['0.80 and 2'])} | "
                         f"{span(w['0.96 and 2'])} | {span(why[0])} | {span(why[1])} |")
    views_ = [(r, "primary", "rank_averaged", second) for r in RIVALS for second in (False, True)]
    views_ += [("B3_behaviour", "named", "rank_averaged", False)] + [(r, "primary", "top10", False) for r in RIVALS]
    for rival, units, metric, second in views_:
        lines += ["", f"minus {rival}, {units}, {metric}" + (", second descriptions" if second else ""), "",
                  "| Pool | Row | As stored | Main rule | Shift | Row, rival | Word | 0.80 | 0.96 | Copies only | One-route only | Streams | Notes |",
                  "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
        for key, c in table_cells(pools, rival, units, metric, second):
            at, own = c["leads"], c["leads"][MAIN]["change_at_point"]
            same = c.get("other_streams_with_the_same_word")
            notes = [n for n, on in (("cut-off", c["depends_on_the_cut_off"]), ("draws", c.get("depends_on_the_draws"))) if on]
            lines.append(f"| {pools[key]['name']} | {c['row']} | {show(at[STORED])} | {show(at[MAIN])} | {show(at[MAIN]['shift'])} "
                         f"{at[MAIN]['shift']['word']} | {own['row']:+.3f}, {own['rival']:+.3f} | {c['word']} | {show(at['0.80 and 2'])} | "
                         f"{show(at['0.96 and 2'])} | {show(at['near copies only'])} | {show(at['one-route only'])} | "
                         f"{f'{same[STORED]}, {same[MAIN]}' if same else ''} | {', '.join(notes)} |")
    lines += ["", "cells where the edge rule (0.95 or more) differs from the main rule", "",
              "| Pool | Row | Rival | Main rule | 0.95 or more |", "|---|---|---|---|---|"]
    for rival in RIVALS:
        for second in (False, True):
            lines += [f"| {pools[key]['name']} | {c['row']} | {rival} | {show(c['leads'][MAIN])} | {show(c['leads'][EDGE])} |"
                      for key, c in table_cells(pools, rival, round2=second) if c["leads"][MAIN]["point"] != c["leads"][EDGE]["point"]]
    return "\n".join(lines)


def main() -> None:
    if "--tables" in sys.argv:
        print(tables(json.loads((HERE / "results.json").read_text())))
        return
    start = time.time()
    try:
        pools = {key: read_pool(key) for key in POOLS}
    except GateFailed as failure:
        raise SystemExit(f"gate failed, nothing reported: {failure}")
    result = {"protocol": str(PROTOCOL.relative_to(REPO)), "protocol_commit": PROTOCOL_COMMIT,
              "protocol_sha256": hashlib.sha256(PROTOCOL.read_bytes()).hexdigest(), "label": LABEL, "draws": h27.DRAWS, "seed": 0,
              "other_streams": list(OTHER_STREAMS), "rules": {k: list(v) for k, v in RULES.items()}, "main_rule": MAIN,
              "answers": {rival: answer(pools, rival) for rival in RIVALS}, "known_before": known_before(pools),
              "added_after_the_first_run": [EDGE, "other_streams_lower_end_range", "one_route_matches"], "pools": pools,
              "seconds": round(time.time() - start, 1)}
    (HERE / "results.json").write_text(json.dumps(result, indent=1) + "\n")
    print(json.dumps({k: result[k] for k in ("answers", "known_before", "seconds")}, indent=1))


if __name__ == "__main__":
    main()
