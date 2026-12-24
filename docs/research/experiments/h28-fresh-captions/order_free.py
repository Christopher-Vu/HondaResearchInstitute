"""H28 exploratory (post hoc): how much of each row's score is lost to the order of its groups.

    python docs/research/experiments/h28-fresh-captions/order_free.py --res RES --axes AXES --caption CAPTION_AXES.json --output out.json
The locked score averages the best match over the first 1, 2, ... 10 groups, so a group in place 9 earns 2 tenths of its match. `top10` is
the scorer's order-free form: the best match among all ten. Both are printed as each row minus B3-behaviour, same pair draws.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("h28_read", HERE / "read.py")
read = importlib.util.module_from_spec(spec)
spec.loader.exec_module(read)
h27 = read.h27
views = sys.modules["score_views"]


def main() -> None:
    parser = argparse.ArgumentParser()
    for name in ("--res", "--axes", "--caption", "--output"):
        parser.add_argument(name, type=Path, required=True)
    args = parser.parse_args()
    model = h27.load_model("h28", args.res / "manifest.json", args.res / "routes.jsonl", None)
    units = {"h28": h27.unit_sets(h27.units_rule(model)["admitted"], [])["primary"]}
    pool = h27.build_pool({"h28": model}, h27.DRAWS, 0)
    paths = {name: args.axes / f"{stem}.json" for name, stem in h27.ROWS.items()} | {"caption": args.caption}
    scored = {name: views.pooled_row(pool, {"h28": path}, units) for name, path in paths.items()}
    failing = h27.real_pool(model, units["h28"])["failing_gaps"]
    out = {}
    for metric in ("rank_averaged", "top10"):
        floor = h27.method_free_floor(failing, h27.DRAWS, 0, metric=metric)["best_size_mean"]
        out[metric] = {"floor": floor, "rows": {
            name: {"score": float(s[metric][0]), "ratio": float(s[metric][0]) / floor,
                   "minus_B3_behaviour": views.contrast(s[metric], scored["B3_behaviour"][metric]),
                   "minus_m23": views.contrast(s[metric], scored["m23"][metric])} for name, s in scored.items()}}
    args.output.write_text(json.dumps(out, indent=1) + "\n")
    for metric, block in out.items():
        for name, row in block["rows"].items():
            d, m = row["minus_B3_behaviour"], row["minus_m23"]
            print(f"{metric:14s}{name:16s}{row['score']:.3f} x{row['ratio']:.2f}  vs behaviour {d['delta']:+.3f} "
                  f"[{d['interval'][0]:.3f}, {d['interval'][1]:.3f}]  vs m23 {m['delta']:+.3f} [{m['interval'][0]:.3f}, {m['interval'][1]:.3f}]")


if __name__ == "__main__":
    main()
