"""H28's read, as fixed in protocol.md: the caption row beside H27's rows on one pool of fresh seeds.

    python docs/research/experiments/h28-fresh-captions/read.py --res RES --axes AXES --caption CAPTION_AXES.json \
        --mapping MAPPING.json --output read.json
"""
from __future__ import annotations

import argparse
import importlib.util
import json
from pathlib import Path

spec = importlib.util.spec_from_file_location("h27_read", Path(__file__).resolve().parents[1] / "h27-fresh-seeds/read.py")
h27 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(h27)

RIVALS = ("B3_behaviour", "B3_infraction", "m23", "query-mean")
MAX_MISSING = 0.2
SENTENCES = {
    "untested": "H28 is untested: too few routes, units or frames to read.",
    "replicates": "On fresh SimLingo seeds the caption row beats B3-behaviour again.",
    "reversed": "On fresh SimLingo seeds the caption row scores below B3-behaviour.",
    "not_shown": "On fresh SimLingo seeds the caption row is not shown to beat B3-behaviour.",
}


def decide(routes: int, units: int, worst_missing: float, interval: list[float]) -> str:
    if routes < h27.MIN_ROUTES or units < h27.MIN_UNITS or worst_missing > MAX_MISSING:
        return "untested"
    if interval[0] > 0:
        return "replicates"
    return "reversed" if interval[1] < 0 else "not_shown"


def main() -> None:
    parser = argparse.ArgumentParser()
    for name in ("--res", "--axes", "--caption", "--mapping", "--output"):
        parser.add_argument(name, type=Path, required=True)
    args = parser.parse_args()
    full = h27.load_model("h28", args.res / "manifest.json", args.res / "routes.jsonl", None)
    described = {m["route"] for m in json.loads(args.mapping.read_text())["mapping"].values()}
    missing = {r["id"] for r in full.routes if r["failed"]} - described
    model = type(full)(full.name, [r for r in full.routes if r["id"] not in missing])
    rule = h27.units_rule(model)
    units = h27.unit_sets(rule["admitted"], [])["primary"]
    worst = max((len(full.failing_slice(u) & missing) / max(1, len(full.failing_slice(u))) for u in units), default=1.0)
    pool = h27.build_pool({"h28": model}, h27.DRAWS, 0)
    rows = {name: {"h28": args.axes / f"{stem}.json"} for name, stem in h27.ROWS.items()}
    rows["caption"] = {"h28": args.caption}
    tables = {rival: h27.score_unit_set(pool, rows, {"h28": units}, rival) for rival in RIVALS}
    main_table = tables["B3_behaviour"]["rows"]
    floor = h27.method_free_floor(h27.real_pool(model, units)["failing_gaps"], h27.DRAWS, 0)
    without = {}
    for unit in units:
        left = [u for u in units if u != unit]
        if left:
            cell = h27.score_unit_set(pool, {k: rows[k] for k in ("caption", "B3_behaviour")}, {"h28": left},
                                      "B3_behaviour")["rows"]
            without[unit] = cell["caption"]["minus_B3_behaviour"]
    result = decide(len(model.ids), len(units), worst, main_table["caption"]["minus_B3_behaviour"]["interval"])
    out = {"protocol": "docs/research/experiments/h28-fresh-captions/protocol.md", "routes": len(model.ids),
           "failing": sum(r["failed"] for r in model.routes), "failing_without_frames": sorted(missing),
           "units_rule": rule, "primary_units": units, "floor": floor["best_size_mean"],
           "ratios": {name: cell["rank_averaged"] / floor["best_size_mean"] for name, cell in main_table.items()},
           "rows": main_table, "without_unit": without,
           "caption_minus": {r: tables[r]["rows"]["caption"]["minus_" + r] for r in RIVALS},
           "result": result, "sentence": SENTENCES[result]}
    args.output.write_text(json.dumps(out, indent=1, default=str) + "\n")
    for name, cell in main_table.items():
        print(f"{name:16s} {cell['rank_averaged']:.4f} ratio {out['ratios'][name]:.2f} {cell.get('minus_B3_behaviour', '')}")
    print("caption minus", {k: (round(v["delta"], 3), [round(x, 3) for x in v["interval"]]) for k, v in out["caption_minus"].items()})
    print("without unit", {k: (round(v["delta"], 3), [round(x, 3) for x in v["interval"]]) for k, v in without.items()})
    print(f"routes {out['routes']} failing {out['failing']} units {units}\nresult: {result}. {SENTENCES[result]}")


if __name__ == "__main__":
    main()
