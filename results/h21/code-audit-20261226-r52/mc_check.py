"""Code audit r52: is the resampled Monte Carlo SE right for the field with the largest seed-52 gap (H27 j09, BadParking)?

Twenty fresh 10,000-draw streams of j09 alone on H27's two-seed pool (generator seeds 1000 to 1019), and ten streams of all
seven rows drawn in turn, as D57 and D58 draw them (seeds 2000 to 2009), through recount.py's loader, relabelling and scorer.
The spread of the per-unit null mean across streams is the Monte Carlo SD that the resampled SE estimates. No H28 data is
read.

    OMP_NUM_THREADS=2 PYTHONPATH=src nice -n 10 /opt/miniconda3/bin/python results/h21/code-audit-20261226-r52/mc_check.py
"""
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("code_audit_r52_recount", HERE / "recount.py")
recount = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = recount
spec.loader.exec_module(recount)

STREAMS, INTERLEAVED, DRAWS, ROW, UNIT = range(1000, 1020), range(2000, 2010), 10_000, "j09", "F2D_BadParking"


def main() -> None:
    full = recount.pool_h27(True)
    pool = {**full, "rows": {ROW: full["rows"][ROW]}}
    want = recount.committed()
    i = pool["cells"]["H27"].index(UNIT)
    out = {m: {"mu": [], "resampled_se": [], "sd": [], "skew": []} for m in recount.METRICS}
    for seed in STREAMS:
        got = recount.run_pool(pool, np.random.default_rng(seed), DRAWS, want)
        for m in recount.METRICS:
            x = got["null"]["H27"][ROW][m]["units"][:, i]
            out[m]["mu"].append(float(x.mean()))
            out[m]["sd"].append(float(x.std()))
            out[m]["resampled_se"].append(float(x.std() / np.sqrt(DRAWS)))
            out[m]["skew"].append(float(((x - x.mean()) ** 3).mean() / x.std() ** 3))
    interleaved = {m: [] for m in recount.METRICS}
    for seed in INTERLEAVED:
        got = recount.run_pool(full, np.random.default_rng(seed), DRAWS, want)
        for m in recount.METRICS:
            interleaved[m].append(float(got["null"]["H27"][ROW][m]["units"][:, i].mean()))
    mine = {s: json.loads((HERE / f"recount-seed{s}.json").read_text())["splits"]["H27"][ROW] for s in (58, 52)}
    d57 = json.loads((recount.REPO / "results/h21/d57-h27-size-null/results.json").read_text())
    summary = {"streams": len(STREAMS), "interleaved_streams": len(INTERLEAVED), "draws": DRAWS}
    for m in recount.METRICS:
        mu = np.array(out[m]["mu"])
        summary[m] = {"mean_of_stream_means": float(mu.mean()), "sd_across_streams": float(mu.std(ddof=1)),
                      "typical_se": float(np.mean(out[m]["resampled_se"])), "null_sd": float(np.mean(out[m]["sd"])),
                      "skew": float(np.mean(out[m]["skew"])), "range": [float(mu.min()), float(mu.max())],
                      "seed58": mine[58][m]["units"][UNIT]["mu"], "seed52": mine[52][m]["units"][UNIT]["mu"],
                      "interleaved_means": interleaved[m],
                      "interleaved_sd": float(np.std(interleaved[m], ddof=1))}
    summary["rank_averaged"]["d57_seed57"] = d57["pools"]["two_seed"]["per_unit"][ROW][UNIT]["null_mean"]
    (HERE / "mc_check.json").write_text(json.dumps(summary, indent=1) + "\n")
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()
