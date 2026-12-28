"""Code audit r54: compare the recount (recount-seedNN.json) with D60's committed results.json.

Seed 60 is D60's own stream: every shared number must agree to 1e-12 and every word must be equal. Seeds 54 and 1060 are
fresh streams: numbers that do not depend on the inner draws (real scores, leads) must agree to 1e-12; those that do are
compared with a Monte Carlo tolerance (below), and every word is compared.

    PYTHONPATH=src /opt/miniconda3/bin/python results/h21/code-audit-20261227-r54/compare.py > results/h21/code-audit-20261227-r54/compare.txt
"""
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
D60 = json.loads((REPO / "results/h21/d60-margin-d-interval/results.json").read_text())
SEEDS = (60, 54, 1060)
EXACT = 1e-12
DESCRIBED = ("point", "interval", "width", "end_se", "word", "on_edge")
WORDS = ("word", "on_edge", "width_word", "same_word_as_lead", "passes")


def flat(prefix: str, x, out: dict) -> dict:
    if isinstance(x, dict):
        for k, v in x.items():
            flat(f"{prefix}/{k}", v, out)
    elif isinstance(x, list):
        for i, v in enumerate(x):
            flat(f"{prefix}/{i}", v, out)
    else:
        out[prefix] = x
    return out


def shared(pool: str, mine: dict) -> tuple[dict, dict]:
    """The fields both files hold, flattened: D60's -> mine, renamed where the recount names a field differently."""
    theirs, ours = {}, {}
    for lv, metrics in D60["pools"][pool]["cells"].items():
        for m, c in metrics.items():
            here = mine["cells"][lv][m]
            for row, r in c["rows"].items():
                for part in ("real", "null_median", "margin"):
                    for k in DESCRIBED:
                        flat(f"{lv}/{m}/{row}/{part}/{k}", r[part][k], theirs)
                        flat(f"{lv}/{m}/{row}/{part}/{k}", here["rows"][row][part][k], ours)
                flat(f"{lv}/{m}/{row}/median_se_largest", r["median_se"]["largest"], theirs)
                flat(f"{lv}/{m}/{row}/median_se_largest", here["rows"][row]["median_se_largest"], ours)
            for rival, x in c["contrasts"].items():
                y = here["contrasts"][rival]
                key = f"{lv}/{m}/{rival}"
                for part in ("d", "lead", "gap"):
                    for k in DESCRIBED:
                        flat(f"{key}/{part}/{k}", x[part][k], theirs)
                        flat(f"{key}/{part}/{k}", y[part][k], ours)
                for k in ("width_ratio", "width_word", "same_word_as_lead", "split_half", "identity"):
                    flat(f"{key}/{k}", x[k], theirs)
                    flat(f"{key}/{k}", y[k], ours)
                flat(f"{key}/mc/largest_median_se", x["monte_carlo"]["largest_median_se"], theirs)
                flat(f"{key}/mc/largest_median_se", y["mc"]["largest_median_se"], ours)
                flat(f"{key}/mc/limit", x["monte_carlo"]["limit"], theirs)
                flat(f"{key}/mc/limit", y["mc"]["limit"], ours)
                flat(f"{key}/mc/passes", x["monte_carlo"]["passes"], theirs)
                flat(f"{key}/mc/passes", y["mc"]["passes"], ours)
    gate = D60["pools"][pool]["gate"]
    theirs |= {f"gate/median_share/{k}": v for k, v in gate["median_gate"]["shares"].items()}
    ours |= {f"gate/median_share/{k}": v for k, v in mine["gate"]["median_gate"]["shares"].items()}
    theirs["gate/values_checked"], ours["gate/values_checked"] = gate["values_checked"], mine["gate"]["values_checked"]
    theirs["gate/lead_intervals"], ours["gate/lead_intervals"] = gate["lead_intervals_checked"], mine["gate"]["lead_intervals"]
    return theirs, ours


def inner_free(key: str) -> bool:
    """Fields that do not depend on the inner draws: real scores and leads."""
    return "/real/" in key or "/lead/" in key or key.startswith("gate/values") or key.startswith("gate/lead")


def compare_exact(seed: int, recount: dict) -> None:
    fields = words = 0
    worst, worst_key, bad = 0.0, "", []
    for pool in D60["pools"]:
        theirs, ours = shared(pool, recount["pools"][pool])
        if set(theirs) != set(ours):
            bad.append(f"{pool}: field sets differ: {sorted(set(theirs) ^ set(ours))[:5]}")
        for key in theirs:
            a, b = theirs[key], ours.get(key)
            if isinstance(a, (bool, str)):
                words += 1
                if a != b:
                    bad.append(f"{pool}/{key}: {a!r} against {b!r}")
            else:
                fields += 1
                gap = abs(a - b)
                if gap > worst:
                    worst, worst_key = gap, f"{pool}/{key}"
                if gap > EXACT:
                    bad.append(f"{pool}/{key}: {a} against {b}")
    print(f"seed {seed} (D60's stream): {fields} numbers and {words} words compared; largest difference {worst:.1e} "
          f"({worst_key}); mismatches {len(bad)}")
    for line in bad[:20]:
        print("  " + line)


