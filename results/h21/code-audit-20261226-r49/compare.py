"""Print recount-seed55 and recount-seed49 against D55's results.json (largest gaps, z on the new stream)."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
for seed in (55, 49):
    r = json.loads((HERE / f"recount-seed{seed}.json").read_text())
    a = r["against_d55"]
    print(f"== seed {seed}, {r['draws']} draws, gate {r['gate']['passed']}, tally {r['tally_check_largest_difference']:.1e}")
    worst = 0.0
    for key, cell in a.items():
        if "per_unit" in key or key == "B1_random":
            gap = max(abs(v) for v in cell.values())
            worst = max(worst, gap) if "real" in key or key == "B1_random" else worst
            print(f"{key}: largest |difference| {gap:.2e}")
            continue
        qgap = max(abs(v) for v in cell["quantiles"].values())
        qz = max(cell["quantile_z"].items(), key=lambda kv: abs(kv[1]))
        print(f"{key}: real {cell['real']:+.1e}; quantiles largest {qgap:.2e}, largest z {qz[1]:+.2f} at {qz[0]}%; "
              f"mean {cell['mean']:+.1e} sd {cell['sd']:+.1e} min {cell['min']:+.1e} max {cell['max']:+.1e}; "
              f"counts real {cell['at_or_above_real']:+d} B1 {cell['at_or_above_B1']:+d} (z {cell['B1_share_z']:+.2f}); "
              f"d {cell['d']:+.1e}; words equal {all(cell['words_equal'])}")
    for name in ("B3_behaviour", "B3_infraction"):
        for m in ("rank_averaged", "top10"):
            x = r["readings"][name][m]
            se = x["quantile_mc_se"]
            print(f"  {name} {m} MC SE: median {se['50']:.5f}, 2.5% {se['2.5']:.5f}, 97.5% {se['97.5']:.5f}, "
                  f"B1 share {x['places']['B1_random']['binomial_se']:.4f}; identity error {x['identity_error']:.1e}")
