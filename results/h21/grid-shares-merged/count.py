"""Grid shares of the metric/admission checks, counted per cell and with repeated scorings merged.

A cell repeats another when it scores the same unit set with the same metric, and, for a one-unit set, under any
weighting (a one-unit score does not depend on the weighting). Reads the committed JSON only; writes counts.json.
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
SENSITIVITY = HERE.parent / "metric-admission-sensitivity" / "sensitivity.json"
THREE_SEED = HERE.parent / "h27-three-seed-metric-admission" / "results.json"


def scoring_key(cell_key: str, units: list[str]) -> tuple:
    _, weighting, metric = cell_key.split("/")
    return tuple(units), weighting if len(units) > 1 else "-", metric


def merge(cells: dict[str, tuple[list[str], dict, bool]]) -> dict:
    """cells: key -> (units, scores, holds). Asserts repeats agree, then counts both ways."""
    groups: dict[tuple, tuple[dict, bool]] = {}
    for key, (units, scores, holds) in cells.items():
        k = scoring_key(key, units)
        if k in groups:
            seen_scores, seen_holds = groups[k]
            assert seen_holds == holds and all(abs(seen_scores[r] - scores[r]) < 1e-12 for r in scores), key
        groups[k] = (scores, holds)
    held = sum(h for _, _, h in cells.values())
    held_merged = sum(h for _, h in groups.values())
    return {"cells": len(cells), "held": held, "share": held / len(cells),
            "distinct": len(groups), "held_distinct": held_merged, "share_distinct": held_merged / len(groups)}


def two_seed_reading(pool: str, reading: str) -> dict:
    cells = json.loads(SENSITIVITY.read_text())["cells"]
    out = {}
    for key, cell in cells.items():
        c = cell[pool]
        if c is None:
            continue
        scores = {r: v["score"] for r, v in c["rows"].items()}
        if reading == "B3_infraction > m23":
            pair = next(p for p in c["pairs"] if (p["a"], p["b"]) == ("m23", "B3_infraction"))
            holds = pair["separated"] == -1
        else:
            row = reading.split(" > ")[0]
            holds = c["rows"][row]["minus_B3_behaviour"]["separated"] == 1
        out[key] = (c["units"], scores, holds)
    return merge(out)


def three_seed_reading() -> dict:
    cells = json.loads(THREE_SEED.read_text())["cells"]
    out = {key: (cell["h27x3"]["units"], cell["h27x3"]["scores"],
                 cell["h27x3"]["minus_rival"]["B3_infraction"]["separated"] == 1) for key, cell in cells.items()}
    return merge(out)


def main() -> None:
    counts = {
        "h21b": {r: two_seed_reading("h21b", r) for r in ("B3_infraction > B3_behaviour", "query-mean > B3_behaviour")},
        "h27_two_seed": {r: two_seed_reading("h27", r) for r in ("B3_infraction > B3_behaviour", "B3_infraction > m23")},
        "h27_three_seed": {"B3_infraction > B3_behaviour": three_seed_reading()},
    }
    (HERE / "counts.json").write_text(json.dumps(counts, indent=1) + "\n")
    for pool, readings in counts.items():
        for reading, c in readings.items():
            print(f"{pool:15s} {reading:30s} {c['held']:3d}/{c['cells']:3d} ({c['share']:.1%})  "
                  f"merged {c['held_distinct']:3d}/{c['distinct']:3d} ({c['share_distinct']:.1%})")


if __name__ == "__main__":
    main()