def end_sigma(x: dict, rival: str) -> float:
    """Monte Carlo SD of an end of d, from the largest order-statistic SE of the two null medians over the outer draws."""
    se = x["monte_carlo"]["largest_median_se"]
    return math.sqrt(se["m23"] ** 2 + se[rival] ** 2)


def compare_fresh(seed: int, recount: dict) -> dict:
    """Inner-free fields to 1e-12; d's point and ends against D60 at z = difference / (sqrt 2 x sigma); every word."""
    exact_worst, z_worst, z_key, word_changes, rows = 0.0, 0.0, "", [], {}
    for pool in D60["pools"]:
        theirs, ours = shared(pool, recount["pools"][pool])
        for key in theirs:
            a, b = theirs[key], ours[key]
            if inner_free(key) and not isinstance(a, (bool, str)):
                exact_worst = max(exact_worst, abs(a - b))
            elif isinstance(a, (bool, str)) and a != b and key.rsplit("/", 1)[-1] in WORDS:
                word_changes.append(f"{pool}/{key}: {a!r} -> {b!r}")
        for lv, metrics in D60["pools"][pool]["cells"].items():
            for m, c in metrics.items():
                for rival, x in c["contrasts"].items():
                    y = recount["pools"][pool]["cells"][lv][m]["contrasts"][rival]
                    sigma = end_sigma(x, rival) * math.sqrt(2)
                    diffs = [y["d"]["point"] - x["d"]["point"], *(b - a for a, b in zip(x["d"]["interval"], y["d"]["interval"]))]
                    z = max(abs(v) / sigma for v in diffs)
                    if z > z_worst:
                        z_worst, z_key = z, f"{pool}/{lv}/{m}/{rival}"
                    rows[f"{pool}/{lv}/{m}/{rival}"] = {"d": y["d"]["point"], "interval": y["d"]["interval"],
                                                        "word": y["d"]["word"], "on_edge": y["d"]["on_edge"],
                                                        "nearer_end_in_ses": y["d"]["nearer_end_in_ses"],
                                                        "ratio": y["width_ratio"], "diffs": diffs, "sigma": sigma, "z": z}
        g = recount["pools"][pool]["gate"]
        print(f"seed {seed} {pool}: gates 1-3 {g['values_checked']} values, largest {g['largest_difference']:.1e}; median gate "
              f"{'passed' if g['median_gate']['passes'] else 'FAILED'} (furthest share "
              f"{max(abs(v - 0.5) for v in g['median_gate']['shares'].values()):.4f} from 0.5)")
    print(f"seed {seed}: inner-free numbers (real scores, leads) largest difference {exact_worst:.1e}; d point and ends: "
          f"largest |z| {z_worst:.2f} ({z_key}); word changes {len(word_changes)}")
    for line in word_changes:
        print("  " + line)
    return rows


def main() -> None:
    recounts = {s: json.loads((HERE / f"recount-seed{s}.json").read_text()) for s in SEEDS}
    compare_exact(60, recounts[60])
    fresh = {s: compare_fresh(s, recounts[s]) for s in SEEDS[1:]}
    print("\nEvery cell, d [interval] by stream (D60 = seed 60), the nearer end in outer-draw SEs, and the spread of each end:")
    for pool in D60["pools"]:
        for lv, metrics in D60["pools"][pool]["cells"].items():
            for m, c in metrics.items():
                for rival, x in c["contrasts"].items():
                    key = f"{pool}/{lv}/{m}/{rival}"
                    d = x["d"]
                    cells = [(60, d["point"], d["interval"], d["word"])] + [
                        (s, fresh[s][key]["d"], fresh[s][key]["interval"], fresh[s][key]["word"]) for s in SEEDS[1:]]
                    lows, highs = [c_[2][0] for c_ in cells], [c_[2][1] for c_ in cells]
                    nearer = int(abs(d["interval"][1]) < abs(d["interval"][0]))
                    near = min([abs(d["interval"][nearer]) / d["end_se"][nearer]]
                               + [fresh[s][key]["nearer_end_in_ses"] for s in SEEDS[1:]])
                    print(f"{key}: " + "; ".join(f"{s} {p:+.4f} [{i[0]:+.4f}, {i[1]:+.4f}]" for s, p, i, _ in cells)
                          + f" | words {'same' if len({w for *_, w in cells}) == 1 else 'DIFFER'} ({d['word']}); "
                          f"spread low {max(lows) - min(lows):.4f} high {max(highs) - min(highs):.4f}; "
                          f"sigma {fresh[SEEDS[1]][key]['sigma'] / math.sqrt(2):.5f}; nearer end >= {near:.1f} SEs")


if __name__ == "__main__":
    main()
