"""Code audit r36: the near-threshold outer pool 182 through D42's own code, with only the outer point's floor redrawn.

    PYTHONPATH=src /opt/miniconda3/bin/python results/h21/code-audit-20261221-r36/floor_swap.py

Calls D42's functions (run.py is imported, not changed) for the refit arm, checks that they give the stored m23 record,
then replaces floors[0] by the floor from the same 20 independent streams as recompute.py. Prints BCa's upper end minus
the truth for the stored floor and for each stream, and compares them with recompute.py's.
"""
from __future__ import annotations

import importlib.util
import json
import os
import sys
import tempfile
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
spec = importlib.util.spec_from_file_location("d42_run", REPO / "results/h21/paired-gap-double-bootstrap/run.py")
d42 = importlib.util.module_from_spec(spec)
sys.modules["d42_run"] = d42
spec.loader.exec_module(d42)
J, ALT = 182, 20


def main() -> None:
    stored = json.loads((d42.HERE / "results.json").read_text())
    truth, want = stored["truth"]["m23"], stored["records"][J]["arms"]["refit"]["gap"]["m23"]["bca"]
    slots, data = d42.outer_slots()[J], d42.d39.pools()
    arms, scale = {}, {}
    with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR")) as tmp:
        for name, d in data.items():
            axes = d42.refit(d, np.bincount(slots, minlength=d42.N_PAIRS), Path(tmp))
            out = d42.pool_arms(d, J, slots, axes, d42.INNER, (d42.SEED,), (d42.KEY_SEED,))
            arms[name] = [part["m23"] for part in out["refit"]]
            weights = np.bincount(slots, minlength=d42.N_PAIRS)[d["route_pair"]][d["failing"]].astype(float)
            scale[name] = [out["floor"] / d42.ic.ci.weighted_floor(d["failing_gaps"], weights,
                                                                   np.random.default_rng((d42.SEED, J, 0, 99 + k)))
                           for k in range(ALT)]
    (hd, hj), (td, tj) = arms["h21b"], arms["three_seed"]
    draws, jack = hd - td, hj - tj
    assert np.allclose(d42.ic.intervals(draws, jack)["bca"], want, atol=1e-9)
    ends = []
    for a, b in zip(scale["h21b"], scale["three_seed"]):
        swapped = draws.copy()
        swapped[0] = hd[0] * a - td[0] * b
        ends.append(d42.ic.intervals(swapped, jack)["bca"][1])
    mine = next(r for i in range(3) for r in json.loads((HERE / f"recompute/shard-{i}.json").read_text()) if r["j"] == J)
    other = [b[1] for b in mine["arms"]["refit"]["m23"]["alt_bca"]]
    print(json.dumps({"outer_pool": J, "stored_upper_end_minus_truth": want[1] - truth,
                      "upper_end_minus_truth_per_stream": [round(e - truth, 4) for e in ends],
                      "misses": sum(e < truth for e in ends), "of": ALT,
                      "largest_difference_from_recompute": float(np.max(np.abs(np.array(ends) - other)))}, indent=1))


if __name__ == "__main__":
    main()
