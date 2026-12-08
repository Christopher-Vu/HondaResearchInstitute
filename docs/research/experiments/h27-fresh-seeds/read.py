"""H27's read, as fixed in protocol.md: units, scores, the random-group floor, m23's ratio and the fixed sentence.

    python docs/research/experiments/h27-fresh-seeds/read.py --res RES_DIR --axes AXES_DIR --output read.json
RES_DIR holds the pooled routes.jsonl and manifest.json written by build_pool.py; AXES_DIR the output of axes.sh.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(REPO / "results/h21/rescore-final"))
sys.path.insert(0, str(REPO / "results/h21/chance-floor"))
from score_views import build_pool, load_model, score_unit_set, unit_sets, units_rule  # noqa: E402
from chance import method_free_floor, real_pool  # noqa: E402

ROWS = {"m23": "m23", "m40": "m40", "j09": "j09", "B3_behaviour": "b3_behaviour", "B3_infraction": "b3_infraction",
        "query-mean": "query-mean", "img-mean-allseq": "img-mean-allseq"}
DESCRIPTIVE_ONLY = {"query-mean", "img-mean-allseq"}
IN_SAMPLE_RATIO = 0.1900 / 0.0901
HELD, FELL = 1.7, 1.2
MIN_ROUTES, MIN_UNITS = 300, 2
DRAWS = 2000
SENTENCES = {
    "untested": "H27 is untested: the fresh pool is too small to read.",
    "held": "On fresh SimLingo seeds the search finalist kept its level, so its fall on UniAD is not explained by "
            "selection on SimLingo's pools.",
    "fell": "On fresh SimLingo seeds the search finalist fell toward random groups, so selection on SimLingo's pools "
            "can explain its fall on UniAD.",
    "no_conclusion": "On fresh SimLingo seeds the search finalist's level is between its in-sample level and random "
                     "groups; H27 does not separate selection from the change of model.",
}


def decide(routes: int, units: int, ratio: float) -> str:
    if routes < MIN_ROUTES or units < MIN_UNITS:
        return "untested"
    if ratio >= HELD:
        return "held"
    return "fell" if ratio <= FELL else "no_conclusion"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--res", type=Path, required=True)
    parser.add_argument("--axes", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    model = load_model("h27", args.res / "manifest.json", args.res / "routes.jsonl", None)
    rule = units_rule(model)
    primary = unit_sets(rule["admitted"], [])["primary"]
    pool = build_pool({"h27": model}, DRAWS, 0)
    paths = {name: args.axes / f"{stem}.json" for name, stem in ROWS.items()}
    paths = {name: path for name, path in paths.items() if path.exists() or name not in DESCRIPTIVE_ONLY}
    table = score_unit_set(pool, {name: {"h27": path} for name, path in paths.items()},
                           {"h27": primary}, "B3_behaviour")
    floor = method_free_floor(real_pool(model, primary)["failing_gaps"], DRAWS, 0)
    ratios = {name: cell["rank_averaged"] / floor["best_size_mean"] for name, cell in table["rows"].items()}
    result = decide(len(model.ids), len(primary), ratios["m23"])
    out = {"protocol": "docs/research/experiments/h27-fresh-seeds/protocol.md",
           "routes": len(model.ids), "failing": int(sum(r["failed"] for r in model.routes)),
           "units_rule": rule, "primary_units": primary, "floor": floor, "scores": table,
           "ratios": ratios, "in_sample_ratio_m23": IN_SAMPLE_RATIO,
           "result": result, "sentence": SENTENCES[result]}
    args.output.write_text(json.dumps(out, indent=1, default=lambda x: x.tolist() if isinstance(x, np.ndarray) else str(x)) + "\n")
    for name, cell in table["rows"].items():
        print(f"{name:14s} score {cell['rank_averaged']:.4f} ratio {ratios[name]:.2f} "
              f"{cell.get('minus_B3_behaviour', '')}")
    print(f"routes {out['routes']} failing {out['failing']} units {primary} floor {floor['best_size_mean']:.4f}")
    print(f"result: {result}. {SENTENCES[result]}")


if __name__ == "__main__":
    main()
